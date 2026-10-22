# Code review — ca-egress-2026-10-21 (2026-10-22)

- model: gemini-4-argon
- thinking: high

## Prompt (diff reviewed)

You are reviewing a code diff for a small quantitative-trading lab
(Kalshi/Polymarket US prediction markets, Python). Real money is on the line,
so correctness matters more than style.

For the diff below, report:
1. BLOCKERs: bugs, logic errors, wrong formulas, off-by-one / sign errors,
   race conditions, unhandled exceptions on plausible inputs, security issues
   (key handling, injection), or anything that would silently produce wrong
   numbers in a trading context. Quote the offending lines.
2. MINORs: edge cases worth handling, misleading comments/naming, dead code.
2b. PONYTAIL pass (simplicity audit — Vinny 2026-10-21: the laziest
   solution that works wins; less code is the feature):
   - Does every added function, class, parameter, or abstraction earn its
     existence? Flag speculative generality: options/config/wrappers built
     for a single use site, or for a future that has not arrived.
   - Is anything re-implemented that this codebase or the Python stdlib
     already provides? Name the existing helper to call instead.
   - Dead code, unused imports/params, unreachable branches, debug
     leftovers: flag for deletion, not improvement.
   - Could the same behavior be a smaller diff? Say how, concretely
     (which lines collapse into what).
   Report these as PONYTAIL items, each with the simpler alternative.
   They count as MINOR-class unless the excess complexity sits on the
   money path (order placement, sizing, P&L, kill switch) or hides a
   correctness risk — then say so explicitly and treat as a BLOCKER.
3. Anything you cannot judge from the diff alone (say what context is missing).

Be concrete and terse. Do not praise. If the diff is clean, say CLEAN and
stop. End with one line: VERDICT: CLEAN | MINOR | BLOCKER.

Diff:
```diff
diff --git a/kalshi_client.py b/kalshi_client.py
index c337e9c..84d969b 100644
--- a/kalshi_client.py
+++ b/kalshi_client.py
@@ -3,9 +3,21 @@
 Auth: Kalshi requires every request to be signed. Message = timestamp_ms + METHOD + path,
 signed with RSA-PSS (SHA256, MGF1-SHA256, max salt) and base64-encoded into headers.
 Docs: https://docs.kalshi.com
+
+Egress (prod only): this VM's direct traffic exits via a proxy pool that
+geolocates to NY / Washington DC, and Kalshi 403s whole market categories
+(Sports, Elections, Politics, ...) for "Washington" sessions. Prod sessions
+therefore route through the California egress tunnel (SSH SOCKS5 via the
+kalshi-egress-1 VM in GCP us-west2 / Los Angeles, systemd unit
+kalshi-egress-tunnel) whenever 127.0.0.1:11080 accepts a connection. If
+the port is closed, prod construction FAILS LOUDLY instead of silently
+falling back to the DC path; set KALSHI_EGRESS_OFF=1 to deliberately use
+the direct path anyway. Demo sessions never use the tunnel.
 """
 import base64
 import json
+import os
+import socket
 import time
 from pathlib import Path
 
@@ -20,6 +32,16 @@ HOSTS = {
 
 KEY_DIR = Path.home() / ".kalshi"
 
+EGRESS_SOCKS = "socks5h://127.0.0.1:11080"
+
+
+def _egress_port_open():
+    try:
+        with socket.create_connection(("127.0.0.1", 11080), timeout=2):
+            return True
+    except OSError:
+        return False
+
 
 class KalshiClient:
     def __init__(self, env="demo", key_id=None, key_path=None):
@@ -33,6 +55,16 @@ class KalshiClient:
             self.private_key = serialization.load_pem_private_key(f.read(), password=None)
         self.session = requests.Session()
         self.session.headers.update({"Content-Type": "application/json"})
+        if env == "prod" and not os.environ.get("KALSHI_EGRESS_OFF"):
+            if _egress_port_open():
+                self.session.proxies = {"http": EGRESS_SOCKS,
+                                        "https": EGRESS_SOCKS}
+            else:
+                raise RuntimeError(
+                    "prod requires the CA egress tunnel (127.0.0.1:11080 "
+                    "not accepting connections); refusing the direct/DC "
+                    "path. Start kalshi-egress-tunnel or set "
+                    "KALSHI_EGRESS_OFF=1 to override deliberately.")
 
     @staticmethod
     def _load_key_id(env):
@@ -74,7 +106,8 @@ class KalshiClient:
 
     # ---- public (no auth needed, but harmless to sign) ----
     def exchange_status(self):
-        r = requests.get(self.base + "/trade-api/v2/exchange/status", timeout=20)
+        r = self.session.get(self.base + "/trade-api/v2/exchange/status",
+                             timeout=20)
         r.raise_for_status()
         return r.json()
 
diff --git a/scanner/egress_proxyconnect.py b/scanner/egress_proxyconnect.py
new file mode 100644
index 0000000..20e7b17
--- /dev/null
+++ b/scanner/egress_proxyconnect.py
@@ -0,0 +1,82 @@
+#!/usr/bin/env python3
+"""ProxyCommand helper for ssh: CONNECT through the platform HTTP proxy.
+
+The sandbox VM can only reach the internet via the HTTP proxy named in the
+HTTPS_PROXY env var (credentials embedded). OpenBSD nc's proxy auth is not
+usable non-interactively, so this does the CONNECT itself: it reads the proxy
+URL from the environment at runtime (never hardcode or log it), issues
+CONNECT <host>:<port> with Basic auth, then relays stdin/stdout raw.
+
+Usage (from ssh):  ProxyCommand="python3 egress_proxyconnect.py %h %p"
+"""
+import base64
+import os
+import select
+import socket
+import sys
+from urllib.parse import unquote, urlparse
+
+
+def main() -> int:
+    host, port = sys.argv[1], int(sys.argv[2])
+    proxy_url = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
+    if not proxy_url:
+        print("egress_proxyconnect: HTTPS_PROXY not set", file=sys.stderr)
+        return 1
+    u = urlparse(proxy_url)
+    sock = socket.create_connection((u.hostname, u.port), timeout=30)
+    lines = [f"CONNECT {host}:{port} HTTP/1.1", f"Host: {host}:{port}"]
+    if u.username:
+        raw = f"{unquote(u.username)}:{unquote(u.password or '')}".encode()
+        lines.append("Proxy-Authorization: Basic "
+                     + base64.b64encode(raw).decode())
+    sock.sendall(("\r\n".join(lines) + "\r\n\r\n").encode())
+    buf = b""
+    while b"\r\n\r\n" not in buf:
+        chunk = sock.recv(4096)
+        if not chunk:
+            print("egress_proxyconnect: proxy closed during CONNECT",
+                  file=sys.stderr)
+            return 1
+        buf += chunk
+    status = buf.split(b"\r\n", 1)[0].decode("latin1")
+    if " 200 " not in status and not status.endswith(" 200"):
+        print(f"egress_proxyconnect: CONNECT refused: {status}",
+              file=sys.stderr)
+        return 1
+    leftover = buf.split(b"\r\n\r\n", 1)[1]
+    if leftover:
+        sys.stdout.buffer.write(leftover)
+        sys.stdout.buffer.flush()
+    # Relay: stdin -> socket, socket -> stdout.
+    sock.setblocking(False)
+    stdin_fd = sys.stdin.buffer.fileno()
+    watched = [sock, stdin_fd]
+    open_stdin = True
+    while True:
+        r, _, _ = select.select(watched, [], [], 60)
+        if not r:
+            continue
+        for fd in r:
+            if fd is sock:
+                data = sock.recv(65536)
+                if not data:
+                    return 0
+                sys.stdout.buffer.write(data)
+                sys.stdout.buffer.flush()
+            else:
+                data = os.read(stdin_fd, 65536)
+                if not data:
+                    if open_stdin:
+                        open_stdin = False
+                        watched.remove(stdin_fd)
+                        try:
+                            sock.shutdown(socket.SHUT_WR)
+                        except OSError:
+                            pass
+                    continue
+                sock.sendall(data)
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/scanner/egress_tunnel.sh b/scanner/egress_tunnel.sh
new file mode 100755
index 0000000..478b055
--- /dev/null
+++ b/scanner/egress_tunnel.sh
@@ -0,0 +1,13 @@
+#!/bin/bash
+# Kalshi egress tunnel: SOCKS5 on 127.0.0.1:11080 via kalshi-egress-1
+# (GCP us-west2, Los Angeles). Run by the kalshi-egress-tunnel systemd unit.
+# HTTPS_PROXY must be in the environment (the unit loads it from
+# /etc/kalshi-egress/proxy.env) for egress_proxyconnect.py to reach the VM.
+HATCH_HOME=/home/hatch
+exec /usr/bin/ssh -N -D 127.0.0.1:11080 -p 443 \
+  -i "$HATCH_HOME/.ssh/id_ed25519" \
+  -o ProxyCommand="$HATCH_HOME/workspace/kalshi/.venv/bin/python $HATCH_HOME/workspace/kalshi/scanner/egress_proxyconnect.py %h %p" \
+  -o ExitOnForwardFailure=yes \
+  -o ServerAliveInterval=30 -o ServerAliveCountMax=3 \
+  -o StrictHostKeyChecking=accept-new -o BatchMode=yes \
+  hatch@34.102.110.135

```


## Review

### 1. BLOCKERs

1. **`kalshi_client.py` — `self.session.proxies` is silently overridden by `HTTPS_PROXY` in the environment (`trust_env=True`):**
   ```python
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})
        if env == "prod" and not os.environ.get("KALSHI_EGRESS_OFF"):
            if _egress_port_open():
                self.session.proxies = {"http": EGRESS_SOCKS,
                                        "https": EGRESS_SOCKS}
   ```
   As noted in `egress_proxyconnect.py`, this VM has `HTTPS_PROXY` set in the environment. In `requests.Session.merge_environment_settings()`, when `self.trust_env` is `True` (the default), `env_proxies` from `os.environ` are inserted into the per-request `proxies` dict *before* calling `merge_setting(proxies, self.proxies)`, which gives `HTTPS_PROXY` higher precedence than `self.session.proxies`. As a result, `KalshiClient(env="prod")` will check that port 11080 is open, set `self.session.proxies`, and then **silently route every prod request through the NY/DC `HTTPS_PROXY` anyway**.
   *Fix:* Set `self.session.trust_env = False` when enabling `EGRESS_SOCKS`.

2. **`scanner/egress_proxyconnect.py` — `sock.sendall()` on a non-blocking socket crashes the SSH tunnel with `BlockingIOError`:**
   ```python
    sock.setblocking(False)
    ...
                sock.sendall(data)
   ```
   `sock.setblocking(False)` sets the socket timeout to `0.0`. In CPython, `socket.sendall()` on a non-blocking socket does not wait for writability; as soon as the kernel send buffer cannot accept the entire write immediately, `send()` returns `EAGAIN`/`EWOULDBLOCK` and `sendall()` raises an unhandled `BlockingIOError` (potentially after a partial write), killing the SSH `ProxyCommand` and dropping all active SOCKS5 connections. `sock.recv(65536)` can also raise `BlockingIOError` on a spurious `select` wakeup.
   *Fix:* Use `sock.settimeout(None)` (blocking mode) instead of `sock.setblocking(False)` after the `CONNECT` handshake completes. `sock.recv(65536)` after `select` will still return immediately with available bytes, and `sock.sendall(data)` will block until flushed instead of crashing.

---

### 2. MINORs

1. **`kalshi_client.py` — `KALSHI_EGRESS_OFF=0` disables egress:**
   ```python
        if env == "prod" and not os.environ.get("KALSHI_EGRESS_OFF"):
   ```
   If an operator or unit file sets `KALSHI_EGRESS_OFF=0` or `KALSHI_EGRESS_OFF=false`, `os.environ.get(...)` returns a non-empty (truthy) string, bypassing the tunnel. Check `os.environ.get("KALSHI_EGRESS_OFF") != "1"` (or `not in ("1", "true", "yes")`).

2. **`scanner/egress_tunnel.sh` — `StrictHostKeyChecking=accept-new` across an untrusted proxy:**
   ```bash
     -o StrictHostKeyChecking=accept-new -o BatchMode=yes \
     hatch@34.102.110.135
   ```
   If `~/.ssh/known_hosts` is missing or rotated, `accept-new` will blindly trust whatever host key the proxy presents for `34.102.110.135`. Pin the host key in a committed `known_hosts` file and use `StrictHostKeyChecking=yes -o UserKnownHostsFile=...`.

---

### 2b. PONYTAIL pass

1. **`scanner/egress_proxyconnect.py` — unnecessary timeout spin in `select.select`:**
   ```python
        r, _, _ = select.select(watched, [], [], 60)
        if not r:
            continue
   ```
   Waking up every 60s just to `continue` does nothing (`ssh` already handles keepalives via `ServerAliveInterval=30`). Pass no timeout (`select.select(watched, [], [])`) and drop `if not r: continue` (3 lines -> 1 line).

2. **`scanner/egress_proxyconnect.py` — `open_stdin` boolean flag is redundant:**
   ```python
    watched = [sock, stdin_fd]
    open_stdin = True
   ```
   Once `stdin_fd` is removed from `watched`, `select` will never return `stdin_fd` again unless both `sock` and `stdin_fd` were ready in the same `select` call (and each appears at most once in `r`). Collapse the `if open_stdin:` guard into `watched.remove(stdin_fd)` + `sock.shutdown(socket.SHUT_WR)`.

---

### 3. Cannot judge from the diff alone

1. **Other `requests.*` calls in `kalshi_client.py`:** `exchange_status()` was changed from `requests.get(...)` to `self.session.get(...)`. Cannot verify whether all other methods in `KalshiClient` already use `self.session` rather than module-level `requests.*` (or a separate WebSocket client that ignores `self.session.proxies`).
2. **`PySocks` dependency:** `socks5h://` in `requests` requires `PySocks` (`requests[socks]`) installed in the runtime venv. Because `_egress_port_open()` only tests raw TCP connectivity, a missing `PySocks` package will not fail in `__init__`—it will raise `requests.exceptions.InvalidSchema: Missing dependencies for SOCKS support` on the first API call.
3. **Process environment of `KalshiClient` vs `egress_tunnel.sh`:** The comment in `egress_tunnel.sh` notes the systemd unit loads `HTTPS_PROXY` from `/etc/kalshi-egress/proxy.env`, while `egress_proxyconnect.py` states the sandbox VM can only reach the internet via `HTTPS_PROXY`. Cannot see whether trading processes also inherit `HTTPS_PROXY` in prod (which triggers Blocker #1).

VERDICT: BLOCKER

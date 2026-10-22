# Code review — ca-egress-fix2 (2026-10-22)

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
index c337e9c..ecb7b66 100644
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
@@ -33,6 +55,20 @@ class KalshiClient:
             self.private_key = serialization.load_pem_private_key(f.read(), password=None)
         self.session = requests.Session()
         self.session.headers.update({"Content-Type": "application/json"})
+        if env == "prod" and os.environ.get("KALSHI_EGRESS_OFF") != "1":
+            if _egress_port_open():
+                # trust_env=False is load-bearing: with it True, requests
+                # lets the HTTPS_PROXY env var override session.proxies
+                # and prod traffic silently exits via the DC proxy pool.
+                self.session.trust_env = False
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
@@ -74,7 +110,8 @@ class KalshiClient:
 
     # ---- public (no auth needed, but harmless to sign) ----
     def exchange_status(self):
-        r = requests.get(self.base + "/trade-api/v2/exchange/status", timeout=20)
+        r = self.session.get(self.base + "/trade-api/v2/exchange/status",
+                             timeout=20)
         r.raise_for_status()
         return r.json()
 
diff --git a/scanner/egress_proxyconnect.py b/scanner/egress_proxyconnect.py
new file mode 100644
index 0000000..7ec67bf
--- /dev/null
+++ b/scanner/egress_proxyconnect.py
@@ -0,0 +1,79 @@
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
+    # Relay: stdin -> socket, socket -> stdout. Keep the socket BLOCKING
+    # (sendall on a non-blocking socket can die with BlockingIOError);
+    # select() says when a recv will return immediately.
+    sock.settimeout(None)
+    stdin_fd = sys.stdin.buffer.fileno()
+    watched = [sock, stdin_fd]
+    while True:
+        r, _, _ = select.select(watched, [], [])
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
+                    watched.remove(stdin_fd)
+                    try:
+                        sock.shutdown(socket.SHUT_WR)
+                    except OSError:
+                        pass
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

None.

### 2. MINORs

* **Orphan hang / `BrokenPipeError` on SSH disconnect (`scanner/egress_proxyconnect.py:66-75`):**
  ```python
            else:
                data = os.read(stdin_fd, 65536)
                if not data:
                    watched.remove(stdin_fd)
                    try:
                        sock.shutdown(socket.SHUT_WR)
                    except OSError:
                        pass
                    continue
  ```
  `ssh` only closes `ProxyCommand`'s `stdin` when the SSH session itself is terminating (e.g., when `ServerAliveCountMax=3` fires on a blackholed connection, or `ExitOnForwardFailure=yes` aborts startup). Keeping the process alive waiting on `select.select([sock], [], [])` after `stdin` EOF means:
  1. On a dead/half-open proxy connection, `sock` never receives a FIN, so `egress_proxyconnect.py` hangs until killed externally or TCP retransmits expire (~15 min).
  2. If `sock` subsequently receives data after `ssh` has closed the pipe, `sys.stdout.buffer.write(data)` / `flush()` (lines 64–65) raises an unhandled `BrokenPipeError`.
  Return `0` immediately when `not data` on `stdin_fd`.

* **Unbounded write block on stalled proxy connection (`scanner/egress_proxyconnect.py:51-54`):**
  ```python
    # Relay: stdin -> socket, socket -> stdout. Keep the socket BLOCKING
    # (sendall on a non-blocking socket can die with BlockingIOError);
    # select() says when a recv will return immediately.
    sock.settimeout(None)
  ```
  The comment confuses `settimeout(0)` (non-blocking, raises `BlockingIOError`) with `settimeout(30)` (blocking with timeout). `select.select()` already guarantees `sock.recv()` won't block, while leaving the 30s timeout in place prevents `sock.sendall()` from blocking forever if the TCP send window fills on a stalled proxy connection. Delete `sock.settimeout(None)`.

* **Loose HTTP status check (`scanner/egress_proxyconnect.py:42-43`):**
  ```python
    status = buf.split(b"\r\n", 1)[0].decode("latin1")
    if " 200 " not in status and not status.endswith(" 200"):
  ```
  Matches `" 200 "` anywhere in the status line (e.g., reason phrase). Check the status code token directly: `parts = status.split(); if len(parts) < 2 or parts[1] != "200":`.

* **Unbounded header buffer (`scanner/egress_proxyconnect.py:35-41`):**
  `while b"\r\n\r\n" not in buf:` will accumulate indefinitely if the proxy streams garbage without a header terminator. Cap `len(buf)` (e.g., 64 KB).

* **`HTTPS_PROXY` without explicit port (`scanner/egress_proxyconnect.py:26-27`):**
  `u.port` is `None` if `HTTPS_PROXY` omits `:port`, causing `socket.create_connection((u.hostname, u.port))` to fail with a `TypeError`/`gaierror`. Use `u.port or (443 if u.scheme == "https" else 80)`.

* **Host key verification (`scanner/egress_tunnel.sh:12`):**
  `-o StrictHostKeyChecking=accept-new` over an untrusted HTTP proxy trusts whatever key is presented if `known_hosts` is missing or wiped. Since this connects to a single static VM (`34.102.110.135`), pre-populate `known_hosts` and use `StrictHostKeyChecking=yes`.

### 2b. PONYTAIL pass

* **`scanner/egress_proxyconnect.py:68-74` — unnecessary half-close state machine:**
  Collapsing the `if not data:` branch on `stdin_fd` to `return 0` removes `watched` mutation and `sock.shutdown`:
  ```python
            else:
                data = os.read(stdin_fd, 65536)
                if not data:
                    return 0
                sock.sendall(data)
  ```
* **`kalshi_client.py:35-43` — duplicated host/port literal:**
  `127.0.0.1` and `11080` are specified in both `EGRESS_SOCKS` and `_egress_port_open()`. Define `EGRESS_HOST, EGRESS_PORT = "127.0.0.1", 11080` once and derive `EGRESS_SOCKS = f"socks5h://{EGRESS_HOST}:{EGRESS_PORT}"`.

### 3. Cannot judge from the diff alone

* **Other `requests.*` calls bypassing `self.session`:** `exchange_status()` was fixed to use `self.session.get` instead of `requests.get`. Any remaining direct `requests.get`/`post`/`delete` or WebSocket connections in the rest of `kalshi_client.py` or `scanner/` will still use `HTTPS_PROXY` (DC egress) instead of the SOCKS5 tunnel.
* **`PySocks` dependency:** `requests` requires `PySocks` (`requests[socks]`) installed in `.venv` for `socks5h://` URLs; without it, construction succeeds (`_egress_port_open()` passes) and the first HTTP call raises `InvalidSchema: Missing dependencies for SOCKS support`.
* **Systemd unit configuration:** Cannot verify whether `kalshi-egress-tunnel.service` sets `Restart=always` and a short `RestartSec` so prod trading recovers automatically when `ssh` exits on `ServerAliveCountMax` or `ExitOnForwardFailure`.

VERDICT: MINOR

# Code review — ca-egress-final (2026-10-22)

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
index c337e9c..05ad493 100644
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
 
@@ -20,6 +32,17 @@ HOSTS = {
 
 KEY_DIR = Path.home() / ".kalshi"
 
+EGRESS_HOST, EGRESS_PORT = "127.0.0.1", 11080
+EGRESS_SOCKS = f"socks5h://{EGRESS_HOST}:{EGRESS_PORT}"
+
+
+def _egress_port_open():
+    try:
+        with socket.create_connection((EGRESS_HOST, EGRESS_PORT), timeout=2):
+            return True
+    except OSError:
+        return False
+
 
 class KalshiClient:
     def __init__(self, env="demo", key_id=None, key_path=None):
@@ -33,6 +56,20 @@ class KalshiClient:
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
@@ -74,7 +111,8 @@ class KalshiClient:
 
     # ---- public (no auth needed, but harmless to sign) ----
     def exchange_status(self):
-        r = requests.get(self.base + "/trade-api/v2/exchange/status", timeout=20)
+        r = self.session.get(self.base + "/trade-api/v2/exchange/status",
+                             timeout=20)
         r.raise_for_status()
         return r.json()
 
diff --git a/scanner/egress_proxyconnect.py b/scanner/egress_proxyconnect.py
new file mode 100644
index 0000000..f5c19ef
--- /dev/null
+++ b/scanner/egress_proxyconnect.py
@@ -0,0 +1,81 @@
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
+    proxy_port = u.port or (443 if u.scheme == "https" else 80)
+    sock = socket.create_connection((u.hostname, proxy_port), timeout=30)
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
+        if len(buf) > 65536:
+            print("egress_proxyconnect: proxy response header too large",
+                  file=sys.stderr)
+            return 1
+    status = buf.split(b"\r\n", 1)[0].decode("latin1")
+    parts = status.split()
+    if len(parts) < 2 or parts[1] != "200":
+        print(f"egress_proxyconnect: CONNECT refused: {status}",
+              file=sys.stderr)
+        return 1
+    leftover = buf.split(b"\r\n\r\n", 1)[1]
+    if leftover:
+        sys.stdout.buffer.write(leftover)
+        sys.stdout.buffer.flush()
+    # Relay: stdin -> socket, socket -> stdout. The socket keeps the 30s
+    # timeout from create_connection: sendall then fails loudly on a
+    # stalled connection instead of hanging forever or dying with
+    # BlockingIOError, and select() says when a recv returns immediately.
+    # stdin EOF means ssh is done with us: exit.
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
+                    return 0
+                sock.sendall(data)
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/scanner/egress_tunnel.sh b/scanner/egress_tunnel.sh
new file mode 100755
index 0000000..3272cd2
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
+  -o StrictHostKeyChecking=yes -o BatchMode=yes \
+  hatch@34.102.110.135

```


## Review

### 1. BLOCKERs
None.

### 2. MINORs
- **`scanner/egress_proxyconnect.py:27-28` — broken `https://` proxy branch:**
  ```python
  proxy_port = u.port or (443 if u.scheme == "https" else 80)
  sock = socket.create_connection((u.hostname, proxy_port), timeout=30)
  ```
  Line 27 selects port 443 when `u.scheme == "https"`, but line 28 opens a plaintext TCP socket without `ssl.wrap_socket`. If `HTTPS_PROXY` ever uses an `https://` scheme (TLS-to-proxy), the `CONNECT` handshake will be sent in cleartext to a TLS port and fail/hang. Either wrap with `ssl.create_default_context()` when `u.scheme == "https"` or drop the `u.scheme == "https"` fallback.

- **`kalshi_client.py:9-15` — misleading docstring vs behavior:**
  ```python
  Prod sessions therefore route through the California egress tunnel ...
  whenever 127.0.0.1:11080 accepts a connection. If the port is closed,
  prod construction FAILS LOUDLY...
  ```
  "Whenever 127.0.0.1:11080 accepts a connection" implies conditional routing, but the next sentence (and code) makes the tunnel mandatory for prod unless `KALSHI_EGRESS_OFF=1`. Also, `_egress_port_open()` only checks TCP port 11080 at `__init__` time: if `kalshi-egress-tunnel` is mid-restart for 1–2s when a process constructs `KalshiClient("prod")`, initialization crashes with `RuntimeError` even though setting `trust_env = False` and `proxies = EGRESS_SOCKS` already prevents any fallback to the DC proxy.

- **`scanner/egress_tunnel.sh:9` — tunnel coupled to workspace `.venv`:**
  ```bash
  -o ProxyCommand="$HATCH_HOME/workspace/kalshi/.venv/bin/python $HATCH_HOME/workspace/kalshi/scanner/egress_proxyconnect.py %h %p"
  ```
  `egress_proxyconnect.py` uses only the stdlib (and its own docstring specifies `python3`). Pointing the systemd tunnel at `.venv/bin/python` means recreating or moving `.venv` breaks the host's SSH tunnel; use `/usr/bin/python3`.

### 2b. PONYTAIL pass
- **`kalshi_client.py:39-44, 59-72` — `_egress_port_open()` is redundant with `session.proxies` + `trust_env = False`:**
  Setting `self.session.trust_env = False` and `self.session.proxies = {"http": EGRESS_SOCKS, "https": EGRESS_SOCKS}` already guarantees prod requests never fall back to `HTTPS_PROXY`/DC and fail loudly (`requests.exceptions.ConnectionError`) whenever port `11080` is down — both at startup and mid-run if the tunnel drops later. `_egress_port_open()` only checks once at `__init__` and opens/closes an empty connection to `ssh -D` on every client instantiation.
  Collapse lines 19, 35–44, and 59–72 into:
  ```python
  EGRESS_SOCKS = "socks5h://127.0.0.1:11080"
  ...
  if env == "prod" and os.environ.get("KALSHI_EGRESS_OFF") != "1":
      self.session.trust_env = False
      self.session.proxies = {"http": EGRESS_SOCKS, "https": EGRESS_SOCKS}
  ```
  (If fail-at-construction before any request is specifically desired, keep `_egress_port_open()`, otherwise delete.)

- **`kalshi_client.py:113-116` — `exchange_status` duplicates `self._get`:**
  ```python
  def exchange_status(self):
      r = self.session.get(self.base + "/trade-api/v2/exchange/status",
                           timeout=20)
      r.raise_for_status()
      return r.json()
  ```
  As the comment right above it notes (`# ---- public (no auth needed, but harmless to sign) ----`), this can just call `return self._get("/trade-api/v2/exchange/status")` like the other methods on `KalshiClient`.

### 3. Cannot judge from the diff alone
- **Other direct `requests.*` or WebSocket calls:** `exchange_status` was previously calling `requests.get(...)` directly instead of `self.session`, which would bypass both `self.session.proxies` and `self.session.trust_env = False` (silently routing through `HTTPS_PROXY` in DC). Cannot see the rest of `kalshi_client.py` or `scanner/` to verify no other HTTP or WebSocket calls bypass `self.session`.
- **`PySocks` dependency:** `socks5h://` in `requests` requires `PySocks` (`requests[socks]`) installed in the runtime environment; dependency manifests are not in the diff.
- **Systemd unit & host configuration:** The referenced `kalshi-egress-tunnel.service`, `/etc/kalshi-egress/proxy.env`, and `~hatch/.ssh/known_hosts` (required by `StrictHostKeyChecking=yes` with `BatchMode=yes`) are outside the diff.

VERDICT: MINOR

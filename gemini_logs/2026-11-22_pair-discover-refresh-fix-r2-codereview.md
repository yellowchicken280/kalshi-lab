# Code review — pair-discover-refresh-fix-r2 (2026-11-22)

- model: gemini-4-carbon
- thinking: low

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
diff --git a/scanner/pmus_markets.py b/scanner/pmus_markets.py
index 86c77d1..f6d3b1d 100644
--- a/scanner/pmus_markets.py
+++ b/scanner/pmus_markets.py
@@ -24,8 +24,10 @@ Commands:
 """
 import json
 import random
+import subprocess
 import sys
 import time
+import urllib.error
 import urllib.parse
 import urllib.request
 from datetime import datetime, timezone
@@ -53,6 +55,32 @@ def _get(params, retries=5):
         except Exception as e:
             last = e
             time.sleep(min(10.0, 1.0 * 2 ** i) + random.uniform(0, 0.5))
+    # 2026-11-22: pair_discover --refresh failed twice with IncompleteRead
+    # on this endpoint — urllib truncations can persist across all 5 retries
+    # on this VM (same quirk as the Odds API, Oct 4-6, and this gateway at
+    # ~9MB on 2026-10-22). curl fetches the same payload fine, so fall back
+    # to one curl attempt before giving up (no curl-side retries: urllib
+    # already retried 5x, and one attempt keeps the worst case at the
+    # 60s --max-time, inside the 70s subprocess timeout). HTTP errors
+    # (4xx/5xx) are NOT retried via curl — a status error is a server
+    # answer, not a truncated read. The URL carries no credentials (public
+    # endpoint; limit/offset/orderBy only), so passing it to curl is safe.
+    # Design matches the lab's two existing curl fallbacks
+    # (clv_tracker.get_json, market_index.fetch_json_curl); there is no
+    # shared HTTP helper to reuse (a dozen modules each own a fetcher).
+    if isinstance(last, urllib.error.HTTPError):
+        raise last
+    try:
+        p = subprocess.run(
+            ["curl", "-sSf", "-g", "--max-time", "60",
+             "-H", "Accept: application/json",
+             "-H", "User-Agent: kalshi-lab-pmus/1 (research)", "--", url],
+            capture_output=True, text=True, timeout=70)
+        if p.returncode == 0 and p.stdout.strip():
+            return json.loads(p.stdout)
+        last = RuntimeError(f"curl exit {p.returncode}: {p.stderr[:200]}")
+    except Exception as e:
+        last = e
     raise last
 
 

```


## Review

### 1. BLOCKERs

* **Unhandled `TypeError` if `retries <= 0`:**
  ```python
      if isinstance(last, urllib.error.HTTPError):
          raise last
  ...
      raise last
  ```
  If `retries=0` is ever passed (or `last` is initialized to `None`), `last` is either unbound (`UnboundLocalError`) or `None` (`TypeError: exceptions must derive from BaseException`), though `curl` would run first and overwrite `last` if `last = None`—unless `curl` isn't reached or succeeds. Verify `last` initialization above line 55.

* **Missing `--compressed` or encoding handling vs. `urllib` / silent `UnicodeDecodeError` risk:**
  ```python
          p = subprocess.run(
              ["curl", "-sSf", "-g", "--max-time", "60",
               "-H", "Accept: application/json",
               "-H", "User-Agent: kalshi-lab-pmus/1 (research)", "--", url],
              capture_output=True, text=True, timeout=70)
  ```
  `text=True` decodes stdout/stderr using the system locale encoding (which can be `ASCII` or `ANSI_X3.4-1968` under cron/systemd without `LANG`/`LC_ALL` set), whereas JSON is UTF-8. A ~9MB market payload containing non-ASCII characters (accents, curly quotes in Polymarket descriptions) will raise `UnicodeDecodeError` inside `subprocess.run`, get caught by `except Exception as e:`, and fail every time under cron. Pass `encoding="utf-8", errors="replace"` (or capture bytes and pass `p.stdout` directly to `json.loads(p.stdout)`, which natively accepts UTF-8 `bytes` in Python 3.6+).

---

### 2. MINORs

* **Original `urllib` exception is lost when `curl` also fails:**
  ```python
          last = RuntimeError(f"curl exit {p.returncode}: {p.stderr[:200]}")
      except Exception as e:
          last = e
      raise last
  ```
  Overwriting `last` discards the `IncompleteRead` / `URLError` context from the 5 `urllib` attempts. Use `raise RuntimeError(...) from last` (or include `last` in the message) so debugging network outages shows both failure modes.

* **Sleep on final `urllib` failure before falling through to `curl`:**
  ```python
          except Exception as e:
              last = e
              time.sleep(min(10.0, 1.0 * 2 ** i) + random.uniform(0, 0.5))
  ```
  On `HTTPError` (e.g., 404 or 400), the loop retries 5 times with ~31s total backoff and then immediately raises `last` without even trying `curl`. And on `IncompleteRead`, it sleeps an extra 10s after the 5th attempt right before calling `curl`.

* **Redirects not followed in `curl` (`-L` missing):**
  `urllib.request.urlopen` follows 301/302/307/308 redirects by default; `curl` without `-L` returns exit 0 with an empty or HTML redirect body, causing `json.loads` to fail or `p.stdout.strip()` to be falsy (`curl exit 0: `). Add `-L` if `urllib` was previously relying on redirect following.

---

### 2b. PONYTAIL pass

* **Dual HTTP stacks inside `_get` (~45 lines across `urllib` + `curl`):**
  If `urllib` chronically truncates ~9MB payloads on this VM ("persists across all 5 retries... curl fetches the same payload fine"), running 5 broken `urllib` attempts + ~31s of sleep before calling `curl` is pure ceremony. Either:
  1. Replace the entire `urllib` loop in `_get` with `curl --retry 4 --retry-max-time 60 -sSfL` (~10 lines total, deleting `urllib.request`, `urllib.error`, `random`, `time` if unused elsewhere), **or**
  2. Fix why `urllib` hits `IncompleteRead` (usually stale keep-alive connections or broken chunked-encoding proxies: sending `Connection: close` or `Accept-Encoding: gzip` often eliminates it completely in 1 line).
* **Shared helper explicitly noted as duplicated across 3+ modules:**
  The 13-line comment notes `clv_tracker.get_json` and `market_index.fetch_json_curl` already have the exact same `curl` wrapper. A third copy with slightly different flags (`encoding` bug above) is how subtle bugs multiply; importing `market_index.fetch_json_curl` (or extracting 10 lines once) avoids maintaining three `subprocess` wrappers.
* **Bytes vs. `text=True`:**
  Dropping `text=True` lets `json.loads(p.stdout)` parse bytes directly (faster on 9MB payloads, zero locale bug, one fewer kwarg):
  ```python
  if p.returncode == 0 and p.stdout:
      return json.loads(p.stdout)
  ```

---

### 3. Missing context

* **Lines 35–55 of `_get`:** Cannot see how `url` is constructed (confirming no secrets/headers exist on the `urllib.request.Request` object that `curl` omits, e.g., custom headers or timeouts), how `last` is initialized, or whether `pmus_markets.py` runs under cron/systemd without UTF-8 locale env vars.
* **Callers of `_get`:** Cannot tell if this sits strictly on offline research/discovery (`pair_discover --refresh`) or is imported by a live trading loop where blocking up to ~105s (`31s` backoff + `5 * urllib_timeout` + `70s` curl) stalls heartbeats/orders.

VERDICT: BLOCKER

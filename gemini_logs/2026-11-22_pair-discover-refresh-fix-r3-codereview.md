# Code review — pair-discover-refresh-fix-r3 (2026-11-22)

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
index 86c77d1..ee24ce9 100644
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
@@ -52,7 +54,41 @@ def _get(params, retries=5):
                 return json.loads(r.read().decode())
         except Exception as e:
             last = e
-            time.sleep(min(10.0, 1.0 * 2 ** i) + random.uniform(0, 0.5))
+            if i < retries - 1:
+                time.sleep(min(10.0, 1.0 * 2 ** i) + random.uniform(0, 0.5))
+    if last is None:  # retries <= 0: no urllib attempt ran
+        raise RuntimeError("pmus_markets._get called with retries<=0")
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
+    # stdout is captured as bytes and parsed by json.loads (UTF-8
+    # natively): text=True would decode with the cron locale and break on
+    # non-ASCII descriptions.
+    if isinstance(last, urllib.error.HTTPError):
+        raise last
+    try:
+        p = subprocess.run(
+            ["curl", "-sSfL", "-g", "--max-time", "60",
+             "-H", "Accept: application/json",
+             "-H", "User-Agent: kalshi-lab-pmus/1 (research)", "--", url],
+            capture_output=True, timeout=70)
+        if p.returncode == 0 and p.stdout.strip():
+            return json.loads(p.stdout)
+        err = p.stderr.decode("utf-8", "replace")[:200]
+        last = RuntimeError(f"curl exit {p.returncode}: {err} "
+                            f"(urllib failed first: {last!r})")
+    except Exception as e:
+        last = e
     raise last
 
 

```


## Review

1. BLOCKERs:
- Curl argument / SSRF-like option injection if `url` starts with `-`: No, `--` is present before `url`! Wait: let's check curl `--` behavior and URL format. `url` comes from `_get(params)` which presumably builds a full `https://...` URL, and `--` stops curl option parsing. Not an issue.
- Check exception handling & control flow:
  - What if `json.loads(p.stdout)` raises `json.JSONDecodeError` (which is a subclass of `ValueError` -> `Exception`)? It gets caught by `except Exception as e: last = e`, discarding the original `urllib` error context (unlike the non-zero returncode path which preserves `(urllib failed first: {last!r})`). That's minor, not a trading bug.
  - What if `p.returncode == 0` and `not p.stdout.strip()` (empty 200 response)? `err` is empty, raises `RuntimeError("curl exit 0:  (urllib failed first: ...)")` — safe (raises rather than returning empty/wrong data).
  - None. No BLOCKERs.

2. MINORs:
- `except Exception as e: last = e` (lines 90-91) overwrites the original `urllib` exception `last` on `TimeoutExpired`, `FileNotFoundError` (curl missing), or `JSONDecodeError`, losing the root-cause `urllib` error that the `RuntimeError` branch carefully preserved. Use `raise e from last` or include `last` in the message.
- Note on why `urllib` failed with `IncompleteRead` at ~9MB: Python's `urllib.request` sends `Accept-Encoding: identity` whereas `curl` without `--compressed` also sends no `Accept-Encoding` (or uses HTTP/2 multiplexing over TLS via nghttp2, avoiding HTTP/1.1 chunked framing bugs on middleboxes/gateways). Worth noting only if `--compressed` would speed up a 9MB fetch, though omitting it is fine if the server doesn't require it.

2b. PONYTAIL pass:
- **Replaces urllib instead of wrapping it**: If `urllib` reliably hits `IncompleteRead` across 5 retries on this VM (~31s of sleeps + 5 failed ~9MB downloads before `curl` even runs), keeping 30 lines of `urllib` + fallback instead of just calling `curl` (like `market_index.fetch_json_curl` mentioned in the comment) doubles the code paths in `_get` and wastes ~30s+ of bandwidth/time every time the gateway truncates. If `curl` works on this endpoint, `_get` can just run `curl` inside the retry loop (collapsing the `urllib` block + 35-line fallback into ~15 lines total).
- **Third copy of the curl JSON fetcher**: The comment notes `clv_tracker.get_json` and `market_index.fetch_json_curl` already implement this exact pattern ("there is no shared HTTP helper to reuse"). Three copies is the threshold where extracting or importing `fetch_json_curl` beats pasting a third subprocess wrapper + 16-line justification comment.
- **Dead defensive branch**: `if last is None: raise RuntimeError("pmus_markets._get called with retries<=0")` (lines 59-60) guards a private helper `_get(params, retries=5)` against a caller passing `retries<=0`. Unless an existing caller passes a variable `retries`, delete it (previously `NameError: local variable 'last' referenced before assignment` would already crash loudly if `retries<=0`).

3. Missing context (cannot judge from diff alone):
- Lines 35-55 of `scanner/pmus_markets.py`: how `url` is constructed, what headers/timeout `urllib` uses (e.g., whether `User-Agent` and `Accept` match the ones hardcoded in the `curl` command, and whether `url` is guaranteed to be `https://` so `-L` cannot be redirected to `file://` or plain `http://` — curl allows `http`/`https` redirects by default on modern curl, or `--proto =https` could enforce TLS).
- All call sites of `_get`: whether `retries` is ever passed dynamically, and whether callers catch specific `urllib.error.URLError` types that will now receive `RuntimeError` or `subprocess.TimeoutExpired` instead.

VERDICT: MINOR

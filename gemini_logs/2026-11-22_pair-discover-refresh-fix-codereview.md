# Code review — pair-discover-refresh-fix (2026-11-22)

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
index 86c77d1..7754c27 100644
--- a/scanner/pmus_markets.py
+++ b/scanner/pmus_markets.py
@@ -22,10 +22,12 @@ Commands:
   census              FULL offset-paged census of open markets (manual only;
                       200k+ markets, throttled, several minutes)
 """
+import http.client
 import json
 import random
 import sys
 import time
+import urllib.error
 import urllib.parse
 import urllib.request
 from datetime import datetime, timezone
@@ -53,6 +55,27 @@ def _get(params, retries=5):
         except Exception as e:
             last = e
             time.sleep(min(10.0, 1.0 * 2 ** i) + random.uniform(0, 0.5))
+    # 2026-11-22: pair_discover --refresh failed twice with IncompleteRead
+    # on this endpoint — urllib truncations can persist across all 5 retries
+    # on this VM (same quirk as the Odds API, Oct 4-6, and this gateway at
+    # ~9MB on 2026-10-22). curl fetches the same payload fine, so fall back
+    # to it before giving up. HTTP errors (4xx/5xx) are NOT retried via
+    # curl — a status error is a server answer, not a truncated read.
+    if isinstance(last, urllib.error.HTTPError):
+        raise last
+    try:
+        import subprocess
+        p = subprocess.run(
+            ["curl", "-sf", "--retry", "3", "--retry-all-errors",
+             "--retry-delay", "2", "--max-time", "60",
+             "-H", "Accept: application/json",
+             "-H", "User-Agent: kalshi-lab-pmus/1 (research)", url],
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

* **Unhandled `TimeoutExpired` hangs or crashes improperly**:
  ```python
  p = subprocess.run(
      ["curl", "-sf", "--retry", "3", "--retry-all-errors",
       "--retry-delay", "2", "--max-time", "60",
       ...],
      capture_output=True, text=True, timeout=70)
  ```
  `--max-time 60` in `curl` applies *per attempt*, not across all retries. With `--retry 3` and `--retry-delay 2`, `curl` can legitimately run for up to `4 * 60 + 3 * 2 = 246` seconds on a stalled/slow server. `subprocess.run(..., timeout=70)` will forcibly kill `curl` mid-retry on attempt #2 and raise `subprocess.TimeoutExpired` (killing a retry that might have succeeded, or taking 70s extra after 5 failed `urllib` attempts). Either pass `--max-time 15` per attempt, remove `curl`'s internal retries (since you already retried 5 times), or adjust `timeout` to match worst-case `4 * max_time + delays`.

* **Potential `TypeError: exceptions must derive from BaseException` on `retries <= 0`**:
  ```python
  if isinstance(last, urllib.error.HTTPError):
      raise last
  ```
  If a caller passes `retries=0` (and `last` was initialized to `None` before the loop), `if isinstance(last, ...)` evaluates to `False`, `curl` runs, and if `curl` were bypassed or if you check how `last` is initialized, verify `last` is guaranteed to be an `Exception` instance. (More importantly: if `urllib` failed with `IncompleteRead`, `curl` then fails, `last` becomes `RuntimeError("curl exit 22: ")` because `-s` without `-S` suppresses `stderr`! You lose the original `IncompleteRead` traceback AND get an empty `stderr` string from `curl`). Add `-S` (`-sS` instead of `-sf`, i.e. `-sSf`) so `p.stderr` actually contains the curl error message instead of `""`.

* **`url` argument injection into `curl` (`-K` / config / flag injection if `url` starts with `-` or contains `{}`/`[]` globbing)**:
  ```python
  ["curl", "-sf", ..., url]
  ```
  1. `curl` treats `{...}` and `[...]` in URLs as URL globbing patterns by default! If `params` ever contains `[` or `]` or `{` or `}` unencoded (or if `urllib.parse.urlencode(..., safe=...)` left brackets), `curl` will fail with a globbing error (`exit 3`) or expand the URL into multiple requests concatenated into `p.stdout`, causing `json.loads(p.stdout)` to fail with `Extra data`. Always pass `-g` (`--globoff`) to `curl` when passing programmatic URLs, and `--` before `url`.

### 2. MINORs

* **Silent `stderr` on curl failure**: `-sf` suppresses all error output (`-s` = silent), so `f"curl exit {p.returncode}: {p.stderr[:200]}"` will always format `p.stderr` as empty `""`. Use `-sSf` (`--silent --show-error --fail`).
* **Comment contradicts flags**:
  ```python
  # HTTP errors (4xx/5xx) are NOT retried via curl — a status error is a server answer
  ...
  ["curl", "-sf", "--retry", "3", "--retry-all-errors", ...]
  ```
  If `urllib` fails with a timeout/truncation, and then the server starts returning `404` or `429` or `500`, `--retry-all-errors` forces `curl` to retry 4xx/5xx errors 3 more times anyway. Drop `--retry-all-errors` (standard `--retry` already retries transient network/5xx/429 errors and skips permanent 4xx) or drop `--retry` in curl altogether.

### 2b. PONYTAIL pass

* **Dead import**:
  ```python
  +import http.client
  ```
  `http.client` is added in the imports and never referenced anywhere in the diff. Delete it. (Presumably left over from an aborted `except http.client.IncompleteRead:` attempt.)
* **Inline import**: `import subprocess` is inside `_get` while all other stdlib modules are imported at top of file. Move to top-level or replace the whole mechanism.
* **Subprocess `curl` to work around Python `urllib` HTTP/1.1 connection / compression quirks**:
  `urllib.request` famously triggers `IncompleteRead` on large payloads behind Cloudflare/gateways due to broken keep-alive / chunked encoding handling in `http.client` (or missing `Connection: close` / `requests` / `httpx`). Before shelling out to a `curl` binary with 12 CLI flags:
  1. If `requests` or `httpx` or `pycurl` is already in the lab's virtualenv (check other files in the repo, especially the Odds API file mentioned in the comment: *"same quirk as the Odds API, Oct 4-6"*), reuse the exact helper already built for the Odds API instead of copy-pasting a second ad-hoc `curl` fallback!
  2. If `curl` really is the standard lab workaround, eliminate `urllib` here completely and just call `curl -sSfg --max-time 60 ...` directly in `_get`, cutting `_get` in half instead of maintaining *two* HTTP stacks with two retry loops (`5` urllib retries + `4` curl attempts = up to 9 hits per call).

### 3. Missing context

* Lines 35–55 of `scanner/pmus_markets.py`: Cannot see how `url` and `last` are constructed, what headers `urllib` sends (must match `curl`'s `Accept` / `User-Agent`, and whether `url` contains any auth/API keys that would now be exposed in `ps aux` process arguments on a shared machine!). If `url` has secrets/keys in query `params`, passing `url` on the `curl` command line leaks keys to process listings (a BLOCKER if authenticated; likely public market data here given `pmus_markets.py`, but cannot verify).
* How the Odds API module mentioned in the comment solved this exact issue on Oct 4–6 — whether a shared HTTP helper already exists in the repo.

VERDICT: BLOCKER

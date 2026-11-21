# Code review — revamp-4e-print-time-read-v19-delta (2026-11-21)

- model: gemini-4-carbon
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
--- a/scanner/print_time_read.py
+++ b/scanner/print_time_read.py
@@ -809,12 +809,10 @@
     The alternative (the pre-print bar) would show zero move, so the
     ~3-min look-ahead is the accepted design, not zero look-ahead."""
     if window in ("t2m", "t120m") and legs_read_dt is not None:
-        # Fail fast on a naive datetime: .astimezone(ET) would
-        # silently interpret it as host-local time and shift it (the
-        # same footgun _legs_read_dt guards against). Both runtime
-        # callers pass ET-aware datetimes, so a naive input is a
-        # programming error, not a runtime condition.
-        if legs_read_dt.tzinfo is None:
+        # .astimezone(ET) silently treats naive datetimes as
+        # host-local time: fail fast instead (a naive input is a
+        # programming error — the callers pass aware datetimes).
+        if legs_read_dt.utcoffset() is None:
             raise ValueError("naive legs_read_dt passed to _bench_at")
         # Normalize to ET (a UTC-aware input must not leak a UTC
         # datetime into the benchmark's at_et / .isoformat() keys).
@@ -2397,10 +2395,22 @@
           _legs_read_dt({"legs_read_ts": "2026-12-09T14:06:00"}) is None
           and _legs_read_dt({"legs_read_ts":
                              "2026-12-09T14:06:00-05:00"}) is not None)
+    # .isoformat() verifies value AND offset in one expression:
+    # datetime.__eq__ compares UTC instants, so == would pass even
+    # if _bench_at returned the UTC datetime unconverted (v18-delta
+    # BLOCKER 1). 08:33 ET exercises the raw-return path (floor 08:30
+    # < 08:35), so the returned datetime IS the converted input.
     check("_bench_at normalizes a UTC input to ET",
           _bench_at("cpi-oct", "t2m",
                     datetime(2026, 11, 10, 13, 33, tzinfo=timezone.utc))
-          == datetime(2026, 11, 10, 8, 33, tzinfo=ET))
+          .isoformat() == "2026-11-10T08:33:00-05:00")
+    try:
+        _bench_at("cpi-oct", "t2m", datetime(2026, 11, 10, 8, 33))
+        _naive_raised = False
+    except ValueError:
+        _naive_raised = True
+    check("_bench_at raises ValueError on a naive legs_read_dt",
+          _naive_raised)
     check("_bench_at keeps the raw time before any bar closed",
           _bench_at("cpi-oct", "t2m",
                     datetime(2026, 11, 10, 8, 32, tzinfo=ET))

```


## Review

**1. BLOCKERs**
None.

**2. MINORs**
- **Broad `except ValueError:` in self-test (lines 2407–2411):**
  ```python
  except ValueError:
      _naive_raised = True
  ```
  If `_bench_at` is later refactored to validate `event_id` or `window` via `ValueError` before checking `legs_read_dt`, this can pass for the wrong reason. Match the message at zero extra lines: `except ValueError as exc: _naive_raised = "naive" in str(exc)`.

**2b. PONYTAIL pass**
- **Review-artifact leftover and over-commented assertion (lines 2398–2402):**
  ```python
  # .isoformat() verifies value AND offset in one expression:
  # datetime.__eq__ compares UTC instants, so == would pass even
  # if _bench_at returned the UTC datetime unconverted (v18-delta
  # BLOCKER 1). 08:33 ET exercises the raw-return path (floor 08:30
  # < 08:35), so the returned datetime IS the converted input.
  ```
  `(v18-delta BLOCKER 1)` is a review-round artifact with no meaning in permanent source. Collapse lines 2398–2402 into one line:
  ```python
  # .isoformat() checks both instant and ET offset (datetime.__eq__ ignores tzinfo).
  ```

**3. Cannot judge from the diff alone**
- **Rest of `_bench_at` (below line 817):** Line 811 guards `legs_read_dt` only when `window in ("t2m", "t120m")`; cannot verify that no other `window` branch reads `legs_read_dt` unguarded, or that the floored-bar branch (`>= 08:35` ET) also returns an ET-aware `datetime` when passed a UTC input (line 2403 only tests the `< 08:35` raw-return path).
- **Self-test harness context (around line 2395):** Cannot see whether the file already defines a `check_raises` helper that lines 2407–2413 re-implement, or whether `_naive_raised` leaks into module scope rather than a function scope.

VERDICT: MINOR

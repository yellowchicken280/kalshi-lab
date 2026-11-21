# Code review — revamp-4e-print-time-read-v18-delta (2026-11-21)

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
diff --git a/tmp/print_time_read_v17.py b/tmp/print_time_read_v18.py
index bed5b0a..f5fb178 100644
--- a/tmp/print_time_read_v17.py
+++ b/tmp/print_time_read_v18.py
@@ -809,6 +809,13 @@ def _bench_at(release, window, legs_read_dt=None):
     The alternative (the pre-print bar) would show zero move, so the
     ~3-min look-ahead is the accepted design, not zero look-ahead."""
     if window in ("t2m", "t120m") and legs_read_dt is not None:
+        # Fail fast on a naive datetime: .astimezone(ET) would
+        # silently interpret it as host-local time and shift it (the
+        # same footgun _legs_read_dt guards against). Both runtime
+        # callers pass ET-aware datetimes, so a naive input is a
+        # programming error, not a runtime condition.
+        if legs_read_dt.tzinfo is None:
+            raise ValueError("naive legs_read_dt passed to _bench_at")
         # Normalize to ET (a UTC-aware input must not leak a UTC
         # datetime into the benchmark's at_et / .isoformat() keys).
         legs_read_dt = legs_read_dt.astimezone(ET)
@@ -2392,8 +2399,8 @@ def selftest():
                              "2026-12-09T14:06:00-05:00"}) is not None)
     check("_bench_at normalizes a UTC input to ET",
           _bench_at("cpi-oct", "t2m",
-                    datetime(2026, 11, 10, 13, 32, tzinfo=timezone.utc))
-          .tzinfo == ET)
+                    datetime(2026, 11, 10, 13, 33, tzinfo=timezone.utc))
+          == datetime(2026, 11, 10, 8, 33, tzinfo=ET))
     check("_bench_at keeps the raw time before any bar closed",
           _bench_at("cpi-oct", "t2m",
                     datetime(2026, 11, 10, 8, 32, tzinfo=ET))

```


## Review

### 1. BLOCKERs

1. **Vacuous timezone-normalization assertion in `selftest()` (`datetime.__eq__` ignores timezone)**
   ```python
       check("_bench_at normalizes a UTC input to ET",
             _bench_at("cpi-oct", "t2m",
                       datetime(2026, 11, 10, 13, 33, tzinfo=timezone.utc))
             == datetime(2026, 11, 10, 8, 33, tzinfo=ET))
   ```
   Python's `datetime.__eq__` compares UTC instants across aware timezones: on `2026-11-10` (EST, `UTC-5`), `datetime(2026, 11, 10, 13, 33, tzinfo=timezone.utc) == datetime(2026, 11, 10, 8, 33, tzinfo=ET)` is `True`. Replacing `.tzinfo == ET` with `==` regresses the test: if `.astimezone(ET)` is removed or bypassed and `_bench_at` returns a `timezone.utc` datetime, this check still passes while `.isoformat()` emits `"+00:00"` instead of `"-05:00"` and silently misses string-keyed benchmark lookups.
   - Fix: assert `.isoformat() == "2026-11-10T08:33:00-05:00"` (or `"2026-11-10T08:32:00-05:00"` on the `13:32` input — see §3), or bind `got` and check `got == ... and got.tzinfo == ET`.

### 2. MINORs

1. **Incomplete naive-datetime check**
   ```python
           if legs_read_dt.tzinfo is None:
               raise ValueError("naive legs_read_dt passed to _bench_at")
   ```
   Per Python's `datetime` model, `d` is naive iff `d.tzinfo is None or d.tzinfo.utcoffset(d) is None` (i.e., `d.utcoffset() is None`). A `tzinfo` whose `utcoffset()` returns `None` passes `tzinfo is None` and still triggers `.astimezone(ET)`'s host-local fallback. Use `if legs_read_dt.utcoffset() is None:`.

2. **Missing `selftest()` check for the new `ValueError`**
   `_bench_at` now raises `ValueError` on naive `legs_read_dt`, and `selftest()` tests `_bench_at` directly, but no test verifies that `datetime(2026, 11, 10, 8, 33)` (naive) raises `ValueError`.

3. **Stale-prone caller count in comment**
   `Both runtime callers pass ET-aware datetimes` (lines 814–815) hardcodes the current caller count and will rot when call sites change.

### 2b. PONYTAIL pass

1. **Trim commentary + use stdlib `utcoffset()` in `_bench_at` (lines 812–818)**
   Collapse the 7-line comment+guard into 3 lines:
   ```python
           # .astimezone(ET) silently treats naive datetimes as host-local time.
           if legs_read_dt.utcoffset() is None:
               raise ValueError("naive legs_read_dt passed to _bench_at")
   ```

2. **Assert `.isoformat()` directly in `selftest()` (lines 2400–2403)**
   Checking `_bench_at(...).isoformat() == "2026-11-10T08:32:00-05:00"` (or `"08:33:00-05:00"`) verifies both the UTC-to-ET wall-clock shift and the `ET` offset in a single expression without constructing a comparison `datetime`, and directly tests the `.isoformat()` key contract cited on line 820.

### 3. Cannot judge from the diff alone

1. **Whether changing `13:32` -> `13:33` in `selftest()` stops exercising `legs_read_dt` return normalization (lines 822+ of `_bench_at` missing)**:
   Line 2404 tests `"_bench_at keeps the raw time before any bar closed"` at `08:32 ET` (`13:32 UTC`). If at `08:33 ET` (`13:33 UTC`) a bar has closed and `_bench_at` returns a benchmark bar timestamp already constructed in `ET` (note `<` / `<=` between UTC and `ET` datetimes works even without `.astimezone(ET)`), then `13:33 UTC` never leaks `legs_read_dt`'s timezone into the return value even if line 821 is deleted — only `13:32 UTC` (the raw-return fallback) does. Need the rest of `_bench_at` and the `"cpi-oct"` bar fixture to confirm.
2. **Other `window` branches in `_bench_at` (lines 822+ missing)**:
   The guard only runs when `window in ("t2m", "t120m") and legs_read_dt is not None`; cannot verify whether any other `window` value uses `legs_read_dt` downstream without normalization/validation.
3. **Versioned file path (`tmp/print_time_read_v17.py` -> `tmp/print_time_read_v18.py`)**:
   Cannot tell if this is a `--no-index` diff between scratch snapshots or if versioned copies are being committed into the repo instead of editing in place.

VERDICT: BLOCKER

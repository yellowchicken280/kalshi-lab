# Code review — revamp-4e-print-time-read-v17-delta (2026-11-21)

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
diff --git a/tmp/print_time_read_v16.py b/tmp/print_time_read_v17.py
index 9bcd98e..bed5b0a 100644
--- a/tmp/print_time_read_v16.py
+++ b/tmp/print_time_read_v17.py
@@ -801,9 +801,27 @@ def _bench_at(release, window, legs_read_dt=None):
     bar past the release, return that floor (at_et-1s then selects
     [floor-5m, floor)); before that (t2m in [T+2m, T+5m)) no
     post-print bar has closed, so the raw read time stands and the
-    in-progress post-print bar is the design (its last trade is the
-    best available post-print price)."""
+    in-progress post-print bar is the design. Tradeoff, stated
+    plainly: the t2m benchmark is the CLOSED [T, T+5m) bar's final
+    close once do_refresh fills it (bar still in progress at read
+    time, plus Yahoo's ~10m feed delay) — reflecting ZQ trades up to
+    ~3 min AFTER the T+2m Kalshi quote, not the last trade as of T+2m.
+    The alternative (the pre-print bar) would show zero move, so the
+    ~3-min look-ahead is the accepted design, not zero look-ahead."""
     if window in ("t2m", "t120m") and legs_read_dt is not None:
+        # Normalize to ET (a UTC-aware input must not leak a UTC
+        # datetime into the benchmark's at_et / .isoformat() keys).
+        legs_read_dt = legs_read_dt.astimezone(ET)
+        wdt = window_dt(release, window)
+        # A read that started BEFORE the window opened (a forced
+        # early/connectivity check, possibly pre-release) anchors to
+        # the window time, not the read time: a pre-release benchmark
+        # moment is incoherent on a post-print row (its strip predates
+        # the release the row is about), and passthroughs blocks
+        # early rows from scoring anyway — so the window-anchored
+        # benchmark is the coherent measurement (v16-delta BLOCKER 1).
+        if legs_read_dt < wdt:
+            return wdt
         floor = legs_read_dt.replace(
             minute=(legs_read_dt.minute // 5) * 5, second=0,
             microsecond=0)
@@ -816,12 +834,17 @@ def _bench_at(release, window, legs_read_dt=None):
 def _legs_read_dt(row):
     """A row's legs-read time as an ET datetime, or None (missing /
     unparseable -> the benchmark anchors to the nominal window time).
-    legs_read_ts is stored as UTC ISO; convert to ET."""
+    legs_read_ts is stored as UTC ISO; convert to ET. A NAIVE string
+    returns None: fromisoformat would silently treat it as host-local
+    time and astimezone would shift it (a UTC machine would move
+    14:06 to 09:06 ET, v16-delta MINOR 2)."""
     try:
-        return datetime.fromisoformat(
-            (row or {}).get("legs_read_ts") or "").astimezone(ET)
+        dt = datetime.fromisoformat((row or {}).get("legs_read_ts") or "")
     except (ValueError, TypeError):
         return None
+    if dt.tzinfo is None:
+        return None
+    return dt.astimezone(ET)
 
 
 def benchmark_at(at_et, front, min_bar_et=None, now_et=None):
@@ -1053,14 +1076,17 @@ def _load_rows(path):
     return rows
 
 
-def _find_row(rows, release, window, skip_early=False):
+def _find_row(rows, release, window, skip_early=True):
     """Latest row for (release, window), or None. Rows are keyed by
     (release, window) only — one live read per window serves every
     hypothesis in the family; --hypothesis is a label, not a key.
-    skip_early skips forced-early rows (v15 MINOR 1): an early
+    skip_early=True is the DEFAULT (v16-delta P3): a forced-early
+    row must never shadow or stand in for an on-time row — an early
     --force connectivity check must not block the scheduled on-time
     read, and pass-throughs must score against the on-time pre
-    baseline, not the early one."""
+    baseline, not the early one. Callers that only ask "does ANY row
+    exist" (do_refresh's targets check) pass skip_early=False
+    explicitly."""
     for r in reversed(rows):
         if r.get("release") == release and r.get("window") == window:
             if skip_early and r.get("early"):
@@ -1271,15 +1297,14 @@ def _skew_block(bench, meeting, label):
             continue
     if not bars:
         return None
-    # Spread needs two bars; age needs only one (v15 MINOR 2): a lone
-    # required bar (the rest settled/inert/missing) must still be
-    # age-capped.
-    if len(bars) >= 2:
-        spread = (max(bars) - min(bars)).total_seconds() / 60
-        if spread > SKEW_MAX_MIN:
-            return (f"{label} benchmark strip too desynchronized for "
-                    f"the window (required bars span {spread:.0f} min; "
-                    f"max {SKEW_MAX_MIN} min)")
+    # Spread of a single bar is 0.0 (max == min), so no len guard is
+    # needed here; age is checked unconditionally (v15 MINOR 2: a
+    # lone required bar must still be age-capped).
+    spread = (max(bars) - min(bars)).total_seconds() / 60
+    if spread > SKEW_MAX_MIN:
+        return (f"{label} benchmark strip too desynchronized for the "
+                f"window (required bars span {spread:.0f} min; max "
+                f"{SKEW_MAX_MIN} min)")
     age = (floor - min(bars)).total_seconds() / 60
     if age > MAX_BAR_AGE_MIN:
         return (f"{label} benchmark strip too old for the window "
@@ -1573,8 +1598,8 @@ def do_read(release, window, tickers, bench_key, hypothesis, force):
     """
     now_et = datetime.now(ET)
     early = _check_early(release, window, now_et, force)
-    if not force and _find_row(_load_rows(OUT), release, window,
-                               skip_early=True) is not None:
+    if not force and _find_row(_load_rows(OUT), release, window) \
+            is not None:
         raise SystemExit(
             f"{release} {window} already recorded in {OUT.name} "
             "(re-run with --force to append a second read)")
@@ -1614,12 +1639,11 @@ def do_read(release, window, tickers, bench_key, hypothesis, force):
         min_bar_et=min_bar)
     with _locked(OUT):
         rows = _load_rows(OUT)
-        if _find_row(rows, release, window,
-                     skip_early=True) is not None and not force:
+        if _find_row(rows, release, window) is not None and not force:
             raise SystemExit(
                 f"{release} {window} already recorded in {OUT.name} "
                 "(re-run with --force to append a second read)")
-        pre = (_find_row(rows, release, "pre", skip_early=True)
+        pre = (_find_row(rows, release, "pre")
                if window in ("t2m", "t120m") else None)
         # Build the row once and pass IT to passthroughs (v15 P3):
         # it already carries release/window/early/legs/benchmark,
@@ -1666,8 +1690,12 @@ def do_refresh(release, now_et=None):
     to the run date, and without it benchmark_at's bar-complete
     short-circuit would (correctly) refuse them as not-yet-closed."""
     rows = _load_rows(OUT)
+    # skip_early=False here: targets asks "does ANY row exist",
+    # not "is there a scorable row" (an early-only window still needs
+    # its benchmark filled).
     targets = [w for w in ("pre", "t2m", "t120m")
-               if _find_row(rows, release, w) is not None]
+               if _find_row(rows, release, w,
+                            skip_early=False) is not None]
     if not targets:
         raise SystemExit(f"no rows for {release} in {OUT.name} — read "
                          "the windows first")
@@ -1684,27 +1712,33 @@ def do_refresh(release, now_et=None):
     # diagnostics — bar_ts / feed_head_ts / note — than the
     # short-circuited live read's bar_ts {}, v13 MINOR 1 — and no
     # derived numbers, so replacing it loses nothing).
-    pending_keys = {}
-    for row in rows:
-        if row.get("release") != release:
-            continue
-        window = row.get("window")
-        if window not in ("pre", "t2m", "t120m"):
-            continue
-        if (row.get("benchmark") or {}).get("kind") == "zq_intraday_5m":
-            continue
-        bench_at = _bench_at(release, window, _legs_read_dt(row))
-        pending_keys.setdefault((window, bench_at.isoformat()), bench_at)
+    # _pending_key is the single filter for both loops (v16-delta P1):
+    # it returns None for other releases, bad windows, and finalized
+    # rows — so the apply loop can never call _bench_at on a bad
+    # window name (v16-delta MINOR 1) and never overwrites a
+    # finalized benchmark. Datetimes are hashable, so the key is
+    # (window, bench_at) directly, no .isoformat() ceremony.
+    def _pending_key(r):
+        w = r.get("window")
+        if (r.get("release") != release
+                or w not in ("pre", "t2m", "t120m")
+                or (r.get("benchmark") or {}).get("kind")
+                == "zq_intraday_5m"):
+            return None
+        return (w, _bench_at(release, w, _legs_read_dt(r)))
+
+    pending_keys = list(dict.fromkeys(
+        filter(None, map(_pending_key, rows))))
     for window in targets:
-        if not any(w == window for (w, _i) in pending_keys):
+        if not any(w == window for w, _ in pending_keys):
             print(f"{release} {window}: benchmark already fresh "
                   "(zq_intraday_5m)")
     fetched = {}
-    for (window, _iso), bench_at in pending_keys.items():
+    for window, bench_at in pending_keys:
         min_bar = release_dt(release) if window in ("t2m", "t120m") else None
         bench = benchmark_at(bench_at, front, min_bar_et=min_bar,
                              now_et=now_et)
-        fetched[(window, bench_at.isoformat())] = bench
+        fetched[(window, bench_at)] = bench
         if bench.get("kind") != "zq_intraday_5m":
             print(f"{release} {window}: benchmark still pending "
                   f"({bench.get('note', 'unavailable')})")
@@ -1720,20 +1754,13 @@ def do_refresh(release, now_et=None):
     with _locked(OUT):
         rows = _load_rows(OUT)
         for row in rows:
-            if row.get("release") != release:
-                continue
-            if (row.get("benchmark") or {}).get("kind") == \
-                    "zq_intraday_5m":
-                continue
-            window = row.get("window")
-            bench_at = _bench_at(release, window, _legs_read_dt(row))
-            bench = fetched.get((window, bench_at.isoformat()))
+            bench = fetched.get(_pending_key(row))
             if bench is None:
                 continue
             # deepcopy: the same bench dict must not alias across
             # rows if `rows` is ever mutated downstream (v15 MINOR 4).
             row["benchmark"] = copy.deepcopy(bench)
-        pre = _find_row(rows, release, "pre", skip_early=True)
+        pre = _find_row(rows, release, "pre")
         for row in [r for r in rows
                     if r.get("release") == release
                     and r.get("window") in ("t2m", "t120m")]:
@@ -2346,6 +2373,27 @@ def selftest():
           and _bench_at("cpi-oct", "t2m",
                         datetime(2026, 11, 10, 8, 36, 15, tzinfo=ET))
           == datetime(2026, 11, 10, 8, 35, tzinfo=ET))
+    # _bench_at early fallback (v16-delta BLOCKER 1): a read that
+    # started before the window opened anchors to the window time,
+    # not the (pre-release) read time.
+    check("_bench_at falls back to window_dt for an early read",
+          _bench_at("cpi-oct", "t2m",
+                    datetime(2026, 11, 10, 8, 0, tzinfo=ET))
+          == datetime(2026, 11, 10, 8, 32, tzinfo=ET)
+          and _bench_at("cpi-oct", "t120m",
+                        datetime(2026, 11, 10, 8, 30, 0, 500000,
+                                 tzinfo=ET))
+          == datetime(2026, 11, 10, 10, 30, tzinfo=ET))
+    # _legs_read_dt rejects naive strings; _bench_at normalizes to ET
+    # (v16-delta MINOR 2).
+    check("_legs_read_dt rejects a naive ISO string",
+          _legs_read_dt({"legs_read_ts": "2026-12-09T14:06:00"}) is None
+          and _legs_read_dt({"legs_read_ts":
+                             "2026-12-09T14:06:00-05:00"}) is not None)
+    check("_bench_at normalizes a UTC input to ET",
+          _bench_at("cpi-oct", "t2m",
+                    datetime(2026, 11, 10, 13, 32, tzinfo=timezone.utc))
+          .tzinfo == ET)
     check("_bench_at keeps the raw time before any bar closed",
           _bench_at("cpi-oct", "t2m",
                     datetime(2026, 11, 10, 8, 32, tzinfo=ET))
@@ -3231,14 +3279,15 @@ def selftest():
     _early_rows = [
         {"release": "cpi-oct", "window": "pre", "early": False},
         {"release": "cpi-oct", "window": "pre", "early": True}]
-    check("_find_row skips forced-early rows when asked",
-          _find_row(_early_rows, "cpi-oct", "pre",
-                    skip_early=True)["early"] is False
-          and _find_row(_early_rows, "cpi-oct", "pre")["early"] is True
+    check("_find_row skips forced-early rows by default",
+          _find_row(_early_rows, "cpi-oct", "pre")["early"] is False
+          and _find_row(_early_rows, "cpi-oct", "pre",
+                        skip_early=True)["early"] is False
+          and _find_row(_early_rows, "cpi-oct", "pre",
+                        skip_early=False)["early"] is True
+          and _find_row([_early_rows[1]], "cpi-oct", "pre") is None
           and _find_row([_early_rows[1]], "cpi-oct", "pre",
-                        skip_early=True) is None
-          and _find_row([_early_rows[1]], "cpi-oct", "pre")["early"]
-              is True)
+                        skip_early=False)["early"] is True)
     # _find_row keys on (release, window) only, not hypothesis.
     rows = [{"release": "cpi-oct", "window": "pre", "hypothesis": "H-096"},
             {"release": "cpi-oct", "window": "t2m", "hypothesis": None}]
@@ -3328,6 +3377,3 @@ def main(argv):
 
 if __name__ == "__main__":
     sys.exit(main(sys.argv[1:]))
-
-
-

```


## Review

### 1. BLOCKERs
None.

### 2. MINORs
- **Direct naive `datetime` input to `_bench_at` now silently shifts instead of failing fast** (`_bench_at`, line 814):
  ```python
  legs_read_dt = legs_read_dt.astimezone(ET)
  ```
  In Python 3, calling `.astimezone(ET)` on a naive `datetime` (`tzinfo is None`) silently interprets it as host-local time and shifts it — the exact footgun `_legs_read_dt` guards against at lines 845–846. In v16, a naive `legs_read_dt` raised `TypeError` at `floor > release_dt(release)`; now it silently corrupts the timestamp. Guard `if legs_read_dt.tzinfo is None: raise ValueError("naive legs_read_dt")` before `.astimezone(ET)`. (Related comment nit at lines 838–839: `fromisoformat` returns a naive `datetime`; `.astimezone(ET)` is what treats it as host-local.)

- **UTC normalization selftest can pass via the early-fallback branch** (`selftest`, lines 2393–2396):
  ```python
  check("_bench_at normalizes a UTC input to ET",
        _bench_at("cpi-oct", "t2m",
                  datetime(2026, 11, 10, 13, 32, tzinfo=timezone.utc))
        .tzinfo == ET)
  ```
  `13:32 UTC` equals `wdt` (`08:32 EST`). Any bug that shifted the timestamp earlier than `08:32 ET` would hit `if legs_read_dt < wdt: return wdt` and still return an `ET`-aware `datetime`. Use e.g. `13:33 UTC` (`08:33 ET`) and assert both `res == datetime(2026, 11, 10, 8, 33, tzinfo=ET)` and `res.tzinfo == ET`.

### 2b. PONYTAIL pass
- **Single-caller `skip_early` flag on `_find_row`** (`_find_row` line 1079, `do_refresh` lines 1696–1698, `selftest` lines 3284–3290):
  `do_refresh`'s `targets` check is now the sole caller passing `skip_early=False`, and it only tests existence (`is not None`), discarding the row. Collapse lines 1696–1698 into:
  ```python
  targets = [w for w in ("pre", "t2m", "t120m")
             if any(r.get("release") == release and r.get("window") == w
                    for r in rows)]
  ```
  and drop the `skip_early` parameter from `_find_row(rows, release, window)` (always skipping `r.get("early")`) along with its extra selftest permutations.

### 3. Cannot judge from the diff alone
- **Unshown callers of `_find_row` (lines 1–800, 1770–2346)**: Flipping `_find_row`'s default to `skip_early=True` changes behavior for any caller outside the diff hunks (e.g. status/reporting commands) that previously relied on the `False` default.
- **`passthroughs()` early-row guard**: Anchoring early post-release reads (e.g. a `--force` `t120m` read at T+30m) to `wdt` (T+120m) instead of the read's 5m floor relies on `passthroughs()` refusing to score `early=True` rows so T+30m Kalshi quotes are never paired with a T+120m ZQ benchmark; `passthroughs()` is outside the diff.
- **`SKEW_MAX_MIN >= 0`**: Removing `if len(bars) >= 2:` in `_skew_block` assumes `SKEW_MAX_MIN >= 0` so single-bar `spread = 0.0` never triggers; constant definition is outside the diff.

VERDICT: MINOR

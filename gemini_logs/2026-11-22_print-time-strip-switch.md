# Code review — print-time-strip-switch (2026-11-22)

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
diff --git a/scanner/print_time_read.py b/scanner/print_time_read.py
index 205c42c..c7d8b67 100644
--- a/scanner/print_time_read.py
+++ b/scanner/print_time_read.py
@@ -264,6 +264,7 @@ from zoneinfo import ZoneInfo
 
 sys.path.insert(0, str(Path(__file__).resolve().parent))
 import fedwatch_fallback as fb  # noqa: E402
+import zq_strip_post_dec9 as zq9  # noqa: E402
 
 BASE = Path(__file__).resolve().parent
 OUT = BASE / "results" / "print_time_reads.jsonl"
@@ -273,6 +274,11 @@ ET = ZoneInfo("America/New_York")
 PT = ZoneInfo("America/Los_Angeles")
 # The Dec 9 FOMC decision (14:00 ET) is the front-meeting boundary.
 DECISION_ET = datetime(2026, 12, 9, 14, 0, tzinfo=ET)
+# The post-Dec-9 ZQ strip goes live at midnight ET Dec 10, 2026
+# (SPR-004 workstream c): windows at/after this instant read their
+# benchmark from zq_strip_post_dec9.intraday_probs, not the
+# fedwatch_fallback strip (which sunsets at the Dec 9 decision).
+POST_DEC9_ET = datetime(2026, 12, 10, 0, 0, tzinfo=ET)
 # A bar is complete only this long after its start (5-min bar + ~10-min
 # Yahoo/CME delay); a refresh before that sees a partial bar.
 BAR_COMPLETE_MIN = 15
@@ -929,15 +935,33 @@ def benchmark_at(at_et, front, min_bar_et=None, now_et=None):
     # The assembled bench is validated with allow_nan=False before it
     # is returned, so a NaN anywhere (probs and cur_range land in
     # bench["meetings"] / bench["current_range"]) is caught here.
+    # Strip switch (SPR-004 workstream c, 2026-11-22): the
+    # fedwatch_fallback strip sunsets at the Dec 9 decision, so
+    # windows at/after Dec 10 00:00 ET read the post-Dec-9 strip.
+    # Dec 9 post-decision windows stay on the old strip (its Dec
+    # meeting is decided, not sunset, until midnight).
+    on_new_strip = at_et >= POST_DEC9_ET
     try:
-        out = fb.intraday_probs(at_et - timedelta(seconds=1),
-                                range_date=range_date)
+        if on_new_strip:
+            out = zq9.intraday_probs(at_et - timedelta(seconds=1),
+                                     range_date=range_date)
+        else:
+            out = fb.intraday_probs(at_et - timedelta(seconds=1),
+                                    range_date=range_date)
         probs = {k: _meeting_probs(out, v) for k, v in BENCH_MEETING.items()}
         bar_ts = out.get("bar_ts") or {}
         if not isinstance(bar_ts, dict) or not bar_ts:
             raise ValueError("intraday strip returned no bar timestamps")
         cur_range = list(out["current_range"])
         settled = set(out.get("settled_legs") or [])
+        if on_new_strip:
+            # NOV 26 is settled after Nov 30 but is not one of the
+            # new strip's contracts, so it is absent from bar_ts and
+            # from settled_legs; without it _freshness wedges every
+            # Dec-10+ window on "no bar served for NOV 26". It is a
+            # settled contract in the world (frozen Nov 30), so it
+            # belongs in the settled set here.
+            settled = settled | {"NOV 26"}
         inert = set(out.get("inert_legs") or [])
         stale_legs = _stale_legs(bar_ts, min_bar_et, settled, inert)
         fresh, fresh_note, quiet_legs = _freshness(
@@ -955,6 +979,8 @@ def benchmark_at(at_et, front, min_bar_et=None, now_et=None):
             effr = None
         bench.update({"kind": ("zq_intraday_5m" if fresh
                                else "zq_intraday_pending"),
+                      "strip": ("post_dec9" if on_new_strip
+                                else "fedwatch_fallback"),
                       "current_range": cur_range,
                       "target_source": out.get("target_source"),
                       "range_suspect": _range_suspect(effr, cur_range),
@@ -968,6 +994,16 @@ def benchmark_at(at_et, front, min_bar_et=None, now_et=None):
                       "inert_legs": sorted(inert)})
         if fresh:
             incr = _incremental_bps(probs, cur_range, front)
+            if on_new_strip:
+                # The new strip carries no Dec distribution (the Dec
+                # terminal is realized: the post-decision range), so
+                # _incremental_bps leaves the Jan incremental None.
+                # Jan incremental is E[R_jan] - mid(post-decision
+                # range); Mar is E[R_mar] - E[R_jan] as before.
+                jan_exp = _expected_rate(probs.get("jan"))
+                if jan_exp is not None and cur_range is not None:
+                    incr["jan"] = round(
+                        (jan_exp - sum(cur_range) / 2) * 100, 2)
             # A corrupt or incomplete distribution must not finalize
             # the benchmark: do_refresh skips zq_intraday_5m rows, so
             # finalizing here would freeze the incremental at None
@@ -985,18 +1021,31 @@ def benchmark_at(at_et, front, min_bar_et=None, now_et=None):
                                  "; re-run --refresh once Yahoo serves "
                                  "a clean strip")
             else:
-                bench["hike_pct"] = {
-                    k: _hike_pct(k, probs, cur_range, front)
-                    for k in probs}
+                if on_new_strip:
+                    # No Dec distribution to derive the
+                    # modal-conditioned hikes from: use the strip's
+                    # exact +25bp step probabilities (what Kalshi
+                    # H25 settles on).
+                    bench["hike_pct"] = {
+                        "dec": None,
+                        "jan": out.get("jan27_hike"),
+                        "mar": out.get("mar27_hike")}
+                else:
+                    bench["hike_pct"] = {
+                        k: _hike_pct(k, probs, cur_range, front)
+                        for k in probs}
                 bench["expected_rate_pct"] = {
                     k: _expected_rate(v) for k, v in probs.items()}
                 bench["incremental_bps"] = incr
         json.dumps(bench, allow_nan=False)
     except Exception as e:  # noqa: BLE001 - pending, never fabricated
-        return _pending_benchmark(
+        bench = _pending_benchmark(
             at_et, front,
             "intraday ZQ strip unusable (" + str(e) +
             "); re-run --refresh once Yahoo serves the bars")
+        bench["strip"] = ("post_dec9" if on_new_strip
+                          else "fedwatch_fallback")
+        return bench
     return bench
 
 
@@ -2798,10 +2847,6 @@ def selftest():
                      now_et=datetime(2026, 12, 9, 14, 47, tzinfo=ET))
         check("range_date is Dec 9 after the Dec 9 decision",
               seen["range_date"] == date(2026, 12, 9))
-        benchmark_at(datetime(2026, 12, 10, 8, 29, tzinfo=ET), "jan",
-                     now_et=datetime(2026, 12, 10, 9, 15, tzinfo=ET))
-        check("range_date is Dec 10 for the Dec 10 release",
-              seen["range_date"] == date(2026, 12, 10))
         # A corrupt distribution stays pending (MINOR 1): the Jan
         # meeting's probabilities are None, so no jan incremental
         # exists — the benchmark must not finalize as
@@ -2819,21 +2864,24 @@ def selftest():
               bench["kind"] == "zq_intraday_pending"
               and bench["incremental_bps"] is None
               and "no incremental for jan" in bench["note"])
-        # A post-sunset fb.intraday_probs raise degrades to pending
+        # A post-sunset zq9.intraday_probs raise degrades to pending
         # (MINOR 2): a Dec 10 window's benchmark must not crash the
         # read — it stays pending (never scored, never fabricated).
         def _sunset_probs(at_et, range_date=None):
             raise RuntimeError(
-                "ZQ strip sunset: at_et is on or after the Dec 9, 2026 "
+                "ZQ strip sunset: at_et is on or after the Jan 27, 2027 "
                 "14:00 ET FOMC decision")
-        fb.intraday_probs = _sunset_probs
+        real_zq9_probs = zq9.intraday_probs
+        zq9.intraday_probs = _sunset_probs
         bench = benchmark_at(datetime(2026, 12, 10, 8, 29, tzinfo=ET),
                              "jan",
                              now_et=datetime(2026, 12, 10, 9, 15,
                                              tzinfo=ET))
         check("a post-sunset strip failure stays pending, not a crash",
               bench["kind"] == "zq_intraday_pending"
-              and "sunset" in bench["note"])
+              and "sunset" in bench["note"]
+              and bench["strip"] == "post_dec9")
+        zq9.intraday_probs = real_zq9_probs
         # A NaN in the strip degrades to pending HERE (BLOCKER 2),
         # not in _write_row after do_read spent the live capture.
         def _nan_probs(at_et, range_date=None):
@@ -2852,6 +2900,85 @@ def selftest():
               and "Out of range float values" in bench["note"])
     finally:
         fb.intraday_probs = real_probs
+    # Post-Dec-9 strip switch (SPR-004 workstream c, 2026-11-22): a
+    # Dec 10 window reads the new strip — with its exact step hikes,
+    # its Jan incremental against the post-decision range, and NOV 26
+    # treated as settled (it is absent from the new strip's bar_ts).
+    # The old strip must not be called for a Dec 10 window at all.
+    seen_zq9 = {}
+    real_zq9_probs = zq9.intraday_probs
+    real_fb_probs = fb.intraday_probs
+
+    def _stub_zq9_probs(at_et, range_date=None):
+        seen_zq9["range_date"] = range_date
+        return {"meetings": [
+            {"date": "2027-01-27", "probabilities": {
+                "3.75%-4.00%": 40.0, "4.00%-4.25%": 60.0}},
+            {"date": "2027-03-17", "probabilities": {
+                "4.00%-4.25%": 50.0, "4.25%-4.50%": 50.0}}],
+            "jan27_hike": 57.4, "mar27_hike": 46.9,
+            "bar_ts": {"DEC 26": "2026-12-09T16:00:00-05:00",
+                       "JAN 27": "2026-12-10T08:30:00-05:00",
+                       "FEB 27": "2026-12-10T08:30:00-05:00",
+                       "MAR 27": None,
+                       "APR 27": "2026-12-10T08:30:00-05:00",
+                       "MAY 27": "2026-12-10T08:30:00-05:00"},
+            "feed_head_ts": {"DEC 26": "2026-12-09T16:00:00-05:00",
+                             "JAN 27": "2026-12-10T08:35:00-05:00",
+                             "FEB 27": "2026-12-10T08:35:00-05:00",
+                             "MAR 27": None,
+                             "APR 27": "2026-12-10T08:35:00-05:00",
+                             "MAY 27": "2026-12-10T08:35:00-05:00"},
+            "current_range": (3.75, 4.00), "effr": 3.9,
+            "settled_legs": [], "inert_legs": ["DEC 26", "MAR 27"]}
+
+    def _fb_raiser(at_et, range_date=None):
+        raise RuntimeError("old strip must not be called on Dec 10+")
+
+    zq9.intraday_probs = _stub_zq9_probs
+    fb.intraday_probs = _fb_raiser
+    try:
+        bench = benchmark_at(datetime(2026, 12, 10, 8, 29, tzinfo=ET),
+                             "jan",
+                             now_et=datetime(2026, 12, 10, 9, 15,
+                                             tzinfo=ET))
+        check("Dec 10 window reads the post-Dec-9 strip",
+              bench["kind"] == "zq_intraday_5m"
+              and bench["strip"] == "post_dec9"
+              and seen_zq9["range_date"] == date(2026, 12, 10))
+        check("Dec 10 Jan incremental is E[R_jan] - mid(range)",
+              bench["incremental_bps"] == {"dec": None, "jan": 15.0,
+                                           "mar": 22.5})
+        check("Dec 10 hike_pct uses the strip's exact step hikes",
+              bench["hike_pct"] == {"dec": None, "jan": 57.4,
+                                    "mar": 46.9})
+        check("Dec 10 window is fresh with NOV 26 absent (settled)",
+              bench["settled_legs"] == ["NOV 26"])
+    finally:
+        zq9.intraday_probs = real_zq9_probs
+        fb.intraday_probs = real_fb_probs
+    # Boundary: a Dec 9 post-decision window stays on the old strip.
+    zq9_calls = []
+    real_zq9_probs = zq9.intraday_probs
+    real_fb_probs = fb.intraday_probs
+
+    def _zq9_raiser(at_et, range_date=None):
+        zq9_calls.append(at_et)
+        raise RuntimeError("new strip must not be called pre-Dec-10")
+
+    fb.intraday_probs = _stub_probs
+    zq9.intraday_probs = _zq9_raiser
+    try:
+        bench = benchmark_at(datetime(2026, 12, 9, 14, 1, tzinfo=ET),
+                             "jan",
+                             now_et=datetime(2026, 12, 9, 14, 47,
+                                             tzinfo=ET))
+        check("a Dec 9 post-decision window stays on the old strip",
+              bench["strip"] == "fedwatch_fallback"
+              and not zq9_calls)
+    finally:
+        fb.intraday_probs = real_fb_probs
+        zq9.intraday_probs = real_zq9_probs
     # do_refresh end-to-end (v13 BLOCKER 1): on fomc-dec the t2m/t120m
     # rows must NOT score the settled 26DEC leg. The guard would PASS
     # this strip (dec incremental 10 -> 15bp, step prob 40 -> 60%,

```


## Review

### 1. BLOCKERs

* **Dec 9 post-decision windows (14:00–23:59 ET) are declared dead**:
  ```python
  # The fedwatch_fallback strip sunsets at the Dec 9 decision...
  # Dec 9 post-decision windows stay on the old strip (its Dec
  # meeting is decided, not sunset, until midnight).
  on_new_strip = at_et >= POST_DEC9_ET
  ```
  Yet in `selftest()` (lines 2871–2873), the old sunset message explicitly states:
  ```python
  "ZQ strip sunset: at_et is on or after the Dec 9, 2026 14:00 ET FOMC decision"
  ```
  And at the bottom of the diff (line 2982), the context mentions `on fomc-dec the t2m/t120m rows` (i.e., 14:02 ET and 16:00 ET on Dec 9). If `fb.intraday_probs` raises at `>= 2026-12-09 14:00 ET` ("sunsets at the Dec 9 decision"), keeping post-decision Dec 9 windows (`fomc-dec` `t2m`/`t120m`) on `fb` means those windows will permanently hit the `except` block and stay `zq_intraday_pending` forever instead of resolving via `zq9` or `fb`. (In `selftest`, line 2969 only passes because `fb.intraday_probs` is mocked out with `_stub_probs`.)

* **Midnight boundary off-by-1-second mismatch (`at_et == 2026-12-10 00:00:00 ET`)**:
  ```python
  on_new_strip = at_et >= POST_DEC9_ET
  ...
  if on_new_strip:
      out = zq9.intraday_probs(at_et - timedelta(seconds=1),
                               range_date=range_date)
  ```
  If `at_et == POST_DEC9_ET` (`2026-12-10 00:00:00`), `on_new_strip` is `True`, so `zq9.intraday_probs` is called with `2026-12-09 23:59:59 ET` (and `range_date` likely `2026-12-10` if computed from `at_et`, or `2026-12-09` if computed from `at_et - 1s`). If `zq9.intraday_probs` enforces a lower-bound guard at `2026-12-10 00:00:00 ET`, passing `at_et - 1s` will fail or use the wrong day's bar/range.

* **Missing `None` guard on `jan27_hike` / `mar27_hike` allows finalized benchmarks with `None` hike probabilities**:
  ```python
  if on_new_strip:
      bench["hike_pct"] = {
          "dec": None,
          "jan": out.get("jan27_hike"),
          "mar": out.get("mar27_hike")}
  ```
  The corrupt-distribution check above (lines 1007–1022, partially hidden) checks `incr` (e.g., `"no incremental for jan"`), which is computed from `probs` (`meetings`), NOT from `out.get("jan27_hike")` / `out.get("mar27_hike")`. If `zq9.intraday_probs` returns valid `meetings` probabilities (or if a caller/stub omits `jan27_hike`), `bench` finalizes as `"zq_intraday_5m"` (which `do_refresh` skips forever) with `hike_pct["jan"] = None` or `hike_pct["mar"] = None`.

### 2. MINORs

* **Silent schema coupling to `BENCH_MEETING` keys**:
  `bench["hike_pct"] = {"dec": None, "jan": ..., "mar": ...}` hardcodes the keys `dec`, `jan`, `mar`, whereas the `else` branch iterates `{k: ... for k in probs}` (which comes from `BENCH_MEETING`). If `BENCH_MEETING` has another key or changes, `hike_pct` keys diverge between the two branches.
* **Test leak risk in `selftest()`**:
  Lines 2874–2884 mutate `zq9.intraday_probs = _sunset_probs` and restore `zq9.intraday_probs = real_zq9_probs` without a `try...finally` (inside the outer `try` whose `finally` only restores `fb.intraday_probs`). If `check(...)` raises on failure, `zq9.intraday_probs` stays poisoned for any subsequent runner.

### 2b. PONYTAIL pass

* **Inline Jan incremental logic duplicates `_incremental_bps` (`print_time_read.py:996-1006`)**:
  Patching `incr["jan"]` in `benchmark_at` only when `on_new_strip` is `True` works around `_incremental_bps(probs, cur_range, front)` failing to handle `front == "jan"` when `probs["dec"] is None`. Notice that `_incremental_bps` already takes `front`! Even on the old strip post-Dec-9-decision (where `front == "jan"`), Jan's incremental over the realized post-decision `cur_range` IS `E[R_jan] - mid(cur_range)`. Fixing `_incremental_bps` directly when `front == "jan"` (if `k == front`: compare to `sum(cur_range)/2`) handles both Dec 9 post-decision and Dec 10+ in one place and deletes the `if on_new_strip:` patch in `benchmark_at`.
* **`{"NOV 26"}` hardcoded injection (`print_time_read.py:957-964`)**:
  `_freshness` / `_stale_legs` evidently iterates a global hardcoded list of legs that includes `"NOV 26"` even when the active strip doesn't use `"NOV 26"`. Checking freshness against `bar_ts.keys()` (the legs actually returned by the active strip) or having `zq9` include `"NOV 26"` in `settled_legs` avoids leaking contract names across module boundaries.
* **Duplicate ternary & call dispatch (`print_time_read.py:943-950, 982, 1046`)**:
  Collapse:
  ```python
  strip_mod, strip_name = (zq9, "post_dec9") if at_et >= POST_DEC9_ET else (fb, "fedwatch_fallback")
  ```
  Eliminates the `if/else` around `intraday_probs(...)` and both repeated `("post_dec9" if on_new_strip else "fedwatch_fallback")` ternaries.

### 3. Missing Context

* **`zq_strip_post_dec9.py` & `fedwatch_fallback.py` exact sunset/sunrise guards**: Cannot verify whether `fb.intraday_probs` actually raises at `2026-12-09 14:00 ET` (as the old test at line 2872 indicates!) or at `2026-12-10 00:00 ET`, nor whether `zq9.intraday_probs` accepts timestamps on Dec 9 (including `23:59:59 ET`) and whether `jan27_hike`/`mar27_hike` are guaranteed non-`None` floats whenever `meetings` is populated.
* **`_freshness`, `_stale_legs`, `_incremental_bps`, and lines 970–1025**: Cannot verify what legs `_freshness` checks (e.g., whether `APR 27` / `MAY 27` in `zq9` are checked or ignored by `_stale_legs` / `_freshness`), how `range_date` is computed before line 935, or what the incomplete-distribution check on lines 1007–1020 actually validates (e.g., whether it requires `incr[front]` or all future meetings).
* **Downstream consumers of `hike_pct`**: On `fb`, `_hike_pct` computes modal-conditioned hike probabilities; on `zq9`, `hike_pct` switches semantics to unconditional +25bp step probabilities (`jan27_hike`, `mar27_hike`). Cannot verify from this diff whether downstream scoring/trading code handles that semantic change cleanly.

VERDICT: BLOCKER

# Code review — print-time-strip-switch-r3 (2026-11-22)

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
index 205c42c..8ab05ff 100644
--- a/scanner/print_time_read.py
+++ b/scanner/print_time_read.py
@@ -264,6 +264,7 @@ from zoneinfo import ZoneInfo
 
 sys.path.insert(0, str(Path(__file__).resolve().parent))
 import fedwatch_fallback as fb  # noqa: E402
+import zq_strip_post_dec9 as zq9  # noqa: E402
 
 BASE = Path(__file__).resolve().parent
 OUT = BASE / "results" / "print_time_reads.jsonl"
@@ -273,6 +274,14 @@ ET = ZoneInfo("America/New_York")
 PT = ZoneInfo("America/Los_Angeles")
 # The Dec 9 FOMC decision (14:00 ET) is the front-meeting boundary.
 DECISION_ET = datetime(2026, 12, 9, 14, 0, tzinfo=ET)
+# The post-Dec-9 ZQ strip goes live at midnight ET Dec 10, 2026
+# (SPR-004 workstream c): windows whose read instant (at_et - 1s)
+# is at/after this instant read their benchmark from
+# zq_strip_post_dec9.intraday_probs, not the fedwatch_fallback
+# strip (which sunsets at the Dec 9 decision). A window exactly on
+# the boundary reads the old strip (probe_et is one second before
+# midnight) and stays pending — the Dec 9 gap by design.
+POST_DEC9_ET = datetime(2026, 12, 10, 0, 0, tzinfo=ET)
 # A bar is complete only this long after its start (5-min bar + ~10-min
 # Yahoo/CME delay); a refresh before that sees a partial bar.
 BAR_COMPLETE_MIN = 15
@@ -929,15 +938,38 @@ def benchmark_at(at_et, front, min_bar_et=None, now_et=None):
     # The assembled bench is validated with allow_nan=False before it
     # is returned, so a NaN anywhere (probs and cur_range land in
     # bench["meetings"] / bench["current_range"]) is caught here.
+    # Strip switch (SPR-004 workstream c, 2026-11-22): the
+    # fedwatch_fallback strip sunsets at the Dec 9 14:00 ET decision
+    # (fb.intraday_probs raises at/after it), so windows at/after
+    # Dec 10 00:00 ET read the post-Dec-9 strip. Dec 9
+    # post-decision windows stay pending by design (RELEASES note):
+    # neither strip covers [Dec 9 14:00, Dec 10 00:00) — the old
+    # strip raises, the new strip is not live yet. The switch keys
+    # off the instant actually read (at_et - 1s), so a window
+    # exactly on the boundary reads the strip serving that instant.
+    probe_et = at_et - timedelta(seconds=1)
+    on_new_strip = probe_et >= POST_DEC9_ET
     try:
-        out = fb.intraday_probs(at_et - timedelta(seconds=1),
-                                range_date=range_date)
+        if on_new_strip:
+            out = zq9.intraday_probs(probe_et,
+                                     range_date=range_date)
+        else:
+            out = fb.intraday_probs(probe_et,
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
@@ -955,6 +987,8 @@ def benchmark_at(at_et, front, min_bar_et=None, now_et=None):
             effr = None
         bench.update({"kind": ("zq_intraday_5m" if fresh
                                else "zq_intraday_pending"),
+                      "strip": ("post_dec9" if on_new_strip
+                                else "fedwatch_fallback"),
                       "current_range": cur_range,
                       "target_source": out.get("target_source"),
                       "range_suspect": _range_suspect(effr, cur_range),
@@ -968,6 +1002,28 @@ def benchmark_at(at_et, front, min_bar_et=None, now_et=None):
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
+                # Validate the range before taking its midpoint: a
+                # malformed range would silently shift it (sum([])/2
+                # == 0.0 -> ~400bp instead of ~15bp). _range_suspect
+                # unpacks it first, but returns early when effr is
+                # None, so check here; an invalid range leaves the
+                # Jan incremental None and the benchmark pending via
+                # the missing_incr check below.
+                range_ok = (len(cur_range) == 2
+                            and all(isinstance(x, (int, float))
+                                    and not isinstance(x, bool)
+                                    and math.isfinite(x)
+                                    for x in cur_range))
+                if jan_exp is not None and range_ok:
+                    incr["jan"] = round(
+                        (jan_exp - sum(cur_range) / 2) * 100, 2)
             # A corrupt or incomplete distribution must not finalize
             # the benchmark: do_refresh skips zq_intraday_5m rows, so
             # finalizing here would freeze the incremental at None
@@ -985,18 +1041,51 @@ def benchmark_at(at_et, front, min_bar_et=None, now_et=None):
                                  "; re-run --refresh once Yahoo serves "
                                  "a clean strip")
             else:
-                bench["hike_pct"] = {
-                    k: _hike_pct(k, probs, cur_range, front)
-                    for k in probs}
-                bench["expected_rate_pct"] = {
-                    k: _expected_rate(v) for k, v in probs.items()}
-                bench["incremental_bps"] = incr
+                hike = None
+                if on_new_strip:
+                    # No Dec distribution to derive the
+                    # modal-conditioned hikes from: use the strip's
+                    # exact +25bp step probabilities (what Kalshi
+                    # H25 settles on).
+                    hike = {"dec": None,
+                            "jan": out.get("jan27_hike"),
+                            "mar": out.get("mar27_hike")}
+                    # A malformed strip (valid meetings, missing step
+                    # hikes) must not finalize: do_refresh skips
+                    # finalized rows, so a None hike would freeze in.
+                    # compute() always sets these keys, so this trips
+                    # only on a malformed strip, never on live data.
+                    # (bool is a subclass of int: exclude it, or a
+                    # True hike would pass as 1.0%.)
+                    bad = [k for k in ("jan", "mar")
+                           if isinstance(hike[k], bool)
+                           or not isinstance(hike[k], (int, float))
+                           or not math.isfinite(hike[k])]
+                    if bad:
+                        bench["kind"] = "zq_intraday_pending"
+                        bench["note"] = (
+                            "benchmark incomplete: no step hike for "
+                            + ", ".join(bad) +
+                            "; re-run --refresh once Yahoo serves "
+                            "a clean strip")
+                        hike = None
+                else:
+                    hike = {k: _hike_pct(k, probs, cur_range, front)
+                            for k in probs}
+                if hike is not None:
+                    bench["hike_pct"] = hike
+                    bench["expected_rate_pct"] = {
+                        k: _expected_rate(v) for k, v in probs.items()}
+                    bench["incremental_bps"] = incr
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
 
 
@@ -2798,10 +2887,6 @@ def selftest():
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
@@ -2819,21 +2904,26 @@ def selftest():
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
-        bench = benchmark_at(datetime(2026, 12, 10, 8, 29, tzinfo=ET),
-                             "jan",
-                             now_et=datetime(2026, 12, 10, 9, 15,
-                                             tzinfo=ET))
-        check("a post-sunset strip failure stays pending, not a crash",
-              bench["kind"] == "zq_intraday_pending"
-              and "sunset" in bench["note"])
+        real_zq9_probs = zq9.intraday_probs
+        zq9.intraday_probs = _sunset_probs
+        try:
+            bench = benchmark_at(datetime(2026, 12, 10, 8, 29, tzinfo=ET),
+                                 "jan",
+                                 now_et=datetime(2026, 12, 10, 9, 15,
+                                                 tzinfo=ET))
+            check("a post-sunset strip failure stays pending, not a crash",
+                  bench["kind"] == "zq_intraday_pending"
+                  and "sunset" in bench["note"]
+                  and bench["strip"] == "post_dec9")
+        finally:
+            zq9.intraday_probs = real_zq9_probs
         # A NaN in the strip degrades to pending HERE (BLOCKER 2),
         # not in _write_row after do_read spent the live capture.
         def _nan_probs(at_et, range_date=None):
@@ -2852,6 +2942,134 @@ def selftest():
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
+        # A malformed strip (valid meetings, missing step hike) stays
+        # pending instead of finalizing with a None hike.
+        def _no_hike_probs(at_et, range_date=None):
+            out = _stub_zq9_probs(at_et, range_date=range_date)
+            out["jan27_hike"] = None
+            return out
+        zq9.intraday_probs = _no_hike_probs
+        bench = benchmark_at(datetime(2026, 12, 10, 8, 29, tzinfo=ET),
+                             "jan",
+                             now_et=datetime(2026, 12, 10, 9, 15,
+                                             tzinfo=ET))
+        check("a missing step hike stays pending, not finalized",
+              bench["kind"] == "zq_intraday_pending"
+              and bench["hike_pct"] is None
+              and bench["incremental_bps"] is None
+              and "no step hike for jan" in bench["note"])
+        # A boolean step hike (bool is an int subclass) is malformed
+        # too, not 1.0%.
+        def _bool_hike_probs(at_et, range_date=None):
+            out = _stub_zq9_probs(at_et, range_date=range_date)
+            out["jan27_hike"] = True
+            return out
+        zq9.intraday_probs = _bool_hike_probs
+        bench = benchmark_at(datetime(2026, 12, 10, 8, 29, tzinfo=ET),
+                             "jan",
+                             now_et=datetime(2026, 12, 10, 9, 15,
+                                             tzinfo=ET))
+        check("a boolean step hike stays pending, not finalized",
+              bench["kind"] == "zq_intraday_pending"
+              and bench["hike_pct"] is None
+              and "no step hike for jan" in bench["note"])
+        # A malformed range (effr None, so _range_suspect returns
+        # early without unpacking it) must not shift the Jan
+        # incremental midpoint: it stays None and the benchmark
+        # stays pending.
+        def _bad_range_probs(at_et, range_date=None):
+            out = _stub_zq9_probs(at_et, range_date=range_date)
+            out["effr"] = None
+            out["current_range"] = []
+            return out
+        zq9.intraday_probs = _bad_range_probs
+        bench = benchmark_at(datetime(2026, 12, 10, 8, 29, tzinfo=ET),
+                             "jan",
+                             now_et=datetime(2026, 12, 10, 9, 15,
+                                             tzinfo=ET))
+        check("a malformed range stays pending, not a wrong midpoint",
+              bench["kind"] == "zq_intraday_pending"
+              and bench["incremental_bps"] is None
+              and "no incremental for jan" in bench["note"])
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

1. **Cross-strip delta miscalculation for windows straddling midnight Dec 10, 2026**
   ```python
   probe_et = at_et - timedelta(seconds=1)
   on_new_strip = probe_et >= POST_DEC9_ET
   ...
   hike = {"dec": None,
           "jan": out.get("jan27_hike"),
           "mar": out.get("mar27_hike")}
   ```
   Two issues arise if a window's baseline read (`t0`) is before `POST_DEC9_ET` and a follow-up read (e.g. `t120m` or next-day read) is after `POST_DEC9_ET`:
   - **Silent formula shift:** Pre-Dec-10 `hike_pct` uses `_hike_pct(...)` (modal-conditioned hike probability), whereas post-Dec-10 uses `jan27_hike` / `mar27_hike` (unconditional exact +25bp step probability). Differencing `hike_pct` across a window that straddles `POST_DEC9_ET` will mix incompatible definitions and produce bogus benchmark changes.
   - **Permanent dead-zone wedge:** Any release on Dec 9 post-14:00 ET (such as `fomc-dec` `t2m`/`t120m`, referenced at line 3073) has `t0` in `[Dec 9 14:00, Dec 10 00:00)`, which stays `zq_intraday_pending` forever because `fb.intraday_probs` raises. Even if a later read falls on Dec 10+ and finalizes on `zq9`, any downstream scorer requiring `t0` will never resolve, or if a pre-14:00 `t0` is paired with a Dec 10+ read, it mixes strips without checking `bench["strip"]` equality.

2. **Missing lower/upper range ordering check on `cur_range`**
   ```python
   range_ok = (len(cur_range) == 2
               and all(isinstance(x, (int, float))
                       and not isinstance(x, bool)
                       and math.isfinite(x)
                       for x in cur_range))
   ```
   If `effr` is `None` (so `_range_suspect` returns early), `cur_range = [4.00, 3.75]` or `[0.0, 0.0]` or negative numbers passes `range_ok` and finalizes `incr["jan"]` (~400bp error on `[0.0, 0.0]`). Check `cur_range[1] > cur_range[0]` (or `abs(cur_range[1] - cur_range[0] - 0.25) < 1e-6` and plausible bounds, matching whatever `_range_suspect` enforces).

---

### 2. MINORs

1. **Precision / rounding mismatch vs `_incremental_bps`**
   ```python
   incr["jan"] = round((jan_exp - sum(cur_range) / 2) * 100, 2)
   ```
   Verify that `_incremental_bps` rounds to 2 decimal places and computes `jan_exp` identically (specifically whether `_incremental_bps` rounds `_expected_rate` before subtracting or keeps full float precision). If `_incremental_bps` already computes `front == "jan"` incremental against `cur_range`, why did `_incremental_bps(probs, cur_range, "jan")` return `None` in the first place? (See PONYTAIL 1.)

2. **Hardcoded `"NOV 26"` patch leaks contract topology into caller**
   ```python
   if on_new_strip:
       settled = settled | {"NOV 26"}
   ```
   `_freshness` / `_stale_legs` evidently iterate over a hardcoded pre-Dec-9 contract tuple containing `"NOV 26"` while ignoring `"APR 27"` / `"MAY 27"` if not in that list. If `_stale_legs` checks a static list of legs rather than `bar_ts.keys()`, new legs (`APR 27`, `MAY 27`) on `zq9` might never be checked for staleness! (Cannot verify without `_stale_legs` / `_freshness` definition — see Section 3.)

---

### 2b. PONYTAIL pass

1. **Duplicated front-meeting incremental & hike logic inside `benchmark_at`**
   - Lines 1005–1026 patch `incr["jan"]` after calling `_incremental_bps(probs, cur_range, front)`. When `front == "jan"`, Jan *is* the front meeting, whose incremental is always `E[R_jan] - mid(cur_range)` (just as `front == "dec"` was `E[R_dec] - mid(cur_range)`). Fixing `_incremental_bps` to key off `front` instead of hardcoding `"dec"` eliminates the 22-line `if on_new_strip:` patch in `benchmark_at`.
   - Lines 953–958:
     ```python
     strip_mod = zq9 if on_new_strip else fb
     out = strip_mod.intraday_probs(probe_et, range_date=range_date)
     ```
   - Lines 990–991 & 1086–1087 compute `("post_dec9" if on_new_strip else "fedwatch_fallback")` twice; bind `strip_name` once next to `on_new_strip`.
   - Helper `_is_num(x)` (`isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)`) is written out inline twice (lines 1020–1023 and 1061–1063).

---

### 3. Missing context (cannot judge from diff alone)

1. **`_stale_legs` and `_freshness` implementations:** Why did missing `"NOV 26"` wedge `_freshness`, and does that same hardcoded contract list mean `zq9`'s new legs (`FEB 27`, `APR 27`, `MAY 27`) are **skipped** by `_stale_legs` / `_freshness`? If `_freshness` only inspects a hardcoded pre-Dec-9 contract set (`NOV 26`..`MAR 27`), then stale `APR 27` / `MAY 27` bars (which determine `mar27_hike` and Mar probabilities) will silently pass as fresh — **that would be a BLOCKER**.
2. **`zq_strip_post_dec9.py` (`zq9.intraday_probs`):** Confirm return schema (`jan27_hike`/`mar27_hike` units in `[0, 100]` matching `_hike_pct`, `meetings` date strings matching `BENCH_MEETING`, and `current_range` behavior when `range_date` is Dec 10+).
3. **`_incremental_bps` and `missing_incr` check (lines 970–1000 / 1027–1040):** Need to see `missing_incr` to confirm `"dec": None` in `incr` does not trip `missing_incr` when `front == "jan"`, and what happens if `front == "dec"` is ever passed with `at_et >= POST_DEC9_ET` (e.g., late refresh/read of a Dec meeting window).
4. **Downstream consumers of `bench["hike_pct"]` and `bench["strip"]`:** Whether scoring/delta code refuses to diff two `bench` dicts with different `bench["strip"]` values.

VERDICT: BLOCKER

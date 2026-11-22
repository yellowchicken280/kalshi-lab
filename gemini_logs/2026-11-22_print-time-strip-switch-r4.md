# Code review — print-time-strip-switch-r4 (2026-11-22)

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
index 205c42c..b050ae9 100644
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
@@ -433,6 +442,15 @@ def _parse_bucket(label):
         return None
 
 
+def _is_num(x):
+    """A real number for arithmetic: int/float, not bool, finite.
+    (bool is a subclass of int: isinstance(True, (int, float)) is
+    True and math.isfinite(True) is True, so a bool must be excluded
+    explicitly or it finalizes as 1.0%.)"""
+    return (isinstance(x, (int, float)) and not isinstance(x, bool)
+            and math.isfinite(x))
+
+
 def _valid_probs(probs):
     """True when a distribution is usable: non-empty, buckets summing
     within 1.0pp of 100 (cme_fedwatch rounds to 0.1%, so 99.9/100.1
@@ -929,15 +947,38 @@ def benchmark_at(at_et, front, min_bar_et=None, now_et=None):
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
@@ -955,6 +996,8 @@ def benchmark_at(at_et, front, min_bar_et=None, now_et=None):
             effr = None
         bench.update({"kind": ("zq_intraday_5m" if fresh
                                else "zq_intraday_pending"),
+                      "strip": ("post_dec9" if on_new_strip
+                                else "fedwatch_fallback"),
                       "current_range": cur_range,
                       "target_source": out.get("target_source"),
                       "range_suspect": _range_suspect(effr, cur_range),
@@ -968,6 +1011,32 @@ def benchmark_at(at_et, front, min_bar_et=None, now_et=None):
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
+                # None, so check here: two finite numbers, upper >
+                # lower, 25bp wide (the FOMC's range width), within
+                # [0, 25]%. An invalid range leaves the Jan
+                # incremental None and the benchmark pending via the
+                # missing_incr check below.
+                range_ok = (len(cur_range) == 2
+                            and all(_is_num(x) for x in cur_range)
+                            and cur_range[1] > cur_range[0]
+                            and abs(cur_range[1] - cur_range[0] - 0.25)
+                            < 1e-9
+                            and 0.0 <= cur_range[0]
+                            and cur_range[1] <= 25.0)
+                if jan_exp is not None and range_ok:
+                    incr["jan"] = round(
+                        (jan_exp - sum(cur_range) / 2) * 100, 2)
             # A corrupt or incomplete distribution must not finalize
             # the benchmark: do_refresh skips zq_intraday_5m rows, so
             # finalizing here would freeze the incremental at None
@@ -985,18 +1054,47 @@ def benchmark_at(at_et, front, min_bar_et=None, now_et=None):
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
+                    bad = [k for k in ("jan", "mar")
+                           if not _is_num(hike[k])]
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
 
 
@@ -1346,7 +1444,11 @@ def passthroughs(pre_row, row, bench_key, dec_decided=False):
     cumulative-tail hike % — the incremental is modal-free. Each leg
     is scored against its own meeting (_leg_meeting, falling back to
     bench_key for non-Fed legs). Requires the pre and post rows to
-    carry the SAME benchmark kind (both zq_intraday_5m), and every
+    carry the SAME benchmark kind (both zq_intraday_5m) and the same
+    benchmark strip (post_dec9 vs fedwatch_fallback — the Dec 10
+    switch changes the hike definition, so cross-strip subtraction
+    would mix definitions; rows written before the strip field
+    existed carry none and are compatible), and every
     contract the meeting's incremental requires (REQUIRED_CONTRACTS:
     the transitive closure through the bootstrap chain — JAN/FEB
     for dec and jan, plus APR/MAY for mar; DEC 26 and MAR 27 are inert
@@ -1390,6 +1492,21 @@ def passthroughs(pre_row, row, bench_key, dec_decided=False):
     if (pre_bench.get("kind") != "zq_intraday_5m"
             or bench.get("kind") != "zq_intraday_5m"):
         return [], "benchmark kinds differ or not intraday"
+    # Cross-strip guard (SPR-004 workstream c): the Dec 10 switch
+    # changes the hike definition (modal-conditioned -> exact step)
+    # and the Jan incremental's anchor, so a pre row and a post row
+    # from different strips must never be subtracted. No release's
+    # windows straddle midnight Dec 10, so this trips only on a
+    # hand-built or future straddling release; rows written before
+    # the strip field existed carry no strip and pair only with
+    # same-era rows, so a missing field is compatible, never a
+    # match across strips.
+    pre_strip = pre_bench.get("strip")
+    post_strip = bench.get("strip")
+    if (pre_strip is not None and post_strip is not None
+            and pre_strip != post_strip):
+        return [], ("benchmark strips differ (pre " + str(pre_strip)
+                    + " vs post " + str(post_strip) + "); not scored")
     stale = set(bench.get("stale_legs") or [])
     pre_quiet = set(pre_bench.get("quiet_legs") or [])
     post_quiet = set(bench.get("quiet_legs") or [])
@@ -2578,12 +2695,16 @@ def selftest():
     # 14.2pp); the Mar leg is SKIPPED (its step moved 0.01bp, below
     # the 0.5bp noise floor) and the note names both.
     def _bench(probs, incr, stale=(), current_range=(3.75, 4.00),
-               bar_ts=None, at_et=None, quiet=(), range_suspect=False):
-        return {"kind": "zq_intraday_5m", "current_range": current_range,
-                "meetings": probs, "stale_legs": list(stale),
-                "incremental_bps": incr, "bar_ts": bar_ts or {},
-                "at_et": at_et, "quiet_legs": list(quiet),
-                "range_suspect": range_suspect}
+               bar_ts=None, at_et=None, quiet=(), range_suspect=False,
+               strip=None):
+        out = {"kind": "zq_intraday_5m", "current_range": current_range,
+               "meetings": probs, "stale_legs": list(stale),
+               "incremental_bps": incr, "bar_ts": bar_ts or {},
+               "at_et": at_et, "quiet_legs": list(quiet),
+               "range_suspect": range_suspect}
+        if strip is not None:
+            out["strip"] = strip
+        return out
     pre = {"legs": [{"ticker": "KXFEDDECISION-26DEC-H25", "mid_c": 50.0},
                     {"ticker": "KXFEDDECISION-27JAN-H25", "mid_c": 20.0},
                     {"ticker": "KXFEDDECISION-27MAR-H25", "mid_c": 36.0},
@@ -2758,6 +2879,28 @@ def selftest():
           passthroughs(pre, {**row, "benchmark": {
               "kind": "zq_intraday_pending",
               "incremental_bps": {"jan": 12.63}}}, "jan")[0] == [])
+    # A pre row and a post row from different strips are never
+    # subtracted (the Dec 10 switch changes the hike definition);
+    # same-strip rows score exactly as strip-less rows do.
+    check("mixed benchmark strips score nothing",
+          passthroughs(
+              {**pre, "benchmark": _bench(
+                  nov10_pre, {"dec": 24.32, "jan": 9.19, "mar": 13.29},
+                  strip="fedwatch_fallback")},
+              {**row, "benchmark": _bench(
+                  nov10_t2m, {"dec": 27.87, "jan": 12.63, "mar": 13.30},
+                  strip="post_dec9")}, "jan")
+          == ([], "benchmark strips differ (pre fedwatch_fallback "
+                   "vs post post_dec9); not scored"))
+    check("same-strip rows score as strip-less rows",
+          passthroughs(
+              {**pre, "benchmark": _bench(
+                  nov10_pre, {"dec": 24.32, "jan": 9.19, "mar": 13.29},
+                  strip="fedwatch_fallback")},
+              {**row, "benchmark": _bench(
+                  nov10_t2m, {"dec": 27.87, "jan": 12.63, "mar": 13.30},
+                  strip="fedwatch_fallback")}, "jan")[0]
+          == passthroughs(pre, row, "jan")[0])
     # _modal_lower is deterministic on an exact tie (lowest bucket
     # wins) and None on an unparseable label.
     check("_modal_lower breaks an exact tie toward the lowest bucket",
@@ -2798,10 +2941,6 @@ def selftest():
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
@@ -2819,21 +2958,26 @@ def selftest():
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
@@ -2852,6 +2996,150 @@ def selftest():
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
+        # An inverted range (upper < lower) is malformed too, even
+        # with two finite numbers in it.
+        def _inverted_range_probs(at_et, range_date=None):
+            out = _stub_zq9_probs(at_et, range_date=range_date)
+            out["effr"] = None
+            out["current_range"] = (4.00, 3.75)
+            return out
+        zq9.intraday_probs = _inverted_range_probs
+        bench = benchmark_at(datetime(2026, 12, 10, 8, 29, tzinfo=ET),
+                             "jan",
+                             now_et=datetime(2026, 12, 10, 9, 15,
+                                             tzinfo=ET))
+        check("an inverted range stays pending, not a wrong midpoint",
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

* **Cross-strip subtraction bypass when pairing historical (`strip=None`) rows with new (`post_dec9`) rows:**
  ```python
    pre_strip = pre_bench.get("strip")
    post_strip = bench.get("strip")
    if (pre_strip is not None and post_strip is not None
            and pre_strip != post_strip):
        return [], ("benchmark strips differ (pre " + str(pre_strip)
                    + " vs post " + str(post_strip) + "); not scored")
  ```
  Rows written before this deploy have `strip` absent (`None`), which implicitly means `"fedwatch_fallback"` (since `post_dec9` did not exist). If a pre-row captured before this deploy (`pre_strip is None`) is ever paired with a post-row captured on/after Dec 10 (`post_strip == "post_dec9"`), this guard evaluates to `False` and allows subtracting incompatible hike definitions and Jan incremental anchors. Default missing `strip` to `"fedwatch_fallback"`:
  ```python
  pre_strip = pre_bench.get("strip") or "fedwatch_fallback"
  post_strip = bench.get("strip") or "fedwatch_fallback"
  if pre_strip != post_strip:
  ```

### 2. MINORs

* **Silent `range_suspect = False` when `effr` is present alongside a malformed `cur_range`? Or unhandled unpack exception in `_range_suspect`:**
  The comment at lines 1021–1025 notes:
  ```python
                # _range_suspect
                # unpacks it first, but returns early when effr is
                # None, so check here:
  ```
  If `out["current_range"]` is malformed (e.g., `[]` or `(4.00, 3.75)`) *and* `effr` is **not** `None`:
  1. If `len(cur_range) != 2`, `_range_suspect(effr, cur_range)` at line 1003 raises `ValueError` on unpack, hitting the `except Exception` block and losing all diagnostic metadata (turning into generic `"intraday ZQ strip unusable"` instead of the structured `"benchmark incomplete"`).
  2. If `cur_range == (4.00, 3.75)` (inverted) and `effr == 3.9`, `_range_suspect` runs before `range_ok` and could record misleading `range_suspect` state on the pending dict. Validating `cur_range` right after `cur_range = list(out["current_range"])` handles both cleanly.

* **Step hike percentage bounds not checked:**
  `bad = [k for k in ("jan", "mar") if not _is_num(hike[k])]` allows negative numbers or `> 100.0` (e.g., `0.574` vs `57.4` unit mixup or negative probability from noisy ZQ bootstrap if unclamped in `zq9`) to finalize permanently. Checking `0.0 <= hike[k] <= 100.0` (or whatever tolerance `_valid_probs` uses) is safer if `do_refresh` permanently freezes finalized rows.

### 2b. PONYTAIL pass

* **Redundant `cur_range[1] > cur_range[0]` check:**
  ```python
                range_ok = (len(cur_range) == 2
                            and all(_is_num(x) for x in cur_range)
                            and cur_range[1] > cur_range[0]
                            and abs(cur_range[1] - cur_range[0] - 0.25)
                            < 1e-9
  ```
  `abs(cur_range[1] - cur_range[0] - 0.25) < 1e-9` already mathematically guarantees `cur_range[1] > cur_range[0]`. Delete `and cur_range[1] > cur_range[0]`.

* **Jan incremental special-case split across `_incremental_bps` and `benchmark_at`:**
  `_incremental_bps(probs, cur_range, front)` already receives `probs`, `cur_range`, and `front` (which is `"jan"` post-Dec-9). Why does `_incremental_bps` leave `incr["jan"]` as `None` when `front == "jan"`, forcing `benchmark_at` to recompute `E[R_jan] - mid(cur_range)` inline? Putting the `front == "jan"` anchor logic inside `_incremental_bps` (just like `front == "dec"` presumably anchors `"dec"` to `mid(cur_range)`) would eliminate the inline patch-up in `benchmark_at`.

* **`NOV 26` hardcoded in `benchmark_at` instead of `zq_strip_post_dec9` or `_stale_legs`:**
  `settled = settled | {"NOV 26"}` leaks contract-calendar knowledge of the old strip's contract set into `benchmark_at` because `_stale_legs` / `_freshness` apparently checks contracts outside `bar_ts.keys()`. Either `zq9` should report `"NOV 26"` in `settled_legs` or `_stale_legs` shouldn't demand bars for pre-strip contracts after Nov 30.

### 3. Missing Context

* **`zq_strip_post_dec9.py` implementation:** Cannot verify `zq9.intraday_probs` signature, return schema (`jan27_hike`/`mar27_hike` scaling as `0..100` vs `0..1`, clamping, `current_range` sourcing on Dec 10 before NY Fed publishes Dec 9 EFFR/target), or when `zq9` itself sunsets.
* **`_incremental_bps`, `missing_incr` check (lines 1040–1053), `_freshness`, `_stale_legs`, and `REQUIRED_CONTRACTS`:** Not in diff. Cannot verify:
  1. Whether `missing_incr` checks only `front` (`"jan"`) or also `"mar"` (if `"mar"` is unchecked when `front == "jan"`, a valid `"jan"` with a corrupt `"mar"` distribution would finalize with `incr["mar"] = None` while `hike["mar"]` is present).
  2. Whether `REQUIRED_CONTRACTS` in `passthroughs` expects `"NOV 26"` or `"DEC 26"` in `bar_ts` / `quiet_legs` for `"jan"`/`"mar"` legs on `post_dec9` rows (the docstring at line 1453 says *"JAN/FEB for dec and jan, plus APR/MAY for mar; DEC 26 and MAR 27 are inert"*, which matches `_stub_zq9_probs`, but the code isn't visible).
* **`range_date` calculation above line 947:** Not shown; cannot verify what `range_date` is passed for windows around midnight ET Dec 10.

VERDICT: BLOCKER

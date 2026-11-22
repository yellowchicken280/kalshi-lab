# Code review — print-time-strip-switch-r2 (2026-11-22)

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
index 205c42c..9f56d52 100644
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
@@ -929,15 +935,38 @@ def benchmark_at(at_et, front, min_bar_et=None, now_et=None):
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
@@ -955,6 +984,8 @@ def benchmark_at(at_et, front, min_bar_et=None, now_et=None):
             effr = None
         bench.update({"kind": ("zq_intraday_5m" if fresh
                                else "zq_intraday_pending"),
+                      "strip": ("post_dec9" if on_new_strip
+                                else "fedwatch_fallback"),
                       "current_range": cur_range,
                       "target_source": out.get("target_source"),
                       "range_suspect": _range_suspect(effr, cur_range),
@@ -968,6 +999,16 @@ def benchmark_at(at_et, front, min_bar_et=None, now_et=None):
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
@@ -985,18 +1026,48 @@ def benchmark_at(at_et, front, min_bar_et=None, now_et=None):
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
+                           if not isinstance(hike[k], (int, float))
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
 
 
@@ -2798,10 +2869,6 @@ def selftest():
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
@@ -2819,21 +2886,26 @@ def selftest():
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
@@ -2852,6 +2924,101 @@ def selftest():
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

* **Silent boolean pass in `hike_pct` numeric validation**
  ```python
  bad = [k for k in ("jan", "mar")
         if not isinstance(hike[k], (int, float))
         or not math.isfinite(hike[k])]
  ```
  In Python, `bool` is a subclass of `int`: `isinstance(True, (int, float))` is `True` and `math.isfinite(True)` is `True` (`math.isfinite(False)` is also `True`). If a malformed strip returns a boolean (`True`/`False`) for `jan27_hike` or `mar27_hike`, it will pass validation and finalize into `hike_pct` (serializing as `true`/`false` in JSON, or computing as `1.0`/`0.0` percent in downstream math).
  Fix: add `isinstance(hike[k], bool) or` before `not isinstance(hike[k], (int, float))`.

* **Unchecked `cur_range` structure before arithmetic**
  ```python
  cur_range = list(out["current_range"])
  ...
  if jan_exp is not None and cur_range is not None:
      incr["jan"] = round(
          (jan_exp - sum(cur_range) / 2) * 100, 2)
  ```
  1. `cur_range` was just bound via `list(...)`, so `cur_range is not None` is tautologically `True`.
  2. If `out["current_range"]` is malformed (e.g. length != 2, empty `[]`, or contains `None`/booleans), `sum(cur_range) / 2` silently computes a wrong midpoint (e.g. `sum([]) / 2 == 0.0` -> `incr["jan"] = round(jan_exp * 100, 2)`, ~400 bps instead of ~15 bps; `sum([3.75]) / 2 == 1.875`). Validate `len(cur_range) == 2` and numeric (non-bool) finite bounds before taking the midpoint.

---

### 2. MINORs

* **Misleading comment on exact-boundary behavior**
  ```python
  # The switch keys off the instant actually read (at_et - 1s), so a window
  # exactly on the boundary reads the strip serving that instant.
  probe_et = at_et - timedelta(seconds=1)
  on_new_strip = probe_et >= POST_DEC9_ET
  ```
  A window `at_et` *exactly on* `POST_DEC9_ET` (`2026-12-10 00:00:00 ET`) has `probe_et = 2026-12-09 23:59:59 ET`, so `on_new_strip` is `False` (it calls `fb.intraday_probs`, which raises since it's post-Dec 9 14:00 ET), contradicting line 278 ("windows at/after this instant read their benchmark from `zq_strip_post_dec9`"). In practice print-time windows aren't at midnight, so this is minor, but the top-level doc comment on `POST_DEC9_ET` says `at_et` ("windows at/after") while the code tests `probe_et`.

---

### 2b. PONYTAIL pass

* **Inlined Jan incremental patch duplicates `_incremental_bps` responsibility**
  Lines 1002–1011 patch `incr["jan"]` inside `benchmark_at` right after calling `_incremental_bps(probs, cur_range, front)`. `_incremental_bps` already accepts `front` (which is `"jan"` post-Dec-9 decision!) specifically to know which meeting is the front meeting anchored against `cur_range`. Fixing `_incremental_bps` (or seeing why `_incremental_bps(..., front="jan")` left `incr["jan"]` as `None`) avoids split logic between helper and caller.
* **Duplicated ternary `"post_dec9" if on_new_strip else "fedwatch_fallback"`**
  Appears at lines 987–988 and 1068–1069. Bind `strip_name = "post_dec9" if on_new_strip else "fedwatch_fallback"` once next to `on_new_strip` (collapses 6 lines into 3).
* **`if/else` dispatch on `intraday_probs`**
  Lines 950–955 collapse from 6 lines to 2:
  ```python
  mod = zq9 if on_new_strip else fb
  out = mod.intraday_probs(probe_et, range_date=range_date)
  ```
* **Hardcoding `"NOV 26"` in `benchmark_at` to appease `_freshness`**
  Lines 962–969 inject `"NOV 26"` into `settled` (which also leaks `"NOV 26"` into the persisted `bench["settled_legs"]` output for a strip that never traded `NOV 26`) solely because `_stale_legs` / `_freshness` evidently iterates over a hardcoded leg list expecting `NOV 26`. Updating the leg list / `_freshness` for `front == "jan"` (or checking `bar_ts.keys()`) avoids polluting `settled_legs` on `post_dec9` records.

---

### 3. Missing context (cannot judge from diff alone)

* **`zq_strip_post_dec9` module contract**: Cannot verify that `zq9.intraday_probs` has the exact signature `(probe_et, range_date=...)`, returns `jan27_hike` / `mar27_hike` in percentage points `[0, 100]` (matching `_hike_pct` scale rather than `[0, 1]` probabilities), or uses the exact date keys in `BENCH_MEETING` (`"2027-01-27"`, `"2027-03-17"`).
* **`_stale_legs` and `_freshness` leg list**: Cannot see whether `zq9` introduces new legs (`APR 27`, `MAY 27` appear in the selftest stub) that `_stale_legs` / `_freshness` ignores if it checks a static pre-Dec-9 leg tuple (`NOV 26`..`MAR 27`). If `_stale_legs` only checks old legs, stale `APR 27` / `MAY 27` bars on the new strip would go undetected!
* **Incomplete-incremental guard (lines 1012–1027, elided in diff)**: Cannot see which keys of `incr` are checked for `None` when `front == "jan"` (`incr["dec"]` is `None` on the new strip; presuming the guard checks `[k for k in ("jan", "mar")]` when `front == "jan"`, and checks `mar` as well as `jan`).
* **Downstream consumers of `bench["hike_pct"]["dec"] == None` and `bench["meetings"]["dec"] == None`**: Cannot verify from this diff that `do_refresh`, scoring, and Kalshi comparison code safely handle `None` for `"dec"` on finalized `zq_intraday_5m` rows.

VERDICT: BLOCKER

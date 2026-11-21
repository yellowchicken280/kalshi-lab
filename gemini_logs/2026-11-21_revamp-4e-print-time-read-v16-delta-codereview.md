# Code review — revamp-4e-print-time-read-v16-delta (2026-11-21)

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
diff --git a/tmp/print_time_read_v15.py b/print_time_read.py
index 089d41c..94b6e7f 100644
--- a/tmp/print_time_read_v15.py
+++ b/print_time_read.py
@@ -249,6 +249,7 @@ hypothesis read. The live_trade / hypothesis_reads imports are lazy
 Kalshi keys present.
 """
 import argparse
+import copy
 import fcntl
 import json
 import math
@@ -707,14 +708,14 @@ def _freshness(bar_ts, feed_head_ts, at_et, now_et, settled=()):
         # recorded in quiet_legs and gets the passthrough caveat (v9
         # MINOR 6) — a leg scored on a bar up to SKEW_MAX_MIN before
         # the floor must say so.
-        if head is not None and head >= floor:
-            if bar_closed:
-                quiet.append(m)
-            else:
-                lagging.append(m)
-            continue
-        if (feed_advanced
-                and now_et >= floor + timedelta(minutes=QUIET_MIN)):
+        # QUIET_MIN (120) >= 30, so the quiet escape (feed
+        # advanced + 120 min) already implies bar_closed (feed
+        # advanced + 30 min) — one condition covers both paths
+        # (v15 P2; verified equivalent by the selftest's quiet
+        # fixtures).
+        if ((head is not None and head >= floor and bar_closed)
+                or (feed_advanced
+                    and now_et >= floor + timedelta(minutes=QUIET_MIN))):
             quiet.append(m)
         else:
             lagging.append(m)
@@ -791,12 +792,38 @@ def _bench_at(release, window, legs_read_dt=None):
     anchor to window_dt: the read completes before the release, so
     the legs-read time and the window time share the same 5m bar
     floor. A missing/unparseable legs-read time falls back to
-    window_dt."""
+    window_dt. A Yahoo 5m bar stamped B closes at B+5m, so the
+    anchor is the last CLOSED bar once one has closed (v15 BLOCKER
+    1): returning the raw legs-read time (e.g. 10:30:02) would let
+    at_et-1s select the bar in progress ([10:30, 10:35)), whose
+    final close reflects ZQ trades up to ~5 min AFTER the Kalshi
+    quotes — look-ahead. Once floor_5m(legs_read_dt) is at least one
+    bar past the release, return that floor (at_et-1s then selects
+    [floor-5m, floor)); before that (t2m in [T+2m, T+5m)) no
+    post-print bar has closed, so the raw read time stands and the
+    in-progress post-print bar is the design (its last trade is the
+    best available post-print price)."""
     if window in ("t2m", "t120m") and legs_read_dt is not None:
+        floor = legs_read_dt.replace(
+            minute=(legs_read_dt.minute // 5) * 5, second=0,
+            microsecond=0)
+        if floor >= release_dt(release) + timedelta(minutes=5):
+            return floor
         return legs_read_dt
     return window_dt(release, window)
 
 
+def _legs_read_dt(row):
+    """A row's legs-read time as an ET datetime, or None (missing /
+    unparseable -> the benchmark anchors to the nominal window time).
+    legs_read_ts is stored as UTC ISO; convert to ET."""
+    try:
+        return datetime.fromisoformat(
+            (row or {}).get("legs_read_ts") or "").astimezone(ET)
+    except (ValueError, TypeError):
+        return None
+
+
 def benchmark_at(at_et, front, min_bar_et=None, now_et=None):
     """ZQ benchmark for one moment. Always returns a benchmark dict.
 
@@ -1026,12 +1053,18 @@ def _load_rows(path):
     return rows
 
 
-def _find_row(rows, release, window):
+def _find_row(rows, release, window, skip_early=False):
     """Latest row for (release, window), or None. Rows are keyed by
     (release, window) only — one live read per window serves every
-    hypothesis in the family; --hypothesis is a label, not a key."""
+    hypothesis in the family; --hypothesis is a label, not a key.
+    skip_early skips forced-early rows (v15 MINOR 1): an early
+    --force connectivity check must not block the scheduled on-time
+    read, and pass-throughs must score against the on-time pre
+    baseline, not the early one."""
     for r in reversed(rows):
         if r.get("release") == release and r.get("window") == window:
+            if skip_early and r.get("early"):
+                continue
             return r
     return None
 
@@ -1236,13 +1269,17 @@ def _skew_block(bench, meeting, label):
             bars.append(_parse_bar_ts(ts))
         except (ValueError, TypeError):
             continue
-    if len(bars) < 2:
+    if not bars:
         return None
-    spread = (max(bars) - min(bars)).total_seconds() / 60
-    if spread > SKEW_MAX_MIN:
-        return (f"{label} benchmark strip too desynchronized for the "
-                f"window (required bars span {spread:.0f} min; max "
-                f"{SKEW_MAX_MIN} min)")
+    # Spread needs two bars; age needs only one (v15 MINOR 2): a lone
+    # required bar (the rest settled/inert/missing) must still be
+    # age-capped.
+    if len(bars) >= 2:
+        spread = (max(bars) - min(bars)).total_seconds() / 60
+        if spread > SKEW_MAX_MIN:
+            return (f"{label} benchmark strip too desynchronized for "
+                    f"the window (required bars span {spread:.0f} min; "
+                    f"max {SKEW_MAX_MIN} min)")
     age = (floor - min(bars)).total_seconds() / 60
     if age > MAX_BAR_AGE_MIN:
         return (f"{label} benchmark strip too old for the window "
@@ -1288,10 +1325,13 @@ def passthroughs(pre_row, row, bench_key, dec_decided=False):
     """
     if pre_row is None or row is None:
         return [], "no pre row"
-    # A forced-early row pairs Kalshi quotes from legs_read_ts with a
-    # ZQ benchmark at window_dt — different times, so the ratio would
-    # divide a move over one window by a move over another. Block it
-    # (and any post window scored against an early pre baseline).
+    # A forced-early row pairs Kalshi quotes with a ZQ benchmark
+    # from a different time, so the ratio would divide a move over
+    # one window by a move over another. Block it (and any post window
+    # scored against an early pre baseline). For pre, "early" means
+    # forced before T-5m (its benchmark is at window_dt while the
+    # quotes are earlier); for t2m/t120m it means the read started
+    # before the window opened (the quotes may even be pre-release).
     # ("early" means forced before the earliest permitted time — a
     # pre read inside the [T-5m, T) grace is NOT early, v12 BLOCKER 1.)
     if row.get("early") or pre_row.get("early"):
@@ -1304,6 +1344,7 @@ def passthroughs(pre_row, row, bench_key, dec_decided=False):
         return [], "benchmark kinds differ or not intraday"
     stale = set(bench.get("stale_legs") or [])
     pre_quiet = set(pre_bench.get("quiet_legs") or [])
+    post_quiet = set(bench.get("quiet_legs") or [])
     pre_legs = {l["ticker"]: l for l in pre_row.get("legs", [])}
     # Per-meeting benchmark move (or the reason it cannot be scored).
     # guard_blocked records the meetings where the H25 tail guard
@@ -1432,7 +1473,6 @@ def passthroughs(pre_row, row, bench_key, dec_decided=False):
             caveats.append(f"{leg['ticker']}: baseline " +
                            ", ".join(sorted(pre_quiet & req)) +
                            " quiet (last-trade price)")
-        post_quiet = set(bench.get("quiet_legs") or [])
         if post_quiet & req:
             caveats.append(f"{leg['ticker']}: post-print " +
                            ", ".join(sorted(post_quiet & req)) +
@@ -1533,7 +1573,8 @@ def do_read(release, window, tickers, bench_key, hypothesis, force):
     """
     now_et = datetime.now(ET)
     early = _check_early(release, window, now_et, force)
-    if not force and _find_row(_load_rows(OUT), release, window) is not None:
+    if not force and _find_row(_load_rows(OUT), release, window,
+                               skip_early=True) is not None:
         raise SystemExit(
             f"{release} {window} already recorded in {OUT.name} "
             "(re-run with --force to append a second read)")
@@ -1573,23 +1614,18 @@ def do_read(release, window, tickers, bench_key, hypothesis, force):
         min_bar_et=min_bar)
     with _locked(OUT):
         rows = _load_rows(OUT)
-        if _find_row(rows, release, window) is not None and not force:
+        if _find_row(rows, release, window,
+                     skip_early=True) is not None and not force:
             raise SystemExit(
                 f"{release} {window} already recorded in {OUT.name} "
                 "(re-run with --force to append a second read)")
-        pre = (_find_row(rows, release, "pre")
+        pre = (_find_row(rows, release, "pre", skip_early=True)
                if window in ("t2m", "t120m") else None)
-        pts, pts_note = ([], None)
-        if window in ("t2m", "t120m"):
-            # The dict passthroughs sees must carry release/window/
-            # early: it blocks forced-early rows (v12 BLOCKER 1 —
-            # the old partial dict silently skipped that block here)
-            # and needs dec_decided for the dec-settlement skip.
-            pts, pts_note = passthroughs(
-                pre, {"release": release, "window": window,
-                      "early": early, "legs": legs,
-                      "benchmark": bench},
-                bench_key, dec_decided=dec_decided)
+        # Build the row once and pass IT to passthroughs (v15 P3):
+        # it already carries release/window/early/legs/benchmark,
+        # which is what the early-block and the dec-settlement skip
+        # read (the old throwaway partial dict silently skipped the
+        # early block here, v12 BLOCKER 1).
         row = _base_row(release, window, bench_key, hypothesis, False)
         row.update({"legs_read_ts": legs_read_ts,
                     "window_lag_min": window_lag_min,
@@ -1600,8 +1636,13 @@ def do_read(release, window, tickers, bench_key, hypothesis, force):
                         _range_changed((pre or {}).get("benchmark"), bench)
                         if window in ("t2m", "t120m") and pre is not None
                         else False),
-                    "passthrough": pts,
-                    "passthrough_note": pts_note})
+                    "passthrough": [],
+                    "passthrough_note": None})
+        if window in ("t2m", "t120m"):
+            pts, pts_note = passthroughs(
+                pre, row, bench_key, dec_decided=dec_decided)
+            row["passthrough"] = pts
+            row["passthrough_note"] = pts_note
         _write_row(OUT, row)
     return row
 
@@ -1631,74 +1672,68 @@ def do_refresh(release, now_et=None):
         raise SystemExit(f"no rows for {release} in {OUT.name} — read "
                          "the windows first")
     front = release_front(release)
-    # One dict for fetched benches, fresh or pending: the apply phase
-    # merges them anyway, and the per-row finalized guard below is
-    # what protects finalized rows (v14 P4).
-    fetched = {}
-    for window in targets:
-        row = _find_row(rows, release, window)
+    # One benchmark per distinct (window, bench_at) among
+    # NON-finalized rows (v15 BLOCKER 2). A --force re-read of a
+    # window has a different legs-read time, so keying by window
+    # alone would stamp one row's benchmark onto another and finalize
+    # it against the wrong ZQ move — and a concurrent do_read --force
+    # appending a pending row mid-refresh would have that row stamped
+    # with the earlier row's finalized benchmark, freezing it. Rows
+    # already finalized are never re-fetched and never overwritten
+    # below. A pending benchmark is still applied (it carries newer
+    # diagnostics — bar_ts / feed_head_ts / note — than the
+    # short-circuited live read's bar_ts {}, v13 MINOR 1 — and no
+    # derived numbers, so replacing it loses nothing).
+    pending_keys = {}
+    for row in rows:
+        if row.get("release") != release:
+            continue
+        window = row.get("window")
+        if window not in ("pre", "t2m", "t120m"):
+            continue
         if (row.get("benchmark") or {}).get("kind") == "zq_intraday_5m":
+            continue
+        bench_at = _bench_at(release, window, _legs_read_dt(row))
+        pending_keys.setdefault((window, bench_at.isoformat()), bench_at)
+    for window in targets:
+        if not any(w == window for (w, _i) in pending_keys):
             print(f"{release} {window}: benchmark already fresh "
                   "(zq_intraday_5m)")
-            fetched[window] = row["benchmark"]
-            continue
+    fetched = {}
+    for (window, _iso), bench_at in pending_keys.items():
         min_bar = release_dt(release) if window in ("t2m", "t120m") else None
-        # Anchor a post-print refresh to the row's stored legs-read
-        # time when present (v14 MINOR 2); a missing/unparseable one
-        # falls back to the nominal window time.
-        legs_read_dt = None
-        if window in ("t2m", "t120m"):
-            try:
-                legs_read_dt = datetime.fromisoformat(
-                    row.get("legs_read_ts") or "").astimezone(ET)
-            except (ValueError, TypeError):
-                legs_read_dt = None
-        bench = benchmark_at(
-            _bench_at(release, window, legs_read_dt), front,
-            min_bar_et=min_bar, now_et=now_et)
+        bench = benchmark_at(bench_at, front, min_bar_et=min_bar,
+                             now_et=now_et)
+        fetched[(window, bench_at.isoformat())] = bench
         if bench.get("kind") != "zq_intraday_5m":
             print(f"{release} {window}: benchmark still pending "
                   f"({bench.get('note', 'unavailable')})")
-            # Keep the pending bench anyway: it carries newer
-            # diagnostics (bar_ts / feed_head_ts / note) than the
-            # short-circuited live read's bar_ts {} (v13 MINOR 1).
-            # It is applied below ONLY to rows still pending — a
-            # pending benchmark carries no derived numbers, so
-            # replacing it loses nothing.
-            fetched[window] = bench
-            continue
-        fetched[window] = bench
-        print(f"{release} {window}: benchmark filled "
-              f"({bench.get('kind')})")
+        else:
+            print(f"{release} {window}: benchmark filled "
+                  f"({bench.get('kind')})")
     # Reload AFTER the fetches, under the lock, and apply by key —
-    # to EVERY row for the window, not just the last (a --force
-    # re-read appends a second row; leaving the earlier one pending
-    # would fail every later --refresh with exit 1).
+    # each fetched benchmark goes ONLY to pending rows with the
+    # matching (window, bench_at). A row appended mid-refresh (by a
+    # concurrent read) has a bench_at that was not fetched, so it is
+    # left pending for a later --refresh instead of being stamped
+    # with another row's benchmark.
     with _locked(OUT):
         rows = _load_rows(OUT)
-        # Fresh and pending benches alike are applied by key; the
-        # per-row guard below (never overwrite a finalized benchmark)
-        # is what protects finalized rows, for both kinds.
-        for window, bench in fetched.items():
-            matches = [r for r in rows
-                       if r.get("release") == release
-                       and r.get("window") == window]
-            if not matches:
-                print(f"{release} {window}: row vanished during refresh "
-                      "— re-run --refresh")
+        for row in rows:
+            if row.get("release") != release:
                 continue
-            for row in matches:
-                # Never overwrite a FINALIZED row's benchmark: the
-                # benchmark is the measurement the row was scored on,
-                # and a later --refresh would silently rewrite it (a
-                # --force re-read appends a second row for the window,
-                # so the apply phase must skip the already-finalized
-                # one). Passthroughs are still recomputed for every row
-                # below, from each row's own (unchanged) benchmark.
-                if (row.get("benchmark") or {}).get("kind") != \
-                        "zq_intraday_5m":
-                    row["benchmark"] = bench
-        pre = _find_row(rows, release, "pre")
+            if (row.get("benchmark") or {}).get("kind") == \
+                    "zq_intraday_5m":
+                continue
+            window = row.get("window")
+            bench_at = _bench_at(release, window, _legs_read_dt(row))
+            bench = fetched.get((window, bench_at.isoformat()))
+            if bench is None:
+                continue
+            # deepcopy: the same bench dict must not alias across
+            # rows if `rows` is ever mutated downstream (v15 MINOR 4).
+            row["benchmark"] = copy.deepcopy(bench)
+        pre = _find_row(rows, release, "pre", skip_early=True)
         for row in [r for r in rows
                     if r.get("release") == release
                     and r.get("window") in ("t2m", "t120m")]:
@@ -1786,9 +1821,8 @@ def dry_run():
               f"Jan incr {incr}bp | leg mid {leg['mid_c']}c "
               f"({leg['source']}) | passthrough {row['passthrough']}")
     with _locked(OUT_DRYRUN):
-        with open(OUT_DRYRUN, "a") as f:
-            for r in rows_out:
-                f.write(json.dumps(r, allow_nan=False) + "\n")
+        for r in rows_out:
+            _write_row(OUT_DRYRUN, r)
     print(f"rows appended to {OUT_DRYRUN}")
 
 
@@ -2299,6 +2333,28 @@ def selftest():
           _check_early("cpi-oct", "t2m",
                        datetime(2026, 11, 10, 8, 31, 30, tzinfo=ET),
                        True) is True)
+    # _bench_at (v15 BLOCKER 1): once a post-print bar has closed,
+    # anchor to its boundary (at_et-1s then selects the last closed
+    # bar); before that, the raw read time stands (in-progress bar).
+    check("_bench_at anchors a t120m read to the last closed bar",
+          _bench_at("fomc-dec", "t120m",
+                    datetime(2026, 12, 9, 16, 0, 2, tzinfo=ET))
+          == datetime(2026, 12, 9, 16, 0, tzinfo=ET)
+          and _bench_at("cpi-oct", "t120m",
+                        datetime(2026, 11, 10, 10, 42, 10, tzinfo=ET))
+          == datetime(2026, 11, 10, 10, 40, tzinfo=ET)
+          and _bench_at("cpi-oct", "t2m",
+                        datetime(2026, 11, 10, 8, 36, 15, tzinfo=ET))
+          == datetime(2026, 11, 10, 8, 35, tzinfo=ET))
+    check("_bench_at keeps the raw time before any bar closed",
+          _bench_at("cpi-oct", "t2m",
+                    datetime(2026, 11, 10, 8, 32, tzinfo=ET))
+          == datetime(2026, 11, 10, 8, 32, tzinfo=ET)
+          and _bench_at("cpi-oct", "pre",
+                        datetime(2026, 11, 10, 8, 28, tzinfo=ET))
+          == datetime(2026, 11, 10, 8, 29, tzinfo=ET)
+          and _bench_at("cpi-oct", "t2m", None)
+          == datetime(2026, 11, 10, 8, 32, tzinfo=ET))
     check("t2m on time is not flagged early",
           _check_early("cpi-oct", "t2m",
                        datetime(2026, 11, 10, 8, 32, tzinfo=ET),
@@ -2746,6 +2802,16 @@ def selftest():
                      "bar still in progress"),
                  "passthrough": [], "passthrough_note": None,
                  "current_range_changed": False},
+                {"release": "fomc-dec", "window": "t2m",
+                 "benchmark_leg": "jan", "hypothesis": None,
+                 "early": False,
+                 "legs_read_ts": "2026-12-09T14:11:00-05:00",
+                 "legs": _legs_post,
+                 "benchmark": _pending_benchmark(
+                     datetime(2026, 12, 9, 14, 11, tzinfo=ET), "dec",
+                     "bar still in progress"),
+                 "passthrough": [], "passthrough_note": None,
+                 "current_range_changed": False},
                 {"release": "fomc-dec", "window": "t120m",
                  "benchmark_leg": "jan", "hypothesis": None,
                  "early": False, "legs": _legs_post,
@@ -2787,11 +2853,18 @@ def selftest():
                   _rc == 0
                   and _t2m["benchmark"]["kind"] == "zq_intraday_5m"
                   and _t120["benchmark"]["kind"] == "zq_intraday_5m")
+            # _find_row returns the LATEST t2m row (14:11); the
+            # anchoring check uses the 14:06 row by legs_read_ts.
+            _t2m_by_ts = {r.get("legs_read_ts"): r for r in _done
+                          if r.get("release") == "fomc-dec"
+                          and r.get("window") == "t2m"}
             check("do_refresh anchors the t2m benchmark to legs_read_ts",
-                  _t2m["benchmark"]["at_et"]
-                  == "2026-12-09T14:06:00-05:00"
-                  and _t2m["benchmark"]["bar_ts"]["JAN 27"]
-                  == "2026-12-09T14:05:00-05:00")
+                  _t2m_by_ts["2026-12-09T14:06:00-05:00"]
+                      ["benchmark"]["at_et"]
+                  == "2026-12-09T14:05:00-05:00"
+                  and _t2m_by_ts["2026-12-09T14:06:00-05:00"]
+                      ["benchmark"]["bar_ts"]["JAN 27"]
+                  == "2026-12-09T14:00:00-05:00")
             check("do_refresh does not score the settled 26DEC leg",
                   all(pt["leg"] != "KXFEDDECISION-26DEC-H25"
                       for pt in _t2m["passthrough"])
@@ -2800,6 +2873,20 @@ def selftest():
                   and "already decided" in (_t2m["passthrough_note"] or "")
                   and "already decided" in (_t120["passthrough_note"]
                                             or ""))
+            # B2: the two t2m rows (--force re-reads at 14:06 and
+            # 14:11) get DIFFERENT benchmarks, each anchored to its
+            # own legs-read time — not one window-keyed stamp.
+            _t2m_rows = [r for r in _done
+                         if r.get("release") == "fomc-dec"
+                         and r.get("window") == "t2m"]
+            check("each --force re-read gets its own benchmark",
+                  len(_t2m_rows) == 2
+                  and _t2m_by_ts["2026-12-09T14:06:00-05:00"]
+                      ["benchmark"]["at_et"]
+                  == "2026-12-09T14:05:00-05:00"
+                  and _t2m_by_ts["2026-12-09T14:11:00-05:00"]
+                      ["benchmark"]["at_et"]
+                  == "2026-12-09T14:10:00-05:00")
     finally:
         globals()["OUT"] = _real_out
         fb.intraday_probs = _real_probs2
@@ -2909,6 +2996,20 @@ def selftest():
     check("a skewed pre baseline blocks the meeting",
           pts == [] and "too desynchronized" in note
           and "85 min" in note)
+    # A LONE required bar is still age-capped (v15 MINOR 2): with
+    # only JAN 27 present (FEB/MAR settled/inert/missing), a 145-min
+    # old bar blocks even though there is no spread to measure.
+    check("a lone too-old bar blocks (age needs one bar, not two)",
+          _skew_block(
+              {"bar_ts": {"JAN 27": "2026-11-10T06:00:00-05:00"},
+               "at_et": "2026-11-10T08:29:00-05:00",
+               "settled_legs": [], "inert_legs": []},
+              "jan", "pre") is not None
+          and "too old" in _skew_block(
+              {"bar_ts": {"JAN 27": "2026-11-10T06:00:00-05:00"},
+               "at_et": "2026-11-10T08:29:00-05:00",
+               "settled_legs": [], "inert_legs": []},
+              "jan", "pre"))
     # A uniformly OLD strip does NOT block (v13 MINOR 2): all
     # three required bars in the same 07:50 bar (35 min before the
     # 08:25 floor, zero spread) is a coherent snapshot — the skew
@@ -3121,6 +3222,23 @@ def selftest():
               "at the announcement" in note)
     check("missing pre row scores nothing",
           passthroughs(None, row, "jan") == ([], "no pre row"))
+    # _find_row skip_early (v15 MINOR 1): an early --force row
+    # must not block the scheduled on-time read or be scored as the
+    # pre baseline.
+    # On-time row first, early --force row appended later: the
+    # default returns the LATEST (early) row; skip_early returns the
+    # on-time one.
+    _early_rows = [
+        {"release": "cpi-oct", "window": "pre", "early": False},
+        {"release": "cpi-oct", "window": "pre", "early": True}]
+    check("_find_row skips forced-early rows when asked",
+          _find_row(_early_rows, "cpi-oct", "pre",
+                    skip_early=True)["early"] is False
+          and _find_row(_early_rows, "cpi-oct", "pre")["early"] is True
+          and _find_row([_early_rows[1]], "cpi-oct", "pre",
+                        skip_early=True) is None
+          and _find_row([_early_rows[1]], "cpi-oct", "pre")["early"]
+              is True)
     # _find_row keys on (release, window) only, not hypothesis.
     rows = [{"release": "cpi-oct", "window": "pre", "hypothesis": "H-096"},
             {"release": "cpi-oct", "window": "t2m", "hypothesis": None}]
@@ -3210,6 +3328,3 @@ def main(argv):
 
 if __name__ == "__main__":
     sys.exit(main(sys.argv[1:]))
-
-
-

```


## Review

### 1. BLOCKERs

1. **Pre-release (or `< T + 1s`) `--force` connectivity check on `t2m` / `t120m` permanently breaks `do_refresh(release)`**
   Offending lines:
   ```python
   # _bench_at (lines 806-813)
       if window in ("t2m", "t120m") and legs_read_dt is not None:
           floor = legs_read_dt.replace(
               minute=(legs_read_dt.minute // 5) * 5, second=0,
               microsecond=0)
           if floor >= release_dt(release) + timedelta(minutes=5):
               return floor
           return legs_read_dt

   # do_refresh (lines 1695-1706)
           if (row.get("benchmark") or {}).get("kind") == "zq_intraday_5m":
               continue
           bench_at = _bench_at(release, window, _legs_read_dt(row))
           pending_keys.setdefault((window, bench_at.isoformat()), bench_at)
   ...
       for (window, _iso), bench_at in pending_keys.items():
           min_bar = release_dt(release) if window in ("t2m", "t120m") else None
           bench = benchmark_at(bench_at, front, min_bar_et=min_bar,
                                now_et=now_et)
   ```
   - This diff adds `skip_early=True` specifically so an early `--force` connectivity check does not block scheduled reads, and notes in `passthroughs` (lines 1332–1334) that for `t2m`/`t120m` *"the read started before the window opened (the quotes may even be pre-release)."*
   - If `t2m --force` or `t120m --force` is run pre-release (e.g. `08:00` before an `08:30` CPI print) — or within `[T, T + 1s)` where `bench_at - 1s < release_dt(release)` — `_bench_at` returns `legs_read_dt`, and `do_refresh` calls `benchmark_at(bench_at, front, min_bar_et=release_dt(release))`.
   - `benchmark_at` then requires a ZQ 5m bar with timestamp both `>= release_dt` and `<= bench_at - 1s` — an empty interval. That row's benchmark can **never** reach `"zq_intraday_5m"`. Unlike the previous `do_refresh` (which stamped the latest row's benchmark across all rows for the window), the new per-`(window, bench_at)` `do_refresh` leaves this early row pending forever, causing every subsequent `do_refresh(release)` to report pending and exit 1.
   - Compare `pre`: an early `pre --force` row anchors `_bench_at` to `window_dt(release, "pre")`, finalizes cleanly in `do_refresh`, and is still blocked from scoring in `passthroughs` via `row.get("early")`.
   - **Fix**: If `legs_read_dt < release_dt(release) + timedelta(seconds=1)` (or if `row.get("early")` / `legs_read_dt < window_dt(release, window)`), fall back to `window_dt(release, window)` in `_bench_at` (since `passthroughs` already blocks `early=True` rows), or skip `early` pre-release rows in `do_refresh`.

---

### 2. MINORs

1. **Missing `window` guard in `do_refresh` apply loop can raise `KeyError` under `_locked(OUT)`** (lines 1691–1693 vs 1725–1731):
   - The fetch loop guards `if window not in ("pre", "t2m", "t120m"): continue`, but the locked apply loop calls `_bench_at(release, window, _legs_read_dt(row))` -> `window_dt(release, window)` without checking `window`. If `OUT` ever contains a row with another window name (the case line 1692 guards against), `do_refresh` crashes with `KeyError` inside `with _locked(OUT):` before writing anything.

2. **`_legs_read_dt` silently shifts naive ISO strings by host timezone; `_bench_at` does not normalize tz to `ET`** (lines 806–824):
   - `datetime.fromisoformat(...).astimezone(ET)` does not raise `ValueError` on a naive ISO string (e.g. `"2026-12-09T14:06:00"`); Python treats naive datetimes as the host OS local timezone (so a UTC machine shifts `14:06` to `09:06-05:00`). Check `if dt.tzinfo is None: return None` before `.astimezone(ET)`.
   - In `_bench_at`, if a caller passes a UTC-aware `legs_read_dt`, `_bench_at` returns a UTC `datetime` instead of `ET` (mismatching `window_dt` and `.isoformat()` string keys). Add `legs_read_dt = legs_read_dt.astimezone(ET)`.

3. **Misleading `_bench_at` docstring on `t2m` look-ahead in `[T+2m, T+5m)`** (lines 802–805):
   - Docstring claims for `t2m` in `[T+2m, T+5m)`: *"the in-progress post-print bar is the design (its last trade is the best available post-print price)."*
   - Because `_freshness` blocks unclosed bars (`bar still in progress`, plus Yahoo's ~10m ZQ feed delay), `do_read` stores a pending benchmark and `do_refresh` later fills it with the **closed `[T, T+5m)` bar's `T+5m` close** — reflecting ZQ trades up to ~3 min *after* a `T+2m` Kalshi quote read, not the last trade as of `T+2m`. State that tradeoff explicitly so readers don't think `t2m` has zero look-ahead.

---

### 2b. PONYTAIL pass

1. **`do_refresh`: drop `.isoformat()` key ceremony and deduplicate the pending-row filter** (lines 1687–1735):
   - `ET`-aware `datetime` objects are immutable and hashable; storing `(window, bench_at.isoformat()) -> bench_at` just to unpack `(window, _iso), bench_at` and re-call `.isoformat()` three times is unnecessary, and duplicating the row filter across both loops caused MINOR 1.
   - Collapse lines 1687–1735 with one helper:
     ```python
     def _pending_key(r):
         w = r.get("window")
         if (r.get("release") != release or w not in ("pre", "t2m", "t120m")
                 or (r.get("benchmark") or {}).get("kind") == "zq_intraday_5m"):
             return None
         return (w, _bench_at(release, w, _legs_read_dt(r)))

     pending_keys = list(dict.fromkeys(filter(None, map(_pending_key, rows))))
     for window in targets:
         if not any(w == window for w, _ in pending_keys):
             print(f"{release} {window}: benchmark already fresh (zq_intraday_5m)")
     fetched = {}
     for window, bench_at in pending_keys:
         min_bar = release_dt(release) if window in ("t2m", "t120m") else None
         bench = benchmark_at(bench_at, front, min_bar_et=min_bar, now_et=now_et)
         fetched[(window, bench_at)] = bench
         ...
     with _locked(OUT):
         rows = _load_rows(OUT)
         for row in rows:
             bench = fetched.get(_pending_key(row))
             if bench is not None:
                 row["benchmark"] = copy.deepcopy(bench)
     ```

2. **`_skew_block`: `if len(bars) >= 2:` guard is redundant** (lines 1272–1282):
   - When `len(bars) == 1`, `(max(bars) - min(bars)).total_seconds() / 60` is `0.0`, which cannot exceed `SKEW_MAX_MIN` (`> 0`). Changing `if len(bars) < 2:` to `if not bars:` (1-line diff) gives identical behavior without re-indenting the `spread` block.

3. **`_find_row` `skip_early=False` default** (lines 1056–1069):
   - Every production call site in the diff (`do_read` x3, `do_refresh` x1) passes `skip_early=True`. Unless an unseen caller genuinely wants an `early=True` row to shadow or stand in for an on-time row, consider making `skip_early=True` the default (or unconditional behavior) and dropping the keyword arg at all four call sites.

---

### 3. Cannot judge from diff alone

1. **Other callers of `_find_row` outside the diff** (lines 1648–1671, lines 1830–2332, and any `live_trade` / `hypothesis_reads` integration): `_find_row` still defaults to `skip_early=False`. If summary, scoring, or trade-signal code calls `_find_row(rows, release, window)` without `skip_early=True`, an early `--force` connectivity check on `t2m`/`t120m` (before the real window runs, or if the real read fails) will be picked up as that window's row; if this reaches `live_trade`, that is on the money path.
2. **`do_read`'s `_bench_at` call site (lines 1580–1613) and `do_refresh`'s post-loop body (lines 1740–1765)**:
   - Cannot verify that `do_read` passes an `ET`-aware (rather than `UTC`) `datetime` to `_bench_at`.
   - Cannot verify whether `do_refresh` recomputes `current_range_changed` alongside `passthrough` using the new `pre = _find_row(..., skip_early=True)` and how it determines its exit code when rows remain pending.
3. **`bar_closed` and `feed_advanced` definitions in `_freshness` (lines ~670–706)**: The collapsed boolean in Hunk 2 is equivalent to the previous `if/continue` iff `feed_advanced and now_et >= floor + timedelta(minutes=QUIET_MIN)` strictly implies `bar_closed` for all inputs.

VERDICT: BLOCKER

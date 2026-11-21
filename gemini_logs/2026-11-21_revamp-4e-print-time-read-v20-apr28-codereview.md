# Code review — revamp-4e-print-time-read-v20-apr28 (2026-11-21)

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
@@ -52,8 +52,8 @@
   mark the whole strip fresh while another contract's price is still
   pre-print. A benchmark is fresh when EVERY contract the incremental
   needs (ACTIVE_MONTHS — the contracts whose price moves a terminal
-  expectation, verified by perturbation: NOV/JAN/FEB/MAR 27; DEC 26 and
-  APR 27 are inert and not required) is current for the window — its
+  expectation, verified by perturbation: NOV/JAN/FEB/APR/MAY 27; DEC 26 and
+  MAR 27 are inert and not required) is current for the window — its
   last bar is at or after the bar's floor (the 5m floor of the window
   time minus one second, so a window on an exact 5m boundary takes the
   bar CLOSING by the window, not the bar starting at it) or its own
@@ -73,8 +73,8 @@
   Post-print staleness is a SEPARATE, per-meeting judgment made in
   passthroughs via stale_legs: a contract whose last bar predates the
   release blocks only the meetings whose incremental needs it
-  (REQUIRED_CONTRACTS: JAN/FEB 27 for dec and jan, plus MAR 27
-  for mar) — a quiet MAR 27 must not wedge the whole window and every
+  (REQUIRED_CONTRACTS: JAN/FEB 27 for dec and jan, plus APR/MAY 27
+  for mar) — a quiet APR 27 must not wedge the whole window and every
   other meeting's legs in pending forever. Settled and inert contracts
   are never stale, and neither is NOV 26: it is the anchor pinning
   Dec's start rate, and its implied average is the current EFFR
@@ -333,6 +333,14 @@
     "fomc-dec": ("Dec FOMC decision", date(2026, 12, 9), time(14, 0)),
     "cpi-nov": ("Nov CPI", date(2026, 12, 10), time(8, 30)),
     "ppi-nov": ("Nov PPI", date(2026, 12, 11), time(8, 30)),
+    # NOTE (v-fallback BLOCKER, round 6): the ZQ strip SUNSETS at the
+    # Dec 9 14:00 ET decision — fomc-dec t2m/t120m (post-decision) and
+    # ALL cpi-nov / ppi-nov windows have no benchmark until the
+    # post-Dec-9 strip (meetings Jan/Mar/Apr, DEC 26 anchor) is built.
+    # Those reads raise in fb.intraday_probs and stay pending (never
+    # scored, never fabricated). Only the fomc-dec pre window (13:59,
+    # pre-decision) and the Nov 25 / Dec 4 releases are scorable on
+    # this strip.
 }
 # minutes after the release each window is read at
 WINDOWS = {"pre": -1, "t2m": 2, "t120m": 120}
@@ -342,15 +350,18 @@
 # Contracts freshness is judged over, per contract (see _freshness).
 # These are the contracts whose price moves at least one meeting's
 # terminal expectation — verified 2026-11-21 by perturbing each
-# settlement +/-50bp through cme_fedwatch.calculate: NOV 26 moves all
-# three meetings (it pins Dec's start rate), FEB 27 moves all three
-# (it pins Jan's end and Mar's start — the bootstrap chains backward,
-# so the Feb anchor reaches even the Dec terminal), JAN 27 moves Dec
-# and Mar as well as Jan, MAR 27 moves Mar only. DEC 26 and APR 27
-# move NOTHING (the Dec terminal is derived from the JAN 27 price,
-# not the DEC 26 price), so they are NOT required: demanding a fresh
-# bar from either would block prints for a price nothing uses. bar_ts
-# still records them for display.
+# settlement +/-50bp through cme_fedwatch.calculate (4-meeting set:
+# Dec 9 + Jan 27 + Mar 17 + Apr 28): NOV 26 moves all four meetings
+# (it pins Dec's start rate), FEB 27 moves all four (it pins Jan's
+# end and Mar's start — the bootstrap chains backward, so the Feb
+# anchor reaches even the Dec terminal), JAN 27 moves Dec and Mar as
+# well as Jan, APR 27 + MAY 27 move Mar and Apr (the Apr 28 solve
+# pins Mar's end rate — MAR 27 alone cannot). DEC 26 and MAR 27 move
+# NOTHING (the Dec terminal is derived from the JAN 27 price, not the
+# DEC 26 price; the Mar terminal from the APR 27 price, not MAR 27),
+# so they are NOT required: demanding a fresh bar from either would
+# block prints for a price nothing uses. bar_ts still records them
+# for display.
 # Contracts whose FRESHNESS is judged (a bar a full bar past the
 # floor, or a quiet escape). NOV 26 is not one of them: it is the
 # pinned anchor (November has no FOMC meeting), so its price never
@@ -359,7 +370,7 @@
 # it went untraded overnight (v10 MINOR 3). ALL_MONTHS adds it back
 # for the missing check only: a NOV 26 bar absent entirely is still
 # a data error (unless settled).
-ACTIVE_MONTHS = ("JAN 27", "FEB 27", "MAR 27")
+ACTIVE_MONTHS = ("JAN 27", "FEB 27", "APR 27", "MAY 27")
 ALL_MONTHS = ("NOV 26",) + ACTIVE_MONTHS
 # Contracts each meeting's incremental requires a post-print bar from
 # (transitive closure through the bootstrap chain — same perturbation
@@ -375,7 +386,7 @@
 # incremental still needs the Dec terminal's contracts.
 REQUIRED_CONTRACTS = {"dec": {"JAN 27", "FEB 27"},
                       "jan": {"JAN 27", "FEB 27"},
-                      "mar": {"JAN 27", "FEB 27", "MAR 27"}}
+                      "mar": {"JAN 27", "FEB 27", "APR 27", "MAY 27"}}
 
 # Held Nov 10 CPI archive values (results/h96_jan_print_response.jsonl,
 # day-1 row): the only Kalshi Jan levels held for the print. The T+6m read
@@ -574,7 +585,7 @@
     judges only the FEED (is the strip caught up to the window?) —
     NOT whether each contract traded after the release. Post-print
     staleness is a per-meeting judgment made in passthroughs via
-    stale_legs: a quiet MAR 27 must block only the Mar leg, not wedge
+    stale_legs: a quiet APR 27 must block only the Mar leg, not wedge
     the whole window (and every other meeting's legs) in pending
     forever — at_et is frozen, so no --refresh could ever create a
     post-release bar for a contract that never traded in the window.
@@ -773,7 +784,7 @@
     if min_bar_et is None:
         return []
     # Only ACTIVE_MONTHS are judged: NOV 26 is the print-insensitive
-    # anchor (see _freshness) and DEC 26/APR 27 are inert — their
+    # anchor (see _freshness) and DEC 26/MAR 27 are inert — their
     # staleness corrupts no incremental.
     return sorted(
         m for m in ACTIVE_MONTHS
@@ -1272,7 +1283,7 @@
     scoring depend on post-window future trades (FEB trading at 10:35
     blocks, FEB staying quiet until 12:25 scores the identical strip).
     Quiet legs still finalize the window in _freshness, so unaffected
-    meetings score (a quiet MAR 27 blocks only mar); a meeting whose
+    meetings score (a quiet APR 27 blocks only mar); a meeting whose
     own required set violates the bound is blocked, quiet or not. The
     quiet caveat labels the staleness when the meeting DOES score
     (its contracts within the bound). A bench without bar_ts / at_et
@@ -1331,7 +1342,7 @@
     carry the SAME benchmark kind (both zq_intraday_5m), and every
     contract the meeting's incremental requires (REQUIRED_CONTRACTS:
     the transitive closure through the bootstrap chain — JAN/FEB
-    for dec and jan, plus MAR for mar; DEC 26 and APR 27 are inert
+    for dec and jan, plus APR/MAY for mar; DEC 26 and MAR 27 are inert
     and required by nothing) to have traded after the release in the
     post row — otherwise the incremental subtracts a stale pre-print
     expectation. A Fed H25 leg is also blocked when the step
@@ -1927,16 +1938,13 @@
     check("last bar <= T+2m is the 08:30 bar",
           got is not None and got[0].minute == 30 and got[1] == 96.12)
     # The live path has NO staleness cap (v8: a stale bar is market
-    # data, not a fetch failure — the fallback's _last_bar_at default
-    # is None, and intraday_probs passes None explicitly). The old
-    # 120-min default silently turned a quiet contract into a missing
-    # bar; an explicit cap still works when a caller wants it.
-    check("no cap by default: a 126-min-old bar is still returned",
+    # data, not a fetch failure). The old 120-min default silently
+    # turned a quiet contract into a missing bar; the cap parameter
+    # was removed entirely in the fallback v-fallback P4 collapse —
+    # staleness is the caller's job (_freshness / _stale_legs).
+    check("no cap: a 126-min-old bar is still returned",
           fb._last_bar_at(bars, datetime(2026, 11, 10, 10, 36, tzinfo=ET))
           is not None)
-    check("an explicit max_stale_min=120 still caps",
-          fb._last_bar_at(bars, datetime(2026, 11, 10, 10, 36, tzinfo=ET),
-                          max_stale_min=120) is None)
     check("bar exactly 120 min old is still usable",
           fb._last_bar_at(bars, datetime(2026, 11, 10, 10, 35, tzinfo=ET))
           is not None)
@@ -2113,15 +2121,16 @@
                      datetime(2026, 11, 10, 8, 50, tzinfo=ET))
           == (True, None, []))
     # Per-contract head rule (BLOCKER 3): one contract's head past the
-    # floor does NOT close another contract's floor bar. MAR 27's head
+    # floor does NOT close another contract's floor bar. APR 27's head
     # is past the floor but JAN 27's is not, and now is before
     # floor+30 — the window is not fresh.
     check("one contract's head past the floor does not close another's",
           _freshness(full_0830,
-                     {"MAR 27": "2026-11-10T08:35:00-05:00",
+                     {"APR 27": "2026-11-10T08:35:00-05:00",
                       "NOV 26": "2026-11-10T08:30:00-05:00",
                       "JAN 27": "2026-11-10T08:30:00-05:00",
-                      "FEB 27": "2026-11-10T08:30:00-05:00"}, at,
+                      "FEB 27": "2026-11-10T08:30:00-05:00",
+                      "MAY 27": "2026-11-10T08:30:00-05:00"}, at,
                      datetime(2026, 11, 10, 8, 50, tzinfo=ET))[0] is False)
     # A missing head proves nothing: with no heads at all and now
     # before floor+30, the floor bar may still be ingesting.
@@ -2153,28 +2162,29 @@
     check("a stalled contract with no head past the floor stays pending",
           _freshness(stalled, dict(stalled), at,
                      datetime(2026, 11, 10, 9, 15, tzinfo=ET))[0] is False)
-    # One fast contract must NOT rescue a lagging one (BLOCKER 1): MAR 27
+    # One fast contract must NOT rescue a lagging one (BLOCKER 1): APR 27
     # at 08:30 does not make JAN 27's 08:25 bar fresh.
     lagging_jan = dict(full_0830)
     lagging_jan["JAN 27"] = "2026-11-10T08:25:00-05:00"
-    check("a lagging JAN 27 blocks freshness even with MAR 27 at 08:30",
+    check("a lagging JAN 27 blocks freshness even with APR 27 at 08:30",
           _freshness(lagging_jan, {}, at,
                      datetime(2026, 11, 10, 8, 50, tzinfo=ET))[0] is False)
     # A thin leg's older bar is rescued by ITS OWN head, not the strip's.
-    thin_mar = dict(full_0830)
-    thin_mar["MAR 27"] = "2026-11-10T08:25:00-05:00"
+    thin_apr = dict(full_0830)
+    thin_apr["APR 27"] = "2026-11-10T08:25:00-05:00"
     # A head-rescued contract is quiet in the same sense (no trade
     # in the window's bar, last trade stands) — it is named in
     # quiet_legs so the passthrough caveat labels it (v9 MINOR 6).
     check("a thin leg's older bar is rescued by its own head",
-          _freshness(thin_mar,
-                     {"MAR 27": "2026-11-10T08:35:00-05:00",
+          _freshness(thin_apr,
+                     {"APR 27": "2026-11-10T08:35:00-05:00",
                       "NOV 26": "2026-11-10T08:35:00-05:00",
                       "JAN 27": "2026-11-10T08:35:00-05:00",
-                      "FEB 27": "2026-11-10T08:35:00-05:00"}, at,
+                      "FEB 27": "2026-11-10T08:35:00-05:00",
+                      "MAY 27": "2026-11-10T08:35:00-05:00"}, at,
                      datetime(2026, 11, 10, 8, 50, tzinfo=ET))
           == (True, "quiet window: no trades in the window's bar for "
-                    "MAR 27; last-trade prices (see bar_ts)", ["MAR 27"]))
+                    "APR 27; last-trade prices (see bar_ts)", ["APR 27"]))
     check("not fresh mid-bar (now 08:41, bar floor 08:30 + 15m = 08:45)",
           _freshness(full_0830, {}, at,
                      datetime(2026, 11, 10, 8, 41, tzinfo=ET))[0] is False)
@@ -2189,10 +2199,10 @@
           == (False, "no bars served", []))
     check("a missing contract is not fresh",
           _freshness({m: v for m, v in full_0830.items()
-                      if m != "MAR 27"}, {}, at,
+                      if m != "APR 27"}, {}, at,
                      datetime(2026, 11, 10, 8, 50, tzinfo=ET))[0] is False)
     # An INERT contract missing from the strip does not block
-    # freshness: DEC 26 and APR 27 move no distribution.
+    # freshness: DEC 26 and MAR 27 move no distribution.
     check("a missing inert contract (DEC 26) does not block freshness",
           _freshness({**full_0830, "DEC 26": None},
                      {m: "2026-11-10T08:35:00-05:00"
@@ -2220,16 +2230,16 @@
     # Quiet window: no contract traded in the window's bar, but every
     # head proves Yahoo has caught up — fresh, no quiet escape needed.
     # NOV 26 is always current (v10 MINOR 3), so it never appears
-    # in quiet_legs — the quiet set is JAN/FEB/MAR only.
+    # in quiet_legs — the quiet set is JAN/FEB/APR/MAY only.
     check("quiet window rescued by the feed heads",
           _freshness(full_0825,
                      {m: "2026-11-10T08:35:00-05:00"
                       for m in ALL_MONTHS}, at,
                      datetime(2026, 11, 10, 8, 50, tzinfo=ET))
           == (True, "quiet window: no trades in the window's bar for "
-                    "JAN 27, FEB 27, MAR 27; "
+                    "JAN 27, FEB 27, APR 27, MAY 27; "
                     "last-trade prices (see bar_ts)",
-                    ["JAN 27", "FEB 27", "MAR 27"]))
+                    ["JAN 27", "FEB 27", "APR 27", "MAY 27"]))
     check("heads BEHIND the floor do not rescue the window",
           _freshness(full_0825, dict(full_0825), at,
                      datetime(2026, 11, 10, 8, 50, tzinfo=ET))[0]
@@ -2249,9 +2259,9 @@
                       "JAN 27": "2026-11-10T08:35:00-05:00"}, at,
                      datetime(2026, 11, 10, 10, 35, tzinfo=ET))
           == (True, "quiet window: no trades in the window's bar for "
-                    "JAN 27, FEB 27, MAR 27; "
+                    "JAN 27, FEB 27, APR 27, MAY 27; "
                     "last-trade prices (see bar_ts)",
-                    ["JAN 27", "FEB 27", "MAR 27"]))
+                    ["JAN 27", "FEB 27", "APR 27", "MAY 27"]))
     check("a lagging feed is never mistaken for quiet contracts",
           _freshness(full_0825, dict(full_0825), at,
                      datetime(2026, 11, 10, 10, 35, tzinfo=ET))[0]
@@ -2278,7 +2288,8 @@
                   "DEC 26": "2026-12-09T16:00:00-05:00",
                   "JAN 27": "2026-12-10T08:30:00-05:00",
                   "FEB 27": "2026-12-10T08:30:00-05:00",
-                  "MAR 27": "2026-12-10T08:30:00-05:00"}
+                  "APR 27": "2026-12-10T08:30:00-05:00",
+                  "MAY 27": "2026-12-10T08:30:00-05:00"}
     # now is 09:05 (floor+35) and JAN 27's head is 08:35 (a full bar
     # past the floor), so the feed advanced and the floor bar is closed
     # for every contract — including the settled NOV 26/DEC 26 bars.
@@ -2308,9 +2319,9 @@
                       for m in ALL_MONTHS}, at,
                      datetime(2026, 11, 10, 10, 35, tzinfo=ET))
           == (True, "quiet window: no trades in the window's bar for "
-                    "JAN 27, FEB 27, MAR 27; "
+                    "JAN 27, FEB 27, APR 27, MAY 27; "
                     "last-trade prices (see bar_ts)",
-                    ["JAN 27", "FEB 27", "MAR 27"]))
+                    ["JAN 27", "FEB 27", "APR 27", "MAY 27"]))
     check("post-print window with all bars at 08:30 is fresh",
           _freshness(full_0830,
                      {m: "2026-11-10T08:35:00-05:00"
@@ -2322,10 +2333,10 @@
     # never stale.
     check("_stale_legs lists pre-release bars, except settled/inert/NOV 26",
           _stale_legs({**full_0825, "DEC 26": "2026-11-10T08:20:00-05:00",
-                       "APR 27": "2026-11-10T08:20:00-05:00"},
+                       "MAR 27": "2026-11-10T08:20:00-05:00"},
                       datetime(2026, 11, 10, 8, 30, tzinfo=ET),
-                      {"NOV 26"}, {"DEC 26", "APR 27"})
-          == ["FEB 27", "JAN 27", "MAR 27"])
+                      {"NOV 26"}, {"DEC 26", "MAR 27"})
+          == ["APR 27", "FEB 27", "JAN 27", "MAY 27"])
     check("_stale_legs is empty for a pre window (no min_bar_et)",
           _stale_legs(full_0825, None, set(), set()) == [])
 
@@ -2395,20 +2406,23 @@
           _legs_read_dt({"legs_read_ts": "2026-12-09T14:06:00"}) is None
           and _legs_read_dt({"legs_read_ts":
                              "2026-12-09T14:06:00-05:00"}) is not None)
-    # .isoformat() verifies value AND offset in one expression:
-    # datetime.__eq__ compares UTC instants, so == would pass even
-    # if _bench_at returned the UTC datetime unconverted (v18-delta
-    # BLOCKER 1). 08:33 ET exercises the raw-return path (floor 08:30
-    # < 08:35), so the returned datetime IS the converted input.
+    # .isoformat() checks both instant and ET offset
+    # (datetime.__eq__ ignores tzinfo). 08:33 ET exercises the
+    # raw-return path (floor 08:30 < 08:35); 08:36 ET exercises the
+    # floored-bar path (floor 08:35) — both must return ET.
     check("_bench_at normalizes a UTC input to ET",
           _bench_at("cpi-oct", "t2m",
                     datetime(2026, 11, 10, 13, 33, tzinfo=timezone.utc))
-          .isoformat() == "2026-11-10T08:33:00-05:00")
+          .isoformat() == "2026-11-10T08:33:00-05:00"
+          and _bench_at("cpi-oct", "t2m",
+                        datetime(2026, 11, 10, 13, 36,
+                                 tzinfo=timezone.utc))
+          .isoformat() == "2026-11-10T08:35:00-05:00")
     try:
         _bench_at("cpi-oct", "t2m", datetime(2026, 11, 10, 8, 33))
         _naive_raised = False
-    except ValueError:
-        _naive_raised = True
+    except ValueError as exc:
+        _naive_raised = "naive" in str(exc)
     check("_bench_at raises ValueError on a naive legs_read_dt",
           _naive_raised)
     check("_bench_at keeps the raw time before any bar closed",
@@ -2680,13 +2694,13 @@
                    "d_benchmark_bps": 3.55, "d_benchmark_pp": 14.2,
                    "ratio": 0.282}] and note is None)
     # A stale contract blocks only the meetings whose incremental
-    # needs it: MAR 27 is only in mar's set, so a stale MAR 27 blocks
+    # needs it: APR 27 is only in mar's set, so a stale APR 27 blocks
     # the Mar leg alone — Jan and the BTC fallback still score (the
     # Dec leg is tail-blocked by the guard, as in the main fixture).
     pts, note = passthroughs(pre, {**row, "benchmark": _bench(
         nov10_t2m, {"dec": 27.87, "jan": 12.63, "mar": 13.30},
-        stale=("MAR 27",))}, "jan")
-    check("stale MAR 27 blocks Mar only",
+        stale=("APR 27",))}, "jan")
+    check("stale APR 27 blocks Mar only",
           len(pts) == 2
           and pts[0]["leg"] == "KXFEDDECISION-27JAN-H25"
           and pts[1]["leg"] == "KXBTCD-26NOV20-T65000"
@@ -2969,7 +2983,8 @@
     # The skew note labels which bench was desynchronized (MINOR 5).
     _skewed = {"bar_ts": {"JAN 27": "2026-11-10T08:35:00-05:00",
                           "FEB 27": "2026-11-10T10:25:00-05:00",
-                          "MAR 27": "2026-11-10T10:25:00-05:00"},
+                          "APR 27": "2026-11-10T10:25:00-05:00",
+                          "MAY 27": "2026-11-10T10:25:00-05:00"},
                "at_et": "2026-11-10T10:30:00-05:00",
                "settled_legs": [], "inert_legs": []}
     check("_skew_block labels the pre vs post-print bench",
@@ -3007,7 +3022,8 @@
                     bar_ts={"NOV 26": "2026-11-10T08:30:00-05:00",
                             "JAN 27": "2026-11-10T10:25:00-05:00",
                             "FEB 27": "2026-11-10T08:35:00-05:00",
-                            "MAR 27": "2026-11-10T10:25:00-05:00"},
+                            "APR 27": "2026-11-10T10:25:00-05:00",
+                            "MAY 27": "2026-11-10T10:25:00-05:00"},
                     at_et="2026-11-10T10:30:00-05:00")}
     pts, note = passthroughs(pre_skew, row_skew, "jan")
     check("a 110-min-skewed strip blocks every meeting",
@@ -3023,7 +3039,8 @@
         bar_ts={"NOV 26": "2026-11-10T08:30:00-05:00",
                 "JAN 27": "2026-11-10T10:25:00-05:00",
                 "FEB 27": "2026-11-10T08:35:00-05:00",
-                "MAR 27": "2026-11-10T10:25:00-05:00"},
+                "APR 27": "2026-11-10T10:25:00-05:00",
+                "MAY 27": "2026-11-10T10:25:00-05:00"},
         at_et="2026-11-10T10:30:00-05:00", quiet=("FEB 27",))}
     pts, note = passthroughs(pre_skew, row_quiet, "jan")
     check("a quiet contract is NOT exempt from the skew bound",
@@ -3037,7 +3054,8 @@
         bar_ts={"NOV 26": "2026-11-10T08:30:00-05:00",
                 "JAN 27": "2026-11-10T10:25:00-05:00",
                 "FEB 27": "2026-11-10T10:20:00-05:00",
-                "MAR 27": "2026-11-10T10:25:00-05:00"},
+                "APR 27": "2026-11-10T10:25:00-05:00",
+                "MAY 27": "2026-11-10T10:25:00-05:00"},
         at_et="2026-11-10T10:30:00-05:00", quiet=("FEB 27",))}
     pts, note = passthroughs(pre_skew, row_quiet_near, "jan")
     check("a quiet contract within the bound scores (with caveat)",
@@ -3051,7 +3069,8 @@
         bar_ts={"NOV 26": "2026-11-10T08:25:00-05:00",
                 "JAN 27": "2026-11-10T07:00:00-05:00",
                 "FEB 27": "2026-11-10T08:25:00-05:00",
-                "MAR 27": "2026-11-10T08:25:00-05:00"},
+                "APR 27": "2026-11-10T08:25:00-05:00",
+                "MAY 27": "2026-11-10T08:25:00-05:00"},
         at_et="2026-11-10T08:29:00-05:00")}
     row_fresh = {**row_skew, "benchmark": _bench(
         nov10_t2m, {"dec": 27.87, "jan": 12.63, "mar": 13.30},
@@ -3062,7 +3081,7 @@
           pts == [] and "too desynchronized" in note
           and "85 min" in note)
     # A LONE required bar is still age-capped (v15 MINOR 2): with
-    # only JAN 27 present (FEB/MAR settled/inert/missing), a 145-min
+    # only JAN 27 present (FEB/APR/MAY settled/inert/missing), a 145-min
     # old bar blocks even though there is no spread to measure.
     check("a lone too-old bar blocks (age needs one bar, not two)",
           _skew_block(
@@ -3076,7 +3095,7 @@
                "settled_legs": [], "inert_legs": []},
               "jan", "pre"))
     # A uniformly OLD strip does NOT block (v13 MINOR 2): all
-    # three required bars in the same 07:50 bar (35 min before the
+    # the required bars in the same 07:50 bar (35 min before the
     # 08:25 floor, zero spread) is a coherent snapshot — the skew
     # bound is about asynchronous bars, not age. Under the old age
     # rule this bricked the release; under the spread rule it scores.

```


## Review

### 1. BLOCKERs

None in the diff itself.

---

### 2. MINORs

1. **Misleading / hazardous design note for the post-Dec-9 `DEC 26` anchor (`lines 336-341`)**:
   ```python
   # ... have no benchmark until the
   # post-Dec-9 strip (meetings Jan/Mar/Apr, DEC 26 anchor) is built.
   ```
   Unlike `NOV 26` (November has no FOMC meeting), December contains the Dec 9 decision. If the Fed changes rates on Dec 9 (effective Dec 10), `100 - P_DEC26` is the 31-day average of 9 pre-decision days and 22 post-decision days — offset by `9/31 * Δrate` (~7.26 bps on a 25bp move) from the post-decision EFFR entering January. Using `DEC 26` as a naive no-meeting FedWatch anchor on `fomc-dec` `t2m`/`t120m`, `cpi-nov`, and `ppi-nov` will bias any rate or step probability anchored off `DEC 26` (and corrupt `fomc-dec` `post - pre` `d_benchmark` across the strip change). Pin post-Dec-9 start rate from post-decision EFFR or back-out the 9 pre-decision days before building that strip.

2. **Untested sunset invariant (`lines 336-341`)**:
   ```python
   # Those reads raise in fb.intraday_probs and stay pending (never
   # scored, never fabricated).
   ```
   This documents a `BLOCKER`-class behavior at the Dec 9 14:00 ET boundary, but the self-test suite adds no test verifying that a post-sunset window (`fomc-dec` `t2m`/`t120m`, `cpi-nov`, `ppi-nov`) catches the `fb.intraday_probs` exception and lands in `"pending"` rather than crashing.

3. **Inaccurate docstring parenthetical (`lines 54-56`)**:
   ```python
   (ACTIVE_MONTHS — the contracts whose price moves a terminal
   expectation, verified by perturbation: NOV/JAN/FEB/APR/MAY 27;
   ```
   `NOV` is `NOV 26` (not `27`), and `NOV 26` is in `ALL_MONTHS`, not `ACTIVE_MONTHS`.

4. **`MAY 27` illiquidity side effects (`lines 373, 389`)**:
   Adding 6-month-out `MAY 27` (`ZQK27`) to `ACTIVE_MONTHS` means if `MAY 27` has neither a window-bar trade nor a post-floor head on Yahoo 5m bars, `_freshness` holds the *entire* window (`dec` and `jan` included) pending until the `floor + 30m` quiet escape, and `_skew_block` will block `mar` on `pre` whenever `MAY 27` goes untraded overnight while `JAN 27` trades near 08:25 ET (despite `MAY 27` carrying only ~`2/28` weight in `Mar`'s end rate). Correct per the 4-meeting FedWatch solve, worth expecting operationally.

---

### 2b. PONYTAIL pass

1. **Dead 120-min boundary assertion after removing `max_stale_min` (`lines 1945-1950`)**:
   ```python
   check("no cap: a 126-min-old bar is still returned",
         fb._last_bar_at(bars, datetime(2026, 11, 10, 10, 36, tzinfo=ET))
         is not None)
   check("bar exactly 120 min old is still usable",
         fb._last_bar_at(bars, datetime(2026, 11, 10, 10, 35, tzinfo=ET))
         is not None)
   ```
   With `max_stale_min` removed from `fb._last_bar_at`, 120 minutes is no longer a boundary there; once 126 minutes is asserted non-`None`, the 120-minute check immediately below is a dead leftover. Delete lines 1948–1950.

2. **Hand-expanded month dicts across test fixtures (`lines 2128-2133, 2179-2184, 2288-2292, 2984-2988, 3022-3074`)**:
   Seven test fixtures manually enumerate `"JAN 27"`, `"FEB 27"`, `"APR 27"`, `"MAY 27"` just to override one timestamp (and will churn again after Dec 9). Collapse each to `{m: default_ts for m in ALL_MONTHS} | {"FEB 27": override_ts}` (or `{**full_0830, ...}`).

---

### 3. Cannot judge from the diff alone

1. **Exception handling at the `fb.intraday_probs` call site (`lines 336-341`)**: Missing the caller of `fb.intraday_probs` in `print_time_read.py` and the sunset implementation in `fb`. If the exception raised by `fb.intraday_probs` at `fomc-dec` `t2m` (Dec 9 14:02 ET) is not caught around the benchmark fetch, or is raised *before* ephemeral live Kalshi leg quotes are persisted, live print-time Kalshi reads for `fomc-dec` `t2m`/`t120m` and `cpi-nov`/`ppi-nov` would be lost on crash.
2. **Companion `fb` module consistency**: Cannot verify from this diff that `fb` fetches `"MAY 27"`, populates `inert_legs` as `["DEC 26", "MAR 27"]`, passes the 4-meeting set `(Dec 9, Jan 27, Mar 17, Apr 28)` to `cme_fedwatch.calculate`, and removed `max_stale_min` from `fb._last_bar_at`.
3. **Compatibility with any pre-existing persisted JSONL rows and Kalshi leg set**:
   - If any rows in `results/*.jsonl` were persisted under the old 3-meeting strip (where `MAR 27` set `mar` and `APR 27`/`MAY 27` were inert/absent), `passthroughs()` and `_skew_block()` now check `REQUIRED_CONTRACTS["mar"] = {"JAN 27", "FEB 27", "APR 27", "MAY 27"}` and will silently ignore `stale_legs: ["MAR 27"]` or a desynchronized `MAR 27` bar on those old rows unless re-fetched.
   - `REQUIRED_CONTRACTS` only defines `"dec"`, `"jan"`, `"mar"`; cannot see whether Kalshi leg discovery can pass `meeting == "apr"` into `passthroughs()` / `_skew_block()` (risking `KeyError` on `[]` or unguarded pass-through on `.get()`).

VERDICT: MINOR

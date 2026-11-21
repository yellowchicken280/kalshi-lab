# Code review — revamp-4e-print-time-read-v4 (2026-11-21)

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
diff --git a/scanner/print_time_read.py b/scanner/print_time_read.py
new file mode 100644
index 0000000..0ef5671
--- /dev/null
+++ b/scanner/print_time_read.py
@@ -0,0 +1,1243 @@
+#!/usr/bin/env python3
+"""print_time_read.py — the print-time read protocol (revamp §4E item 14).
+
+Ungates H-096 (and the whole print-response family: H-070/H-071/H-082/H-090/
+H-098): it captures orderbook-verified Kalshi leg quotes at T+2m and T+120m
+after a Tier-1 release, plus the ZQ benchmark move over the same window,
+and appends one row per (release, window) to results/print_time_reads.jsonl.
+
+Why this exists
+---------------
+H-096's archive gate is UNSCOREABLE in its specified form: no intraday ZQ
+was held and no T+2m/T+120m Jan quotes were held (the Nov 10 read is T+6m,
+the next Jan read is Nov 13). The weakened gate (close-to-close ZQ vs a
+T+6m Kalshi read) scored the lag as real (pass-through 0.27) but cannot
+score the forward prints. This script is the harness the forward leg was
+gated on: run it at each window time (pre-print, T+2m, T+120m) and the
+panel becomes scoreable the same day.
+
+The benchmark, and its honest limits
+-------------------------------------
+Intraday ZQ IS available from Yahoo's 5m bars for the ZQ strip (ZQZ26.CBT
+etc. — the 2-digit-year form; the 1-digit form 404s since ~2026-11-19, see
+fedwatch_fallback.py). intraday_probs() runs the same cme_fedwatch calc on
+the last 5m-bar close per contract, so the benchmark is a genuine
+same-window read, not a close proxy. Its limits, labeled on every row:
+
+* 5m granularity + bar-end close: the "T+2m" benchmark is the 5m bar
+  STARTING at the release minute (the 08:30 bar for an 08:30 print), and
+  its close is the last trade in [08:30, 08:35) — effectively the ~T+5m
+  price, not a T+2m tick. The bar timestamps are recorded (bar_ts), so
+  the reader can see exactly which bars the snapshot rests on.
+* Last-trade prices, not settlements: an intraday bar is the market's
+  current expectation of the month's average rate, measured mid-session.
+  Same object as the settlement-implied average, but not a settlement.
+* Yahoo serves CME futures on a delay (exchange delay ~10 min, and the
+  overnight Globex bars backfill hours later — verified Nov 20 22:52 ET:
+  the freshest ZQ 5m bar was 16:59:58 ET, a ~6h lag overnight). So a
+  live read at the window time CANNOT yet see that window's bars. The
+  benchmark for the window is therefore recorded PENDING (kind
+  "zq_intraday_pending") whenever the feed has not caught up to the
+  window — never a stale bar relabeled fresh — and filled in later with
+  --refresh, once Yahoo serves the bars. The Kalshi legs are still
+  captured at the window time (legs first — they are the time-critical
+  read); legs and benchmark arrive on different clocks, and each row
+  records both (legs_read_ts + bar_ts).
+* Freshness is FEED catch-up, not per-leg volume: Yahoo omits 5m bars
+  with zero trades, so requiring every contract to print inside a 10m
+  slice would deadlock windows forever (the Dec contract routinely
+  prints zero trades in [08:30, 08:35) once its meeting is decided).
+  A benchmark is fresh when the strip's NEWEST bar is within 10 min of
+  the window time (the feed has caught up) AND that bar is complete
+  (wall-clock is at least 15 min past the bar start: 5-min bar + 10-min
+  delay — a --refresh run mid-bar must not lock in a partial bar).
+  Legs whose last bar predates the release are listed in stale_legs;
+  a pass-through is not scored when the BENCHMARK meeting's contract
+  did not trade after the release (its price is still the pre-print
+  last trade, so the measured move is attenuated).
+* A PENDING benchmark carries the raw strip (distributions + bar_ts)
+  but NO derived numbers (hike_pct / expected_rate / incremental all
+  None) — nothing computed from stale bars leaks into a finalized row.
+  There is NO daily-close fallback in this protocol: a close is a
+  pre-print number, so it can never benchmark a post-print window. A
+  missing benchmark stays pending until --refresh fills it.
+
+What the benchmark move IS (and the break from the archive gate)
+---------------------------------------------------------------
+The pass-through denominator is the change in the EXPECTED INCREMENTAL
+step at the benchmark meeting, in pp of hike probability:
+
+    incremental_bps[m] = (E[R_m] - E[R_prior]) * 100
+    d_benchmark_pp     = (incremental_post - incremental_pre) / 25 * 100
+
+where E[R] is the bucket-mid expectation of a meeting's terminal
+distribution and the prior meeting for Jan is Dec, for Mar is Jan, and
+for the front meeting (Dec before Dec 9) is the current target range.
+This is the H-096 archive gate's own construction ("expected Jan rate
++16.1bp, incremental Jan +14.1bp = +56.4pp of Jan-hike prob"), and it is
+the right one: the cumulative tail P(R_Jan >= Dec modal + 25bp) moves
+whenever the BASE meeting moves, even if the meeting's own step does
+not — on Nov 10 the cumulative Mar tail reads 69.0 -> 79.5 (+10.5pp)
+with the pre-print threshold held fixed, but 69.0 -> 32.6 (-36.4pp)
+when the threshold is recomputed from the T+2m strip's flipped Jan
+modal, while the expected Mar step did not move at all
+(13.71 -> 13.30bp). Scoring a Mar leg against the cumulative tail
+fabricates a benchmark move where none occurred. The incremental is
+also modal-free (no threshold to go stale when the modal flips
+mid-window) and, verified against a fabricated Dec-10 strip,
+invariant to the post-Dec-9 target range (6.19bp vs 6.21bp whether
+FRED's range is stale or updated).
+
+ONE BREAK FROM THE ARCHIVE, stated plainly: the archive's 14.1bp was
+computed with a single-bucket approximation for the Dec leg
+(Delta P(Dec hike) x 25bp = 8.0pp x 0.25), which ignores the Dec
+distribution's +50bp tail. The EXACT construction gives 10.19bp
+(40.8pp) on the same Nov 9 -> Nov 10 close-to-close, so the exact
+pass-through on the archive print is 0.38, not the archive's 0.27.
+The archive's 0.27 stands as recorded; forward prints are scored on
+the exact construction and are comparable to EACH OTHER, not to 0.27.
+The binary-step conversion (bp / 25bp = pp) assumes the meeting step
+is 0 or +25bp; the full distributions are in the row for anyone who
+wants a different conversion.
+
+The hike_pct LEVELS (gap tracking, not the pass-through denominator)
+are the family's modal-conditioned cumulative tails: the front meeting
+is the single bucket above the current range; a later meeting is
+P(terminal >= prior modal + 25bp). They are recorded alongside the
+incrementals. Post-Dec-9 they are RANGE-FRAGILE: cme_fedwatch still
+models Dec 9 as a live meeting, so the Jan/Mar levels shift 25bp with
+whichever target range FRED is serving, and a stale FRED range makes
+the Jan single bucket read the HOLD bucket as the hike %. The row
+records current_range, target_source, and range_suspect (EFFR outside
+the stated range — EFFR normally sits inside it) so the reader can
+judge the levels; the pass-through ratio is unaffected (see above).
+
+Front meeting: one front per RELEASE, taken from the pre-print time.
+Before the Dec 9 14:00 ET decision the front is Dec; from Dec 9 the
+front is Jan. The front does NOT flip mid-release: fomc-dec scores
+its t2m/t120m windows under the pre-decision front. The Dec meeting's
+derived numbers are None once the front is Jan (the meeting is
+decided; there is no Dec hike probability to report). MEETING/MEETING2/
+MEETING3 in fedwatch_fallback.py are STATIC dates and do not roll.
+
+Kalshi legs are orderbook-verified ONLY (hypothesis_reads.book: best YES
+bid = max yes_dollars, best YES ask = 100 - max no_dollars, all in
+cents). Market-object BBOs are stubs on many BTC legs and are never
+used. A book wider than MAX_SPREAD_C (30c) is dust, not a quote — its
+mid is recorded None (the spread is kept, so the reader can see it).
+A fetch that succeeds on an empty book is a real one-sided observation
+(mid None); a failed fetch records fetched_ok False. If ANY leg fails
+to fetch, the window is not written at all — a failed read must not
+lock the window, and a partial leg set must not masquerade as the
+window. One row per (release, window): --hypothesis is a label on the
+row, not part of its key — one live read at T+2m serves every
+hypothesis in the family (H-070..H-098 share the panel).
+
+Timing guards: a window is read at/after its time (the script refuses
+to read early unless --force, and labels forced-early reads). A PRE
+read must COMPLETE before the release moment — a late pre would write
+post-print quotes as the baseline. A t2m read must complete within 10
+min of its window, a t120m read within 30 min; later than that the
+book is a different window and the read is refused, not relabeled.
+
+Usage (run at/after the window time):
+  python print_time_read.py --release payrolls-nov --window pre \
+      --legs KXFEDDECISION-26DEC-H25 KXFEDDECISION-27JAN-H25 \
+             KXFEDDECISION-27MAR-H25 --benchmark-leg jan
+  python print_time_read.py --release payrolls-nov --window t2m --legs ...   # T+2m
+  python print_time_read.py --release payrolls-nov --window t120m --legs ... # T+120m
+  python print_time_read.py --refresh payrolls-nov   # fill pending benchmarks, pre -> t120m
+  python print_time_read.py --schedule payrolls-nov   # print read times
+  python print_time_read.py --dry-run                 # replay Nov 10 CPI
+  python print_time_read.py --selftest                # no-network checks
+
+Release times are ET (BLS 08:30 ET; FOMC decision/minutes 14:00 ET).
+Core PCE Oct (Nov 25) is 08:30 ET per BEA's published schedule
+(verified Nov 21 — BEA moved PCE to 08:30 alongside GDP in Feb 2026;
+the 10:00 precedent was Jan 2026).
+Read-only: no orders placed. The Kalshi client is prod (live_trade.client)
+because the demo book is empty on thin legs — same rule as every other
+hypothesis read. The live_trade / hypothesis_reads imports are lazy
+(inside do_read) so --selftest / --schedule / --dry-run work with no
+Kalshi keys present.
+"""
+import argparse
+import fcntl
+import json
+import os
+import sys
+from contextlib import contextmanager
+from datetime import date, datetime, time, timedelta, timezone
+from pathlib import Path
+from zoneinfo import ZoneInfo
+
+sys.path.insert(0, str(Path(__file__).resolve().parent))
+import fedwatch_fallback as fb  # noqa: E402
+
+BASE = Path(__file__).resolve().parent
+OUT = BASE / "results" / "print_time_reads.jsonl"
+OUT_DRYRUN = BASE / "results" / "print_time_reads_dryrun.jsonl"
+
+ET = ZoneInfo("America/New_York")
+PT = ZoneInfo("America/Los_Angeles")
+# The Dec 9 FOMC decision (14:00 ET) is the front-meeting boundary.
+DECISION_ET = datetime(2026, 12, 9, 14, 0, tzinfo=ET)
+# A benchmark is fresh when the strip's newest bar is within this long
+# of the window time (feed catch-up, not per-leg volume).
+FRESH_TOL_MIN = 10
+# A bar is complete only this long after its start (5-min bar + ~10-min
+# Yahoo/CME delay); a refresh before that sees a partial bar.
+BAR_COMPLETE_MIN = 15
+# A book wider than this is dust, not a quote: its mid is None.
+MAX_SPREAD_C = 30
+# A benchmark move smaller than this (bp) is rounding noise, not a
+# move: scoring a ratio on it divides by ~zero and flips sign on noise.
+MIN_BENCH_BPS = 0.5
+# A window read must complete within this many minutes of its window
+# time (pre has no lag limit here — it must complete BEFORE the
+# release moment, enforced separately in _check_late).
+LATE_MIN = {"t2m": 10, "t120m": 30}
+
+# (label, date, release time ET). BLS prints 08:30 ET; FOMC 14:00 ET.
+RELEASES = {
+    "cpi-oct": ("Oct CPI", date(2026, 11, 10), time(8, 30)),
+    "fomc-minutes-nov": ("Nov FOMC minutes", date(2026, 11, 18), time(14, 0)),
+    "core-pce-oct": ("Oct Core PCE", date(2026, 11, 25), time(8, 30)),
+    "payrolls-nov": ("Nov Payrolls", date(2026, 12, 4), time(8, 30)),
+    "fomc-dec": ("Dec FOMC decision", date(2026, 12, 9), time(14, 0)),
+    "cpi-nov": ("Nov CPI", date(2026, 12, 10), time(8, 30)),
+    "ppi-nov": ("Nov PPI", date(2026, 12, 11), time(8, 30)),
+}
+# minutes after the release each window is read at
+WINDOWS = {"pre": -1, "t2m": 2, "t120m": 120}
+# Which ZQ meeting the benchmark leg maps to for the pass-through ratio.
+BENCH_MEETING = {"dec": fb.MEETING, "jan": fb.MEETING2, "mar": fb.MEETING3}
+# ZQ contract month key per meeting (for the stale_legs check).
+MEETING_MONTH = {"dec": "DEC 26", "jan": "JAN 27", "mar": "MAR 27"}
+PRIOR_MEETING = {"jan": "dec", "mar": "jan"}
+
+# Held Nov 10 CPI archive values (results/h96_jan_print_response.jsonl,
+# day-1 row): the only Kalshi Jan levels held for the print. The T+6m read
+# stands in for the T+2m leg in --dry-run and is labeled as a proxy, never
+# presented as a T+2m quote.
+DRY_RUN_LEG = {"ticker": "KXFEDDECISION-27JAN-H25",
+               "pre_c": 20.0, "t6m_c": 35.5}
+
+
+def release_dt(release_key):
+    """Release moment as a tz-aware ET datetime."""
+    _, d, t = RELEASES[release_key]
+    return datetime.combine(d, t, tzinfo=ET)
+
+
+def window_dt(release_key, window):
+    """When a window is read: release ET + WINDOWS[window] minutes."""
+    return release_dt(release_key) + timedelta(minutes=WINDOWS[window])
+
+
+def release_front(release_key):
+    """The release's front meeting, from its PRE-print time: Dec before
+    the Dec 9 decision, Jan from Dec 9. One front per release — it does
+    not flip mid-release (see module docstring)."""
+    return "dec" if window_dt(release_key, "pre") < DECISION_ET else "jan"
+
+
+def _bucket_lower(label):
+    """Lower bound of a '4.25%-4.50%' bucket label, or None if unparseable."""
+    try:
+        return float(label.split("%")[0])
+    except (ValueError, AttributeError):
+        return None
+
+
+def _bucket_mid(label):
+    """Midpoint of a '4.25%-4.50%' bucket label, or None if unparseable."""
+    try:
+        lo, hi = label.split("%")[0], label.split("-")[1].split("%")[0]
+        return (float(lo) + float(hi)) / 2
+    except (ValueError, AttributeError, IndexError):
+        return None
+
+
+def _meeting_probs(computed, meeting_date):
+    """Probability dict for one meeting out of a compute()/intraday dict."""
+    m = next((x for x in computed.get("meetings", [])
+              if x["date"] == meeting_date.isoformat()), None)
+    return (m or {}).get("probabilities")
+
+
+def _modal_lower(probs):
+    """Lower bound of the modal bucket of a probability dict, or None."""
+    if not probs:
+        return None
+    return _bucket_lower(max(probs, key=lambda k: probs[k]))
+
+
+def _expected_rate(probs):
+    """Bucket-mid expectation of a terminal distribution, in percent
+    (e.g. 4.2066). None when the distribution is empty."""
+    if not probs:
+        return None
+    total = 0.0
+    for label, p in probs.items():
+        mid = _bucket_mid(label)
+        if mid is None:
+            return None
+        total += mid * p / 100.0
+    return round(total, 4)
+
+
+def _hike_pct(meeting_key, probs_by_meeting, current_range, front):
+    """P(hike at this meeting), in percent — the family's modal-conditioned
+    LEVEL (gap tracking, NOT the pass-through denominator):
+
+    * the FRONT meeting (dec pre-Dec-9, jan post-Dec-9): the single
+      bucket one above the current range. Caveat: on a hot print mass
+      can shift into the +50bp bucket, so the single bucket can FALL
+      while the hike-side move rises — the full distribution is in the
+      row, and 100 - hold is the "at least one hike" check. A 0%
+      bucket reads as 0.0, not None.
+    * a later meeting: P(terminal >= prior meeting's modal + 25bp)
+      (Jan hike 75.2% = 70.4 + 4.8 on Nov 18).
+
+    The DECIDED meeting (dec once the front is jan) reads None — there
+    is no Dec hike probability to report after the decision. A missing
+    prior modal also reads None, never the single bucket (which would
+    return the hold bucket as the hike %). Post-Dec-9 these levels are
+    range-fragile (see module docstring); the pass-through ratio does
+    not use them.
+    """
+    probs = (probs_by_meeting or {}).get(meeting_key)
+    if not probs:
+        return None
+    if meeting_key == "dec" and front == "jan":
+        return None
+    if meeting_key == front:
+        if current_range is None:
+            return None
+        _lo, hi = current_range
+        return probs.get(f"{hi:.2f}%-{hi + 0.25:.2f}%", 0.0)
+    prior = PRIOR_MEETING[meeting_key]
+    prior_modal = _modal_lower((probs_by_meeting or {}).get(prior))
+    if prior_modal is None:
+        return None
+    thresh = round(prior_modal + 0.25, 2)
+    total = 0.0
+    for label, p in probs.items():
+        lower = _bucket_lower(label)
+        if lower is not None and lower >= thresh - 1e-9:
+            total += p
+    return round(total, 1)
+
+
+def _incremental_bps(probs_by_meeting, current_range, front):
+    """Expected incremental step at each meeting, in bp:
+    (E[R_m] - E[R_prior]) * 100, where the prior meeting for Jan is Dec,
+    for Mar is Jan, and for the front meeting (Dec, pre-Dec-9) is the
+    current target range. The decided meeting (dec once the front is
+    jan) reads None. This is the pass-through benchmark: it is modal-free
+    and, per the fabricated Dec-10 calc test, invariant to whether
+    FRED's post-Dec-9 range is stale or updated (6.19bp vs 6.21bp)."""
+    exp = {k: _expected_rate(v) for k, v in (probs_by_meeting or {}).items()}
+    out = {"dec": None, "jan": None, "mar": None}
+    if front == "dec" and exp.get("dec") is not None \
+            and current_range is not None:
+        out["dec"] = round((exp["dec"] - sum(current_range) / 2) * 100, 2)
+    if exp.get("jan") is not None and exp.get("dec") is not None:
+        out["jan"] = round((exp["jan"] - exp["dec"]) * 100, 2)
+    if exp.get("mar") is not None and exp.get("jan") is not None:
+        out["mar"] = round((exp["mar"] - exp["jan"]) * 100, 2)
+    return out
+
+
+def _parse_bar_ts(ts):
+    """Bar timestamp string -> tz-aware ET datetime (naive strings are
+    read as ET — the fallback always writes aware ET, this is defense)."""
+    dt = datetime.fromisoformat(ts)
+    return dt if dt.tzinfo is not None else dt.replace(tzinfo=ET)
+
+
+def _freshness(bar_ts, at_et, now_et):
+    """Is the strip's feed caught up to the window? Fresh when the
+    NEWEST bar is within FRESH_TOL_MIN of the window time AND that bar
+    is complete (now is at least BAR_COMPLETE_MIN past its start).
+    Returns (fresh, note). Per-leg volume is NOT required: Yahoo omits
+    zero-trade bars, so a thin leg's last trade may be older — the
+    price is still the last trade, and bar_ts records exactly how old.
+    """
+    if not bar_ts:
+        return False, "no bars served"
+    try:
+        parsed = {m: _parse_bar_ts(ts) for m, ts in bar_ts.items()}
+    except (ValueError, TypeError):
+        return False, "unparseable bar timestamps"
+    latest = max(parsed.values())
+    if latest < at_et - timedelta(minutes=FRESH_TOL_MIN):
+        return False, ("newest bar " + latest.strftime("%H:%M") +
+                       " has not caught up to the window (Yahoo delay); "
+                       "re-run --refresh once the bars arrive")
+    if now_et < latest + timedelta(minutes=BAR_COMPLETE_MIN):
+        return False, ("newest bar " + latest.strftime("%H:%M") +
+                       " is still in progress (partial bar); re-run "
+                       "--refresh once it closes")
+    return True, None
+
+
+def _range_suspect(effr, current_range):
+    """EFFR normally sits inside the target range; outside it, the
+    range FRED is serving is suspect (stale after a decision, or a
+    stress episode like Sep 2019 when EFFR printed above the ceiling).
+    A tripwire for the post-Dec-9 hike_pct levels, not a block — the
+    pass-through ratio does not use the range."""
+    if effr is None or current_range is None:
+        return False
+    lo, hi = current_range
+    return effr < lo - 1e-9 or effr > hi + 1e-9
+
+
+def benchmark_at(at_et, front, min_bar_et=None, now_et=None):
+    """ZQ benchmark for one moment. Always returns a benchmark dict.
+
+    `front` is the RELEASE's front meeting (see release_front), not the
+    window's. `min_bar_et` (post-print windows): legs whose last bar
+    predates it are listed in stale_legs (informational — the benchmark
+    is still fresh if the feed caught up; see _freshness). A PENDING
+    benchmark carries the raw strip (distributions + bar_ts) but NO
+    derived numbers (hike_pct / expected_rate / incremental all None).
+    """
+    now_et = now_et or datetime.now(ET)
+    try:
+        out = fb.intraday_probs(at_et)
+    except Exception as e:  # noqa: BLE001 - pending, never fabricated
+        return {"kind": "zq_intraday_pending", "at_et": at_et.isoformat(),
+                "current_range": None, "target_source": None,
+                "range_suspect": False, "effr": None,
+                "front_meeting": front, "meetings": {},
+                "bar_ts": {}, "stale_legs": [],
+                "hike_pct": None, "expected_rate_pct": None,
+                "incremental_bps": None,
+                "note": ("intraday ZQ fetch failed (" + str(e) +
+                         "); re-run --refresh once Yahoo serves the bars")}
+    probs = {k: _meeting_probs(out, v) for k, v in BENCH_MEETING.items()}
+    bar_ts = out.get("bar_ts") or {}
+    stale_legs = ([m for m, ts in bar_ts.items()
+                   if min_bar_et is not None
+                   and _parse_bar_ts(ts) < min_bar_et]
+                  if bar_ts else [])
+    fresh, fresh_note = _freshness(bar_ts, at_et, now_et)
+    bench = {"kind": ("zq_intraday_5m" if fresh
+                      else "zq_intraday_pending"),
+             "at_et": at_et.isoformat(),
+             "current_range": out["current_range"],
+             "target_source": out.get("target_source"),
+             "range_suspect": _range_suspect(out.get("effr"),
+                                             out["current_range"]),
+             "effr": out.get("effr"),
+             "front_meeting": front,
+             "meetings": probs,
+             "bar_ts": bar_ts,
+             "stale_legs": sorted(stale_legs),
+             "hike_pct": None, "expected_rate_pct": None,
+             "incremental_bps": None,
+             "note": fresh_note}
+    if fresh:
+        bench["hike_pct"] = {k: _hike_pct(k, probs, out["current_range"],
+                                          front)
+                             for k in probs}
+        bench["expected_rate_pct"] = {k: _expected_rate(v)
+                                      for k, v in probs.items()}
+        bench["incremental_bps"] = _incremental_bps(
+            probs, out["current_range"], front)
+    return bench
+
+
+def _leg_quote(ticker, ts, yb, ya):
+    """One leg's quote fields from an orderbook BBO (cents). A book
+    wider than MAX_SPREAD_C is dust, not a quote: mid None, spread
+    kept, flagged. A one-sided book (either side None) is also mid
+    None — never a stub mid."""
+    spread = (round(ya - yb, 2)
+              if (yb is not None and ya is not None) else None)
+    too_wide = spread is not None and spread > MAX_SPREAD_C
+    return {"ticker": ticker, "ts": ts,
+            "bid_c": yb, "ask_c": ya,
+            "mid_c": (round((yb + ya) / 2, 2)
+                      if (yb is not None and ya is not None
+                          and not too_wide) else None),
+            "spread_c": spread,
+            "two_sided": yb is not None and ya is not None,
+            "spread_too_wide": bool(too_wide),
+            "source": "orderbook"}
+
+
+def read_legs(c, tickers):
+    """Orderbook-verified BBO per leg. Returns (legs, n_fetch_ok).
+
+    fetched_ok tracks the FETCH (try/except), not the book: a fetch that
+    succeeds on an empty book is a real one-sided observation (mid None),
+    while a failed fetch records fetched_ok False. The caller refuses to
+    write a row unless EVERY leg fetched OK, so a failed read never
+    locks the window and a partial leg set never masquerades as it.
+    """
+    from hypothesis_reads import book  # noqa: E402 (lazy: no keys at import)
+    ts = datetime.now(timezone.utc).isoformat()
+    out = []
+    n_ok = 0
+    for t in tickers:
+        ok = True
+        try:
+            yb, ya = book(c, t)
+            n_ok += 1
+        except Exception as e:  # noqa: BLE001
+            print(f"  !! {t}: orderbook fetch failed: {e}", file=sys.stderr)
+            yb, ya = None, None
+            ok = False
+        leg = _leg_quote(t, ts, yb, ya)
+        leg["fetched_ok"] = ok
+        out.append(leg)
+    return out, n_ok
+
+
+@contextmanager
+def _locked(path):
+    """Exclusive flock on a sidecar lock file, guarding the read-modify-
+    write critical section (dedupe check + append; refresh reload +
+    rewrite). The lock is separate from the data file so a concurrent
+    do_read append cannot be lost to a concurrent do_refresh rewrite.
+    """
+    lock_path = path.with_name(path.name + ".lock")
+    with open(lock_path, "w") as f:
+        fcntl.flock(f, fcntl.LOCK_EX)
+        try:
+            yield
+        finally:
+            fcntl.flock(f, fcntl.LOCK_UN)
+
+
+def _load_rows(path):
+    if not path.exists():
+        return []
+    rows = []
+    for line in path.read_text().splitlines():
+        if not line.strip():
+            continue
+        try:
+            rows.append(json.loads(line))
+        except json.JSONDecodeError:
+            print(f"  !! skipping unparseable line in {path.name}: "
+                  f"{line[:80]}", file=sys.stderr)
+    return rows
+
+
+def _find_row(rows, release, window):
+    """Latest row for (release, window), or None. Rows are keyed by
+    (release, window) only — one live read per window serves every
+    hypothesis in the family; --hypothesis is a label, not a key."""
+    for r in reversed(rows):
+        if r.get("release") == release and r.get("window") == window:
+            return r
+    return None
+
+
+def _append_row(path, row):
+    with _locked(path):
+        path.parent.mkdir(parents=True, exist_ok=True)
+        with open(path, "a") as f:
+            f.write(json.dumps(row) + "\n")
+
+
+def _rewrite_rows(path, rows):
+    """Whole-file rewrite (refresh path). Unique tmp name so two
+    concurrent refreshes cannot share one; call under _locked."""
+    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
+    with open(tmp, "w") as f:
+        for r in rows:
+            f.write(json.dumps(r) + "\n")
+    os.replace(tmp, path)
+
+
+def passthroughs(pre_row, row, bench_key):
+    """Per-leg ΔKalshi mid (c) / Δbenchmark (pp of hike prob) vs the
+    pre-print row. Returns (entries, note).
+
+    The benchmark move is the change in the EXPECTED INCREMENTAL step
+    at bench_key (see module docstring), NOT the cumulative-tail hike
+    % — the incremental is modal-free and range-invariant. Requires
+    the pre and post rows to carry the SAME benchmark kind (both
+    zq_intraday_5m) and the benchmark meeting's contract to have
+    traded after the release in the post row (otherwise its price is
+    still the pre-print last trade). A current_range that changed
+    mid-release does NOT block scoring (the incremental is invariant
+    to it) — the row records both ranges for the reader. A benchmark
+    move under 0.5bp is rounding noise, not a move, and scores
+    nothing. Anything else scores nothing — never a cross-kind
+    subtraction, never a ratio on a ~zero denominator.
+    """
+    if pre_row is None or row is None:
+        return [], "no pre row"
+    pre_bench = pre_row.get("benchmark") or {}
+    bench = row.get("benchmark") or {}
+    if (pre_bench.get("kind") != "zq_intraday_5m"
+            or bench.get("kind") != "zq_intraday_5m"):
+        return [], "benchmark kinds differ or not intraday"
+    if MEETING_MONTH[bench_key] in (bench.get("stale_legs") or []):
+        return [], "benchmark contract did not trade post-print"
+    pre_incr = (pre_bench.get("incremental_bps") or {}).get(bench_key)
+    incr = (bench.get("incremental_bps") or {}).get(bench_key)
+    if pre_incr is None or incr is None:
+        return [], "benchmark incremental missing"
+    d_bps = round(incr - pre_incr, 2)
+    if abs(d_bps) < MIN_BENCH_BPS:
+        return [], "benchmark move too small to score"
+    d_pp = round(d_bps * 4, 1)  # bp -> pp of hike prob (binary step)
+    pre_legs = {l["ticker"]: l for l in pre_row.get("legs", [])}
+    out = []
+    for leg in row.get("legs", []):
+        pre_leg = pre_legs.get(leg["ticker"])
+        if not pre_leg:
+            continue
+        if pre_leg.get("mid_c") is None or leg.get("mid_c") is None:
+            continue
+        d_kalshi = round(leg["mid_c"] - pre_leg["mid_c"], 2)
+        out.append({"leg": leg["ticker"], "benchmark_meeting": bench_key,
+                    "d_kalshi_c": d_kalshi, "d_benchmark_bps": d_bps,
+                    "d_benchmark_pp": d_pp,
+                    "ratio": round(d_kalshi / d_pp, 3)})
+    if not out:
+        return [], "no leg with a mid in both rows"
+    return out, None
+
+
+def _check_early(release, window, now_et, force):
+    """Refuse to read a window before its time (unless --force).
+    Returns forced_early (bool). No grace period: a t2m read at T+61s
+    is early, not on time."""
+    wdt = window_dt(release, window)
+    if now_et < wdt:
+        if not force:
+            raise SystemExit(
+                f"window {window} for {release} is at "
+                f"{wdt.strftime('%H:%M')} ET "
+                f"({wdt.astimezone(PT).strftime('%H:%M')} PT); it is now "
+                f"{now_et.strftime('%H:%M')} ET — run at/after the window "
+                "time (or --force to read early and label it so)")
+        return True
+    return False
+
+
+def _check_late(release, window, post_fetch_et):
+    """Refuse a read that completed too late to BE its window. A pre
+    read must complete before the release moment (a late pre would
+    write post-print quotes as the baseline) — its window time is when
+    the read starts, so a completion up to the release is fine; t2m
+    within 10 min, t120m within 30 min of the window. Returns
+    window_lag_min."""
+    wdt = window_dt(release, window)
+    lag = round((post_fetch_et - wdt).total_seconds() / 60.0, 1)
+    if window == "pre":
+        if post_fetch_et >= release_dt(release):
+            raise SystemExit(
+                "pre read completed at "
+                f"{post_fetch_et.strftime('%H:%M:%S')} ET, after the "
+                f"{release_dt(release).strftime('%H:%M')} ET release — the "
+                "quotes are post-print, not a baseline. Not written; the "
+                "window is missed, not mislabeled.")
+        return lag
+    if lag > LATE_MIN[window]:
+        raise SystemExit(
+            f"{window} read completed {lag} min after its window "
+            f"(limit {LATE_MIN[window]} min) — the book is a different "
+            "window, not this one. Not written.")
+    return lag
+
+
+def do_read(release, window, tickers, bench_key, hypothesis, force):
+    """Capture one window and append its row. Returns the row.
+
+    Legs are read FIRST (time-critical); the benchmark is historical by
+    window time and follows. The front meeting comes from the release's
+    pre-print time and is held fixed across windows. The write phase
+    (reload + dedupe + append) runs under the file lock.
+    """
+    now_et = datetime.now(ET)
+    forced_early = _check_early(release, window, now_et, force)
+    # Legs first: the book at the window time cannot be re-queried later.
+    from live_trade import client  # noqa: E402 (lazy: no keys at import)
+    legs, n_ok = read_legs(client(), tickers)
+    legs_read_ts = datetime.now(timezone.utc).isoformat()
+    post_fetch_et = datetime.now(ET)
+    window_lag_min = _check_late(release, window, post_fetch_et)
+    if n_ok != len(tickers):
+        raise SystemExit(
+            f"only {n_ok}/{len(tickers)} legs fetched OK — not writing a "
+            "row (a partial leg set must not masquerade as the window; "
+            "re-run with the full leg list)")
+    front = release_front(release)
+    with _locked(OUT):
+        rows = _load_rows(OUT)
+        if _find_row(rows, release, window) is not None and not force:
+            raise SystemExit(
+                f"{release} {window} already recorded in {OUT.name} "
+                "(re-run with --force to append a second read)")
+        pre = (_find_row(rows, release, "pre")
+               if window in ("t2m", "t120m") else None)
+        min_bar = release_dt(release) if window in ("t2m", "t120m") else None
+        bench = benchmark_at(window_dt(release, window), front,
+                             min_bar_et=min_bar)
+        pts, pts_note = ([], None)
+        if window in ("t2m", "t120m"):
+            pts, pts_note = passthroughs(pre, {"legs": legs,
+                                               "benchmark": bench},
+                                         bench_key)
+        row = {"ts": datetime.now(timezone.utc).isoformat(),
+               "release": release,
+               "release_label": RELEASES[release][0],
+               "release_et": release_dt(release).isoformat(),
+               "window": window,
+               "window_et": window_dt(release, window).isoformat(),
+               "legs_read_ts": legs_read_ts,
+               "window_lag_min": window_lag_min,
+               "forced_early": forced_early,
+               "hypothesis": hypothesis,
+               "benchmark_leg": bench_key,
+               "dry_run": False,
+               "legs": legs,
+               "benchmark": bench,
+               "benchmark_pending": bench.get("kind")
+               == "zq_intraday_pending",
+               "current_range_changed": (
+                   (pre or {}).get("benchmark", {}).get("current_range")
+                   != bench.get("current_range")
+                   if window in ("t2m", "t120m") and pre is not None
+                   else False),
+               "passthrough": pts,
+               "passthrough_note": pts_note}
+        _append_row_unlocked(row)
+    return row
+
+
+def _append_row_unlocked(row):
+    OUT.parent.mkdir(parents=True, exist_ok=True)
+    with open(OUT, "a") as f:
+        f.write(json.dumps(row) + "\n")
+
+
+def do_refresh(release, bench_key_arg):
+    """Fill pending benchmarks for one release, pre -> t2m -> t120m in
+    one pass, then recompute pass-throughs from the (possibly fresh)
+    pre row. Each window's benchmark is independent (the incremental
+    needs no thresholds), so order is reading order only. The file is
+    re-loaded AFTER the Yahoo fetches, under the file lock, so rows
+    appended by a concurrent read during the fetches are not clobbered.
+    Returns 0 when every recorded window is fresh afterwards, 1 when
+    any is still pending (re-run --refresh later)."""
+    rows = _load_rows(OUT)
+    targets = [w for w in ("pre", "t2m", "t120m")
+               if _find_row(rows, release, w) is not None]
+    if not targets:
+        raise SystemExit(f"no rows for {release} in {OUT.name} — read "
+                         "the windows first")
+    front = release_front(release)
+    fresh_bench = {}
+    for window in targets:
+        row = _find_row(rows, release, window)
+        if (row.get("benchmark") or {}).get("kind") == "zq_intraday_5m":
+            print(f"{release} {window}: benchmark already fresh "
+                  "(zq_intraday_5m)")
+            fresh_bench[window] = row["benchmark"]
+            continue
+        min_bar = release_dt(release) if window in ("t2m", "t120m") else None
+        bench = benchmark_at(window_dt(release, window), front,
+                             min_bar_et=min_bar)
+        if bench.get("kind") != "zq_intraday_5m":
+            print(f"{release} {window}: benchmark still pending "
+                  f"({bench.get('note', 'unavailable')})")
+            continue
+        fresh_bench[window] = bench
+        print(f"{release} {window}: benchmark filled "
+              f"({bench.get('kind')})")
+    # Reload AFTER the fetches, under the lock, and apply by key.
+    with _locked(OUT):
+        rows = _load_rows(OUT)
+        for window, bench in fresh_bench.items():
+            row = _find_row(rows, release, window)
+            if row is None:
+                print(f"{release} {window}: row vanished during refresh "
+                      "— re-run --refresh")
+                continue
+            row["benchmark"] = bench
+            row["benchmark_pending"] = False
+        pre = _find_row(rows, release, "pre")
+        for window in ("t2m", "t120m"):
+            row = _find_row(rows, release, window)
+            if row is None:
+                continue
+            bench_key = row.get("benchmark_leg") or bench_key_arg
+            pts, note = passthroughs(pre, row, bench_key)
+            row["passthrough"] = pts
+            row["passthrough_note"] = note
+            row["current_range_changed"] = (
+                (pre or {}).get("benchmark", {}).get("current_range")
+                != (row.get("benchmark") or {}).get("current_range")
+                if pre is not None else False)
+        _rewrite_rows(OUT, rows)
+    still_pending = [w for w in targets
+                     if ((_find_row(rows, release, w) or {})
+                         .get("benchmark") or {}).get("kind")
+                     != "zq_intraday_5m"]
+    if still_pending:
+        print(f"{release}: still pending: {', '.join(still_pending)} — "
+              "re-run --refresh later")
+        return 1
+    print(f"{release}: all recorded windows fresh")
+    return 0
+
+
+def dry_run():
+    """Replay the Nov 10 CPI print: pre / T+2m / T+120m benchmarks from
+    Yahoo intraday history + the held H-096 leg values. Proves the
+    benchmark path end to end on a real print; the Kalshi side is a
+    labeled archive proxy, not a fresh read. Rows go to the SEPARATE
+    dry-run file (OUT_DRYRUN), never the production log."""
+    print("dry-run: replaying the Nov 10 CPI print (held H-096 archive)")
+    front = release_front("cpi-oct")
+    rows_out = []
+    pre_row = None
+    for window in ("pre", "t2m", "t120m"):
+        wdt = window_dt("cpi-oct", window)
+        min_bar = release_dt("cpi-oct") if window in ("t2m", "t120m") else None
+        bench = benchmark_at(wdt, front, min_bar_et=min_bar)
+        leg = {"ticker": DRY_RUN_LEG["ticker"],
+               "ts": datetime.now(timezone.utc).isoformat(),
+               "bid_c": None, "ask_c": None,
+               "mid_c": (DRY_RUN_LEG["pre_c"] if window == "pre"
+                         else DRY_RUN_LEG["t6m_c"] if window == "t2m"
+                         else None),
+               "spread_c": None, "two_sided": False,
+               "spread_too_wide": False, "fetched_ok": True,
+               "source": ("held_h96_archive (pre-print level)"
+                          if window == "pre"
+                          else "held_h96_archive (T+6m proxy, NOT a "
+                          "T+2m quote)" if window == "t2m"
+                          else "held_h96_archive (no T+120m quote held)"),
+               "note": ("No T+2m/T+120m Jan quotes were held for Nov 10; "
+                        "the T+6m read is the closest held leg quote.")}
+        row = {"ts": datetime.now(timezone.utc).isoformat(),
+               "release": "cpi-oct", "release_label": RELEASES["cpi-oct"][0],
+               "release_et": release_dt("cpi-oct").isoformat(),
+               "window": window, "window_et": wdt.isoformat(),
+               "legs_read_ts": None, "window_lag_min": None,
+               "forced_early": False, "hypothesis": "H-096",
+               "benchmark_leg": "jan", "dry_run": True, "legs": [leg],
+               "benchmark": bench,
+               "benchmark_pending": bench.get("kind")
+               == "zq_intraday_pending",
+               "current_range_changed": False,
+               "passthrough": [], "passthrough_note": None}
+        if window in ("t2m", "t120m"):
+            pts, note = passthroughs(pre_row, row, "jan")
+            row["passthrough"] = pts
+            row["passthrough_note"] = note
+        if window == "pre":
+            pre_row = row
+        rows_out.append(row)
+        hk = (bench.get("hike_pct") or {}).get("jan")
+        incr = (bench.get("incremental_bps") or {}).get("jan")
+        print(f"  {window}: benchmark {bench.get('kind')} Jan hike {hk}% "
+              f"Jan incr {incr}bp | leg mid {leg['mid_c']}c "
+              f"({leg['source']}) | passthrough {row['passthrough']}")
+    for r in rows_out:
+        _append_row(OUT_DRYRUN, r)
+    print(f"rows appended to {OUT_DRYRUN}")
+
+
+def schedule(release):
+    """Print when each window for a release is read, ET and PT."""
+    rdt = release_dt(release)
+    print(f"{RELEASES[release][0]} ({release}): release "
+          f"{rdt.strftime('%a %Y-%m-%d %H:%M')} ET / "
+          f"{rdt.astimezone(PT).strftime('%H:%M')} PT")
+    for w in ("pre", "t2m", "t120m"):
+        wdt = window_dt(release, w)
+        print(f"  {w:6s} {wdt.strftime('%H:%M')} ET / "
+              f"{wdt.astimezone(PT).strftime('%H:%M')} PT — "
+              f"python print_time_read.py --release {release} "
+              f"--window {w} --legs <TICKERS> --benchmark-leg jan")
+    print("Run each window at/after its time (a one-time job or manual "
+          "run); the script refuses to read a window early or late (pre "
+          "must complete before the release; t2m within 10 min, t120m "
+          "within 30 min). One read per window serves every hypothesis — "
+          "--hypothesis is only a label on the row. The ZQ benchmark "
+          "arrives on Yahoo's delay — if a row lands with "
+          "benchmark_pending, run --refresh <release> ~15 min later to "
+          "fill it in.")
+
+
+def selftest():
+    """No-network unit checks: window math, bar selection, the
+    incremental construction (pinned on the Nov 9/Nov 10 daily rows),
+    pass-through, timing guards, freshness, the dust gate."""
+    ok = True
+
+    def check(name, cond):
+        nonlocal ok
+        print(f"  {'ok' if cond else 'FAIL'} {name}")
+        ok = ok and bool(cond)
+
+    # Window math: CPI 08:30 ET -> pre 08:29, T+2m 08:32, T+120m 10:30 ET.
+    # Nov 10 2026 is EST (UTC-5); 08:30 ET == 13:30 UTC.
+    check("pre is release - 1m",
+          window_dt("cpi-oct", "pre") == datetime(2026, 11, 10, 8, 29,
+                                                  tzinfo=ET))
+    check("t2m is release + 2m",
+          window_dt("cpi-oct", "t2m") == datetime(2026, 11, 10, 8, 32,
+                                                  tzinfo=ET))
+    check("t120m is release + 120m",
+          window_dt("cpi-oct", "t120m") == datetime(2026, 11, 10, 10, 30,
+                                                    tzinfo=ET))
+    check("ET->UTC is EST in November",
+          window_dt("cpi-oct", "t2m").astimezone(timezone.utc).hour == 13)
+    # FOMC decision 14:00 ET -> T+120m 16:00 ET.
+    check("fomc t120m is 16:00 ET",
+          window_dt("fomc-dec", "t120m") == datetime(2026, 12, 9, 16, 0,
+                                                     tzinfo=ET))
+    # The four forward prints are in the table.
+    check("forward prints present",
+          all(k in RELEASES for k in
+              ("core-pce-oct", "payrolls-nov", "cpi-nov", "ppi-nov")))
+    # One front per release, from the pre-print time: fomc-dec's pre is
+    # 13:59 Dec 9 (front dec), cpi-nov's pre is Dec 10 (front jan).
+    check("fomc-dec front is dec (pre 13:59 Dec 9)",
+          release_front("fomc-dec") == "dec")
+    check("cpi-nov front is jan (pre Dec 10)",
+          release_front("cpi-nov") == "jan")
+    # Bar selection: last bar at or before the target (5m bars).
+    bars = {datetime(2026, 11, 10, 8, 25, tzinfo=ET): 96.10,
+            datetime(2026, 11, 10, 8, 30, tzinfo=ET): 96.12,
+            datetime(2026, 11, 10, 8, 35, tzinfo=ET): 96.15}
+    got = fb._last_bar_at(bars, datetime(2026, 11, 10, 8, 32, tzinfo=ET))
+    check("last bar <= T+2m is the 08:30 bar",
+          got is not None and got[0].minute == 30 and got[1] == 96.12)
+    check("bar >30 min stale is None",
+          fb._last_bar_at(bars, datetime(2026, 11, 10, 9, 6, tzinfo=ET))
+          is None)
+    check("bar exactly 30 min old is still usable",
+          fb._last_bar_at(bars, datetime(2026, 11, 10, 9, 5, tzinfo=ET))
+          is not None)
+    check("no bar at/before target is None",
+          fb._last_bar_at(bars, datetime(2026, 11, 10, 8, 20, tzinfo=ET))
+          is None)
+    # Expected-rate construction pinned on the Nov 9/Nov 10 fallback
+    # rows (results/fedwatch_fallback.jsonl): the archive's own
+    # expected Jan rates, 4.143 -> 4.304 (+16.1bp).
+    nov9 = {"dec": {"3.75%-4.00%": 16.0, "4.00%-4.25%": 84.0},
+            "jan": {"3.75%-4.00%": 12.3, "4.00%-4.25%": 68.4,
+                    "4.25%-4.50%": 19.3}}
+    nov10 = {"dec": {"4.00%-4.25%": 92.0, "4.25%-4.50%": 8.0},
+             "jan": {"4.00%-4.25%": 35.0, "4.25%-4.50%": 60.1,
+                     "4.50%-4.75%": 5.0}}
+    check("expected Jan rate Nov 9 is the archive's 4.143",
+          _expected_rate(nov9["jan"]) == 4.1425)
+    check("expected Jan rate Nov 10 is the archive's 4.304",
+          _expected_rate(nov10["jan"]) == 4.3044)
+    check("expected Dec rate Nov 9 is 4.085, Nov 10 is 4.145",
+          _expected_rate(nov9["dec"]) == 4.085
+          and _expected_rate(nov10["dec"]) == 4.145)
+    # Exact incremental: Nov 9 Jan step 5.75bp, Nov 10 15.94bp,
+    # so the close-to-close move is 10.19bp (40.8pp) — NOT the
+    # archive's 14.1bp (56.4pp), which used the single-bucket
+    # approximation for the Dec leg (dP(Dec hike) x 25bp, ignoring the
+    # +50bp tail). The exact pass-through on the archive print is
+    # 0.38, not 0.27; the archive's 0.27 stands as recorded.
+    check("incremental Jan Nov 9 is 5.75bp, Nov 10 is 15.94bp",
+          _incremental_bps(nov9, (3.75, 4.00), "dec")["jan"] == 5.75
+          and _incremental_bps(nov10, (3.75, 4.00), "dec")["jan"] == 15.94)
+    check("exact close-to-close incremental move is 10.19bp (40.8pp)",
+          round(15.94 - 5.75, 2) == 10.19
+          and round(10.19 * 4, 1) == 40.8)
+    # Hike-% LEVELS pinned on the Nov 19 strip (fedwatch_fallback row
+    # trade_date 2026-11-19): dec is the single bucket, jan/mar are
+    # the modal-conditioned cumulative tails.
+    nov19 = {"dec": {"4.00%-4.25%": 93.9, "4.25%-4.50%": 6.1},
+             "jan": {"4.00%-4.25%": 29.2, "4.25%-4.50%": 66.6,
+                     "4.50%-4.75%": 4.2},
+             "mar": {"4.00%-4.25%": 9.8, "4.25%-4.50%": 41.8,
+                     "4.50%-4.75%": 45.6, "4.75%-5.00%": 2.8}}
+    check("dec hike is the single bucket (93.9, not 100.0)",
+          _hike_pct("dec", nov19, (3.75, 4.00), "dec") == 93.9)
+    check("jan hike is Dec-modal+25bp (66.6+4.2 = 70.8)",
+          _hike_pct("jan", nov19, (3.75, 4.00), "dec") == 70.8)
+    check("mar hike is Jan-modal+25bp (45.6+2.8 = 48.4, matches fallback)",
+          _hike_pct("mar", nov19, (3.75, 4.00), "dec") == 48.4)
+    check("dec hike is 0.0 when the +25bp bucket is present at 0.0",
+          _hike_pct("dec", {"dec": {"4.00%-4.25%": 0.0}}, (3.75, 4.00),
+                    "dec") == 0.0)
+    check("dec hike is 0.0 when calc omits the +25bp bucket",
+          _hike_pct("dec", {"dec": {"3.75%-4.00%": 100.0}}, (3.75, 4.00),
+                    "dec") == 0.0)
+    # A missing prior modal is None, never the single bucket: with no
+    # Dec distribution the Jan hike is unknown, not the hold bucket.
+    check("missing dec modal -> jan hike None (not hold)",
+          _hike_pct("jan", {"jan": {"4.00%-4.25%": 50.0,
+                                    "4.25%-4.50%": 50.0}},
+                    (3.75, 4.00), "dec") is None)
+    check("missing jan modal -> mar hike None",
+          _hike_pct("mar", {"mar": {"4.25%-4.50%": 50.0,
+                                    "4.50%-4.75%": 50.0}},
+                    (3.75, 4.00), "dec") is None)
+    # The decided meeting reads None: post-Dec-9 there is no Dec hike
+    # probability to report.
+    check("dec hike is None once the front is jan",
+          _hike_pct("dec", nov19, (4.00, 4.25), "jan") is None
+          and _incremental_bps(nov19, (4.00, 4.25), "jan")["dec"] is None)
+    # Post-Dec-9 front meeting: Jan is the single bucket above the NEW
+    # current range; Mar is conditioned on the Jan modal.
+    post_dec = {"dec": {"4.00%-4.25%": 100.0},
+                "jan": {"4.00%-4.25%": 30.0, "4.25%-4.50%": 65.0,
+                        "4.50%-4.75%": 5.0},
+                "mar": {"4.25%-4.50%": 40.0, "4.50%-4.75%": 50.0,
+                        "4.75%-5.00%": 10.0}}
+    check("post-Dec-9 jan hike is the single bucket (65.0)",
+          _hike_pct("jan", post_dec, (4.00, 4.25), "jan") == 65.0)
+    check("post-Dec-9 mar hike is Jan-modal+25bp (50.0+10.0)",
+          _hike_pct("mar", post_dec, (4.00, 4.25), "jan") == 60.0)
+    check("post-Dec-9 jan incremental is vs the Dec terminal (18.75bp)",
+          _incremental_bps(post_dec, (4.00, 4.25), "jan")["jan"] == 18.75)
+    # The modal-flip case, Nov 10 pre -> T+2m: the Jan modal flips
+    # 4.00-4.25 -> 4.25-4.50 while the Mar distribution shifts UP.
+    # The cumulative Mar tail is incoherent across the flip: held at
+    # the pre-print threshold it reads 69.0 -> 79.5 (+10.5pp), but
+    # recomputed from each strip's own Jan modal it reads 69.0 -> 32.6
+    # (-36.4pp) — the same Mar distribution yields a rise or a fall
+    # depending on a threshold choice. The expected Mar STEP does not
+    # move either way (13.71 -> 13.30bp, -0.41bp): the incremental is
+    # modal-free by construction.
+    nov10_pre = {"dec": {"3.75%-4.00%": 2.7, "4.00%-4.25%": 97.3},
+                 "jan": {"3.75%-4.00%": 1.7, "4.00%-4.25%": 62.5,
+                         "4.25%-4.50%": 35.7},
+                 "mar": {"3.75%-4.00%": 0.8, "4.00%-4.25%": 30.2,
+                         "4.25%-4.50%": 50.0, "4.50%-4.75%": 19.0}}
+    nov10_t2m = {"dec": {"4.00%-4.25%": 88.5, "4.25%-4.50%": 11.5},
+                 "jan": {"4.00%-4.25%": 43.8, "4.25%-4.50%": 50.4,
+                         "4.50%-4.75%": 5.8},
+                 "mar": {"4.00%-4.25%": 20.5, "4.25%-4.50%": 46.9,
+                         "4.50%-4.75%": 29.5, "4.75%-5.00%": 3.1}}
+    check("cumulative Mar tail falls 69.0 -> 32.6 on the modal flip",
+          _hike_pct("mar", nov10_pre, (3.75, 4.00), "dec") == 69.0
+          and _hike_pct("mar", nov10_t2m, (3.75, 4.00), "dec") == 32.6)
+    check("expected Mar step is flat 13.71 -> 13.30bp (no Mar move)",
+          _incremental_bps(nov10_pre, (3.75, 4.00), "dec")["mar"] == 13.71
+          and _incremental_bps(nov10_t2m, (3.75, 4.00), "dec")["mar"]
+          == 13.30)
+    check("expected Jan step pre is 8.76bp, T+2m is 12.63bp",
+          _incremental_bps(nov10_pre, (3.75, 4.00), "dec")["jan"] == 8.76
+          and _incremental_bps(nov10_t2m, (3.75, 4.00), "dec")["jan"]
+          == 12.63)
+    # Freshness: feed catch-up via the newest bar + bar completeness.
+    at = datetime(2026, 11, 10, 8, 32, tzinfo=ET)
+    bars_fresh = {"DEC 26": "2026-11-10T08:30:00-05:00",
+                  "JAN 27": "2026-11-10T08:30:00-05:00",
+                  "MAR 27": "2026-11-10T08:25:00-05:00"}
+    check("fresh when the newest bar is 08:30 and now is 08:50",
+          _freshness(bars_fresh, at,
+                     datetime(2026, 11, 10, 8, 50, tzinfo=ET))[0] is True)
+    check("a thin leg's older bar does not block freshness",
+          _freshness(bars_fresh, at,
+                     datetime(2026, 11, 10, 8, 50, tzinfo=ET))[0] is True)
+    check("not fresh mid-bar (now 08:41, bar ends 08:45)",
+          _freshness(bars_fresh, at,
+                     datetime(2026, 11, 10, 8, 41, tzinfo=ET))[0] is False)
+    check("not fresh when the feed is behind (newest bar 08:15)",
+          _freshness({"DEC 26": "2026-11-10T08:15:00-05:00",
+                      "JAN 27": "2026-11-10T08:15:00-05:00"},
+                     datetime(2026, 11, 10, 8, 29, tzinfo=ET),
+                     datetime(2026, 11, 10, 8, 29, tzinfo=ET))[0] is False)
+    check("empty bar_ts is not fresh",
+          _freshness({}, at,
+                     datetime(2026, 11, 10, 8, 50, tzinfo=ET))[0] is False)
+    # Range-suspect tripwire: EFFR outside the stated range.
+    check("EFFR above the range top is suspect",
+          _range_suspect(4.13, (3.75, 4.00)) is True)
+    check("EFFR inside the range is not suspect",
+          _range_suspect(3.88, (3.75, 4.00)) is False)
+    check("missing EFFR is not suspect",
+          _range_suspect(None, (3.75, 4.00)) is False)
+    # Timing guards.
+    try:
+        _check_early("cpi-oct", "t2m",
+                     datetime(2026, 11, 10, 8, 31, 30, tzinfo=ET), False)
+        check("t2m at T+61s refuses without --force", False)
+    except SystemExit:
+        check("t2m at T+61s refuses without --force", True)
+    check("t2m at T+61s with --force is flagged early",
+          _check_early("cpi-oct", "t2m",
+                       datetime(2026, 11, 10, 8, 31, 30, tzinfo=ET),
+                       True) is True)
+    check("t2m on time is not flagged early",
+          _check_early("cpi-oct", "t2m",
+                       datetime(2026, 11, 10, 8, 32, tzinfo=ET),
+                       False) is False)
+    try:
+        _check_late("cpi-oct", "pre",
+                    datetime(2026, 11, 10, 8, 30, 30, tzinfo=ET))
+        check("pre completing after the release refuses", False)
+    except SystemExit:
+        check("pre completing after the release refuses", True)
+    check("pre completing at 08:29:30 is fine (lag 0.5)",
+          _check_late("cpi-oct", "pre",
+                      datetime(2026, 11, 10, 8, 29, 30, tzinfo=ET)) == 0.5)
+    try:
+        _check_late("cpi-oct", "t2m",
+                    datetime(2026, 11, 10, 8, 45, tzinfo=ET))
+        check("t2m completing 13 min late refuses", False)
+    except SystemExit:
+        check("t2m completing 13 min late refuses", True)
+    check("t2m completing 9 min late is fine",
+          _check_late("cpi-oct", "t2m",
+                      datetime(2026, 11, 10, 8, 41, tzinfo=ET)) == 9.0)
+    try:
+        _check_late("cpi-oct", "t120m",
+                    datetime(2026, 11, 10, 11, 5, tzinfo=ET))
+        check("t120m completing 35 min late refuses", False)
+    except SystemExit:
+        check("t120m completing 35 min late refuses", True)
+    # Dust gate: a 1c/99c stub book is not a quote.
+    dust = _leg_quote("KXFEDDECISION-27JAN-H25",
+                      "2026-11-10T13:32:00+00:00", 1, 99)
+    check("1c/99c dust records spread 98, mid None, flagged",
+          dust["mid_c"] is None and dust["spread_c"] == 98
+          and dust["spread_too_wide"] is True
+          and dust["two_sided"] is True)
+    tight = _leg_quote("KXFEDDECISION-27JAN-H25",
+                       "2026-11-10T13:32:00+00:00", 20, 24)
+    check("20c/24c book records mid 22.0, spread 4",
+          tight["mid_c"] == 22.0 and tight["spread_c"] == 4
+          and tight["spread_too_wide"] is False)
+    check("30c spread is the widest scored quote",
+          _leg_quote("T", "ts", 10, 40)["mid_c"] == 25.0)
+    check("31c spread is dust",
+          _leg_quote("T", "ts", 10, 41)["mid_c"] is None)
+    check("one-sided book is mid None",
+          _leg_quote("T", "ts", 20, None)["mid_c"] is None)
+    # Pass-through on the incremental (Nov 10 fixture numbers):
+    # pre incr jan 8.76 -> t2m 12.63 (d 3.87bp = 15.5pp); leg
+    # 20.0 -> 35.5c (+15.5c); ratio 15.5/15.5 = 1.0. The Mar leg
+    # scores nothing on the same print (its incremental did not move).
+    def _bench(probs, incr_jan, incr_mar, stale=()):
+        return {"kind": "zq_intraday_5m", "current_range": (3.75, 4.00),
+                "meetings": probs, "stale_legs": list(stale),
+                "incremental_bps": {"jan": incr_jan, "mar": incr_mar}}
+    pre = {"legs": [{"ticker": "KXFEDDECISION-27JAN-H25", "mid_c": 20.0},
+                    {"ticker": "KXFEDDECISION-27MAR-H25", "mid_c": 36.0}],
+           "benchmark": _bench(nov10_pre, 8.76, 13.71)}
+    row = {"legs": [{"ticker": "KXFEDDECISION-27JAN-H25", "mid_c": 35.5},
+                    {"ticker": "KXFEDDECISION-27MAR-H25", "mid_c": 38.0}],
+           "benchmark": _bench(nov10_t2m, 12.63, 13.30)}
+    pts, note = passthroughs(pre, row, "jan")
+    check("intraday Jan pass-through is 1.0 (15.5c / 15.5pp), Mar leg "
+          "0.129 on the same Jan benchmark",
+          len(pts) == 2 and note is None
+          and pts[0] == {"leg": "KXFEDDECISION-27JAN-H25",
+                         "benchmark_meeting": "jan", "d_kalshi_c": 15.5,
+                         "d_benchmark_bps": 3.87, "d_benchmark_pp": 15.5,
+                         "ratio": 1.0}
+          and pts[1]["leg"] == "KXFEDDECISION-27MAR-H25"
+          and pts[1]["ratio"] == 0.129)
+    pts, note = passthroughs(pre, row, "mar")
+    check("Mar pass-through is unscored (its incremental moved -0.41bp, "
+          "below the 0.5bp noise floor)",
+          pts == [] and note == "benchmark move too small to score")
+    check("mixed benchmark kinds score nothing",
+          passthroughs(pre, {**row, "benchmark": {
+              "kind": "zq_intraday_pending",
+              "incremental_bps": {"jan": 12.63}}}, "jan")[0] == [])
+    check("benchmark contract with no post-print trade scores nothing",
+          passthroughs(pre, {**row, "benchmark": _bench(
+              nov10_t2m, 12.63, 13.30, stale=("JAN 27",))}, "jan")[0] == [])
+    check("zero benchmark move scores nothing, not inf",
+          passthroughs(pre, {"legs": [{"ticker":
+                                       "KXFEDDECISION-27JAN-H25",
+                                       "mid_c": 21.0}],
+                            "benchmark": _bench(nov10_t2m, 8.76, 13.71)},
+                       "jan")[0] == [])
+    check("one-sided leg (mid None) scores nothing",
+          passthroughs({"legs": [{"ticker": "KXFEDDECISION-27JAN-H25",
+                                  "mid_c": None}],
+                        "benchmark": _bench(nov10_pre, 8.76, 13.71)},
+                       row, "jan")[0] == [])
+    check("missing pre row scores nothing",
+          passthroughs(None, row, "jan") == ([], "no pre row"))
+    # _find_row keys on (release, window) only, not hypothesis.
+    rows = [{"release": "cpi-oct", "window": "pre", "hypothesis": "H-096"},
+            {"release": "cpi-oct", "window": "t2m", "hypothesis": None}]
+    check("_find_row ignores hypothesis (shared panel)",
+          _find_row(rows, "cpi-oct", "pre")["hypothesis"] == "H-096"
+          and _find_row(rows, "cpi-oct", "t2m") is not None
+          and _find_row(rows, "payrolls-nov", "pre") is None)
+    # _load_rows skips an unparseable line instead of crashing.
+    import tempfile
+    with tempfile.NamedTemporaryFile("w", suffix=".jsonl",
+                                    delete=False) as tf:
+        tf.write('{"release": "cpi-oct", "window": "pre"}\n')
+        tf.write('not json at all\n')
+        tf.write('\n')
+        tf.write('{"release": "cpi-oct", "window": "t2m"}\n')
+        bad = Path(tf.name)
+    check("_load_rows skips a bad line and keeps the good rows",
+          len(_load_rows(bad)) == 2)
+    bad.unlink()
+    print("selftest: " + ("ALL OK" if ok else "FAILURES — see above"))
+    return 0 if ok else 1
+
+
+def main(argv):
+    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
+    ap.add_argument("--release", choices=sorted(RELEASES),
+                    help="release to read")
+    ap.add_argument("--window", choices=sorted(WINDOWS),
+                    help="pre | t2m | t120m")
+    ap.add_argument("--legs", nargs="*", default=[],
+                    help="Kalshi tickers to read (orderbook-verified)")
+    ap.add_argument("--benchmark-leg", choices=sorted(BENCH_MEETING),
+                    default="jan",
+                    help="ZQ meeting the pass-through is scored against")
+    ap.add_argument("--hypothesis", default=None,
+                    help="label recorded on the row (not part of its key)")
+    ap.add_argument("--force", action="store_true",
+                    help="read a window early / re-read an existing window")
+    ap.add_argument("--refresh", metavar="RELEASE",
+                    help="fill pending benchmarks for a release (pre->t120m)")
+    ap.add_argument("--schedule", metavar="RELEASE",
+                    help="print read times for a release and exit")
+    ap.add_argument("--dry-run", action="store_true",
+                    help="replay the Nov 10 CPI print from held data")
+    ap.add_argument("--selftest", action="store_true",
+                    help="no-network unit checks (window math, bars, ratio)")
+    a = ap.parse_args(argv)
+    if a.selftest:
+        return selftest()
+    if a.schedule:
+        if a.schedule not in RELEASES:
+            ap.error(f"unknown release {a.schedule}")
+        schedule(a.schedule)
+        return 0
+    if a.refresh:
+        if a.refresh not in RELEASES:
+            ap.error(f"unknown release {a.refresh}")
+        return do_refresh(a.refresh, a.benchmark_leg)
+    if a.dry_run:
+        dry_run()
+        return 0
+    if not a.release or not a.window:
+        ap.error("--release and --window are required (or --dry-run / "
+                 "--selftest / --schedule / --refresh)")
+    if not a.legs:
+        ap.error("--legs needs at least one Kalshi ticker")
+    row = do_read(a.release, a.window, a.legs, a.benchmark_leg,
+                  a.hypothesis, force=a.force)
+    print(json.dumps(row, indent=1))
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main(sys.argv[1:]))

```


## Review

### 1. BLOCKERs

1. **`_freshness()` finalizes stale/pre-print ZQ bars as `"zq_intraday_5m"` (permanently locking them out of `--refresh`), and deadlocks zero-volume windows forever** (lines 183–186, 359–368, 708–712):
   ```python
   latest = max(parsed.values())
   if latest < at_et - timedelta(minutes=FRESH_TOL_MIN):
       return False, ...
   if now_et < latest + timedelta(minutes=BAR_COMPLETE_MIN):
       return False, ...
   return True, None
   ```
   ```python
   if (row.get("benchmark") or {}).get("kind") == "zq_intraday_5m":
       ...
       continue
   ```
   - **Premature finalization (`t2m`)**: For an `08:30` release, `t2m` has `at_et = 08:32`, so `at_et - 10m = 08:22` (8 min *before* the release). If `do_read` runs at `08:40–08:42` ET (allowed by `LATE_MIN["t2m"] = 10`), or `--refresh` runs between `08:40` and `08:45` ET before the `08:30` bar finishes its 5m + 10m CME delay (or whenever Yahoo has a >10m / multi-hour Globex lag as noted on lines 36–38), Yahoo's newest bar `<= 08:32` is the **pre-print `08:25` bar**. `08:25 >= 08:22` and `now_et >= 08:25 + 15m (08:40)` both pass: `_freshness` returns `True`, populates derived post-print fields from pre-print bars, sets `kind = "zq_intraday_5m"`, and `do_refresh` skips `t2m` forever even after the `08:30` bar arrives.
   - **Silent wrong pass-through (`t120m`)**: For `t120m` (`at_et = 10:30`), `at_et - 10m = 10:20`. Any `do_read` or `--refresh` between `10:35` and `10:44` ET (within `LATE_MIN["t120m"] = 30`, before the `10:30` bar can finish a 10m CME delay at `10:45`) sees `latest = 10:20`, marks it `"zq_intraday_5m"`, and—because `min_bar_et = 08:30 <= 10:20`—sets `stale_legs = []`, silently scoring `passthrough` on the `10:20` (T+110m) bar and refusing future refreshes.
   - **Permanent deadlock (`pre`)**: Because `fb.intraday_probs(at_et)` filters bars to `<= at_et`, if zero trades print across the 3 contracts during `[08:19, 08:29]` (Yahoo omits zero-trade 5m bars), `latest <= 08:15 < 08:19` forever—even hours later when `08:30..16:00` bars exist on Yahoo proving the feed caught up.
   - *Fix*: `now_et` must at minimum be past the **window's** bar completion (`bar_floor(at_et) + BAR_COMPLETE_MIN`, not `latest + BAR_COMPLETE_MIN`), post-print windows must require `latest >= release_dt(release)` (or feed catch-up verified via the *unfiltered* newest bar across the Yahoo response), and quiet windows should check feed catch-up against that unfiltered feed head rather than `latest <= at_et`.

2. **`_expected_rate()` divides by `100.0` instead of `sum(probs.values())`, turning 0.1% bucket rounding into ~0.4–1.7 bp (~1.7–6.8 pp) phantom moves** (lines 266–277):
   ```python
   for label, p in probs.items():
       mid = _bucket_mid(label)
       if mid is None:
           return None
       total += mid * p / 100.0
   return round(total, 4)
   ```
   `cme_fedwatch` rounds each bucket to `0.1%`, so `sum(p)` routinely lands at `99.9` or `100.1` (including in your own fixtures: `nov10["jan"]` sums to `100.1` on line 889; `nov10_pre["jan"]` sums to `99.9` on line 964). Dividing by `100.0` assigns a `0.00%` interest rate to the `100 - sum(p)` residual, shifting `_expected_rate` by `±0.001 * E[R] ≈ ±0.43 bp` per meeting, `±0.85 bp` on `exp[m] - exp[prior]`, and up to `~1.7 bp` (`~6.8 pp`) across `post - pre`—well above `MIN_BENCH_BPS = 0.5 bp`. (In `selftest` lines 961–980, the entire `-0.41 bp` `13.71 -> 13.30 bp` Mar move is normalization error from `nov10_pre["jan"]` summing to `99.9`; normalized, it is `13.29 -> 13.30 bp`.)
   - *Fix*: `w = sum(probs.values())`; return `None` if `abs(w - 100.0) > 1.0`; divide `total` by `w`.

3. **`_incremental_bps["dec"]` is NOT invariant to `current_range`, causing a 25 bp (100 pp) error if `current_range` updates mid-release** (lines 332–333, 534–555):
   ```python
   if front == "dec" and exp.get("dec") is not None \
           and current_range is not None:
       out["dec"] = round((exp["dec"] - sum(current_range) / 2) * 100, 2)
   ```
   Lines 534–536 claim *"A current_range that changed mid-release does NOT block scoring (the incremental is invariant to it)"*. That holds only for `jan` and `mar` (`exp[m] - exp[prior]`), **not** for `dec`. On `fomc-dec` (`front == "dec"` across all windows per line 114), if `pre` has `(3.75, 4.00)` and `t120m` (or a later `--refresh`) sees `(4.00, 4.25)`, `out["dec"]` shifts by `-25.00 bp` (`-100.0 pp`) on zero ZQ move when `--benchmark-leg dec` is used. Block `dec` pass-through scoring when `pre` and `post` have different `current_range`.

4. **`passthroughs()` checks `stale_legs` for `bench_key` only, not `PRIOR_MEETING[bench_key]`** (lines 334–337, 551–552):
   ```python
   if MEETING_MONTH[bench_key] in (bench.get("stale_legs") or []):
       return [], "benchmark contract did not trade post-print"
   ```
   `incremental_bps[bench_key]` is `exp[bench_key] - exp[prior]`. If `bench_key == "mar"` and `MAR 27` traded post-print while `JAN 27` is in `stale_legs` (or `bench_key == "jan"` with `front == "dec"` while `DEC 26` is in `stale_legs`), subtracting stale pre-print `exp[prior]` from post-print `exp[bench_key]` attributes the prior meeting's entire move to `bench_key`. Check `MEETING_MONTH[prior] in stale_legs` whenever the prior meeting is still undecided (`bench_key == "mar"` or `(bench_key == "jan" and front == "dec")`).

5. **`current_range_changed` is always `True` after JSON round-trip (`list != tuple`) or pending fetch (`None != [...]`)** (lines 667–671, 742–745):
   ```python
   "current_range_changed": (
       (pre or {}).get("benchmark", {}).get("current_range")
       != bench.get("current_range")
       if window in ("t2m", "t120m") and pre is not None
       else False),
   ```
   `pre` loaded via `json.loads` has `current_range` as a `list` (`[3.75, 4.0]`), whereas `fb.intraday_probs` returns a `tuple` (`(3.75, 4.0)` per fixtures on lines 907, 922, 950, 1058). In Python `[3.75, 4.0] != (3.75, 4.0)` evaluates to `True`, and a failed fetch (`current_range: None`) vs `[3.75, 4.0]` also evaluates to `True`. Normalize `current_range` to `list` in `benchmark_at` and require both sides `is not None` before comparing.

6. **Unhandled exceptions in `do_read()` *after* the live orderbook read completes** (lines 400–411, 466–474, 639–650):
   ```python
   lock_path = path.with_name(path.name + ".lock")
   with open(lock_path, "w") as f:
   ```
   ```python
   stale_legs = ([m for m, ts in bar_ts.items()
                  if min_bar_et is not None
                  and _parse_bar_ts(ts) < min_bar_et]
                 if bar_ts else [])
   ...
   "current_range": out["current_range"],
   ```
   - `_locked()` opens `scanner/results/print_time_reads.jsonl.lock` *before* `path.parent.mkdir(parents=True, exist_ok=True)` (lines 507, 683). On a clean checkout without `scanner/results/`, `do_read()` reads live T+2m Kalshi legs and then crashes with `FileNotFoundError`, losing the live window.
   - `benchmark_at()` calls `_parse_bar_ts(ts)` on line 402 *before* `_freshness()`'s `try/except (ValueError, TypeError)` (lines 355–358) and indexes `out["current_range"]` directly outside `try/except`; either raises inside `do_read()` instead of degrading to `zq_intraday_pending`.

---

### 2. MINORs

1. **Cross-meeting scoring when multiple Fed legs share a row** (lines 142–144, 557–570): The CLI example passes `--legs KXFEDDECISION-26DEC-H25 KXFEDDECISION-27JAN-H25 KXFEDDECISION-27MAR-H25 --benchmark-leg jan`, causing `passthroughs()` to divide `26DEC-H25` and `27MAR-H25` moves by `jan`'s incremental ZQ move in the shared panel row. Infer the meeting key for `KXFEDDECISION-{26DEC,27JAN,27MAR}-*` tickers and use `--benchmark-leg` only for non-Fed legs (e.g., BTC).
2. **Brittle 60-second execution window for `pre`** (lines 203, 575–602): `WINDOWS["pre"] = -1` with zero early grace (`< 08:29:00` exits) and strict `< 08:30:00` completion leaves a 60s needle; sub-second clock skew on an `08:29` cron job or one slow orderbook retry across multiple legs aborts and misses the monthly baseline. Allow `pre` in `[T-5m, T)`.
3. **`t120m` `at_et` includes `[T+120m, T+125m)` ZQ trades** (lines 203, 220, 870): `10:30:00` is an exact 5m bar boundary, so `fb._last_bar_at(bars, 10:30)` selects the `[10:30, 10:35)` bar (closing at T+125m, 5 min after Kalshi legs were read at `10:30`).
4. **Kalshi `-H25` exact-bucket payoff vs `incremental_bps` + minor quote checks** (lines 306, 318, 422–438, 560): Kalshi `-H25` pays on *exactly* +25bp (`-H26` is >25bp), so on a print shifting mass into +50bp (or pricing cuts), `d_bps * 4` diverges in sign/scale from `-H25`. Also `_hike_pct` skips `round(..., 1)` on the `front` branch (line 306 vs 318), and `_leg_quote` does not reject `spread < 0` if a crossed snapshot occurs.
5. **`do_refresh` exit status ignores windows appended mid-refresh** (lines 702–704, 747–754): `still_pending` checks pre-lock `targets` rather than all recorded windows in the reloaded `rows`, so a window appended concurrently during Yahoo fetches with `benchmark_pending=True` yields exit code `0`.

---

### 2b. PONYTAIL pass

1. **Dead `bench_key_arg` parameter in `do_refresh(release, bench_key_arg)`** (lines 688, 738, 1138): `row.get("benchmark_leg")` is always non-empty (`default="jan"`, `choices=sorted(BENCH_MEETING)`), making `or bench_key_arg` dead code that misleads callers into thinking `--refresh <rel> --benchmark-leg mar` re-scores against `mar`. Delete `bench_key_arg`.
2. **Duplicate `_append_row` vs `_append_row_unlocked`** (lines 505–509, 682–685, 811–812): `_append_row` is used only by `dry_run()` (re-locking 3 times in a loop), while `do_read()` calls `_append_row_unlocked` hardcoded to `OUT`. Move `path.parent.mkdir(parents=True, exist_ok=True)` into `_locked(path)` (also fixing Blocker 6) and use a single 2-lineunlocked helper `_write_row(path, row)` inside `_locked`.
3. **Redundant `benchmark_pending` field on row** (lines 665–666, 732, 787–788): Strictly duplicates `row["benchmark"]["kind"] == "zq_intraday_pending"` (`do_refresh` itself ignores `benchmark_pending` and checks `kind` on lines 708, 748). Drop the duplicate field.
4. **Duplicated 20-key row dict literal + embedded `dry_run()`, `schedule()`, and 263-line `selftest()` in production script** (lines 2–162, 654–678, 758–1105):
   - `do_read` (lines 654–678) and `dry_run` (lines 778–791) maintain parallel 20-key row dicts; collapse via one `_build_row(...)` helper or move `dry_run()` + `DRY_RUN_LEG` + `OUT_DRYRUN` (~65 lines) out of the live capture script.
   - Move `selftest()` (lines 843–1105) to `tests/test_print_time_read.py` under `pytest`/`unittest` (unless `--selftest` is an established convention across `scanner/`), trim `schedule()` (lines 816–840), and deduplicate the 160-line module docstring repeated in `_hike_pct`/`_incremental_bps`/`passthroughs`—shrinking the module from ~1,240 lines to ~400.

---

### 3. Cannot judge from the diff alone

1. **`fedwatch_fallback.py` (`intraday_probs`, `_last_bar_at`, `MEETING*`)**:
   - Line 873 asserts `fb._last_bar_at` returns `None` when a contract's last bar is `>30 min` old. On `cpi-nov` (Dec 10) and `ppi-nov` (Dec 11)—*after* the Dec 9 FOMC decision—the decided `DEC 26` contract can easily go >30 min without a Globex trade; if `intraday_probs` raises or sets `dec` to `None`, `_incremental_bps["jan"]` (line 335: `exp.get("dec") is not None`) will fail to score post-Dec-9 prints.
   - Whether `out["bar_ts"]` keys always match `MEETING_MONTH = {"dec": "DEC 26", "jan": "JAN 27", "mar": "MAR 27"}` (vs clean-month FedWatch contracts like `"FEB 27"` / `"APR 27"`).
   - Whether `intraday_probs(at_et)` fetches live FRED `current_range`/`effr` as-of wall-clock `now` (which would inject post-Dec-9 ranges into historical `--dry-run` or delayed `--refresh` runs) vs as-of `at_et`, and whether it exposes the unfiltered newest bar timestamp across the Yahoo feed.
2. **`hypothesis_reads.book()` and `live_trade.client()`**:
   - Exact return units/types on empty or one-sided orderbooks, HTTP timeout/retry settings (whether 3–6 sequential `book()` calls can blow past the 60s `pre` window), and that `live_trade.client()` has no side effects at import/init.

VERDICT: BLOCKER

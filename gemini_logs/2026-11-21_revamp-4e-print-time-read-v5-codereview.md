# Code review — revamp-4e-print-time-read-v5 (2026-11-21)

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
index 0000000..4f3fc6a
--- /dev/null
+++ b/scanner/print_time_read.py
@@ -0,0 +1,1553 @@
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
+* Freshness is anchored to the WINDOW's bar, not the feed's newest
+  bar: Yahoo omits 5m bars with zero trades, so requiring every
+  contract to print inside a 10m slice would deadlock windows forever
+  (the Dec contract routinely prints zero trades in [08:30, 08:35)
+  once its meeting is decided). A benchmark is fresh when the feed
+  has caught up to the window's bar — the newest bar Yahoo serves is
+  at or after the bar's floor (the 5m floor of the window time minus
+  one second, so a window on an exact 5m boundary takes the bar
+  CLOSING by the window, not the bar starting at it) — AND the bar is
+  complete (wall-clock is at least 15 min past the bar start: 5-min
+  bar + 10-min delay — a --refresh run mid-bar must not lock in a
+  partial bar). A quiet window (no trades in the window's bar) is
+  rescued by the feed head: if the unfiltered feed head is at or
+  after the bar floor, the feed is caught up and the window's bar
+  genuinely has no trades, so the last trade stands. Post-print
+  windows additionally require the benchmark meeting's contract to
+  have traded at or after the release (otherwise its price is still
+  the pre-print last trade). Legs whose last bar predates the
+  release are listed in stale_legs; a pass-through is not scored
+  when the BENCHMARK meeting's contract (or its still-undecided
+  prior meeting's contract) did not trade after the release.
+* A PENDING benchmark carries the raw strip (distributions + bar_ts)
+  but NO derived numbers (hike_pct / expected_rate / incremental all
+  None) — nothing computed from stale bars leaks into a finalized row.
+  There is NO daily-close fallback in this protocol: a close is a
+  pre-print number, so it can never benchmark a post-print window. A
+  missing benchmark stays pending until --refresh fills it.
+
+Each leg is scored against its OWN meeting's incremental (a Fed leg's
+meeting is read from its ticker: KXFEDDECISION-27JAN-H25 -> jan;
+non-Fed legs fall back to --benchmark-leg). A row's `passthrough`
+entries name the meeting each leg was scored on, and
+`passthrough_note` names every leg that was skipped and why. The dec
+incremental is NOT invariant to the target range, so a dec leg is not
+scored when current_range changed mid-release (jan/mar are
+range-invariant and score through a range change).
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
+(13.29 -> 13.30bp). Scoring a Mar leg against the cumulative tail
+fabricates a benchmark move where none occurred. The incremental is
+also modal-free (no threshold to go stale when the modal flips
+mid-window). The jan/mar incrementals are, verified against a
+fabricated Dec-10 strip, invariant to the post-Dec-9 target range
+(6.19bp vs 6.21bp whether FRED's range is stale or updated); the dec
+incremental is NOT (25bp / 100pp if the range updates mid-release),
+so dec legs are blocked when the range changes (see above).
+
+ONE BREAK FROM THE ARCHIVE, stated plainly: the archive's 14.1bp was
+computed with a single-bucket approximation for the Dec leg
+(Delta P(Dec hike) x 25bp = 8.0pp x 0.25), which ignores the Dec
+distribution's +50bp tail. The EXACT construction gives 9.76bp
+(39.0pp) on the same Nov 9 -> Nov 10 close-to-close, so the exact
+pass-through on the archive print is 0.40, not the archive's 0.27.
+The archive's 0.27 stands as recorded; forward prints are scored on
+the exact construction and are comparable to EACH OTHER, not to 0.27.
+The binary-step conversion (bp / 25bp = pp) assumes the meeting step
+is 0 or +25bp; the full distributions are in the row for anyone who
+wants a different conversion. Expectations are normalized by the
+bucket sum (a 0.1% rounding total is ~0.4bp of phantom move); rows
+whose buckets sum more than 1.0pp from 100% carry no derived numbers.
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
+    (e.g. 4.2066). Normalized by the buckets' own sum: cme_fedwatch
+    rounds each bucket to 0.1%, so the sum routinely lands at 99.9 or
+    100.1, and dividing by 100.0 would assign a 0.00% rate to the
+    residual — a ~0.43bp phantom shift per meeting, larger than the
+    0.5bp scoring floor. None when the distribution is empty or its
+    sum is more than 1.0pp from 100 (corrupt data, not rounding)."""
+    if not probs:
+        return None
+    w = sum(probs.values())
+    if abs(w - 100.0) > 1.0:
+        return None
+    total = 0.0
+    for label, p in probs.items():
+        mid = _bucket_mid(label)
+        if mid is None:
+            return None
+        total += mid * p
+    return round(total / w, 4)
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
+        return round(probs.get(f"{hi:.2f}%-{hi + 0.25:.2f}%", 0.0), 1)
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
+def _bar_floor(at_et):
+    """Start of the 5m bar the benchmark rests on: the last bar that
+    CLOSES by the window time. A window exactly on a bar boundary
+    (t120m at 10:30) takes the [10:25, 10:30) bar, not the [10:30,
+    10:35) bar whose trades land after the Kalshi legs were read."""
+    shifted = at_et - timedelta(seconds=1)
+    return shifted.replace(minute=(shifted.minute // 5) * 5,
+                           second=0, microsecond=0)
+
+
+def _freshness(bar_ts, feed_head_ts, at_et, now_et, min_bar_et=None):
+    """Is the strip's feed caught up to the window? Fresh when:
+    (a) the window's own bar has arrived — the newest bar at or
+    before the window is at least the bar floor, OR the feed head
+    (newest bar Yahoo served, even after the window) is at least the
+    bar floor, which rescues a quiet window where no contract traded
+    inside the window's bar (Yahoo omits zero-trade bars; the price
+    is then the last trade, and bar_ts shows its age);
+    (b) the window's bar is complete — wall-clock is at least
+    BAR_COMPLETE_MIN past the bar floor (5-min bar + ~10-min delay),
+    so a mid-bar refresh cannot lock in a partial bar;
+    (c) for post-print windows, at least one contract traded after
+    the release (the newest bar at or before the window is at or
+    after min_bar_et) — otherwise the benchmark's prices are still
+    pre-print.
+    Returns (fresh, note). Per-leg volume is NOT required: a thin
+    leg's last trade may be older — the price is still the last
+    trade, and bar_ts records exactly how old.
+    """
+    if not bar_ts:
+        return False, "no bars served"
+    try:
+        parsed = {m: _parse_bar_ts(ts) for m, ts in bar_ts.items()
+                  if ts is not None}
+        head_parsed = [_parse_bar_ts(ts) for ts in
+                       (feed_head_ts or {}).values() if ts is not None]
+    except (ValueError, TypeError):
+        return False, "unparseable bar timestamps"
+    if not parsed:
+        return False, "no bars served"
+    floor = _bar_floor(at_et)
+    latest = max(parsed.values())
+    head = max(head_parsed) if head_parsed else None
+    if latest < floor and (head is None or head < floor):
+        return False, ("the window's " + floor.strftime("%H:%M") +
+                       " bar has not arrived (newest bar " +
+                       latest.strftime("%H:%M") + "); re-run --refresh "
+                       "once Yahoo serves it")
+    if now_et < floor + timedelta(minutes=BAR_COMPLETE_MIN):
+        return False, ("the window's " + floor.strftime("%H:%M") +
+                       " bar is still in progress (partial bar); re-run "
+                       "--refresh once it closes")
+    if min_bar_et is not None and latest < min_bar_et:
+        return False, ("no contract traded after the release yet "
+                       "(newest bar " + latest.strftime("%H:%M") +
+                       "); re-run --refresh once the post-print bars "
+                       "arrive")
+    if latest < floor:
+        return True, ("quiet window: no trades in the window's bar; "
+                      "last-trade prices (see bar_ts)")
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
+def _pending_benchmark(at_et, front, note):
+    """A benchmark that carries no derived numbers: the raw strip is
+    absent (fetch failed) or stale, so hike_pct / expected_rate /
+    incremental are all None — nothing computed from stale bars leaks
+    into a finalized row."""
+    return {"kind": "zq_intraday_pending", "at_et": at_et.isoformat(),
+            "current_range": None, "target_source": None,
+            "range_suspect": False, "effr": None,
+            "front_meeting": front, "meetings": {},
+            "bar_ts": {}, "feed_head_ts": {}, "stale_legs": [],
+            "hike_pct": None, "expected_rate_pct": None,
+            "incremental_bps": None, "note": note}
+
+
+def benchmark_at(at_et, front, min_bar_et=None, now_et=None):
+    """ZQ benchmark for one moment. Always returns a benchmark dict.
+
+    `front` is the RELEASE's front meeting (see release_front), not the
+    window's. `min_bar_et` (post-print windows): legs whose last bar
+    predates it are listed in stale_legs (informational — the benchmark
+    is still fresh if the feed caught up; see _freshness). The strip is
+    read at at_et minus one second, so a window exactly on a bar
+    boundary takes the bar that CLOSES by the window, not the bar
+    starting at it. Any failure after the fetch — unparseable bars, a
+    missing range — degrades to pending, never raises into do_read.
+    A PENDING benchmark carries the raw strip (distributions + bar_ts)
+    but NO derived numbers (hike_pct / expected_rate / incremental
+    all None). current_range is stored as a list (JSON round-trips
+    tuples to lists; comparing the two forms is always True).
+    """
+    now_et = now_et or datetime.now(ET)
+    try:
+        out = fb.intraday_probs(at_et - timedelta(seconds=1))
+    except Exception as e:  # noqa: BLE001 - pending, never fabricated
+        return _pending_benchmark(
+            at_et, front,
+            "intraday ZQ fetch failed (" + str(e) +
+            "); re-run --refresh once Yahoo serves the bars")
+    try:
+        probs = {k: _meeting_probs(out, v) for k, v in BENCH_MEETING.items()}
+        bar_ts = out.get("bar_ts") or {}
+        if not isinstance(bar_ts, dict) or not bar_ts:
+            raise ValueError("intraday strip returned no bar timestamps")
+        cur_range = list(out["current_range"])
+        stale_legs = sorted(
+            m for m, ts in bar_ts.items()
+            if min_bar_et is not None and ts is not None
+            and _parse_bar_ts(ts) < min_bar_et)
+        fresh, fresh_note = _freshness(bar_ts, out.get("feed_head_ts"),
+                                       at_et, now_et, min_bar_et)
+    except Exception as e:  # noqa: BLE001 - pending, never fabricated
+        return _pending_benchmark(
+            at_et, front,
+            "intraday ZQ strip unusable (" + str(e) +
+            "); re-run --refresh once Yahoo serves the bars")
+    bench = {"kind": ("zq_intraday_5m" if fresh
+                      else "zq_intraday_pending"),
+             "at_et": at_et.isoformat(),
+             "current_range": cur_range,
+             "target_source": out.get("target_source"),
+             "range_suspect": _range_suspect(out.get("effr"), cur_range),
+             "effr": out.get("effr"),
+             "front_meeting": front,
+             "meetings": probs,
+             "bar_ts": bar_ts,
+             "feed_head_ts": out.get("feed_head_ts") or {},
+             "stale_legs": stale_legs,
+             "hike_pct": None, "expected_rate_pct": None,
+             "incremental_bps": None,
+             "note": fresh_note}
+    if fresh:
+        bench["hike_pct"] = {k: _hike_pct(k, probs, cur_range, front)
+                             for k in probs}
+        bench["expected_rate_pct"] = {k: _expected_rate(v)
+                                      for k, v in probs.items()}
+        bench["incremental_bps"] = _incremental_bps(probs, cur_range,
+                                                     front)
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
+    crossed = (spread is not None and spread < 0)
+    return {"ticker": ticker, "ts": ts,
+            "bid_c": yb, "ask_c": ya,
+            "mid_c": (round((yb + ya) / 2, 2)
+                      if (yb is not None and ya is not None
+                          and not too_wide and not crossed) else None),
+            "spread_c": spread,
+            "two_sided": yb is not None and ya is not None,
+            "spread_too_wide": bool(too_wide),
+            "crossed": bool(crossed),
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
+    The results directory is created here, before the lock file is
+    opened — on a clean checkout the first live read must not crash
+    after the orderbooks were already fetched.
+    """
+    path.parent.mkdir(parents=True, exist_ok=True)
+    lock_path = path.with_name(path.name + ".lock")
+    with open(lock_path, "w") as f:
+        fcntl.flock(f, fcntl.LOCK_EX)
+        try:
+            yield
+        finally:
+            fcntl.flock(f, fcntl.LOCK_UN)
+
+
+def _write_row(path, row):
+    """Append one JSONL row. Call under _locked(path)."""
+    with open(path, "a") as f:
+        f.write(json.dumps(row) + "\n")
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
+import re as _re
+
+_TICKER_MEETING = _re.compile(r"KXFEDDECISION-\d{2}(DEC|JAN|MAR)-")
+_MEETING_BY_MONTH = {"DEC": "dec", "JAN": "jan", "MAR": "mar"}
+
+
+def _leg_meeting(ticker):
+    """The ZQ meeting a Kalshi Fed leg pays on, inferred from its
+    ticker (KXFEDDECISION-26DEC-H25 -> dec, 27JAN -> jan, 27MAR ->
+    mar), or None for a non-Fed leg. Each leg is scored against its
+    OWN meeting's incremental — the family's tests are per-tenor
+    (H-098 scores Mar vs Mar, H-096 Jan vs Jan), not all legs against
+    one benchmark meeting."""
+    m = _TICKER_MEETING.match(ticker or "")
+    return _MEETING_BY_MONTH[m.group(1)] if m else None
+
+
+def _range_of(bench):
+    """current_range as a list (or None): the benchmark stores it as a
+    list, but an older row may hold a tuple — compare like with like."""
+    r = (bench or {}).get("current_range")
+    return list(r) if r is not None else None
+
+
+def _range_changed(pre_bench, bench):
+    """True only when both rows carry a range and they differ. A
+    missing range (pending fetch) is not a change."""
+    pre_r, r = _range_of(pre_bench), _range_of(bench)
+    return pre_r is not None and r is not None and pre_r != r
+
+
+def passthroughs(pre_row, row, bench_key):
+    """Per-leg ΔKalshi mid (c) / Δbenchmark (pp of hike prob) vs the
+    pre-print row. Returns (entries, note).
+
+    The benchmark move is the change in the EXPECTED INCREMENTAL step
+    at the leg's own meeting (see module docstring), NOT the
+    cumulative-tail hike % — the incremental is modal-free. Each leg
+    is scored against its own meeting (_leg_meeting, falling back to
+    bench_key for non-Fed legs). Requires the pre and post rows to
+    carry the SAME benchmark kind (both zq_intraday_5m), and the
+    meeting's contract AND its prior meeting's contract (while the
+    prior is still undecided) to have traded after the release in the
+    post row — otherwise the incremental subtracts a stale pre-print
+    expectation. The dec incremental is NOT range-invariant, so a dec
+    leg is not scored when current_range changed mid-release (jan/mar
+    are invariant and score through a range change; the row records
+    both ranges). A benchmark move under 0.5bp is rounding noise, not
+    a move. `note` names every leg that was skipped and why, even when
+    other legs scored — anything else scores nothing, never a
+    cross-kind subtraction, never a ratio on a ~zero denominator.
+    """
+    if pre_row is None or row is None:
+        return [], "no pre row"
+    pre_bench = pre_row.get("benchmark") or {}
+    bench = row.get("benchmark") or {}
+    if (pre_bench.get("kind") != "zq_intraday_5m"
+            or bench.get("kind") != "zq_intraday_5m"):
+        return [], "benchmark kinds differ or not intraday"
+    front = bench.get("front_meeting") or pre_bench.get("front_meeting")
+    stale = set(bench.get("stale_legs") or [])
+    pre_legs = {l["ticker"]: l for l in pre_row.get("legs", [])}
+    # Per-meeting benchmark move (or the reason it cannot be scored).
+    moves = {}
+    for meeting in ("dec", "jan", "mar"):
+        months = [MEETING_MONTH[meeting]]
+        prior = PRIOR_MEETING.get(meeting)
+        if prior is not None and not (meeting == "jan" and front == "jan"):
+            months.append(MEETING_MONTH[prior])
+        if any(m in stale for m in months):
+            moves[meeting] = (None, "benchmark contract did not trade "
+                                     "post-print")
+            continue
+        pre_incr = (pre_bench.get("incremental_bps") or {}).get(meeting)
+        incr = (bench.get("incremental_bps") or {}).get(meeting)
+        if pre_incr is None or incr is None:
+            moves[meeting] = (None, "benchmark incremental missing")
+            continue
+        d_bps = round(incr - pre_incr, 2)
+        if abs(d_bps) < MIN_BENCH_BPS:
+            moves[meeting] = (None, "benchmark move too small to score")
+            continue
+        if meeting == "dec" and _range_changed(pre_bench, bench):
+            moves[meeting] = (None, "current_range changed mid-release")
+            continue
+        moves[meeting] = ((d_bps, round(d_bps * 4, 1)), None)
+    out = []
+    blocks = []
+    for leg in row.get("legs", []):
+        meeting = _leg_meeting(leg["ticker"]) or bench_key
+        pre_leg = pre_legs.get(leg["ticker"])
+        if not pre_leg:
+            continue
+        if pre_leg.get("mid_c") is None or leg.get("mid_c") is None:
+            continue
+        (move, why) = moves.get(meeting, (None, "unknown meeting"))
+        if move is None:
+            blocks.append(f"{leg['ticker']}: {why}")
+            continue
+        d_bps, d_pp = move
+        d_kalshi = round(leg["mid_c"] - pre_leg["mid_c"], 2)
+        out.append({"leg": leg["ticker"], "benchmark_meeting": meeting,
+                    "d_kalshi_c": d_kalshi, "d_benchmark_bps": d_bps,
+                    "d_benchmark_pp": d_pp,
+                    "ratio": round(d_kalshi / d_pp, 3)})
+    if not out and not blocks:
+        return [], "no leg with a mid in both rows"
+    note = "; ".join(sorted(set(blocks))) if blocks else None
+    return out, note
+
+
+def _check_early(release, window, now_et, force):
+    """Refuse to read a window before its time (unless --force).
+    Returns forced_early (bool). The pre window is [T-5m, T): its
+    window time is T-1m, but a baseline read up to 5 min before the
+    release is still a pre-print baseline — the 60-second needle
+    (cron skew or one slow orderbook retry aborting the monthly
+    baseline) is not worth it. A read inside the grace is still
+    labeled forced_early, and legs_read_ts records the true read
+    time. t2m/t120m have no grace: a t2m read at T+61s is early.
+    """
+    wdt = window_dt(release, window)
+    earliest = (wdt - timedelta(minutes=4) if window == "pre" else wdt)
+    if now_et < earliest:
+        if not force:
+            raise SystemExit(
+                f"window {window} for {release} is at "
+                f"{wdt.strftime('%H:%M')} ET "
+                f"({wdt.astimezone(PT).strftime('%H:%M')} PT); it is now "
+                f"{now_et.strftime('%H:%M')} ET — run at/after the window "
+                "time (or --force to read early and label it so)")
+        return True
+    return now_et < wdt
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
+def _base_row(release, window, bench_key, hypothesis, dry_run):
+    """The row keys shared by a live read and a dry-run replay (the
+    static release/window identity); the caller adds legs, benchmark,
+    pass-through, and timing."""
+    return {"ts": datetime.now(timezone.utc).isoformat(),
+            "release": release,
+            "release_label": RELEASES[release][0],
+            "release_et": release_dt(release).isoformat(),
+            "window": window,
+            "window_et": window_dt(release, window).isoformat(),
+            "hypothesis": hypothesis,
+            "benchmark_leg": bench_key,
+            "dry_run": dry_run}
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
+        row = _base_row(release, window, bench_key, hypothesis, False)
+        row.update({"legs_read_ts": legs_read_ts,
+                    "window_lag_min": window_lag_min,
+                    "forced_early": forced_early,
+                    "legs": legs,
+                    "benchmark": bench,
+                    "current_range_changed": (
+                        _range_changed((pre or {}).get("benchmark"), bench)
+                        if window in ("t2m", "t120m") and pre is not None
+                        else False),
+                    "passthrough": pts,
+                    "passthrough_note": pts_note})
+        _write_row(OUT, row)
+    return row
+
+
+def do_refresh(release):
+    """Fill pending benchmarks for one release, pre -> t2m -> t120m in
+    one pass, then recompute pass-throughs from the (possibly fresh)
+    pre row. Each window's benchmark is independent (the incremental
+    needs no thresholds), so order is reading order only. The file is
+    re-loaded AFTER the Yahoo fetches, under the file lock, so rows
+    appended by a concurrent read during the fetches are not clobbered.
+    Returns 0 when every recorded window is fresh afterwards, 1 when
+    any is still pending (re-run --refresh later). The exit status is
+    computed from the reloaded rows, so a window appended mid-refresh
+    is not missed."""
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
+        pre = _find_row(rows, release, "pre")
+        for window in ("t2m", "t120m"):
+            row = _find_row(rows, release, window)
+            if row is None:
+                continue
+            bench_key = row.get("benchmark_leg") or "jan"
+            pts, note = passthroughs(pre, row, bench_key)
+            row["passthrough"] = pts
+            row["passthrough_note"] = note
+            row["current_range_changed"] = (
+                _range_changed((pre or {}).get("benchmark"),
+                               row.get("benchmark"))
+                if pre is not None else False)
+        _rewrite_rows(OUT, rows)
+        still_pending = [r["window"] for r in rows
+                         if r.get("release") == release
+                         and ((r.get("benchmark") or {}).get("kind")
+                              != "zq_intraday_5m")]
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
+               "spread_too_wide": False, "crossed": False,
+               "fetched_ok": True,
+               "source": ("held_h96_archive (pre-print level)"
+                          if window == "pre"
+                          else "held_h96_archive (T+6m proxy, NOT a "
+                          "T+2m quote)" if window == "t2m"
+                          else "held_h96_archive (no T+120m quote held)"),
+               "note": ("No T+2m/T+120m Jan quotes were held for Nov 10; "
+                        "the T+6m read is the closest held leg quote.")}
+        row = _base_row("cpi-oct", window, "jan", "H-096", True)
+        row.update({"legs_read_ts": None, "window_lag_min": None,
+                    "forced_early": False, "legs": [leg],
+                    "benchmark": bench, "current_range_changed": False,
+                    "passthrough": [], "passthrough_note": None})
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
+    with _locked(OUT_DRYRUN):
+        for r in rows_out:
+            _write_row(OUT_DRYRUN, r)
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
+          "may start up to 5 min before the release but must complete "
+          "before it; t2m within 10 min, t120m within 30 min). One read "
+          "per window serves every hypothesis — --hypothesis is only a "
+          "label on the row. The ZQ benchmark arrives on Yahoo's delay "
+          "— if a row lands with a pending benchmark, run --refresh "
+          "<release> ~15 min later to fill it in.")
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
+    # rows (results/fedwatch_fallback.jsonl). Expectations are
+    # NORMALIZED by the bucket sum: the Nov 10 Jan buckets sum to
+    # 100.1%, so the archive's printed 4.304 (the unnormalized
+    # bucket-mid sum) is 0.4bp high; the normalized value is 4.3001.
+    nov9 = {"dec": {"3.75%-4.00%": 16.0, "4.00%-4.25%": 84.0},
+            "jan": {"3.75%-4.00%": 12.3, "4.00%-4.25%": 68.4,
+                    "4.25%-4.50%": 19.3}}
+    nov10 = {"dec": {"4.00%-4.25%": 92.0, "4.25%-4.50%": 8.0},
+             "jan": {"4.00%-4.25%": 35.0, "4.25%-4.50%": 60.1,
+                     "4.50%-4.75%": 5.0}}
+    check("expected Jan rate Nov 9 is the archive's 4.143",
+          _expected_rate(nov9["jan"]) == 4.1425)
+    check("expected Jan rate Nov 10 is 4.3001 (normalized; the archive's "
+          "printed 4.304 was the unnormalized sum)",
+          _expected_rate(nov10["jan"]) == 4.3001)
+    check("expected Dec rate Nov 9 is 4.085, Nov 10 is 4.145",
+          _expected_rate(nov9["dec"]) == 4.085
+          and _expected_rate(nov10["dec"]) == 4.145)
+    check("a bucket sum 1.0pp off 100% carries no expectation",
+          _expected_rate({"4.00%-4.25%": 98.9}) is None)
+    # Exact incremental: Nov 9 Jan step 5.75bp, Nov 10 15.51bp,
+    # so the close-to-close move is 9.76bp (39.0pp) — NOT the
+    # archive's 14.1bp (56.4pp), which used the single-bucket
+    # approximation for the Dec leg (dP(Dec hike) x 25bp, ignoring the
+    # +50bp tail). The exact pass-through on the archive print is
+    # 0.40, not 0.27; the archive's 0.27 stands as recorded.
+    check("incremental Jan Nov 9 is 5.75bp, Nov 10 is 15.51bp",
+          _incremental_bps(nov9, (3.75, 4.00), "dec")["jan"] == 5.75
+          and _incremental_bps(nov10, (3.75, 4.00), "dec")["jan"] == 15.51)
+    check("exact close-to-close incremental move is 9.76bp (39.0pp)",
+          round(15.51 - 5.75, 2) == 9.76
+          and round(9.76 * 4, 1) == 39.0)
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
+    # move either way (13.29 -> 13.30bp, +0.01bp): the incremental is
+    # modal-free by construction. (The v4 pins read 13.71 / 8.76; the
+    # normalization moves them to 13.29 / 9.19 — the Mar step was
+    # never -0.41bp, that was rounding error.)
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
+    check("expected Mar step is flat 13.29 -> 13.30bp (no Mar move)",
+          _incremental_bps(nov10_pre, (3.75, 4.00), "dec")["mar"] == 13.29
+          and _incremental_bps(nov10_t2m, (3.75, 4.00), "dec")["mar"]
+          == 13.30)
+    check("expected Jan step pre is 9.19bp, T+2m is 12.63bp",
+          _incremental_bps(nov10_pre, (3.75, 4.00), "dec")["jan"] == 9.19
+          and _incremental_bps(nov10_t2m, (3.75, 4.00), "dec")["jan"]
+          == 12.63)
+    # Freshness: anchored to the WINDOW's bar floor (the 5m floor of
+    # the window time minus 1s — a window on an exact 5m boundary
+    # takes the bar CLOSING by the window). t120m at 10:30 rests on
+    # the [10:25, 10:30) bar; t2m at 08:32 on the [08:30, 08:35) bar.
+    check("bar floor of 10:30 is 10:25 (boundary takes the closing bar)",
+          _bar_floor(datetime(2026, 11, 10, 10, 30, tzinfo=ET))
+          == datetime(2026, 11, 10, 10, 25, tzinfo=ET))
+    check("bar floor of 08:32 is 08:30",
+          _bar_floor(datetime(2026, 11, 10, 8, 32, tzinfo=ET))
+          == datetime(2026, 11, 10, 8, 30, tzinfo=ET))
+    at = datetime(2026, 11, 10, 8, 32, tzinfo=ET)
+    bars_fresh = {"DEC 26": "2026-11-10T08:30:00-05:00",
+                  "JAN 27": "2026-11-10T08:30:00-05:00",
+                  "MAR 27": "2026-11-10T08:25:00-05:00"}
+    check("fresh when the newest bar is 08:30 and now is 08:50",
+          _freshness(bars_fresh, {}, at,
+                     datetime(2026, 11, 10, 8, 50, tzinfo=ET))[0] is True)
+    check("a thin leg's older bar does not block freshness",
+          _freshness(bars_fresh, {}, at,
+                     datetime(2026, 11, 10, 8, 50, tzinfo=ET))[0] is True)
+    check("not fresh mid-bar (now 08:41, bar floor 08:30 + 15m = 08:45)",
+          _freshness(bars_fresh, {}, at,
+                     datetime(2026, 11, 10, 8, 41, tzinfo=ET))[0] is False)
+    check("not fresh when the feed is behind (newest bar 08:15)",
+          _freshness({"DEC 26": "2026-11-10T08:15:00-05:00",
+                      "JAN 27": "2026-11-10T08:15:00-05:00"},
+                     {}, datetime(2026, 11, 10, 8, 29, tzinfo=ET),
+                     datetime(2026, 11, 10, 8, 29, tzinfo=ET))[0] is False)
+    check("empty bar_ts is not fresh",
+          _freshness({}, {}, at,
+                     datetime(2026, 11, 10, 8, 50, tzinfo=ET))[0] is False)
+    # Quiet window: no contract traded in the window's bar, but the
+    # feed head proves Yahoo has caught up — fresh, with a note.
+    check("quiet window rescued by the feed head",
+          _freshness({"DEC 26": "2026-11-10T08:25:00-05:00"},
+                     {"DEC 26": "2026-11-10T08:35:00-05:00"},
+                     at, datetime(2026, 11, 10, 8, 50, tzinfo=ET))
+          == (True, "quiet window: no trades in the window's bar; "
+                    "last-trade prices (see bar_ts)"))
+    check("a feed head BEHIND the floor does not rescue the window",
+          _freshness({"DEC 26": "2026-11-10T08:25:00-05:00"},
+                     {"DEC 26": "2026-11-10T08:25:00-05:00"},
+                     at, datetime(2026, 11, 10, 8, 50, tzinfo=ET))[0]
+          is False)
+    # Post-print: the feed may be caught up (head past the floor) but
+    # no contract traded after the release — the prices are still
+    # pre-print, so the window is not fresh. (The min_bar branch can
+    # only fire via the head rescue: a newest bar at/after the floor
+    # is always at/after the release minute for a post-print window.)
+    check("post-print quiet window (head caught up, no post-release "
+          "trade) is not fresh",
+          _freshness({"DEC 26": "2026-11-10T08:25:00-05:00"},
+                     {"DEC 26": "2026-11-10T08:35:00-05:00"},
+                     at, datetime(2026, 11, 10, 8, 50, tzinfo=ET),
+                     min_bar_et=datetime(2026, 11, 10, 8, 30, tzinfo=ET))
+          == (False, "no contract traded after the release yet "
+                     "(newest bar 08:25); re-run --refresh once the "
+                     "post-print bars arrive"))
+    check("post-print window with an 08:35 trade is fresh",
+          _freshness({**bars_fresh,
+                      "JAN 27": "2026-11-10T08:35:00-05:00"}, {}, at,
+                     datetime(2026, 11, 10, 8, 55, tzinfo=ET),
+                     min_bar_et=datetime(2026, 11, 10, 8, 30, tzinfo=ET))[0]
+          is True)
+    # Range-suspect tripwire: EFFR outside the stated range.
+    check("EFFR above the range top is suspect",
+          _range_suspect(4.13, (3.75, 4.00)) is True)
+    check("EFFR inside the range is not suspect",
+          _range_suspect(3.88, (3.75, 4.00)) is False)
+    check("missing EFFR is not suspect",
+          _range_suspect(None, (3.75, 4.00)) is False)
+    # Timing guards. The pre window is [T-5m, T): a read up to 5 min
+    # before the release is still a pre-print baseline (labeled
+    # forced_early), a read earlier than that refuses without --force.
+    check("pre at T-2m is inside the grace (flagged early, not refused)",
+          _check_early("cpi-oct", "pre",
+                       datetime(2026, 11, 10, 8, 28, tzinfo=ET),
+                       False) is True)
+    try:
+        _check_early("cpi-oct", "pre",
+                     datetime(2026, 11, 10, 8, 24, tzinfo=ET), False)
+        check("pre at T-6m refuses without --force", False)
+    except SystemExit:
+        check("pre at T-6m refuses without --force", True)
+    check("pre at T-1m is on time",
+          _check_early("cpi-oct", "pre",
+                       datetime(2026, 11, 10, 8, 29, tzinfo=ET),
+                       False) is False)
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
+    crossed = _leg_quote("T", "ts", 50, 49)
+    check("crossed book (bid 50 > ask 49) is mid None, flagged crossed",
+          crossed["mid_c"] is None and crossed["crossed"] is True
+          and crossed["spread_c"] == -1)
+    # _leg_meeting reads the meeting off a Fed ticker; anything else
+    # has no meeting (the caller falls back to --benchmark-leg).
+    check("_leg_meeting reads dec/jan/mar off the ticker",
+          _leg_meeting("KXFEDDECISION-26DEC-H25") == "dec"
+          and _leg_meeting("KXFEDDECISION-27JAN-H25") == "jan"
+          and _leg_meeting("KXFEDDECISION-27MAR-H25") == "mar"
+          and _leg_meeting("KXBTCD-26NOV20-T65000") is None)
+    # _range_changed: a tuple row and a list row with the same values
+    # are the same range; a missing range is not a change.
+    check("_range_changed is False for tuple vs identical list",
+          _range_changed({"current_range": (3.75, 4.00)},
+                         {"current_range": [3.75, 4.00]}) is False)
+    check("_range_changed is False when a range is missing",
+          _range_changed({"current_range": None},
+                         {"current_range": [3.75, 4.00]}) is False)
+    check("_range_changed is True when the ranges differ",
+          _range_changed({"current_range": [3.75, 4.00]},
+                         {"current_range": [4.00, 4.25]}) is True)
+    # Pass-through on the incremental (Nov 10 fixture numbers,
+    # NORMALIZED): pre incr dec 24.32 / jan 9.19 / mar 13.29 ->
+    # t2m dec 27.87 / jan 12.63 / mar 13.30. Each Fed leg scores
+    # against ITS OWN meeting: the Jan leg moves 15.5c on a 3.44bp
+    # (13.8pp) Jan step -> ratio 1.123; the Dec leg moves 5.0c on a
+    # 3.55bp (14.2pp) Dec step -> 0.352; the Mar leg is SKIPPED (its
+    # step moved 0.01bp, below the 0.5bp noise floor) and the note
+    # names it.
+    def _bench(probs, incr, stale=(), current_range=(3.75, 4.00)):
+        return {"kind": "zq_intraday_5m", "current_range": current_range,
+                "meetings": probs, "stale_legs": list(stale),
+                "incremental_bps": incr}
+    pre = {"legs": [{"ticker": "KXFEDDECISION-26DEC-H25", "mid_c": 50.0},
+                    {"ticker": "KXFEDDECISION-27JAN-H25", "mid_c": 20.0},
+                    {"ticker": "KXFEDDECISION-27MAR-H25", "mid_c": 36.0},
+                    {"ticker": "KXBTCD-26NOV20-T65000", "mid_c": 10.0}],
+           "benchmark": _bench(nov10_pre,
+                               {"dec": 24.32, "jan": 9.19, "mar": 13.29})}
+    row = {"legs": [{"ticker": "KXFEDDECISION-26DEC-H25", "mid_c": 55.0},
+                    {"ticker": "KXFEDDECISION-27JAN-H25", "mid_c": 35.5},
+                    {"ticker": "KXFEDDECISION-27MAR-H25", "mid_c": 38.0},
+                    {"ticker": "KXBTCD-26NOV20-T65000", "mid_c": 14.0}],
+           "benchmark": _bench(nov10_t2m,
+                               {"dec": 27.87, "jan": 12.63, "mar": 13.30})}
+    pts, note = passthroughs(pre, row, "jan")
+    check("per-leg pass-through: Dec 0.352, Jan 1.123, BTC on the Jan "
+          "fallback 0.290, Mar skipped and named",
+          len(pts) == 3 and pts[0] == {
+              "leg": "KXFEDDECISION-26DEC-H25",
+              "benchmark_meeting": "dec", "d_kalshi_c": 5.0,
+              "d_benchmark_bps": 3.55, "d_benchmark_pp": 14.2,
+              "ratio": 0.352}
+          and pts[1] == {"leg": "KXFEDDECISION-27JAN-H25",
+                         "benchmark_meeting": "jan", "d_kalshi_c": 15.5,
+                         "d_benchmark_bps": 3.44, "d_benchmark_pp": 13.8,
+                         "ratio": 1.123}
+          and pts[2]["leg"] == "KXBTCD-26NOV20-T65000"
+          and pts[2]["benchmark_meeting"] == "jan"
+          and pts[2]["ratio"] == 0.29
+          and note == "KXFEDDECISION-27MAR-H25: benchmark move too "
+                      "small to score")
+    # A stale PRIOR meeting blocks the leg: with DEC 26 stale the Jan
+    # leg is unscored (its incremental subtracts a stale Dec
+    # expectation) and the Dec leg is unscored too (its own contract
+    # did not trade) — but the Mar leg still scores, because its prior
+    # (Jan) traded. The fixture moves the Mar step 13.29 -> 14.00
+    # (0.71bp = 2.8pp) for this check so the Mar score is visible.
+    pts, note = passthroughs(pre, {**row, "legs": [
+        {"ticker": "KXFEDDECISION-26DEC-H25", "mid_c": 55.0},
+        {"ticker": "KXFEDDECISION-27JAN-H25", "mid_c": 35.5},
+        {"ticker": "KXFEDDECISION-27MAR-H25", "mid_c": 38.0},
+        {"ticker": "KXBTCD-26NOV20-T65000", "mid_c": 14.0}],
+        "benchmark": _bench(
+            nov10_t2m, {"dec": 27.87, "jan": 12.63, "mar": 14.00},
+            stale=("DEC 26",))}, "jan")
+    check("stale prior (DEC 26) blocks Dec and Jan but not Mar",
+          len(pts) == 1 and pts[0] == {
+              "leg": "KXFEDDECISION-27MAR-H25",
+              "benchmark_meeting": "mar", "d_kalshi_c": 2.0,
+              "d_benchmark_bps": 0.71, "d_benchmark_pp": 2.8,
+              "ratio": 0.714}
+          and "KXFEDDECISION-27JAN-H25: benchmark contract did not "
+              "trade post-print" in note
+          and "KXFEDDECISION-26DEC-H25: benchmark contract did not "
+              "trade post-print" in note)
+    # A range change mid-release blocks the dec leg only (its
+    # incremental is not range-invariant); jan/mar score through it.
+    pts, note = passthroughs(pre, {**row, "benchmark": _bench(
+        nov10_t2m, {"dec": 27.87, "jan": 12.63, "mar": 13.30},
+        current_range=(4.00, 4.25))}, "jan")
+    check("range change blocks Dec, Jan still scores",
+          len(pts) == 2
+          and pts[0]["leg"] == "KXFEDDECISION-27JAN-H25"
+          and pts[1]["leg"] == "KXBTCD-26NOV20-T65000"
+          and "KXFEDDECISION-26DEC-H25: current_range changed "
+              "mid-release" in note)
+    # A non-Fed leg falls back to --benchmark-leg: with the fallback
+    # mar it is skipped (the Mar step did not move).
+    pts, note = passthroughs(
+        {"legs": [{"ticker": "KXBTCD-26NOV20-T65000", "mid_c": 10.0}],
+         "benchmark": pre["benchmark"]},
+        {"legs": [{"ticker": "KXBTCD-26NOV20-T65000", "mid_c": 14.0}],
+         "benchmark": row["benchmark"]}, "mar")
+    check("non-Fed leg with a mar fallback is skipped (Mar step flat)",
+          pts == []
+          and note == "KXBTCD-26NOV20-T65000: benchmark move too small "
+                      "to score")
+    check("mixed benchmark kinds score nothing",
+          passthroughs(pre, {**row, "benchmark": {
+              "kind": "zq_intraday_pending",
+              "incremental_bps": {"jan": 12.63}}}, "jan")[0] == [])
+    check("a stale benchmark contract blocks its own meeting and the "
+          "next meeting (prior), but not Dec",
+          passthroughs(pre, {**row, "benchmark": _bench(
+              nov10_t2m, {"dec": 27.87, "jan": 12.63, "mar": 13.30},
+              stale=("JAN 27",))}, "jan")[0][0]
+          == {"leg": "KXFEDDECISION-26DEC-H25",
+              "benchmark_meeting": "dec", "d_kalshi_c": 5.0,
+              "d_benchmark_bps": 3.55, "d_benchmark_pp": 14.2,
+              "ratio": 0.352})
+    check("zero benchmark move scores nothing, not inf",
+          passthroughs(pre, {"legs": [{"ticker":
+                                       "KXFEDDECISION-27JAN-H25",
+                                       "mid_c": 21.0}],
+                            "benchmark": _bench(
+                                nov10_t2m,
+                                {"dec": 27.87, "jan": 9.19,
+                                 "mar": 13.29})},
+                       "jan")[0] == [])
+    check("one-sided leg (mid None) scores nothing",
+          passthroughs({"legs": [{"ticker": "KXFEDDECISION-27JAN-H25",
+                                  "mid_c": None}],
+                        "benchmark": _bench(
+                            nov10_pre,
+                            {"dec": 24.32, "jan": 9.19, "mar": 13.29})},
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
+        return do_refresh(a.refresh)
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

1. **Per-contract Yahoo feed lag silently locks stale bars into finalized rows (`_freshness`, `benchmark_at`, `do_refresh`)**
   ```python
   latest = max(parsed.values())
   head = max(head_parsed) if head_parsed else None
   if latest < floor and (head is None or head < floor):
       return False, ...
   ```
   ```python
   stale_legs = sorted(
       m for m, ts in bar_ts.items()
       if min_bar_et is not None and ts is not None
       and _parse_bar_ts(ts) < min_bar_et)
   ```
   ```python
   if (row.get("benchmark") or {}).get("kind") == "zq_intraday_5m":
       print(f"{release} {window}: benchmark already fresh "
             "(zq_intraday_5m)")
       fresh_bench[window] = row["benchmark"]
       continue
   ```
   Each ZQ contract on Yahoo (`ZQZ26.CBT`, `ZQF27.CBT`, `ZQH27.CBT`, …) is fetched separately and can lag independently around the ~10m delay / Globex backfill window. Taking `max(...)` across contracts means a **single** contract reaching `floor` marks the entire strip `"zq_intraday_5m"`, after which `do_refresh` never re-fetches that window again:
   - **`pre` (`min_bar_et=None`)**: `stale_legs` is `[]`. If `DEC 26` reached `08:25` while `JAN 27`'s Yahoo endpoint was still serving `08:10`, `pre` is permanently finalized with an `08:10` `JAN 27` bar and `passthroughs` scores post-print windows against it with no warning.
   - **`t120m` (`10:30` ET, `floor=10:25`, `min_bar_et=08:30`)**: `stale_legs` only checks `< min_bar_et` (`08:30`), not `< floor` (`10:25`). If `DEC 26` served `10:25` while `JAN 27`'s feed lagged at `09:15`, `"JAN 27"` is not in `stale_legs`, `passthroughs` scores the `10:30` Kalshi quote against an `09:15` ZQ bar, and `do_refresh` never updates it.
   - **`t2m` (`08:32` ET)**: if `MAR 27` served `08:30` while `JAN 27` was still delayed at `08:25`, `t2m` is finalized as `"zq_intraday_5m"` with `"JAN 27"` in `stale_legs`, and `do_refresh` permanently skips `t2m` even after Yahoo serves `JAN 27`'s `08:30` bar.

2. **`_leg_meeting` misroutes unsupported `KXFEDDECISION` tenors/years, non-`H25` strikes, and `KXFED` legs to the wrong benchmark or wrong sign**
   ```python
   _TICKER_MEETING = _re.compile(r"KXFEDDECISION-\d{2}(DEC|JAN|MAR)-")
   _MEETING_BY_MONTH = {"DEC": "dec", "JAN": "jan", "MAR": "mar"}
   ```
   ```python
   meeting = _leg_meeting(leg["ticker"]) or bench_key
   ...
   (move, why) = moves.get(meeting, (None, "unknown meeting"))
   ```
   - A later FOMC leg such as `KXFEDDECISION-27MAY-H25` or `KXFEDDECISION-27JUN-H25` (or rate-level series `KXFED-27MAR-T4.25`) returns `None` from `_leg_meeting` and falls back to `bench_key` (`"jan"`), silently scoring a May/June/March leg against the Jan ZQ move instead of hitting `(None, "unknown meeting")` (which is currently unreachable).
   - `KXFEDDECISION-27DEC-H25` ignores the 2-digit year `\d{2}` and scores Dec 2027 against Dec 2026 (`DEC 26`).
   - Non-`H25` strikes (`-H0` hold, `-C25` cut 25bp, `-H26` >25bp hike) match `_TICKER_MEETING` and get divided by `+d_benchmark_pp` (+25bp hike units), inverting the sign on `-H0`/`-C25` and using the wrong denominator on `-H26`.

3. **Non-meeting anchor contract `FEB 27` (`ZQG27`) is missing from `MEETING_MONTH` staleness checks in `passthroughs`**
   ```python
   MEETING_MONTH = {"dec": "DEC 26", "jan": "JAN 27", "mar": "MAR 27"}
   PRIOR_MEETING = {"jan": "dec", "mar": "jan"}
   ```
   February 2027 has no FOMC meeting, so in CME FedWatch `FEB 27` (`ZQG27`) sets the rate entering the mid-March 2027 meeting ($E[R_{\text{mar}}] = (31 R_{\text{avg,Mar}} - N_{\text{pre}} R_{\text{Feb}}) / N_{\text{post}}$) and anchors post-Jan-27 (only 4 days left in Jan). Non-meeting serial ZQ months are thinner than meeting months; if `"FEB 27"` is in `stale_legs` while `"JAN 27"` and `"MAR 27"` traded post-print, `passthroughs` still scores `mar`/`jan` with a stale pre-print $R_{\text{Feb}}$, inflating $\Delta E[R_{\text{mar}}]$ by $\frac{N_{\text{pre}}}{N_{\text{post}}}\Delta R_{\text{Feb}}$ and fabricating a fake March incremental move.

4. **`--force` re-read causes `do_refresh` to fail with exit code `1` forever and leaves stale rows in `OUT`**
   ```python
   for window, bench in fresh_bench.items():
       row = _find_row(rows, release, window)
       ...
       row["benchmark"] = bench
   ```
   ```python
   still_pending = [r["window"] for r in rows
                    if r.get("release") == release
                    and ((r.get("benchmark") or {}).get("kind")
                         != "zq_intraday_5m")]
   ```
   `do_read(..., force=True)` appends a second row for `(release, window)`. `_find_row` only inspects/updates the **last** matching row, while `still_pending` checks **all** rows in `OUT`. Any earlier pending row for `(release, window)` stays `"zq_intraday_pending"` forever, so every subsequent `--refresh` prints `benchmark already fresh` and then exits `1` (`still pending: <window>`), breaking any job polling `--refresh` for exit `0`.

5. **Mid-release 09:00 ET `effr` update on `ppi-nov` (Dec 11) is unguarded in `passthroughs`**
   ```python
   if exp.get("jan") is not None and exp.get("dec") is not None:
       out["jan"] = round((exp["jan"] - exp["dec"]) * 100, 2)
   ```
   ```python
   if meeting == "dec" and _range_changed(pre_bench, bench):
       moves[meeting] = (None, "current_range changed mid-release")
       continue
   ```
   NY Fed / FRED publishes the prior day's EFFR at ~09:00 ET — directly between `pre`/`t2m` (refreshed ~08:47 ET) and `t120m` (refreshed ~10:45 ET). On Friday Dec 11 (`ppi-nov`), Thursday Dec 10's EFFR (the first print under the Dec 9 FOMC rate) publishes at 09:00 ET. With `NOV 26` expired, if `cme_fedwatch` uses `effr` for Dec 1–9 ($E[R_{\text{dec}}] = \frac{31}{22}R_{\text{avg,Dec}} - \frac{9}{22}\text{EFFR}$), a 25bp EFFR update at 09:00 ET shifts $E[R_{\text{dec}}]$ by $-10.23\text{bp}$ and injects a phantom $+10.23\text{bp}$ ($+40.9\text{pp}$) move into `incremental_bps["jan"]` at `t120m`. `passthroughs` never checks whether `bench["effr"] != pre_bench["effr"]`.

---

### 2. MINORs

- **`_hike_pct` ignores corrupt probability sums**: Module docstring line 125 states *"rows whose buckets sum more than 1.0pp from 100% carry no derived numbers."* `_expected_rate` checks `abs(w - 100.0) > 1.0`, but `_hike_pct` has no sum check (for either `probs` or `prior` probs) and returns numbers on corrupt distributions (e.g., `{"4.00%-4.25%": 50.0}` -> `50.0`).
- **`passthrough_note` silently drops legs skipped due to `mid_c is None` or missing `pre_leg`**: Lines 72–73 and 584–585 state `passthrough_note` *"names every leg that was skipped and why, even when other legs scored"*, but lines 616–619 `continue` without appending to `blocks` when `not pre_leg` or `mid_c is None` (dust >30c, crossed, or one-sided). Whenever another leg scores or hits a benchmark block, those skipped legs disappear from `passthrough_note`.
- **`forced_early` is `True` without `--force`**: In `_check_early`, a `pre` read in `[T-5m, T-1m)` with `force=False` sets `forced_early = True`. Either rename to `early` or track `force` separately from early-grace reads.
- **`_bar_floor` docstring is inaccurate off 5m boundaries**: Says *"the last bar that CLOSES by the window time"*; for `t2m` at `08:32` ET, `_bar_floor` returns `08:30`, which closes at `08:35` (after the `08:32` leg read).
- **Lock held across network I/O in `do_read`**: `benchmark_at(...)` (Yahoo/FRED HTTP calls) runs inside `with _locked(OUT):` at line 684 (unlike `do_refresh`, which fetches outside the lock). Also, `do_read` fetches all Kalshi orderbooks before checking whether `(release, window)` already exists in `OUT` when `not force`.
- **Duplicate tickers in `--legs`**: Not deduplicated (`list(dict.fromkeys(a.legs))`), producing duplicate API fetches and duplicate `passthrough` entries.

---

### 2b. PONYTAIL pass

- **Unreachable fallback in `passthroughs` (line 620 — hides BLOCKER #2)**: `(move, why) = moves.get(meeting, (None, "unknown meeting"))` cannot be reached because `moves` always has `("dec", "jan", "mar")`, `_leg_meeting` only returns `"dec"|"jan"|"mar"|None`, and `bench_key` has `choices=("dec","jan","mar")`. Fix `_leg_meeting` to return the raw `YYMMM` token for unmapped `KXFEDDECISION` tickers so this branch actually guards them.
- **Duplicated benchmark dict construction (`_pending_benchmark` lines 422–434 vs `benchmark_at` lines 466–479)**: Both build the same 14-key dict literal. Start `benchmark_at` with `bench = _pending_benchmark(at_et, front, fresh_note)` and `bench.update(...)` on valid fetch (~15 lines saved).
- **Single-use `_range_of` helper (lines 560–564)**: Inline into `_range_changed` in 3 lines (`pre_r, r = (pre_bench or {}).get("current_range"), (bench or {}).get("current_range"); return pre_r is not None and r is not None and list(pre_r) != list(r)`).
- **Mid-file `import re as _re` (line 546)**: Move `import re` to top-level imports.
- **One-off Nov-10 archive replay (`dry_run`, `OUT_DRYRUN`, `DRY_RUN_LEG`, `_base_row(..., dry_run)` — lines 200, 219–223, 650, 773–815)**: ~55 lines + a second output file + a permanent `"dry_run"` key on every production row just to replay one historical print whose math is already pinned in `selftest()`. Delete or move to a one-off check in `selftest()`.
- **Duplicate assertion in `selftest()` (lines 901–906)**: Calls `_freshness(bars_fresh, {}, at, datetime(2026, 11, 10, 8, 50, tzinfo=ET))[0] is True` twice identically back-to-back; delete one.
- **Triplicated prose (~330 comment/docstring lines in an ~1,130-line file)**: The modal-flip derivation, the 0.27 vs 0.40 archive note, and the freshness rules are each written out three separate times (module docstring, function docstrings, and `selftest` comments). Keep each explanation in one place.

---

### 3. Cannot judge from the diff alone

- **`fedwatch_fallback.py` (`fb.intraday_probs` and `fb._last_bar_at`)**:
  1. `selftest` line 809 pins that `fb._last_bar_at` returns `None` when a contract's newest bar is `>30 min` old. Once the Dec 9 FOMC decision passes (`fomc-dec` `t120m` at 16:00 ET, `cpi-nov` Dec 10, `ppi-nov` Dec 11 — and even quiet pre-08:30 Globex once Dec is ~95%+ priced), `ZQZ26` (`DEC 26`) routinely goes `>30 min` without a trade, yet `_incremental_bps["jan"]` (line 340) requires `exp["dec"] is not None` even when `front == "jan"`. Need `fedwatch_fallback.py` to see whether `intraday_probs` raises or drops `dec` when `DEC 26` has no trade in the prior 30 minutes (either of which deadlocks `jan` scoring on Dec 9–11).
  2. Which ZQ contract months `fb.intraday_probs` includes in the strip and in `bar_ts` / `feed_head_ts` (specifically `NOV 26`, `FEB 27`, `APR 27`), and whether `effr` / `current_range` are fetched live at `--refresh` wall-clock time or anchored to `at_et`.
  3. Whether `fb.intraday_probs` sets HTTP timeouts on Yahoo/FRED requests.
- **`hypothesis_reads.book` and `live_trade.client`**: Cannot verify from this diff that `book(c, t)` returns `(yes_bid_c, yes_ask_c)` in cents `[0, 100]` (matching `MAX_SPREAD_C = 30`) rather than dollars `[0.0, 1.0]`, or that `client()` enforces per-request timeouts small enough not to blow past `_check_late` on a single slow retry.

VERDICT: BLOCKER

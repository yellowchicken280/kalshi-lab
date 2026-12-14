#!/usr/bin/env python3
"""print_time_read.py — the print-time read protocol (revamp §4E item 14).

Ungates H-096 (and the whole print-response family: H-070/H-071/H-082/H-090/
H-098): it captures orderbook-verified Kalshi leg quotes at T+2m and T+120m
after a Tier-1 release, plus the ZQ benchmark move over the same window,
and appends one row per (release, window) to
scanner/results/print_time_reads.jsonl (OUT is resolved from this
file's directory, like every scanner script's results/ output).

Why this exists
---------------
H-096's archive gate is UNSCOREABLE in its specified form: no intraday ZQ
was held and no T+2m/T+120m Jan quotes were held (the Nov 10 read is T+6m,
the next Jan read is Nov 13). The weakened gate (close-to-close ZQ vs a
T+6m Kalshi read) scored the lag as real (pass-through 0.27) but cannot
score the forward prints. This script is the harness the forward leg was
gated on: run it at each window time (pre-print, T+2m, T+120m) and the
panel becomes scoreable the same day.

The benchmark, and its honest limits
-------------------------------------
Intraday ZQ IS available from Yahoo's 5m bars for the ZQ strip (ZQZ26.CBT
etc. — the 2-digit-year form; the 1-digit form 404s since ~2026-11-19, see
fedwatch_fallback.py). intraday_probs() runs the same cme_fedwatch calc on
the last 5m-bar close per contract, so the benchmark is a genuine
same-window read, not a close proxy. Its limits, labeled on every row:

* 5m granularity + bar-end close: the "T+2m" benchmark is the 5m bar
  STARTING at the release minute (the 08:30 bar for an 08:30 print), and
  its close is the last trade in [08:30, 08:35) — effectively the ~T+5m
  price, not a T+2m tick. The bar timestamps are recorded (bar_ts), so
  the reader can see exactly which bars the snapshot rests on.
* Last-trade prices, not settlements: an intraday bar is the market's
  current expectation of the month's average rate, measured mid-session.
  Same object as the settlement-implied average, but not a settlement.
* Yahoo serves CME futures on a delay (exchange delay ~10 min, and the
  overnight Globex bars backfill hours later — verified Nov 20 22:52 ET:
  the latest quote timestamp was 16:59:58 ET, a ~6h lag overnight; the
  5m BAR timestamps themselves are 5m floors, see _freshness). So a
  live read at the window time CANNOT yet see that window's bars. The
  benchmark for the window is therefore recorded PENDING (kind
  "zq_intraday_pending") whenever the feed has not caught up to the
  window — never a stale bar relabeled fresh — and filled in later with
  --refresh, once Yahoo serves the bars. The Kalshi legs are still
  captured at the window time (legs first — they are the time-critical
  read); legs and benchmark arrive on different clocks, and each row
  records both (legs_read_ts + bar_ts).
* Freshness is PER CONTRACT, anchored to the WINDOW's bar, not the
  feed's newest bar: each ZQ contract is fetched separately and can lag
  independently, so one fast contract reaching the bar floor must not
  mark the whole strip fresh while another contract's price is still
  pre-print. A benchmark is fresh when EVERY contract the incremental
  needs (ACTIVE_MONTHS — the contracts whose price moves a terminal
  expectation, verified by perturbation: JAN/FEB/APR/MAY 27 (plus NOV 26,
  the anchor, in ALL_MONTHS); DEC 26 and MAR 27 are inert and not
  required) is current for the window — its
  last bar is at or after the bar's floor (the 5m floor of the window
  time minus one second, so a window on an exact 5m boundary takes the
  bar CLOSING by the window, not the bar starting at it) or its own
  feed head is at or after the floor (a quiet window: no trades in the
  window's bar, feed caught up, last trade stands) — AND the floor bar
  is CLOSED for that contract (its own head has served a bar past the
  floor, or 30 min have passed: BAR_COMPLETE_MIN alone has zero buffer
  for Yahoo ingestion jitter, so a --refresh run mid-bar must not lock
  in a partial bar; a missing head proves nothing and does not clear
  the bar). Freshness judges only the FEED (is the strip caught up to
  the window?) — NOT whether each contract traded after the release.
  A contract whose head has not advanced QUIET_MIN past the floor is
  treated as genuinely quiet: the last trade stands, named in
  quiet_legs — without the escape a contract that never trades in a
  window's bar would keep its benchmark pending forever, since a later
  trade cannot enter a benchmark capped at the window time.
  Post-print staleness is a SEPARATE, per-meeting judgment made in
  passthroughs via stale_legs: a contract whose last bar predates the
  release blocks only the meetings whose incremental needs it
  (REQUIRED_CONTRACTS: JAN/FEB 27 for dec and jan, plus APR/MAY 27
  for mar) — a quiet APR 27 must not wedge the whole window and every
  other meeting's legs in pending forever. Settled and inert contracts
  are never stale, and neither is NOV 26: it is the anchor pinning
  Dec's start rate, and its implied average is the current EFFR
  (November has no FOMC meeting), so a print cannot change its price
  and a pre-print bar carries the same price as a post-print one.
  A SETTLED contract (NOV 26 after Nov 30, DEC 26 after Dec 9) is
  always current: its price is frozen/decided and it cannot trade a
  fresh bar — demanding one would break every December release. It is
  also exempt from the missing-bar check: Yahoo stops serving an
  expired symbol's bars once it is delisted, and the fallback carries
  its frozen settlement instead.

* A PENDING benchmark carries NO derived numbers (hike_pct /
  expected_rate / incremental all None) — nothing computed from stale
  bars leaks into a finalized row. A pending benchmark from a FETCHED
  strip carries the raw strip (distributions + bar_ts); a pending
  benchmark from a live read that short-circuited before fetching
  (the window's bar is still in progress) carries no strip at all
  (meetings {}, bar_ts {}) — a later --refresh fills it.
  A pending benchmark is NOT final: --refresh re-fetches it, and a row
  only becomes zq_intraday_5m when every needed contract is current
  (or quiet-escaped) — a finalized row is never silently re-opened.
  There is NO daily-close fallback in this protocol: a close is a
  pre-print number, so it can never benchmark a post-print window. A
  missing benchmark stays pending until --refresh fills it.

Each leg is scored against its OWN meeting's incremental (a Fed leg's
meeting is read from its ticker: KXFEDDECISION-27JAN-H25 -> jan;
non-Fed legs fall back to --benchmark-leg). A row's `passthrough`
entries name the meeting each leg was scored on, and
`passthrough_note` names every leg that was skipped and why. The dec
incremental is NOT invariant to the target range, so a dec leg is not
scored when current_range changed mid-release (jan/mar are
range-invariant and score through a range change).

What the benchmark move IS (and the break from the archive gate)
---------------------------------------------------------------
The pass-through denominator is the change in the EXPECTED INCREMENTAL
step at the benchmark meeting, in pp of hike probability:

    incremental_bps[m] = (E[R_m] - E[R_prior]) * 100
    d_benchmark_pp     = (incremental_post - incremental_pre) / 25 * 100

where E[R] is the bucket-mid expectation of a meeting's terminal
distribution and the prior meeting for Jan is Dec, for Mar is Jan, and
for the front meeting (Dec before Dec 9) is the current target range.
This is the H-096 archive gate's own construction ("expected Jan rate
+16.1bp, incremental Jan +14.1bp = +56.4pp of Jan-hike prob"), and it is
the right one: the cumulative tail P(R_Jan >= Dec modal + 25bp) moves
whenever the BASE meeting moves, even if the meeting's own step does
not — on Nov 10 the cumulative Mar tail reads 69.0 -> 79.5 (+10.5pp)
with the pre-print threshold held fixed, but 69.0 -> 32.6 (-36.4pp)
when the threshold is recomputed from the T+2m strip's flipped Jan
modal, while the expected Mar step did not move at all
(13.29 -> 13.30bp). Scoring a Mar leg against the cumulative tail
fabricates a benchmark move where none occurred. The incremental is
also modal-free (no threshold to go stale when the modal flips
mid-window). The jan/mar incrementals are, verified against a
fabricated Dec-10 strip, invariant to the post-Dec-9 target range
(6.19bp vs 6.21bp whether FRED's range is stale or updated); the dec
incremental is NOT (25bp / 100pp if the range updates mid-release),
so dec legs are blocked when the range changes (see above). The RANGE
itself is point-in-time: a window before the Dec 9 14:00 ET decision
uses the range in effect the day before it (range_date), not whatever
FRED attributes to Dec 9 when a later --refresh re-fetches it — FRED
dates the new range to the decision date, so a Dec-10 refresh of the
13:59 pre row would otherwise compute it against the post-decision
range and the range-change check would miss the change. EFFR is
NOT an input to the incrementals at all: cme_fedwatch.calculate takes
only settlements + the target range — the 09:00 ET EFFR publication
cannot move E[R_dec] or any incremental. EFFR enters solely through
the estimated-range fallback (when FRED's range series is down, the
range is derived from EFFR); that path changes the RANGE, which the
dec block already covers, and jan/mar are range-invariant through it.

ONE BREAK FROM THE ARCHIVE, stated plainly: the archive's 14.1bp was
computed with a single-bucket approximation for the Dec leg
(Delta P(Dec hike) x 25bp = 8.0pp x 0.25), which ignores the Dec
distribution's +50bp tail. The EXACT construction gives 9.76bp
(39.0pp) on the same Nov 9 -> Nov 10 close-to-close, so the exact
pass-through on the archive print is 0.40, not the archive's 0.27.
The archive's 0.27 stands as recorded; forward prints are scored on
the exact construction and are comparable to EACH OTHER, not to 0.27.
The binary-step conversion (bp / 25bp = pp) assumes the meeting step
is 0 or +25bp; the full distributions are in the row for anyone who
wants a different conversion. Expectations are normalized by the
bucket sum (a 0.1% rounding total is ~0.4bp of phantom move); rows
whose buckets sum more than 1.0pp from 100% carry no derived numbers.
H25 TAIL GUARD: the conversion breaks when the mean step crosses
+25bp (mass shifting into the +50bp tail) or 0bp (toward a cut) — the
expected step then rises while P(step = +25bp) falls, so the
incremental no longer represents the binary's payoff. The guard
compares the step model's P(step = +25bp) (a tent function of the
mean step, _step_h25_prob) against the incremental move and blocks a
Fed H25 leg when they disagree in SIGN (or the binary did not move at
all) or by more than the larger of 1.0pp and 25% of the move — a flat
5pp bar is too loose for small moves (above +25bp the tent has slope
-1, so a +0.58bp move gives d_h25 = -d_pp and would pass a wrong-sign
ratio). A non-Fed leg scores through the guard. On Nov 10 it blocks
the Dec leg (exact -8.8pp vs incremental +14.2pp) and passes Jan
(+13.7pp vs +13.8pp). Inside [0, +25bp] the two agree exactly by
construction, so the guard only bites in the tail/cut regime.

The hike_pct LEVELS (gap tracking, not the pass-through denominator)
are the family's modal-conditioned cumulative tails: the front meeting
(dec pre-Dec-9) is the single bucket above the current range; a later
meeting is P(terminal >= prior modal + 25bp). Post-Dec-9, jan is
scored the later-meeting way too (prior = the Dec terminal's modal):
the single-bucket read would return P(Jan HOLD) as the "hike" % once
Dec has hiked, so hike_pct is SHIFT-INVARIANT to FRED's range. The
expected_rate LEVELS are still RANGE-FRAGILE post-Dec-9: cme_fedwatch
still models Dec 9 as a live meeting, so the Jan/Mar expected rates
shift 25bp with whichever target range FRED is serving. The row
records current_range, target_source, and range_suspect (EFFR outside
the stated range — EFFR normally sits inside it) so the reader can
judge the levels; the pass-through ratio is unaffected (see above).

Front meeting: one front per RELEASE, taken from the pre-print time.
Before the Dec 9 14:00 ET decision the front is Dec; from Dec 9 the
front is Jan. The front does NOT flip mid-release: fomc-dec scores
its t2m/t120m windows under the pre-decision front. The Dec meeting's
derived numbers are None once the front is Jan (the meeting is
decided; there is no Dec hike probability to report). MEETING/MEETING2/
MEETING3 in fedwatch_fallback.py are STATIC dates and do not roll.

Kalshi legs are orderbook-verified ONLY (hypothesis_reads.book: best YES
bid = max yes_dollars, best YES ask = 100 - max no_dollars, all in
cents). Market-object BBOs are stubs on many BTC legs and are never
used. A book wider than MAX_SPREAD_C (30c) is dust, not a quote — its
mid is recorded None (the spread is kept, so the reader can see it).
A fetch that succeeds on an empty book is a real one-sided observation
(mid None); a failed fetch records fetched_ok False. The window is not
written when NO leg fetched OK, or when a LIVE Fed leg failed (its
failure is transient — refusing keeps the window retryable instead of
locking it with a partial leg set). A failed decided-Fed leg (dec once
the front is jan) or a failed non-Fed/unsupported leg is tolerable:
the row is written with it marked fetched_ok False and it scores
nothing. One row per (release, window): --hypothesis is a label on the
row, not part of its key — one live read at T+2m serves every
hypothesis in the family (H-070..H-098 share the panel).

Timing guards: a window is read at/after its time (the script refuses
to read early unless --force, and labels forced-early reads). A PRE
read must COMPLETE before the release moment — a late pre would write
post-print quotes as the baseline. A t2m read must complete within 5
min of its window, a t120m read within 30 min; later than that the
book is a different window and the read is refused, not relabeled.

Usage (run at/after the window time):
  python print_time_read.py --release payrolls-nov --window pre \
      --legs KXFEDDECISION-26DEC-H25 KXFEDDECISION-27JAN-H25 \
             KXFEDDECISION-27MAR-H25 --benchmark-leg jan
  # fomc-dec: the 26DEC leg settles at the 14:00 announcement, so the
  # t2m/t120m reads use 27JAN/27MAR only — a failed 26DEC fetch no
  # longer aborts the capture (v10 MINOR 2), but there is no Dec leg
  # left to read after the decision anyway.
  python print_time_read.py --release payrolls-nov --window t2m --legs ...   # T+2m
  python print_time_read.py --release payrolls-nov --window t120m --legs ... # T+120m
  python print_time_read.py --refresh payrolls-nov   # fill pending benchmarks, pre -> t120m
  python print_time_read.py --schedule payrolls-nov   # print read times
  python print_time_read.py --dry-run                 # replay Nov 10 CPI
  python print_time_read.py --selftest                # no-network checks

Release times are ET (BLS 08:30 ET; FOMC decision/minutes 14:00 ET).
Core PCE Oct (Nov 25) is 08:30 ET per BEA's published schedule
(verified Nov 21 — BEA moved PCE to 08:30 alongside GDP in Feb 2026;
the 10:00 precedent was Jan 2026).
Read-only: no orders placed. The Kalshi client is prod (live_trade.client)
because the demo book is empty on thin legs — same rule as every other
hypothesis read. The live_trade / hypothesis_reads imports are lazy
(inside do_read) so --selftest / --schedule / --dry-run work with no
Kalshi keys present.
"""
import argparse
import copy
import fcntl
import json
import math
import os
import re
import sys
from contextlib import contextmanager
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fedwatch_fallback as fb  # noqa: E402
import zq_strip_post_dec9 as zq9  # noqa: E402

BASE = Path(__file__).resolve().parent
OUT = BASE / "results" / "print_time_reads.jsonl"
OUT_DRYRUN = BASE / "results" / "print_time_reads_dryrun.jsonl"

ET = ZoneInfo("America/New_York")
PT = ZoneInfo("America/Los_Angeles")
# The Dec 9 FOMC decision (14:00 ET) is the front-meeting boundary.
DECISION_ET = datetime(2026, 12, 9, 14, 0, tzinfo=ET)
# The post-Dec-9 ZQ strip goes live at midnight ET Dec 10, 2026
# (SPR-004 workstream c): windows whose read instant (at_et - 1s)
# is at/after this instant read their benchmark from
# zq_strip_post_dec9.intraday_probs, not the fedwatch_fallback
# strip (which sunsets at the Dec 9 decision). A window exactly on
# the boundary reads the old strip (probe_et is one second before
# midnight) and stays pending — the Dec 9 gap by design.
POST_DEC9_ET = datetime(2026, 12, 10, 0, 0, tzinfo=ET)
# A bar is complete only this long after its start (5-min bar + ~10-min
# Yahoo/CME delay); a refresh before that sees a partial bar.
BAR_COMPLETE_MIN = 15
# A book wider than this is dust, not a quote: its mid is None.
MAX_SPREAD_C = 30
# A benchmark move smaller than this (bp) is rounding noise, not a
# move: scoring a ratio on it divides by ~zero and flips sign on noise.
MIN_BENCH_BPS = 0.5
# A contract whose feed head has not advanced this long past its
# window's bar floor is treated as genuinely quiet (no trades), not
# lagging: the last trade stands, named in quiet_legs. Without the
# escape a contract that never trades in a window's bar would keep its
# benchmark pending forever (a later trade cannot enter a benchmark
# capped at the window time).
QUIET_MIN = 120
# Max age, in minutes, of a required contract's last bar relative to
# the window's bar floor for its meeting to score (v8 BLOCKER 3).
# The incrementals are leveraged calendar spreads — jan is ~(31/27)x
# the JAN-FEB spread, mar ~(31/14)x the FEB-MAR spread — so a fresh
# JAN price against a hours-old FEB price fabricates a large,
# wrong-sign move. Grounded empirically 2026-11-21: on Nov 10 and
# Nov 20 the strip's spread at both print windows (08:32, 10:30) was
# 0 min, and the slowest required contract (JAN 27) had a max US-hours
# inter-bar gap of 15 min — 30 min is 2x that, so a normal session
# never trips it, while a 110-min desynchronization is blocked. Quiet
# contracts are exempt (their staleness is declared in quiet_legs
# and caveated — but the exemption is ONLY from _freshness wedging the
# window, NOT from the skew bound: a quiet contract still blocks its
# meetings when its bar is too old for the window, v9 BLOCKER 1);
# NOV 26 is exempt (the print-insensitive anchor); settled and inert
# contracts are exempt (frozen / unused prices).
# _skew_block enforces TWO bounds (see its docstring): the SPREAD
# between required bars (SKEW_MAX_MIN) and the AGE of the oldest
# required bar before the window's floor (MAX_BAR_AGE_MIN). Spread
# catches asynchronous staleness; age catches UNIFORM staleness —
# all contracts in yesterday's 16:55 close bar (spread 0, age
# ~15h) is a coherent snapshot of the WRONG day, and a 10:30 t120m
# scored on 08:35 bars (spread 0, age 110 min) pairs a 10:30 Kalshi
# quote with an 08:35 ZQ strip (v14 BLOCKER 1). Grounded: spread was
# 0 min at both print windows on Nov 10/19/20 (110 min in the v9
# fabrication case); bar ages were 4-9 min at the pre window and the
# slowest required contract's max US-hours inter-bar gap was 15 min
# — so 30 min (spread) and 60 min (age) sit between normal and
# fabricated, with 60 min wide enough for a 35-min pre-holiday
# Globex lull (all bars 07:50 for an 08:25 floor).
SKEW_MAX_MIN = 30
MAX_BAR_AGE_MIN = 60
# A window read must complete within this many minutes of its window
# time (pre has no lag limit here — it must complete BEFORE the
# release moment, enforced separately in _check_late).
LATE_MIN = {"t2m": 5, "t120m": 30}

# (label, date, release time ET). BLS prints 08:30 ET; FOMC 14:00 ET.
RELEASES = {
    "cpi-oct": ("Oct CPI", date(2026, 11, 10), time(8, 30)),
    "fomc-minutes-nov": ("Nov FOMC minutes", date(2026, 11, 18), time(14, 0)),
    "core-pce-oct": ("Oct Core PCE", date(2026, 11, 25), time(8, 30)),
    "payrolls-nov": ("Nov Payrolls", date(2026, 12, 4), time(8, 30)),
    "fomc-dec": ("Dec FOMC decision", date(2026, 12, 9), time(14, 0)),
    "cpi-nov": ("Nov CPI", date(2026, 12, 10), time(8, 30)),
    "ppi-nov": ("Nov PPI", date(2026, 12, 15), time(8, 30)),  # date corrected Dec 14: BLS has Nov PPI Tue Dec 15, not Dec 11 (verified Dec 11)
    # NOTE (v-fallback BLOCKER, round 6): the ZQ strip SUNSETS at the
    # Dec 9 14:00 ET decision — fomc-dec t2m/t120m (post-decision) and
    # ALL cpi-nov / ppi-nov windows have no benchmark until the
    # post-Dec-9 strip (meetings Jan/Mar/Apr, DEC 26 anchor) is built.
    # DEC 26 is NOT a clean anchor like NOV 26 was: December straddles
    # the Dec 9 decision (9 pre-decision days + 22 post-decision days),
    # so 100 - P_DEC26 is offset ~7.26bp (9/31 x 25bp) from the
    # post-decision EFFR — the post-Dec-9 strip must back out the 9
    # pre-decision days (or pin the start rate from post-decision
    # EFFR) before using DEC 26 as the Jan start-rate anchor.
    # Those reads raise in fb.intraday_probs and stay pending (never
    # scored, never fabricated). Only the fomc-dec pre window (13:59,
    # pre-decision) and the Nov 25 / Dec 4 releases are scorable on
    # this strip.
}
# minutes after the release each window is read at
WINDOWS = {"pre": -1, "t2m": 2, "t120m": 120}
# Which ZQ meeting the benchmark leg maps to for the pass-through ratio.
BENCH_MEETING = {"dec": fb.MEETING, "jan": fb.MEETING2, "mar": fb.MEETING3}
PRIOR_MEETING = {"jan": "dec", "mar": "jan"}
# Contracts freshness is judged over, per contract (see _freshness).
# These are the contracts whose price moves at least one meeting's
# terminal expectation — verified 2026-11-21 by perturbing each
# settlement +/-50bp through cme_fedwatch.calculate (4-meeting set:
# Dec 9 + Jan 27 + Mar 17 + Apr 28): NOV 26 moves all four meetings
# (it pins Dec's start rate), FEB 27 moves all four (it pins Jan's
# end and Mar's start — the bootstrap chains backward, so the Feb
# anchor reaches even the Dec terminal), JAN 27 moves Dec and Mar as
# well as Jan, APR 27 + MAY 27 move Mar and Apr (the Apr 28 solve
# pins Mar's end rate — MAR 27 alone cannot). DEC 26 and MAR 27 move
# NOTHING (the Dec terminal is derived from the JAN 27 price, not the
# DEC 26 price; the Mar terminal from the APR 27 price, not MAR 27),
# so they are NOT required: demanding a fresh bar from either would
# block prints for a price nothing uses. bar_ts still records them
# for display.
# Contracts whose FRESHNESS is judged (a bar a full bar past the
# floor, or a quiet escape). NOV 26 is not one of them: it is the
# pinned anchor (November has no FOMC meeting), so its price never
# changes at a print and a bar of any age carries the same price —
# demanding freshness from it wedged Nov 25's pre window for 2h when
# it went untraded overnight (v10 MINOR 3). ALL_MONTHS adds it back
# for the missing check only: a NOV 26 bar absent entirely is still
# a data error (unless settled).
ACTIVE_MONTHS = ("JAN 27", "FEB 27", "APR 27", "MAY 27")
ALL_MONTHS = ("NOV 26",) + ACTIVE_MONTHS
# Contracts each meeting's incremental requires a post-print bar from
# (transitive closure through the bootstrap chain — same perturbation
# test). The dec incremental's prior is the target range (no
# contract); jan's prior is the Dec terminal, which is derived from
# NOV 26 + JAN 27 + FEB 27 (the Dec terminal comes from the JAN 27
# price, not DEC 26). NOV 26 is NOT in these sets: its price IS needed
# by the bootstrap, but its AGE is irrelevant — it is the pinned
# anchor (November has no FOMC meeting), so no freshness consumer
# needs a fresh NOV 26 bar (_stale_legs, _skew_block, and _freshness
# all exempt it). The sets are STATIC across fronts: once the
# front is jan the Dec leg reads None in _hike_pct, but the jan
# incremental still needs the Dec terminal's contracts.
REQUIRED_CONTRACTS = {"dec": {"JAN 27", "FEB 27"},
                      "jan": {"JAN 27", "FEB 27"},
                      "mar": {"JAN 27", "FEB 27", "APR 27", "MAY 27"}}

# Held Nov 10 CPI archive values (results/h96_jan_print_response.jsonl,
# day-1 row): the only Kalshi Jan levels held for the print. The T+6m read
# stands in for the T+2m leg in --dry-run and is labeled as a proxy, never
# presented as a T+2m quote.
DRY_RUN_LEG = {"ticker": "KXFEDDECISION-27JAN-H25",
               "pre_c": 20.0, "t6m_c": 35.5}


def release_dt(release_key):
    """Release moment as a tz-aware ET datetime."""
    _, d, t = RELEASES[release_key]
    return datetime.combine(d, t, tzinfo=ET)


def window_dt(release_key, window):
    """When a window is read: release ET + WINDOWS[window] minutes."""
    return release_dt(release_key) + timedelta(minutes=WINDOWS[window])


def release_front(release_key):
    """The release's front meeting, from its PRE-print time: Dec before
    the Dec 9 decision, Jan from Dec 9. One front per release — it does
    not flip mid-release (see module docstring)."""
    return "dec" if window_dt(release_key, "pre") < DECISION_ET else "jan"


def _parse_bucket(label):
    """(lower, upper) of a '4.25%-4.50%' bucket label, or None if
    unparseable. One strict parser: '4.25%' (no upper bound) returns
    None — the old split helpers validated inconsistently, one
    returning 4.25 for it while the other returned None."""
    try:
        lo_s, hi_s = label.split("-")
        return float(lo_s.rstrip("%")), float(hi_s.rstrip("%"))
    except (ValueError, AttributeError):
        return None


def _is_num(x):
    """A real number for arithmetic: int/float, not bool, finite.
    (bool is a subclass of int: isinstance(True, (int, float)) is
    True and math.isfinite(True) is True, so a bool must be excluded
    explicitly or it finalizes as 1.0%.)"""
    return (isinstance(x, (int, float)) and not isinstance(x, bool)
            and math.isfinite(x))


def _is_range(r):
    """A plausible target range: two finite numbers, 25bp wide (the
    FOMC's range width), within [0, 25]%. (The 25bp width implies
    upper > lower, so no separate ordering clause.)"""
    return (isinstance(r, (list, tuple)) and len(r) == 2
            and all(_is_num(x) for x in r)
            and abs(r[1] - r[0] - 0.25) < 1e-9
            and 0.0 <= r[0] and r[1] <= 25.0)


def _valid_probs(probs):
    """True when a distribution is usable: non-empty, buckets summing
    within 1.0pp of 100 (cme_fedwatch rounds to 0.1%, so 99.9/100.1
    are rounding, not corruption), and every label parseable.
    NaN-safe: 99.0 <= nan <= 101.0 is False, so a NaN bucket sum
    fails instead of slipping past an abs() check."""
    return (bool(probs)
            and 99.0 <= sum(probs.values()) <= 101.0
            and all(_parse_bucket(k) is not None for k in probs))


def _meeting_probs(computed, meeting_date):
    """Probability dict for one meeting out of a compute()/intraday dict."""
    m = next((x for x in computed.get("meetings", [])
              if x["date"] == meeting_date.isoformat()), None)
    return (m or {}).get("probabilities")


def _modal_lower(probs):
    """Lower bound of the modal bucket of a probability dict, or None.
    Deterministic on an exact tie (two buckets sharing the max
    probability): the LOWEST bucket wins — max() on dict order would
    make _hike_pct depend on insertion order. An unparseable label
    reads None, consistent with _hike_pct and _expected_rate.
    """
    if not _valid_probs(probs):
        return None
    parsed = {label: _parse_bucket(label)[0] for label in probs}
    return parsed[max(probs, key=lambda k: (probs[k], -parsed[k]))]


def _expected_rate(probs):
    """Bucket-mid expectation of a terminal distribution, in percent
    (e.g. 4.2066). Normalized by the buckets' own sum: cme_fedwatch
    rounds each bucket to 0.1%, so the sum routinely lands at 99.9 or
    100.1, and dividing by 100.0 would assign a 0.00% rate to the
    residual — a ~0.43bp phantom shift per meeting, larger than the
    0.5bp scoring floor. None when the distribution is empty or its
    sum is more than 1.0pp from 100 (corrupt data, not rounding)."""
    if not _valid_probs(probs):
        return None
    w = sum(probs.values())
    total = 0.0
    for label, p in probs.items():
        parsed = _parse_bucket(label)
        total += (parsed[0] + parsed[1]) / 2 * p
    return round(total / w, 4)


def _hike_pct(meeting_key, probs_by_meeting, current_range, front):
    """P(hike at this meeting), in percent — the family's modal-conditioned
    LEVEL (gap tracking, NOT the pass-through denominator):

    * the FRONT meeting (dec pre-Dec-9 ONLY): the single bucket
      one above the current range. Caveat: on a hot print mass can
      shift into the +50bp bucket, so the single bucket can FALL while
      the hike-side move rises — the full distribution is in the row,
      and 100 - hold is the "at least one hike" check. A 0% bucket
      reads as 0.0, not None.
    * a later meeting: P(terminal >= prior meeting's modal + 25bp)
      (Jan hike 75.2% = 70.4 + 4.8 on Nov 18). Post-Dec-9, jan is
      scored this way too (prior = the Dec terminal's modal), NOT by
      the single bucket above the current range: cme_fedwatch still
      models Dec 9 as a live meeting, so after a Dec hike the Jan
      HOLD bucket sits exactly one above the range — the single-bucket
      read returns P(Jan HOLD) as the "hike" % (v8 BLOCKER 1). The
      modal-conditioned read is shift-invariant: the Dec modal and the
      Jan distribution move together whether FRED's range is stale or
      updated, so the hike % is the same in both cases.

    The DECIDED meeting (dec once the front is jan) reads None — there
    is no Dec hike probability to report after the decision. A missing
    prior modal also reads None, never the single bucket (which would
    return the hold bucket as the hike %). Post-Dec-9 these levels are
    range-fragile (see module docstring); the pass-through ratio does
    not use them. A distribution whose buckets sum more than 1.0pp
    from 100% is corrupt and reads None, same rule as _expected_rate
    (a present-but-zero bucket still reads 0.0, not None).
    """
    probs = (probs_by_meeting or {}).get(meeting_key)
    if not _valid_probs(probs):
        return None
    if meeting_key == "dec" and front == "jan":
        return None
    # The single-bucket read applies ONLY when the front meeting is
    # dec (pre-Dec-9): its prior is the target range, and there is no
    # prior meeting distribution. Once the front is jan, jan's prior
    # is the Dec terminal — use the modal-conditioned branch below
    # (see the docstring: the single-bucket read returns P(HOLD)).
    if meeting_key == front and front == "dec":
        if current_range is None:
            return None
        _lo, hi = current_range
        return round(probs.get(f"{hi:.2f}%-{hi + 0.25:.2f}%", 0.0), 1)
    prior = PRIOR_MEETING[meeting_key]
    prior_probs = (probs_by_meeting or {}).get(prior)
    # No separate _valid_probs check here: _modal_lower validates the
    # prior itself and returns None on an invalid one (v13 P3).
    prior_modal = _modal_lower(prior_probs)
    if prior_modal is None:
        return None
    thresh = round(prior_modal + 0.25, 2)
    total = 0.0
    for label, p in probs.items():
        if _parse_bucket(label)[0] >= thresh - 1e-9:
            total += p
    return round(total, 1)


def _incremental_bps(probs_by_meeting, current_range, front):
    """Expected incremental step at each meeting, in bp:
    (E[R_m] - E[R_prior]) * 100, where the prior meeting for Jan is Dec,
    for Mar is Jan, and for the front meeting (Dec, pre-Dec-9) is the
    current target range. The decided meeting (dec once the front is
    jan) reads None. This is the pass-through benchmark: it is modal-free
    and, per the fabricated Dec-10 calc test, the JAN/MAR incrementals
    are invariant to whether FRED's post-Dec-9 range is stale or updated
    (6.19bp vs 6.21bp). The DEC incremental is NOT invariant (25bp if
    the range updates mid-release) — passthroughs blocks dec legs on a
    range change. EFFR is not an input here at all (see module
    docstring)."""
    exp = {k: _expected_rate(v) for k, v in (probs_by_meeting or {}).items()}
    out = {"dec": None, "jan": None, "mar": None}
    if front == "dec" and exp.get("dec") is not None \
            and current_range is not None:
        out["dec"] = round((exp["dec"] - sum(current_range) / 2) * 100, 2)
    if exp.get("jan") is not None and exp.get("dec") is not None:
        out["jan"] = round((exp["jan"] - exp["dec"]) * 100, 2)
    if exp.get("mar") is not None and exp.get("jan") is not None:
        out["mar"] = round((exp["mar"] - exp["jan"]) * 100, 2)
    return out


def _parse_bar_ts(ts):
    """Bar timestamp string -> tz-aware ET datetime (naive strings are
    read as ET — the fallback always writes aware ET, this is defense)."""
    dt = datetime.fromisoformat(ts)
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=ET)


def _bar_floor(at_et):
    """Start of the 5m bar the benchmark rests on: the 5m floor of
    (at_et - 1s). A window exactly on a bar boundary (t120m at 10:30)
    takes the [10:25, 10:30) bar — the bar that just closed — not the
    [10:30, 10:35) bar whose trades land after the Kalshi legs were
    read. An off-boundary window (t2m at 08:32) takes the bar in
    progress ([08:30, 08:35)), whose close is the last trade in
    [08:30, 08:35) — effectively the ~T+5m price, not a T+2m tick."""
    shifted = at_et - timedelta(seconds=1)
    return shifted.replace(minute=(shifted.minute // 5) * 5,
                           second=0, microsecond=0)


def _freshness(bar_ts, feed_head_ts, at_et, now_et, settled=()):
    """Is the strip's feed caught up to the window? Fresh when EVERY
    contract the incremental needs (ACTIVE_MONTHS) is current. This
    judges only the FEED (is the strip caught up to the window?) —
    NOT whether each contract traded after the release. Post-print
    staleness is a per-meeting judgment made in passthroughs via
    stale_legs: a quiet APR 27 must block only the Mar leg, not wedge
    the whole window (and every other meeting's legs) in pending
    forever — at_et is frozen, so no --refresh could ever create a
    post-release bar for a contract that never traded in the window.
    (a) a contract is current when its last bar at or before the
    window is at least the bar floor, OR its own feed head is at
    least the floor — the per-contract quiet-window rescue (Yahoo
    omits zero-trade bars; a contract that did not trade in the
    window's bar keeps its last trade, and bar_ts shows its age). A
    single fast contract reaching the floor must NOT mark the strip
    fresh while another contract's price is still pre-print: each
    contract is judged on its own head.
    (b) the window's bar is complete — wall-clock is at least
    BAR_COMPLETE_MIN past the bar floor (5-min bar + ~10-min delay),
    so a mid-bar refresh cannot lock in a partial bar — AND the
    floor bar must be CLOSED for each contract: the contract's own
    feed must have served a bar at least one FULL bar past the floor
    (head >= floor + 5min), or the FEED must have advanced (a
    required contract's head a full bar past the floor, proving Yahoo
    is alive) AND 30 min must have passed since the floor.
    Wall-clock alone never closes a bar (v11 BLOCKER 1): if Yahoo
    ingested only the first seconds of [floor, floor+5m) and stalled,
    floor+30 would otherwise lock in the partial bar. A missing head
    proves nothing either way, so it does not clear the bar.
    BAR_COMPLETE_MIN alone has zero buffer for Yahoo ingestion jitter
    (an 11-min lag would lock in a still-ingesting bar at floor+15).
    Any bar at or past the floor IS the floor bar (bar <= at_et - 1s
    < floor + 5min always holds), including a mid-bar trailing point
    Yahoo stamps at the fetch window's end — so the closed proof
    applies to every bar >= floor, not only bars exactly at it (v10
    BLOCKER 1). Yahoo's 5m bar timestamps are 5m floors in trading
    hours (verified 2026-11-21 on Nov 10/19/20: 1,844 bars, every
    intraday timestamp a floor — the only exception is a single
    trailing point at the fetch window's end, e.g. 23:59), so on real
    data the closed check rarely bites; it is defense against that
    trailing point ever landing mid-window.
    (c) the quiet escape: a contract whose head has not advanced
    QUIET_MIN past the floor is treated as genuinely quiet (no trades),
    not lagging — the last trade stands, named in quiet_legs. The
    escape fires ONLY when the FEED advanced past the window's bar: a
    REQUIRED contract's head must be at least one full bar past the
    floor (v11 BLOCKER 1 — a head merely at the floor, or an inert
    contract's head, proves nothing; a Yahoo feed lagging >QUIET_MIN
    would otherwise be mistaken for quiet contracts and the window
    would finalize on pre-print bars — and because do_refresh never
    re-fetches a finalized row, t2m would be bricked permanently,
    v8 BLOCKER 2). Whether a quiet contract's pre-print price may
    score a meeting is passthroughs' call (via stale_legs), not this
    function's.
    A SETTLED contract (in `settled`: its price is frozen/decided —
    NOV 26 after Nov 30, DEC 26 after Dec 9) is always current: it
    cannot trade a fresh bar, and demanding one would break every
    December release. A settled contract MISSING from bar_ts entirely
    is also not a data error: Yahoo stops serving an expired symbol's
    bars once it is delisted, and the fallback carries its frozen
    settlement instead — so settled contracts are exempt from the
    missing check too. (DEC 26 is not in ACTIVE_MONTHS at all — it is
    inert, its price moves no distribution — so the settled
    exemption only ever bites for NOV 26, and only in the missing
    check: NOV 26 is never judged in the loop below.)
    Returns (fresh, note, quiet_legs). A thin contract's older bar does
    not block freshness once it is current-or-quiet — the price is
    still the last trade.
    """
    if not bar_ts:
        return False, "no bars served", []
    try:
        parsed = {m: _parse_bar_ts(ts) for m, ts in bar_ts.items()
                  if ts is not None}
        heads = {m: _parse_bar_ts(ts) for m, ts in
                 (feed_head_ts or {}).items() if ts is not None}
    except (ValueError, TypeError):
        return False, "unparseable bar timestamps", []
    if not parsed:
        return False, "no bars served", []
    floor = _bar_floor(at_et)
    if now_et < floor + timedelta(minutes=BAR_COMPLETE_MIN):
        return False, ("the window's " + floor.strftime("%H:%M") +
                       " bar is still in progress (partial bar); re-run "
                       "--refresh once it closes"), []
    settled = set(settled or [])
    missing = [m for m in ALL_MONTHS
               if m not in parsed and m not in settled]
    if missing:
        return False, ("no bar served for " + ", ".join(missing) +
                       "; re-run --refresh once Yahoo serves it"), []
    lagging, quiet = [], []
    # Feed advancement must come from an ACTIVE contract (not an
    # inert/settled one — a DEC 26 head proves nothing about the
    # JAN/FEB/MAR feed) and must be a FULL bar past the floor (v11
    # BLOCKER 1): a head merely AT the floor, or a stalled feed whose
    # heads never advance, must not clear the bar-closed rule by
    # wall-clock alone, nor trigger the quiet escape. Without feed
    # advancement the window stays pending until Yahoo catches up —
    # finalizing on a stalled feed would lock a partial bar (or
    # quiet-escape stale bars) into zq_intraday_5m forever, since
    # do_refresh never re-fetches finalized rows.
    req_heads = [heads[m] for m in ACTIVE_MONTHS
                 if m not in settled and m in heads]
    feed_advanced = (bool(req_heads)
                     and max(req_heads) >= floor + timedelta(minutes=5))
    for m in ACTIVE_MONTHS:
        if m in settled:
            continue
        bar, head = parsed[m], heads.get(m)
        # The floor bar is CLOSED when the contract's own feed
        # served a bar a full bar past the floor, or when the FEED
        # advanced (some required contract's head is a full bar past
        # the floor, proving Yahoo is alive) AND 30 min have passed
        # since the floor. Wall-clock alone never closes a bar: if
        # Yahoo ingested only the first seconds of [floor, floor+5m)
        # and stalled, floor+30 would otherwise lock in the partial
        # bar (v11 BLOCKER 1).
        bar_closed = ((head is not None
                       and head >= floor + timedelta(minutes=5))
                      or (feed_advanced
                          and now_et >= floor + timedelta(minutes=30)))
        if bar >= floor:
            # Any bar at or past the floor IS the floor bar: bar <=
            # at_et - 1s < floor + 5min always holds, so a bar here
            # belongs to [floor, floor+5min) — including a mid-bar
            # trailing point Yahoo stamps at the fetch window's end
            # (v10 BLOCKER 1: "bar is never past the floor" was
            # false). It needs the closed proof; otherwise lagging.
            if not bar_closed:
                lagging.append(m)
            continue
        # bar < floor: no trade in the window's bar. Current only via
        # the head-rescue (the feed served a bar past the floor,
        # proving the floor bar closed with no trade) or the quiet
        # escape. Either way the last trade stands, so the contract is
        # recorded in quiet_legs and gets the passthrough caveat (v9
        # MINOR 6) — a leg scored on a bar up to SKEW_MAX_MIN before
        # the floor must say so.
        # QUIET_MIN (120) >= 30, so the quiet escape (feed
        # advanced + 120 min) already implies bar_closed (feed
        # advanced + 30 min) — one condition covers both paths
        # (v15 P2; verified equivalent by the selftest's quiet
        # fixtures).
        if ((head is not None and head >= floor and bar_closed)
                or (feed_advanced
                    and now_et >= floor + timedelta(minutes=QUIET_MIN))):
            quiet.append(m)
        else:
            lagging.append(m)
    if lagging:
        return False, ("the window's " + floor.strftime("%H:%M") +
                       " bar has not arrived for " + ", ".join(lagging) +
                       " (see bar_ts for their last bars); re-run "
                       "--refresh once Yahoo serves it"), []
    if quiet:
        return True, ("quiet window: no trades in the window's bar for " +
                      ", ".join(quiet) + "; last-trade prices (see "
                      "bar_ts)"), quiet
    return True, None, []


def _range_suspect(effr, current_range):
    """EFFR normally sits inside the target range; outside it, the
    range FRED is serving is suspect (stale after a decision, or a
    stress episode like Sep 2019 when EFFR printed above the ceiling).
    A tripwire for the post-Dec-9 hike_pct levels, not a block — the
    pass-through ratio does not use the range."""
    if (effr is None or current_range is None
            or (isinstance(effr, float) and math.isnan(effr))):
        return False
    lo, hi = current_range
    return effr < lo - 1e-9 or effr > hi + 1e-9


def _pending_benchmark(at_et, front, note):
    """A benchmark that carries no derived numbers: the raw strip is
    absent (fetch failed) or stale, so hike_pct / expected_rate /
    incremental are all None — nothing computed from stale bars leaks
    into a finalized row. benchmark_at starts from this dict and fills
    in the fetched strip, so the key set is defined once, here."""
    return {"kind": "zq_intraday_pending", "at_et": at_et.isoformat(),
            "current_range": None, "target_source": None,
            "range_suspect": False, "effr": None,
            "front_meeting": front, "meetings": {},
            "bar_ts": {}, "feed_head_ts": {}, "stale_legs": [],
            "quiet_legs": [], "settled_legs": [], "inert_legs": [],
            "hike_pct": None, "expected_rate_pct": None,
            "incremental_bps": None, "note": note}


def _stale_legs(bar_ts, min_bar_et, settled, inert):
    """Contracts whose last bar predates the release (no post-print
    price). Settled and inert contracts are never stale. NOV 26 is
    never stale either: it is the anchor pinning Dec's start rate,
    and its implied average is the current EFFR — November has no
    FOMC meeting, so a print cannot change it. A pre-print NOV 26
    bar carries the same price as a post-print bar (up to
    microstructure noise), so its staleness corrupts no incremental
    and must not block any meeting's score.
    """
    if min_bar_et is None:
        return []
    # Only ACTIVE_MONTHS are judged: NOV 26 is the print-insensitive
    # anchor (see _freshness) and DEC 26/MAR 27 are inert — their
    # staleness corrupts no incremental.
    return sorted(
        m for m in ACTIVE_MONTHS
        if m not in settled and m not in inert
        and (bar_ts or {}).get(m) is not None
        and _parse_bar_ts(bar_ts[m]) < min_bar_et)


def _bench_at(release, window, legs_read_dt=None):
    """The moment the ZQ benchmark is read at. Post-print windows use
    the time the Kalshi legs were actually read (legs_read_dt) when
    known: a t120m read permitted up to 30 min late (LATE_MIN) would
    otherwise pair 10:58 Kalshi quotes with a ZQ strip capped at
    10:29:59 — up to a 30-minute clock mismatch, the same defect
    passthroughs refuses `early` rows for (v14 MINOR 2). Pre windows
    anchor to window_dt: the read completes before the release, so
    the legs-read time and the window time share the same 5m bar
    floor. A missing/unparseable legs-read time falls back to
    window_dt. A Yahoo 5m bar stamped B closes at B+5m, so the
    anchor is the last CLOSED bar once one has closed (v15 BLOCKER
    1): returning the raw legs-read time (e.g. 10:30:02) would let
    at_et-1s select the bar in progress ([10:30, 10:35)), whose
    final close reflects ZQ trades up to ~5 min AFTER the Kalshi
    quotes — look-ahead. Once floor_5m(legs_read_dt) is at least one
    bar past the release, return that floor (at_et-1s then selects
    [floor-5m, floor)); before that (t2m in [T+2m, T+5m)) no
    post-print bar has closed, so the raw read time stands and the
    in-progress post-print bar is the design. Tradeoff, stated
    plainly: the t2m benchmark is the CLOSED [T, T+5m) bar's final
    close once do_refresh fills it (bar still in progress at read
    time, plus Yahoo's ~10m feed delay) — reflecting ZQ trades up to
    ~3 min AFTER the T+2m Kalshi quote, not the last trade as of T+2m.
    The alternative (the pre-print bar) would show zero move, so the
    ~3-min look-ahead is the accepted design, not zero look-ahead."""
    if window in ("t2m", "t120m") and legs_read_dt is not None:
        # .astimezone(ET) silently treats naive datetimes as
        # host-local time: fail fast instead (a naive input is a
        # programming error — the callers pass aware datetimes).
        if legs_read_dt.utcoffset() is None:
            raise ValueError("naive legs_read_dt passed to _bench_at")
        # Normalize to ET (a UTC-aware input must not leak a UTC
        # datetime into the benchmark's at_et / .isoformat() keys).
        legs_read_dt = legs_read_dt.astimezone(ET)
        wdt = window_dt(release, window)
        # A read that started BEFORE the window opened (a forced
        # early/connectivity check, possibly pre-release) anchors to
        # the window time, not the read time: a pre-release benchmark
        # moment is incoherent on a post-print row (its strip predates
        # the release the row is about), and passthroughs blocks
        # early rows from scoring anyway — so the window-anchored
        # benchmark is the coherent measurement (v16-delta BLOCKER 1).
        if legs_read_dt < wdt:
            return wdt
        floor = legs_read_dt.replace(
            minute=(legs_read_dt.minute // 5) * 5, second=0,
            microsecond=0)
        if floor >= release_dt(release) + timedelta(minutes=5):
            return floor
        return legs_read_dt
    return window_dt(release, window)


def _legs_read_dt(row):
    """A row's legs-read time as an ET datetime, or None (missing /
    unparseable -> the benchmark anchors to the nominal window time).
    legs_read_ts is stored as UTC ISO; convert to ET. A NAIVE string
    returns None: fromisoformat would silently treat it as host-local
    time and astimezone would shift it (a UTC machine would move
    14:06 to 09:06 ET, v16-delta MINOR 2)."""
    try:
        dt = datetime.fromisoformat((row or {}).get("legs_read_ts") or "")
    except (ValueError, TypeError):
        return None
    if dt.tzinfo is None:
        return None
    return dt.astimezone(ET)


def benchmark_at(at_et, front, min_bar_et=None, now_et=None):
    """ZQ benchmark for one moment. Always returns a benchmark dict.

    `front` is the RELEASE's front meeting (see release_front), not the
    window's. `min_bar_et` (post-print windows): contracts whose last
    bar predates it are listed in stale_legs — passthroughs blocks the
    meetings whose incremental needs them (see _stale_legs and
    passthroughs); staleness never blocks the benchmark itself, so a
    quiet contract wedges only its own meetings, never the window.
    The strip is read at at_et minus one second, so a window exactly on
    a bar boundary takes the bar that CLOSES by the window, not the bar
    starting at it. Any failure after the fetch — unparseable bars, a
    missing range, a corrupt distribution — degrades to pending, never
    raises into do_read.
    A PENDING benchmark carries NO derived numbers (hike_pct /
    expected_rate / incremental all None). A pending benchmark from a
    FETCHED strip carries the raw strip (distributions + bar_ts); a
    pending benchmark from a live read that short-circuited before
    fetching carries no strip (meetings {}, bar_ts {}). current_range
    is stored as a list (JSON round-trips
    tuples to lists; comparing the two forms is always True).
    """
    now_et = now_et or datetime.now(ET)
    # Point-in-time range: a window on the decision DATE before the
    # Dec 9 14:00 ET decision must use the range in effect the day
    # before it, not whatever FRED attributes to Dec 9 when a later
    # --refresh re-fetches it (FRED dates the new range to the decision
    # date, so a Dec-10 refresh of the 13:59 pre row would otherwise
    # compute it against the post-decision range and _range_changed
    # would miss the change). Scoped to the decision date only: any
    # earlier release (Nov 10/18/25) uses its own date's range — a
    # blanket one-day shift would be wrong if a release fell the day
    # after a rate change.
    range_date = ((at_et.date() - timedelta(days=1))
                  if (at_et.date() == DECISION_ET.date()
                      and at_et < DECISION_ET) else at_et.date())
    # Short-circuit (v12 P1): while now is still within
    # BAR_COMPLETE_MIN of the window's bar floor, _freshness's
    # bar-complete gate returns pending no matter what the strip
    # says — so fetching 6 Yahoo charts + FRED during a live
    # capture is futile, and a Yahoo/FRED failure then would only
    # add failure surface to the time-critical read. Return pending
    # directly; --refresh fills it once the bar closes. (A refresh
    # long after the window never hits this: now >> floor + 15min.)
    if now_et < _bar_floor(at_et) + timedelta(minutes=BAR_COMPLETE_MIN):
        return _pending_benchmark(
            at_et, front,
            "the window's " + _bar_floor(at_et).strftime("%H:%M") +
            " bar is still in progress (partial bar); re-run "
            "--refresh once it closes")
    # One try for fetch + parse + assembly (v13 P2): any failure
    # anywhere — a Yahoo/FRED fetch failure, an unparseable strip, a
    # NaN/Inf in the distributions or the range (v11 BLOCKER 2), a
    # raise in _range_suspect / _incremental_bps / _hike_pct /
    # _expected_rate on a malformed strip (v12 MINOR 1) — degrades to
    # pending, never raises into do_read after the live leg fetch.
    # The assembled bench is validated with allow_nan=False before it
    # is returned, so a NaN anywhere (probs and cur_range land in
    # bench["meetings"] / bench["current_range"]) is caught here.
    # Strip switch (SPR-004 workstream c, 2026-11-22): the
    # fedwatch_fallback strip sunsets at the Dec 9 14:00 ET decision
    # (fb.intraday_probs raises at/after it), so windows at/after
    # Dec 10 00:00 ET read the post-Dec-9 strip. Dec 9
    # post-decision windows stay pending by design (RELEASES note):
    # neither strip covers [Dec 9 14:00, Dec 10 00:00) — the old
    # strip raises, the new strip is not live yet. The switch keys
    # off the instant actually read (at_et - 1s), so a window
    # exactly on the boundary reads the strip serving that instant.
    probe_et = at_et - timedelta(seconds=1)
    on_new_strip = probe_et >= POST_DEC9_ET
    try:
        if on_new_strip:
            out = zq9.intraday_probs(probe_et,
                                     range_date=range_date)
        else:
            out = fb.intraday_probs(probe_et,
                                    range_date=range_date)
        probs = {k: _meeting_probs(out, v) for k, v in BENCH_MEETING.items()}
        bar_ts = out.get("bar_ts") or {}
        if not isinstance(bar_ts, dict) or not bar_ts:
            raise ValueError("intraday strip returned no bar timestamps")
        cur_range = list(out.get("current_range") or [])
        # Validate the range before anything unpacks it:
        # _range_suspect (below) and _incremental_bps both assume a
        # two-element 25bp range, and a malformed one would otherwise
        # raise inside bench.update and degrade to the generic
        # "strip unusable" note — or, with effr None, slip past
        # _range_suspect's early return and shift a midpoint
        # (sum([])/2 == 0.0 -> ~400bp instead of ~15bp).
        if not _is_range(cur_range):
            bench = _pending_benchmark(
                at_et, front,
                "current_range malformed (not a 25bp range): "
                + repr(cur_range)[:80])
            bench["strip"] = ("post_dec9" if on_new_strip
                              else "fedwatch_fallback")
            return bench
        settled = set(out.get("settled_legs") or [])
        if on_new_strip:
            # NOV 26 is settled after Nov 30 but is not one of the
            # new strip's contracts, so it is absent from bar_ts and
            # from settled_legs; without it _freshness wedges every
            # Dec-10+ window on "no bar served for NOV 26". It is a
            # settled contract in the world (frozen Nov 30), so it
            # belongs in the settled set here.
            settled = settled | {"NOV 26"}
        inert = set(out.get("inert_legs") or [])
        stale_legs = _stale_legs(bar_ts, min_bar_et, settled, inert)
        fresh, fresh_note, quiet_legs = _freshness(
            bar_ts, out.get("feed_head_ts"), at_et, now_et,
            settled=settled)
        bench = _pending_benchmark(at_et, front, fresh_note)
        # A NaN/Inf EFFR must never reach the JSONL log: json.dumps
        # writes it as a bare NaN literal, which is invalid JSON.
        # Sanitize here (isfinite, not isnan — ±Inf passes isnan);
        # _write_row/_rewrite_rows also pass allow_nan=False so any
        # other NaN fails loudly instead of corrupting the log
        # (v10 MINOR 4).
        effr = out.get("effr")
        if isinstance(effr, float) and not math.isfinite(effr):
            effr = None
        bench.update({"kind": ("zq_intraday_5m" if fresh
                               else "zq_intraday_pending"),
                      "strip": ("post_dec9" if on_new_strip
                                else "fedwatch_fallback"),
                      "current_range": cur_range,
                      "target_source": out.get("target_source"),
                      "range_suspect": _range_suspect(effr, cur_range),
                      "effr": effr,
                      "meetings": probs,
                      "bar_ts": bar_ts,
                      "feed_head_ts": out.get("feed_head_ts") or {},
                      "stale_legs": stale_legs,
                      "quiet_legs": quiet_legs,
                      "settled_legs": sorted(settled),
                      "inert_legs": sorted(inert)})
        if fresh:
            incr = _incremental_bps(probs, cur_range, front)
            if on_new_strip:
                # The new strip carries no Dec distribution (the Dec
                # terminal is realized: the post-decision range), so
                # _incremental_bps leaves the Jan incremental None.
                # Jan incremental is E[R_jan] - mid(post-decision
                # range); Mar is E[R_mar] - E[R_jan] as before.
                # (cur_range is validated up front, so its midpoint
                # is a real 25bp range midpoint here.)
                jan_exp = _expected_rate(probs.get("jan"))
                if jan_exp is not None:
                    incr["jan"] = round(
                        (jan_exp - sum(cur_range) / 2) * 100, 2)
            # A corrupt or incomplete distribution must not finalize
            # the benchmark: do_refresh skips zq_intraday_5m rows, so
            # finalizing here would freeze the incremental at None
            # permanently. The decided meeting (dec once the front is
            # jan) reads None by design and is not expected. Stay
            # pending; a later --refresh re-fetches the strip.
            expected = {"dec", "jan", "mar"} - (
                {"dec"} if front == "jan" else set())
            missing_incr = sorted(
                m for m in expected if incr.get(m) is None)
            if missing_incr:
                bench["kind"] = "zq_intraday_pending"
                bench["note"] = ("benchmark incomplete: no incremental "
                                 "for " + ", ".join(missing_incr) +
                                 "; re-run --refresh once Yahoo serves "
                                 "a clean strip")
            else:
                hike = None
                if on_new_strip:
                    # No Dec distribution to derive the
                    # modal-conditioned hikes from: use the strip's
                    # exact +25bp step probabilities (what Kalshi
                    # H25 settles on).
                    hike = {"dec": None,
                            "jan": out.get("jan27_hike"),
                            "mar": out.get("mar27_hike")}
                    # A malformed strip (valid meetings, missing step
                    # hikes) must not finalize: do_refresh skips
                    # finalized rows, so a None hike would freeze in.
                    # compute() always sets these keys, so this trips
                    # only on a malformed strip, never on live data.
                    # A hike is a probability in percent [0, 100]:
                    # _step_hike does not clamp, so a negative or
                    # >100 value (a negative bootstrap artifact, or
                    # a >100% probability from a corrupt strip) must
                    # not finalize. (A decimal-vs-percent mixup such
                    # as 0.574 for 57.4% is NOT caught by a bounds
                    # check — 0.574 is a valid percent; the percent
                    # unit is fixed by the strip's contract, and
                    # zq9's _step_hike returns a percent.)
                    bad = [k for k in ("jan", "mar")
                           if not _is_num(hike[k])
                           or not (0.0 <= hike[k] <= 100.0)]
                    if bad:
                        bench["kind"] = "zq_intraday_pending"
                        bench["note"] = (
                            "benchmark incomplete: no step hike for "
                            + ", ".join(bad) +
                            "; re-run --refresh once Yahoo serves "
                            "a clean strip")
                        hike = None
                else:
                    hike = {k: _hike_pct(k, probs, cur_range, front)
                            for k in probs}
                if hike is not None:
                    bench["hike_pct"] = hike
                    bench["expected_rate_pct"] = {
                        k: _expected_rate(v) for k, v in probs.items()}
                    bench["incremental_bps"] = incr
        json.dumps(bench, allow_nan=False)
    except Exception as e:  # noqa: BLE001 - pending, never fabricated
        bench = _pending_benchmark(
            at_et, front,
            "intraday ZQ strip unusable (" + str(e) +
            "); re-run --refresh once Yahoo serves the bars")
        bench["strip"] = ("post_dec9" if on_new_strip
                          else "fedwatch_fallback")
        return bench
    return bench


def _leg_quote(ticker, ts, yb, ya):
    """One leg's quote fields from an orderbook BBO (cents). A book
    wider than MAX_SPREAD_C is dust, not a quote: mid None, spread
    kept, flagged. A one-sided book (either side None) is also mid
    None — never a stub mid."""
    spread = (round(ya - yb, 2)
              if (yb is not None and ya is not None) else None)
    too_wide = spread is not None and spread > MAX_SPREAD_C
    crossed = (spread is not None and spread < 0)
    return {"ticker": ticker, "ts": ts,
            "bid_c": yb, "ask_c": ya,
            "mid_c": (round((yb + ya) / 2, 2)
                      if (yb is not None and ya is not None
                          and not too_wide and not crossed) else None),
            "spread_c": spread,
            "two_sided": yb is not None and ya is not None,
            "spread_too_wide": bool(too_wide),
            "crossed": bool(crossed),
            "source": "orderbook"}


def read_legs(c, tickers):
    """Orderbook-verified BBO per leg. Returns (legs, n_fetch_ok).

    fetched_ok tracks the FETCH (try/except), not the book: a fetch that
    succeeds on an empty book is a real one-sided observation (mid None),
    while a failed fetch records fetched_ok False. The caller writes the
    row when no LIVE Fed leg failed (see _failed_legs_fatal); it refuses
    when zero legs fetched OK or a live Fed leg failed, so a transient
    failure never locks the window with a partial leg set.
    """
    from hypothesis_reads import book  # noqa: E402 (lazy: no keys at import)
    out = []
    n_ok = 0
    for t in tickers:
        ok = True
        try:
            yb, ya = book(c, t)
            n_ok += 1
        except Exception as e:  # noqa: BLE001
            print(f"  !! {t}: orderbook fetch failed: {e}", file=sys.stderr)
            yb, ya = None, None
            ok = False
        # Each leg is stamped when ITS orderbook call returns, not once
        # for the loop: a slow leg must not borrow an earlier leg's
        # timestamp (the leg's read time is what the LATE_MIN check and
        # the row's legs_read_ts describe).
        ts = datetime.now(timezone.utc).isoformat()
        leg = _leg_quote(t, ts, yb, ya)
        leg["fetched_ok"] = ok
        out.append(leg)
    return out, n_ok


@contextmanager
def _locked(path):
    """Exclusive flock on a sidecar lock file, guarding the read-modify-
    write critical section (dedupe check + append; refresh reload +
    rewrite). The lock is separate from the data file so a concurrent
    do_read append cannot be lost to a concurrent do_refresh rewrite.
    The results directory is created here, before the lock file is
    opened — on a clean checkout the first live read must not crash
    after the orderbooks were already fetched.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    lock_path = path.with_name(path.name + ".lock")
    # "a", not "w": opening with "w" truncates the shared lockfile
    # before flock acquires the lock (v10 MINOR 5).
    with open(lock_path, "a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


def _write_row(path, row):
    """Append one JSONL row. Call under _locked(path). allow_nan=False:
    a NaN/Infinity must fail loudly here, never be written as a bare
    NaN literal into the log (v10 MINOR 4)."""
    with open(path, "a") as f:
        f.write(json.dumps(row, allow_nan=False) + "\n")


def _load_rows(path):
    if not path.exists():
        return []
    rows = []
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            print(f"  !! skipping unparseable line in {path.name}: "
                  f"{line[:80]}", file=sys.stderr)
    return rows


def _find_row(rows, release, window, skip_early=True):
    """Latest row for (release, window), or None. Rows are keyed by
    (release, window) only — one live read per window serves every
    hypothesis in the family; --hypothesis is a label, not a key.
    skip_early=True is the DEFAULT (v16-delta P3): a forced-early
    row must never shadow or stand in for an on-time row — an early
    --force connectivity check must not block the scheduled on-time
    read, and pass-throughs must score against the on-time pre
    baseline, not the early one. Callers that only ask "does ANY row
    exist" (do_refresh's targets check) pass skip_early=False
    explicitly."""
    for r in reversed(rows):
        if r.get("release") == release and r.get("window") == window:
            if skip_early and r.get("early"):
                continue
            return r
    return None


def _rewrite_rows(path, rows):
    """Whole-file rewrite (refresh path). Unique tmp name so two
    concurrent refreshes cannot share one; call under _locked."""
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    try:
        with open(tmp, "w") as f:
            for r in rows:
                f.write(json.dumps(r, allow_nan=False) + "\n")
        os.replace(tmp, path)
    except Exception:
        # A serialization error (e.g. a NaN slipping into a row)
        # must not leave a stale .tmp behind (v12 MINOR 4).
        tmp.unlink(missing_ok=True)
        raise



_FED_DECISION = re.compile(r"^KXFEDDECISION-(\d{2}[A-Z]{3})-([A-Z0-9]+)$")
_FED_RATE = re.compile(r"^KXFED-(\d{2}[A-Z]{3})-")
_SUPPORTED_FED = {("26DEC", "H25"): "dec", ("27JAN", "H25"): "jan",
                  ("27MAR", "H25"): "mar"}


def _normalize_legs(raw):
    """Normalize --legs: strip whitespace, uppercase, dedupe, keep
    order. Raises ValueError on an empty ticker (a bare "--legs ' '"
    or a doubled space must not silently become a fetch of '')."""
    out = list(dict.fromkeys(t.strip().upper() for t in raw))
    if not all(out):
        raise ValueError("--legs must not contain an empty ticker")
    return out


def _leg_meeting(ticker):
    """The ZQ meeting a Kalshi Fed leg pays on, or the raw token for an
    unsupported Fed leg, or None for a non-Fed leg. The input is
    stripped and uppercased here (the regexes are uppercase-only, so
    a lowercase Fed ticker would otherwise read as non-Fed and bypass
    the guard); main() also normalizes --legs, this is defense in
    depth. Each leg is scored
    against its OWN meeting's incremental — the family's tests are
    per-tenor (H-098 scores Mar vs Mar, H-096 Jan vs Jan), not all legs
    against one benchmark meeting. Only the three H25 decision legs the
    strip covers are supported (26DEC/27JAN/27MAR): the year is part of
    the match (a 27DEC leg is Dec 2027, not Dec 2026), and only the H25
    (+25bp hike) strike is scored on the +25bp denominator — an H0
    (hold) or C25 (cut) leg moves the OTHER way, and H26 (>25bp) needs
    a different denominator. Any other KXFED* leg returns its raw
    YYMMM[-STRIKE] token so passthroughs blocks it as unsupported
    instead of silently scoring it against the --benchmark-leg
    fallback (which is only for non-Fed legs, e.g. BTC)."""
    t = (ticker or "").strip().upper()
    m = _FED_DECISION.match(t)
    if m:
        return _SUPPORTED_FED.get((m.group(1), m.group(2)),
                                  f"{m.group(1)}-{m.group(2)}")
    m = _FED_RATE.match(t)
    if m:
        return f"{m.group(1)}-rate"
    # Any other KXFED* ticker (KXFEDCHAIR-*, KXFEDCUT-*, a strike with
    # "."/"-") returns the raw ticker as its unsupported token, so
    # passthroughs blocks it — returning None would treat it as a
    # non-Fed leg and let it score through the guard (v11 MINOR 3).
    if t.startswith("KXFED"):
        return t
    return None


def _failed_legs_fatal(failed, dec_decided):
    """True if any failed leg is a LIVE Fed leg. Its failure is
    transient, not expected — refusing the row keeps the window
    retryable instead of locking it with a partial leg set (v11
    MINOR 2: a transient 27JAN failure during pre must not lock
    (release, "pre") with only 26DEC on it). A failed decided-Fed leg
    (dec once the window is at/after the Dec 9 decision) is tolerable:
    it scores nothing and blocks no other leg, so the row is written
    with it marked fetched_ok False. ANY other failed KXFED* ticker
    is fatal — including a typo'd one (v14 MINOR 1: --legs ...27JNA...
    404s, _leg_meeting returns the raw "27JNA-H25" token, and treating
    it as tolerable would lock the window without 27JAN) and an
    unsupported-but-listed Fed leg (a hold/cut/chair leg the operator
    explicitly asked for). A failed non-Fed leg stays tolerable: it
    scores nothing on its own fallback and blocks no other leg.
    `dec_decided` is True whenever the window is at/after the Dec 9
    14:00 ET decision — NOT only when the release front is jan (v12
    BLOCKER 2: release_front is computed from the PRE window, so
    fomc-dec's t2m still had front "dec" and a failed 26DEC fetch
    aborted the live 27JAN/27MAR capture)."""
    for t in failed:
        m = _leg_meeting(t)
        if m == "dec" and dec_decided:
            continue
        # The KXFED* test is on the RAW ticker, not the token:
        # _leg_meeting returns "27JNA-H25" (not "KXFED...") for a
        # typo'd KXFEDDECISION ticker (v14 MINOR 1).
        if m in ("dec", "jan", "mar") or (t or "").strip().upper() \
                .startswith("KXFED"):
            return True
    return False


def _range_changed(pre_bench, bench):
    """True only when both rows carry a range and they differ. A
    missing range (pending fetch) is not a change. Ranges are compared
    as lists: the benchmark stores a list, but an older row may hold a
    tuple — compare like with like."""
    pre_r = (pre_bench or {}).get("current_range")
    r = (bench or {}).get("current_range")
    pre_r = list(pre_r) if pre_r is not None else None
    r = list(r) if r is not None else None
    return pre_r is not None and r is not None and pre_r != r


def _step_h25_prob(mean_step_bps):
    """P(the meeting's step is exactly +25bp), in percent, under the
    benchmark's own step model (cme_fedwatch.calc._step_distribution:
    the step distribution splits the expected moves across the two
    adjacent whole numbers of 25bp). P(+25) is therefore a tent
    function of the mean step: it rises 1-for-1 with the mean step
    while the mean is below +25bp (P = mean/25), peaks at 100% when
    the mean step is exactly +25bp, and FALLS as the mean rises past
    +25bp toward +50bp (P = 2 - mean/25) — mass shifting into the
    +50bp tail raises the expected step while lowering the +25bp
    probability. It is 0 when the mean step is at or below 0bp (a cut
    or hold) or at or above +50bp. So while the mean step stays inside
    [0, +25bp], ΔP(+25) equals the incremental move in pp exactly and
    the guard below never fires; it fires only when the mean step
    crosses 0bp or +25bp (or +50bp) — precisely the regime where the
    incremental (a mean) stops representing the binary's payoff.
    A single marginal bucket is NOT the right quantity for later
    meetings: the leg pays on the STEP (Jan terminal minus Dec
    terminal), a joint probability the marginals do not give, and the
    marginal bucket at a fixed prior modal ignores both the prior's
    own distribution and the path correlation. The step model is the
    benchmark's own construction, so the guard is consistent with it.
    """
    if mean_step_bps is None:
        return None
    m = mean_step_bps / 25.0
    return round(max(0.0, 1.0 - abs(m - 1.0)) * 100, 1)


def _skew_block(bench, meeting, label):
    """Note when a meeting's benchmark strip is too desynchronized to
    score, else None. The check is the SPREAD between the required
    contracts' last bars (max - min), NOT their age before the
    window's floor: the incremental is a leveraged spread of adjacent
    contracts' prices, so mixing a fresh leg with a hours-old leg
    fabricates a move (v8 BLOCKER 3) — but a uniformly old strip (all
    contracts in the same old bar, zero spread) is a coherent snapshot,
    not a fabrication, UNLESS it is old: it is a coherent snapshot of
    the WRONG day. So the bound is two-sided (v14 BLOCKER 1): the
    spread between required bars (SKEW_MAX_MIN) AND the age of the
    oldest required bar before the window's floor (MAX_BAR_AGE_MIN
    = 60 min — wide enough for a 35-min pre-holiday Globex lull, all
    three contracts in the same 07:50 bar for an 08:25 floor (v13
    MINOR 2), tight enough to reject yesterday's 16:55 close bar on
    pre and 08:35 bars on a 10:30 t120m). A uniformly old strip within
    the age bound scores; beyond it, the meeting is blocked rather
    than scored on a stale baseline. Grounded: on Nov 10/19/20 the
    spread at both print windows (08:32, 10:30) was 0 min, while the
    v9 review's t120m case (JAN 27 10:25 vs FEB 27 08:35) is a 110-min
    spread — 30 min sits between normal (0) and fabricated (110).
    The check runs on
    BOTH benches (a skewed pre baseline is as bad as a skewed
    post-print strip). Quiet contracts are NOT exempt: a FEB 27
    declared quiet at 12:25 (last trade 08:35) against a JAN 27
    repriced +5bp by 10:25 fabricates the same -5.74bp wrong-sign jan
    move this bound exists to prevent — and exempting quiet would make
    scoring depend on post-window future trades (FEB trading at 10:35
    blocks, FEB staying quiet until 12:25 scores the identical strip).
    Quiet legs still finalize the window in _freshness, so unaffected
    meetings score (a quiet APR 27 blocks only mar); a meeting whose
    own required set violates the bound is blocked, quiet or not. The
    quiet caveat labels the staleness when the meeting DOES score
    (its contracts within the bound). A bench without bar_ts / at_et
    (an old or hand-made row) fails open: _freshness already gates
    those, and this guard must not block rows it cannot judge.
    """
    bar_ts = (bench or {}).get("bar_ts") or {}
    at_raw = (bench or {}).get("at_et")
    if not bar_ts or not at_raw:
        return None
    try:
        floor = _bar_floor(_parse_bar_ts(at_raw))
    except (ValueError, TypeError):
        return None
    settled = set((bench or {}).get("settled_legs") or [])
    inert = set((bench or {}).get("inert_legs") or [])
    bars = []
    for m in REQUIRED_CONTRACTS[meeting]:
        if m in settled or m in inert:
            continue
        ts = bar_ts.get(m)
        if ts is None:
            continue
        try:
            bars.append(_parse_bar_ts(ts))
        except (ValueError, TypeError):
            continue
    if not bars:
        return None
    # Spread of a single bar is 0.0 (max == min), so no len guard is
    # needed here; age is checked unconditionally (v15 MINOR 2: a
    # lone required bar must still be age-capped).
    spread = (max(bars) - min(bars)).total_seconds() / 60
    if spread > SKEW_MAX_MIN:
        return (f"{label} benchmark strip too desynchronized for the "
                f"window (required bars span {spread:.0f} min; max "
                f"{SKEW_MAX_MIN} min)")
    age = (floor - min(bars)).total_seconds() / 60
    if age > MAX_BAR_AGE_MIN:
        return (f"{label} benchmark strip too old for the window "
                f"(oldest required bar {age:.0f} min before the "
                f"{floor.strftime('%H:%M')} bar; max "
                f"{MAX_BAR_AGE_MIN} min)")
    return None


def passthroughs(pre_row, row, bench_key, dec_decided=False):
    """Per-leg ΔKalshi mid (c) / Δbenchmark (pp of hike prob) vs the
    pre-print row. Returns (entries, note).

    The benchmark move is the change in the EXPECTED INCREMENTAL step
    at the leg's own meeting (see module docstring), NOT the
    cumulative-tail hike % — the incremental is modal-free. Each leg
    is scored against its own meeting (_leg_meeting, falling back to
    bench_key for non-Fed legs). Requires the pre and post rows to
    carry the SAME benchmark kind (both zq_intraday_5m) and the same
    benchmark strip (post_dec9 vs fedwatch_fallback — the Dec 10
    switch changes the hike definition, so cross-strip subtraction
    would mix definitions; rows written before the strip field
    existed carry none and default to fedwatch_fallback), and every
    contract the meeting's incremental requires (REQUIRED_CONTRACTS:
    the transitive closure through the bootstrap chain — JAN/FEB
    for dec and jan, plus APR/MAY for mar; DEC 26 and MAR 27 are inert
    and required by nothing) to have traded after the release in the
    post row — otherwise the incremental subtracts a stale pre-print
    expectation. A Fed H25 leg is also blocked when the step
    model's P(step = +25bp) disagrees with the incremental
    denominator in sign (or the binary did not move at all) or by
    more than the larger of 1.0pp and 25% of the move — the mean step
    crossing +25bp (mass shifting into the +50bp tail) or 0bp
    (toward a cut): the incremental then does not represent the
    binary's payoff. A non-Fed leg scores through the guard (it is
    not a binary). The dec
    incremental is NOT range-invariant, so a dec leg is not scored
    when current_range changed mid-release (jan/mar are invariant and
    score through a range change; the row records both ranges). A
    benchmark move under 0.5bp is rounding noise, not a move. `note`
    names every leg that was skipped and why — including legs with no
    mid in either row and legs missing from the pre row — even when
    other legs scored. A scored leg whose pre-print baseline rested
    on a quiet-escaped contract gets a caveat in the note. Anything
    else scores nothing — never a cross-kind subtraction, never a
    ratio on a ~zero denominator.
    """
    if pre_row is None or row is None:
        return [], "no pre row"
    # A forced-early row pairs Kalshi quotes with a ZQ benchmark
    # from a different time, so the ratio would divide a move over
    # one window by a move over another. Block it (and any post window
    # scored against an early pre baseline). For pre, "early" means
    # forced before T-5m (its benchmark is at window_dt while the
    # quotes are earlier); for t2m/t120m it means the read started
    # before the window opened (the quotes may even be pre-release).
    # ("early" means forced before the earliest permitted time — a
    # pre read inside the [T-5m, T) grace is NOT early, v12 BLOCKER 1.)
    if row.get("early") or pre_row.get("early"):
        return [], ("forced-early read — Kalshi quotes and the ZQ "
                    "benchmark are from different times; not scored")
    pre_bench = pre_row.get("benchmark") or {}
    bench = row.get("benchmark") or {}
    if (pre_bench.get("kind") != "zq_intraday_5m"
            or bench.get("kind") != "zq_intraday_5m"):
        return [], "benchmark kinds differ or not intraday"
    # Cross-strip guard (SPR-004 workstream c): the Dec 10 switch
    # changes the hike definition (modal-conditioned -> exact step)
    # and the Jan incremental's anchor, so a pre row and a post row
    # from different strips must never be subtracted. No release's
    # windows straddle midnight Dec 10, so this trips only on a
    # hand-built or future straddling release. Rows written before
    # the strip field existed carry no strip: they were all
    # fedwatch_fallback (the only strip then), so a missing field
    # defaults to it rather than passing as compatible — a
    # pre-Dec-10 pre row paired with a post_dec9 post row must not
    # score.
    pre_strip = pre_bench.get("strip") or "fedwatch_fallback"
    post_strip = bench.get("strip") or "fedwatch_fallback"
    if pre_strip != post_strip:
        return [], ("benchmark strips differ (pre " + str(pre_strip)
                    + " vs post " + str(post_strip) + "); not scored")
    stale = set(bench.get("stale_legs") or [])
    pre_quiet = set(pre_bench.get("quiet_legs") or [])
    post_quiet = set(bench.get("quiet_legs") or [])
    pre_legs = {l["ticker"]: l for l in pre_row.get("legs", [])}
    # Per-meeting benchmark move (or the reason it cannot be scored).
    # guard_blocked records the meetings where the H25 tail guard
    # fired; the move is KEPT (not replaced by None), because the
    # guard blocks only Fed H25 legs — a non-Fed leg (a BTC leg falling
    # back to --benchmark-leg) is not an exact-+25bp binary, so the
    # incremental IS its benchmark and it scores through the guard.
    moves = {}
    guard_blocked = {}
    for meeting in ("dec", "jan", "mar"):
        required = set(REQUIRED_CONTRACTS[meeting])
        if required & stale:
            moves[meeting] = (None, "benchmark contract did not trade "
                                     "post-print")
            continue
        skew_note = (_skew_block(pre_bench, meeting, "pre")
                     or _skew_block(bench, meeting, "post-print"))
        if skew_note:
            moves[meeting] = (None, skew_note)
            continue
        pre_incr = (pre_bench.get("incremental_bps") or {}).get(meeting)
        incr = (bench.get("incremental_bps") or {}).get(meeting)
        if pre_incr is None or incr is None:
            moves[meeting] = (None, "benchmark incremental missing")
            continue
        d_bps = round(incr - pre_incr, 2)
        # The dec range checks run BEFORE the noise floor (v14 MINOR
        # 3): a range change on a ~0bp move must report "current_range
        # changed", not "benchmark move too small" — otherwise the
        # note hides the reason the dec leg is unscorable.
        if meeting == "dec" and _range_changed(pre_bench, bench):
            moves[meeting] = (None, "current_range changed mid-release")
            continue
        if meeting == "dec" and ((pre_bench.get("range_suspect")
                                  or bench.get("range_suspect"))):
            moves[meeting] = (
                None, "target range suspect (EFFR outside it); the dec "
                      "incremental is computed against an unreliable "
                      "range, and the dec leg is unscorable for this "
                      "release — the benchmark is finalized against "
                      "that range and --refresh does not re-fetch "
                      "finalized rows")
            continue
        if abs(d_bps) < MIN_BENCH_BPS:
            moves[meeting] = (None, "benchmark move too small to score")
            continue
        d_pp = round(d_bps * 4, 1)
        # H25 divergence guard: the H25 leg pays only on the step
        # being EXACTLY +25bp. The incremental denominator is the
        # expected step, and when the mean step crosses +25bp (mass
        # shifting into the +50bp tail) or 0bp (toward a cut), the
        # +25bp probability and the expected step diverge or flip sign
        # — the incremental then does not represent the binary's
        # payoff. Block a Fed H25 leg when the two disagree in SIGN
        # (or the binary did not move at all while the mean did) or by
        # more than the larger of 1.0pp (rounding noise) and 25% of the
        # move. A flat 5pp bar is too loose for small moves: above
        # +25bp the tent has slope -1, so a +0.58bp move gives
        # d_h25 = -d_pp = -2.3pp and |(-2.3) - 2.3| = 4.6 <= 5.0 would
        # pass a WRONG-SIGN ratio; straddling +25bp (24.5 -> 25.5bp)
        # gives d_h25 = 0 against d_pp = +4.0 and would pass a ratio
        # on a zero binary move; in the cut regime (mean <= 0bp)
        # d_h25 = 0 throughout while d_pp moves up to 5.0pp. (The
        # incremental stays the denominator: the step probability is
        # a guard, not the score — inside [0, +25bp] the two agree
        # exactly by construction, so the guard only bites in the
        # tail/cut regime.)
        pre_h = _step_h25_prob(pre_incr)
        post_h = _step_h25_prob(incr)
        if pre_h is not None and post_h is not None:
            d_h25 = round(post_h - pre_h, 1)
            if (d_h25 * d_pp <= 0
                    or abs(d_h25 - d_pp) > max(1.0, 0.25 * abs(d_pp))):
                guard_blocked[meeting] = (
                    "H25 tail moved (exact \u0394" + str(d_h25) +
                    "pp vs incremental \u0394" + str(d_pp) +
                    "pp); the incremental does not represent the "
                    "binary's payoff")
        # The ratio uses the UNROUNDED denominator (d_bps*4.0); the
        # rounded d_pp is the display value only.
        moves[meeting] = ((d_bps, d_pp, d_bps * 4.0), None)
    out = []
    blocks = []
    caveats = []
    for leg in row.get("legs", []):
        leg_meeting = _leg_meeting(leg["ticker"])
        # A dec leg after the Dec 9 14:00 ET decision is a settlement,
        # not a forward pass-through: its book is 99c/100c while the
        # benchmark's dec incremental sits near 0bp, so scoring it
        # would fabricate a huge ratio (v12 BLOCKER 2).
        if leg_meeting == "dec" and dec_decided:
            blocks.append(
                f"{leg['ticker']}: Dec meeting already decided at the "
                "announcement — the leg is a settlement, not a "
                "forward pass-through")
            continue
        meeting = leg_meeting or bench_key
        pre_leg = pre_legs.get(leg["ticker"])
        if not pre_leg:
            blocks.append(f"{leg['ticker']}: no pre-print leg")
            continue
        if pre_leg.get("mid_c") is None or leg.get("mid_c") is None:
            blocks.append(f"{leg['ticker']}: no mid in "
                          f"{'pre' if pre_leg.get('mid_c') is None else 'this'} row")
            continue
        (move, why) = moves.get(
            meeting, (None, f"unsupported Fed leg ({meeting}) — no "
                            "supported meeting/strike for it"))
        if move is None:
            blocks.append(f"{leg['ticker']}: {why}")
            continue
        # The tail guard blocks Fed H25 legs only: a non-Fed leg
        # (leg_meeting is None — it fell back to bench_key) is not an
        # exact-+25bp binary, so the incremental is its benchmark.
        if meeting in guard_blocked and leg_meeting is not None:
            blocks.append(f"{leg['ticker']}: {guard_blocked[meeting]}")
            continue
        d_bps, d_pp, d_pp_raw = move
        d_kalshi = round(leg["mid_c"] - pre_leg["mid_c"], 2)
        out.append({"leg": leg["ticker"], "benchmark_meeting": meeting,
                    "d_kalshi_c": d_kalshi, "d_benchmark_bps": d_bps,
                    "d_benchmark_pp": d_pp,
                    "ratio": round(d_kalshi / d_pp_raw, 3)})
        req = REQUIRED_CONTRACTS[meeting]
        if pre_quiet & req:
            caveats.append(f"{leg['ticker']}: baseline " +
                           ", ".join(sorted(pre_quiet & req)) +
                           " quiet (last-trade price)")
        if post_quiet & req:
            caveats.append(f"{leg['ticker']}: post-print " +
                           ", ".join(sorted(post_quiet & req)) +
                           " quiet (last-trade price)")
    if not out and not blocks:
        return [], "no leg with a mid in both rows"
    note = "; ".join(sorted(set(blocks + caveats))) if blocks or caveats else None
    return out, note


def _check_early(release, window, now_et, force):
    """Refuse to read a window before its time (unless --force).
    Returns early (bool): True ONLY when the read was forced before
    the earliest permitted time — before T-5m for pre, before the
    window time for t2m/t120m. A pre read inside the grace ([T-5m,
    T): a baseline read up to 5 min before the release is still a
    pre-print baseline, so the 60-second needle of cron skew or one
    slow orderbook retry aborting the monthly baseline is not worth
    it) is a PERMITTED on-time read, NOT early: its ZQ benchmark
    uses the same [T-5m, T) 5m bar and its Kalshi quotes are
    pre-print, so scoring it is sound. (v12 BLOCKER 1: the old
    `return now_et < wdt` flagged every grace-period pre read early,
    and passthroughs' early-block then bricked scoring for the whole
    release.) The row records it as `early`; legs_read_ts records the
    true read time. t2m/t120m have no grace: a t2m read at T+61s is
    early (and refused without --force).
    """
    wdt = window_dt(release, window)
    earliest = (wdt - timedelta(minutes=4) if window == "pre" else wdt)
    if now_et < earliest:
        if not force:
            raise SystemExit(
                f"window {window} for {release} is at "
                f"{wdt.strftime('%H:%M')} ET "
                f"({wdt.astimezone(PT).strftime('%H:%M')} PT); it is now "
                f"{now_et.strftime('%H:%M')} ET — run at/after "
                f"{earliest.strftime('%H:%M')} ET"
                + (" (the pre grace opens 5 min before the release)"
                   if window == "pre" else "")
                + " or --force to read early and label it so")
        return True
    # now_et >= earliest: on time (pre grace included) — not early.
    return False


def _check_late(release, window, post_fetch_et):
    """Refuse a read that completed too late to BE its window. A pre
    read must complete before the release moment (a late pre would
    write post-print quotes as the baseline) — its window time is when
    the read starts, so a completion up to the release is fine; t2m
    within 5 min, t120m within 30 min of the window. Returns
    window_lag_min."""
    wdt = window_dt(release, window)
    lag = round((post_fetch_et - wdt).total_seconds() / 60.0, 1)
    if window == "pre":
        if post_fetch_et >= release_dt(release):
            raise SystemExit(
                "pre read completed at "
                f"{post_fetch_et.strftime('%H:%M:%S')} ET, after the "
                f"{release_dt(release).strftime('%H:%M')} ET release — the "
                "quotes are post-print, not a baseline. Not written; the "
                "window is missed, not mislabeled.")
        return lag
    if lag > LATE_MIN[window]:
        raise SystemExit(
            f"{window} read completed {lag} min after its window "
            f"(limit {LATE_MIN[window]} min) — the book is a different "
            "window, not this one. Not written.")
    return lag


def _base_row(release, window, bench_key, hypothesis, dry_run):
    """The row keys shared by a live read and a dry-run replay (the
    static release/window identity); the caller adds legs, benchmark,
    pass-through, and timing."""
    return {"ts": datetime.now(timezone.utc).isoformat(),
            "release": release,
            "release_label": RELEASES[release][0],
            "release_et": release_dt(release).isoformat(),
            "window": window,
            "window_et": window_dt(release, window).isoformat(),
            "hypothesis": hypothesis,
            "benchmark_leg": bench_key,
            "dry_run": dry_run}


def do_read(release, window, tickers, bench_key, hypothesis, force):
    """Capture one window and append its row. Returns the row.

    Legs are read FIRST (time-critical); the benchmark is historical by
    window time and follows. The front meeting comes from the release's
    pre-print time and is held fixed across windows. The benchmark
    fetch (Yahoo/FRED HTTP) runs OUTSIDE the file lock — only the
    write phase (reload + dedupe + append) holds it. The existing-row
    check runs twice: once before the fetches (so a duplicate read
    does not burn a live orderbook fetch) and again under the lock
    (so a concurrent read cannot slip a second row past the check).
    """
    now_et = datetime.now(ET)
    early = _check_early(release, window, now_et, force)
    if not force and _find_row(_load_rows(OUT), release, window) \
            is not None:
        raise SystemExit(
            f"{release} {window} already recorded in {OUT.name} "
            "(re-run with --force to append a second read)")
    # Refuse a late invocation BEFORE burning live orderbook
    # fetches (a late read is refused, not scored — checking after
    # the fetch would spend prod API calls on a row that is thrown
    # away). The post-fetch check below still applies: a fetch that
    # STARTED on time but ran past the window is refused too.
    _check_late(release, window, now_et)
    # Legs first: the book at the window time cannot be re-queried later.
    from live_trade import client  # noqa: E402 (lazy: no keys at import)
    legs, n_ok = read_legs(client(), tickers)
    post_fetch_et = datetime.now(ET)
    legs_read_ts = post_fetch_et.astimezone(timezone.utc).isoformat()
    window_lag_min = _check_late(release, window, post_fetch_et)
    # Whether the Dec meeting is decided is a property of the
    # WINDOW time, not the release front (v12 BLOCKER 2).
    dec_decided = window_dt(release, window) >= DECISION_ET
    front = release_front(release)
    failed = [l["ticker"] for l in legs if not l.get("fetched_ok")]
    if n_ok == 0 or _failed_legs_fatal(failed, dec_decided):
        raise SystemExit(
            f"leg fetch failed ({len(failed)}/{len(tickers)}: "
            f"{', '.join(failed)}) — not writing a row (a live Fed leg "
            "failed, so the window stays retryable; re-run with the "
            "full leg list)")
    # A PARTIAL leg set is written, not refused, when every failed leg
    # is tolerable (a decided Fed leg, or a non-Fed/unsupported one):
    # each leg carries fetched_ok, so a failed leg is visible on the
    # row (and scores nothing — no mid), never silently omitted.
    # Refusing the whole row would lose the good legs: on fomc-dec t2m
    # the 26DEC leg is settled at the announcement and its fetch may
    # fail, which must not drop the 27JAN/27MAR capture (v10 MINOR 2).
    min_bar = release_dt(release) if window in ("t2m", "t120m") else None
    bench = benchmark_at(
        _bench_at(release, window, post_fetch_et), front,
        min_bar_et=min_bar)
    with _locked(OUT):
        rows = _load_rows(OUT)
        if _find_row(rows, release, window) is not None and not force:
            raise SystemExit(
                f"{release} {window} already recorded in {OUT.name} "
                "(re-run with --force to append a second read)")
        pre = (_find_row(rows, release, "pre")
               if window in ("t2m", "t120m") else None)
        # Build the row once and pass IT to passthroughs (v15 P3):
        # it already carries release/window/early/legs/benchmark,
        # which is what the early-block and the dec-settlement skip
        # read (the old throwaway partial dict silently skipped the
        # early block here, v12 BLOCKER 1).
        row = _base_row(release, window, bench_key, hypothesis, False)
        row.update({"legs_read_ts": legs_read_ts,
                    "window_lag_min": window_lag_min,
                    "early": early,
                    "legs": legs,
                    "benchmark": bench,
                    "current_range_changed": (
                        _range_changed((pre or {}).get("benchmark"), bench)
                        if window in ("t2m", "t120m") and pre is not None
                        else False),
                    "passthrough": [],
                    "passthrough_note": None})
        if window in ("t2m", "t120m"):
            pts, pts_note = passthroughs(
                pre, row, bench_key, dec_decided=dec_decided)
            row["passthrough"] = pts
            row["passthrough_note"] = pts_note
        _write_row(OUT, row)
    return row


def do_refresh(release, now_et=None):
    """Fill pending benchmarks for one release, pre -> t2m -> t120m in
    one pass, then recompute pass-throughs from the (possibly fresh)
    pre row. Each window's benchmark is independent (the incremental
    needs no thresholds), so order is reading order only. The file is
    re-loaded AFTER the Yahoo fetches, under the file lock, so rows
    appended by a concurrent read during the fetches are not clobbered.
    A --force re-read appends a SECOND row for (release, window), so
    the apply phase updates EVERY row for the window — updating only
    the last one would leave the earlier row pending forever and
    --refresh would exit 1 on every later run. Returns 0 when every
    recorded window is fresh afterwards, 1 when any is still pending
    (re-run --refresh later). The exit status is computed from the
    reloaded rows, so a window appended mid-refresh is not missed.
    now_et is a testing seam only (production passes None -> wall
    clock): the selftest's fomc-dec rows are in the future relative
    to the run date, and without it benchmark_at's bar-complete
    short-circuit would (correctly) refuse them as not-yet-closed."""
    rows = _load_rows(OUT)
    # skip_early=False here: targets asks "does ANY row exist",
    # not "is there a scorable row" (an early-only window still needs
    # its benchmark filled).
    targets = [w for w in ("pre", "t2m", "t120m")
               if _find_row(rows, release, w,
                            skip_early=False) is not None]
    if not targets:
        raise SystemExit(f"no rows for {release} in {OUT.name} — read "
                         "the windows first")
    front = release_front(release)
    # One benchmark per distinct (window, bench_at) among
    # NON-finalized rows (v15 BLOCKER 2). A --force re-read of a
    # window has a different legs-read time, so keying by window
    # alone would stamp one row's benchmark onto another and finalize
    # it against the wrong ZQ move — and a concurrent do_read --force
    # appending a pending row mid-refresh would have that row stamped
    # with the earlier row's finalized benchmark, freezing it. Rows
    # already finalized are never re-fetched and never overwritten
    # below. A pending benchmark is still applied (it carries newer
    # diagnostics — bar_ts / feed_head_ts / note — than the
    # short-circuited live read's bar_ts {}, v13 MINOR 1 — and no
    # derived numbers, so replacing it loses nothing).
    # _pending_key is the single filter for both loops (v16-delta P1):
    # it returns None for other releases, bad windows, and finalized
    # rows — so the apply loop can never call _bench_at on a bad
    # window name (v16-delta MINOR 1) and never overwrites a
    # finalized benchmark. Datetimes are hashable, so the key is
    # (window, bench_at) directly, no .isoformat() ceremony.
    def _pending_key(r):
        w = r.get("window")
        if (r.get("release") != release
                or w not in ("pre", "t2m", "t120m")
                or (r.get("benchmark") or {}).get("kind")
                == "zq_intraday_5m"):
            return None
        return (w, _bench_at(release, w, _legs_read_dt(r)))

    pending_keys = list(dict.fromkeys(
        filter(None, map(_pending_key, rows))))
    for window in targets:
        if not any(w == window for w, _ in pending_keys):
            print(f"{release} {window}: benchmark already fresh "
                  "(zq_intraday_5m)")
    fetched = {}
    for window, bench_at in pending_keys:
        min_bar = release_dt(release) if window in ("t2m", "t120m") else None
        bench = benchmark_at(bench_at, front, min_bar_et=min_bar,
                             now_et=now_et)
        fetched[(window, bench_at)] = bench
        if bench.get("kind") != "zq_intraday_5m":
            print(f"{release} {window}: benchmark still pending "
                  f"({bench.get('note', 'unavailable')})")
        else:
            print(f"{release} {window}: benchmark filled "
                  f"({bench.get('kind')})")
    # Reload AFTER the fetches, under the lock, and apply by key —
    # each fetched benchmark goes ONLY to pending rows with the
    # matching (window, bench_at). A row appended mid-refresh (by a
    # concurrent read) has a bench_at that was not fetched, so it is
    # left pending for a later --refresh instead of being stamped
    # with another row's benchmark.
    with _locked(OUT):
        rows = _load_rows(OUT)
        for row in rows:
            bench = fetched.get(_pending_key(row))
            if bench is None:
                continue
            # deepcopy: the same bench dict must not alias across
            # rows if `rows` is ever mutated downstream (v15 MINOR 4).
            row["benchmark"] = copy.deepcopy(bench)
        pre = _find_row(rows, release, "pre")
        for row in [r for r in rows
                    if r.get("release") == release
                    and r.get("window") in ("t2m", "t120m")]:
            bench_key = row.get("benchmark_leg") or "jan"
            # dec_decided is a property of THIS row's window, not the
            # loop variable `window` left over from the fetch loop
            # above (v13 BLOCKER 1: on fomc-dec a fetch loop ending
            # on "pre" scored the settled 26DEC leg on t2m/t120m).
            pts, note = passthroughs(
                pre, row, bench_key,
                dec_decided=(window_dt(release, row["window"])
                             >= DECISION_ET))
            row["passthrough"] = pts
            row["passthrough_note"] = note
            row["current_range_changed"] = (
                _range_changed((pre or {}).get("benchmark"),
                               row.get("benchmark"))
                if pre is not None else False)
        _rewrite_rows(OUT, rows)
        # .get-safe (a malformed row must not raise KeyError here) and
        # deduped (--force can leave two pending rows for a window).
        still_pending = sorted({r.get("window") for r in rows
                                if r.get("release") == release
                                and r.get("window") is not None
                                and ((r.get("benchmark") or {}).get("kind")
                                     != "zq_intraday_5m")})
    if still_pending:
        print(f"{release}: still pending: {', '.join(still_pending)} — "
              "re-run --refresh later")
        return 1
    print(f"{release}: all recorded windows fresh")
    return 0


def dry_run():
    """Replay the Nov 10 CPI print: pre / T+2m / T+120m benchmarks from
    Yahoo intraday history + the held H-096 leg values. Proves the
    benchmark path end to end on a real print; the Kalshi side is a
    labeled archive proxy, not a fresh read. Rows go to the SEPARATE
    dry-run file (OUT_DRYRUN), never the production log. Yahoo keeps
    5m bars ~60 days, so this replay stops working once Nov 10 ages
    past ~2027-01-09 — after that the held fixtures in --selftest are
    the regression cover for the benchmark path, not the live replay."""
    print("dry-run: replaying the Nov 10 CPI print (held H-096 archive)")
    front = release_front("cpi-oct")
    rows_out = []
    pre_row = None
    for window in ("pre", "t2m", "t120m"):
        wdt = window_dt("cpi-oct", window)
        min_bar = release_dt("cpi-oct") if window in ("t2m", "t120m") else None
        bench = benchmark_at(wdt, front, min_bar_et=min_bar)
        leg = {"ticker": DRY_RUN_LEG["ticker"],
               "ts": datetime.now(timezone.utc).isoformat(),
               "bid_c": None, "ask_c": None,
               "mid_c": (DRY_RUN_LEG["pre_c"] if window == "pre"
                         else DRY_RUN_LEG["t6m_c"] if window == "t2m"
                         else None),
               "spread_c": None, "two_sided": False,
               "spread_too_wide": False, "crossed": False,
               "fetched_ok": True,
               "source": ("held_h96_archive (pre-print level)"
                          if window == "pre"
                          else "held_h96_archive (T+6m proxy, NOT a "
                          "T+2m quote)" if window == "t2m"
                          else "held_h96_archive (no T+120m quote held)"),
               "note": ("No T+2m/T+120m Jan quotes were held for Nov 10; "
                        "the T+6m read is the closest held leg quote.")}
        row = _base_row("cpi-oct", window, "jan", "H-096", True)
        row.update({"legs_read_ts": None, "window_lag_min": None,
                    "early": False, "legs": [leg],
                    "benchmark": bench, "current_range_changed": False,
                    "passthrough": [], "passthrough_note": None})
        if window in ("t2m", "t120m"):
            pts, note = passthroughs(pre_row, row, "jan")
            row["passthrough"] = pts
            row["passthrough_note"] = note
            row["current_range_changed"] = _range_changed(
                pre_row.get("benchmark"), bench)
        if window == "pre":
            pre_row = row
        rows_out.append(row)
        hk = (bench.get("hike_pct") or {}).get("jan")
        incr = (bench.get("incremental_bps") or {}).get("jan")
        print(f"  {window}: benchmark {bench.get('kind')} Jan hike {hk}% "
              f"Jan incr {incr}bp | leg mid {leg['mid_c']}c "
              f"({leg['source']}) | passthrough {row['passthrough']}")
    with _locked(OUT_DRYRUN):
        for r in rows_out:
            _write_row(OUT_DRYRUN, r)
    print(f"rows appended to {OUT_DRYRUN}")


def schedule(release):
    """Print when each window for a release is read, ET and PT."""
    rdt = release_dt(release)
    print(f"{RELEASES[release][0]} ({release}): release "
          f"{rdt.strftime('%a %Y-%m-%d %H:%M')} ET / "
          f"{rdt.astimezone(PT).strftime('%H:%M')} PT")
    for w in ("pre", "t2m", "t120m"):
        wdt = window_dt(release, w)
        print(f"  {w:6s} {wdt.strftime('%H:%M')} ET / "
              f"{wdt.astimezone(PT).strftime('%H:%M')} PT — "
              f"python print_time_read.py --release {release} "
              f"--window {w} --legs <TICKERS> --benchmark-leg jan")
    print("Run each window at/after its time (a one-time job or manual "
          "run); the script refuses to read a window early or late (pre "
          "may start up to 5 min before the release but must complete "
          "before it; t2m within 5 min, t120m within 30 min). One read "
          "per window serves every hypothesis — --hypothesis is only a "
          "label on the row. The ZQ benchmark arrives on Yahoo's delay "
          "— if a row lands with a pending benchmark, run --refresh "
          "<release> ~15 min later to fill it in.")


def selftest():
    """No-network unit checks: window math, bar selection, the
    incremental construction (pinned on the Nov 9/Nov 10 daily rows),
    pass-through, timing guards, freshness, the dust gate."""
    import tempfile
    ok = True

    def check(name, cond):
        nonlocal ok
        print(f"  {'ok' if cond else 'FAIL'} {name}")
        ok = ok and bool(cond)

    # Window math: CPI 08:30 ET -> pre 08:29, T+2m 08:32, T+120m 10:30 ET.
    # Nov 10 2026 is EST (UTC-5); 08:30 ET == 13:30 UTC.
    check("pre is release - 1m",
          window_dt("cpi-oct", "pre") == datetime(2026, 11, 10, 8, 29,
                                                  tzinfo=ET))
    check("t2m is release + 2m",
          window_dt("cpi-oct", "t2m") == datetime(2026, 11, 10, 8, 32,
                                                  tzinfo=ET))
    check("t120m is release + 120m",
          window_dt("cpi-oct", "t120m") == datetime(2026, 11, 10, 10, 30,
                                                    tzinfo=ET))
    check("ET->UTC is EST in November",
          window_dt("cpi-oct", "t2m").astimezone(timezone.utc).hour == 13)
    # FOMC decision 14:00 ET -> T+120m 16:00 ET.
    check("fomc t120m is 16:00 ET",
          window_dt("fomc-dec", "t120m") == datetime(2026, 12, 9, 16, 0,
                                                     tzinfo=ET))
    # The four forward prints are in the table.
    check("forward prints present",
          all(k in RELEASES for k in
              ("core-pce-oct", "payrolls-nov", "cpi-nov", "ppi-nov")))
    # One front per release, from the pre-print time: fomc-dec's pre is
    # 13:59 Dec 9 (front dec), cpi-nov's pre is Dec 10 (front jan).
    check("fomc-dec front is dec (pre 13:59 Dec 9)",
          release_front("fomc-dec") == "dec")
    check("cpi-nov front is jan (pre Dec 10)",
          release_front("cpi-nov") == "jan")
    # Bar selection: last bar at or before the target (5m bars).
    bars = {datetime(2026, 11, 10, 8, 25, tzinfo=ET): 96.10,
            datetime(2026, 11, 10, 8, 30, tzinfo=ET): 96.12,
            datetime(2026, 11, 10, 8, 35, tzinfo=ET): 96.15}
    got = fb._last_bar_at(bars, datetime(2026, 11, 10, 8, 32, tzinfo=ET))
    check("last bar <= T+2m is the 08:30 bar",
          got is not None and got[0].minute == 30 and got[1] == 96.12)
    # The live path has NO staleness cap (v8: a stale bar is market
    # data, not a fetch failure). The old 120-min default silently
    # turned a quiet contract into a missing bar; the cap parameter
    # was removed entirely in the fallback v-fallback P4 collapse —
    # staleness is the caller's job (_freshness / _stale_legs).
    check("no cap: a 126-min-old bar is still returned",
          fb._last_bar_at(bars, datetime(2026, 11, 10, 10, 36, tzinfo=ET))
          is not None)
    check("bar exactly 30 min old is still usable",
          fb._last_bar_at(bars, datetime(2026, 11, 10, 9, 5, tzinfo=ET))
          is not None)
    check("no bar at/before target is None",
          fb._last_bar_at(bars, datetime(2026, 11, 10, 8, 20, tzinfo=ET))
          is None)
    check("_hike_pct returns None on an unparseable bucket label",
          _hike_pct("jan", {"jan": {"4.00%-4.25%": 50.0, "bogus": 50.0},
                            "dec": {"4.00%-4.25%": 100.0}},
                    (3.75, 4.00), "dec") is None)
    check("_step_h25_prob is the tent on the mean step",
          _step_h25_prob(24.32) == 97.3
          and _step_h25_prob(27.87) == 88.5
          and _step_h25_prob(9.19) == 36.8
          and _step_h25_prob(12.63) == 50.5
          and _step_h25_prob(25.0) == 100.0
          and _step_h25_prob(0.0) == 0.0
          and _step_h25_prob(50.0) == 0.0
          and _step_h25_prob(-5.0) == 0.0
          and _step_h25_prob(None) is None)
    # Expected-rate construction pinned on the Nov 9/Nov 10 fallback
    # rows (results/fedwatch_fallback.jsonl). Expectations are
    # NORMALIZED by the bucket sum: the Nov 10 Jan buckets sum to
    # 100.1%, so the archive's printed 4.304 (the unnormalized
    # bucket-mid sum) is 0.4bp high; the normalized value is 4.3001.
    nov9 = {"dec": {"3.75%-4.00%": 16.0, "4.00%-4.25%": 84.0},
            "jan": {"3.75%-4.00%": 12.3, "4.00%-4.25%": 68.4,
                    "4.25%-4.50%": 19.3}}
    nov10 = {"dec": {"4.00%-4.25%": 92.0, "4.25%-4.50%": 8.0},
             "jan": {"4.00%-4.25%": 35.0, "4.25%-4.50%": 60.1,
                     "4.50%-4.75%": 5.0}}
    check("expected Jan rate Nov 9 is the archive's 4.143",
          _expected_rate(nov9["jan"]) == 4.1425)
    check("expected Jan rate Nov 10 is 4.3001 (normalized; the archive's "
          "printed 4.304 was the unnormalized sum)",
          _expected_rate(nov10["jan"]) == 4.3001)
    check("expected Dec rate Nov 9 is 4.085, Nov 10 is 4.145",
          _expected_rate(nov9["dec"]) == 4.085
          and _expected_rate(nov10["dec"]) == 4.145)
    check("a bucket sum 1.0pp off 100% carries no expectation",
          _expected_rate({"4.00%-4.25%": 98.9}) is None)
    # Exact incremental: Nov 9 Jan step 5.75bp, Nov 10 15.51bp,
    # so the close-to-close move is 9.76bp (39.0pp) — NOT the
    # archive's 14.1bp (56.4pp), which used the single-bucket
    # approximation for the Dec leg (dP(Dec hike) x 25bp, ignoring the
    # +50bp tail). The exact pass-through on the archive print is
    # 0.40, not 0.27; the archive's 0.27 stands as recorded.
    check("incremental Jan Nov 9 is 5.75bp, Nov 10 is 15.51bp",
          _incremental_bps(nov9, (3.75, 4.00), "dec")["jan"] == 5.75
          and _incremental_bps(nov10, (3.75, 4.00), "dec")["jan"] == 15.51)
    check("exact close-to-close incremental move is 9.76bp (39.0pp)",
          round(15.51 - 5.75, 2) == 9.76
          and round(9.76 * 4, 1) == 39.0)
    # Hike-% LEVELS pinned on the Nov 19 strip (fedwatch_fallback row
    # trade_date 2026-11-19): dec is the single bucket, jan/mar are
    # the modal-conditioned cumulative tails.
    nov19 = {"dec": {"4.00%-4.25%": 93.9, "4.25%-4.50%": 6.1},
             "jan": {"4.00%-4.25%": 29.2, "4.25%-4.50%": 66.6,
                     "4.50%-4.75%": 4.2},
             "mar": {"4.00%-4.25%": 9.8, "4.25%-4.50%": 41.8,
                     "4.50%-4.75%": 45.6, "4.75%-5.00%": 2.8}}
    check("dec hike is the single bucket (93.9, not 100.0)",
          _hike_pct("dec", nov19, (3.75, 4.00), "dec") == 93.9)
    check("jan hike is Dec-modal+25bp (66.6+4.2 = 70.8)",
          _hike_pct("jan", nov19, (3.75, 4.00), "dec") == 70.8)
    check("mar hike is Jan-modal+25bp (45.6+2.8 = 48.4, matches fallback)",
          _hike_pct("mar", nov19, (3.75, 4.00), "dec") == 48.4)
    check("dec hike is 0.0 when the +25bp bucket is present at 0.0",
          _hike_pct("dec", {"dec": {"3.75%-4.00%": 100.0,
                                    "4.00%-4.25%": 0.0}}, (3.75, 4.00),
                    "dec") == 0.0)
    check("dec hike is 0.0 when calc omits the +25bp bucket",
          _hike_pct("dec", {"dec": {"3.75%-4.00%": 100.0}}, (3.75, 4.00),
                    "dec") == 0.0)
    check("a corrupt bucket sum reads None, not a level",
          _hike_pct("dec", {"dec": {"4.00%-4.25%": 50.0}}, (3.75, 4.00),
                    "dec") is None)
    # A missing prior modal is None, never the single bucket: with no
    # Dec distribution the Jan hike is unknown, not the hold bucket.
    check("missing dec modal -> jan hike None (not hold)",
          _hike_pct("jan", {"jan": {"4.00%-4.25%": 50.0,
                                    "4.25%-4.50%": 50.0}},
                    (3.75, 4.00), "dec") is None)
    check("missing jan modal -> mar hike None",
          _hike_pct("mar", {"mar": {"4.25%-4.50%": 50.0,
                                    "4.50%-4.75%": 50.0}},
                    (3.75, 4.00), "dec") is None)
    # The decided meeting reads None: post-Dec-9 there is no Dec hike
    # probability to report.
    check("dec hike is None once the front is jan",
          _hike_pct("dec", nov19, (4.00, 4.25), "jan") is None
          and _incremental_bps(nov19, (4.00, 4.25), "jan")["dec"] is None)
    # Post-Dec-9 jan hike uses the DEC MODAL, not the single bucket
    # above the range (v8 BLOCKER 1): after a Dec hike the Jan HOLD
    # bucket sits one above the range, so the single-bucket read
    # returns P(HOLD) as the "hike" %. Two realistic strips — Case A
    # with FRED's range still stale (3.75, 4.00), Case B with it
    # updated (4.00, 4.25) — must give the SAME hike % (70.0: the
    # +25bp bucket 65.0 plus the +50bp tail 5.0). The old code returned
    # 30.0 in Case A (the hold bucket) and 65.0 in Case B (missing the
    # tail). Mar is Jan-modal+25bp in both (60.0); the jan incremental
    # is 18.75bp in both (range-invariant, as designed).
    post_dec_a = {"dec": {"4.00%-4.25%": 100.0},
                  "jan": {"4.00%-4.25%": 30.0, "4.25%-4.50%": 65.0,
                          "4.50%-4.75%": 5.0},
                  "mar": {"4.25%-4.50%": 40.0, "4.50%-4.75%": 50.0,
                          "4.75%-5.00%": 10.0}}
    post_dec_b = {"dec": {"4.25%-4.50%": 100.0},
                  "jan": {"4.25%-4.50%": 30.0, "4.50%-4.75%": 65.0,
                          "4.75%-5.00%": 5.0},
                  "mar": {"4.50%-4.75%": 40.0, "4.75%-5.00%": 50.0,
                          "5.00%-5.25%": 10.0}}
    check("post-Dec-9 jan hike is Dec-modal+25bp, stale range (70.0)",
          _hike_pct("jan", post_dec_a, (3.75, 4.00), "jan") == 70.0)
    check("post-Dec-9 jan hike is Dec-modal+25bp, updated range (70.0)",
          _hike_pct("jan", post_dec_b, (4.00, 4.25), "jan") == 70.0)
    check("post-Dec-9 mar hike is Jan-modal+25bp in both cases (60.0)",
          _hike_pct("mar", post_dec_a, (3.75, 4.00), "jan") == 60.0
          and _hike_pct("mar", post_dec_b, (4.00, 4.25), "jan") == 60.0)
    check("post-Dec-9 jan incremental is 18.75bp in both cases",
          _incremental_bps(post_dec_a, (3.75, 4.00), "jan")["jan"] == 18.75
          and _incremental_bps(post_dec_b, (4.00, 4.25), "jan")["jan"]
          == 18.75)
    # The modal-flip case, Nov 10 pre -> T+2m (derivation in the module
    # docstring): the Jan modal flips 4.00-4.25 -> 4.25-4.50, the
    # cumulative Mar tail reads 69.0 -> 79.5 (+10.5pp) at the fixed
    # threshold but 69.0 -> 32.6 (-36.4pp) recomputed per strip, while
    # the expected Mar STEP does not move (13.29 -> 13.30bp, +0.01bp).
    # (The v4 pins read 13.71 / 8.76; the normalization moves them to
    # 13.29 / 9.19 — the Mar step was never -0.41bp, that was rounding
    # error.)
    nov10_pre = {"dec": {"3.75%-4.00%": 2.7, "4.00%-4.25%": 97.3},
                 "jan": {"3.75%-4.00%": 1.7, "4.00%-4.25%": 62.5,
                         "4.25%-4.50%": 35.7},
                 "mar": {"3.75%-4.00%": 0.8, "4.00%-4.25%": 30.2,
                         "4.25%-4.50%": 50.0, "4.50%-4.75%": 19.0}}
    nov10_t2m = {"dec": {"4.00%-4.25%": 88.5, "4.25%-4.50%": 11.5},
                 "jan": {"4.00%-4.25%": 43.8, "4.25%-4.50%": 50.4,
                         "4.50%-4.75%": 5.8},
                 "mar": {"4.00%-4.25%": 20.5, "4.25%-4.50%": 46.9,
                         "4.50%-4.75%": 29.5, "4.75%-5.00%": 3.1}}
    check("cumulative Mar tail falls 69.0 -> 32.6 on the modal flip",
          _hike_pct("mar", nov10_pre, (3.75, 4.00), "dec") == 69.0
          and _hike_pct("mar", nov10_t2m, (3.75, 4.00), "dec") == 32.6)
    check("expected Mar step is flat 13.29 -> 13.30bp (no Mar move)",
          _incremental_bps(nov10_pre, (3.75, 4.00), "dec")["mar"] == 13.29
          and _incremental_bps(nov10_t2m, (3.75, 4.00), "dec")["mar"]
          == 13.30)
    check("expected Jan step pre is 9.19bp, T+2m is 12.63bp",
          _incremental_bps(nov10_pre, (3.75, 4.00), "dec")["jan"] == 9.19
          and _incremental_bps(nov10_t2m, (3.75, 4.00), "dec")["jan"]
          == 12.63)
    # Freshness is PER CONTRACT over the whole strip: anchored to the
    # WINDOW's bar floor (the 5m floor of the window time minus 1s — a
    # window on an exact 5m boundary takes the bar CLOSING by the
    # window). t120m at 10:30 rests on the [10:25, 10:30) bar; t2m at
    # 08:32 on the [08:30, 08:35) bar. Returns (fresh, note, quiet).
    check("bar floor of 10:30 is 10:25 (boundary takes the closing bar)",
          _bar_floor(datetime(2026, 11, 10, 10, 30, tzinfo=ET))
          == datetime(2026, 11, 10, 10, 25, tzinfo=ET))
    check("bar floor of 08:32 is 08:30",
          _bar_floor(datetime(2026, 11, 10, 8, 32, tzinfo=ET))
          == datetime(2026, 11, 10, 8, 30, tzinfo=ET))
    at = datetime(2026, 11, 10, 8, 32, tzinfo=ET)
    full_0830 = {m: "2026-11-10T08:30:00-05:00" for m in ALL_MONTHS}
    full_0825 = {m: "2026-11-10T08:25:00-05:00" for m in ALL_MONTHS}
    check("fresh when every contract's bar is 08:30 and now is 08:50",
          _freshness(full_0830,
                     {m: "2026-11-10T08:35:00-05:00"
                      for m in ALL_MONTHS}, at,
                     datetime(2026, 11, 10, 8, 50, tzinfo=ET))
          == (True, None, []))
    # Per-contract head rule (BLOCKER 3): one contract's head past the
    # floor does NOT close another contract's floor bar. APR 27's head
    # is past the floor but JAN 27's is not, and now is before
    # floor+30 — the window is not fresh.
    check("one contract's head past the floor does not close another's",
          _freshness(full_0830,
                     {"APR 27": "2026-11-10T08:35:00-05:00",
                      "NOV 26": "2026-11-10T08:30:00-05:00",
                      "JAN 27": "2026-11-10T08:30:00-05:00",
                      "FEB 27": "2026-11-10T08:30:00-05:00",
                      "MAY 27": "2026-11-10T08:30:00-05:00"}, at,
                     datetime(2026, 11, 10, 8, 50, tzinfo=ET))[0] is False)
    # A missing head proves nothing: with no heads at all and now
    # before floor+30, the floor bar may still be ingesting.
    check("missing heads do not clear the floor bar",
          _freshness(full_0830, {}, at,
                     datetime(2026, 11, 10, 8, 50, tzinfo=ET))[0] is False)
    # Wall-clock alone NEVER clears a bar (v11 BLOCKER 1): with no
    # heads at all the feed has not advanced past the floor, so the
    # floor bar may still be ingesting (or the feed stalled) — the
    # window stays pending however late it is.
    check("now >= floor+30 does NOT clear the bar without feed advance",
          _freshness(full_0830, {}, at,
                     datetime(2026, 11, 10, 9, 0, tzinfo=ET))[0] is False)
    # With the feed advanced (one required head a full bar past the
    # floor) + 30 min, the floor bar is closed for every contract.
    check("feed advanced + 30 min clears the floor bar",
          _freshness(full_0830,
                     {**{m: "2026-11-10T08:30:00-05:00"
                         for m in ALL_MONTHS},
                      "JAN 27": "2026-11-10T08:35:00-05:00"}, at,
                     datetime(2026, 11, 10, 9, 0, tzinfo=ET))
          == (True, None, []))
    # Stall scenario (BLOCKER 1): JAN 27 is 30 min behind FEB 27
    # (08:00 vs 08:30) and NO head is past the floor, so the feed has
    # not advanced — the window stays pending however late it is
    # (a head at the floor is not advancement).
    stalled = dict(full_0830)
    stalled["JAN 27"] = "2026-11-10T08:00:00-05:00"
    check("a stalled contract with no head past the floor stays pending",
          _freshness(stalled, dict(stalled), at,
                     datetime(2026, 11, 10, 9, 15, tzinfo=ET))[0] is False)
    # One fast contract must NOT rescue a lagging one (BLOCKER 1): APR 27
    # at 08:30 does not make JAN 27's 08:25 bar fresh.
    lagging_jan = dict(full_0830)
    lagging_jan["JAN 27"] = "2026-11-10T08:25:00-05:00"
    check("a lagging JAN 27 blocks freshness even with APR 27 at 08:30",
          _freshness(lagging_jan, {}, at,
                     datetime(2026, 11, 10, 8, 50, tzinfo=ET))[0] is False)
    # A thin leg's older bar is rescued by ITS OWN head, not the strip's.
    thin_apr = dict(full_0830)
    thin_apr["APR 27"] = "2026-11-10T08:25:00-05:00"
    # A head-rescued contract is quiet in the same sense (no trade
    # in the window's bar, last trade stands) — it is named in
    # quiet_legs so the passthrough caveat labels it (v9 MINOR 6).
    check("a thin leg's older bar is rescued by its own head",
          _freshness(thin_apr,
                     {"APR 27": "2026-11-10T08:35:00-05:00",
                      "NOV 26": "2026-11-10T08:35:00-05:00",
                      "JAN 27": "2026-11-10T08:35:00-05:00",
                      "FEB 27": "2026-11-10T08:35:00-05:00",
                      "MAY 27": "2026-11-10T08:35:00-05:00"}, at,
                     datetime(2026, 11, 10, 8, 50, tzinfo=ET))
          == (True, "quiet window: no trades in the window's bar for "
                    "APR 27; last-trade prices (see bar_ts)", ["APR 27"]))
    check("not fresh mid-bar (now 08:41, bar floor 08:30 + 15m = 08:45)",
          _freshness(full_0830, {}, at,
                     datetime(2026, 11, 10, 8, 41, tzinfo=ET))[0] is False)
    check("not fresh when the feed is behind (all bars 08:15)",
          _freshness({m: "2026-11-10T08:15:00-05:00"
                      for m in ALL_MONTHS}, {},
                     datetime(2026, 11, 10, 8, 29, tzinfo=ET),
                     datetime(2026, 11, 10, 8, 50, tzinfo=ET))[0] is False)
    check("empty bar_ts is not fresh",
          _freshness({}, {}, at,
                     datetime(2026, 11, 10, 8, 50, tzinfo=ET))
          == (False, "no bars served", []))
    check("a missing contract is not fresh",
          _freshness({m: v for m, v in full_0830.items()
                      if m != "APR 27"}, {}, at,
                     datetime(2026, 11, 10, 8, 50, tzinfo=ET))[0] is False)
    # An INERT contract missing from the strip does not block
    # freshness: DEC 26 and MAR 27 move no distribution.
    check("a missing inert contract (DEC 26) does not block freshness",
          _freshness({**full_0830, "DEC 26": None},
                     {m: "2026-11-10T08:35:00-05:00"
                      for m in ALL_MONTHS}, at,
                     datetime(2026, 11, 10, 8, 50, tzinfo=ET))[0] is True)
    # A settled contract missing from bar_ts does not block freshness
    # either: Yahoo stops serving an expired symbol once delisted.
    # NOV 26 with an ancient bar does not block (v10 MINOR 3):
    # its price is pinned to EFFR, so a bar of any age stands. This is
    # the core-pce-oct (Nov 25) case — an untraded NOV 26 overnight
    # used to wedge the pre window for 2h.
    check("an ancient NOV 26 bar does not block freshness",
          _freshness({**full_0830,
                      "NOV 26": "2026-11-10T03:00:00-05:00"},
                     {m: "2026-11-10T08:35:00-05:00"
                      for m in ALL_MONTHS}, at,
                     datetime(2026, 11, 10, 8, 50, tzinfo=ET))[0] is True)
    check("a missing settled contract does not block freshness",
          _freshness({m: v for m, v in full_0830.items()
                      if m != "NOV 26"},
                     {m: "2026-11-10T08:35:00-05:00"
                      for m in ALL_MONTHS}, at,
                     datetime(2026, 11, 10, 8, 50, tzinfo=ET),
                     settled=("NOV 26",))[0] is True)
    # Quiet window: no contract traded in the window's bar, but every
    # head proves Yahoo has caught up — fresh, no quiet escape needed.
    # NOV 26 is always current (v10 MINOR 3), so it never appears
    # in quiet_legs — the quiet set is JAN/FEB/APR/MAY only.
    check("quiet window rescued by the feed heads",
          _freshness(full_0825,
                     {m: "2026-11-10T08:35:00-05:00"
                      for m in ALL_MONTHS}, at,
                     datetime(2026, 11, 10, 8, 50, tzinfo=ET))
          == (True, "quiet window: no trades in the window's bar for "
                    "JAN 27, FEB 27, APR 27, MAY 27; "
                    "last-trade prices (see bar_ts)",
                    ["JAN 27", "FEB 27", "APR 27", "MAY 27"]))
    check("heads BEHIND the floor do not rescue the window",
          _freshness(full_0825, dict(full_0825), at,
                     datetime(2026, 11, 10, 8, 50, tzinfo=ET))[0]
          is False)
    # Quiet escape: 2h past the floor with no head advance, the
    # contracts are genuinely quiet — fresh, named in quiet_legs.
    # The quiet escape needs the FEED caught up (v8 BLOCKER 2): one
    # contract's head past the floor (JAN 27 at 08:35) proves Yahoo
    # served past the floor, so the other contracts' 08:25 bars are
    # genuinely quiet, not a lagging feed. (JAN itself is current via
    # the head-rescue, not quiet.) Heads stuck AT the bars (08:25)
    # mean the feed is behind — no quiet escape, however late it is.
    check("quiet escape after QUIET_MIN names every quiet contract",
          _freshness(full_0825,
                     {**{m: "2026-11-10T08:25:00-05:00"
                         for m in ALL_MONTHS},
                      "JAN 27": "2026-11-10T08:35:00-05:00"}, at,
                     datetime(2026, 11, 10, 10, 35, tzinfo=ET))
          == (True, "quiet window: no trades in the window's bar for "
                    "JAN 27, FEB 27, APR 27, MAY 27; "
                    "last-trade prices (see bar_ts)",
                    ["JAN 27", "FEB 27", "APR 27", "MAY 27"]))
    check("a lagging feed is never mistaken for quiet contracts",
          _freshness(full_0825, dict(full_0825), at,
                     datetime(2026, 11, 10, 10, 35, tzinfo=ET))[0]
          is False)
    # Head rule: the bar is complete by time (now >= floor+15) but the
    # feed has not served a bar PAST the floor and 30 min have not
    # passed — the floor bar may still be ingesting, not fresh.
    check("not fresh when the feed has not served a bar past the floor",
          _freshness(full_0830, dict(full_0830), at,
                     datetime(2026, 11, 10, 8, 46, tzinfo=ET))[0] is False)
    # Heads AT the floor (no head past it) do not prove the feed
    # advanced, so 30 min alone does not clear the bar (v11 BLOCKER 1).
    check("heads at the floor do not clear the bar at floor+30",
          _freshness(full_0830, dict(full_0830), at,
                     datetime(2026, 11, 10, 9, 0, tzinfo=ET))[0] is False)
    # Settled exemption: on Dec 10 the NOV 26 bar is Nov 30 (frozen)
    # and DEC 26 is Dec 9 (decided). Both are current — NOV 26 is
    # always current (the pinned anchor) and DEC 26 is not an
    # ACTIVE_MONTH — so the window is fresh with or without the
    # settled list. The settled list matters for the MISSING check: a
    # settled contract absent from bar_ts entirely is not an error.
    dec10 = datetime(2026, 12, 10, 8, 32, tzinfo=ET)
    dec10_bars = {"NOV 26": "2026-11-30T16:00:00-05:00",
                  "DEC 26": "2026-12-09T16:00:00-05:00",
                  "JAN 27": "2026-12-10T08:30:00-05:00",
                  "FEB 27": "2026-12-10T08:30:00-05:00",
                  "APR 27": "2026-12-10T08:30:00-05:00",
                  "MAY 27": "2026-12-10T08:30:00-05:00"}
    # now is 09:05 (floor+35) and JAN 27's head is 08:35 (a full bar
    # past the floor), so the feed advanced and the floor bar is closed
    # for every contract — including the settled NOV 26/DEC 26 bars.
    check("settled contracts are current (Dec 10 window is fresh)",
          _freshness(dec10_bars,
                     {**dict(dec10_bars),
                      "JAN 27": "2026-12-10T08:35:00-05:00"}, dec10,
                     datetime(2026, 12, 10, 9, 5, tzinfo=ET),
                     settled=("NOV 26", "DEC 26"))[0] is True)
    # Without the settled list the Dec 10 window is STILL fresh
    # (see above) — the settled list gates only the missing check.
    check("the Dec 10 window is fresh without the settled list",
          _freshness(dec10_bars,
                     {**dict(dec10_bars),
                      "JAN 27": "2026-12-10T08:35:00-05:00"}, dec10,
                     datetime(2026, 12, 10, 9, 5, tzinfo=ET))[0] is True)
    # Post-print: freshness judges the FEED only, so a window whose
    # contracts never traded after the release is still fresh when the
    # feed is caught up (heads past the floor) — the staleness is
    # recorded in stale_legs and blocks only the meetings that need
    # those contracts (see the _stale_legs checks below). The min_bar
    # gate used to wedge the whole window here; that was BLOCKER 1.
    check("post-print window with no post-release trade is fresh (the "
          "feed is caught up; staleness is per-meeting)",
          _freshness(full_0825,
                     {m: "2026-11-10T08:35:00-05:00"
                      for m in ALL_MONTHS}, at,
                     datetime(2026, 11, 10, 10, 35, tzinfo=ET))
          == (True, "quiet window: no trades in the window's bar for "
                    "JAN 27, FEB 27, APR 27, MAY 27; "
                    "last-trade prices (see bar_ts)",
                    ["JAN 27", "FEB 27", "APR 27", "MAY 27"]))
    check("post-print window with all bars at 08:30 is fresh",
          _freshness(full_0830,
                     {m: "2026-11-10T08:35:00-05:00"
                      for m in ALL_MONTHS}, at,
                     datetime(2026, 11, 10, 8, 50, tzinfo=ET))
          == (True, None, []))
    # _stale_legs: contracts whose last bar predates the release.
    # Settled, inert, and NOV 26 (the print-insensitive anchor) are
    # never stale.
    check("_stale_legs lists pre-release bars, except settled/inert/NOV 26",
          _stale_legs({**full_0825, "DEC 26": "2026-11-10T08:20:00-05:00",
                       "MAR 27": "2026-11-10T08:20:00-05:00"},
                      datetime(2026, 11, 10, 8, 30, tzinfo=ET),
                      {"NOV 26"}, {"DEC 26", "MAR 27"})
          == ["APR 27", "FEB 27", "JAN 27", "MAY 27"])
    check("_stale_legs is empty for a pre window (no min_bar_et)",
          _stale_legs(full_0825, None, set(), set()) == [])

    # Range-suspect tripwire: EFFR outside the stated range.
    check("EFFR above the range top is suspect",
          _range_suspect(4.13, (3.75, 4.00)) is True)
    check("EFFR inside the range is not suspect",
          _range_suspect(3.88, (3.75, 4.00)) is False)
    check("missing EFFR is not suspect",
          _range_suspect(None, (3.75, 4.00)) is False)
    # Timing guards. The pre window is [T-5m, T): a read up to 5 min
    # before the release is still a pre-print baseline — inside the
    # grace it is a PERMITTED on-time read, NOT early (v12 BLOCKER 1:
    # flagging it early bricked scoring for the release); a read
    # earlier than that refuses without --force.
    check("pre at T-2m is inside the grace (not early, not refused)",
          _check_early("cpi-oct", "pre",
                       datetime(2026, 11, 10, 8, 28, tzinfo=ET),
                       False) is False)
    try:
        _check_early("cpi-oct", "pre",
                     datetime(2026, 11, 10, 8, 24, tzinfo=ET), False)
        check("pre at T-6m refuses without --force", False)
    except SystemExit:
        check("pre at T-6m refuses without --force", True)
    check("pre at T-1m is on time",
          _check_early("cpi-oct", "pre",
                       datetime(2026, 11, 10, 8, 29, tzinfo=ET),
                       False) is False)
    try:
        _check_early("cpi-oct", "t2m",
                     datetime(2026, 11, 10, 8, 31, 30, tzinfo=ET), False)
        check("t2m at T+61s refuses without --force", False)
    except SystemExit:
        check("t2m at T+61s refuses without --force", True)
    check("t2m at T+61s with --force is flagged early",
          _check_early("cpi-oct", "t2m",
                       datetime(2026, 11, 10, 8, 31, 30, tzinfo=ET),
                       True) is True)
    # _bench_at (v15 BLOCKER 1): once a post-print bar has closed,
    # anchor to its boundary (at_et-1s then selects the last closed
    # bar); before that, the raw read time stands (in-progress bar).
    check("_bench_at anchors a t120m read to the last closed bar",
          _bench_at("fomc-dec", "t120m",
                    datetime(2026, 12, 9, 16, 0, 2, tzinfo=ET))
          == datetime(2026, 12, 9, 16, 0, tzinfo=ET)
          and _bench_at("cpi-oct", "t120m",
                        datetime(2026, 11, 10, 10, 42, 10, tzinfo=ET))
          == datetime(2026, 11, 10, 10, 40, tzinfo=ET)
          and _bench_at("cpi-oct", "t2m",
                        datetime(2026, 11, 10, 8, 36, 15, tzinfo=ET))
          == datetime(2026, 11, 10, 8, 35, tzinfo=ET))
    # _bench_at early fallback (v16-delta BLOCKER 1): a read that
    # started before the window opened anchors to the window time,
    # not the (pre-release) read time.
    check("_bench_at falls back to window_dt for an early read",
          _bench_at("cpi-oct", "t2m",
                    datetime(2026, 11, 10, 8, 0, tzinfo=ET))
          == datetime(2026, 11, 10, 8, 32, tzinfo=ET)
          and _bench_at("cpi-oct", "t120m",
                        datetime(2026, 11, 10, 8, 30, 0, 500000,
                                 tzinfo=ET))
          == datetime(2026, 11, 10, 10, 30, tzinfo=ET))
    # _legs_read_dt rejects naive strings; _bench_at normalizes to ET
    # (v16-delta MINOR 2).
    check("_legs_read_dt rejects a naive ISO string",
          _legs_read_dt({"legs_read_ts": "2026-12-09T14:06:00"}) is None
          and _legs_read_dt({"legs_read_ts":
                             "2026-12-09T14:06:00-05:00"}) is not None)
    # .isoformat() checks both instant and ET offset
    # (datetime.__eq__ ignores tzinfo). 08:33 ET exercises the
    # raw-return path (floor 08:30 < 08:35); 08:36 ET exercises the
    # floored-bar path (floor 08:35) — both must return ET.
    check("_bench_at normalizes a UTC input to ET",
          _bench_at("cpi-oct", "t2m",
                    datetime(2026, 11, 10, 13, 33, tzinfo=timezone.utc))
          .isoformat() == "2026-11-10T08:33:00-05:00"
          and _bench_at("cpi-oct", "t2m",
                        datetime(2026, 11, 10, 13, 36,
                                 tzinfo=timezone.utc))
          .isoformat() == "2026-11-10T08:35:00-05:00")
    try:
        _bench_at("cpi-oct", "t2m", datetime(2026, 11, 10, 8, 33))
        _naive_raised = False
    except ValueError as exc:
        _naive_raised = "naive" in str(exc)
    check("_bench_at raises ValueError on a naive legs_read_dt",
          _naive_raised)
    check("_bench_at keeps the raw time before any bar closed",
          _bench_at("cpi-oct", "t2m",
                    datetime(2026, 11, 10, 8, 32, tzinfo=ET))
          == datetime(2026, 11, 10, 8, 32, tzinfo=ET)
          and _bench_at("cpi-oct", "pre",
                        datetime(2026, 11, 10, 8, 28, tzinfo=ET))
          == datetime(2026, 11, 10, 8, 29, tzinfo=ET)
          and _bench_at("cpi-oct", "t2m", None)
          == datetime(2026, 11, 10, 8, 32, tzinfo=ET))
    check("t2m on time is not flagged early",
          _check_early("cpi-oct", "t2m",
                       datetime(2026, 11, 10, 8, 32, tzinfo=ET),
                       False) is False)
    try:
        _check_late("cpi-oct", "pre",
                    datetime(2026, 11, 10, 8, 30, 30, tzinfo=ET))
        check("pre completing after the release refuses", False)
    except SystemExit:
        check("pre completing after the release refuses", True)
    check("pre completing at 08:29:30 is fine (lag 0.5)",
          _check_late("cpi-oct", "pre",
                      datetime(2026, 11, 10, 8, 29, 30, tzinfo=ET)) == 0.5)
    try:
        _check_late("cpi-oct", "t2m",
                    datetime(2026, 11, 10, 8, 45, tzinfo=ET))
        check("t2m completing 13 min late refuses", False)
    except SystemExit:
        check("t2m completing 13 min late refuses", True)
    check("t2m completing 4 min late is fine",
          _check_late("cpi-oct", "t2m",
                      datetime(2026, 11, 10, 8, 36, tzinfo=ET)) == 4.0)
    try:
        _check_late("cpi-oct", "t2m",
                    datetime(2026, 11, 10, 8, 38, tzinfo=ET))
        check("t2m completing 6 min late refuses", False)
    except SystemExit:
        check("t2m completing 6 min late refuses", True)
    try:
        _check_late("cpi-oct", "t120m",
                    datetime(2026, 11, 10, 11, 5, tzinfo=ET))
        check("t120m completing 35 min late refuses", False)
    except SystemExit:
        check("t120m completing 35 min late refuses", True)
    # Dust gate: a 1c/99c stub book is not a quote.
    dust = _leg_quote("KXFEDDECISION-27JAN-H25",
                      "2026-11-10T13:32:00+00:00", 1, 99)
    check("1c/99c dust records spread 98, mid None, flagged",
          dust["mid_c"] is None and dust["spread_c"] == 98
          and dust["spread_too_wide"] is True
          and dust["two_sided"] is True)
    tight = _leg_quote("KXFEDDECISION-27JAN-H25",
                       "2026-11-10T13:32:00+00:00", 20, 24)
    check("20c/24c book records mid 22.0, spread 4",
          tight["mid_c"] == 22.0 and tight["spread_c"] == 4
          and tight["spread_too_wide"] is False)
    check("30c spread is the widest scored quote",
          _leg_quote("T", "ts", 10, 40)["mid_c"] == 25.0)
    check("31c spread is dust",
          _leg_quote("T", "ts", 10, 41)["mid_c"] is None)
    check("one-sided book is mid None",
          _leg_quote("T", "ts", 20, None)["mid_c"] is None)
    crossed = _leg_quote("T", "ts", 50, 49)
    check("crossed book (bid 50 > ask 49) is mid None, flagged crossed",
          crossed["mid_c"] is None and crossed["crossed"] is True
          and crossed["spread_c"] == -1)
    # _leg_meeting reads the meeting off a Fed ticker; anything else
    # has no meeting (the caller falls back to --benchmark-leg). Only
    # the three H25 decision legs are supported: the year is part of
    # the match and only H25 is scored on the +25bp denominator.
    # Unsupported Fed legs return their raw token so passthroughs
    # blocks them instead of silently scoring them on the fallback.
    check("_leg_meeting reads dec/jan/mar off the ticker",
          _leg_meeting("KXFEDDECISION-26DEC-H25") == "dec"
          and _leg_meeting("KXFEDDECISION-27JAN-H25") == "jan"
          and _leg_meeting("KXFEDDECISION-27MAR-H25") == "mar"
          and _leg_meeting("KXBTCD-26NOV20-T65000") is None)
    check("_leg_meeting returns the raw token for unsupported Fed legs",
          _leg_meeting("KXFEDDECISION-27DEC-H25") == "27DEC-H25"
          and _leg_meeting("KXFEDDECISION-27MAY-H25") == "27MAY-H25"
          and _leg_meeting("KXFEDDECISION-27JAN-H0") == "27JAN-H0"
          and _leg_meeting("KXFEDDECISION-27JAN-C25") == "27JAN-C25"
          and _leg_meeting("KXFEDDECISION-27JAN-H26") == "27JAN-H26"
          and _leg_meeting("KXFED-27MAR-T4.25") == "27MAR-rate")
    # Unrecognized KXFED* tickers (chair, cut, a strike with "."/"-")
    # return the raw ticker — NOT None — so passthroughs blocks them
    # instead of scoring them through the non-Fed fallback (MINOR 3).
    check("_leg_meeting fallthrough returns the raw KXFED* token",
          _leg_meeting("KXFEDCHAIR-27JAN") == "KXFEDCHAIR-27JAN"
          and _leg_meeting("KXFEDCUT-26DEC-B10") == "KXFEDCUT-26DEC-B10"
          and _leg_meeting("KXFEDDECISION-27JAN-H25.5")
              == "KXFEDDECISION-27JAN-H25.5")
    # _failed_legs_fatal (MINOR 2): a live Fed leg failing is fatal
    # (row refused, window retryable); a decided dec leg once the
    # front is jan, a non-Fed leg, or an unsupported Fed token is
    # tolerable (row written, failed leg marked).
    check("_failed_legs_fatal: live Fed fatal, decided/non-Fed tolerable",
          _failed_legs_fatal(["KXFEDDECISION-27JAN-H25"], False) is True
          and _failed_legs_fatal(["KXFEDDECISION-27JAN-H25"], True)
              is True
          and _failed_legs_fatal(["KXFEDDECISION-26DEC-H25"], False)
              is True
          # fomc-dec t2m (14:02, after the decision): a failed 26DEC
          # fetch is tolerable — it must not drop the 27JAN/27MAR
          # capture (v12 BLOCKER 2).
          and _failed_legs_fatal(["KXFEDDECISION-26DEC-H25"], True)
              is False
          and _failed_legs_fatal(["KXBTCD-26NOV20-T65000"], False)
              is False
          # A typo'd Fed ticker is fatal (v14 MINOR 1): it must
          # not silently lock the window without 27JAN.
          and _failed_legs_fatal(["KXFEDDECISION-27JNA-H25"], False)
              is True
          and _failed_legs_fatal(["KXFEDCHAIR-27JAN"], False) is True
          and _failed_legs_fatal([], False) is False)
    # _normalize_legs (MINOR 3): strips, uppercases, dedupes, and
    # rejects an empty ticker instead of fetching ''.
    check("_normalize_legs strips, uppercases, dedupes",
          _normalize_legs([" kxfeddecision-27jan-h25 ",
                           "KXFEDDECISION-27JAN-H25",
                           "kxbtcd-26nov20-t65000"])
          == ["KXFEDDECISION-27JAN-H25", "KXBTCD-26NOV20-T65000"])
    try:
        _normalize_legs(["KXFEDDECISION-27JAN-H25", " "])
        _norm_raised = False
    except ValueError:
        _norm_raised = True
    check("_normalize_legs rejects an empty ticker", _norm_raised)
    # _range_changed: a tuple row and a list row with the same values
    # are the same range; a missing range is not a change.
    check("_range_changed is False for tuple vs identical list",
          _range_changed({"current_range": (3.75, 4.00)},
                         {"current_range": [3.75, 4.00]}) is False)
    check("_range_changed is False when a range is missing",
          _range_changed({"current_range": None},
                         {"current_range": [3.75, 4.00]}) is False)
    check("_range_changed is True when the ranges differ",
          _range_changed({"current_range": [3.75, 4.00]},
                         {"current_range": [4.00, 4.25]}) is True)
    # Pass-through on the incremental (Nov 10 fixture numbers,
    # NORMALIZED): pre incr dec 24.32 / jan 9.19 / mar 13.29 ->
    # t2m dec 27.87 / jan 12.63 / mar 13.30. Each Fed leg scores
    # against ITS OWN meeting: the Jan leg moves 15.5c on a 3.44bp
    # (13.76pp unrounded) Jan step -> ratio 1.126; the BTC leg
    # falls back to Jan -> 0.291. The Dec leg is BLOCKED by the H25
    # tail guard (its mean step crossed +25bp: the exact +25bp
    # probability fell 97.3 -> 88.5 while the incremental rose
    # 14.2pp); the Mar leg is SKIPPED (its step moved 0.01bp, below
    # the 0.5bp noise floor) and the note names both.
    def _bench(probs, incr, stale=(), current_range=(3.75, 4.00),
               bar_ts=None, at_et=None, quiet=(), range_suspect=False,
               strip=None):
        out = {"kind": "zq_intraday_5m", "current_range": current_range,
               "meetings": probs, "stale_legs": list(stale),
               "incremental_bps": incr, "bar_ts": bar_ts or {},
               "at_et": at_et, "quiet_legs": list(quiet),
               "range_suspect": range_suspect}
        if strip is not None:
            out["strip"] = strip
        return out
    pre = {"legs": [{"ticker": "KXFEDDECISION-26DEC-H25", "mid_c": 50.0},
                    {"ticker": "KXFEDDECISION-27JAN-H25", "mid_c": 20.0},
                    {"ticker": "KXFEDDECISION-27MAR-H25", "mid_c": 36.0},
                    {"ticker": "KXBTCD-26NOV20-T65000", "mid_c": 10.0}],
           "benchmark": _bench(nov10_pre,
                               {"dec": 24.32, "jan": 9.19, "mar": 13.29})}
    row = {"legs": [{"ticker": "KXFEDDECISION-26DEC-H25", "mid_c": 55.0},
                    {"ticker": "KXFEDDECISION-27JAN-H25", "mid_c": 35.5},
                    {"ticker": "KXFEDDECISION-27MAR-H25", "mid_c": 38.0},
                    {"ticker": "KXBTCD-26NOV20-T65000", "mid_c": 14.0}],
           "benchmark": _bench(nov10_t2m,
                               {"dec": 27.87, "jan": 12.63, "mar": 13.30})}
    pts, note = passthroughs(pre, row, "jan")
    # A forced-early row pairs Kalshi quotes with a ZQ benchmark from
    # a different time — it is not scored, nor is a post window scored
    # against an early pre baseline (MINOR 1).
    check("forced-early rows are not scored",
          passthroughs(pre, {**row, "early": True}, "jan")
          == ([], "forced-early read — Kalshi quotes and the ZQ "
                    "benchmark are from different times; not scored")
          and passthroughs({**pre, "early": True}, row, "jan")
          == ([], "forced-early read — Kalshi quotes and the ZQ "
                    "benchmark are from different times; not scored"))
    check("per-leg pass-through: Jan 1.126, BTC on the Jan fallback "
          "0.291, Dec tail-blocked, Mar skipped and named",
          len(pts) == 2 and pts[0] == {
              "leg": "KXFEDDECISION-27JAN-H25",
              "benchmark_meeting": "jan", "d_kalshi_c": 15.5,
              "d_benchmark_bps": 3.44, "d_benchmark_pp": 13.8,
              "ratio": 1.126}
          and pts[1] == {"leg": "KXBTCD-26NOV20-T65000",
                         "benchmark_meeting": "jan", "d_kalshi_c": 4.0,
                         "d_benchmark_bps": 3.44, "d_benchmark_pp": 13.8,
                         "ratio": 0.291}
          and note == "KXFEDDECISION-26DEC-H25: H25 tail moved (exact "
                      "Δ-8.8pp vs incremental Δ14.2pp); the incremental "
                      "does not represent the binary's payoff; "
                      "KXFEDDECISION-27MAR-H25: benchmark move too "
                      "small to score")
    # The tail guard lets a Dec leg through when its step stays inside
    # [0, +25bp]: mean step 20.0 -> 22.5bp, P(+25) 80.0 -> 90.0,
    # Δ+10.0pp against an incremental Δ10.0pp — ratio 0.25.
    pts, note = passthroughs(
        {"legs": [{"ticker": "KXFEDDECISION-26DEC-H25", "mid_c": 50.0}],
         "benchmark": _bench({}, {"dec": 20.0, "jan": 9.19,
                                  "mar": 13.29})},
        {"legs": [{"ticker": "KXFEDDECISION-26DEC-H25", "mid_c": 52.5}],
         "benchmark": _bench({}, {"dec": 22.5, "jan": 12.63,
                                  "mar": 13.30})}, "jan")
    check("Dec leg scores through the tail guard inside [0, +25bp]",
          pts == [{"leg": "KXFEDDECISION-26DEC-H25",
                   "benchmark_meeting": "dec", "d_kalshi_c": 2.5,
                   "d_benchmark_bps": 2.5, "d_benchmark_pp": 10.0,
                   "ratio": 0.25}] and note is None)
    # The tail guard is sign + relative, not a flat 5pp bar
    # (BLOCKER 2): a flat bar lets wrong-sign ratios through for small
    # moves. Each case is a Dec leg whose step stays in the tail/cut
    # regime (or straddles +25bp) while the incremental moves.
    def _guard_case(pre_step, post_step):
        return passthroughs(
            {"legs": [{"ticker": "KXFEDDECISION-26DEC-H25", "mid_c": 50.0}],
             "benchmark": _bench({}, {"dec": pre_step, "jan": 9.19,
                                      "mar": 13.29})},
            {"legs": [{"ticker": "KXFEDDECISION-26DEC-H25", "mid_c": 52.0}],
             "benchmark": _bench({}, {"dec": post_step, "jan": 12.63,
                                      "mar": 13.30})}, "jan")
    # Above +25bp the tent has slope -1: +0.58bp gives d_h25 = -2.3pp
    # against d_pp = +2.3pp — a wrong-sign ratio the flat 5pp bar
    # would have passed (|(-2.3) - 2.3| = 4.6 <= 5.0).
    check("guard blocks a wrong-sign small move above +25bp",
          _guard_case(26.52, 27.10)
          == ([], "KXFEDDECISION-26DEC-H25: H25 tail moved (exact "
                  "\u0394-2.3pp vs incremental \u03942.3pp); the "
                  "incremental does not represent the binary's payoff"))
    # Straddling +25bp: the binary did not move (d_h25 = 0) while the
    # mean moved +4.0pp.
    check("guard blocks a straddle of +25bp (binary flat, mean moved)",
          _guard_case(24.50, 25.50)
          == ([], "KXFEDDECISION-26DEC-H25: H25 tail moved (exact "
                  "\u03940.0pp vs incremental \u03944.0pp); the "
                  "incremental does not represent the binary's payoff"))
    # Cut regime: P(+25) is 0% throughout (d_h25 = 0) while the mean
    # moves +4.0pp.
    check("guard blocks a cut-regime move (binary 0% throughout)",
          _guard_case(-2.0, -1.0)
          == ([], "KXFEDDECISION-26DEC-H25: H25 tail moved (exact "
                  "\u03940.0pp vs incremental \u03944.0pp); the "
                  "incremental does not represent the binary's payoff"))
    # Relative divergence: 10 -> 30bp moves the exact +25bp
    # probability +40.0pp against an incremental +80.0pp — same sign,
    # but |40.0 - 80.0| = 40.0 > max(1.0, 25% of 80.0) = 20.0.
    check("guard blocks a same-sign relative divergence",
          _guard_case(10.0, 30.0)
          == ([], "KXFEDDECISION-26DEC-H25: H25 tail moved (exact "
                  "\u039440.0pp vs incremental \u039480.0pp); the "
                  "incremental does not represent the binary's payoff"))
    # A non-Fed leg scores THROUGH the guard: the Dec step moves
    # 24.32 -> 27.87bp (tail-blocked for a Fed H25 leg), but the BTC
    # leg is not a binary — the incremental is its benchmark.
    # d_kalshi 4.0c / 14.2pp = 0.282.
    pts, note = passthroughs(
        {"legs": [{"ticker": "KXBTCD-26NOV20-T65000", "mid_c": 10.0}],
         "benchmark": _bench(nov10_pre,
                             {"dec": 24.32, "jan": 9.19, "mar": 13.29})},
        {"legs": [{"ticker": "KXBTCD-26NOV20-T65000", "mid_c": 14.0}],
         "benchmark": _bench(nov10_t2m,
                             {"dec": 27.87, "jan": 12.63, "mar": 13.30})},
        "dec")
    check("non-Fed leg scores through the tail guard (ratio 0.282)",
          pts == [{"leg": "KXBTCD-26NOV20-T65000",
                   "benchmark_meeting": "dec", "d_kalshi_c": 4.0,
                   "d_benchmark_bps": 3.55, "d_benchmark_pp": 14.2,
                   "ratio": 0.282}] and note is None)
    # A stale contract blocks only the meetings whose incremental
    # needs it: APR 27 is only in mar's set, so a stale APR 27 blocks
    # the Mar leg alone — Jan and the BTC fallback still score (the
    # Dec leg is tail-blocked by the guard, as in the main fixture).
    pts, note = passthroughs(pre, {**row, "benchmark": _bench(
        nov10_t2m, {"dec": 27.87, "jan": 12.63, "mar": 13.30},
        stale=("APR 27",))}, "jan")
    check("stale APR 27 blocks Mar only",
          len(pts) == 2
          and pts[0]["leg"] == "KXFEDDECISION-27JAN-H25"
          and pts[1]["leg"] == "KXBTCD-26NOV20-T65000"
          and "KXFEDDECISION-27MAR-H25: benchmark contract did not "
              "trade post-print" in note)
    # A stale DEC 26 blocks nothing: DEC 26 is inert (its price moves
    # no distribution), so it is in no required set.
    pts, note = passthroughs(pre, {**row, "benchmark": _bench(
        nov10_t2m, {"dec": 27.87, "jan": 12.63, "mar": 13.30},
        stale=("DEC 26",))}, "jan")
    check("stale DEC 26 blocks nothing (inert contract)",
          len(pts) == 2
          and pts[0]["leg"] == "KXFEDDECISION-27JAN-H25"
          and "benchmark contract did not trade post-print" not in note)
    # A range change mid-release blocks the dec leg only (its
    # incremental is not range-invariant); jan/mar score through it.
    pts, note = passthroughs(pre, {**row, "benchmark": _bench(
        nov10_t2m, {"dec": 27.87, "jan": 12.63, "mar": 13.30},
        current_range=(4.00, 4.25))}, "jan")
    check("range change blocks Dec, Jan still scores",
          len(pts) == 2
          and pts[0]["leg"] == "KXFEDDECISION-27JAN-H25"
          and pts[1]["leg"] == "KXBTCD-26NOV20-T65000"
          and "KXFEDDECISION-26DEC-H25: current_range changed "
              "mid-release" in note)
    # A range change on a ~0bp dec move reports the range change,
    # not "benchmark move too small" (v14 MINOR 3): the dec range
    # checks run before the noise floor.
    pts, note = passthroughs(pre, {**row, "benchmark": _bench(
        nov10_t2m, {"dec": 24.40, "jan": 12.63, "mar": 13.30},
        current_range=(4.00, 4.25))}, "jan")
    check("range change on a ~0bp move names the range change",
          len(pts) == 2
          and pts[0]["leg"] == "KXFEDDECISION-27JAN-H25"
          and "KXFEDDECISION-26DEC-H25: current_range changed "
              "mid-release" in note
          and "KXFEDDECISION-26DEC-H25: benchmark move too small"
              not in note)
    # A non-Fed leg falls back to --benchmark-leg: with the fallback
    # mar it is skipped (the Mar step did not move).
    pts, note = passthroughs(
        {"legs": [{"ticker": "KXBTCD-26NOV20-T65000", "mid_c": 10.0}],
         "benchmark": pre["benchmark"]},
        {"legs": [{"ticker": "KXBTCD-26NOV20-T65000", "mid_c": 14.0}],
         "benchmark": row["benchmark"]}, "mar")
    check("non-Fed leg with a mar fallback is skipped (Mar step flat)",
          pts == []
          and note == "KXBTCD-26NOV20-T65000: benchmark move too small "
                      "to score")
    check("mixed benchmark kinds score nothing",
          passthroughs(pre, {**row, "benchmark": {
              "kind": "zq_intraday_pending",
              "incremental_bps": {"jan": 12.63}}}, "jan")[0] == [])
    # A pre row and a post row from different strips are never
    # subtracted (the Dec 10 switch changes the hike definition);
    # same-strip rows score exactly as strip-less rows do.
    check("mixed benchmark strips score nothing",
          passthroughs(
              {**pre, "benchmark": _bench(
                  nov10_pre, {"dec": 24.32, "jan": 9.19, "mar": 13.29},
                  strip="fedwatch_fallback")},
              {**row, "benchmark": _bench(
                  nov10_t2m, {"dec": 27.87, "jan": 12.63, "mar": 13.30},
                  strip="post_dec9")}, "jan")
          == ([], "benchmark strips differ (pre fedwatch_fallback "
                   "vs post post_dec9); not scored"))
    check("same-strip rows score as strip-less rows",
          passthroughs(
              {**pre, "benchmark": _bench(
                  nov10_pre, {"dec": 24.32, "jan": 9.19, "mar": 13.29},
                  strip="fedwatch_fallback")},
              {**row, "benchmark": _bench(
                  nov10_t2m, {"dec": 27.87, "jan": 12.63, "mar": 13.30},
                  strip="fedwatch_fallback")}, "jan")[0]
          == passthroughs(pre, row, "jan")[0])
    # A strip-less pre row (written before the strip field existed:
    # implicitly fedwatch_fallback) paired with a post_dec9 post
    # row scores nothing — the missing field defaults to the old
    # strip, it does not pass as compatible.
    check("strip-less pre vs post_dec9 post scores nothing",
          passthroughs(
              pre,
              {**row, "benchmark": _bench(
                  nov10_t2m, {"dec": 27.87, "jan": 12.63, "mar": 13.30},
                  strip="post_dec9")}, "jan")
          == ([], "benchmark strips differ (pre fedwatch_fallback "
                   "vs post post_dec9); not scored"))
    # _modal_lower is deterministic on an exact tie (lowest bucket
    # wins) and None on an unparseable label.
    check("_modal_lower breaks an exact tie toward the lowest bucket",
          _modal_lower({"4.00%-4.25%": 50.0, "4.25%-4.50%": 50.0}) == 4.0)
    check("_modal_lower returns None on an unparseable label",
          _modal_lower({"4.00%-4.25%": 50.0, "bogus": 50.0}) is None)
    # range_date is scoped to the decision date (MINOR 4): a Dec 9
    # pre-decision window uses Dec 8's range, but any earlier release
    # uses its own date's range (a blanket one-day shift would be
    # wrong if a release fell the day after a rate change). Stub the
    # fallback fetch and record the range_date it receives.
    seen = {}
    real_probs = fb.intraday_probs

    def _stub_probs(at_et, range_date=None):
        seen["range_date"] = range_date
        return {"meetings": [
            {"date": "2026-12-09", "probabilities": nov10_pre["dec"]},
            {"date": "2027-01-27", "probabilities": nov10_pre["jan"]},
            {"date": "2027-03-17", "probabilities": nov10_pre["mar"]}],
            "bar_ts": {m: "2026-11-10T08:30:00-05:00"
                       for m in ALL_MONTHS},
            "feed_head_ts": {m: "2026-11-10T08:35:00-05:00"
                             for m in ALL_MONTHS},
            "current_range": (3.75, 4.00), "effr": 4.0,
            "settled_legs": [], "inert_legs": ["DEC 26", "MAR 27"]}
    fb.intraday_probs = _stub_probs
    try:
        benchmark_at(datetime(2026, 11, 10, 8, 29, tzinfo=ET), "dec",
                     now_et=datetime(2026, 11, 10, 9, 15, tzinfo=ET))
        check("range_date is Nov 10 for the Nov 10 release",
              seen["range_date"] == date(2026, 11, 10))
        benchmark_at(datetime(2026, 12, 9, 13, 59, tzinfo=ET), "dec",
                     now_et=datetime(2026, 12, 9, 14, 45, tzinfo=ET))
        check("range_date is Dec 8 for the Dec 9 pre-decision window",
              seen["range_date"] == date(2026, 12, 8))
        benchmark_at(datetime(2026, 12, 9, 14, 1, tzinfo=ET), "jan",
                     now_et=datetime(2026, 12, 9, 14, 47, tzinfo=ET))
        check("range_date is Dec 9 after the Dec 9 decision",
              seen["range_date"] == date(2026, 12, 9))
        # A corrupt distribution stays pending (MINOR 1): the Jan
        # meeting's probabilities are None, so no jan incremental
        # exists — the benchmark must not finalize as
        # zq_intraday_5m with incremental None.
        def _corrupt_probs(at_et, range_date=None):
            out = _stub_probs(at_et, range_date=range_date)
            out["meetings"][1]["probabilities"] = None
            return out
        fb.intraday_probs = _corrupt_probs
        bench = benchmark_at(datetime(2026, 11, 10, 8, 29, tzinfo=ET),
                             "dec",
                             now_et=datetime(2026, 11, 10, 9, 15,
                                             tzinfo=ET))
        check("a corrupt distribution stays pending, not finalized",
              bench["kind"] == "zq_intraday_pending"
              and bench["incremental_bps"] is None
              and "no incremental for jan" in bench["note"])
        # A post-sunset zq9.intraday_probs raise degrades to pending
        # (MINOR 2): a Dec 10 window's benchmark must not crash the
        # read — it stays pending (never scored, never fabricated).
        def _sunset_probs(at_et, range_date=None):
            raise RuntimeError(
                "ZQ strip sunset: at_et is on or after the Jan 27, 2027 "
                "14:00 ET FOMC decision")
        real_zq9_probs = zq9.intraday_probs
        zq9.intraday_probs = _sunset_probs
        try:
            bench = benchmark_at(datetime(2026, 12, 10, 8, 29, tzinfo=ET),
                                 "jan",
                                 now_et=datetime(2026, 12, 10, 9, 15,
                                                 tzinfo=ET))
            check("a post-sunset strip failure stays pending, not a crash",
                  bench["kind"] == "zq_intraday_pending"
                  and "sunset" in bench["note"]
                  and bench["strip"] == "post_dec9")
        finally:
            zq9.intraday_probs = real_zq9_probs
        # A NaN in the strip degrades to pending HERE (BLOCKER 2),
        # not in _write_row after do_read spent the live capture.
        def _nan_probs(at_et, range_date=None):
            out = _stub_probs(at_et, range_date=range_date)
            out["meetings"][1]["probabilities"] = {
                **nov10_pre["jan"], "4.25%-4.50%": float("nan")}
            return out
        fb.intraday_probs = _nan_probs
        bench = benchmark_at(datetime(2026, 11, 10, 8, 29, tzinfo=ET),
                             "dec",
                             now_et=datetime(2026, 11, 10, 9, 15,
                                             tzinfo=ET))
        check("a NaN in the benchmark strip stays pending, not finalized",
              bench["kind"] == "zq_intraday_pending"
              and bench["incremental_bps"] is None
              and "Out of range float values" in bench["note"])
    finally:
        fb.intraday_probs = real_probs
    # Post-Dec-9 strip switch (SPR-004 workstream c, 2026-11-22): a
    # Dec 10 window reads the new strip — with its exact step hikes,
    # its Jan incremental against the post-decision range, and NOV 26
    # treated as settled (it is absent from the new strip's bar_ts).
    # The old strip must not be called for a Dec 10 window at all.
    seen_zq9 = {}
    real_zq9_probs = zq9.intraday_probs
    real_fb_probs = fb.intraday_probs

    def _stub_zq9_probs(at_et, range_date=None):
        seen_zq9["range_date"] = range_date
        return {"meetings": [
            {"date": "2027-01-27", "probabilities": {
                "3.75%-4.00%": 40.0, "4.00%-4.25%": 60.0}},
            {"date": "2027-03-17", "probabilities": {
                "4.00%-4.25%": 50.0, "4.25%-4.50%": 50.0}}],
            "jan27_hike": 57.4, "mar27_hike": 46.9,
            "bar_ts": {"DEC 26": "2026-12-09T16:00:00-05:00",
                       "JAN 27": "2026-12-10T08:30:00-05:00",
                       "FEB 27": "2026-12-10T08:30:00-05:00",
                       "MAR 27": None,
                       "APR 27": "2026-12-10T08:30:00-05:00",
                       "MAY 27": "2026-12-10T08:30:00-05:00"},
            "feed_head_ts": {"DEC 26": "2026-12-09T16:00:00-05:00",
                             "JAN 27": "2026-12-10T08:35:00-05:00",
                             "FEB 27": "2026-12-10T08:35:00-05:00",
                             "MAR 27": None,
                             "APR 27": "2026-12-10T08:35:00-05:00",
                             "MAY 27": "2026-12-10T08:35:00-05:00"},
            "current_range": (3.75, 4.00), "effr": 3.9,
            "settled_legs": [], "inert_legs": ["DEC 26", "MAR 27"]}

    def _fb_raiser(at_et, range_date=None):
        raise RuntimeError("old strip must not be called on Dec 10+")

    zq9.intraday_probs = _stub_zq9_probs
    fb.intraday_probs = _fb_raiser
    try:
        bench = benchmark_at(datetime(2026, 12, 10, 8, 29, tzinfo=ET),
                             "jan",
                             now_et=datetime(2026, 12, 10, 9, 15,
                                             tzinfo=ET))
        check("Dec 10 window reads the post-Dec-9 strip",
              bench["kind"] == "zq_intraday_5m"
              and bench["strip"] == "post_dec9"
              and seen_zq9["range_date"] == date(2026, 12, 10))
        check("Dec 10 Jan incremental is E[R_jan] - mid(range)",
              bench["incremental_bps"] == {"dec": None, "jan": 15.0,
                                           "mar": 22.5})
        check("Dec 10 hike_pct uses the strip's exact step hikes",
              bench["hike_pct"] == {"dec": None, "jan": 57.4,
                                    "mar": 46.9})
        check("Dec 10 window is fresh with NOV 26 absent (settled)",
              bench["settled_legs"] == ["NOV 26"])
        # A malformed strip (valid meetings, missing step hike) stays
        # pending instead of finalizing with a None hike.
        def _no_hike_probs(at_et, range_date=None):
            out = _stub_zq9_probs(at_et, range_date=range_date)
            out["jan27_hike"] = None
            return out
        zq9.intraday_probs = _no_hike_probs
        bench = benchmark_at(datetime(2026, 12, 10, 8, 29, tzinfo=ET),
                             "jan",
                             now_et=datetime(2026, 12, 10, 9, 15,
                                             tzinfo=ET))
        check("a missing step hike stays pending, not finalized",
              bench["kind"] == "zq_intraday_pending"
              and bench["hike_pct"] is None
              and bench["incremental_bps"] is None
              and "no step hike for jan" in bench["note"])
        # A boolean step hike (bool is an int subclass) is malformed
        # too, not 1.0%.
        def _bool_hike_probs(at_et, range_date=None):
            out = _stub_zq9_probs(at_et, range_date=range_date)
            out["jan27_hike"] = True
            return out
        zq9.intraday_probs = _bool_hike_probs
        bench = benchmark_at(datetime(2026, 12, 10, 8, 29, tzinfo=ET),
                             "jan",
                             now_et=datetime(2026, 12, 10, 9, 15,
                                             tzinfo=ET))
        check("a boolean step hike stays pending, not finalized",
              bench["kind"] == "zq_intraday_pending"
              and bench["hike_pct"] is None
              and "no step hike for jan" in bench["note"])
        # An out-of-range step hike (150%, or a negative bootstrap
        # artifact: _step_hike does not clamp) is malformed too,
        # not a probability.
        def _range_hike_probs(at_et, range_date=None):
            out = _stub_zq9_probs(at_et, range_date=range_date)
            out["jan27_hike"] = 150.0
            return out
        zq9.intraday_probs = _range_hike_probs
        bench = benchmark_at(datetime(2026, 12, 10, 8, 29, tzinfo=ET),
                             "jan",
                             now_et=datetime(2026, 12, 10, 9, 15,
                                             tzinfo=ET))
        check("an out-of-range step hike stays pending, not finalized",
              bench["kind"] == "zq_intraday_pending"
              and bench["hike_pct"] is None
              and "no step hike for jan" in bench["note"])
        # A malformed range (effr None, so _range_suspect returns
        # early without unpacking it) must not shift the Jan
        # incremental midpoint: it stays None and the benchmark
        # stays pending.
        def _bad_range_probs(at_et, range_date=None):
            out = _stub_zq9_probs(at_et, range_date=range_date)
            out["effr"] = None
            out["current_range"] = []
            return out
        zq9.intraday_probs = _bad_range_probs
        bench = benchmark_at(datetime(2026, 12, 10, 8, 29, tzinfo=ET),
                             "jan",
                             now_et=datetime(2026, 12, 10, 9, 15,
                                             tzinfo=ET))
        check("a malformed range stays pending, not a wrong midpoint",
              bench["kind"] == "zq_intraday_pending"
              and bench["incremental_bps"] is None
              and bench["strip"] == "post_dec9"
              and "current_range malformed" in bench["note"])
        # An inverted range (upper < lower) is malformed too, even
        # with two finite numbers in it.
        def _inverted_range_probs(at_et, range_date=None):
            out = _stub_zq9_probs(at_et, range_date=range_date)
            out["effr"] = None
            out["current_range"] = (4.00, 3.75)
            return out
        zq9.intraday_probs = _inverted_range_probs
        bench = benchmark_at(datetime(2026, 12, 10, 8, 29, tzinfo=ET),
                             "jan",
                             now_et=datetime(2026, 12, 10, 9, 15,
                                             tzinfo=ET))
        check("an inverted range stays pending, not a wrong midpoint",
              bench["kind"] == "zq_intraday_pending"
              and bench["incremental_bps"] is None
              and "current_range malformed" in bench["note"])
    finally:
        zq9.intraday_probs = real_zq9_probs
        fb.intraday_probs = real_fb_probs
    # Boundary: a Dec 9 post-decision window stays on the old strip.
    zq9_calls = []
    real_zq9_probs = zq9.intraday_probs
    real_fb_probs = fb.intraday_probs

    def _zq9_raiser(at_et, range_date=None):
        zq9_calls.append(at_et)
        raise RuntimeError("new strip must not be called pre-Dec-10")

    fb.intraday_probs = _stub_probs
    zq9.intraday_probs = _zq9_raiser
    try:
        bench = benchmark_at(datetime(2026, 12, 9, 14, 1, tzinfo=ET),
                             "jan",
                             now_et=datetime(2026, 12, 9, 14, 47,
                                             tzinfo=ET))
        check("a Dec 9 post-decision window stays on the old strip",
              bench["strip"] == "fedwatch_fallback"
              and not zq9_calls)
    finally:
        fb.intraday_probs = real_fb_probs
        zq9.intraday_probs = real_zq9_probs
    # do_refresh end-to-end (v13 BLOCKER 1): on fomc-dec the t2m/t120m
    # rows must NOT score the settled 26DEC leg. The guard would PASS
    # this strip (dec incremental 10 -> 15bp, step prob 40 -> 60%,
    # d_h25 = d_pp = +20pp), so a 26DEC entry in the passthrough proves
    # dec_decided was computed from the wrong window (the fetch loop's
    # leftover `window`, which ends on "pre" at 13:59 < 14:00).
    _real_out = OUT
    _real_probs2 = fb.intraday_probs
    try:
        with tempfile.TemporaryDirectory() as _td3:
            _out = Path(_td3) / "print_time_reads.jsonl"
            globals()["OUT"] = _out
            _dec_pre = {"3.75%-4.00%": 60.0, "4.00%-4.25%": 40.0}
            _dec_post = {"3.75%-4.00%": 40.0, "4.00%-4.25%": 60.0}
            _jan_pre = {"4.00%-4.25%": 100.0}
            _jan_post = {"4.00%-4.25%": 80.0, "4.25%-4.50%": 20.0}
            _mar = {"4.25%-4.50%": 100.0}
            _pre_bench = _bench(
                {"dec": _dec_pre, "jan": _jan_pre, "mar": _mar},
                {"dec": 10.0, "jan": 15.0, "mar": 25.0},
                bar_ts={m: "2026-12-09T13:55:00-05:00"
                        for m in ALL_MONTHS},
                at_et="2026-12-09T13:59:00-05:00")
            _legs_pre = [{"ticker": "KXFEDDECISION-26DEC-H25",
                          "mid_c": 50.0, "fetched_ok": True},
                         {"ticker": "KXFEDDECISION-27JAN-H25",
                          "mid_c": 20.0, "fetched_ok": True}]
            _legs_post = [{"ticker": "KXFEDDECISION-26DEC-H25",
                           "mid_c": 99.0, "fetched_ok": True},
                          {"ticker": "KXFEDDECISION-27JAN-H25",
                           "mid_c": 20.0, "fetched_ok": True}]
            _rows = [
                {"release": "fomc-dec", "window": "pre",
                 "benchmark_leg": "jan", "hypothesis": None,
                 "early": False, "legs": _legs_pre,
                 "benchmark": _pre_bench, "passthrough": [],
                 "passthrough_note": None,
                 "current_range_changed": False},
                {"release": "fomc-dec", "window": "t2m",
                 "benchmark_leg": "jan", "hypothesis": None,
                 "early": False,
                 "legs_read_ts": "2026-12-09T14:06:00-05:00",
                 "legs": _legs_post,
                 "benchmark": _pending_benchmark(
                     datetime(2026, 12, 9, 14, 2, tzinfo=ET), "dec",
                     "bar still in progress"),
                 "passthrough": [], "passthrough_note": None,
                 "current_range_changed": False},
                {"release": "fomc-dec", "window": "t2m",
                 "benchmark_leg": "jan", "hypothesis": None,
                 "early": False,
                 "legs_read_ts": "2026-12-09T14:11:00-05:00",
                 "legs": _legs_post,
                 "benchmark": _pending_benchmark(
                     datetime(2026, 12, 9, 14, 11, tzinfo=ET), "dec",
                     "bar still in progress"),
                 "passthrough": [], "passthrough_note": None,
                 "current_range_changed": False},
                {"release": "fomc-dec", "window": "t120m",
                 "benchmark_leg": "jan", "hypothesis": None,
                 "early": False, "legs": _legs_post,
                 "benchmark": _pending_benchmark(
                     datetime(2026, 12, 9, 16, 0, tzinfo=ET), "dec",
                     "bar still in progress"),
                 "passthrough": [], "passthrough_note": None,
                 "current_range_changed": False},
            ]
            _out.write_text("".join(
                json.dumps(r, allow_nan=False) + "\n" for r in _rows))

            def _refresh_stub(at_et, range_date=None):
                floor = _bar_floor(at_et)
                head = floor + timedelta(minutes=5)
                return {"meetings": [
                    {"date": "2026-12-09",
                     "probabilities": dict(_dec_post)},
                    {"date": "2027-01-27",
                     "probabilities": dict(_jan_post)},
                    {"date": "2027-03-17",
                     "probabilities": dict(_mar)}],
                    "bar_ts": {m: floor.isoformat()
                               for m in ALL_MONTHS},
                    "feed_head_ts": {m: head.isoformat()
                                     for m in ALL_MONTHS},
                    "current_range": (3.75, 4.00), "effr": 4.0,
                    "target_source": "fred",
                    "settled_legs": ["NOV 26"],
                    "inert_legs": ["DEC 26", "MAR 27"]}
            fb.intraday_probs = _refresh_stub
            _rc = do_refresh(
                "fomc-dec",
                now_et=datetime(2026, 12, 9, 17, 0, tzinfo=ET))
            _done = _load_rows(_out)
            _t2m = _find_row(_done, "fomc-dec", "t2m")
            _t120 = _find_row(_done, "fomc-dec", "t120m")
            check("do_refresh fills fomc-dec benchmarks (rc 0)",
                  _rc == 0
                  and _t2m["benchmark"]["kind"] == "zq_intraday_5m"
                  and _t120["benchmark"]["kind"] == "zq_intraday_5m")
            # _find_row returns the LATEST t2m row (14:11); the
            # anchoring check uses the 14:06 row by legs_read_ts.
            _t2m_by_ts = {r.get("legs_read_ts"): r for r in _done
                          if r.get("release") == "fomc-dec"
                          and r.get("window") == "t2m"}
            check("do_refresh anchors the t2m benchmark to legs_read_ts",
                  _t2m_by_ts["2026-12-09T14:06:00-05:00"]
                      ["benchmark"]["at_et"]
                  == "2026-12-09T14:05:00-05:00"
                  and _t2m_by_ts["2026-12-09T14:06:00-05:00"]
                      ["benchmark"]["bar_ts"]["JAN 27"]
                  == "2026-12-09T14:00:00-05:00")
            check("do_refresh does not score the settled 26DEC leg",
                  all(pt["leg"] != "KXFEDDECISION-26DEC-H25"
                      for pt in _t2m["passthrough"])
                  and all(pt["leg"] != "KXFEDDECISION-26DEC-H25"
                          for pt in _t120["passthrough"])
                  and "already decided" in (_t2m["passthrough_note"] or "")
                  and "already decided" in (_t120["passthrough_note"]
                                            or ""))
            # B2: the two t2m rows (--force re-reads at 14:06 and
            # 14:11) get DIFFERENT benchmarks, each anchored to its
            # own legs-read time — not one window-keyed stamp.
            _t2m_rows = [r for r in _done
                         if r.get("release") == "fomc-dec"
                         and r.get("window") == "t2m"]
            check("each --force re-read gets its own benchmark",
                  len(_t2m_rows) == 2
                  and _t2m_by_ts["2026-12-09T14:06:00-05:00"]
                      ["benchmark"]["at_et"]
                  == "2026-12-09T14:05:00-05:00"
                  and _t2m_by_ts["2026-12-09T14:11:00-05:00"]
                      ["benchmark"]["at_et"]
                  == "2026-12-09T14:10:00-05:00")
    finally:
        globals()["OUT"] = _real_out
        fb.intraday_probs = _real_probs2
    check("a stale JAN 27 blocks every meeting (it is in every "
          "required set)",
          passthroughs(pre, {**row, "benchmark": _bench(
              nov10_t2m, {"dec": 27.87, "jan": 12.63, "mar": 13.30},
              stale=("JAN 27",))}, "jan")
          == ([], "KXBTCD-26NOV20-T65000: benchmark contract did not "
                  "trade post-print; KXFEDDECISION-26DEC-H25: benchmark "
                  "contract did not trade post-print; "
                  "KXFEDDECISION-27JAN-H25: benchmark contract did not "
                  "trade post-print; KXFEDDECISION-27MAR-H25: benchmark "
                  "contract did not trade post-print"))
    # The skew note labels which bench was desynchronized (MINOR 5).
    _skewed = {"bar_ts": {"JAN 27": "2026-11-10T08:35:00-05:00",
                          "FEB 27": "2026-11-10T10:25:00-05:00",
                          "APR 27": "2026-11-10T10:25:00-05:00",
                          "MAY 27": "2026-11-10T10:25:00-05:00"},
               "at_et": "2026-11-10T10:30:00-05:00",
               "settled_legs": [], "inert_legs": []}
    check("_skew_block labels the pre vs post-print bench",
          _skew_block(_skewed, "jan", "pre").startswith("pre ")
          and _skew_block(_skewed, "jan",
                          "post-print").startswith("post-print "))
    # Skew bound (v8 BLOCKER 3, v14 BLOCKER 1): a meeting's required
    # contracts must have bars within SKEW_MAX_MIN of EACH OTHER
    # (spread) and the oldest bar within MAX_BAR_AGE_MIN of the
    # window's floor (age).
    # The t120m case from the review: JAN 27 traded at 10:25 (+5bp
    # since 08:35) while FEB 27 last traded at 08:35 — the jan
    # incremental would record a fictitious -5.74bp (opposite sign).
    # bar_ts/at_et are ISO strings; the pre bench's bars are 08:25
    # (floor 08:25, age 0) and the post bench's floor is 10:25.
    pre_skew = {"legs": [{"ticker": "KXFEDDECISION-27JAN-H25",
                          "mid_c": 20.0},
                         {"ticker": "KXFEDDECISION-27MAR-H25",
                          "mid_c": 36.0},
                         {"ticker": "KXBTCD-26NOV20-T65000",
                          "mid_c": 10.0}],
                "benchmark": _bench(
                    nov10_pre, {"dec": 24.32, "jan": 9.19, "mar": 13.29},
                    bar_ts={m: "2026-11-10T08:25:00-05:00"
                            for m in ALL_MONTHS},
                    at_et="2026-11-10T08:29:00-05:00")}
    row_skew = {"legs": [{"ticker": "KXFEDDECISION-27JAN-H25",
                          "mid_c": 35.5},
                         {"ticker": "KXFEDDECISION-27MAR-H25",
                          "mid_c": 38.0},
                         {"ticker": "KXBTCD-26NOV20-T65000",
                          "mid_c": 14.0}],
                "benchmark": _bench(
                    nov10_t2m, {"dec": 27.87, "jan": 12.63, "mar": 13.30},
                    bar_ts={"NOV 26": "2026-11-10T08:30:00-05:00",
                            "JAN 27": "2026-11-10T10:25:00-05:00",
                            "FEB 27": "2026-11-10T08:35:00-05:00",
                            "APR 27": "2026-11-10T10:25:00-05:00",
                            "MAY 27": "2026-11-10T10:25:00-05:00"},
                    at_et="2026-11-10T10:30:00-05:00")}
    pts, note = passthroughs(pre_skew, row_skew, "jan")
    check("a 110-min-skewed strip blocks every meeting",
          pts == [] and "too desynchronized" in note
          and "110 min" in note)
    # A quiet FEB 27 is NOT exempt from the skew bound (v9
    # BLOCKER 1): FEB declared quiet at 12:25 (last trade 08:35)
    # against a JAN 27 repriced by 10:25 fabricates the same -5.74bp
    # wrong-sign jan move the bound exists to prevent — and exempting
    # it would make scoring depend on post-window future trades.
    row_quiet = {**row_skew, "benchmark": _bench(
        nov10_t2m, {"dec": 27.87, "jan": 12.63, "mar": 13.30},
        bar_ts={"NOV 26": "2026-11-10T08:30:00-05:00",
                "JAN 27": "2026-11-10T10:25:00-05:00",
                "FEB 27": "2026-11-10T08:35:00-05:00",
                "APR 27": "2026-11-10T10:25:00-05:00",
                "MAY 27": "2026-11-10T10:25:00-05:00"},
        at_et="2026-11-10T10:30:00-05:00", quiet=("FEB 27",))}
    pts, note = passthroughs(pre_skew, row_quiet, "jan")
    check("a quiet contract is NOT exempt from the skew bound",
          pts == [] and "too desynchronized" in note)
    # But a quiet contract WITHIN the bound scores, with the caveat:
    # FEB 27 last traded 10:20 (one bar before the 10:25 floor, age
    # 5 min), declared quiet on refresh — the Jan leg scores at 1.126
    # and the note labels the last-trade price.
    row_quiet_near = {**row_skew, "benchmark": _bench(
        nov10_t2m, {"dec": 27.87, "jan": 12.63, "mar": 13.30},
        bar_ts={"NOV 26": "2026-11-10T08:30:00-05:00",
                "JAN 27": "2026-11-10T10:25:00-05:00",
                "FEB 27": "2026-11-10T10:20:00-05:00",
                "APR 27": "2026-11-10T10:25:00-05:00",
                "MAY 27": "2026-11-10T10:25:00-05:00"},
        at_et="2026-11-10T10:30:00-05:00", quiet=("FEB 27",))}
    pts, note = passthroughs(pre_skew, row_quiet_near, "jan")
    check("a quiet contract within the bound scores (with caveat)",
          len(pts) == 2 and pts[0]["ratio"] == 1.126
          and pts[1]["ratio"] == 0.291
          and "post-print FEB 27 quiet (last-trade price)" in note)
    # A skewed PRE baseline blocks too (the baseline incremental is
    # as untrustworthy as a skewed post-print strip).
    pre_old = {**pre_skew, "benchmark": _bench(
        nov10_pre, {"dec": 24.32, "jan": 9.19, "mar": 13.29},
        bar_ts={"NOV 26": "2026-11-10T08:25:00-05:00",
                "JAN 27": "2026-11-10T07:00:00-05:00",
                "FEB 27": "2026-11-10T08:25:00-05:00",
                "APR 27": "2026-11-10T08:25:00-05:00",
                "MAY 27": "2026-11-10T08:25:00-05:00"},
        at_et="2026-11-10T08:29:00-05:00")}
    row_fresh = {**row_skew, "benchmark": _bench(
        nov10_t2m, {"dec": 27.87, "jan": 12.63, "mar": 13.30},
        bar_ts={m: "2026-11-10T08:30:00-05:00" for m in ALL_MONTHS},
        at_et="2026-11-10T08:32:00-05:00")}
    pts, note = passthroughs(pre_old, row_fresh, "jan")
    check("a skewed pre baseline blocks the meeting",
          pts == [] and "too desynchronized" in note
          and "85 min" in note)
    # A LONE required bar is still age-capped (v15 MINOR 2): with
    # only JAN 27 present (FEB/APR/MAY settled/inert/missing), a 145-min
    # old bar blocks even though there is no spread to measure.
    check("a lone too-old bar blocks (age needs one bar, not two)",
          _skew_block(
              {"bar_ts": {"JAN 27": "2026-11-10T06:00:00-05:00"},
               "at_et": "2026-11-10T08:29:00-05:00",
               "settled_legs": [], "inert_legs": []},
              "jan", "pre") is not None
          and "too old" in _skew_block(
              {"bar_ts": {"JAN 27": "2026-11-10T06:00:00-05:00"},
               "at_et": "2026-11-10T08:29:00-05:00",
               "settled_legs": [], "inert_legs": []},
              "jan", "pre"))
    # A uniformly OLD strip does NOT block (v13 MINOR 2): all
    # the required bars in the same 07:50 bar (35 min before the
    # 08:25 floor, zero spread) is a coherent snapshot — the skew
    # bound is about asynchronous bars, not age. Under the old age
    # rule this bricked the release; under the spread rule it scores.
    pre_old_uniform = {**pre_skew, "benchmark": _bench(
        nov10_pre, {"dec": 24.32, "jan": 9.19, "mar": 13.29},
        bar_ts={m: "2026-11-10T07:50:00-05:00"
                for m in ALL_MONTHS},
        at_et="2026-11-10T08:29:00-05:00")}
    pts, note = passthroughs(pre_old_uniform, row_fresh, "jan")
    check("a uniformly old strip scores (skew is spread, not age)",
          len(pts) == 2 and pts[0]["ratio"] == 1.126
          and "too desynchronized" not in (note or ""))
    # A uniformly OLD strip beyond the age bound blocks (v14
    # BLOCKER 1): all required bars at 06:00 (145 min before the
    # 08:25 floor, spread 0) is yesterday's snapshot, not a pre-print
    # baseline — and all bars at 08:35 for a 10:30 t120m (age 110,
    # spread 0) pairs a 10:30 Kalshi quote with an 08:35 ZQ strip.
    pre_old_145 = {**pre_skew, "benchmark": _bench(
        nov10_pre, {"dec": 24.32, "jan": 9.19, "mar": 13.29},
        bar_ts={m: "2026-11-10T06:00:00-05:00"
                for m in ALL_MONTHS},
        at_et="2026-11-10T08:29:00-05:00")}
    pts, note = passthroughs(pre_old_145, row_fresh, "jan")
    check("a uniformly old pre baseline blocks (age bound)",
          pts == [] and "too old" in note and "145 min" in note)
    row_old_t120 = {**row_skew, "benchmark": _bench(
        nov10_t2m, {"dec": 27.87, "jan": 12.63, "mar": 13.30},
        bar_ts={m: "2026-11-10T08:35:00-05:00"
                for m in ALL_MONTHS},
        at_et="2026-11-10T10:30:00-05:00")}
    pts, note = passthroughs(pre_skew, row_old_t120, "jan")
    check("a uniformly old t120m strip blocks (age bound)",
          pts == [] and "too old" in note and "110 min" in note)
    # A synchronized strip (all bars in the window's bar) scores —
    # the skew bound never trips a normal session (Nov 10/20 spread
    # was 0 min at both print windows).
    pts, note = passthroughs(pre_skew, row_fresh, "jan")
    check("a synchronized strip scores (skew bound not tripped)",
          len(pts) == 2 and pts[0]["ratio"] == 1.126)
    # Range-suspect dec block (MINOR 4): EFFR outside the range means
    # the dec incremental is computed against an unreliable range.
    # The Jan leg and the BTC fallback still score.
    pts, note = passthroughs(pre, {**row, "benchmark": _bench(
        nov10_t2m, {"dec": 27.87, "jan": 12.63, "mar": 13.30},
        range_suspect=True)}, "jan")
    check("a suspect target range blocks Dec, Jan still scores",
          len(pts) == 2
          and pts[0]["leg"] == "KXFEDDECISION-27JAN-H25"
          and pts[1]["leg"] == "KXBTCD-26NOV20-T65000"
          and "KXFEDDECISION-26DEC-H25: target range suspect" in note)
    # NaN bucket sums read None, never NaN (MINOR 2).
    check("a NaN bucket sum reads None in _expected_rate",
          _expected_rate({"4.00%-4.25%": float("nan"),
                          "4.25%-4.50%": 100.0}) is None)
    check("a NaN bucket sum reads None in _hike_pct",
          _hike_pct("jan", {"jan": {"4.00%-4.25%": float("nan"),
                                    "4.25%-4.50%": 100.0},
                            "dec": {"4.00%-4.25%": 100.0}},
                    (3.75, 4.00), "dec") is None)
    # One strict bucket parser (PONYTAIL 4): a bare "4.25%" is not a
    # bucket.
    # MINOR 5: the front=="dec" branch validates bucket labels like
    # the jan/mar path — a "bogus" label reads None, never a number.
    check("_hike_pct front branch returns None on a bogus label",
          _hike_pct("dec", {"dec": {"4.00%-4.25%": 50.0, "bogus": 50.0}},
                    (3.75, 4.00), "dec") is None)
    # BLOCKER 2 (v9): the bar-closed check needs a head a FULL bar
    # past the floor. A non-floor head at 08:34 (a mid-bar trailing
    # point) does not prove the [08:30, 08:35) bar closed, even though
    # 08:34 > 08:30; a floor-aligned head at 08:35 does.
    check("a mid-bar head does not prove the floor bar closed",
          _freshness(full_0830,
                     {m: "2026-11-10T08:34:00-05:00"
                      for m in ALL_MONTHS}, at,
                     datetime(2026, 11, 10, 8, 46, tzinfo=ET))[0] is False)
    # BLOCKER 1 (v10): a mid-bar trailing point does NOT prove the
    # floor bar closed. A bar stamped 08:31:30 is AT-or-past the 08:30
    # floor (the bar >= floor branch the v10 fix changed — the old
    # 08:28:30 fixture was BELOW the floor and tested the other
    # branch), and with a head at the same point it is still the
    # floor bar ingesting: it needs a head a full bar past the floor
    # (08:35) or feed advancement + 30 min.
    check("a mid-bar trailing point does not prove the bar closed",
          _freshness({m: "2026-11-10T08:31:30-05:00"
                      for m in ALL_MONTHS},
                     {m: "2026-11-10T08:31:30-05:00"
                      for m in ALL_MONTHS}, at,
                     datetime(2026, 11, 10, 8, 46, tzinfo=ET))[0] is False)
    check("the same trailing point with a head a full bar past is fresh",
          _freshness({m: "2026-11-10T08:31:30-05:00"
                      for m in ALL_MONTHS},
                     {m: "2026-11-10T08:35:00-05:00"
                      for m in ALL_MONTHS}, at,
                     datetime(2026, 11, 10, 8, 46, tzinfo=ET))[0] is True)
    # MINOR 4 (v10): NaN never reaches the log — _write_row raises
    # instead of writing a bare NaN literal, and _range_suspect is
    # explicitly NaN-safe.
    check("_range_suspect is False (not an error) on a NaN EFFR",
          _range_suspect(float("nan"), (3.75, 4.00)) is False)
    with tempfile.TemporaryDirectory() as _td:
        _bad_row = Path(_td) / "bad.jsonl"
        try:
            _write_row(_bad_row, {"x": float("nan")})
            check("_write_row refuses a NaN row", False)
        except ValueError:
            check("_write_row refuses a NaN row", True)
    # MINOR 4: mode flags reject --force / --hypothesis / --release
    # combinations instead of silently ignoring them.
    for _bad in (["--refresh", "cpi-oct", "--force"],
                 ["--refresh", "cpi-oct", "--hypothesis", "H-096"],
                 ["--refresh", "cpi-oct", "--benchmark-leg", "mar"],
                 ["--release", "cpi-oct", "--window", "t2m",
                  "--refresh", "cpi-oct"]):
        try:
            main(_bad)
            check(f"main({_bad}) is refused", False)
        except SystemExit as e:
            check(f"main({_bad}) is refused", e.code != 0)
    check("_parse_bucket is strict (bare percent is None)",
          _parse_bucket("4.25%") is None
          and _parse_bucket("4.25%-4.50%") == (4.25, 4.50)
          and _parse_bucket("4.25%-") is None
          and _parse_bucket("") is None)
    check("zero benchmark move scores nothing, not inf",
          passthroughs(pre, {"legs": [{"ticker":
                                       "KXFEDDECISION-27JAN-H25",
                                       "mid_c": 21.0}],
                            "benchmark": _bench(
                                nov10_t2m,
                                {"dec": 27.87, "jan": 9.19,
                                 "mar": 13.29})},
                       "jan")[0] == [])
    check("one-sided leg (mid None) scores nothing, and the note names "
          "it and the legs missing from the pre row",
          passthroughs({"legs": [{"ticker": "KXFEDDECISION-27JAN-H25",
                                  "mid_c": None}],
                        "benchmark": _bench(
                            nov10_pre,
                            {"dec": 24.32, "jan": 9.19, "mar": 13.29})},
                       row, "jan")
          == ([], "KXBTCD-26NOV20-T65000: no pre-print leg; "
                  "KXFEDDECISION-26DEC-H25: no pre-print leg; "
                  "KXFEDDECISION-27JAN-H25: no mid in pre row; "
                  "KXFEDDECISION-27MAR-H25: no pre-print leg"))
    # Unsupported Fed legs are blocked, not scored on the fallback:
    # a May leg, a hold leg, and a rate-level leg next to a scoring Jan.
    pts, note = passthroughs(
        {"legs": [{"ticker": "KXFEDDECISION-27JAN-H25", "mid_c": 20.0},
                  {"ticker": "KXFEDDECISION-27MAY-H25", "mid_c": 10.0},
                  {"ticker": "KXFEDDECISION-27JAN-H0", "mid_c": 50.0},
                  {"ticker": "KXFED-27MAR-T4.25", "mid_c": 30.0}],
         "benchmark": pre["benchmark"]},
        {"legs": [{"ticker": "KXFEDDECISION-27JAN-H25", "mid_c": 35.5},
                  {"ticker": "KXFEDDECISION-27MAY-H25", "mid_c": 12.0},
                  {"ticker": "KXFEDDECISION-27JAN-H0", "mid_c": 48.0},
                  {"ticker": "KXFED-27MAR-T4.25", "mid_c": 31.0}],
         "benchmark": row["benchmark"]}, "jan")
    check("unsupported Fed legs are blocked, never scored on the fallback",
          len(pts) == 1 and pts[0]["leg"] == "KXFEDDECISION-27JAN-H25"
          and "KXFEDDECISION-27MAY-H25: unsupported Fed leg (27MAY-H25)"
              in note
          and "KXFEDDECISION-27JAN-H0: unsupported Fed leg (27JAN-H0)"
              in note
          and "KXFED-27MAR-T4.25: unsupported Fed leg (27MAR-rate)"
              in note)
    # A stale FEB 27 anchor blocks every meeting: Feb is in all
    # three required sets (the bootstrap chains backward, so the Feb
    # anchor reaches even the Dec terminal).
    pts, note = passthroughs(pre, {**row, "benchmark": _bench(
        nov10_t2m, {"dec": 27.87, "jan": 12.63, "mar": 13.30},
        stale=("FEB 27",))}, "jan")
    check("stale FEB 27 anchor blocks every meeting",
          pts == []
          and "KXFEDDECISION-27MAR-H25: benchmark contract did not "
              "trade post-print" in note
          and "KXFEDDECISION-27JAN-H25: benchmark contract did not "
              "trade post-print" in note
          and "KXFEDDECISION-26DEC-H25: benchmark contract did not "
              "trade post-print" in note)
    # A scored leg whose pre-print baseline rested on a quiet-escaped
    # contract carries the caveat in the note (it still scores — the
    # escape is a deliberate acceptance, not a silent one).
    pre_quiet = {"legs": [{"ticker": "KXFEDDECISION-27MAR-H25",
                           "mid_c": 36.0}],
                 "benchmark": {**pre["benchmark"],
                               "quiet_legs": ["FEB 27"]}}
    row_mar = {"legs": [{"ticker": "KXFEDDECISION-27MAR-H25",
                         "mid_c": 38.0}],
               "benchmark": _bench(
                   nov10_t2m, {"dec": 27.87, "jan": 12.63, "mar": 14.00})}
    pts, note = passthroughs(pre_quiet, row_mar, "jan")
    check("scored leg with a quiet baseline carries the caveat",
          pts == [{"leg": "KXFEDDECISION-27MAR-H25",
                   "benchmark_meeting": "mar", "d_kalshi_c": 2.0,
                   "d_benchmark_bps": 0.71, "d_benchmark_pp": 2.8,
                   "ratio": 0.704}]
          and note == "KXFEDDECISION-27MAR-H25: baseline FEB 27 quiet "
                      "(last-trade price)")
    # A dec leg after the Dec 9 14:00 ET decision is a settlement,
    # not a forward pass-through (v12 BLOCKER 2): it is skipped while
    # Jan and the BTC fallback still score.
    pts, note = passthroughs(pre, row, "jan", dec_decided=True)
    check("decided Dec leg is skipped, Jan still scores",
          len(pts) == 2
          and pts[0]["leg"] == "KXFEDDECISION-27JAN-H25"
          and pts[1]["leg"] == "KXBTCD-26NOV20-T65000"
          and "KXFEDDECISION-26DEC-H25: Dec meeting already decided "
              "at the announcement" in note)
    check("missing pre row scores nothing",
          passthroughs(None, row, "jan") == ([], "no pre row"))
    # _find_row skip_early (v15 MINOR 1): an early --force row
    # must not block the scheduled on-time read or be scored as the
    # pre baseline.
    # On-time row first, early --force row appended later: the
    # default returns the LATEST (early) row; skip_early returns the
    # on-time one.
    _early_rows = [
        {"release": "cpi-oct", "window": "pre", "early": False},
        {"release": "cpi-oct", "window": "pre", "early": True}]
    check("_find_row skips forced-early rows by default",
          _find_row(_early_rows, "cpi-oct", "pre")["early"] is False
          and _find_row(_early_rows, "cpi-oct", "pre",
                        skip_early=True)["early"] is False
          and _find_row(_early_rows, "cpi-oct", "pre",
                        skip_early=False)["early"] is True
          and _find_row([_early_rows[1]], "cpi-oct", "pre") is None
          and _find_row([_early_rows[1]], "cpi-oct", "pre",
                        skip_early=False)["early"] is True)
    # _find_row keys on (release, window) only, not hypothesis.
    rows = [{"release": "cpi-oct", "window": "pre", "hypothesis": "H-096"},
            {"release": "cpi-oct", "window": "t2m", "hypothesis": None}]
    check("_find_row ignores hypothesis (shared panel)",
          _find_row(rows, "cpi-oct", "pre")["hypothesis"] == "H-096"
          and _find_row(rows, "cpi-oct", "t2m") is not None
          and _find_row(rows, "payrolls-nov", "pre") is None)
    # _load_rows skips an unparseable line instead of crashing.
    with tempfile.TemporaryDirectory() as _td2:
        bad = Path(_td2) / "bad.jsonl"
        bad.write_text('{"release": "cpi-oct", "window": "pre"}\n'
                       'not json at all\n\n'
                       '{"release": "cpi-oct", "window": "t2m"}\n')
        check("_load_rows skips a bad line and keeps the good rows",
              len(_load_rows(bad)) == 2)
    print("selftest: " + ("ALL OK" if ok else "FAILURES — see above"))
    return 0 if ok else 1


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--release", choices=sorted(RELEASES),
                    help="release to read")
    ap.add_argument("--window", choices=sorted(WINDOWS),
                    help="pre | t2m | t120m")
    ap.add_argument("--legs", nargs="*", default=[],
                    help="Kalshi tickers to read (orderbook-verified)")
    ap.add_argument("--benchmark-leg", choices=sorted(BENCH_MEETING),
                    default=None,
                    help="ZQ meeting the pass-through is scored against "
                         "(default jan; read mode only)")
    ap.add_argument("--hypothesis", default=None,
                    help="label recorded on the row (not part of its key)")
    ap.add_argument("--force", action="store_true",
                    help="read a window early / re-read an existing window")
    # Modes are mutually exclusive: without this, --release X --window
    # t2m --refresh X silently skipped do_read and ran do_refresh.
    modes = ap.add_mutually_exclusive_group()
    modes.add_argument("--refresh", metavar="RELEASE",
                       help="fill pending benchmarks for a release (pre->t120m)")
    modes.add_argument("--schedule", metavar="RELEASE",
                       help="print read times for a release and exit")
    modes.add_argument("--dry-run", action="store_true",
                       help="replay the Nov 10 CPI print from held data")
    modes.add_argument("--selftest", action="store_true",
                       help="no-network unit checks (window math, bars, ratio)")
    a = ap.parse_args(argv)
    if (a.refresh or a.schedule or a.dry_run or a.selftest) and (
            a.release or a.window or a.legs or a.force
            or a.hypothesis is not None or a.benchmark_leg is not None):
        ap.error("--release/--window/--legs/--force/--hypothesis/"
                 "--benchmark-leg do not combine with a mode flag "
                 "(--refresh/--schedule/--dry-run/--selftest)")
    if a.selftest:
        return selftest()
    if a.schedule:
        if a.schedule not in RELEASES:
            ap.error(f"unknown release {a.schedule}")
        schedule(a.schedule)
        return 0
    if a.refresh:
        if a.refresh not in RELEASES:
            ap.error(f"unknown release {a.refresh}")
        return do_refresh(a.refresh)
    if a.dry_run:
        dry_run()
        return 0
    if not a.release or not a.window:
        ap.error("--release and --window are required (or --dry-run / "
                 "--selftest / --schedule / --refresh)")
    if not a.legs:
        ap.error("--legs needs at least one Kalshi ticker")
    # Normalize to upper first: a lowercase Fed leg would slip past
    # dedupe AND read as non-Fed in _leg_meeting (its regexes are
    # uppercase-only), bypassing the unsupported-Fed block and the
    # guard (v10 MINOR 1).
    try:
        a.legs = _normalize_legs(a.legs)
    except ValueError as e:
        ap.error(str(e))
    row = do_read(a.release, a.window, a.legs,
                  a.benchmark_leg or "jan",
                  a.hypothesis, force=a.force)
    print(json.dumps(row, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""ZQ strip, POST-Dec-9 window (Dec 10, 2026 - Jan 27, 2027).

Why this exists
---------------
The main strip (fedwatch_fallback.py) sunsets at the Dec 9, 2026 14:00 ET
FOMC decision: after the decision the Dec 9 step is realized, not random,
and keeping Dec 9 in the solve fabricates phantom Dec probability that
convolves into the Jan/Mar/Apr LEVELS and leaks ~1bp into the Jan
incremental on Dec 10/11 prints (v-fallback BLOCKER, round 6). Dec 10/11
(Nov CPI / Nov PPI) are UNSCORABLE on that strip. This script is the
re-derivation for the post-decision window: the Dec meeting is dropped
from the solve entirely, and the Jan 27 / Mar 17 / Apr 28 meetings are
solved from the DEC 26 .. MAY 27 contracts with the range in effect at
the trade date (the post-decision range).

Methodology — SAME as the existing strip
----------------------------------------
Same cme_fedwatch.calc.calculate bootstrap, same Yahoo ZQ closes as the
settlement source (S-047), same FRED EFFR / target-range inputs, same
session rules (midnight bars only, completed sessions only, newest-day
completeness, expected-weekday rule). Only the meeting set and the
validity window differ.

The Dec 9 -> Dec 10 transition, and why DEC 26 needs NO back-out
------------------------------------------------------------------
S-047's sunset note worried that DEC 26 is not a clean anchor like
NOV 26 was: December straddles the Dec 9 decision (9 pre-decision days
+ 22 post-decision days), so 100 - P_DEC26 is offset ~7.26bp from the
post-decision EFFR, and the note proposed backing out the 9
pre-decision days before using DEC 26 as the Jan start-rate anchor.
That back-out is UNNECESSARY: the solver's backward chain derives the
Jan meeting's start rate from JAN 27 + FEB 27 alone (start[Jan] =
(31*A_jan - 4*A_feb)/27, with end[Jan] = A_feb from the Feb anchor).
DEC 26's price never enters the Jan/Mar/Apr solve — verified by
perturbation (see overlap_check): +-50bp on DEC 26 moves NOTHING, and
the same for MAR 27. The Dec 9 step can therefore leak nowhere: it is
simply not in the meeting list, and no contract in the solve spans it.
The new strip's Jan distribution is the Jan INCREMENT distribution
(the step from the post-Dec-9 rate), anchored at the post-decision
current range — which is exactly what the print-response family needs
for Dec 10/11 (the Jan leg's move vs the Jan increment).

mar27_hike is UNCONDITIONAL (definition change vs the old strip)
-----------------------------------------------------------------
The old strip's mar27_hike is P(Mar terminal >= Jan modal + 25bp) —
a modal-conditioned JOINT probability: on the Nov 20 settlements it
is 23.8% = P(Dec hikes) x P(Jan hikes) x P(Mar hikes)
(0.886 x 0.574 x 0.469), omitting the 20.0pp where Jan holds and Mar
hikes. It also has a catastrophic print-response discontinuity: if
Jan crosses 50/50, the Jan modal flips 25bp and mar27_hike jumps
~50pp in the WRONG direction on a dovish print. This strip instead
solves the standalone March step (calculate() on meetings [Mar 17,
Apr 28]; FEB 27 is the meeting-free anchor before March, so the Mar
entry IS the step distribution) and reports P(Mar step == +25bp)
exactly: 46.9% on Nov 20 (vs Kalshi Mar H25 50.0c, gap +3.1pp — the
README's earlier +26.2pp "thin leg" gap was this formula bug, not a
thin leg). Do NOT compare this strip's mar27_hike with the old
strip's 23.8%: different quantities. The Jan hike is likewise the
EXACT +25bp bucket (Kalshi H25 settles Yes only on exactly +25bp;
H26 is >25bp), not a >= sum — the two coincide while no +50bp mass
is priced, and diverge only if the expected step exceeds one hike.

Range verification — a stale anchor is checked, not trusted
-----------------------------------------------------------
The strip's anchor (the target range in effect at the trade date)
comes from FRED's DFEDTARU/L series. FRED carries daily observations
through the current day, but that proves the DATE, not the VALUE:
checked 2026-11-21, DFEDTAR's latest observation is dated Nov 21
(today, value 4.00/3.75 — unchanged since Oct 30), while EFFR's
latest FRED observation is Nov 19 even though the Nov 20 EFFR
published ~09:00 ET Nov 21 — FRED ingestion lags real time by ~1 day
for H.15-derived series, so the Dec 10 DFEDTAR value may not flip
until Dec 11 (afternoon at the earliest). A date guard therefore
cannot detect a stale range: on Dec 10 the Dec 10 observation exists
with the OLD value. Instead compute() cross-checks the resolved range
against the ZQ-implied Jan start rate S_jan = (31*A_jan - 4*A_feb)/27
(the realized post-Dec-9 EFFR level, derived from the JAN 27 + FEB 27
settlements): if S_jan sits more than 1bp outside the FRED range the
strip refuses to compute. (1bp, not 5bp: adjacent 25bp target ranges
share a boundary, so a 5bp outward tolerance would let a post-hike
S_jan in [old_upper, old_upper + 5bp) pass against a stale range and
permanently write 25bp-shifted labels; 1bp covers ZQ tick rounding
while the stale-range gap is ~10-13bp.) This catches a stale anchor in both
directions (hike or cut) while passing a hold (stale value == true
value). The hike numbers are anchor-invariant anyway — the step
probabilities come from the settlements, and the anchor only sets
which LABEL each bucket carries — so a stale anchor corrupts the
bucket labels only, never jan27_hike / mar27_hike. Consequence for
go-live: the Dec 10 08:30 ET CPI intraday read may stay pending until
FRED posts the Dec 10 range value (afternoon Dec 10 at the earliest,
possibly Dec 11); the Dec 11 08:30 ET PPI read works once it posts.
The Dec 10 daily row (written by the Dec 11 morning run) is the one
row at risk: if FRED has not posted the Dec 10 value by then, the run
fails the S_jan guard and the row must be retried later or backfilled
with --date 2026-12-10. Later daily rows are unaffected: the Dec 10
value will have posted by Dec 12.

Overlap with the old strip (verified 2026-11-21, --overlap-check)
-----------------------------------------------------------------
On the Nov 20 settlements the new strip's step distributions, convolved
with the old strip's Dec step distribution, reproduce the old strip's
Jan/Mar/Apr distributions EXACTLY (max diff 0.1pp, rounding): the two
strips agree where they overlap, once the Dec step both strips price is
accounted for. The new strip run pre-Dec-9 is CONDITIONAL (its buckets
are anchored at the pre-decision range and its Jan distribution is the
increment only) — compute() refuses trade_date < Dec 10 unless
conditional=True, and a conditional row is never written as a strip row.

Validity window / sunset
------------------------
First valid trade_date: Dec 10, 2026 (written by the daily job Dec 11).
Sunset: Jan 27, 2027 14:00 ET (the Jan decision) — trade_date Jan 27
raises unless pre_decision (an intraday read before 14:00 ET). The last
valid daily row is trade_date Jan 26. After the Jan decision the strip
needs re-derivation again (drop Jan, meetings Mar/Apr/Jun).
Scorable on this strip: Nov CPI Dec 10, Nov PPI Dec 11, Jan CPI ~Jan 12,
Jan FOMC Jan 26-27 (pre-decision window only).

Output
------
Inserts one row in trade_date order into
results/zq_strip_post_dec9.jsonl (idempotent per trade_date; a
backfilled row lands before later rows, never after them). Same row
"strip": "post_dec9", "meeting": "2027-01-27" (front meeting), and
"sunset": "2027-01-27T14:00:00-05:00". It NEVER touches
fedwatch_status.json — that file belongs to the pre-Dec-9 strip.
The log holds NO rows until the first real row lands (trade_date
Dec 10, written Dec 11). --overlap-check runs the Nov 20 verification
(old-strip reproduction, convolution identity, perturbation,
placeholder path) and prints JSON to stdout ONLY — it writes nothing
to the strip log, so no conditional/verification artifact can ever
reach a consumer (a verification row under strip-row keys was a
BLOCKER in the first Carbon review: a consumer reading rows[-1]
would ingest step distributions as terminal probabilities).

Exit 0 when a fresh row is written or the settle is already recorded;
exit 1 when no fresh settle can be produced (nothing written, no
probability fabricated). --date YYYY-MM-DD backfills one missed
trade_date (explicit date, no expected-weekday rule).
"""
import argparse
import fcntl
import json
import os
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

BASE = Path(__file__).resolve().parent

# Sibling import: this script lives in scanner/ next to
# fedwatch_fallback.py, so a bare `import fedwatch_fallback` works when
# run as a script — but it fails when imported as scanner.zq_strip...
# unless this directory is on sys.path (it is not, for a package import
# from the repo root). Bootstrap it here. Appended, not inserted at 0:
# scanner/ must not shadow stdlib modules across the process.
# (A relative `from . import fedwatch_fallback` was tried in round 6
# and REVERTED: it resolves this file's import but not
# fedwatch_fallback's own bare `from shared_snapshot import` (line
# 125 of that file), so the package import still fails without
# scanner/ on sys.path.)
if str(BASE) not in sys.path:
    sys.path.append(str(BASE))

import fedwatch_fallback as fb
from cme_fedwatch.api import _fetch_fred_history, fetch_target_range_history
from cme_fedwatch.calc import _month_key, calculate
from cme_fedwatch.fomc import schedule_horizon, schedule_status

RESULTS = BASE / "results"
STRIP_LOG = RESULTS / "zq_strip_post_dec9.jsonl"

ET = ZoneInfo("America/New_York")
VALID_FROM = date(2026, 12, 10)
MEETING_JAN = date(2027, 1, 27)
MEETING_MAR = date(2027, 3, 17)
MEETING_APR = date(2027, 4, 28)
DECISION_JAN_ET = datetime(2027, 1, 27, 14, 0, tzinfo=ET)
# The Dec 9, 2026 FOMC decision instant: the intraday 5m lookback must
# never reach across it (a pre-decision bar mixed into a post-decision
# read would corrupt the ZQ-implied start rate by ~11pp on a hike, and
# by ~89pp on a hold — a bar at 13:55 ET prices the pre-decision rate).
DECISION_DEC9_ET = datetime(2026, 12, 9, 14, 0, tzinfo=ET)
MEETINGS = (MEETING_JAN, MEETING_MAR, MEETING_APR)
# Contracts the Jan+Mar+Apr calc needs: DEC 26 .. MAY 27. DEC 26 and
# MAR 27 are INERT (verified by perturbation, --overlap-check): their
# prices enter no distribution, so a stale/missing bar on one must never
# kill the strip. They are still passed to calculate() because the
# bootstrap needs their rows present (their prices are unused).
CONTRACTS = [(2026, 12), (2027, 1), (2027, 2), (2027, 3), (2027, 4),
             (2027, 5)]
REQUIRED = [(2027, 1), (2027, 2), (2027, 4), (2027, 5)]
INERT = frozenset({(2026, 12), (2027, 3)})
INERT_PLACEHOLDER = fb.INERT_PLACEHOLDER
LOOKBACK_DAYS = 14
OVERLAP_DATE = date(2026, 11, 20)  # latest old-strip row, the overlap pin


def _resolve_range(range_date):
    """Target range in effect on range_date.

    ONE FRED range-history fetch (not _range_for, which forward-fills
    silently): the newest posted observation on/before range_date.
    FAILS LOUD if the fetch fails or yields no usable observation —
    estimating the range from EFFR was deleted (r7 review): on a
    25bp boundary a transient fetch failure could snap to the
    adjacent range, pass the 1bp S_jan guard, and permanently write
    25bp-shifted labels. A failed run is retried/backfilled; a wrong
    label is forever.

    NOTE: this function does NOT verify the range is the POST-Dec-9
    one — it cannot (FRED carries daily observations through the
    current day, so a Dec 10 observation exists with the OLD value
    until FRED posts the new one; a date guard would pass on a stale
    value). See the "Range verification" section of the module
    docstring: compute() cross-checks the resolved range against the
    ZQ-implied Jan start rate. Returns ((lower, upper), target_source).
    """
    hist = fetch_target_range_history(
        range_date - timedelta(days=14), range_date)
    past_obs = [d for d in hist if d <= range_date]
    if not past_obs:
        raise RuntimeError(
            f"No FRED target-range observation on or before "
            f"{range_date}: cannot resolve the range — refusing to "
            "estimate one from EFFR")
    return hist[max(past_obs)], "fred"


def compute(trade_date, settlements, range_date=None, pre_decision=False,
            conditional=False):
    """Jan 27 (+ Mar 17, Apr 28) probabilities from settlement rows.

    EFFR and target range are as of trade_date (range pinned via
    range_date for pre-decision windows; see _resolve_range and the
    S_jan cross-check below). trade_date < Dec 10 raises unless
    conditional=True: before the Dec 9 decision the Dec step is
    unrealized, so the Jan distribution this returns is the INCREMENT
    only, anchored at the pre-decision range — a conditional quantity,
    never a strip row. trade_date Jan 27 raises unless pre_decision
    (intraday read before 14:00 ET). The strip SUNSETS at the Jan 27
    decision. The returned dict carries "jan27_hike" / "mar27_hike"
    (and bases) directly, so intraday consumers need no "dec" key —
    there is none: the Dec meeting is not in this strip.
    """
    if trade_date < VALID_FROM and not conditional:
        raise RuntimeError(
            f"Post-Dec-9 ZQ strip not live yet: trade_date {trade_date} "
            "is before Dec 10, 2026 — the Dec 9 step is unrealized. "
            "Dec 10/11 need this strip; earlier dates use "
            "fedwatch_fallback.py. Pass conditional=True only for the "
            "overlap verification, never for a strip row.")
    if trade_date > MEETING_JAN:
        raise RuntimeError(
            f"ZQ strip sunset: trade_date {trade_date} is past the "
            "Jan 27, 2027 FOMC decision — the Jan 27 step is realized, "
            "not random. The strip needs re-derivation (drop Jan).")
    if trade_date == MEETING_JAN and not pre_decision:
        raise RuntimeError(
            "ZQ strip sunset: trade_date is the Jan 27, 2027 decision "
            "day and this is not a pre-decision read — the Jan 27 EOD "
            "settle is post-decision. Pass pre_decision=True only for "
            "an intraday read before 14:00 ET")
    if range_date is not None and (type(range_date) is not date
                                  or range_date > trade_date):
        raise ValueError(
            f"range_date {range_date!r} must be a date on or before "
            f"trade_date {trade_date}")
    if not conditional and range_date is not None and range_date < VALID_FROM:
        # A pre-decision range_date would anchor a post-Dec-9 solve at
        # the pre-Dec-9 target range (BLOCKER 2): the Jan/Mar/Apr bucket
        # labels would shift down 25bp.
        raise ValueError(
            f"range_date {range_date!r} is before Dec 10, 2026: a "
            "post-Dec-9 solve must not anchor at the pre-decision range")
    range_date = range_date or trade_date
    if trade_date == MEETING_JAN and pre_decision:
        range_date = min(range_date, MEETING_JAN - timedelta(days=1))
    range_pinned = range_date if range_date != trade_date else None
    effr_start = range_date - timedelta(days=30)
    effr_hist = _fetch_fred_history("EFFR", effr_start, trade_date)
    past = [d for d in effr_hist if d <= trade_date]
    if not past:
        raise RuntimeError(f"FRED EFFR history empty through {trade_date}")
    effr = effr_hist[max(past)]
    effr_date = max(past)
    (lower, upper), target_source = _resolve_range(range_date)
    current_range = (lower, upper)
    # RANGE VERIFICATION (the guard _resolve_range cannot do): the
    # ZQ-implied Jan start rate S_jan = (31*A_jan - 4*A_feb)/27 is the
    # realized post-Dec-9 EFFR level — it must sit inside the FRED
    # range (within 1bp for ZQ tick rounding: 31/27 * 0.5bp tick).
    # The tolerance is deliberately 1bp, not 5bp: adjacent 25bp target
    # ranges share a boundary, so a 5bp outward tolerance would let a
    # post-hike S_jan in [old_upper, old_upper + 5bp) pass against a
    # stale range and permanently write 25bp-shifted labels. In the
    # floor system EFFR sits strictly inside [lower, upper], and a
    # stale range puts S_jan ~10-13bp outside — 1bp still catches it
    # while passing any legitimate read. If FRED has not yet posted the
    # Dec 10 value (stale pre-decision range) S_jan sits ~10-13bp
    # outside and the strip refuses to anchor rather than label every
    # bucket 25bp low. A hold passes even on a stale read (stale value
    # == true value), and the hike numbers are anchor-invariant in any
    # case. Skipped for conditional runs: before Dec 9, S_jan is the
    # EXPECTED post-decision rate and legitimately sits outside the
    # pre-decision range — that is the point of the conditional solve.
    s_jan = _jan_start_rate(settlements)
    if not conditional:
        if s_jan < lower - 0.01 - 1e-9 or s_jan > upper + 0.01 + 1e-9:
            raise RuntimeError(
                "ZQ-implied Jan start rate "
                f"{s_jan:.2f}% sits outside the FRED target range "
                f"{fb._range_label(lower, upper)}: FRED has not posted "
                "the post-Dec-9 range yet (or the range is wrong) — "
                "refusing to anchor the strip")
    full = {**{_month_key(*ym): INERT_PLACEHOLDER for ym in INERT},
            **settlements}
    rows = [{"month": m, "settle": s, "volume": 0, "open_interest": 0}
            for m, s in full.items()]
    meetings_out = calculate(rows, list(MEETINGS), current_range,
                             schedule_horizon())
    by_date = {m["date"]: m for m in meetings_out}
    found = {}
    for key, meeting, label in (("jan", MEETING_JAN, "Jan 27"),
                                ("mar", MEETING_MAR, "Mar 17"),
                                ("apr", MEETING_APR, "Apr 28")):
        m = by_date.get(meeting.isoformat())
        if m is None:
            raise RuntimeError(
                f"calc could not bootstrap the {label} meeting from "
                f"settlements {settlements}")
        found[key] = m
    jan, mar, apr = found["jan"], found["mar"], found["apr"]
    jan_hold = jan["probabilities"].get(fb._range_label(*current_range),
                                        0.0)
    jan_hike = _step_hike(jan["probabilities"], current_range)
    jan_hike_basis = (
        "Jan step +25bp exact (conditional on the Dec outcome)"
        if conditional else
        f"Dec realized {fb._range_label(*current_range)} +25bp exact")
    # MAR HIKE, UNCONDITIONAL: the main solve's Mar entry is the
    # TERMINAL distribution (convolved Jan+Mar steps), so reading the
    # Mar hike off it needs the Jan modal — a modal-conditioned joint
    # (the old strip's 23.8%, and a ~50pp wrong-way jump if Jan crosses
    # 50/50). Solve March STANDALONE instead: with meetings [Mar 17,
    # Apr 28], FEB 27 is the meeting-free anchor before March, so the
    # Mar entry IS the step distribution and its exact +25bp bucket is
    # P(Mar step == +25bp) unconditionally (46.9% on Nov 20). Its labels
    # are step labels anchored at the Dec range, NOT terminal labels —
    # only the hike number is used.
    mar_solve = calculate(rows, [MEETING_MAR, MEETING_APR], current_range,
                          schedule_horizon())
    mar_step = {m["date"]: m for m in mar_solve}.get(
        MEETING_MAR.isoformat())
    if mar_step is None:
        raise RuntimeError(
            "calc could not bootstrap the Mar 17 step from "
            f"settlements {settlements}")
    mar_hike = _step_hike(mar_step["probabilities"], current_range)
    mar_hike_basis = ("Mar step +25bp exact (unconditional; "
                      "standalone Mar solve)")
    return {
        "effr": effr,
        "effr_date": effr_date.isoformat(),
        "jan_start_rate": round(s_jan, 3),
        "current_target": fb._range_label(*current_range),
        "current_range": current_range,
        "range_pinned": range_pinned.isoformat() if range_pinned else None,
        "target_source": target_source,
        "trade_date": trade_date.isoformat(),
        "schedule_status": schedule_status(),
        "meetings": meetings_out,
        "jan": jan,
        "mar": mar,
        "apr": apr,
        "jan27_hold": jan_hold,
        "jan27_hike": jan_hike,
        "jan27_hike_basis": jan_hike_basis,
        "mar27_hike": mar_hike,
        "mar27_hike_basis": mar_hike_basis,
        "conditional": conditional,
    }


def _jan_start_rate(settlements):
    """ZQ-implied EFFR level in effect Jan 1-27 (27 days; the new
    Jan-27 target takes effect Jan 28) — the realized post-Dec-9 rate:
    S_jan = (31*A_jan - 4*A_feb)/27, from the JAN 27 and FEB 27
    settlements. Used as the range cross-check (see compute()): the
    FRED target range must contain it."""
    a_jan = settlements.get(_month_key(2027, 1))
    a_feb = settlements.get(_month_key(2027, 2))
    if a_jan is None or a_feb is None:
        raise RuntimeError(
            "Cannot verify the target range: JAN 27 / FEB 27 "
            "settlements missing from "
            f"{sorted(settlements)}")
    return (31 * (100.0 - a_jan) - 4 * (100.0 - a_feb)) / 27


def _step_hike(step_probs, current_range):
    """P(step == +25bp) EXACTLY, in percent, from a step distribution.

    The +25bp bucket is the one whose LOWER bound is the current
    range's UPPER bound — a Kalshi H25 leg settles Yes only on exactly
    +25bp (H26 is >25bp), so a >= sum would double-count a +50bp move
    against H25. Given a step distribution this is anchor-invariant:
    the step probabilities come from the settlements, and the anchor
    only sets which LABEL each bucket carries. Returns the pct (0.0 if
    the bucket is absent, e.g. a priced cut leaves no +25bp mass)."""
    label = fb._range_label(current_range[1], current_range[1] + 0.25)
    return round(step_probs.get(label, 0.0), 1)


def build_row(trade_date, settlements, computed, carried=()):
    """One post-Dec-9 strip row. Same shape as fedwatch_fallback rows,
    with the front meeting Jan (not Dec). Only ever called from main()
    with a non-conditional computed dict — conditional solves are
    verification only and never reach this function (overlap_check
    prints them to stdout and writes nothing)."""
    jan_probs = computed["jan"]["probabilities"]
    mar_probs = computed["mar"]["probabilities"]
    apr_probs = computed["apr"]["probabilities"]
    lo, hi = computed["current_range"]
    hold = fb._range_label(lo, hi)
    hold_p = jan_probs.get(hold, 0.0)
    hike_p = computed["jan27_hike"]
    hike_basis = computed["jan27_hike_basis"]
    mar_hike = computed["mar27_hike"]
    mar_hike_basis = computed["mar27_hike_basis"]
    # Residual = probability mass in buckets that are NEITHER the hold
    # bucket NOR the exact-hike bucket (cuts, plus any +50bp mass if
    # priced). Summed directly: (100 - hold - hike) can round to -0.1
    # when the 0.1pp-rounded hike buckets sum to 100.1 with no cut
    # mass, and a >=-sum hike would double-count the +50bp bucket.
    hike_label = fb._range_label(hi, hi + 0.25)
    other_p = round(sum(p for label, p in jan_probs.items()
                        if label not in (hold, hike_label)), 1)
    return {
        "ts": datetime.now(timezone.utc).isoformat(),
        "trade_date": trade_date.isoformat(),
        "strip": "post_dec9",
        "meeting": MEETING_JAN.isoformat(),
        "sunset": DECISION_JAN_ET.isoformat(),
        "jan27_hold": hold_p,
        "jan27_hike": hike_p,
        "jan27_hike_basis": hike_basis,
        "probabilities": jan_probs,
        "other_buckets_pct": other_p,
        "jan27": jan_probs,
        "mar27": mar_probs,
        "apr28": apr_probs,
        "mar27_hike": mar_hike,
        "mar27_hike_basis": mar_hike_basis,
        "range_pinned": computed.get("range_pinned"),
        "carried_settlements": list(carried),
        "source": ("yahoo-finance ZQ closes (settlement proxy), "
                   "post-Dec-9 strip"),
        "fallback": True,
        "stale": False,
        "age_days": (datetime.now(ET).date() - trade_date).days,
        "effr": computed["effr"],
        "effr_date": computed["effr_date"],
        "jan_start_rate": computed["jan_start_rate"],
        "current_target": computed["current_target"],
        "target_source": computed["target_source"],
        "settlements": settlements,
        "validation": ("overlap-verified vs fedwatch_fallback Nov 20 "
                       "row (convolution identity, max diff 0.1pp); "
                       "re-run with --overlap-check"),
    }


def _fetch_bars(as_of):
    """Yahoo reconciled daily bars for REQUIRED + best-effort INERT
    contracts over the lookback window ending the day after as_of."""
    start = as_of - timedelta(days=LOOKBACK_DAYS)
    end = as_of + timedelta(days=1)
    bars = {}
    for ym in REQUIRED:
        bars[ym] = fb.fetch_yahoo_bars(*ym, start, end)
    for ym in INERT:
        try:
            bars[ym] = fb.fetch_yahoo_bars(*ym, start, end)
        except Exception:
            bars[ym] = {}
    return bars


def _fetch_settlements(day, bars):
    """Settlements + carried list for one completed session day, from
    already-fetched Yahoo bars. Every REQUIRED contract must have a
    reconciled bar ON day; inert contracts (DEC 26, MAR 27) are carried
    stale when they have an older bar and omitted when they have none
    (compute() fills the placeholder). Shared by newest_settle_day()
    and the --date backfill."""
    missing = [ym for ym in REQUIRED if day not in bars[ym]]
    if missing:
        raise RuntimeError(
            f"Partial ZQ strip for {day}: no reconciled bar for "
            + ", ".join(fb._yahoo_symbol(*ym) for ym in missing)
            + " (zero volume, delayed Yahoo bar, or contract expired)")
    settlements = {}
    carried = []
    for ym in CONTRACTS:
        if day in bars[ym]:
            settlements[_month_key(*ym)] = bars[ym][day]
        elif ym in INERT:
            # Only a stale bar actually carried is listed: an inert
            # contract with NO bar at all (aged out of the lookback) is
            # simply absent from settlements — compute() fills the
            # placeholder — and is not listed as carried.
            past = [d for d in bars[ym] if d <= day]
            if past:
                carried.append(_month_key(*ym))
                settlements[_month_key(*ym)] = bars[ym][max(past)]
    return settlements, sorted(carried)


def newest_settle_day():
    """Newest completed session with a reconciled bar for EVERY required
    contract (JAN/FEB/APR/MAY 27). Same session rules as
    fedwatch_fallback.newest_settle_day (midnight bars only, completed
    sessions only, newest-day completeness, expected-weekday rule).
    Differences: the valid window is Dec 10, 2026 <= day < Jan 27, 2027
    (earlier raises 'not live yet', later raises 'sunset'); there is NO
    anchor contract — DEC 26 is inert, so its expiry (Dec 31) and its
    straddled Dec 9 decision never enter the solve. Inert contracts
    (DEC 26, MAR 27) are fetched best-effort and carried stale/omitted,
    never blocking. Returns (trade_date, settlements, carried)."""
    today_et = datetime.now(ET).date()
    expected = fb._latest_weekday_before(today_et)
    # Window guard BEFORE _fetch_bars: before Dec 11 or after Jan 27
    # the outcome is deterministic (not live yet / sunset) and no
    # Yahoo request is needed — without this every cron invocation
    # outside the window burns 6 HTTP requests before raising.
    if expected < VALID_FROM:
        raise RuntimeError(
            f"Post-Dec-9 ZQ strip not live yet: expected latest "
            f"weekday {expected} is before Dec 10, 2026 — the Dec 9 "
            "step is unrealized. Use fedwatch_fallback.py until "
            "Dec 10.")
    if expected >= MEETING_JAN:
        raise RuntimeError(
            f"ZQ strip sunset: expected latest weekday {expected} is "
            "on or after the Jan 27, 2027 FOMC decision — the Jan 27 "
            "step is realized. The strip needs re-derivation "
            "(drop Jan).")
    bars = _fetch_bars(today_et)
    completed = [d for ym in REQUIRED for d in bars[ym] if d < today_et]
    if not completed:
        raise RuntimeError("No completed trading day in Yahoo ZQ strip "
                           f"over the last {LOOKBACK_DAYS} days")
    day = max(completed)
    if day != expected:
        raise RuntimeError(
            f"Newest ZQ strip day is {day}, expected latest weekday "
            f"{expected}: Yahoo has not published the settle yet, or a "
            "contract is missing (may be a US market holiday — if so, "
            "ignore until tomorrow)")
    settlements, carried = _fetch_settlements(day, bars)
    return day, settlements, carried


def intraday_probs(at_et, range_date=None):
    """Implied meeting probabilities from the post-Dec-9 ZQ strip at one
    moment. Same 5m-bar logic as fedwatch_fallback.intraday_probs, with
    this strip's meetings/contracts/sunset: raises before Dec 10 00:00 ET
    (strip not live) and on/after the Jan 27 14:00 ET decision. INERT
    contracts (DEC 26, MAR 27) are not fetched (placeholder); a live
    contract with no bar at or before at_et raises. EFFR and the target
    range are as of at_et's date. Returns the compute() dict plus
    "kind", "at_et", per-contract "bar_ts", "settled_legs" (always [] in
    this strip's window — see the note there), "inert_legs", and
    "feed_head_ts" — the same shape print_time_read consumes from
    fb.intraday_probs, EXCEPT there is no "dec" key: use
    compute()'s "jan27_hike" / "mar27_hike" (already in the returned
    dict) instead of deriving them from out["dec"]. The print-time
    protocol can switch to this strip for Dec 10+ windows with an
    import change plus that key change."""
    if at_et.tzinfo is None:
        raise ValueError("intraday_probs needs a tz-aware datetime")
    at_et = at_et.astimezone(ET)
    live_from = datetime(2026, 12, 10, 0, 0, tzinfo=ET)
    if DECISION_DEC9_ET <= at_et < live_from:
        raise RuntimeError(
            f"Post-Dec-9 ZQ strip not live yet: at_et "
            f"{at_et.isoformat()} is after the Dec 9 14:00 ET decision "
            "but before Dec 10 00:00 ET — NEITHER strip covers this "
            "window (Dec 9's target range is pre-decision while ZQ "
            "bars are post-decision). Use the Dec 10 daily row.")
    if at_et < live_from:
        raise RuntimeError(
            f"Post-Dec-9 ZQ strip not live yet: at_et "
            f"{at_et.isoformat()} is before Dec 10, 2026 00:00 ET — "
            "use fedwatch_fallback.intraday_probs until Dec 10")
    if at_et >= DECISION_JAN_ET:
        raise RuntimeError(
            f"ZQ strip sunset: at_et {at_et.isoformat()} is on or after "
            "the Jan 27, 2027 14:00 ET FOMC decision — the strip needs "
            "re-derivation (drop Jan)")
    end = at_et + timedelta(days=3)
    settlements, bar_ts, feed_head_ts = {}, {}, {}
    for ym in CONTRACTS:
        label = _month_key(*ym)
        if ym in INERT:
            settlements[label] = INERT_PLACEHOLDER
            bar_ts[label] = None
            feed_head_ts[label] = None
            continue
        # The 5m lookback is CLAMPED at the Dec 9 14:00 ET decision:
        # a 7-day lookback from Dec 10 reaches across the decision, and
        # on a sparse deferred leg (APR/MAY 27) the latest bar in the
        # window could be a PRE-decision bar — mixing pre- and
        # post-decision prices into one solve (~11pp error if Dec
        # hiked, ~89pp if it held). Bars at/before the decision instant
        # are rejected outright below.
        start = max(at_et - timedelta(days=7), DECISION_DEC9_ET)
        fetched = fb.fetch_yahoo_intraday(*ym, start, end, at_et=at_et)
        got = fb._last_bar_at(fetched, at_et)
        if got is not None:
            t, close = got
            if t <= DECISION_DEC9_ET:
                raise RuntimeError(
                    f"No post-decision ZQ bar for "
                    f"{fb._yahoo_symbol(*ym)} at or before "
                    f"{at_et.isoformat()}: latest bar {t.isoformat()} "
                    "is at/before the Dec 9 14:00 ET FOMC decision "
                    "(sparse leg — no post-decision trade yet)")
            settlements[label] = close
            bar_ts[label] = t.isoformat()
        else:
            raise RuntimeError(
                f"No ZQ bar for {fb._yahoo_symbol(*ym)} at or before "
                f"{at_et.isoformat()} (no trade in the fetched window)")
        feed_head_ts[label] = max(fetched).isoformat()
    # settled_legs is ALWAYS [] in this strip's window [Dec 10, Jan 27
    # 14:00 ET): no required contract can be settled — JAN 27's meeting
    # is the sunset, FEB/APR/MAY 27's months have not ended — and DEC 26
    # is inert. (Computing it per-contract wrongly listed DEC 26 as
    # settled from Jan 1 with bar_ts None.)
    settled_legs = []
    inert_legs = sorted(_month_key(*ym) for ym in INERT)
    # pre_decision is always True here: at_et >= DECISION_JAN_ET raised
    # above, so at_et is before the Jan decision — and compute() only
    # uses the flag when trade_date == MEETING_JAN.
    out = compute(at_et.date(), settlements, range_date=range_date,
                  pre_decision=True)
    out["kind"] = "zq_post_dec9_intraday_5m"
    out["at_et"] = at_et.isoformat()
    out["bar_ts"] = bar_ts
    out["feed_head_ts"] = feed_head_ts
    out["settled_legs"] = settled_legs
    out["inert_legs"] = inert_legs
    return out


def _to_moves(probs, lo):
    return {round((fb._bucket_lower(k) - lo) / 0.25): v
            for k, v in probs.items()}


def _convolve(a, b):
    out = {}
    for ka, pa in a.items():
        for kb, pb in b.items():
            out[ka + kb] = out.get(ka + kb, 0) + pa * pb / 100.0
    return out


def _from_moves(moves, lo):
    return {fb._range_label(lo + 0.25 * k, lo + 0.25 * (k + 1)): round(v, 1)
            for k, v in sorted(moves.items())}


def _logged_rows():
    if not STRIP_LOG.exists():
        return []
    return [json.loads(ln) for ln in STRIP_LOG.read_text().splitlines()
            if ln.strip()]


def overlap_check():
    """Nov 20 verification. Prints JSON to stdout ONLY — it writes
    nothing to the strip log (a conditional verification row under
    strip-row keys would let a consumer ingest step distributions as
    terminal probabilities).

    Checks, in order:
    1. LIVE FETCH: Yahoo reconciled bars for the Nov 20 session match
       the logged Nov 20 old-strip row's settlements (max diff 0.001)
       for every contract that still serves a bar; a delisted/expired
       contract (NOV 26 after Nov 30) is reported, not fatal — the
       math checks below run on the logged settlements.
    2. OLD REPRODUCTION: fb.compute on those settlements reproduces the
       logged Nov 20 Dec/Jan/Mar/Apr distributions (max diff 0.1pp) —
       guards against environment/solver drift.
    3. CONVOLUTION IDENTITY: the new strip's conditional step
       distributions, convolved with the old strip's Dec step, reproduce
       the old strip's Jan/Mar/Apr (max diff 0.2pp per bucket).
    4. PERTURBATION: +-50bp on DEC 26 / MAR 27 moves NOTHING; +-50bp on
       JAN 27 / FEB 27 / APR 27 / MAY 27 moves >=1 meeting (the check
       has power).
    5. PLACEHOLDER PATH: compute() with the inert DEC 26 / MAR 27
       contracts OMITTED from settlements (INERT_PLACEHOLDER fill)
       reproduces the step distributions exactly — the path intraday
       reads and late-Jan daily rows rely on.
    Returns True iff every check passes.
    """
    td = OVERLAP_DATE
    start = td - timedelta(days=7)
    end = td + timedelta(days=1)
    logged = None
    for ln in (fb.FALLBACK_LOG.read_text().splitlines()
               if fb.FALLBACK_LOG.exists() else []):
        row = json.loads(ln)
        if row.get("trade_date") == td.isoformat():
            logged = row
    if logged is None:
        raise RuntimeError(f"No logged old-strip row for {td}: cannot "
                           "pin the overlap check")
    logged_sett = logged["settlements"]
    # 1. Live fetch vs logged settlements (all seven old-strip contracts).
    live = {}
    for label in logged_sett:
        ym = next(y for y in fb.CONTRACTS if _month_key(*y) == label)
        try:
            bars = fb.fetch_yahoo_bars(*ym, start, end)
            live[label] = bars.get(td)
        except Exception:  # noqa: BLE001 - missing bar is reported below
            live[label] = None
    live_diffs = {k: (None if live[k] is None else round(live[k] - v, 6))
                  for k, v in logged_sett.items()}
    live_present = [k for k, v in live.items() if v is not None]
    # A missing live bar is excused ONLY for an expired contract (its
    # month has ended — e.g. NOV 26 after Nov 30). Any other missing
    # bar (Yahoo down, symbol change) fails the check: requiring just
    # one present bar would let `sett` silently fall back to the
    # logged values with no live verification at all.
    # Host-local date.today() would be wrong: the VM runs UTC, so
    # around month-end midnight it is a day ahead of ET.
    today_et = datetime.now(ET).date()
    today_ym = (today_et.year, today_et.month)
    unexcused = [k for k, v in live.items()
                 if v is None
                 and next(y for y in fb.CONTRACTS
                          if _month_key(*y) == k) >= today_ym]
    fetch_ok = (not unexcused
                and all(abs(live_diffs[k]) <= 0.001
                        for k in live_present))
    # Settlements for the new-strip solve: the six Dec..May contracts.
    # Prefer the LIVE fetch where it MATCHES the log (within 0.001);
    # a live bar that disagrees, or a failed fetch, falls back to the
    # logged value — a delisted/expired contract must not block
    # verification of the math, and a mismatched live bar must not
    # silently replace the pin.
    sett = {}
    for ym in CONTRACTS:
        label = _month_key(*ym)
        sett[label] = (live[label]
                       if (live.get(label) is not None
                           and abs(live_diffs[label]) <= 0.001)
                       else logged_sett[label])
    # 2. Old reproduction.
    old_out = fb.compute(td, logged_sett)
    old_by = {m["date"]: m["probabilities"]
              for m in (old_out["dec"], old_out["jan"], old_out["mar"],
                        old_out["apr"])}
    logged_by = {"2026-12-09": logged["probabilities"],
                 "2027-01-27": logged["jan27"],
                 "2027-03-17": logged["mar27"],
                 "2027-04-28": logged["apr28"]}
    repro_diffs = {}
    for d, probs in logged_by.items():
        for k in sorted(set(probs) | set(old_by[d])):
            repro_diffs[f"{d} {k}"] = round(
                old_by[d].get(k, 0.0) - probs.get(k, 0.0), 1)
    repro_ok = all(abs(v) <= 0.1 for v in repro_diffs.values())
    # 3. Convolution identity.
    new_out = compute(td, sett, conditional=True)
    new_by = {m["date"]: m["probabilities"]
              for m in (new_out["jan"], new_out["mar"], new_out["apr"])}
    # Move indices are relative to the current range's lower bound —
    # the 0-move bucket for BOTH the Dec step and the new-strip steps
    # (both are anchored at current_range). NOT the Dec distribution's
    # lowest bucket: if Dec had cut mass, that would be 3.50 while the
    # new strip's 0-move bucket is 3.75, shifting every convolved
    # bucket +25bp.
    lo = new_out["current_range"][0]
    dec_step = _to_moves(old_by["2026-12-09"], lo)
    conv_diffs = {}
    conv_ok = True
    for d in ("2027-01-27", "2027-03-17", "2027-04-28"):
        conv = _from_moves(_convolve(dec_step, _to_moves(new_by[d], lo)),
                           lo)
        for k in sorted(set(conv) | set(old_by[d])):
            diff = round(conv.get(k, 0.0) - old_by[d].get(k, 0.0), 1)
            conv_diffs[f"{d} {k}"] = diff
            if abs(diff) > 0.2:
                conv_ok = False
    # 4. Perturbation on the new-strip solve. delta is a ZQ price move
    # of 0.50 points = 50bp; the label says so (an earlier version
    # logged "+0.5bp", off by 100x). The hike fields are part of the
    # comparison: the standalone Mar solve behind mar27_hike must be
    # perturbation-tested too, not just the main solve's distributions.
    pert = {}
    pert_ok = True
    base = dict(new_by)
    base_hikes = {"jan27_hike": new_out["jan27_hike"],
                  "mar27_hike": new_out["mar27_hike"]}
    for label in sett:
        for delta in (+0.5, -0.5):
            s2 = dict(sett)
            s2[label] = sett[label] + delta
            out2 = compute(td, s2, conditional=True)
            got = {m["date"]: m["probabilities"]
                   for m in (out2["jan"], out2["mar"], out2["apr"])}
            moved = sorted(d for d in base if got[d] != base[d])
            moved += sorted(f"hike:{k}" for k in base_hikes
                            if out2[k] != base_hikes[k])
            pert[f"{label} {delta * 100:+.0f}bp"] = moved
            ym = next(y for y in CONTRACTS if _month_key(*y) == label)
            if ym in INERT:
                if moved:
                    pert_ok = False
            elif not moved:
                pert_ok = False
    # 5. Placeholder path: omit both inert contracts entirely.
    inert_labels = {_month_key(*ym) for ym in INERT}
    sett_no_inert = {k: v for k, v in sett.items()
                     if k not in inert_labels}
    out_no_inert = compute(td, sett_no_inert, conditional=True)
    no_inert_by = {m["date"]: m["probabilities"]
                   for m in (out_no_inert["jan"], out_no_inert["mar"],
                             out_no_inert["apr"])}
    placeholder_ok = (no_inert_by == new_by
                      and out_no_inert["jan27_hike"]
                      == new_out["jan27_hike"]
                      and out_no_inert["mar27_hike"]
                      == new_out["mar27_hike"])
    # Conditional Jan hold/hike, read off the STEP distribution: its
    # buckets are labeled at the pre-decision anchor (the current
    # range), so the anchor bucket IS 0 moves (Jan holds at the Dec
    # terminal). _step_hike on the conditional distribution with the
    # current range gives exactly this (exact +25bp bucket).
    # The conditional Mar hike is the UNCONDITIONAL March-step hike
    # from the standalone Mar solve in compute() — NOT the old strip's
    # modal-conditioned joint (23.8%).
    cond_jan = new_by["2027-01-27"]
    cond_hold = cond_jan.get(fb._range_label(*new_out["current_range"]),
                             0.0)
    cond_hike = _step_hike(cond_jan, new_out["current_range"])
    cond_mar_hike = new_out["mar27_hike"]
    ok = (fetch_ok and repro_ok and conv_ok and pert_ok
          and placeholder_ok)
    result = {
        "overlap_date": td.isoformat(),
        "old_strip_row": {"dec": old_by["2026-12-09"],
                          "jan": old_by["2027-01-27"],
                          "mar": old_by["2027-03-17"],
                          "apr": old_by["2027-04-28"]},
        "new_conditional_steps": new_by,
        "new_conditional_jan_hold_pct": cond_hold,
        "new_conditional_jan_hike_pct": cond_hike,
        "new_conditional_mar_hike_pct": cond_mar_hike,
        "new_conditional_mar_hike_basis": new_out["mar27_hike_basis"],
        "live_vs_logged_settlements": live_diffs,
        "live_fetch_ok": fetch_ok,
        "old_reproduction_diffs": repro_diffs,
        "old_reproduction_ok": repro_ok,
        "convolution_diffs": conv_diffs,
        "convolution_ok": conv_ok,
        "perturbation": pert,
        "perturbation_ok": pert_ok,
        "placeholder_path_ok": placeholder_ok,
        "effr": new_out["effr"],
        "current_target": new_out["current_target"],
        "all_ok": ok,
    }
    print(json.dumps(result, indent=1))
    return ok


def _insert_row_locked(row):
    """Insert one row in trade_date order under an exclusive lock,
    re-checking idempotency inside the lock: a concurrent run could
    have written the same trade_date between main()'s pre-check and
    this insert. Returns True when the row was written, False when it
    was already present.

    INSERT, not append: a --date backfill (e.g. Dec 10, run after the
    Dec 11 daily row landed) must land BEFORE the Dec 11 row, or a
    rows[-1] consumer silently prices against the older day's
    probabilities. The whole strip window is ~33 rows / ~30 KB.

    ATOMIC REPLACE, not in-place truncate+write: the file is written
    to a temp file in the same directory, flushed + fsynced, then
    os.replace()d onto STRIP_LOG, so an unlocked reader (_logged_rows,
    external consumers) always sees a complete file — never a
    truncated/half-written one. The lock lives on a separate .lock
    file (never replaced, never deleted): flock on the data file
    would not survive the rename, and deleting the lock file would
    break mutual exclusion for a holder of the old inode."""
    RESULTS.mkdir(exist_ok=True)
    lock_path = STRIP_LOG.with_suffix(".lock")
    with open(lock_path, "a+") as lock_f:
        fcntl.flock(lock_f, fcntl.LOCK_EX)
        try:
            rows = _logged_rows()
            if any(r.get("trade_date") == row["trade_date"] for r in rows):
                return False
            rows.append(row)
            rows.sort(key=lambda r: r.get("trade_date", ""))
            tmp_path = STRIP_LOG.with_name(STRIP_LOG.name + ".tmp")
            with open(tmp_path, "w") as tmp:
                for r in rows:
                    tmp.write(json.dumps(r) + "\n")
                tmp.flush()
                os.fsync(tmp.fileno())
            os.replace(tmp_path, STRIP_LOG)
            return True
        finally:
            fcntl.flock(lock_f, fcntl.LOCK_UN)


def _write_row(trade_date, settlements, carried):
    """compute + build_row + locked insert for one trade_date. Returns
    the (status, row) pair main() prints."""
    computed = compute(trade_date, settlements)
    row = build_row(trade_date, settlements, computed, carried=carried)
    if _insert_row_locked(row):
        return "written", row
    return "already_recorded", row


def main(argv):
    """CLI entry. argparse errors exit 2 (argparse's own handling);
    runtime failures (FRED/Yahoo lag, strip not live, sunset, partial
    strip, network/API hiccups) print {"error": ...} JSON to stdout
    and return 1, so cron consumers get parseable stdout on every exit
    path instead of a traceback on stderr with empty stdout. Any
    Exception is caught (network failures surface as URLError /
    TimeoutError / ConnectionError / JSONDecodeError, compute() raises
    ValueError on a bad range_date) — only KeyboardInterrupt /
    SystemExit propagate."""
    try:
        return _main(argv)
    except Exception as e:  # noqa: BLE001 - the CLI contract is JSON+1
        print(json.dumps({"error": f"{type(e).__name__}: {e}"}))
        return 1


def _main(argv):
    parser = argparse.ArgumentParser(
        description="Post-Dec-9 ZQ strip: daily close-to-close rows "
                    "and the Nov 20 overlap check.")
    parser.add_argument("--overlap-check", action="store_true",
                        help="run the Nov 20 overlap verification "
                             "(prints JSON, writes nothing)")
    parser.add_argument("--date", type=date.fromisoformat, default=None,
                        metavar="YYYY-MM-DD",
                        help="backfill one missed trade_date (e.g. the "
                             "Dec 10 row if FRED lagged on the Dec 11 "
                             "run): no expected-weekday rule, but the "
                             "session must be complete and inside the "
                             "strip window")
    args = parser.parse_args(argv)
    if args.overlap_check:
        return 0 if overlap_check() else 1
    if args.date is not None:
        day = args.date
        today_et = datetime.now(ET).date()
        if day >= today_et:
            print(json.dumps({"error": f"--date {day} is not a completed "
                              "session yet"}))
            return 1
        if day.weekday() >= 5:
            print(json.dumps({"error": f"--date {day} is a weekend"}))
            return 1
        if day < VALID_FROM or day >= MEETING_JAN:
            print(json.dumps({"error": f"--date {day} is outside the "
                              "strip window Dec 10, 2026 – Jan 26, 2027"}))
            return 1
        if any(r.get("trade_date") == day.isoformat()
               for r in _logged_rows()):
            print(json.dumps({"trade_date": day.isoformat(),
                              "status": "already_recorded",
                              "action": "no append"}))
            return 0
        bars = _fetch_bars(day)
        settlements, carried = _fetch_settlements(day, bars)
        status, row = _write_row(day, settlements, carried)
        print(json.dumps({**row, "status": status}))
        return 0
    # Daily path: FAST idempotency check BEFORE newest_settle_day() —
    # a same-day re-run must not hit Yahoo 6x before discovering the
    # row is already recorded (the expected trade_date is known from
    # the clock alone). _insert_row_locked re-checks inside the lock
    # for the concurrent case.
    today_et = datetime.now(ET).date()
    expected = fb._latest_weekday_before(today_et)
    if any(r.get("trade_date") == expected.isoformat()
           for r in _logged_rows()):
        print(json.dumps({"trade_date": expected.isoformat(),
                          "status": "already_recorded",
                          "action": "no append"}))
        return 0
    trade_date, settlements, carried = newest_settle_day()
    status, row = _write_row(trade_date, settlements, carried)
    print(json.dumps({**row, "status": status}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

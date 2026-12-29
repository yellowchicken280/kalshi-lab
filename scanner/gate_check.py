#!/usr/bin/env python3
"""gate_check.py — mechanical gate check (revamp item 12a, methodology.md SS2).

A deterministic checker that verifies a thesis draft mechanically BEFORE it
reaches Gemini red-team — and, once a red-team PASS is on file, before
arming. A thesis failing this gate goes back for revision without spending
a red-team run (or an arming decision). It enforces the bars; it never
relaxes them. Exit 0 = PASS, 1 = FAIL, 2 = usage error.

Usage:
  gate_check.py --thesis T-019              full gate (all six checks)
  gate_check.py --thesis T-019 --pre-redteam
      mechanical math only (checks 1-4 + 6); check 5 reports N/A
      ("not yet run") because no red-team verdict can exist yet.
      This is the mode the revamp means by "before Gemini sees it".
  gate_check.py --selftest                  T-009 must PASS, T-018 must FAIL

What it checks (one line of output per check):
  1. arming-bars  SS2 six graduation bars stated with numbers in theses.md
                   (full path), or the SS2b replacement for probationary
                   theses (mechanism + invalidation + +EV; bars 1-3 replaced
                   by the bayes bar, bar 5 deferred to check 5).
  2. bayes-math   SS2b inputs present (prior, observations, catalyst) and the
                   posterior / MC / factor / size math RECOMPUTED via
                   bayes_arm.py and compared to the thesis's claimed numbers.
                   Full-path theses: N/A.
  3. fee-math     Kalshi taker fee recomputed from the thesis's stated fee
                   claims and from its order rows in live_trades.jsonl;
                   net edge recomputed. PMUS legs: the taker coefficient
                   checked against the S-069 rebate window (net 0.02085
                   Nov 21-Dec 31 2026, gross 0.0695 outside).
  4. cap-math     factors.json entry exists (the live harness FAILS CLOSED
                   without one); portfolio read from the bayes plan and
                   cross-checked against the NEWEST dated cap statement in
                   OTHER thesis sections (never the candidate's own
                   unverified figure; 10% tolerance — equity moves; a
                   statement >30 days older than the latest trade is
                   stale); caps recomputed in integer cents via
                   sizing.cap_cents; per-position max loss and
                   factor-bucket max checked for the candidate's planned
                   positions plus currently-open lots rebuilt from
                   live_trades.jsonl (order + close_pnl). A corrupt line
                   in the trade journal fails the check: a skipped row
                   would hide open risk.
  5. redteam      Latest arming-scope verdict recorded in the thesis text,
                   with its transcript in gemini_logs/ agreeing; journal
                   cross-check on arming rows only (weekly/position rows
                   excluded). PASS clears ONLY on a trailing fenced-JSON
                   PASS (the constructive red-team format); a prose
                   KEEP/EXIT never clears a new draft. (Old transcripts are
                   human-read only for the PASS decision, per
                   second_opinion.py.)
  6. catalyst     The thesis's trigger is a named, dated catalyst that
                   appears in catalysts.md (same month-day + event keyword
                   on a curated bullet).

Fee math is EXACT integer arithmetic here, not the float formula in
live_trade.py: ceil(0.07*C*P*(1-P)) with P in cents is
(7*C*p*(100-p) + 9999) // 10000. live_trade.py's math.ceil on floats
overcharges by 1c at exact-integer fees (4 contracts at 50c: exact 7c,
float 8c, because 0.07*100 == 7.000000000000001). The checker verifies
against the TRUE rule and flags journal rows that disagree; the float
quirk in live_trade.py is a separate follow-up, not something this
checker can fix.

Deliberate duplication (do not "fix" by importing): the fee helpers,
the trailing-JSON verdict parser, and the lot accounting here mirror
live_trade.py / pmus_pairs.py / second_opinion.py instead of importing
them, because importing any of those pulls in the live-trading module
graph (keys, clients, order paths) — which a mechanical gate checker
must never touch. The only imports beyond the stdlib are bayes_arm and
sizing (pure math). If a mirrored formula ever drifts from its source,
the selftest's recomputation checks (T-009's 14 journal rows, T-018's
stated fee/edge) are the tripwire.

Legacy rule (retrospective only, NOT a relaxation): a thesis in the
frozen LEGACY_THESIS_IDS set (armed/settled/closed before the
2026-11-20 bars-as-numbers discipline) reports N/A on checks 1, 3,
and 5 with the reason stated. The set is frozen because the cutoff is
in the past — a post-revamp thesis can never earn N/A by being listed
or by a stray pre-cutoff date. A DRAFT/PAPER thesis never gets N/A on
those checks: missing evidence FAILS. The overall verdict is PASS
iff no check FAILs.
"""
import argparse
import calendar
import copy
import json
import math
import re
import sys
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, ROUND_CEILING
from functools import lru_cache
from pathlib import Path
from zoneinfo import ZoneInfo

import bayes_arm
import sizing as sz

BASE = Path(__file__).resolve().parent
REPO = BASE.parent
THESES = BASE / "theses.md"
CATALYSTS = BASE / "catalysts.md"
FACTORS = BASE / "factors.json"
JOURNAL = BASE / "results" / "second_opinion.jsonl"
TRADES = BASE / "results" / "live_trades.jsonl"
GEMINI_LOGS = REPO / "gemini_logs"

# Bars, from methodology.md SS2 / SS2b / SS6 (never widen these here).
PAPER_TRADES_MIN = 10
SIGNAL_DAYS_MIN = 20
CONCENTRATION_MAX_PCT = 40.0
LEGACY_CUTOFF = date(2026, 11, 20)  # revamp: bars-as-numbers discipline

# PMUS taker-fee regime (sources.md S-069; mirrors pmus_pairs.py).
# 70% API taker rebate Nov 21-Dec 31, 2026: net 0.0695 * 0.30 = 0.02085.
# Coefficients as exact rationals: net 2085/100000, gross 695/10000.
PMUS_NET_NUM, PMUS_NET_DEN = 2085, 10 ** 7     # per-contract fee denominator
PMUS_GROSS_NUM, PMUS_GROSS_DEN = 695, 10 ** 6
PMUS_NET_COEF = 0.02085
PMUS_GROSS_COEF = 0.0695
PMUS_REBATE_START = date(2026, 11, 21)
PMUS_REBATE_END = date(2026, 12, 31)  # inclusive

ET = ZoneInfo("America/New_York")


def _pmus_rebate_day(when):
    """The ET calendar day of a trade, for the S-069 window. A naive
    datetime is ambiguous — the VM's local date is not the trade's ET
    date (2026-11-21T01:30Z is Nov 20 20:30 EST, pre-rebate) — and
    raises instead of guessing."""
    if isinstance(when, str):
        s = when.strip()
        try:
            when = date.fromisoformat(s)
        except ValueError:
            if s.endswith(("Z", "z")):
                s = s[:-1] + "+00:00"
            try:
                when = datetime.fromisoformat(s)
            except ValueError:
                raise ValueError(f"PMUS date {when!r} is not an ISO date")
    if isinstance(when, datetime):
        if when.tzinfo is None:
            raise ValueError("PMUS datetime has no timezone (ET day is "
                             "ambiguous)")
        return when.astimezone(ET).date()
    if isinstance(when, date):
        return when
    raise ValueError(f"PMUS date {when!r} is not a date/datetime")


def _is_pmus_rebate(when):
    d = _pmus_rebate_day(when)
    return PMUS_REBATE_START <= d <= PMUS_REBATE_END

MONTH_ABBR = [m.lower() for m in calendar.month_abbr if m]
MONTH_FULL = [m.lower() for m in calendar.month_name if m]
# month number -> spellings that can appear in text ("sept" included;
# calendar has no "sept").
MONTH_NAMES = {i + 1: [MONTH_ABBR[i], MONTH_FULL[i]] + (
    ["sept"] if i + 1 == 9 else []) for i in range(12)}
MONTH_NUM = {}
for _n, _names in MONTH_NAMES.items():
    for _nm in _names:
        MONTH_NUM[_nm] = _n
# Month words that are also ordinary English words: only trust them
# capitalised ("May 5" is a date; "may 5c" is a modal + a price).
AMBIGUOUS_MONTHS = {"may", "march"}
# Event keywords check 6 recognises (catalyst families in catalysts.md).
EVENT_KEYWORDS = ("cpi", "ppi", "fomc", "payroll", "minutes",
                  "retail sales", "pce", "gdp", "opex", "election",
                  "midterm", "claims", "jolts", "nba", "nfl", "bowl",
                  "epl", "nhl")


def pmus_fee_coefficient(when):
    """PMUS taker coefficient for a date (S-069 window, ET calendar days)."""
    return PMUS_NET_COEF if _is_pmus_rebate(when) else PMUS_GROSS_COEF


def _whole_int(x, label):
    """A whole number (for prices in cents and contract counts): int()
    would silently truncate 28.999999999999996 (0.29*100) to 28 and
    turn dollar inputs (0.50) into 0. A float rounds only when within
    1e-9 of an integer; 1.5 raises instead of truncating to 1. A bool
    is not a number (True == 1 in Python)."""
    if isinstance(x, bool):
        raise ValueError(f"{label} {x!r} is a bool, not a number")
    try:
        f = float(x)
    except (TypeError, ValueError):
        raise ValueError(f"{label} {x!r} is not numeric")
    if not math.isfinite(f) or abs(f - round(f)) > 1e-9:
        raise ValueError(f"{label} {x!r} is not a whole number")
    return int(round(f))


def _price_int(price_c):
    """A price in cents must be a whole number of cents."""
    return _whole_int(price_c, "price")


def _count_int(count):
    """A contract count must be a positive integer."""
    n = _whole_int(count, "count")
    if n <= 0:
        raise ValueError(f"count {count!r} must be > 0")
    return n


def _num(x):
    """float(x), but a bool is not a number: JSON `true` must not
    become a 1.0 price, prior, or portfolio (True == 1 in Python).
    Raises ValueError on bools; ValueError or TypeError on
    non-numerics (float(None) is a TypeError)."""
    if isinstance(x, bool):
        raise ValueError(f"{x!r} is a bool, not a number")
    return float(x)


VENUE_ALIASES = {"kalshi": "kalshi", "pmus": "pmus",
                 "polymarket": "pmus", "polymarket_us": "pmus",
                 "polymarket us": "pmus"}


def _venue(name):
    """Normalise a venue spelling; unknown venues raise instead of
    silently falling back to Kalshi fees."""
    v = VENUE_ALIASES.get(str(name or "").strip().lower())
    if v is None:
        raise ValueError(f"unknown venue {name!r}")
    return v


def kalshi_fee_cents(count, price_c):
    """Kalshi taker fee per order, ceil'd to the cent — EXACT integer math.

    ceil(0.07 * C * P * (1-P)) with P = price_c/100 is
    ceil(7*C*p*(100-p) / 10000). live_trade.py's math.ceil on floats
    overcharges by 1c when the exact fee is an integer (4 @ 50c: 7c
    exact, 8c float); the checker verifies the true rule.
    """
    n = _count_int(count)
    p = _price_int(price_c)
    if not 0 < p < 100:
        raise ValueError(f"Kalshi price {p}c outside (0, 100)")
    return (7 * n * p * (100 - p) + 9999) // 10000


def pmus_fee_cents(count, price_c, when):
    """PMUS taker fee per order, ceil'd, min 1c — exact integer math.

    ceil(coef * C * p * (1-p) * 100) with p = price_c/100 is
    ceil(coef_num * C * p * (100-p) / (coef_den * 100)); the rationals
    above fold the /100 into the denominator. The net/gross branch is
    taken on the DATE WINDOW directly, never on a float comparison
    (0.02085 == 0.02085 is exact here, but the window is the source
    of truth, not the float)."""
    n = _count_int(count)
    p = _price_int(price_c)
    if not 0 < p < 100:
        raise ValueError(f"PMUS price {p}c outside (0, 100)")
    num, den = ((PMUS_NET_NUM, PMUS_NET_DEN)
                if _is_pmus_rebate(when)
                else (PMUS_GROSS_NUM, PMUS_GROSS_DEN))
    return max(1, (num * n * p * (100 - p) + den - 1) // den)


def fee_cents(count, price_c, venue, when=None):
    """Taker fee per order for a venue ('kalshi' | 'pmus')."""
    v = _venue(venue)
    if v == "pmus":
        if when is None:
            raise ValueError("fee_cents: PMUS fee needs a date (S-069 "
                             "window is date-dependent)")
        return pmus_fee_cents(count, price_c, when)
    return kalshi_fee_cents(count, price_c)


def _ceil_claim_cents(coef_s, count, p1s, p2s):
    """Exact fee cents for a ceil(...) claim: ceil(coef*C*p1*p2*100).

    Decimal from the raw strings: sub-cent PMUS prices (p1=0.025 is
    2.5c) are exact here, where round(p1*100) banker's-rounds 2.5 to 2
    and understates the fee. Whole-cent claims agree with the
    integer-cent helpers exactly (including exact-integer fees).
    A zero count or a zero/one price is not a trade: the integer
    helpers reject them, so this does too."""
    p1 = Decimal(p1s)
    p2 = Decimal(p2s)
    if count <= 0:
        raise ValueError(f"ceil claim count {count} not > 0")
    if not 0 < p1 < 1 or not 0 < p2 < 1:
        raise ValueError(f"ceil claim price {p1s} outside (0, 1)")
    return int((Decimal(coef_s) * count * p1 * p2 * 100)
               .to_integral_value(rounding=ROUND_CEILING))


class Check:
    """One gate-check result: name, expected, found, status."""

    def __init__(self, name, expected, found, status):
        assert status in ("PASS", "FAIL", "N/A")
        self.name = name
        self.expected = expected
        self.found = found
        self.status = status

    def line(self):
        return (f"[{self.status:^4}] {self.name} | expected: {self.expected} "
                f"| found: {self.found}")


# ------------------------------------------------------------ cached reads

@lru_cache(maxsize=None)
def _read_text(path):
    return Path(path).read_text(encoding="utf-8")


@lru_cache(maxsize=None)
def _read_json_raw(path):
    """Cached JSON parse (private): the returned dict is SHARED — never
    hand it to a caller that might mutate it (see _read_json)."""
    try:
        data = json.loads(_read_text(path))
    except json.JSONDecodeError as e:
        raise ValueError(f"{path}: malformed JSON ({e})")
    if not isinstance(data, dict):
        raise ValueError(f"{path}: JSON is not an object")
    return data


def _read_json(path):
    """A JSON file as a dict (a fresh deep copy per call: the cached
    object must never be mutated by a caller). Malformed JSON or a
    non-object raises ValueError (never a traceback): run_gate fails
    the dependent check closed on it."""
    return copy.deepcopy(_read_json_raw(path))


@lru_cache(maxsize=None)
def _read_jsonl_raw(path):
    """Cached JSONL parse (private): the returned row dicts are SHARED
    — never hand them to a caller that might mutate them."""
    rows = []
    problems = []
    try:
        text = _read_text(path)
    except FileNotFoundError:
        return (), "missing file"
    for i, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            problems.append(i)
            continue
        if isinstance(row, dict):
            rows.append(row)
        else:
            problems.append(i)
    problem = (f"{len(problems)} corrupt line(s): "
               f"{', '.join(map(str, problems[:3]))}" if problems else None)
    return tuple(rows), problem


def _read_jsonl(path):
    """JSONL rows as (rows_tuple, problem_or_None) — a fresh deep copy
    of the rows per call (the cached objects must never be mutated).
    Corrupt lines and missing files are REPORTED, never silently
    skipped: a corrupt line in the trade journal undercounts open
    lots, and a corrupt line in the red-team journal can hide a KILL
    — the checks that depend on the file must fail closed on it. A
    line that parses as valid JSON but is not an object (null, 123,
    [...]) is corrupt too. The problem travels WITH the rows (no
    module-global state), so a caller can never read the rows without
    seeing the problem."""
    rows, problem = _read_jsonl_raw(path)
    return tuple(copy.deepcopy(r) for r in rows), problem


def _jsonl_rows(path):
    """JSONL rows for a path (the cached _read_jsonl read). Rows alone
    do NOT carry the problem: a caller that depends on the file must
    also check _jsonl_problem (same cached read, no extra I/O)."""
    return _read_jsonl(path)[0]


def _jsonl_problem(path):
    """Human-readable problem for a JSONL source, or None."""
    return _read_jsonl(path)[1]


def _norm_text(s):
    """Normalise minus signs so a negative number never parses as
    positive. U+2212 (unicode minus) always becomes '-'. An en/em-dash
    becomes '-' in unary-minus position: at start, after ':' / '(' /
    '=', or spaced after a label/word and before a cent/money figure
    ('Net edge: –2.5c', 'net –2.5c', 'net –$2.00'). A dash between
    two numbers ('$2–$4', '$2 – $4') is a RANGE and keeps its dash,
    a dash attached to a word ('Paper P&L—$5.50') is punctuation,
    and a spaced dash before a COUNT ('5.0c — 10 contracts', '2c –
    4c', 'Dec 10 — Jan 11', 'Jan — Feb 11') is punctuation, not a
    minus: converting it would invent a subtraction ('5.0c - 10
    contracts' = -5.0c). The discriminator is what FOLLOWS the
    dash: a cent/money figure ('3.0c', '$2.00') is a minus, a count
    ('10 contracts', '2x cap') or a date ('Jan 11') is an aside.
    After an operand the dash is a minus only inside an equation
    ('5.0c – 7.5c = -2.5c', where '=' follows in the clause); a
    bare '2c – 4c' is a range."""
    s = str(s).replace("\u2212", "-")

    def _dash(m):
        ws, before = m.group(1), s[:m.start()].rstrip()
        if before and (before[-1].isdigit() or before[-1] == "$"):
            return m.group(0)  # range dash between numbers: keep
        if ws:
            # Spaced dash. A money figure after the dash is a minus
            # ('net –$2.00'); after a separator (':', '=', '(') it
            # is a unary minus ('Net edge: –2.5c'). After an operand
            # ('5.0c – 7.5c') it is a minus only inside an equation
            # ('=' later in the clause); a bare '2c – 4c' is a
            # range. After a word it is a minus before a cent/money
            # figure ('gross – 3.0c') and an aside before a count
            # ('(gross) – 10 contracts') or a date ('Jan — Feb 11').
            after = s[m.end():]
            if re.match(r"\s*\$", after):
                return ws + "-"
            if before and before[-1] in ":=(,":
                return ws + "-"
            if re.search(r"\d\s*(?:c|¢|%|contracts?|pairs?|legs?|"
                         r"trades?)?\s*$", before):
                clause = re.split(r"[\n,;]", after, maxsplit=1)[0]
                if (re.match(r"\s*[+-]?[\d.]+\s*(?:c(?!\w)|cents?|¢)",
                               after)
                        and "=" in clause):
                    return ws + "-"
                return m.group(0)
            if re.match(r"\s*[+-]?[\d.]+\s*(?:c(?!\w)|cents?|¢|%)",
                          after):
                return ws + "-"
            return m.group(0)
        if not before or before[-1] in ":(=":
            return "-"  # attached dash at start / after : ( =
        # Attached dash after a unit inside an equation ('5.0c–7.5c =
        # -2.5c') is a minus; a bare '2c–4c' is a range.
        if re.match(r"\s*\$?\s*[+-]?[\d.]+\s*(?:c(?!\w)|cents?|¢)",
                    s[m.end():]):
            clause = re.split(r"[\n,;]", s[m.end():], maxsplit=1)[0]
            if "=" in clause:
                return "-"
        return m.group(0)  # attached dash after a word: punctuation

    return re.sub(r"(\s*)[–—](?=\s*\$?[\d])", _dash, s)


def _to_float(s):
    """'$-4.92' / '-$4.92' / '+3.2' / '1,234.5' -> float. Signs matter:
    a negative number must never parse as positive."""
    return float(_norm_text(s).replace(",", "").replace("$", "")
                 .replace(" ", ""))


# ---------------------------------------------------------------- helpers

def thesis_section(thesis_id):
    text = _read_text(THESES)
    m = re.search(rf"^## {re.escape(thesis_id)}\b(.*?)(?=^## |\Z)",
                  text, re.M | re.S)
    if not m:
        raise SystemExit(f"thesis {thesis_id} not found in theses.md")
    # Normalise unicode minus/dash once here: every downstream regex
    # then sees ASCII '-', so a unicode-minus negative can never
    # parse as positive.
    return _norm_text(m.group(0).strip())


def _bullets(section):
    """Split a thesis section into its top-level '- ' bullets (with
    their indented continuation lines attached)."""
    return re.split(r"(?m)(?=^- )", section)


def _is_journal_bullet(bullet):
    """A dated journal entry: '- 2026-..', '- **Note 2026-..', '- **Note:**
    2026-..', or '- **Note (2026-..):**'. The Note must carry a FULL
    ISO date: '- Note: 2026-2027 cycle' is not a journal bullet, and
    a definition bullet that merely mentions a year ('- **Note:** No
    trading during 2026 FOMC blackout') is NOT one either — the bold
    may close before the date ('Note:** 2026-..'), so an optional
    '**' is allowed between the colon and the date."""
    first = bullet.splitlines()[0] if bullet.splitlines() else ""
    return bool(re.match(
        r"^- (?:\*\*)?(?:Note\s+20\d\d-\d\d-\d\d"
        r"|Note:?\s*(?:\*\*)?\s*20\d\d-\d\d-\d\d"
        r"|Note\s*\(20\d\d-\d\d-\d\d\)|20\d\d-\d\d-\d\d)", first))


def all_sections():
    """theses.md split into (thesis_id, section) in file order."""
    text = _read_text(THESES)
    out = []
    for m in re.finditer(r"^## (T-\d+)\b(.*?)(?=^## |\Z)", text, re.M | re.S):
        out.append((m.group(1), _norm_text(m.group(0).strip())))
    return out


def status_of(section):
    """The '**Status:** ...' header bullet (anchored to the header, so
    a journal note mentioning **Status:** cannot shadow a missing
    header bullet; the colon may sit inside or outside the bold)."""
    m = re.search(r"^\s*-\s*\*\*Status:?\*\*:?\s*([^\n]+)",
                  header_of(section), re.M)
    return m.group(1).strip() if m else ""


def header_of(section):
    """Header bullets: the section's definition bullets (Status,
    Hypothesis, Mechanism, Entry trigger, ...) with the dated journal
    bullets removed. Journal entries are interleaved with definition
    bullets in theses.md (a Note can sit between Status and
    Hypothesis), so this FILTERS bullets rather than truncating at the
    first journal line — truncating would discard definition bullets
    that follow a Note. Journal bullets are evidence, not the trade
    definition — fee/catalyst/bar parsing must not mine them."""
    return "".join(b for b in _bullets(section)
                   if not _is_journal_bullet(b))


# Legacy theses, FROZEN at the 2026-11-20 revamp. The cutoff is in the
# past, so this set cannot grow: a post-revamp thesis can never earn
# N/A by being listed, by having a pre-cutoff paper note, or by a
# stray date in the LIVE-ARMED section (the dynamic inference this
# replaces had exactly that fail-open). Ground truth, verified
# 2026-11-21 against theses.md + live_trades.jsonl:
# - LIVE-ARMED list at revamp (armed, listed 2026-10-02): T-001,
#   T-002, T-005, T-007, T-008, T-009. (T-001/T-002/T-005/T-008 never
#   filled; the list is the arming record.)
# - First live fill before the cutoff: T-012 (2026-10-22), T-016
#   (2026-11-04).
# - Closed before the cutoff with live-trade evidence in the status
#   line, predating the journal's coverage (first journal fill is
#   2026-10-03): T-010 (invalidated 2026-10-02, '-7c fee'), T-011
#   (settled 2026-10-02, '+$4.68 realized: 5x YES @ 6c avg').
# A DRAFT/PAPER thesis is never in this set: missing evidence FAILS.
LEGACY_THESIS_IDS = frozenset({
    "T-001", "T-002", "T-005", "T-007", "T-008", "T-009",
    "T-010", "T-011", "T-012", "T-016",
})


def is_probationary(section, thesis_id):
    """Probationary (SS2b) iff the status/title says so, or a bayes plan
    file exists for a thesis that has not graduated. A leftover plan
    file must not keep an armed/settled/closed/graduated thesis on the
    probationary path, and negations ('not probationary', 'graduated
    from probationary', 'no longer probationary', 'formerly
    probationary', 'non-probationary', 'ex-probationary') do not
    count: a thesis that GRADUATED from probationary takes the full
    path. A malformed plan file is not probationary evidence (the
    bayes check fails on it separately); it must not raise here.
    The status word is matched on a word boundary: 'LIVE-ARMED' and
    a bolded '**ARMED**' are terminal states too (a hyphen after the
    word does not un-match it), while 'lively' / 'paper-trading'
    still do not match ('paper-trading' is a paper thesis)."""
    status = status_of(section).lower().lstrip("*").strip()
    title = section.splitlines()[0].lower() if section.splitlines() else ""
    text = re.sub(r"(not|no longer|formerly|graduated from)\s+"
                  r"probationary", "", f"{status} {title}")
    text = re.sub(r"ex-probationary|non-probationary", "", text)
    if "probationary" in text:
        return True
    if re.match(r"(armed|settled|closed|live|graduated|paper)"
                r"(?!\w)", status):
        return False
    try:
        plan = load_bayes_plan(thesis_id)
    except ValueError:
        return False
    if plan is None:
        return False
    return True  # a plan exists and the status matched no terminal word


def _month_day_matches(s):
    """Yield (pos, month, day, year|None) for each valid 'Month D' in s.

    Guards: 'may'/'march' only count capitalised; the day must be a
    real calendar day (Feb 30 / Nov 31 rejected — Feb 29 allowed when
    no year is given, since the year is unknown); the day must not be
    a strike ('Dec 25c'), a time ('Dec 08:30'), or the first two
    digits of a year ('Nov 2026')."""
    names = "|".join(sorted(MONTH_NUM, key=len, reverse=True))
    pat = (r"\b(" + names + r")\.?\s+0?(\d{1,2})(?:st|nd|rd|th)?(?!\d)"
           r"(?:\s*,?\s*(\d{4}))?")
    for m in re.finditer(pat, s, re.I):
        word = m.group(1)
        if word.lower() in AMBIGUOUS_MONTHS and not word[:1].isupper():
            continue
        day = int(m.group(2))
        year = int(m.group(3)) if m.group(3) else None
        if not 1 <= day <= 31:
            continue
        if day > calendar.monthrange(year or 2000, MONTH_NUM[word.lower()])[1]:
            continue
        after = s[m.end():]
        if after.startswith("c"):
            continue  # 'Dec 25c' is a strike price, not a date
        if re.match(r":\d", after):
            continue  # 'Dec 08:30' is a time, not a date
        if re.match(r"\.\d|%|¢", after):
            continue  # 'Dec 4.5%' / 'Dec 25%' / 'Dec 25¢' are rates
            # and prices, not dates
        yield (m.start(), MONTH_NUM[word.lower()], day, year)


def parse_month_day(s):
    """First 'Month D' / 'Month D, YYYY' in s -> (month, day, year|None).
    Accepts full names, 3-letter abbreviations, 'Sept', and ordinal
    suffixes ('Dec 1st'). See _month_day_matches for the guards."""
    for _pos, month, day, year in _month_day_matches(s):
        return (month, day, year)
    return None


def _first_date(text, default_year=None):
    """The EARLIEST-OCCURRING date in text: ISO 'YYYY-MM-DD' or
    'Month D[, YYYY]'. The first date in the text wins — an ISO expiry
    later in a bullet must not outrank the bullet's own leading date
    ('Oct 15: for 2026-12-31 contract' is Oct 15), and an ISO date in
    a plan catalyst must not be skipped for an earlier header line.
    Yearless dates take their year from the TEXT itself (the first
    year-bearing date in it) or from an explicit default_year — NEVER
    from the wall clock: a 2026 thesis run in Jan 2027 must still read
    'Dec 10' as 2026-12-10, and 'Jan 15' in a 2026 record as
    2026-01-15. With no year available anywhere, a yearless date is
    not a date."""
    if default_year is None:
        for m in re.finditer(r"(20\d\d-\d\d-\d\d)", text):
            try:
                default_year = date.fromisoformat(m.group(1)).year
                break
            except ValueError:
                continue
        if default_year is None:
            for _pos, _mo, _d, y in _month_day_matches(text):
                if y is not None:
                    default_year = y
                    break
    best = None  # (pos, date)
    for m in re.finditer(r"(20\d\d-\d\d-\d\d)", text):
        try:
            d = date.fromisoformat(m.group(1))
        except ValueError:
            continue
        if best is None or m.start() < best[0]:
            best = (m.start(), d)
    for pos, month, day, year in _month_day_matches(text):
        if year is None and default_year is None:
            continue  # yearless and no year context: not a date
        try:
            d = date(year or default_year, month, day)
        except ValueError:
            continue
        if best is None or pos < best[0]:
            best = (pos, d)
    return best[1] if best else None


def has_pmus_legs(header):
    """True iff the header states PMUS trade legs, not a mere
    cross-venue mention ('PMUS BBO reads', 'PMUS screen'). Three
    forms count: venue-first ('PMUS — buy YES at 45c', 'Polymarket
    US: sell NO @ 30c'), venue adjacent to a price ('PMUS @ 45c'),
    or action-then-venue ('buy YES on PMUS'). The verb and the venue
    must sit in the SAME clause (no ','/';'/'.' between them):
    'When PMUS BBO reads > 55c, buy Kalshi YES @ 50c' is a Kalshi
    thesis cross-checking PMUS, and 'Buy Kalshi YES at 45c and sell
    PMUS YES at 52c' IS a PMUS thesis (the 'sell PMUS' leg). A verb
    followed by 'kalshi' ('PMUS buy Kalshi YES') is a Kalshi leg,
    not a PMUS one. A bare side + price after the venue ('PMUS NO at
    50c', 'Leg 2 (PMUS): 10x NO at 50c') is a leg too: no verb, but a
    side and a price in the same clause is a trade, not a mention
    ('PMUS NO vote' has no price and does not match)."""
    venue = r"\b(?:pmus|polymarket(?:[_\s]+us)?)\b"
    # Venue-first: verb in the same clause after the venue, followed
    # by its side ('PMUS — buy YES', 'Polymarket US: sell NO'). The
    # side requirement stops 'PMUS screen says sell' (a signal
    # description, not a leg) from matching, and the 12-char label
    # gap stops 'PMUS screen says sell NO'.
    for m in re.finditer(
            venue + r"[^,;.\n]{0,12}?\b(?:buy|sell)\b\s+(?:\d+\s*x\s+)?"
            r"(?:YES|NO)\b", header, re.I):
        if "kalshi" in m.group(0).lower():
            continue
        if re.match(r"\s+kalshi\b", header[m.end():m.end() + 12], re.I):
            continue  # the verb is 'buy Kalshi ...'
        return True
    # Venue-first with a bare side + price ('PMUS NO at 50c', 'Leg 2
    # (PMUS): 10x NO at 50c'). The 12-char label gap stops 'PMUS
    # screen says sell NO'; the price requirement stops 'PMUS NO
    # vote'; a 'kalshi' in the match is a Kalshi leg, not a PMUS one.
    for m in re.finditer(
            venue + r"[^,;.\n]{0,12}?(?:\d+\s*x\s+)?(?:YES|NO)\b"
            r"[^,;.\n]{0,12}?(?:@|at)\s*\$?\d", header, re.I):
        if "kalshi" in m.group(0).lower():
            continue
        return True
    # Venue adjacent to a price ('PMUS @ 45c'). The gap may not cross
    # a clause boundary (',', ';', '.') — 'vs PMUS, buy Kalshi @ 50c'
    # is a Kalshi leg — and a 'kalshi' in the gap is one too.
    m = re.search(venue + r"[^,;.\n]{0,20}?@", header, re.I)
    if m and "kalshi" not in m.group(0).lower():
        return True
    # Action-then-venue: same clause, no 'kalshi' between verb and
    # venue.
    kgap = r"(?:(?!\bkalshi\b)[^,;.\n]){0,40}?"
    if re.search(r"\b(?:buy|sell)\b" + kgap + venue, header, re.I):
        return True
    return False


def load_bayes_plan(thesis_id):
    path = BASE / f"{thesis_id}_bayes_plan.json"
    if not path.exists():
        return None
    return _read_json(path)


def load_bayes_out(thesis_id):
    path = BASE / f"{thesis_id}_bayes_out.json"
    if not path.exists():
        return None
    return _read_json(path)


# (latest_cap_statement lives with check 4, below: it needs _bullets.)

# ------------------------------------------------------- red-team parsing

# Trailing fenced-JSON verdict block (mirrors second_opinion.py's
# JSON_BLOCK_RE + parse_redteam_verdict; see module docstring for why
# this is a local copy, not an import).
JSON_BLOCK_RE = re.compile(
    r"```(?:[ \t]*json\b)?((?:(?!```).)*)```\s*\Z", re.S | re.I)
OLD_VERDICT_RE = re.compile(
    r"VERDICT:\s*(KILL|REVISE|PASS|EXIT|KEEP|REDUCE)\b", re.I)
OLD_TO_NEW = {"EXIT": "KILL", "KEEP": "PASS", "REDUCE": "REVISE"}


def parse_json_verdict(text):
    """Verdict from a trailing fenced ```json block, else None.

    A PASS carrying repairs is NO VERDICT (fail closed); a REVISE with
    no complete repairs is NO VERDICT. Matches parse_redteam_verdict
    for the verdict decision (repairs not returned here). Round-2
    coercion is not applied: a round-2 REVISE is not a PASS either
    way, so the gate outcome is identical. Top-level keys are
    lowercased first: {"verdict": "PASS", "Repairs": [...]} is a PASS
    with repairs, i.e. NO VERDICT."""
    if not isinstance(text, str):
        return None
    m = JSON_BLOCK_RE.search(text)
    if not m:
        return None
    try:
        data = json.loads(m.group(1))
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict):
        return None
    data = {str(k).lower(): v for k, v in data.items()}
    verdict = data.get("verdict")
    verdict = verdict.strip().upper() if isinstance(verdict, str) else None
    if verdict not in ("KILL", "REVISE", "PASS"):
        return None
    if verdict == "PASS" and data.get("repairs"):
        return None
    if verdict == "REVISE":
        raw = data.get("repairs")
        if not isinstance(raw, list) or not raw:
            return None
        for r in raw:
            if not isinstance(r, dict):
                return None
            low = {str(k).lower(): v for k, v in r.items()}
            if not all(isinstance(low.get(k), str) and low[k].strip()
                       for k in ("problem", "fix", "verify")):
                return None
    return verdict


def prose_verdict(text):
    """Last prose 'VERDICT: X' line (old KEEP/REDUCE/EXIT era), new-mapped.
    REPORTING ONLY: a prose verdict never clears the gate (see check 5)."""
    if not isinstance(text, str):
        return None
    hits = OLD_VERDICT_RE.findall(text)
    if not hits:
        return None
    v = hits[-1].upper()
    return OLD_TO_NEW.get(v, v)


def journal_arming_rows(thesis_id):
    """Arming-scope red-team journal rows for a thesis, in order.

    Mirrors second_opinion._redteam_rows (mode redteam, scope defaults
    to arming). Two guards the old journal needs, because pre-revamp
    rows carry no scope field:
    - prompt_ctx starting with 'weekly' is a weekly position check;
    - a scope-less row whose prompt_ctx describes a live position
      ('live +5 ...' / 'live -5 ...') is a position check on an open
      book, not an arming attempt (e.g. T-007, 2026-10-05).
    An explicit scope field always wins over both guards. A position
    KILL must never gate arming."""
    rows = []
    for row in _jsonl_rows(JOURNAL):
        if row.get("mode") != "redteam" or row.get("thesis") != thesis_id:
            continue
        if row.get("scope", "arming") != "arming":
            continue
        if "scope" not in row:
            ctx = str(row.get("prompt_ctx", ""))
            if ctx.lower().startswith("weekly"):
                continue
            if re.search(r"live\s+[+-]?\d", ctx, re.I):
                continue
        rows.append(row)
    return rows


# ------------------------------------------------------------- check 1

def _find_num(patterns, section):
    """First matching number across patterns, sign-preserving.

    Unicode minus is normalised first (see _norm_text). A match whose
    number is immediately followed by 'gross' is skipped: 'Paper P&L:
    $1.00 gross, -$2.00 net' must never report +$1.00 as the net P&L."""
    section = _norm_text(section)
    for pat in patterns:
        for m in re.finditer(pat, section, re.I | re.S):
            after = section[m.end():m.end() + 20]
            if re.match(r"\s*gross\b", after, re.I):
                continue
            try:
                return _to_float(m.group(1))
            except ValueError:
                continue
    return None


def _label_offset(bullet, keywords):
    """Offset just after a field label ('keyword:' / 'keyword=' — the
    gap may cross a parenthesised threshold, '(<40%): 55%') or a bold
    bullet label ('- **Concentration:** ...') inside one bullet.
    Returns None when the keyword is mere prose in the bullet ('halt
    if largest trade loss > cap: 5%' is an Invalidation rule, not a
    stated concentration)."""
    for kw in keywords:
        m = re.search(rf"\b{kw}\b(?:\*\*)?\s*(?:\([^)]*\)\s*)?[:=]",
                      bullet, re.I)
        if m:
            return m.end()
    lm = re.match(r"\s*-\s*\*\*([^*]*)\*\*", bullet)
    if lm and any(re.search(rf"\b{kw}\b", lm.group(1), re.I)
                  for kw in keywords):
        rest = bullet[lm.end():]
        m2 = re.match(r"\s*(?:\([^)]*\)\s*)?[:=]?", rest)
        return lm.end() + (m2.end() if m2 else 0)
    return None


def _labelled_number(head, keywords, value_re):
    """First value_re number after a field/bullet label for keywords,
    within a single bullet (stopping at a nested sub-bullet). The
    search never crosses into another bullet: a threshold in one
    bullet cannot supply another bullet's value."""
    head = _norm_text(head)
    for b in _bullets(head):
        off = _label_offset(b, keywords)
        if off is None:
            continue
        rest = re.split(r"\n\s+-\s", b[off:], maxsplit=1)[0]
        m = re.search(value_re, rest, re.I)
        if m:
            try:
                return _to_float(m.group(1))
            except ValueError:
                continue
    return None


def _pnl_number(head):
    """Net paper P&L as stated in its bullet: the first number after
    the 'paper P&L' / 'net paper P&L' label that is not a gross figure
    and not one end of a range. 'Gross' may sit before the number
    ('gross +$5.00, net -$2.00') or after it ('$1.00 (gross), -$2.00
    (net)'); a number inside a note-paren ('(bar > $0.01 net)',
    '(+$2.00 net on winners)') is a threshold/note, never the value;
    a number followed by a range dash ('$2–$4', '$2 – $4') states no
    single value. Among the remaining candidates, a number whose
    immediately-preceding label is 'net' ('gross +$5.00, net -$2.00')
    wins, else the first one: a trailing 'net' ('+$0.50 net last
    week') is a qualifier on that week's figure, not the label of
    the stated P&L. The number pattern requires
    a digit (a bare ',' is not a number)."""
    head = _norm_text(head)
    num = r"([+-]?\$?[\d,]*\d\.?\d*|\$[+-]?[\d,]*\d\.?\d*)"
    note_paren = re.compile(r"\([^)]*(?:bar|>|<|\bvs\b|currently|"
                            r"on winners)[^)]*\)")
    for b in _bullets(head):
        off = _label_offset(b, ["paper p&l", "net paper p&l"])
        if off is None:
            continue
        rest = re.split(r"\n\s+-\s", b[off:], maxsplit=1)[0]
        note_spans = [(m.start(), m.end())
                      for m in note_paren.finditer(rest)]
        cands = []  # (value_str, net_marked)
        for m in re.finditer(num, rest):
            if any(s <= m.start() < e for s, e in note_spans):
                continue  # inside a note-paren: not the value
            after = rest[m.end():m.end() + 16]
            before = rest[max(0, m.start() - 16):m.start()]
            if re.match(r"\s*[–—]\s*\$?[\d]|-\$?[\d]", after):
                return None  # a range ('$2–$4', '$2 – $4')
            if re.search(r"gross\s*[:=]?\s*$", before, re.I) \
                    or re.match(r"\s*\(?\s*gross\b", after, re.I):
                continue  # gross figure, not the net P&L
            net_marked = bool(re.search(r"net\s*[:=]?\s*$", before,
                                        re.I))
            cands.append((m.group(1), net_marked))
        for val, net_marked in cands:
            if net_marked:
                try:
                    return _to_float(val)
                except ValueError:
                    continue
        for val, _nm in cands:
            try:
                return _to_float(val)
            except ValueError:
                continue
    return None


def parse_arming_bars(section):
    """Extract the six SS2 bars as stated with numbers, from the header
    bullets (journal notes must not supply them). Returns dict.

    Bars must be stated in the canonical 'label: number' form. The
    separator is MANDATORY (':=' not '[:=]?'): 'Net paper P&L
    2026-11-21: -$4.50' must not capture the year 2026 as the P&L.
    The reversed 'N paper trades' form is accepted only at the start
    of a bullet, so 'minimum 10 paper trades (currently 3)' and '20
    trading days rolling window' in Mechanism prose do not pass bar 1.
    P&L and concentration are read from the bullet that LABELS them
    (a 'largest trade' mention inside an Invalidation rule, or a
    threshold in parens, is not the stated value). Labels may be
    bolded ('- **Paper trades:** 15', '- **Paper trades**: 15'):
    the '**' may sit on either side of the separator. Signal days
    must be a count of days, not a date or another unit: 'Signal
    data: 2026-11-01 to 2026-11-05 (4 days)' and 'Signal data: 24
    hours' state no day count (a bare 4-digit year is not one
    either)."""
    head = header_of(section)
    num = r"([+-]?\$?[\d,]*\d\.?\d*|\$[+-]?[\d,]*\d\.?\d*)"
    bold = r"(?:\*\*)?"  # '**' may sit on either side of the separator
    # A day count is not a date continuation ('2026-11-01'), not a
    # non-day unit ('24 hours'), and not a bare year ('2026'). The
    # terminator lookahead stops the number regex backtracking to a
    # prefix ('202' of '2026-11-01', '2' of '24 hours') that would
    # defeat the guards.
    not_date = r"(?!\s*-\d)"
    not_unit = r"(?!\s*(?:hours?|minutes?|seconds?|weeks?|months?|years?)\b)"
    not_year = r"(?!(?:19|20)\d\d(?![\d,]))"
    end = r"(?=\s|$|[,.;:)\n])"
    bars = {}
    bars["paper_trades"] = _find_num(
        [rf"paper trades?{bold}\s*:\s*{bold}\s*{not_year}{num}{end}",
         rf"paper trades?{bold}\s*=\s*{bold}\s*{not_year}{num}{end}",
         rf"(?m)^\s*-\s*{num}\s+paper trades?\b"],
        head)
    bars["signal_days"] = _find_num(
        [rf"signal (?:data|days?){bold}\s*:\s*{bold}\s*{not_year}{num}"
         rf"{not_date}{not_unit}\s*(?:(?:trading )?days?)?{end}",
         rf"signal (?:data|days?){bold}\s*=\s*{bold}\s*{not_year}{num}"
         rf"{not_date}{not_unit}\s*(?:(?:trading )?days?)?{end}",
         rf"(?m)^\s*-\s*{num}\s+trading days?\b"],
        head)
    bars["paper_pnl"] = _pnl_number(head)
    bars["concentration"] = _labelled_number(
        head, ["concentration", "largest single trade", "largest trade"],
        r"([+-]?[\d.]+)\s*%")
    bars["avg_edge"] = _find_num(
        [rf"average edge{bold}\s*[:=]\s*{bold}\s*([+-]?\d+(?:\.\d+)?)\s*c",
         rf"avg\.?\s*edge{bold}\s*[:=]\s*{bold}\s*([+-]?\d+(?:\.\d+)?)\s*c"],
        head)
    bars["mechanism"] = bool(re.search(
        r"^\s*-\s*\*\*(?:Mechanism|Hypothesis|Edge source)", head, re.M))
    bars["invalidation"] = bool(re.search(
        r"^\s*-\s*\*\*(?:Invalidation|Exit / invalidation)", head, re.M))
    return bars


def _matching_paren(s, open_i):
    """Index of the ')' matching the '(' at open_i (depth-counted),
    or None if unclosed."""
    depth = 0
    for i in range(open_i, len(s)):
        if s[i] == "(":
            depth += 1
        elif s[i] == ")":
            depth -= 1
            if depth == 0:
                return i
    return None


def _chain_value(expr):
    """Value in CENTS of a 'first number + signed terms' fragment:
    '5.0c gross - 7.5c fee' -> -2.5. A '$' figure converts to cents
    AT ITS OWN TERM ('$0.05 - $0.08' -> -3.0; '5.0 - $0.03' -> 2.0,
    not 4.97 and not 497.0), so a '$' inside an annotation that was
    never parsed ('5.0 - 2.5 ($100 notional)') does not convert
    anything, and a fully parenthesised dollar expression
    ('($0.05 - $0.02)') still converts. A sign before '('
    distributes over the whole group ('5 - (2 + 1)' -> 2, not
    5 - 2 + 1 = 4), including a LEADING group ('-(2.5c + 1.0c)' ->
    -3.5; a leading annotation group ('(gross) 5.0c') is skipped and
    the rest is parsed, with a leading sign applied to the rest's
    FIRST term only ('-(fee) 2.0c + 5.0c' -> +3.0, not -7.0). A
    double sign flips ('5 - -2.5' -> 7.5, '5 - -(2 + 1)' -> 8.5). A
    sign glued to a word is a hyphen, not a term ('(T-2 settlement)'
    subtracts nothing); only 'c'/'C' after a digit is a unit
    ('5.0c-7.5c' is a subtraction, '2d-1' is an identifier) —
    except a VALUE word ('gross', 'net', 'fee', 'cent', 'cost',
    'loss' and plurals): '5c gross-7.5c' is a spaceless
    subtraction. A digit in a gap ends the chain; an unclosed or
    unparseable group fails closed (None). Returns None if no number
    is found.

    The term loop is a small hand scanner, not one regex: a single
    term regex cannot match '- (-(2 + 1))' — the sign, the second
    sign, the parens and the number all sit at different depths,
    and a regex that requires the number right after '(' matches
    the INNER sign instead of distributing the outer one."""
    expr = expr.strip()
    # Leading sign+group: '-(2.5c + 1.0c)', '((2.0c + 1.0c) - ...)'.
    # Without this the first number inside is read unsigned (a sign
    # flip: '-(2.5 + 1.0)' would parse as +3.5).
    m0 = re.match(r"([+-]?)\s*(\(+)", expr)
    if m0:
        open_i = m0.start(2)
        close_i = _matching_paren(expr, open_i)
        if close_i is None:
            return None  # unclosed group: no value
        inner = _chain_value(expr[open_i + 1:close_i])
        if inner is None:
            # Annotation group ('(gross) 5.0c', '(T-2 settlement)
            # 5.0c'): skip it and parse the rest — but the leading
            # sign applies to the rest's FIRST term only, not the
            # whole chain ('-(fee) 2.0c + 5.0c' is -2.0 + 5.0).
            # A leading '-' flips a sign the rest already carries
            # ('-(fee) -2.5c' is +2.5c).
            rest = expr[close_i + 1:].lstrip()
            if m0.group(1) == "-":
                rest = ("+" + rest[1:]) if rest.startswith("-") \
                    else ("-" + rest.lstrip("+"))
            return _chain_value(rest)
        v = -inner if m0.group(1) == "-" else inner
        pos = close_i + 1
    else:
        fm = re.search(
            r"([+-]?)\s*\$?\s*(\d+(?:\.\d+)?|\.\d+)"
            r"\s*" + _CENT_UNIT, expr)
        if not fm:
            return None
        # A leading number glued to a word is a hyphenated label, not
        # a value ('(T-2 settlement)' states no edge).
        if fm.start() > 0 and expr[fm.start() - 1].isalpha():
            prev = expr[fm.start() - 2] if fm.start() >= 2 else ""
            if not prev.isdigit():
                return None
        # A '$' figure carrying a cent unit ('$5c', '$0.05c',
        # '$5 cents') is contradictory — $5 is 500c, 5c is 5c —
        # so it fails closed instead of scaling 100x on a typo.
        if "$" in fm.group(0) and fm.group(3):
            return None
        try:
            v = float((fm.group(1) or "") + fm.group(2))
        except ValueError:
            return None
        if "$" in fm.group(0):
            v *= 100  # dollar figure -> cents, at its own term
        pos = fm.end()
    while True:
        # Next '+'/'-' at or after pos.
        m = re.search(r"[+-]", expr[pos:])
        if not m:
            break
        sign_i = pos + m.start()
        gap = expr[pos:sign_i]
        if re.search(r"\d", gap):
            break  # a digit in the gap: not a chain term
        # A sign glued to a word is a hyphen, not an operator:
        # '(T-2 settlement)', '(non-0 maker rebate)', '(sub-1c
        # slip)'. Only 'c'/'C' after a digit is a unit ('5.0c-7.5c'
        # is a subtraction; '2d-1' is an identifier) — except a
        # VALUE word before the sign ('5c gross-7.5c' is a spaceless
        # subtraction): skip the hyphenated word (sign + number)
        # and keep scanning.
        if sign_i > 0 and expr[sign_i - 1].isalpha():
            prev = expr[sign_i - 2] if sign_i >= 2 else ""
            if not (prev.isdigit() and expr[sign_i - 1] in "cC"):
                wm = re.search(r"([A-Za-z]+)$", expr[:sign_i])
                if not wm or wm.group(1).lower() not in (
                        "gross", "net", "fee", "fees", "cent", "cents",
                        "cost", "costs", "loss"):
                    # Anchored match: an unanchored search would run
                    # past the hyphenated word and eat a LATER real
                    # term ('5.0c pre-fee - 2.0c' must keep '- 2.0c').
                    m2 = re.match(r"[+-]?(?:\d+(?:\.\d+)?|\.\d+)",
                                  expr[sign_i + 1:])
                    pos = sign_i + 1 + (m2.end() if m2 else 0)
                    continue
        sign = expr[sign_i]
        j = sign_i + 1
        while j < len(expr) and expr[j] in " \t":
            j += 1
        if j < len(expr) and expr[j] in "+-":
            # Double sign flips ('5 - -2.5' -> 7.5).
            if expr[j] == "-":
                sign = "+" if sign == "-" else "-"
            j += 1
            while j < len(expr) and expr[j] in " \t":
                j += 1
        if j < len(expr) and expr[j] == "(":
            # Group term: distribute the sign over the whole group
            # (recursion handles nesting and a sign inside the
            # group, e.g. '- (-(2 - 1) + 1.5)'). An unclosed group
            # ('5.0c - (2.0c + 1.0c') or a group with no number in
            # it ('5.0c - (TBD)') is an unknown term, not an
            # annotation: fail closed instead of silently dropping
            # the subtraction.
            close_i = _matching_paren(expr, j)
            if close_i is None:
                return None
            inner = _chain_value(expr[j + 1:close_i])
            if inner is None:
                return None
            v = v + inner if sign == "+" else v - inner
            pos = close_i + 1
            continue
        m3 = re.match(
            r"\$?\s*([+-]?(?:\d+(?:\.\d+)?|\.\d+))"
            r"\s*" + _CENT_UNIT,
            expr[j:])
        if not m3:
            break
        # '$' + cent unit on one term ('$5c') is contradictory:
        # fail closed (see the fm guard above).
        if "$" in m3.group(0) and m3.group(2):
            return None
        try:
            t = float(m3.group(1))
        except ValueError:
            break
        if "$" in m3.group(0):
            t *= 100  # dollar figure -> cents, at its own term
        v = v + t if sign == "+" else v - t
        pos = j + m3.end()
    return v


def _stated_net_edge(head):
    """The thesis's STATED net edge (a value, not the bar), computed
    from its own arithmetic: 'net edge: +15.9c', 'net edge =
    19.9 - 3 - 1 = 15.9c', 'net edge = 5.0c - 7.5c' (a subtraction =
    -2.5c). The chain is N-term (2, 3, 4+ terms; per-term 'c'/'¢'
    optional) and the COMPUTED value is returned — a stated result
    that disagrees with its own arithmetic ('5.0c - 3.0c - 4.0c =
    +2.0c') is -2.0c, not +2.0c. Terms may carry words/units between
    them ('5.0c gross - 7.5c fee', '5c/pair - 7c/pair', '5.0c (gross)
    - 7.5c (fees)', '5.0c - (7.5c fee)'), and the label may be bolded
    ('- **Net edge:**
    -2.5c'). The chain stops at a second '=' (the stated result),
    a clause boundary (',', ';', newline), or a gap containing a
    digit ('- 10 contracts' is a count, not a term). A sign glued to
    a word is a hyphen, not a term ('(T-2 settlement)' does not
    subtract 2). A range ('2c – 4c') states no single edge and is
    skipped. 'net edge >= 2c'
    is the BAR, not a value: '>'/'<' may not appear between the label
    and its separator, and the '=' of '>=' is rejected. Returns float
    or None."""
    head = _norm_text(head)
    label_re = re.compile(
        r"net edge(?:\s*\*\*)?[^\n=:><]{0,40}?(?<![><])[:=]"
        r"(?:\s*\*\*)?", re.I)
    for lm in label_re.finditer(head):
        # The expression runs to the first '=' (stated result),
        # newline, ',' or ';' — never into the next clause.
        tail = head[lm.end():]
        expr = re.split(r"[=,\n;]", tail, maxsplit=1)[0]
        # A range ('net edge: 2c – 4c', '2c – 4', '-4 – -2') states
        # no single edge: the low end is not the stated value. (An
        # aside count, '5.0c — 10 contracts', has a count word after
        # the number and is not a range.)
        if re.search(r"[–—]\s*\$?\s*[+-]?[\d.]+\s*"
                     r"(?:c(?!\w)|cents?|¢)"
                     r"|[–—]\s*\$?\s*[+-]?[\d.]+\s*(?=$|[,;)\n])",
                     expr):
            continue
        v = _chain_value(expr)
        if v is None:
            continue
        # Cent figure: round to 2dp (19.9-3-1 is 15.8999... in
        # binary floating point, not 15.9).
        return round(v, 2)
    return None


def check_arming_bars(thesis_id, section, probationary):
    """Check 1: the six SS2 bars stated with numbers (or SS2b replacement)."""
    bars = parse_arming_bars(section)
    # Legacy first: a thesis armed before the 2026-11-20 bars-as-numbers
    # discipline reports N/A (retrospective only), whichever path it
    # took — including a probationary thesis armed by direct order.
    # The test is an actual 'Arming bars' BULLET in the header, not
    # any mention in the section ('+ the T-003 arming bars ...' in a
    # journal note is not this thesis's bars block).
    has_bars_block = bool(re.search(
        r"^\s*-\s*\*\*Arming bars", header_of(section), re.M))
    if not has_bars_block and thesis_id in LEGACY_THESIS_IDS:
        return Check("1. arming-bars",
                     "six SS2 bars stated with numbers",
                     f"LEGACY: armed pre-revamp (frozen legacy set), "
                     f"record predates bars-as-numbers ({LEGACY_CUTOFF}); "
                     f"retrospective only, not a pass", "N/A")
    if probationary:
        # SS2b replaces bars 1-3 (evidence) with the bayes bar (check 2);
        # bars 4 (mechanism + invalidation) and 6 (+EV) still apply here,
        # bar 5 (red-team PASS) is check 5. The net edge must be a
        # STATED value ('net edge: -2.5c' / 'net edge = ... = -3.0c'):
        # 'net edge >= 2c/pair' is the bar, not a stated edge, and must
        # not parse as +2.0c.
        net_edge = _stated_net_edge(header_of(section))
        missing = []
        if not bars["mechanism"]:
            missing.append("mechanism not stated")
        if not bars["invalidation"]:
            missing.append("invalidation rule not stated")
        if net_edge is None:
            missing.append("net edge not stated with numbers")
        elif net_edge <= 0:
            missing.append(f"net edge {net_edge}c not > 0c (+EV bar)")
        if missing:
            return Check("1. arming-bars",
                         "SS2b: mechanism + invalidation + net edge > 0c "
                         "(bars 1-3 via bayes, bar 5 via check 5)",
                         "; ".join(missing), "FAIL")
        return Check("1. arming-bars",
                     "SS2b: mechanism + invalidation + net edge > 0c",
                     f"mechanism + invalidation stated; "
                     f"net edge +{net_edge}c", "PASS")
    # Full path: all six bars must be stated with numbers.
    problems = []
    n_trades = bars["paper_trades"]
    n_days = bars["signal_days"]
    if n_trades is None and n_days is None:
        problems.append("bar 1: paper-trade count / signal days not stated")
    elif not ((n_trades is not None and n_trades >= PAPER_TRADES_MIN)
              or (n_days is not None and n_days >= SIGNAL_DAYS_MIN)):
        problems.append(f"bar 1: {n_trades} paper trades / {n_days} days "
                        f"below {PAPER_TRADES_MIN} trades or "
                        f"{SIGNAL_DAYS_MIN} days")
    if bars["paper_pnl"] is None:
        problems.append("bar 2: net paper P&L not stated")
    elif bars["paper_pnl"] <= 0:
        problems.append(f"bar 2: net paper P&L ${bars['paper_pnl']:.2f} "
                        f"not positive")
    if bars["concentration"] is None:
        problems.append("bar 3: largest-trade concentration not stated")
    elif bars["concentration"] > CONCENTRATION_MAX_PCT:
        problems.append(f"bar 3: concentration {bars['concentration']}% "
                        f"> {CONCENTRATION_MAX_PCT:g}%")
    if not bars["mechanism"]:
        problems.append("bar 4: mechanism not stated")
    if not bars["invalidation"]:
        problems.append("bar 4: invalidation rule not stated")
    # Bar 5 (red-team PASS) is check 5; bar 6 (avg edge +EV after fees).
    if bars["avg_edge"] is None:
        problems.append("bar 6: average edge after fees not stated")
    elif bars["avg_edge"] <= 0:
        problems.append(f"bar 6: average edge {bars['avg_edge']}c not > 0c")
    if problems:
        return Check("1. arming-bars",
                     "six SS2 bars stated with numbers and clearing "
                     "thresholds (bar 5 via check 5)",
                     "; ".join(problems), "FAIL")
    return Check("1. arming-bars",
                 "six SS2 bars stated with numbers and clearing thresholds",
                 f"paper trades {n_trades}, signal days {n_days}; paper "
                 f"P&L +${bars['paper_pnl']:.2f}; concentration "
                 f"{bars['concentration']}%; avg edge +{bars['avg_edge']}c",
                 "PASS")


# ------------------------------------------------------------- check 2

def _validate_bayes_plan(plan):
    """Plan inputs must be well-formed before any math runs. Returns a
    list of problems (empty = usable). The prior must be present as an
    object stating mu AND sigma — SS2b requires an explicit prior, no
    silent default (a missing key must not fall back to PRIOR_MU /
    PRIOR_SIGMA). A non-dict plan, a non-list positions field, and
    non-finite numbers (json.loads accepts NaN/Infinity) are problems,
    not defaults."""
    problems = []
    if not isinstance(plan, dict):
        return ["bayes plan is not a JSON object"]
    prior = plan.get("prior")
    if not isinstance(prior, dict):
        problems.append("prior not stated in plan (SS2b requires an "
                        "explicit prior, no silent default)")
        return problems
    if "mu" not in prior or "sigma" not in prior:
        problems.append("prior must state mu and sigma explicitly (no "
                        "silent default)")
        return problems
    try:
        mu0 = _num(prior["mu"])
        sig0 = _num(prior["sigma"])
    except (TypeError, ValueError):
        return ["prior mu/sigma not numeric"]
    if not (math.isfinite(mu0) and math.isfinite(sig0)):
        problems.append("prior mu/sigma not finite")
    if sig0 <= 0:
        problems.append(f"prior sigma {sig0} not > 0")
    obs = plan.get("observations", [])
    if not isinstance(obs, list) or not obs:
        problems.append("no observations in plan")
    else:
        for o in obs:
            try:
                if isinstance(o, (tuple, list)):
                    # Exactly [x, sigma]: a 3-element observation would
                    # raise inside update_posterior's unpack — reject
                    # it here with the cause, not via the recompute
                    # catch.
                    if len(o) != 2:
                        problems.append(f"malformed observation {o!r} "
                                        f"(expected [x, sigma])")
                        continue
                    x, s = _num(o[0]), _num(o[1])
                else:
                    x, s = _num(o), 2.0
            except (TypeError, ValueError, IndexError):
                problems.append(f"malformed observation {o!r}")
                continue
            if not math.isfinite(x) or not math.isfinite(s) or s <= 0:
                problems.append(f"observation {[x, s]} has non-finite "
                                f"value or sigma <= 0")
    if not plan.get("catalyst"):
        problems.append("no catalyst in plan")
    if not isinstance(plan.get("positions"), list) \
            or not plan.get("positions"):
        problems.append("no positions in plan")
    try:
        portfolio = _num(plan.get("portfolio_cents"))
    except (TypeError, ValueError):
        problems.append("portfolio_cents not numeric in plan")
    else:
        if not math.isfinite(portfolio) or portfolio <= 0:
            problems.append(f"portfolio_cents {portfolio} not finite "
                            f"and > 0")
    return problems


def _resolve_plan_positions(plan, when):
    """Plan positions as bayes_arm dicts with fee_c resolved in ONE
    pass: a missing fee_c is filled with the TRUE amortised per-order
    fee (fee_cents(n, entry) / n — not fee_cents(1, entry), which
    overstates a multi-contract order's per-contract fee ~5x); a
    STATED fee_c must not understate it (an understated fee_c games
    the MC tail-loss check; a stated fee ABOVE the true fee is
    conservative and accepted). Returns (positions, problems).
    contracts must be a positive integer (0 would divide by zero),
    entry_c finite whole cents, venue known."""
    positions, problems = [], []
    for p in plan.get("positions", []):
        if not isinstance(p, dict):
            problems.append(f"plan position {p!r} is not an object")
            continue
        name = p.get("name", "")
        try:
            n = _count_int(p.get("contracts"))
            entry = _num(p.get("entry_c"))
            # Venue: explicit field wins; else infer from the position
            # name ('BUY YES PMUS ...' / 'BUY NO PMUS ...'). Defaulting
            # a PMUS leg to Kalshi priced its fee at the gross 0.07
            # coefficient and failed every rebated PMUS thesis
            # (venue-blind block, fixed 2026-12-29).
            venue_raw = p.get("venue")
            if venue_raw is None:
                low = str(name).lower()
                venue_raw = ("pmus" if ("pmus" in low
                                        or "polymarket" in low
                                        or any(s in low for s in
                                               ("rdc-", "aec-", "asc-",
                                                "tsc-", "ewc-", "paccc-")))
                             else "kalshi")
            venue = _venue(str(venue_raw).lower())
            true_pc = fee_cents(n, entry, venue, when) / n
        except (TypeError, ValueError, KeyError) as e:
            problems.append(f"position {name}: unverifiable ({e})")
            continue
        if not math.isfinite(entry):
            problems.append(f"position {name}: entry_c not finite")
            continue
        q = dict(p)
        q["venue"] = venue
        q["contracts"] = n
        q["entry_c"] = entry
        stated = q.get("fee_c")
        if stated is None:
            # Missing fee_c is filled with the TRUE amortised
            # per-order fee (bayes_arm treats fee_c as PER CONTRACT).
            q["fee_c"] = true_pc
        else:
            try:
                stated = _num(stated)
            except (TypeError, ValueError):
                problems.append(f"position {name}: fee_c not numeric")
                continue
            if not math.isfinite(stated):
                problems.append(f"position {name}: fee_c not finite")
                continue
            if stated < true_pc - 1e-9:
                problems.append(
                    f"position {name}: stated fee_c {stated}c "
                    f"understates true amortised fee {true_pc:.2f}c/"
                    f"contract")
                continue
            q["fee_c"] = stated
        positions.append(q)
    return positions, problems


# A cent unit after a number: 'c' / 'C' / '¢' / 'cent' / 'cents'.
# Word-bounded AND hyphen-bounded ('$5 cost' is a dollar figure,
# '$0.05 C-tier' is a tier label, not cents; '$5 cents' IS a cent
# unit and contradicts the '$'). Shared by the two term regexes in
# _chain_value so they cannot drift apart.
_CENT_UNIT = r"((?:¢|[cC](?:ents?)?)(?![\w-]))?"
# A sentence-ending '.' / '!' / '?' that is NOT inside a common
# abbreviation: 'e.g.', 'i.e.', 'vs.', 'cf.' never end a sentence;
# 'etc.' ends a list, not a sentence — it ends one only before a
# new sentence, and a new sentence here starts with the trigger
# phrase ('No history etc. Empirical Bayes...' splits; 'rates, FX,
# etc. Kalshi market' and 'etc. (CPI family)' do not). Used by
# _prior_justified (clause split) and _named_generic_word
# (sentence-start check) so the two cannot drift apart again — the
# drift is what made 'Cf.' a sentence start in one place and an
# abbreviation in the other. Always use with flags=re.I.
_SENT_END = (r"(?<!\be\.g)(?<!\bi\.e)(?<!\bvs)(?<!\bcf)[.!?]"
             r"(?!(?<=\betc\.)(?!"
             r"\s+(?:empirical\s+bayes|related\s+"
             r"(?:thesis|theses|family|market))))")
# A negation word. 'non' counts only as a standalone word, never
# as a hyphenated prefix ('non-farm payrolls' is a name, not a
# negation). Non-capturing: _strip_negated_parens embeds the
# pattern in a larger regex.
_NEGATION_RE = re.compile(
    r"\b(?:no|not|without|unrelated|never|non(?![\w-]))\b", re.I)
# Predicate negation inside a comma-part: the subject before it is
# negated ('CPI family is unrelated', 'T-009 is not related',
# 'CPI family has no related market', 'Kalshi market without
# comps'). 'has/have no' counts only before 'related'/'unrelated'
# ('T-009 has no missing rows' still names T-009; 'CPI family with
# no unrelated rows' still names the family — the negation scopes
# over the rows, not the subject).
_PRED_NEG_RE = re.compile(
    r"\b(?:is|was|are|were)\s+(?:not|unrelated|never)\b"
    r"|\b(?:has|have)\s+no\s+(?:related|unrelated)\b"
    r"|\bwithout\b", re.I)


def _strip_negated_parens(text):
    """Drop (...) groups containing a negation word ('(excluding
    unrelated FOMC rows)', '(no source)'). A negated parenthetical
    scopes only over its own contents, so removing it lets a name
    on either side survive regardless of word order. Loops to
    handle nesting."""
    pat = re.compile(r"\([^()]*" + _NEGATION_RE.pattern + r"[^()]*\)",
                     re.I)
    prev = None
    while prev != text:
        prev = text
        text = pat.sub("", text)
    return text


def _is_negated_part(part):
    """Is this comma-part negated as a source? True when it starts
    with a negation word ('No related market...', 'no source') or
    contains a predicate negation (see _PRED_NEG_RE)."""
    p = part.strip()
    return bool(_NEGATION_RE.match(p)) or bool(_PRED_NEG_RE.search(p))


def _named_generic_word(note):
    """Is a family / thesis / market / source word in the note
    qualified by a NAME? A capitalised word in the two words before
    it ('CPI family', 'Senate control thesis') names it; a bare
    adjective ('similar market', 'our thesis', 'a family',
    'without source') does not. The pronoun 'I' is not a name, and
    a Titlecase capital at the start of the note or a sentence
    ('Related market.') is not a name either — but an all-caps
    acronym ('CPI', 'FOMC') is a name even there."""
    for gm in re.finditer(
            r"\b(?:famil(?:y|ies)|thes(?:is|es)|markets?|sources?)\b",
            note, re.I):
        before = note[:gm.start()]
        words = [(m.group(0), m.start()) for m in
                 re.finditer(r"[A-Za-z][\w-]*", before)]
        for w, wi in words[-2:]:
            if not w[0].isupper() or w == "I":
                continue
            # An all-caps word ('CPI', 'FOMC') is an acronym, hence
            # a name even at a sentence start; only a Titlecase
            # word ('Related') is capitalised merely for being
            # first. A '.' inside a common abbreviation ('cf. CPI
            # family') is not a sentence start.
            if not (len(w) >= 2 and w.isupper()) and re.search(
                    r"(?:^|" + _SENT_END + r"|\n)\s*$",
                    before[:wi], flags=re.I):
                continue
            return True
    return False


def _prior_justified(note):
    """Is a non-default prior's note a POSITIVE, NAMED empirical-Bayes
    justification? The note is split into clauses ONCE (see
    _SENT_END). Inside one clause, a negation counts only when it
    modifies the justification itself, and only after the last comma;
    a negated first trigger does not hide a valid later one. The NAME
    must sit in the same clause as a non-negated trigger, in a
    comma-part that is not negated as a source (see
    _is_negated_part — a part starting with 'No', or whose subject
    is predicate-negated, cannot supply a name). Negated
    parentheticals are stripped first, so a name on either side of
    one survives. The name is a thesis / source id or a qualified
    family / thesis / market / source (see _named_generic_word); a
    bare 'empirical bayes' with no source is not a named
    justification. A comma does NOT split the clause for the name
    ('Empirical Bayes, from CPI family' is named). Known limits: a
    bare postpositive 'unrelated' with no copula ('CPI family
    unrelated') is not caught."""
    clauses = re.split(r";|\n|" + _SENT_END + r"(?:\s+|$)",
                       note, flags=re.I)
    for clause in clauses:
        clause = _strip_negated_parens(clause)
        for jm in re.finditer(
                r"empirical\s+bayes|related\s+(thesis|theses|family|"
                r"market)", clause, re.I):
            window = clause[max(0, jm.start() - 30):jm.start()]
            window = window.rsplit(",", 1)[-1]
            if _NEGATION_RE.search(window):
                continue  # this trigger is negated; try the next one
            named_text = ", ".join(
                part for part in clause.split(",")
                if not _is_negated_part(part))
            if (re.search(r"\b[TSH]-\d+\b", named_text)
                    or _named_generic_word(named_text)):
                return True
    return False


def check_bayes_math(thesis_id, section, probationary):
    """Check 2: SS2b inputs present; posterior math recomputed via bayes_arm."""
    if not probationary:
        # A malformed plan file is not a full-path thesis: is_probationary
        # swallows the parse error (it must not raise there), so a DRAFT
        # with a broken plan would otherwise report N/A here instead
        # of FAIL.
        try:
            load_bayes_plan(thesis_id)
        except ValueError:
            return Check("2. bayes-math",
                         "bayes plan file parseable (a malformed plan "
                         "is not a full-path thesis)",
                         f"{thesis_id}_bayes_plan.json is malformed",
                         "FAIL")
        return Check("2. bayes-math",
                     "SS2b posterior recomputed (probationary theses only)",
                     "full-path thesis, no bayes plan", "N/A")
    plan = load_bayes_plan(thesis_id)
    if plan is None:
        return Check("2. bayes-math",
                     "bayes plan file present with prior/observations",
                     f"missing {thesis_id}_bayes_plan.json", "FAIL")
    problems = _validate_bayes_plan(plan)
    if problems:
        return Check("2. bayes-math",
                     "prior N(0,3), well-formed observations, catalyst, "
                     "positions, portfolio in plan",
                     "; ".join(problems), "FAIL")
    mu0 = _num(plan["prior"]["mu"])
    sig0 = _num(plan["prior"]["sigma"])
    if (mu0, sig0) != (bayes_arm.PRIOR_MU, bayes_arm.PRIOR_SIGMA):
        note = str(plan["prior"].get("note", ""))
        if not _prior_justified(note):
            problems.append(
                f"non-default prior N({mu0},{sig0}) without a named "
                f"empirical-Bayes justification")
    when = _thesis_trade_date(section, plan)
    positions, fee_problems = _resolve_plan_positions(plan, when)
    problems.extend(fee_problems)
    if problems:
        return Check("2. bayes-math",
                     "prior N(0,3), well-formed observations, catalyst, "
                     "positions, portfolio in plan; stated fees not "
                     "understated",
                     "; ".join(problems), "FAIL")
    obs = plan["observations"]
    portfolio = _num(plan["portfolio_cents"])
    try:
        m_n, s_n = bayes_arm.update_posterior(mu0, sig0, obs)
        ac = bayes_arm.arm_check(m_n, s_n)
        # The recomputed posterior is OVERWRITTEN into the positions
        # (never setdefault: a stale post_mu_c in the plan must not
        # survive).
        for p in positions:
            p["post_mu_c"] = m_n
            p["post_sd_c"] = s_n
        loss_limit = bayes_arm.MC_LOSS_PCT / 100.0 * portfolio / 100.0
        mc = bayes_arm.simulate_book(positions, loss_limit)
        fe = bayes_arm.factor_exposure(positions, portfolio)
        sg = bayes_arm.size_gate(positions, portfolio)
    except (ValueError, TypeError, ZeroDivisionError, KeyError) as e:
        return Check("2. bayes-math",
                     "bayes recomputation runs",
                     f"recomputation failed: {type(e).__name__}: {e}",
                     "FAIL")
    recomputed = {"mean": round(m_n, 2), "p": round(ac["p_positive"], 3),
                  "mc": mc["p_loss_gt_limit"]}
    # Claimed numbers come from the THESIS TEXT (header bullets: the
    # Bayes plan bullet), and ALL THREE must be stated there.
    # bayes_out.json is generated by bayes_arm.py from the same plan,
    # so it can corroborate the text but never substitute for it:
    # a wrong number in the text must not pass because the out file
    # has the right one. An unparseable number ('...' / '1.2.3') is
    # 'not stated', not a crash.
    head = header_of(section)
    claimed = {}
    mc_pct = bayes_arm.MC_LOSS_PCT
    for key, pat, is_pct in (
            ("mean", r"posterior mean\s*(?:[=:]\s*)?([+-]?\d+(?:\.\d+)?)\s*c",
             False),
            ("p", r"P\(\s*(?:θ|theta)\s*>\s*0\s*\)\s*[:=]\s*(\d+(?:\.\d+)?)",
             False),
            ("mc", rf"MC P\(\s*loss\s*>\s*{mc_pct:g}%\s*\)\s*[:=]\s*"
             rf"(\d+(?:\.\d+)?)\s*(%?)", True)):
        m = re.search(pat, head, re.I)
        if m:
            try:
                v = float(m.group(1))
                if is_pct and m.group(2) == "%":
                    v /= 100.0  # 'MC P(loss > 5%) = 0.03%' is 0.0003
                claimed[key] = v
            except ValueError:
                pass
    missing = [k for k in ("mean", "p", "mc") if k not in claimed]
    if missing:
        return Check("2. bayes-math",
                     "claimed posterior mean / P / MC all stated in the "
                     "thesis text (bayes_out.json cannot substitute)",
                     "not stated in thesis text: " + ", ".join(missing),
                     "FAIL")
    try:
        out = load_bayes_out(thesis_id)
    except ValueError as e:
        return Check("2. bayes-math",
                     "bayes_out.json present and parseable",
                     str(e), "FAIL")
    # Claim-vs-recompute tolerances, one table for both comparisons
    # (bayes_out.json vs the thesis text, and the thesis text vs the
    # recomputation): mean 0.05c, P 0.01, MC 0.01.
    tols = {"mean": 0.05, "p": 0.01, "mc": 0.01}
    if out is not None:
        try:
            out_claimed = {
                "mean": _num(out["posterior"]["posterior_mean_c"]),
                "p": _num(out["posterior"]["p_positive"]),
                "mc": _num(out["monte_carlo"]["p_loss_gt_limit"])}
        except (KeyError, TypeError, ValueError):
            return Check("2. bayes-math",
                         "bayes_out.json present and well-formed",
                         f"{thesis_id}_bayes_out.json is present but "
                         f"malformed (not ignored)", "FAIL")
        # NaN/Infinity must fail here: abs(NaN - claimed) > tol is
        # False, so a NaN out value would silently pass the check.
        for k, v in out_claimed.items():
            if not math.isfinite(v):
                return Check("2. bayes-math",
                             "bayes_out.json values finite",
                             f"bayes_out.json {k}={v} is not finite",
                             "FAIL")
        for k, v in out_claimed.items():
            if abs(v - claimed[k]) > tols[k]:
                return Check("2. bayes-math",
                             "bayes_out.json agrees with the thesis text",
                             f"bayes_out.json {k}={v} disagrees with "
                             f"thesis text {k}={claimed[k]}", "FAIL")
    labels = {"mean": "mean", "p": "P", "mc": "MC"}
    diffs = [f"{labels[k]} claimed {claimed[k]}"
             f"{'c' if k == 'mean' else ''} recomputed {recomputed[k]}"
             f"{'c' if k == 'mean' else ''}"
             for k in ("mean", "p", "mc")
             if abs(claimed[k] - recomputed[k]) > tols[k]]
    if diffs:
        return Check("2. bayes-math",
                     "recomputed posterior matches claimed numbers",
                     "; ".join(diffs), "FAIL")
    gates = [ac["arm"], mc["mc_gate"], fe["factor_gate"],
             sg["half_size_gate"]]
    if not all(gates):
        failed = [n for n, g in zip(
            ("mean/P", "MC", "factor", "size"), gates) if not g]
        return Check("2. bayes-math",
                     "bayes gates pass (mean>0, P>=0.70, MC<=0.05, "
                     "factor, size)",
                     f"recomputed mean {recomputed['mean']}c "
                     f"P={recomputed['p']} MC={recomputed['mc']}; "
                     f"gates failed: {', '.join(failed)}", "FAIL")
    return Check("2. bayes-math",
                 "recomputed posterior matches claimed numbers; bayes "
                 "gates pass",
                 f"mean {recomputed['mean']}c P={recomputed['p']} "
                 f"MC={recomputed['mc']} (n={len(obs)} obs, prior "
                 f"N({mu0:g},{sig0:g}))", "PASS")


# ------------------------------------------------------------- check 3

def _thesis_trade_date(section, plan):
    """Best date for a thesis (for the PMUS S-069 regime): the bayes
    plan catalyst date, else the first dated trigger/catalyst line in
    the header (ISO date or 'Month D, YYYY' — ordinals allowed; the
    earliest date IN the text wins, so an ISO catalyst date is not
    skipped for an earlier header line). The S-069 window mention
    itself is NOT a trade date — a 'Month D–Month D, YYYY' range
    following an S-069 mention is the rebate's calendar and is
    stripped before the line's date is taken — and neither is the
    status-line date: a status written Oct 29 says when the record
    was written, not when a trade happens, and dating a Nov-21-window
    fee claim to Oct 29 would demand the wrong regime. Yearless dates
    take the section's year (the first ISO date in it), never the
    wall clock. When no dated trade date exists, the coefficient is
    checked only as a valid regime value."""
    section_year = None
    m = re.search(r"20\d\d-\d\d-\d\d", section)
    if m:
        try:
            section_year = date.fromisoformat(m.group(0)).year
        except ValueError:
            pass
    if plan and plan.get("catalyst"):
        d = _first_date(str(plan["catalyst"]), section_year)
        if d:
            return d
    trigger_re = re.compile(
        r"catalyst|trigger|resolv|resolution|print|settle|expir|expected"
        r"|hard window|entry|invalidation", re.I)
    for line in header_of(section).splitlines():
        if not trigger_re.search(line):
            continue
        line = re.sub(
            r"\bS-069\b.{0,40}?[A-Z][a-z]+\s+\d{1,2}\s*[–—-]\s*"
            r"[A-Z][a-z]+\s+\d{1,2},?\s*\d{4}", "", line)
        d = _first_date(line, section_year)
        if d:
            return d
    return None


def _claim_venue(text, pos, header):
    """Venue for one claim: the nearest venue mention before pos in
    text; else the header venue when the header is single-venue
    PMUS; else 'kalshi' (the higher fee — fail-closed on an ambiguous
    cross-venue claim, while a PMUS-only bullet without a PMUS token
    is still priced PMUS)."""
    m = None
    for vm in re.finditer(r"\b(pmus|polymarket(?:[_\s]+us)?|kalshi)\b",
                          text[:pos], re.I):
        m = vm
    if m:
        return "pmus" if "kalshi" not in m.group(1).lower() else "kalshi"
    kalshi_legs = bool(re.search(
        r"\bkalshi\b(?:(?!\b(?:buy|sell)\b).){0,40}?\b(?:buy|sell)\b"
        r"|\b(?:buy|sell)\b(?:(?!\bkalshi\b).){0,40}?\bkalshi\b",
        header, re.I))
    if has_pmus_legs(header) and not kalshi_legs:
        return "pmus"
    return "kalshi"


def check_fee_math(thesis_id, section):
    """Check 3: fee math recomputed from stated claims and journal rows.

    Only fees actually recomputed count: a journal order row without
    est_fee_cents fails (it is unverifiable, not verified), and on a
    PMUS thesis the coefficient alone is not enough — some fee or
    net-edge figure must recompute too."""
    details = []
    plan = load_bayes_plan(thesis_id)
    when = _thesis_trade_date(section, plan)
    header = header_of(section)
    venue = "pmus" if has_pmus_legs(header) else "kalshi"
    fee_verified = False
    # (a) Stated fee claims in the thesis text (ALL of them, not just
    # the first net-edge claim). A ceil(...) claim that does not match
    # the strict recompute pattern (wrong constant, un-ceiled result)
    # is a FAIL, not a skip: an unverifiable fee claim must not pass
    # because some other fee item verified.
    # A ceil(...) fee claim names its coefficient: 0.07 (Kalshi),
    # 0.02085 (PMUS net, S-069 window) or 0.0695 (PMUS gross). The
    # separator may be x, ×, * or ·. A claim with any other
    # coefficient ('ceil(0.08 * ...) = 1c') does not match and is
    # caught by the unverifiable-claim scan below.
    ceil_pat = re.compile(
        r"ceil\(\s*(0\.07|0\.02085|0\.0695)\s*[x×*·]\s*(\d+)\s*[x×*·]\s*"
        r"([\d.]+)\s*[x×*·]\s*([\d.]+)(?:\s*[x×*·]\s*100)?\)\s*=\s*"
        r"(-?\d+)\s*c")
    ceil_spans = []
    for m in ceil_pat.finditer(section):
        ceil_spans.append((m.start(), m.end()))
        try:
            coef_s = m.group(1)
            count = int(m.group(2))
            p1, p2, fee = (float(m.group(3)), float(m.group(4)),
                           int(m.group(5)))
        except ValueError:
            continue
        if abs(p1 + p2 - 1.0) > 0.001:
            return Check("3. fee-math",
                         "ceil claim's (p, 1-p) sum to 1",
                         f"claim has p={p1}, 1-p={p2}", "FAIL")
        # Exact decimal fee (see _ceil_claim_cents): the integer-cent
        # helpers cannot price a sub-cent PMUS tick, and rounding the
        # price to whole cents first understates the fee. The regime
        # (net vs gross) is the claimed coefficient here; the date
        # regime is checked separately in (c) below.
        try:
            got = _ceil_claim_cents(coef_s, count, m.group(3),
                                    m.group(4))
        except (ValueError, ArithmeticError) as e:
            return Check("3. fee-math",
                         "ceil claim's price/count valid",
                         str(e), "FAIL")
        if got != fee:
            return Check("3. fee-math",
                         f"fee ceil({coef_s}*{count}*{m.group(3)}*"
                         f"{m.group(4)}) = {got}c",
                         f"thesis claims {fee}c", "FAIL")
        _pc = Decimal(m.group(3)) * 100
        _ps = (f"{int(_pc)}c" if _pc == int(_pc) else m.group(3))
        details.append(f"fee {fee}c at {_ps} x{count} recomputes")
        fee_verified = True
    # A symbolic formula mention ('ceil(0.07·p·(1-p))') is not a
    # claim; only a ceil mention WITH a claimed result on the same
    # line ('= 0.20c', '= 1c' with a wrong constant) must recompute.
    for m in re.finditer(r"ceil\s*\(", section):
        if any(s <= m.start() < e for s, e in ceil_spans):
            continue
        # Only a ceil mention with a claimed result counts: the result
        # must sit right after the call's closing paren ('= 1c'), not
        # anywhere later on the line — a symbolic 'ceil(0.07·p·(1-p))'
        # mention followed later in the same bullet by 'price = 40c'
        # is not a fee claim. The close is depth-counted: with nested
        # parens the first ')' does NOT close the call, so a numeric
        # '(1 - 0.40)' must not end the scan early — 'ceil(0.08 * 10 *
        # 0.40 * (1 - 0.40)) = 1c' (wrong constant) is a claim and must
        # fail. A negative claimed result ('= -1c') is a claim too.
        depth = 0
        close = -1
        for i in range(m.start(), len(section)):
            ch = section[i]
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    close = i
                    break
            elif ch == "\n":
                break  # the claim must sit on one line
        tail = section[close + 1:close + 21] if close >= 0 else ""
        if re.match(r"\s*=\s*-?[\d.]+\s*c", tail):
            line_end = section.find("\n", m.start())
            line = section[m.start():line_end if line_end >= 0
                           else len(section)]
            return Check("3. fee-math",
                         "every ceil(...) fee claim recomputes under "
                         "ceil(0.07*C*P*(1-P)) / PMUS S-069",
                         f"unverifiable ceil claim: {line.strip()[:80]!r}",
                         "FAIL")
    for m in re.finditer(
            r"net edge\s*=\s*([+-]?\d+(?:\.\d+)?)\s*c?\s*-\s*"
            r"([+-]?\d+(?:\.\d+)?)\s*c?\s*-\s*([+-]?\d+(?:\.\d+)?)\s*c?\s*=\s*"
            r"([+-]?\d+(?:\.\d+)?)\s*c", section, re.I):
        try:
            a, b, fee, edge = (float(m.group(i)) for i in range(1, 5))
        except ValueError:
            continue
        # Enclosing bullet (for the order size, the direction, and the
        # venue of THIS claim — a cross-venue thesis has Kalshi and
        # PMUS legs, and the thesis-level venue must not price a
        # Kalshi claim at the PMUS fee). Bullet boundaries are any
        # top-level / indented '- ' or '* ' marker, so a claim in a
        # '* ' bullet or before the first '- ' bullet is not read
        # against the whole header.
        starts = [bm.start() for bm in
                  re.finditer(r"(?m)^[ \t]*[-*]\s", section)]
        starts.append(len(section))
        b_start = max([s for s in starts if s <= m.start()],
                      default=0)
        b_end = min([s for s in starts if s > m.start()],
                    default=len(section))
        bullet = section[b_start:b_end]
        rel = m.start() - b_start
        pre = bullet[:rel]
        # Direction from the LAST buy/sell verb before the claim
        # (parentheticals stripped, so 'BUY NO (short YES)' is a BUY,
        # not a 'short'). 'short-dated'/'short-term' are not verbs
        # (the '-' lookahead), a negated verb ('do not sell') does
        # not count, and an earlier leg's verb does not shadow a
        # later one ('SELL ...; BUY ... net edge = ...' is a BUY). A
        # SELL's numbers are (entry, fair, fee, edge) — the fee is
        # charged on the ENTRY price (50c), not the fair value (5c).
        # A BUY's are (fair, entry, fee, edge). The arithmetic below
        # is direction-independent (a-b-fee), so a wrong direction
        # here misprices the FEE (evaluated at the fair price instead
        # of the entry price) while the arithmetic still passes —
        # direction is load-bearing.
        clause = re.sub(r"\([^)]*\)", " ", pre)
        is_sell = False
        for vm in reversed(list(re.finditer(
                r"\b(buy|bought|sell|sold|short(?!-))\b", clause, re.I))):
            before = clause[max(0, vm.start() - 12):vm.start()].lower()
            if re.search(r"\b(do not|don't|never|not)\s*$", before):
                continue  # negated verb ('do not sell')
            is_sell = vm.group(1).lower() in ("sell", "sold", "short")
            break
        entry_c, fair_c = (a, b) if is_sell else (b, a)
        bvenue = _claim_venue(bullet, rel, header)
        # Order size n: the nearest 'N contracts' in the enclosing
        # bullet, else 1 — and never 0 ('0 contracts open' must not
        # divide by zero). The fee is per ORDER, so the claim's
        # per-contract fee is fee(n)/n — but the claim is only
        # required to be CONSERVATIVE: its stated fee must be at
        # least the true amortised fee (a stated 1c at 3c covers the
        # true 0.21c for a 165-contract order; a stated 0.1c would
        # overstate the edge and fail).
        n, best_d = 1, None
        for nm in re.finditer(r"(\d+)\s+contracts?\b", bullet):
            nn = int(nm.group(1))
            if nn < 1:
                continue
            d = abs(nm.start() - rel)
            if best_d is None or d < best_d:
                best_d, n = d, nn
        try:
            true_fee_pc = fee_cents(n, entry_c, bvenue, when) / n
        except ValueError as e:
            return Check("3. fee-math",
                         "net-edge fee computable at the entry price "
                         "(PMUS needs a trade date)",
                         str(e), "FAIL")
        got_edge = round((fair_c - entry_c if not is_sell
                          else entry_c - fair_c) - fee, 2)
        if abs(got_edge - edge) > 0.1:
            shown = (f"{entry_c}-{fair_c}-{fee}"
                     if is_sell else f"{fair_c}-{entry_c}-{fee}")
            return Check("3. fee-math",
                         f"net edge arithmetic {shown} = {got_edge}c"
                         + (" (SELL)" if is_sell else ""),
                         f"thesis claims {edge}c", "FAIL")
        if fee < true_fee_pc - 0.01:
            return Check("3. fee-math",
                         f"net edge fee {fee}c understates true "
                         f"amortised fee {true_fee_pc:.2f}c/contract "
                         f"(n={n}, entry {entry_c:g}c)",
                         f"thesis claims net edge {edge}c", "FAIL")
        details.append(f"net edge {edge}c recomputes (fee {fee}c >= "
                       f"true {true_fee_pc:.2f}c/contract)")
        fee_verified = True
    # (b) Order-row fees in live_trades.jsonl (Kalshi journal; the fee
    # formula uses the traded side's price, so YES and NO rows alike).
    # Maker/resting rows (marketable False) pay no taker fee and are
    # skipped, not verified. A row without est_fee_cents fails: its
    # fee is unverifiable.
    trades_prob = _jsonl_problem(TRADES)
    if trades_prob:
        return Check("3. fee-math",
                     "live_trades.jsonl readable without corrupt lines",
                     trades_prob, "FAIL")
    n_verified, bad, skipped = 0, [], 0
    for row in _jsonl_rows(TRADES):
        if row.get("thesis") != thesis_id or row.get("kind") != "order":
            continue
        if row.get("marketable") is False:
            skipped += 1
            continue
        est = row.get("est_fee_cents")
        if est is None:
            bad.append(f"{row.get('ticker')} "
                       f"{str(row.get('ts', ''))[:10]}: no est_fee_cents")
            continue
        try:
            got = kalshi_fee_cents(int(row["count"]), float(row["price_c"]))
        except (KeyError, TypeError, ValueError):
            bad.append(f"{row.get('ticker')} {str(row.get('ts', ''))[:10]}: "
                       f"unparsable count/price")
            continue
        if got != est:
            bad.append(f"{row.get('ticker')} {str(row.get('ts', ''))[:10]}: "
                       f"journal {est}c recomputed {got}c")
        else:
            n_verified += 1
    if bad:
        return Check("3. fee-math",
                     "journal est_fee_cents recompute via Kalshi formula",
                     "; ".join(bad[:3]), "FAIL")
    if n_verified:
        details.append(f"{n_verified} journal order rows recompute")
        fee_verified = True
    if skipped:
        details.append(f"{skipped} maker/resting rows skipped (no taker "
                       f"fee)")
    # (c) PMUS regime, only when the thesis itself has PMUS legs.
    pmus_ok = False
    if venue == "pmus":
        # The coefficient is a regime fact recorded wherever it appears
        # in the thesis record (T-003's is in a dated note); the venue
        # determination above (header legs only) is what stops
        # cross-venue mentions in a Kalshi thesis from triggering this
        # branch. A coefficient is REQUIRED on a PMUS thesis, and it
        # alone does not pass the check — some fee figure must
        # recompute (see fee_verified above). EVERY claimed
        # coefficient must match the regime: a background 'S-069
        # (0.02085 window)' mention must not rescue a 'coefficient
        # 0.2085' typo, and a contract price ('BUY YES PMUS-BTC at
        # 0.05') is not a coefficient — the word 'coefficient' must
        # sit next to the number.
        coef_claims = []
        # Pattern 1: 'coefficient 0.02085' — but NOT 'correlation
        # coefficient 0.85' (a different statistic), and the number
        # may be a typo ('coefficient 2.085') or a percent
        # ('coefficient 6.95%' = 0.0695): capture the raw number and
        # normalise a trailing '%' so both are judged as coefficients
        # (a bare 2.085 fails the regime check, as it must).
        # Pattern 2: 'PMUS fee coefficient (S-069): 0.02085' — digits
        # may sit between 'coefficient' and the number ('S-069').
        # A regime contrast ('0.02085 (vs gross coefficient of
        # 0.0695)') states both values without claiming both: a
        # number whose preceding 30 chars carry 'vs'/'versus'/
        # 'compared to' is the contrast value, not the claim.
        for pat in (r"(?<!correlation\s)\bcoeff(?:icient)?\b\.?\s*(?:\([^)]*\)\s*)?"
                    r"(?:[:=]|is|of)?\s*(?<![\d-])([\d.]+)\s*(%)?",
                    r"pmus[^\n]{0,40}?(?<!correlation\s)\bcoeff(?:icient)?\b\.?"
                    r".{0,20}?(?<![\d-])([\d.]+)\s*(%)?"):
            for m in re.finditer(pat, section, re.I):
                try:
                    v = float(m.group(1))
                except ValueError:
                    continue
                if m.group(2):
                    v /= 100.0
                pre = section[max(0, m.start(1) - 30):m.start(1)]
                if re.search(r"\b(vs|versus|compared to)\b", pre, re.I):
                    continue  # regime contrast, not the claimed value
                coef_claims.append(v)
        if not coef_claims:
            return Check("3. fee-math",
                         "PMUS taker coefficient stated in the thesis",
                         "PMUS legs present, no coefficient claimed",
                         "FAIL")
        if when is not None:
            coef = pmus_fee_coefficient(when)
            bad = [c for c in coef_claims if abs(c - coef) > 1e-9]
            if bad:
                return Check("3. fee-math",
                             f"PMUS coef {coef} for {when} (S-069 window)",
                             f"thesis uses {bad[0]}", "FAIL")
            details.append(f"PMUS coef {coef} correct for {when}")
        else:
            bad = [c for c in coef_claims
                   if c not in (PMUS_NET_COEF, PMUS_GROSS_COEF)]
            if bad:
                return Check("3. fee-math",
                             "PMUS coef is a valid S-069 regime value "
                             "(0.02085 net / 0.0695 gross)",
                             f"thesis uses {bad[0]}", "FAIL")
            details.append(f"PMUS coef {coef_claims[0]} is a valid regime "
                           f"value (thesis date unknown)")
        pmus_ok = True
    else:
        details.append("PMUS N/A (no PMUS legs)")
    if not fee_verified and not pmus_ok:
        if thesis_id in LEGACY_THESIS_IDS:
            return Check("3. fee-math",
                         "fee math stated in thesis or present in journal",
                         "LEGACY: thesis never traded and states no fee "
                         "math; nothing to recompute (retrospective only)",
                         "N/A")
        if skipped:
            return Check("3. fee-math",
                         "fee math stated in thesis or present in journal",
                         f"only {skipped} maker/resting journal row(s) "
                         f"(no taker fee to verify) and no fee claim in "
                         f"thesis text", "FAIL")
        return Check("3. fee-math",
                     "fee math stated in thesis or present in journal",
                     "no fee claim in thesis text and no journal order "
                     "rows", "FAIL")
    if venue == "pmus" and not fee_verified:
        return Check("3. fee-math",
                     "PMUS fee or net-edge figure recomputed (coefficient "
                     "alone is not fee math)",
                     "coefficient verified but no fee/net-edge figure "
                     "recomputes", "FAIL")
    return Check("3. fee-math",
                 "Kalshi fee + net edge recompute; PMUS coef per S-069",
                 "; ".join(details), "PASS")


# ------------------------------------------------------------- check 4

def _parse_ts(ts):
    """Journal timestamp -> (aware datetime in UTC, has_time). A
    date-only timestamp has no time of day (midnight UTC). Returns
    (None, False) when the timestamp is missing or unparseable."""
    s = str(ts or "").strip()
    if not s:
        return None, False
    try:
        d = date.fromisoformat(s[:10])
    except ValueError:
        return None, False
    if len(s) > 10 and ("T" in s or " " in s):
        iso = s[:-1] + "+00:00" if s.endswith(("Z", "z")) else s
        try:
            dt = datetime.fromisoformat(iso)
        except ValueError:
            return (datetime(d.year, d.month, d.day,
                             tzinfo=timezone.utc), False)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc), True
    return datetime(d.year, d.month, d.day, tzinfo=timezone.utc), False


def _ts_key(ts, kind):
    """Sort key for journal timestamps: the full INSTANT (normalised
    to UTC — a '-04:00' offset must not split same-instant events
    across dates), then kind, then the raw string. A row WITHOUT a
    time of day sorts at END of its day, not midnight: a date-only
    close_pnl must replay AFTER same-day intraday orders, or the
    closed lot lingers in open_lots. Kind breaks ties at the same
    instant (order before close_pnl — a close flattens what the order
    opened); a 14:00 re-open after a 12:00 close is ordered by the
    instant, not the kind. A missing/unparseable timestamp sorts at
    datetime.min AND is an error in build_timeline (an unplaceable row
    must not silently replay first)."""
    dt, has_time = _parse_ts(ts)
    if dt is None:
        dt = datetime.min.replace(tzinfo=timezone.utc)
    elif not has_time:
        dt = dt.replace(hour=23, minute=59, second=59,
                        microsecond=999999)
    return (dt, 0 if kind == "order" else 1, str(ts or ""))


def _lot_direction(side, qty):
    """Which outcome a lot loses on: 'yes' = loses when the outcome is
    NO (a long YES lot, or a short NO lot — BUY YES and SELL NO on one
    ticker are the same directional risk and must aggregate for the
    per-position cap); 'no' = loses when the outcome is YES."""
    long_yes = (str(side).lower() == "yes") == (qty > 0)
    return "yes" if long_yes else "no"


def build_timeline(factors):
    """Rebuild open lots from live_trades.jsonl; return (max_pos,
    max_bucket, open_lots, errors).

    Lots are keyed by (thesis, ticker, side): YES and NO positions on
    one ticker are opposite directions and must never net. The
    per-position max (max_pos) aggregates by (thesis, ticker,
    DIRECTION) — BUY YES + SELL NO on one ticker lose on the same
    outcome, so splitting a position across them must not halve the
    measured max loss. Events are order rows (signed qty deltas) and
    close_pnl rows (flatten every side of that thesis/ticker). After
    every event, snapshot the per-position max loss and the
    per-factor bucket total; return the maxima seen, plus the CURRENT
    open lots (for candidate bucketing). A lot closed to zero via
    orders resets its accumulated fees, and a lot flipped in one order
    keeps only the new direction's fee — a later reopened lot must not
    inherit closed-direction fees. A partial close pro-rates the entry
    fees to the contracts still open; the closing order's fee is
    realised on the closed contracts, not open exposure (adding it to
    the shrunk lot would charge 1 remaining contract the entry fees
    of all 100 plus the exit fee of the 99 closed).
    Unparseable order rows, unknown actions, non-positive counts,
    non-finite prices, and missing/corrupt est_fee_cents on TAKER
    orders are ERRORS (returned, not dropped): hiding open risk is
    fail-open. (Maker rows carry no taker fee, so a missing
    est_fee_cents on them is not an error.)"""
    lots = {}  # (thesis, ticker, side) -> {qty, avg_c, fees_c}
    max_pos = {}  # (thesis, ticker, direction) -> max max-loss $ seen
    max_bucket = {}  # factor -> max bucket dollars seen
    errors = []

    def factor_of(thesis):
        entry = factors.get(thesis)
        return entry.get("factor") if isinstance(entry, dict) else None

    def netted():
        """Open lots netted by (thesis, ticker) in signed-YES space:
        buy NO 8 then buy YES 8 on one ticker is FLAT, not two open
        lots occupying the factor bucket forever (T-026 close,
        2026-12-29). Remaining avg/fees come from the larger side,
        pro-rated."""
        by_key = {}
        for (th, tk, side), lot in lots.items():
            if lot["qty"] == 0:
                continue
            signed = lot["qty"] if side == "yes" else -lot["qty"]
            yes_avg = lot["avg_c"] if side == "yes" else 100.0 - lot["avg_c"]
            by_key.setdefault((th, tk), []).append(
                (signed, yes_avg, lot["fees_c"]))
        out = {}
        for (th, tk), parts in by_key.items():
            net = sum(s for s, _a, _f in parts)
            if net == 0:
                continue
            same = [(s, a, f) for s, a, f in parts
                    if (s > 0) == (net > 0)]
            gross_same = sum(abs(s) for s, _a, _f in same)
            avg = (sum(abs(s) * a for s, a, _f in same) / gross_same
                   if gross_same else 0.0)
            fees = (sum(f for _s, _a, f in same)
                    * abs(net) / gross_same if gross_same else 0.0)
            out[(th, tk, "yes")] = {"qty": net, "avg_c": avg,
                                    "fees_c": fees}
        return out

    def snapshot():
        buckets = {}
        dir_ml = {}
        for (th, tk, side), lot in netted().items():
            if lot["qty"] == 0:
                continue
            ml_d = (sz.lot_max_loss_c(lot["qty"], lot["avg_c"])
                    + lot["fees_c"]) / 100.0
            dkey = (th, tk, _lot_direction(side, lot["qty"]))
            dir_ml[dkey] = dir_ml.get(dkey, 0.0) + ml_d
            f = factor_of(th)
            if f:
                buckets[f] = buckets.get(f, 0.0) + ml_d
        for k, v in dir_ml.items():
            max_pos[k] = max(max_pos.get(k, 0.0), v)
        for f, v in buckets.items():
            max_bucket[f] = max(max_bucket.get(f, 0.0), v)

    events = [(row.get("ts", ""), row) for row in _jsonl_rows(TRADES)
              if row.get("kind") in ("order", "close_pnl")]
    # A row with a missing/unparseable timestamp cannot be placed in
    # the replay: it is an error and is SKIPPED, not replayed first at
    # datetime.min (a newly opened order replayed before historical
    # closes would have its lot deleted by them).
    placed = []
    for ts, row in events:
        if _parse_ts(ts)[0] is None:
            errors.append(f"{row.get('thesis')} {row.get('ticker')} "
                          f"{str(ts)[:10]}: unparseable timestamp "
                          f"{ts!r} (row cannot be placed in the "
                          f"timeline)")
            continue
        placed.append((ts, row))
    events = placed
    events.sort(key=lambda e: _ts_key(e[0], e[1].get("kind")))
    for _, row in events:
        if row.get("kind") == "order":
            try:
                count = int(row["count"])
                price = float(row["price_c"])
            except (KeyError, TypeError, ValueError):
                errors.append(f"{row.get('thesis')} "
                              f"{row.get('ticker')} "
                              f"{str(row.get('ts', ''))[:10]}: unparsable "
                              f"count/price")
                continue
            if count <= 0:
                errors.append(f"{row.get('thesis')} "
                              f"{row.get('ticker')} "
                              f"{str(row.get('ts', ''))[:10]}: count "
                              f"{count} not > 0 (a negative count on "
                              f"'buy' would act as a sell)")
                continue
            if not math.isfinite(price):
                errors.append(f"{row.get('thesis')} "
                              f"{row.get('ticker')} "
                              f"{str(row.get('ts', ''))[:10]}: price not "
                              f"finite")
                continue
            if not 0 < price < 100:
                errors.append(f"{row.get('thesis')} "
                              f"{row.get('ticker')} "
                              f"{str(row.get('ts', ''))[:10]}: price "
                              f"{price}c out of bounds (0, 100) — a "
                              f"negative or >=100c price makes max loss "
                              f"negative or nonsensical")
                continue
            action = str(row.get("action", "")).lower()
            if action not in ("buy", "sell"):
                errors.append(f"{row.get('thesis')} "
                              f"{row.get('ticker')} "
                              f"{str(row.get('ts', ''))[:10]}: unknown "
                              f"action {row.get('action')!r} (a missing or "
                              f"uppercase action must not silently become "
                              f"a short)")
                continue
            # A taker order's fee is part of its max loss: a missing or
            # corrupt est_fee_cents must not default to $0 (that hides
            # exposure). A maker row pays no taker fee. One validated
            # path for both: the fee must be finite and >= 0 whenever
            # present (a NaN maker fee would poison max_pos/max_bucket
            # through max(0.0, NaN) == 0.0).
            fee_raw = row.get("est_fee_cents")
            if fee_raw is None:
                if row.get("marketable") is not False:
                    errors.append(f"{row.get('thesis')} "
                                  f"{row.get('ticker')} "
                                  f"{str(row.get('ts', ''))[:10]}: no "
                                  f"est_fee_cents on taker order")
                    continue
                fee = 0.0
            else:
                try:
                    fee = float(fee_raw)
                except (TypeError, ValueError):
                    errors.append(f"{row.get('thesis')} "
                                  f"{row.get('ticker')} "
                                  f"{str(row.get('ts', ''))[:10]}: "
                                  f"est_fee_cents unparsable")
                    continue
                if not math.isfinite(fee) or fee < 0:
                    errors.append(f"{row.get('thesis')} "
                                  f"{row.get('ticker')} "
                                  f"{str(row.get('ts', ''))[:10]}: "
                                  f"est_fee_cents {fee_raw!r} not finite "
                                  f"or negative")
                    continue
            side = str(row.get("side", "")).lower()
            if side not in ("yes", "no"):
                errors.append(f"{row.get('thesis')} "
                              f"{row.get('ticker')} "
                              f"{str(row.get('ts', ''))[:10]}: unknown "
                              f"side {row.get('side')!r} (must be "
                              f"'yes'/'no' — anything else silently "
                              f"classifies as 'no' in _lot_direction)")
                continue
            key = (row.get("thesis"), row.get("ticker"), side)
            lot = lots.setdefault(key, {"qty": 0, "avg_c": 0.0,
                                        "fees_c": 0.0})
            prev_qty = lot["qty"]
            dq = count if action == "buy" else -count
            if lot["qty"] == 0 or (lot["qty"] > 0) == (dq > 0):
                total = lot["qty"] * lot["avg_c"] + dq * price
                lot["qty"] += dq
                lot["avg_c"] = total / lot["qty"] if lot["qty"] else 0.0
                fee_mode = "add"
            elif abs(dq) <= abs(lot["qty"]):
                lot["qty"] += dq  # partial close keeps the lot average
                fee_mode = "prorate"
            else:
                lot["qty"] += dq  # flip: remainder opens at trade price
                lot["avg_c"] = price
                fee_mode = "flip"
            if lot["qty"] == 0:
                lot["fees_c"] = 0.0
                lot["avg_c"] = 0.0
            elif fee_mode == "flip":
                lot["fees_c"] = fee  # only the new direction's fee
            elif fee_mode == "prorate":
                # Entry fees pro-rate to the contracts still open; the
                # closing order's fee is realised, not open exposure.
                lot["fees_c"] = (lot["fees_c"] * abs(lot["qty"])
                                 / abs(prev_qty))
            else:
                lot["fees_c"] += fee
        else:  # close_pnl flattens every side of that thesis/ticker
            for k in [k for k in lots
                      if k[0] == row.get("thesis")
                      and k[1] == row.get("ticker")]:
                lots.pop(k, None)
            continue
        snapshot()
    open_lots = netted()
    return max_pos, max_bucket, open_lots, errors


def _position_max_loss_cents(position, when=None):
    """Max loss of a planned position, cents, with the taker fee. A
    fee_c stated in a bayes plan is per contract (bayes_arm convention)
    and is verified as such (the plan's claimed max loss); a missing
    fee_c is recomputed as the TRUE per-order fee (fee is per order,
    not per contract). Direction from 'action' ('buy' long, 'sell'
    short); default long YES."""
    n = int(position["contracts"])
    entry = float(position["entry_c"])
    venue_raw = position.get("venue")
    if venue_raw is None:
        low = str(position.get("name", "")).lower()
        venue_raw = ("pmus" if ("pmus" in low or "polymarket" in low
                                or any(s in low for s in
                                       ("rdc-", "aec-", "asc-", "tsc-",
                                        "ewc-", "paccc-")))
                     else "kalshi")
    venue = _venue(str(venue_raw).lower())
    if position.get("fee_c") is not None:
        fee = float(position["fee_c"]) * n
    else:
        fee = fee_cents(n, entry, venue, when)
    if str(position.get("action", "buy")).lower() == "sell":
        return n * (100.0 - entry) + fee
    return n * entry + fee


def _parse_planned_positions(section):
    """Planned positions for a full-path candidate, from the header:
    'Size: ≤N contracts per leg, ≤M legs' plus entry prices on
    BUY/SELL lines ('BUY YES <ticker> at the 3c ask', 'sold 1x YES @
    49c', 'BUY 10x YES ... @ 40c'). Returns (legs, max_legs) or
    (None, None) if the thesis does not state size + entry prices
    with numbers. All three leg patterns run and union (a thesis with
    one '@' leg and one 'at the ask' leg must not silently drop the
    second). The ticker is greedy (\\S+): two legs on different
    tickers at the same price are two legs. The gap between ticker
    and price may not cross ';' or a newline, so 'SELL YES KXFOO
    (resting near 40c); stop-loss @ 85c' is NOT an 85c leg. An
    explicit 'Nx' count is honoured as max(max_contracts, N) — a leg
    stating 20x under a '≤10 contracts per leg' header measures 20
    (the larger exposure). Legs are deduplicated on (verb, side,
    ticker, price), and an unnamed leg that restates a named leg at
    the same price ('BUY YES KXFOO @ 40c (BUY YES at the 40c ask)')
    is one leg, not two. The BUY/SELL verb must start a clause —
    'Do not BUY; SELL YES X at the 10c bid' is a SELL at 10c, not a
    BUY."""
    head = header_of(section)
    m = re.search(r"(?:≤|<=)\s*(\d+)\s*contracts per leg", head)
    if not m:
        m = re.search(r"(\d+)\s*contracts per leg", head)
    if not m:
        return None, None
    max_contracts = int(m.group(1))
    mm = re.search(r"(?:≤|<=|max\s+)(\d+)\s*legs?\b", head)
    max_legs = int(mm.group(1)) if mm else None
    legs, seen = [], set()

    def add(verb, side, name, price, qty=None):
        v, s = verb.lower(), side.lower()
        n = (name or "").lower()
        p = float(price)
        contracts = max(max_contracts, int(qty)) if qty else max_contracts
        key = (v, s, n, p)
        if key in seen:
            return
        if not n:
            # Unnamed leg restating a named leg at the same price.
            if any(k[0] == v and k[1] == s and k[3] == p and k[2]
                   for k in seen):
                return
        else:
            # Named leg restating an unnamed one: drop the unnamed.
            for k in [k for k in seen if k[0] == v and k[1] == s
                      and k[3] == p and not k[2]]:
                seen.discard(k)
                legs[:] = [lg for lg in legs
                           if not (lg["action"] == v and lg["side"] == s
                                   and not lg["name"]
                                   and lg["entry_c"] == p)]
        seen.add(key)
        legs.append({"contracts": contracts,
                     "entry_c": p,
                     "action": v,
                     "side": s,
                     "name": name, "fee_c": None})

    # Clause boundary before the verb: start of line, ';', ',', '.',
    # ':', '(', or a bullet marker.
    verb = r"(?:^|[;,.:(]\s*|-\s+|\*\*)\s*(BUY|SELL)\b"
    gap = r"[^;\n]{0,60}?"  # never crosses a clause / line boundary
    # '@' form, with an optional quantity token: 'BUY 10x YES X @ 40c',
    # 'BUY YES @ 40c' (unnamed). The ticker must not eat the '@'.
    for m in re.finditer(
            verb + r"\s+(?:(\d+)\s*x\s+)?(YES|NO)(?:\s+(?!@)(\S+))?"
            + gap + r"@\s*(\d+(?:\.\d+)?)\s*c\b", head, re.I | re.M):
        add(m.group(1), m.group(3), m.group(4), m.group(5),
            m.group(2))
    # 'at the ask/bid' form: 'BUY YES X at the 40c ask'. The ticker is
    # captured when present ('BUY YES KXFOO at the 3c ask'); without
    # one the leg is unnamed (name None) but still counted. The ticker
    # must not eat 'at' ('BUY YES at the 40c ask' has no ticker).
    for m in re.finditer(
            verb + r"\s+(?:(\d+)\s*x\s+)?(YES|NO)(?:\s+(?!at\s+the\b)"
            r"(\S+))?" + gap + r"at the (\d+(?:\.\d+)?)\s*c (ask|bid)",
            head, re.I | re.M):
        add(m.group(1), m.group(3), m.group(4), m.group(5),
            m.group(2))
    # Past-tense form: 'sold 1x YES @ 49c', 'bought 2x NO @ 30c', with
    # an optional ticker ('sold 1x YES KXFOO @ 49c').
    for m in re.finditer(
            r"\b(sold|bought)\s+(\d+)\s*x\s+(YES|NO)(?:\s+(\S+))?"
            r"\s+@\s*(\d+(?:\.\d+)?)\s*c\b", head, re.I):
        add("sell" if m.group(1).lower() == "sold" else "buy",
            m.group(3), m.group(4), m.group(5), m.group(2))
    return (legs, max_legs) if legs else (None, None)


def latest_cap_statement(exclude_thesis=None, venue=None):
    """Latest dated cap statement in OTHER thesis sections:
    'cap ... P% x/of $V.dd' (x, ×, *, or 'of'; '~$260' without cents
    never matches). The candidate's own section never corroborates
    itself, and the regex is anchored on 'cap' so any prose '7% x
    $100.00' cannot overwrite the portfolio. Returns
    (portfolio_cents, thesis_id, date_or_None), preferring the NEWEST
    dated statement (file order is not chronological)."""
    found = []  # (date, file_order, cents, tid)
    order = 0
    pat = (r"cap[^\n]{0,40}?(\d+(?:\.\d+)?)%\s*(?:x|×|\*|of)\s*~?"
           r"\$([\d,]+\.\d{2})")
    for tid, section in all_sections():
        if tid == exclude_thesis:
            continue
        if venue is not None:
            sec_venue = ("pmus" if has_pmus_legs(header_of(section))
                         else "kalshi")
            if sec_venue != venue:
                continue  # a PMUS book never corroborates a Kalshi
                # cap statement or vice versa (venue-blind, 2026-12-29)
        sy = None  # the section's year anchors yearless bullet dates
        sm = re.search(r"20\d\d-\d\d-\d\d", section)
        if sm:
            try:
                sy = date.fromisoformat(sm.group(0)).year
            except ValueError:
                pass
        for b in _bullets(section):
            for m in re.finditer(pat, b, re.I):
                found.append((_first_date(b, sy), order,
                              int(round(float(m.group(2).replace(",", ""))
                                        * 100)), tid))
                order += 1
    if not found:
        return None
    dated = [f for f in found if f[0] is not None]
    pick = (max(dated, key=lambda f: (f[0], f[1])) if dated
            else found[-1])
    return (pick[2], pick[3], pick[0])


def _latest_trade_date():
    # UTC-normalised via _parse_ts: a trade at 2026-10-30T21:00-04:00
    # is 2026-10-31 in UTC, not 2026-10-30 (the lexical [:10] slice).
    latest = None
    for row in _jsonl_rows(TRADES):
        dt, _has_time = _parse_ts(row.get("ts", ""))
        if dt is None:
            continue
        d = dt.date()
        latest = d if latest is None else max(latest, d)
    return latest


def _other_usable(other, latest_trade):
    """An independent cap statement is usable as corroboration only if
    it is DATED and no more than 30 days older than the latest trade.
    An undated statement's age is unverifiable, and a stale one can
    neither corroborate a current plan figure nor block it — it is
    ignored (the plan figure then stands alone, noted)."""
    if other is None:
        return False
    _v, _t, d = other
    if d is None:
        return False
    if latest_trade is not None and (latest_trade - d).days > 30:
        return False
    return True


def _portfolio_cents(thesis_id, plan, venue=None):
    """Portfolio value in cents + source note. The plan's figure is
    cross-checked against cap statements in OTHER thesis sections;
    the candidate's own section never corroborates itself. A plan
    figure and an independent statement may disagree by up to 10%
    (a $2.50 trade moves a $100 portfolio 2.5% — equity moves; the
    2% bar rejected real changes). A non-positive plan figure is
    invalid, and a MALFORMED plan figure (e.g. '$80.00' as a string)
    fails closed — it must not silently fall back to another thesis's
    older statement and compute inflated caps. An independent
    statement more than 30 days older than the latest trade, or
    undated, is not usable as corroboration (see _other_usable); when
    the plan figure is absent and the only statement is stale or
    undated, the check fails. Returns (cents, source) or
    (None, reason). There is no live balance read available to this
    checker (no live order path by design); the plan + cross-check is
    the record-based substitute, and its limits are stated in the
    source note."""
    plan_v = None
    plan_malformed = False
    if plan is not None:
        raw = plan.get("portfolio_cents")
        if raw is not None:
            try:
                plan_v = _num(raw)
            except (TypeError, ValueError):
                plan_malformed = True
        if plan_v is not None and (not math.isfinite(plan_v)
                                   or plan_v <= 0):
            return None, (f"plan portfolio_cents {plan_v} not finite "
                          f"and > 0")
    if plan_malformed:
        return None, ("plan portfolio_cents is malformed (not a "
                      "number); cannot fall back to another thesis's "
                      "cap statement")
    other = latest_cap_statement(exclude_thesis=thesis_id, venue=venue)
    latest_trade = _latest_trade_date()
    if plan_v is not None and other is not None \
            and _other_usable(other, latest_trade):
        other_v, other_tid, other_d = other
        if abs(plan_v - other_v) / max(plan_v, other_v) > 0.10:
            return None, (f"portfolio figures disagree >10%: plan "
                          f"${plan_v / 100:.2f} vs {other_tid} "
                          f"${other_v / 100:.2f}")
        return plan_v, (f"plan ${plan_v / 100:.2f}, corroborated by "
                        f"{other_tid} ${other_v / 100:.2f} ({other_d})")
    if plan_v is not None:
        note = (f"plan ${plan_v / 100:.2f} (independent statement "
                f"stale/undated, not used as corroboration)"
                if other is not None else
                f"plan ${plan_v / 100:.2f} (no independent "
                f"corroboration on file)")
        return plan_v, note
    if other is not None:
        other_v, other_tid, other_d = other
        if not _other_usable(other, latest_trade):
            return None, (f"portfolio value stale/undated: latest "
                          f"statement {other_tid} "
                          f"${other_v / 100:.2f}"
                          + (f" dated {other_d}" if other_d else
                             " (undated)")
                          + f", latest trade {latest_trade}")
        return other_v, (f"{other_tid} cap statement "
                         f"${other_v / 100:.2f} ({other_d})")
    return None, "no portfolio value in plan or another thesis's cap statement"


def check_cap_math(thesis_id, section, probationary):
    """Check 4: factor registry, caps from live portfolio, bucket math."""
    trades_prob = _jsonl_problem(TRADES)
    if trades_prob:
        return Check("4. cap-math",
                     "live_trades.jsonl readable without corrupt lines",
                     trades_prob, "FAIL")
    factors = _read_json(FACTORS)
    entry = factors.get(thesis_id)
    if not isinstance(entry, dict) or not entry.get("factor"):
        return Check("4. cap-math",
                     "factors.json entry with a factor (harness fails "
                     "closed without one)",
                     f"no {thesis_id} entry in factors.json", "FAIL")
    factor = entry["factor"]
    cap_pct = float(entry.get("cap_pct", sz.DEFAULT_CAP_PCT))
    bucket_pct = float(entry.get("bucket_cap_pct", sz.DEFAULT_CAP_PCT))
    plan = load_bayes_plan(thesis_id)
    cand_venue = "pmus" if has_pmus_legs(header_of(section)) else "kalshi"
    portfolio_c, pf_source = _portfolio_cents(thesis_id, plan,
                                              venue=cand_venue)
    if portfolio_c is None:
        return Check("4. cap-math",
                     "portfolio value readable from plan or another "
                     "thesis's cap statement",
                     pf_source, "FAIL")
    # Integer cents throughout: cap_cents returns a float, and a
    # divide-by-100/multiply-by-100 round-trip loses 1 ulp (253c ->
    # 252.999...). Round once to whole cents. A probationary thesis
    # takes the TIGHTER of its factors.json cap and the 2.5%
    # probationary cap (a 1% per-thesis cap is not widened to 2.5%).
    pos_cap_c = int(round(sz.cap_cents(
        portfolio_c, cap_pct if not probationary
        else min(cap_pct, bayes_arm.PROB_CAP_PCT))))
    bucket_cap_c = int(round(sz.cap_cents(portfolio_c, bucket_pct)))
    pos_cap = pos_cap_c / 100.0
    bucket_cap = bucket_cap_c / 100.0
    # The thesis's own stated cap number, when present, must recompute
    # — including the portfolio it was computed from (x, ×, * spellings;
    # '$1,250.00' parses with the comma, '1.2.3' never matches).
    m = re.search(r"probationary cap max\(2\.5% (?:x|×|\*|of) "
                  r"\$(\d[\d,]*(?:\.\d+)?)(?![\d.,])[^=]{0,20}?=\s*"
                  r"\$(\d[\d,]*(?:\.\d+)?)(?![\d.,])",
                  section)
    if m and probationary:
        stated_pf = float(m.group(1).replace(",", ""))
        stated = float(m.group(2).replace(",", ""))
        if abs(stated_pf - portfolio_c / 100) > 0.01:
            return Check("4. cap-math",
                         f"probationary cap computed from portfolio "
                         f"${portfolio_c / 100:.2f}",
                         f"thesis states it from ${stated_pf:.2f}", "FAIL")
        if abs(stated - pos_cap) > 0.01:
            return Check("4. cap-math",
                         f"probationary cap max(2.5% x "
                         f"${portfolio_c / 100:.2f}, $2.50) = ${pos_cap:.2f}",
                         f"thesis states ${stated:.2f}", "FAIL")
    when = _thesis_trade_date(section, plan)
    max_pos, max_bucket, open_lots, tl_errors = build_timeline(factors)
    if tl_errors:
        return Check("4. cap-math",
                     "live_trades.jsonl order rows all parseable with a "
                     "known action",
                     "; ".join(tl_errors[:3]), "FAIL")
    problems = []
    details = []
    # (a) Candidate planned positions: bayes plan (probationary) or the
    # thesis's stated size + entry prices (full-path candidate). An
    # empty/missing plan position list is a FAIL, not a $0 pass.
    planned = []
    max_legs = None
    if probationary:
        if plan and plan.get("positions"):
            planned, pos_problems = _resolve_plan_positions(plan, when)
            if pos_problems:
                return Check("4. cap-math",
                             "planned positions in the bayes plan "
                             "well-formed with verified fees",
                             "; ".join(pos_problems), "FAIL")
        elif thesis_id in LEGACY_THESIS_IDS:
            planned = []  # retrospective: timeline path below, not a
            # $0 candidate pass — a closed thesis's live risk is what
            # the journal can verify.
        else:
            return Check("4. cap-math",
                         "planned positions present in the bayes plan",
                         "probationary thesis with no planned positions "
                         "in its bayes plan", "FAIL")
    elif thesis_id not in LEGACY_THESIS_IDS:
        planned, max_legs = _parse_planned_positions(section)
        if not planned:
            return Check("4. cap-math",
                         "planned positions stated with numbers (size + "
                         "entry price per leg)",
                         "no parseable planned positions in thesis header",
                         "FAIL")
        if max_legs is not None and len(planned) > max_legs:
            problems.append(f"planned legs {len(planned)} exceed stated "
                            f"max {max_legs} legs")
    # Named legs aggregate by (ticker, side): two tranches on the same
    # contract are ONE position for the per-position cap (two $1.50
    # tranches breach a $2.50 cap once filled, even though each alone
    # passes). Unnamed legs (no ticker) are checked individually.
    planned_by_key = {}
    planned_sum_c = 0.0
    for p in planned:
        ml_c = _position_max_loss_cents(p, when)
        planned_sum_c += ml_c
        if p.get("name"):
            # Tickers are case-insensitive identifiers: the thesis may
            # write 'kxcpi-...' while the journal logs 'KXCPI-...'.
            # Both sides of the dedup key are normalised, or the open
            # lot is counted on top of the planned position.
            key = (str(p["name"]).upper(),
                   str(p.get("side", "yes")).lower())
            planned_by_key[key] = planned_by_key.get(key, 0.0) + ml_c
        elif ml_c > pos_cap_c + 1e-9:
            problems.append(f"planned unnamed {p.get('side', 'yes')} "
                            f"position max loss ${ml_c / 100:.2f} exceeds "
                            f"per-position cap ${pos_cap:.2f}")
    for (tk, s), agg_c in planned_by_key.items():
        if agg_c > pos_cap_c + 1e-9:
            problems.append(f"planned position {tk} {s} max loss "
                            f"${agg_c / 100:.2f} exceeds per-position "
                            f"cap ${pos_cap:.2f}")
    if planned:
        # Size-function table, when the thesis states one (Unicode →
        # or ASCII ->): the stated size must FIT the cap under the
        # true per-order fee (the thesis may undersize; it must not
        # oversize). Scanned in the header only (journal bullets must
        # not match), and each row is priced at ITS leg's venue — a
        # Kalshi row on a cross-venue thesis must not be validated
        # against the lower PMUS fee. Ask rows are BUYs (max loss
        # n*ask+fee); bid rows are SELLs (max loss n*(100-bid)+fee) —
        # a bid-only table must not escape the check.
        header = header_of(section)
        for bullet in _bullets(header):
            for m in re.finditer(
                    r"(ask|bid) (\d+)c (?:→|->) (\d+) contracts?\b",
                    bullet):
                # Each row is priced at ITS leg's venue: the nearest
                # venue mention before the row in the bullet (a
                # cross-venue single-bullet table prices each row at
                # its own venue); a dedicated PMUS bullet ('- **Sizing
                # (PMUS):** ask 50c -> 5 contracts') resolves PMUS
                # from the header's single-venue fallback.
                bvenue = _claim_venue(bullet, m.start(), header)
                is_bid = m.group(1).lower() == "bid"
                px, n = int(m.group(2)), int(m.group(3))
                try:
                    true_fee = fee_cents(n, px, bvenue, when)
                except ValueError as e:
                    return Check("4. cap-math",
                                 "size-table fee computable",
                                 str(e), "FAIL")
                ml_c = (n * (100 - px) + true_fee if is_bid
                        else n * px + true_fee)
                if ml_c > pos_cap_c + 1e-9:
                    return Check(
                        "4. cap-math",
                        f"size table {m.group(1)} {px}c -> {n} contracts "
                        f"fits cap ${pos_cap:.2f} at true per-order fee",
                        f"{'sell' if is_bid else 'buy'} {n} x {px}c + "
                        f"fee {true_fee}c = ${ml_c / 100:.2f} exceeds cap",
                        "FAIL")
        details.append(f"planned legs sum ${planned_sum_c / 100:.2f} "
                       f"(each <= per-position cap ${pos_cap:.2f})")
    # (b) Timeline: any lot this thesis ever held must have been within
    # the cap (also catches a probationary thesis that already traded
    # live over-cap).
    own_timeline = [v for (th, _tk, _s), v in max_pos.items()
                    if th == thesis_id]
    own_max = max(own_timeline) if own_timeline else 0.0
    if own_max > pos_cap + 1e-9:
        problems.append(f"timeline max per-position loss ${own_max:.2f} "
                        f"exceeds cap ${pos_cap:.2f}")
    # (c) Factor bucket. Planned positions + currently-open lots
    # sharing the factor — except where a planned position IS an open
    # lot (same ticker+side): there the bucket takes the planned total
    # (the SUM of its tranches) against the open lot's max loss and
    # adds only the excess, or the candidate's exposure is counted
    # twice once a leg is live. Legacy theses (no planned positions)
    # use the timeline max bucket (their historical simultaneous
    # exposure).
    if planned:
        bucket_c = planned_sum_c
        for (th, tk, s), lot in open_lots.items():
            f = factors.get(th, {})
            if not (isinstance(f, dict) and f.get("factor") == factor):
                continue
            lot_ml = (sz.lot_max_loss_c(lot["qty"], lot["avg_c"])
                      + lot["fees_c"])
            # Same normalisation as the planned side of the key (see
            # above): a lowercase ticker in the thesis must still
            # dedup against the journal's uppercase ticker.
            lk = ((str(tk).upper(), str(s).lower())
                  if isinstance(tk, str) and isinstance(s, str) else None)
            if th == thesis_id and lk is not None and lk in planned_by_key:
                bucket_c += max(0.0, lot_ml - planned_by_key[lk])
            else:
                bucket_c += lot_ml
        bucket = bucket_c / 100.0
    else:
        bucket = max_bucket.get(factor, 0.0)
    if bucket > bucket_cap + 1e-9:
        problems.append(f"factor bucket ${bucket:.2f} exceeds cap "
                        f"${bucket_cap:.2f}")
    details.append(f"bucket '{factor}' ${bucket:.2f} vs ${bucket_cap:.2f}")
    if own_max and not planned:
        details.append(f"timeline max per-position ${own_max:.2f} vs "
                       f"${pos_cap:.2f}")
    bar = (f"position <= ${pos_cap:.2f}, bucket '{factor}' <= "
           f"${bucket_cap:.2f} (portfolio ${portfolio_c / 100:.2f} "
           f"from {pf_source})")
    return Check("4. cap-math", bar, "; ".join(problems or details),
                 "FAIL" if problems else "PASS")


# ------------------------------------------------------------- check 5

def _transcript_path_ok(path_str, thesis_id):
    """A cited transcript path is usable iff it names this thesis and
    resolves inside gemini_logs/ (a bare 'T-01' must not match T-010)."""
    if not path_str:
        return False
    p = (REPO / path_str).resolve()
    try:
        p.relative_to(GEMINI_LOGS.resolve())
    except ValueError:
        return False
    return bool(re.search(rf"redteam-{re.escape(thesis_id)}(?=[-_.])",
                          p.name))


def _transcript_matches_journal(transcript, journal_row):
    """The cited transcript must be the journal row's own run: the
    transcript filename carries the run's UTC timestamp
    (YYYY-MM-DD_HHMMSS), and the journal row carries the same run's
    'ts'. They must agree within 5 minutes (writer skew). A cited
    transcript from an EARLIER run must not stand in for the latest
    journal run's verdict."""
    if not transcript or not isinstance(journal_row, dict):
        return False
    m = re.search(r"(\d{4}-\d{2}-\d{2})_(\d{2})(\d{2})(\d{2})",
                  Path(transcript).name)
    if not m:
        return False
    try:
        t_ts = datetime.strptime(
            m.group(0), "%Y-%m-%d_%H%M%S").replace(tzinfo=timezone.utc)
        j_ts = datetime.fromisoformat(
            str(journal_row.get("ts", "")).replace("Z", "+00:00"))
    except ValueError:
        return False
    if j_ts.tzinfo is None:
        # A naive journal timestamp is ambiguous: assuming UTC could
        # match the wrong run (a local-time writer is 4-5h off) —
        # fail closed instead.
        return False
    return abs((t_ts - j_ts).total_seconds()) <= 300


def _recorded_redteam_verdicts(section):
    """Arming verdicts recorded in the thesis text: [(verdict, transcript
    path or None)], in file order. Parsed bullet by bullet (a bullet
    never spans into the next one, so 'red-team' in one bullet cannot
    pair with a VERDICT: in the next). The verdict is the LAST one in
    the bullet and the transcript is the LAST gemini_logs path in it —
    'Prior VERDICT: PASS (_1.md) superseded -> VERDICT: KILL' is a
    KILL, and 'Prior VERDICT: REVISE (_1.md), re-ran -> VERDICT: PASS
    (_2.md)' is a PASS on _2.md. 'redteam' / 'red team' count as
    'red-team'. A bullet is a weekly position check — and skipped —
    only when it says so ('weekly red-team' / 'weekly pass' / 'weekly
    position check'); a bullet that merely mentions a weekly series
    (weekly jobless claims, weekly EIA) is a real arming verdict. The
    transcript path is the LAST gemini_logs path in the bullet (it may
    sit after the VERDICT, and a wrapped path 'gemini_logs/\\n
    2026-...md' is rejoined)."""
    out = []
    for bullet in _bullets(section):
        if not re.search(r"red[\s-]?team", bullet, re.I):
            continue
        if re.search(r"\bweekly\s+(?:position\s+)?(?:red[\s-]?team|check|"
                     r"pass\b(?!\s*:))", bullet, re.I):
            continue
        verdicts = OLD_VERDICT_RE.findall(bullet)
        if not verdicts:
            continue
        t = None
        for tm in re.finditer(r"gemini_logs/\s*([^\s\)\]]+\.md)", bullet):
            t = "gemini_logs/" + tm.group(1)
        verdict = OLD_TO_NEW.get(verdicts[-1].upper(),
                                 verdicts[-1].upper())
        out.append((verdict, t))
    return out


def check_redteam(thesis_id, section, pre_redteam=False):
    """Check 5: latest arming-scope red-team verdict is PASS + transcript.

    PASS clears ONLY on a trailing fenced-JSON PASS, verified in the
    transcript file itself. A prose KEEP/EXIT (old era) can FAIL the
    check but never passes it — including when parse_json_verdict
    deliberately returns None on a malformed JSON block (a prose
    'VERDICT: PASS' elsewhere in the file must not override that
    fail-closed None). The journal's LATEST arming row is decisive:
    an unparseable latest run is a FAIL, not a pass on an earlier
    run's PASS. No glob fallback: the recorded bullet must cite its
    exact transcript path, and the path must belong to this thesis."""
    if pre_redteam:
        return Check("5. redteam",
                     "arming-scope red-team verdict PASS + transcript",
                     "not yet run (pre-redteam mode)", "N/A")
    journal_prob = _jsonl_problem(JOURNAL)
    if journal_prob:
        return Check("5. redteam",
                     "second_opinion.jsonl readable without corrupt lines",
                     journal_prob, "FAIL")
    recorded = _recorded_redteam_verdicts(section)
    journal = journal_arming_rows(thesis_id)
    journal_latest = None  # (verdict, via_json) of the LATEST arming row
    journal_undecidable = False
    if journal:
        v = parse_json_verdict(journal[-1].get("response", ""))
        if v is not None:
            journal_latest = (v, True)
        else:
            pv = prose_verdict(journal[-1].get("response", ""))
            if pv is not None:
                journal_latest = (pv, False)
            else:
                journal_undecidable = True
    if not recorded and journal_latest is None and not journal_undecidable:
        if thesis_id in LEGACY_THESIS_IDS:
            return Check("5. redteam",
                         "arming-scope red-team verdict PASS + transcript",
                         "LEGACY: armed pre-revamp (frozen legacy set), "
                         "no arming-scope verdict on file (weekly "
                         "position checks only); retrospective only, not "
                         "a pass", "N/A")
        return Check("5. redteam",
                     "arming-scope red-team verdict PASS + transcript",
                     "no arming-scope red-team verdict on file", "FAIL")
    if journal_undecidable:
        return Check("5. redteam",
                     "latest journal arming run has a parseable verdict",
                     "latest journal arming run is unparseable (no JSON "
                     "block, no prose verdict)", "FAIL")
    latest = recorded[-1][0] if recorded else journal_latest[0]
    transcript = recorded[-1][1] if recorded else None
    # Journal cross-check: the latest journal verdict contradicting
    # the thesis record fails. A prose-only latest journal run fails
    # outright: its verdict is unverifiable, so an older transcript's
    # PASS must not stand in for it (via_json is load-bearing, not
    # dead data).
    if journal_latest is not None and not journal_latest[1]:
        return Check("5. redteam",
                     "latest journal arming run has a parseable JSON "
                     "verdict",
                     f"latest journal arming run is prose-only "
                     f"({journal_latest[0]}); a prose verdict never "
                     f"clears the gate", "FAIL")
    if journal_latest is not None and recorded:
        if journal_latest[0] != recorded[-1][0]:
            return Check("5. redteam",
                         "journal arming verdict agrees with thesis record",
                         f"journal latest {journal_latest[0]}, "
                         f"thesis latest {recorded[-1][0]}", "FAIL")
    if latest != "PASS":
        detail = f"latest arming verdict {latest}"
        if transcript:
            detail += f" (transcript {transcript})"
        return Check("5. redteam",
                     "arming-scope red-team verdict PASS + transcript",
                     detail, "FAIL")
    # PASS claimed: the recorded bullet must cite its exact transcript
    # path, the path must belong to this thesis and exist, the
    # transcript's own trailing JSON block must parse to PASS, and —
    # when a journal arming row exists — the cited transcript must be
    # THAT run's transcript (filename timestamp vs the row's ts), not
    # an earlier run's.
    if transcript is None or not _transcript_path_ok(transcript, thesis_id):
        return Check("5. redteam",
                     "arming-scope red-team verdict PASS + transcript",
                     "PASS recorded but no valid transcript path cited "
                     "in the thesis record", "FAIL")
    if journal and not _transcript_matches_journal(transcript,
                                                   journal[-1]):
        return Check("5. redteam",
                     "cited transcript is the latest journal arming "
                     "run's transcript",
                     f"transcript {transcript} does not correspond to "
                     f"the latest journal arming run", "FAIL")
    if not (REPO / transcript).exists():
        return Check("5. redteam",
                     "arming-scope red-team verdict PASS + transcript",
                     f"PASS recorded but transcript {transcript} not in "
                     f"gemini_logs/", "FAIL")
    text = (REPO / transcript).read_text(encoding="utf-8")
    file_verdict = parse_json_verdict(text)
    if file_verdict != "PASS":
        prose = prose_verdict(text)
        return Check("5. redteam",
                     "transcript's trailing JSON block parses to PASS",
                     f"transcript {transcript} parses as "
                     f"{file_verdict or ('prose ' + str(prose))}; a prose "
                     f"PASS never clears the bar", "FAIL")
    return Check("5. redteam",
                 "arming-scope red-team verdict PASS + transcript",
                 f"PASS, transcript {transcript} agrees", "PASS")


# ------------------------------------------------------------- check 6

def check_catalyst(thesis_id, section):
    """Check 6: trigger is a named, dated catalyst present in catalysts.md."""
    plan = load_bayes_plan(thesis_id)
    candidates = []  # (month, day, keyword, where)
    if plan and plan.get("catalyst"):
        cat = str(plan["catalyst"])
        # ISO dates too ('2026-11-25 CPI'): _first_date handles ISO
        # and 'Month D, YYYY'; a yearless 'Month D' falls back to
        # parse_month_day (catalysts.md bullets carry no year).
        d = _first_date(cat)
        md = (d.month, d.day) if d else parse_month_day(cat)
        low = cat.lower()
        for kw in EVENT_KEYWORDS:
            if re.search(rf"\b{re.escape(kw)}s?\b", low):
                if md:
                    candidates.append((md[0], md[1], kw,
                                       "bayes plan catalyst"))
    # Candidates come only from trigger/catalyst lines in the header
    # bullets (before the first dated journal line). Any line with a
    # keyword + date matches otherwise — fee-regime notes, settlement
    # asides, and model descriptions all false-positive.
    header = header_of(section)
    trigger_re = re.compile(
        r"catalyst|trigger|resolv|resolution|print|settle|expir|expected"
        r"|hard window|entry|invalidation", re.I)
    for line in header.splitlines():
        if not trigger_re.search(line):
            continue
        low = line.lower()
        # Pair a keyword with a date only when they sit near each
        # other in the line (<= 60 chars): a long line mentioning two
        # events must not pair one event's keyword with the other's
        # date ("Oct FOMC legs ... AK last Nov 18" is not FOMC 11/18).
        # The date regex keeps a trailing 'c' so parse_month_day can
        # reject strikes ('Dec 25c' is a price, not a date), and the
        # lookahead rejects times ('Dec 08:30'), rates ('Dec 4.25%')
        # and cent prices ('Dec 25¢') outright. ISO dates count too.
        dates = []
        for im in re.finditer(r"(20\d\d-\d\d-\d\d)", line):
            try:
                idate = date.fromisoformat(im.group(1))
            except ValueError:
                continue
            dates.append((im.start(), (idate.month, idate.day)))
        for m in re.finditer(
                r"\b(?:" + "|".join(
                    sorted(MONTH_NUM, key=len, reverse=True))
                + r")\.?\s+0?\d{1,2}(?:st|nd|rd|th)?c?(?!\d|:\d|\.\d|¢)"
                  r"(?:\s*,?\s*\d{4})?",
                line, re.I):
            md = parse_month_day(m.group(0))
            if md:
                dates.append((m.start(), (md[0], md[1])))
        for kw in EVENT_KEYWORDS:
            for km in re.finditer(rf"\b{re.escape(kw)}s?\b", low):
                for dpos, md in dates:
                    if md and abs(km.start() - dpos) <= 60:
                        candidates.append((md[0], md[1], kw,
                                           line.strip()[:80]))
    if not candidates:
        return Check("6. catalyst",
                     "named, dated catalyst in catalysts.md",
                     "no dated catalyst found in thesis text or bayes plan",
                     "FAIL")
    cat_text = _read_text(CATALYSTS).lower()
    # Match only on the curated top-level bullets ("- " at column 0):
    # the indented UPDATE log lines are multi-topic paragraphs, and a
    # line-level keyword+date match false-positives on them. The
    # keyword must sit within 60 chars of the date in the bullet.
    # (catalysts.md bullets carry no year, so the year is not matched.)
    # A 2-day calendar entry ('Sept 17-18') matches a thesis citing
    # either day; the range's start must be day-1 (a '15 - 8:30' time
    # is not a range ending on the 8th), and a day followed by ':30'
    # is a time, not a date.
    def _cat_match(month, day, kw):
        names = MONTH_NAMES[month]
        parts = [rf"0?{day}\b(?!:\d)"]
        if day >= 2:
            parts.append(rf"0?{day - 1}\s*-\s*0?{day}\b(?!:\d)")
        day_pat = (r"\b(?:" + "|".join(names) + r")\.?\s+(?:" +
                   "|".join(parts) + r")")
        for line in cat_text.splitlines():
            if not line.startswith("- "):
                continue
            if not re.search(rf"\b{re.escape(kw)}s?\b", line):
                continue
            for m in re.finditer(day_pat, line):
                span = line[max(0, m.start() - 60):m.end() + 60]
                if re.search(rf"\b{re.escape(kw)}s?\b", span):
                    return True
        return False

    # The bayes plan catalyst is AUTHORITATIVE when present: if it does
    # not match catalysts.md, the check fails on it — another line
    # mentioning a different valid catalyst must not rescue a wrong
    # plan catalyst, and a plan catalyst with no dated event keyword
    # at all fails rather than falling through to header lines. A plan
    # catalyst matching two keywords ('Dec 18 Fed FOMC') is tried on
    # each of them.
    plan_has_catalyst = bool(plan and plan.get("catalyst"))
    plan_candidates = [c for c in candidates if c[3] == "bayes plan catalyst"]
    if plan_has_catalyst and not plan_candidates:
        return Check("6. catalyst",
                     "named, dated catalyst in catalysts.md",
                     "bayes plan catalyst has no dated event keyword "
                     "(plan catalyst is authoritative; no other line "
                     "can rescue it)", "FAIL")
    pool = plan_candidates if plan_has_catalyst else candidates
    for month, day, kw, where in pool:
        if _cat_match(month, day, kw):
            return Check("6. catalyst",
                         "named, dated catalyst in catalysts.md",
                         f"{kw.upper()} {month:02d}/{day:02d} in "
                         f"catalysts.md (from: {where})", "PASS")
    m, d, kw, where = pool[0]
    return Check("6. catalyst",
                 "named, dated catalyst in catalysts.md",
                 f"{kw.upper()} {m:02d}/{d:02d} (from: {where}) not found "
                 f"in catalysts.md", "FAIL")


# ------------------------------------------------------------------ main

def run_gate(thesis_id, pre_redteam=False):
    """All six checks; a checker error fails its check closed (never a
    traceback, never a silent pass). The record load itself is inside
    the guard too: a malformed bayes-plan JSON must not traceback
    either (is_probationary swallows it by design; check 2 fails on
    a malformed plan file explicitly)."""
    try:
        section = thesis_section(thesis_id)
        probationary = is_probationary(section, thesis_id)
    except SystemExit:
        raise
    except Exception as e:  # noqa: BLE001 - fail closed, with the cause
        return [Check("0. gate", "thesis record loads without error",
                      f"checker error: {type(e).__name__}: {e}", "FAIL")]
    specs = [
        ("1. arming-bars", lambda: check_arming_bars(
            thesis_id, section, probationary)),
        ("2. bayes-math", lambda: check_bayes_math(
            thesis_id, section, probationary)),
        ("3. fee-math", lambda: check_fee_math(thesis_id, section)),
        ("4. cap-math", lambda: check_cap_math(
            thesis_id, section, probationary)),
        ("5. redteam", lambda: check_redteam(
            thesis_id, section, pre_redteam)),
        ("6. catalyst", lambda: check_catalyst(thesis_id, section)),
    ]
    results = []
    for name, fn in specs:
        try:
            results.append(fn())
        except Exception as e:  # noqa: BLE001 - fail closed, with the cause
            results.append(Check(name, "check runs without error",
                                 f"checker error: {type(e).__name__}: {e}",
                                 "FAIL"))
    return results


def selftest():
    """T-009 (settled, known-good) must PASS; T-018 (killed) must FAIL,
    with the expected per-check outcomes. Also asserts the exact-integer
    fee math, the PMUS S-069 coefficient boundaries, and the strict
    bars parser on synthetic text."""
    failures = []

    def expect(cond, msg):
        if not cond:
            failures.append(msg)

    # --- T-009: overall PASS; 1/2/5 N/A (legacy/full-path), 3/4/6 PASS.
    r009 = {c.name.split(".")[0]: c for c in run_gate("T-009")}
    expect(all(c.status != "FAIL" for c in r009.values()),
           f"T-009: unexpected FAIL: {[c.line() for c in r009.values() if c.status == 'FAIL']}")
    expect(r009["1"].status == "N/A", f"T-009 check 1: {r009['1'].line()}")
    expect(r009["2"].status == "N/A", f"T-009 check 2: {r009['2'].line()}")
    expect(r009["3"].status == "PASS", f"T-009 check 3: {r009['3'].line()}")
    expect(r009["4"].status == "PASS", f"T-009 check 4: {r009['4'].line()}")
    expect(r009["5"].status == "N/A", f"T-009 check 5: {r009['5'].line()}")
    expect(r009["6"].status == "PASS", f"T-009 check 6: {r009['6'].line()}")

    # --- T-018: overall FAIL; math checks pass, registry + red-team fail.
    r018 = {c.name.split(".")[0]: c for c in run_gate("T-018")}
    expect(any(c.status == "FAIL" for c in r018.values()),
           "T-018: expected FAIL, all checks passed")
    expect(r018["1"].status == "PASS", f"T-018 check 1: {r018['1'].line()}")
    expect(r018["2"].status == "PASS", f"T-018 check 2: {r018['2'].line()}")
    expect(r018["3"].status == "PASS", f"T-018 check 3: {r018['3'].line()}")
    expect(r018["4"].status == "FAIL", f"T-018 check 4: {r018['4'].line()}")
    expect("factors.json" in r018["4"].found,
           f"T-018 check 4 should cite factors.json: {r018['4'].line()}")
    expect(r018["5"].status == "FAIL", f"T-018 check 5: {r018['5'].line()}")
    expect(r018["6"].status == "PASS", f"T-018 check 6: {r018['6'].line()}")

    # --- Exact-integer Kalshi fees (float math.ceil overcharges here).
    expect(kalshi_fee_cents(4, 50) == 7,
           f"fee 4x50c should be 7c, got {kalshi_fee_cents(4, 50)}")
    expect(kalshi_fee_cents(8, 50) == 14,
           f"fee 8x50c should be 14c, got {kalshi_fee_cents(8, 50)}")
    expect(kalshi_fee_cents(16, 25) == 21,
           f"fee 16x25c should be 21c, got {kalshi_fee_cents(16, 25)}")
    expect(kalshi_fee_cents(165, 3) == 34,
           f"fee 165x3c should be 34c (per order), got "
           f"{kalshi_fee_cents(165, 3)}")
    expect(kalshi_fee_cents(1, 3) == 1, "fee 1x3c should be 1c")

    # --- PMUS S-069 coefficient boundaries.
    expect(pmus_fee_coefficient(date(2026, 11, 20)) == PMUS_GROSS_COEF,
           "PMUS coef Nov 20 should be gross 0.0695")
    expect(pmus_fee_coefficient(date(2026, 11, 21)) == PMUS_NET_COEF,
           "PMUS coef Nov 21 should be net 0.02085")
    expect(pmus_fee_coefficient(date(2026, 12, 31)) == PMUS_NET_COEF,
           "PMUS coef Dec 31 should be net 0.02085")
    expect(pmus_fee_coefficient(date(2027, 1, 1)) == PMUS_GROSS_COEF,
           "PMUS coef Jan 1 2027 should be gross 0.0695")
    expect(pmus_fee_cents(1, 50, date(2026, 11, 21)) == 1,
           "PMUS net fee at 50c should be 1c (ceil(0.02085*25))")
    expect(pmus_fee_cents(1, 50, date(2026, 11, 20)) == 2,
           "PMUS gross fee at 50c should be 2c (ceil(0.0695*25))")

    # --- Negative numbers must stay negative (sign-swallowing is a
    # fail-open: a -EV thesis must never parse as +EV).
    neg = """
- **Status:** DRAFT (probationary)
- **Mechanism:** M-06 anchoring.
- **Invalidation:** nowcast revises to close the gap.
- **Economics:** Net edge = 45.0 - 46.0 - 2.0 = -3.0c/contract.
- **Arming bars (§2):** paper trades: 14; net paper P&L: -$4.92 after fees;
  largest single trade: 21% of paper P&L; average edge: -3.2c after
  round-trip fees.
"""
    bars = parse_arming_bars(neg)
    expect(bars["paper_pnl"] == -4.92,
           f"negative paper P&L must parse as -4.92, got {bars['paper_pnl']}")
    expect(bars["avg_edge"] == -3.2,
           f"negative avg edge must parse as -3.2, got {bars['avg_edge']}")
    c = check_arming_bars("T-XXX", neg, probationary=True)
    expect(c.status == "FAIL" and "-3.0c" in c.found,
           f"net edge -3.0c should FAIL probationary check 1: {c.line()}")

    # --- Strict bars parser on synthetic full-path text (in-memory only).
    good = """
- **Status:** PAPER
- **Mechanism:** M-06 anchoring, trade form.
- **Invalidation:** nowcast revises to close the gap.
- **Arming bars (§2):** paper trades: 14; net paper P&L: +$4.92 after fees;
  largest single trade: 21% of paper P&L; average edge: +3.2c after
  round-trip fees.
"""
    bars = parse_arming_bars(good)
    expect(bars["paper_trades"] == 14, f"bars paper_trades: {bars}")
    expect(bars["paper_pnl"] == 4.92, f"bars paper_pnl: {bars}")
    expect(bars["concentration"] == 21.0, f"bars concentration: {bars}")
    expect(bars["avg_edge"] == 3.2, f"bars avg_edge: {bars}")
    expect(bars["mechanism"] and bars["invalidation"],
           f"bars mechanism/invalidation: {bars}")
    bad = good.replace("largest single trade: 21%",
                       "largest single trade (<40%): 55%")
    c = check_arming_bars("T-XXX", bad, probationary=False)
    expect(c.status == "FAIL" and "40%" in c.found,
           f"concentration 55% should FAIL bar 3: {c.line()}")
    c = check_arming_bars("T-XXX", good.replace(
        "paper trades: 14", "paper trades: 6"), probationary=False)
    expect(c.status == "FAIL" and "bar 1" in c.found,
           f"6 paper trades should FAIL bar 1: {c.line()}")

    # --- 'Nov 2026' is a year, not Nov 20; 'Sept' parses.
    expect(parse_month_day("hold to settlement (Nov 2026 midterms)") is None,
           "'Nov 2026' must not parse as Nov 20")
    expect(parse_month_day("Sept 18, 2026") == (9, 18, 2026),
           f"'Sept 18, 2026' should parse: {parse_month_day('Sept 18, 2026')}")
    expect(parse_month_day("December 10") == (12, 10, None),
           "'December 10' should parse")

    # --- PMUS legs vs cross-venue mentions.
    expect(has_pmus_legs("dir A = buy X on Kalshi @ yes_ask + buy not-X "
                         "on PMUS @ comp ask"),
           "buy on PMUS @ ask is a PMUS leg")
    expect(not has_pmus_legs("PMUS BBO reads in only; T-003 PMUS screen "
                             "every watch run"),
           "PMUS BBO/screen mentions are not PMUS legs")

    # --- 'may' as a modal verb is not the month of May.
    expect(parse_month_day("spread may 5c widen before Nov 13 CPI")
           == (11, 13, None),
           "'may 5c ... Nov 13' should parse as Nov 13, not May 5")
    expect(parse_month_day("May 5, 2026") == (5, 5, 2026),
           "'May 5, 2026' should parse")
    expect(parse_month_day("Dec 1st, 2026") == (12, 1, 2026),
           "'Dec 1st, 2026' should parse")

    # --- Fee helpers validate inputs instead of truncating: 0.29*100
    # is 28.999... in float but rounds to the correct 29c; a genuinely
    # non-integer price (50.5c) must raise.
    expect(kalshi_fee_cents(1, 0.29 * 100) == kalshi_fee_cents(1, 29),
           "0.29*100 should round to 29c, not truncate to 28c")
    try:
        kalshi_fee_cents(1, 50.5)
        expect(False, "a 50.5c price should raise, not round silently")
    except ValueError:
        pass
    try:
        fee_cents(1, 50, "polymarket_us", date(2026, 11, 21))
    except ValueError:
        expect(False, "venue alias 'polymarket_us' should normalise to "
               "pmus")
    try:
        fee_cents(1, 50, "unknown-venue")
        expect(False, "unknown venue should raise, not fall back to "
               "Kalshi")
    except ValueError:
        pass

    # --- 'net edge >= 2c' is the bar, not a stated edge; a gross P&L
    # is not the net P&L; a parenthesised threshold is not the actual.
    bar_only = """
- **Status:** DRAFT (probationary)
- **Mechanism:** M-06 anchoring.
- **Invalidation:** nowcast revises to close the gap.
- **Economics:** (b) net edge >= 2c/pair after EXACT taker fees.
"""
    c = check_arming_bars("T-XXX", bar_only, probationary=True)
    expect(c.status == "FAIL" and "net edge not stated" in c.found,
           f"'net edge >= 2c' must not parse as a stated edge: {c.line()}")
    gross = good.replace("net paper P&L: +$4.92 after fees",
                         "Paper P&L: $1.00 gross, -$2.00 net")
    bars = parse_arming_bars(gross)
    expect(bars["paper_pnl"] == -2.00,
           f"gross/net P&L must parse the net -2.00, got "
           f"{bars['paper_pnl']}")
    ok_conc = good.replace("largest single trade: 21%",
                           "largest single trade (<40%): 28%")
    bars = parse_arming_bars(ok_conc)
    expect(bars["concentration"] == 28.0,
           f"'(<40%): 28%' must parse 28, got {bars['concentration']}")

    # --- Round-3 fixes: strikes/times are not dates; Feb 30 / Nov 31
    # do not exist.
    expect(parse_month_day("Buy Dec 25c YES ahead of Dec 10 CPI")
           == (12, 10, None),
           "'Dec 25c ... Dec 10' should parse as Dec 10, not Dec 25")
    expect(parse_month_day("Dec 08:30 ET") is None,
           "'Dec 08:30' is a time, not a date")
    expect(parse_month_day("Feb 30, 2026") is None,
           "'Feb 30' is not a real day")
    expect(parse_month_day("Nov 31, 2026") is None,
           "'Nov 31' is not a real day")

    # --- _first_date takes the EARLIEST date in the text.
    expect(_first_date("Oct 15: for 2026-12-31 contract")
           == date(2026, 10, 15),
           "bullet date Oct 15 must beat the later ISO expiry Dec 31")
    expect(_first_date("2026-11-25 CPI") == date(2026, 11, 25),
           "ISO date in a plan catalyst must parse")

    # --- _count_int / _price_int reject bools and non-integers.
    expect(_count_int(9.999999999999998) == 10,
           "9.999... should round to 10, not truncate to 9")
    for bad_count in (1.5, True, 0, -3):
        try:
            _count_int(bad_count)
            expect(False, f"_count_int({bad_count!r}) should raise")
        except ValueError:
            pass
    try:
        _price_int(True)
        expect(False, "_price_int(True) should raise")
    except ValueError:
        pass

    # --- PMUS S-069 window is ET days, not UTC days; naive datetimes
    # raise instead of guessing.
    expect(pmus_fee_coefficient(
        datetime(2026, 11, 21, 1, 30, tzinfo=timezone.utc))
        == PMUS_GROSS_COEF,
        "2026-11-21T01:30Z is Nov 20 20:30 EST (pre-rebate, gross)")
    expect(pmus_fee_coefficient(
        datetime(2027, 1, 1, 1, 30, tzinfo=timezone.utc))
        == PMUS_NET_COEF,
        "2027-01-01T01:30Z is Dec 31 20:30 EST (in rebate, net)")
    try:
        pmus_fee_coefficient(datetime(2026, 11, 21, 1, 30))
        expect(False, "naive PMUS datetime should raise")
    except ValueError:
        pass

    # --- 'not probationary' / 'graduated from probationary' are not
    # probationary.
    expect(not is_probationary(
        "- **Status:** DRAFT (not probationary)", "T-XXX"),
        "'not probationary' must not route onto SS2b")
    expect(not is_probationary(
        "- **Status:** ARMED (graduated from probationary 2026-11-25)",
        "T-XXX"),
        "'graduated from probationary' must not route onto SS2b")

    # --- PMUS legs: venue-first and 'Polymarket US' count; a Kalshi
    # cross-check does not.
    expect(has_pmus_legs("- **Execution:** PMUS — buy YES at 45c"),
           "'PMUS — buy YES' is a PMUS leg")
    expect(has_pmus_legs("buy YES on Polymarket US @ 45c"),
           "'buy YES on Polymarket US @' is a PMUS leg")
    expect(not has_pmus_legs(
        "- **Entry trigger:** Buy Kalshi YES when PMUS BBO reads > 55c"),
        "'Buy Kalshi YES when PMUS BBO' is a Kalshi cross-check")

    # --- Stated net edge: a subtraction is its result; '>=' plus a
    # later '=' on the line is not a value.
    expect(_stated_net_edge("net edge = 5.0c - 7.5c") == -2.5,
           "'net edge = 5.0c - 7.5c' is -2.5c, not +5.0c")
    expect(_stated_net_edge(
        "net edge >= 2c (taker fee = 2c)") is None,
        "'net edge >= 2c (taker fee = 2c)' states no edge")
    expect(_stated_net_edge("net edge = 19.9 - 3 - 1 = 15.9c") == 15.9,
           "arithmetic net-edge form should return the stated result")

    # --- Round-5 (Carbon r4) regressions: sign handling, journal
    # bullets, PMUS legs, probationary negations, date determinism,
    # planned legs, timeline ordering, fee direction/venue, red-team
    # weekly skip, catalyst ISO dates.
    expect(_stated_net_edge("net edge = 5.0c - 3.0c - 4.0c") == -2.0,
           "'net edge = 5.0c - 3.0c - 4.0c' is -2.0c, not +2.0c")
    expect(_stated_net_edge("net edge = 10 - 1 - 2 - 3 = 4c") == 4.0,
           "4-term net-edge chain should compute")
    expect(_stated_net_edge("net edge = 5.0c \u2212 7.5c") == -2.5,
           "unicode-minus net edge must parse negative")
    gross_first = good.replace("net paper P&L: +$4.92 after fees",
                               "Paper P&L: gross +$5.00, net -$2.00")
    expect(parse_arming_bars(gross_first)["paper_pnl"] == -2.00,
           "'gross +$5.00, net -$2.00' must parse the net -2.00")
    spaced_range = good.replace("net paper P&L: +$4.92 after fees",
                                "Paper P&L: $2 \u2013 $4 net")
    expect(parse_arming_bars(spaced_range)["paper_pnl"] is None,
           "'$2 \u2013 $4' is a range, not a stated P&L")
    uni_minus = good.replace("net paper P&L: +$4.92 after fees",
                             "Paper P&L: \u2212$2.00 net")
    expect(parse_arming_bars(uni_minus)["paper_pnl"] == -2.00,
           "unicode-minus P&L must parse -2.00")
    expect(parse_arming_bars(
        "- **Concentration** (<40%): 55%")["concentration"] == 55.0,
        "'- **Concentration** (<40%): 55%' must parse 55")
    expect(parse_arming_bars(
        "- **Paper P&L** (>$1): -$2.00")["paper_pnl"] == -2.00,
        "'- **Paper P&L** (>$1): -$2.00' must parse -2.00")
    expect(_is_journal_bullet("- **Note:** 2026-11-21 foo"),
           "'- **Note:** 2026-..' is a journal bullet")
    expect(not _is_journal_bullet("- Note: 2026-2027 cycle"),
           "'- Note: 2026-2027 cycle' is not a journal bullet")
    expect(has_pmus_legs("Buy Kalshi YES at 45c and sell PMUS YES at 52c"),
           "'sell PMUS YES' after a Kalshi leg is a PMUS leg")
    expect(not has_pmus_legs(
        "When PMUS BBO reads > 55c, buy Kalshi YES @ 50c"),
        "'buy Kalshi YES when PMUS BBO reads' is a Kalshi cross-check")
    expect(not has_pmus_legs("BUY YES KXFOO @ 40c; PMUS screen says sell"),
           "'PMUS screen says sell' is not a PMUS leg")
    expect(_first_date("Dec 10 FOMC") is None,
           "a yearless date with no year context is not a date")
    expect(_first_date("Dec 10 FOMC (2026-11-20 note)")
           == date(2026, 12, 10),
           "a yearless date takes its year from the text, not the clock")
    expect(_first_date("Dec 4.5% FOMC") is None,
           "'Dec 4.5%' is a rate, not a date")
    expect(_first_date("Dec 25\u00a2 FOMC") is None,
           "'Dec 25\u00a2' is a price, not a date")
    # --- Round-5 (Carbon r5) regressions: bold bar labels, net-edge
    # chains with words/units, signal-day guards, P&L 'net' label,
    # PMUS bare side+price / polymarket_us / clause-bound '@',
    # LIVE-ARMED status, sub-cent ceil claims.
    expect(parse_arming_bars(
        "- **Paper trades:** 15")["paper_trades"] == 15.0,
        "'- **Paper trades:** 15' must parse 15")
    expect(parse_arming_bars(
        "- **Signal days:** 24")["signal_days"] == 24.0,
        "'- **Signal days:** 24' must parse 24")
    expect(parse_arming_bars(
        "- **Average edge:** +3.5c")["avg_edge"] == 3.5,
        "'- **Average edge:** +3.5c' must parse 3.5")
    expect(parse_arming_bars(
        "- Signal data: 2026-11-01 to 2026-11-05 (4 days)"
        )["signal_days"] is None,
        "'Signal data: 2026-11-01...' must not parse 2026 as days")
    expect(parse_arming_bars(
        "- Signal data: 24 hours")["signal_days"] is None,
        "'Signal data: 24 hours' must not parse as 24 days")
    expect(parse_arming_bars(
        "- **Paper P&L:** -$2.00 (12 trades, +$0.50 net last week)"
        )["paper_pnl"] == -2.00,
        "'-$2.00 (12 trades, +$0.50 net last week)' must parse -2.00")
    expect(_stated_net_edge("Net edge = 5.0c gross - 7.5c fee = -2.5c")
           == -2.5,
           "'net edge = 5.0c gross - 7.5c fee' is -2.5c, not +5.0c")
    expect(_stated_net_edge("Net edge: 5c/pair - 7c/pair = -2c/pair")
           == -2.0,
           "'net edge: 5c/pair - 7c/pair' is -2.0c, not +5.0c")
    expect(_stated_net_edge(
        "- **Net edge:** -2.5c (below net edge = 2.0c bar)") == -2.5,
        "bold '- **Net edge:** -2.5c' must not fall through to the "
        "2.0c bar")
    expect(_stated_net_edge("net edge: 5.0c \u2014 10 contracts") == 5.0,
           "'net edge: 5.0c \u2014 10 contracts' is 5.0c, not -5.0c")
    expect(has_pmus_legs("Buy Kalshi YES at 45c and PMUS NO at 50c"),
           "'PMUS NO at 50c' after a Kalshi leg is a PMUS leg")
    expect(has_pmus_legs("Leg 2 (PMUS): 10x NO at 50c"),
           "'Leg 2 (PMUS): 10x NO at 50c' is a PMUS leg")
    expect(has_pmus_legs("polymarket_us: buy YES at 45c"),
           "'polymarket_us: buy YES' is a PMUS leg")
    expect(not has_pmus_legs("vs PMUS, buy Kalshi @ 50c"),
           "'vs PMUS, buy Kalshi @ 50c' is a Kalshi leg, not PMUS")
    expect(not is_probationary(
        "## T-018\n- **Status:** LIVE-ARMED (2026-11-25)\n", "T-018"),
        "'LIVE-ARMED' with a leftover plan file is not probationary")
    expect(_ceil_claim_cents("0.02085", 100, "0.025", "0.975") == 6,
           "sub-cent PMUS ceil claim (2.5c x100) must price 6c, not "
           "the 5c from rounding to 2c")
    expect(_ceil_claim_cents("0.07", 4, "0.50", "0.50") == 7
           and kalshi_fee_cents(4, 50) == 7,
           "exact-integer ceil claim must agree with the helper (7c)")
    # --- Fix-delta round 2 (Carbon r5-fix review): unary en/em-dash
    # after a label is a minus (fail-open before: 'Net edge: –2.5c'
    # parsed as +2.5c), while a spaced dash after an operand stays
    # punctuation; hyphenated words are not chain terms.
    expect(_stated_net_edge("Net edge: \u20132.5c") == -2.5,
           "'Net edge: \u20132.5c' is -2.5c, not +2.5c")
    expect(_stated_net_edge("Net edge: \u20142.5c") == -2.5,
           "'Net edge: \u20142.5c' is -2.5c, not +2.5c")
    expect(_norm_text("net \u20132.5c") == "net -2.5c",
           "'net \u20132.5c' normalises to a minus")
    expect(_norm_text("5.0c \u2014 10 contracts")
           == "5.0c \u2014 10 contracts",
           "'5.0c \u2014 10 contracts' keeps its dash (not a minus)")
    expect(_stated_net_edge("Net edge: 5.0c (T-2 settlement)") == 5.0,
           "'(T-2 settlement)' is a hyphen, not a -2c term")
    expect(_stated_net_edge("Net edge: 5.0c (sub-1c slip)") == 5.0,
           "'(sub-1c slip)' is a hyphen, not a -1c term")
    expect(_stated_net_edge("Net edge: 5.0c - (7.5c fee)") == -2.5,
           "'5.0c - (7.5c fee)' subtracts the parenthesised term")
    expect(_stated_net_edge("Net edge: 5.0c\u22127.5c") == -2.5,
           "unspaced unicode minus is still a subtraction")
    expect(parse_arming_bars(
        "- Average edge: \u20133.5c")["avg_edge"] == -3.5,
        "'Average edge: \u20133.5c' parses -3.5")
    # --- Fix-delta round 3 (Carbon r5-fix2 review): a sign before
    # '(' distributes over the group; a spaced dash before a count
    # stays punctuation; an en-dash subtraction inside an equation
    # is a minus; a bare range states no single edge.
    expect(_stated_net_edge("Net edge: 5.0c - (2.0c + 1.5c fees)")
           == 1.5,
           "'5.0c - (2.0c + 1.5c fees)' distributes to 1.5c")
    expect(_stated_net_edge("Net edge: 5.0c - ((2.0c + 1.0c) fees)")
           == 2.0,
           "nested parens distribute too")
    expect(_stated_net_edge(
        "Net edge: 5.0c (gross) \u2013 10 contracts") == 5.0,
        "'(gross) \u2013 10 contracts' is an aside, not -10c")
    expect(_stated_net_edge("Net edge: 5.0c net \u2014 2x cap") == 5.0,
           "'net \u2014 2x cap' is an aside, not -2c")
    expect(_stated_net_edge("Net edge: 5.0c \u2013 7.5c = -2.5c")
           == -2.5,
           "an en-dash subtraction inside an equation is a minus")
    expect(_stated_net_edge("net edge: 2c \u2013 4c") is None,
           "a bare range '2c \u2013 4c' states no single edge")
    expect(_stated_net_edge("Net edge: 5.0c (2d-1 settlement)") == 5.0,
           "'2d-1' is an identifier, not a subtraction")
    expect(_norm_text("Jan \u2014 Feb 11") == "Jan \u2014 Feb 11",
           "'Jan \u2014 Feb 11' keeps its dash")
    # --- Fix-delta round 4 (Carbon r5-fix3 review): the chain is a
    # hand scanner now — leading groups, double signs, '$' figures,
    # unitless ranges.
    expect(_stated_net_edge("Net edge: -(2.5c + 1.0c)") == -3.5,
           "a leading negated group distributes: -(2.5 + 1.0) = -3.5")
    expect(_stated_net_edge(
        "Net edge: 5.0c - (-(2.0c - 1.0c) + 1.5c)") == 4.5,
        "a negated group inside a group distributes")
    expect(_stated_net_edge("Net edge: 5.0c - -(2.5c + 1.0c)") == 8.5,
           "a double minus before a group flips it")
    expect(_stated_net_edge("Net edge: 5c gross-7.5c fee") == -2.5,
           "'gross-7.5c' is a spaceless subtraction")
    expect(_stated_net_edge("Net edge: 5.0c\u20137.5c = -2.5c") == -2.5,
           "an unspaced en-dash inside an equation is a minus")
    expect(_stated_net_edge("Net edge: $0.05 - $0.08") == -3.0,
           "dollar edges convert to cents")
    expect(_stated_net_edge("net edge: 2c \u2013 4") is None,
           "a range with the unit on the first bound only is a range")
    expect(_stated_net_edge("Net edge: -4 \u2013 -2") is None,
           "a negative range states no single edge")
    # --- Fix-delta round 5 (Carbon r5-fix4 review): the hyphen skip
    # must not eat a later real term; a subtracted unparseable group
    # fails closed; a leading sign survives an annotation group.
    expect(_stated_net_edge("Net edge: 5.0c pre-fee - 2.0c") == 3.0,
           "'pre-fee - 2.0c' keeps the later subtraction")
    expect(_stated_net_edge("Net edge: 5.0c pre-tax - 7.5c") == -2.5,
           "'pre-tax - 7.5c' keeps the later subtraction")
    expect(_stated_net_edge("Net edge: 5.0c - (TBD)") is None,
           "'5.0c - (TBD)' is an unknown subtraction, not 5.0c")
    expect(_stated_net_edge("Net edge: -(gross) 5.0c") == -5.0,
           "a leading minus survives an annotation group")
    expect(_stated_net_edge("Net edge: e.g. 5.0c - 2.0c") == 3.0,
           "'e.g.' does not abort the parse")
    expect(_stated_net_edge("Net edge: 5.0 - 2.5 ($100 notional)")
           == 2.5,
           "a '$' in a trailing annotation does not convert to cents")
    # --- Fix-delta round 6 (Carbon r5-fix5 review): dollar conversion
    # tracks parsed '$' terms; unclosed groups fail closed; a leading
    # sign applies to the first term only after an annotation group.
    expect(_stated_net_edge("Net edge: ($0.05 - $0.02)") == 3.0,
           "a fully parenthesised dollar edge converts")
    expect(_stated_net_edge("Net edge: 5.0c - (2.0c + 1.0c") is None,
           "an unclosed group fails closed")
    expect(_stated_net_edge("Net edge: -(fee) 2.0c + 5.0c") == 3.0,
           "a leading minus applies to the first term only")
    expect(_stated_net_edge("Net edge: -(fee) -2.5c") == 2.5,
           "a leading minus plus a signed first term flips once")
    # Prior-justification helper: named by id or by a capitalised
    # qualifier; bare adjectives and sentence-start capitals do not
    # name anything; every generic-word match is examined.
    expect(_prior_justified(
        "Empirical Bayes from T-009 (excluding unrelated FOMC rows)"),
        "'Empirical Bayes from T-009' is justified (id)")
    expect(_prior_justified("empirical bayes from the CPI family"),
           "'CPI family' is justified")
    expect(_prior_justified(
        "our market uses empirical Bayes from CPI family"),
        "a later named family counts even if the first word does not")
    expect(not _prior_justified("Related market. empirical bayes"),
           "a sentence-start 'Related market' does not name anything")
    expect(not _prior_justified("empirical bayes, similar market"),
           "'similar market' does not name anything")
    expect(not _prior_justified("empirical bayes without source"),
           "'without source' does not name anything")
    expect(not _prior_justified("no empirical Bayes from T-009"),
           "a negated justification does not count")
    expect(not _prior_justified("empirical bayes"),
           "a bare 'empirical bayes' does not name anything")
    # --- Fix-delta round 11 (Carbon r5-fix10 review, BLOCKER verdict):
    # a cent unit is hyphen-bounded; a negated parenthetical is
    # stripped before the name check; a comma-part whose subject is
    # predicate-negated cannot supply a name; 'etc.' ends a clause
    # only before the trigger phrase.
    expect(_stated_net_edge("Net edge: $0.05 C-tier") == 5.0,
           "a dollar figure before a hyphenated c-word parses")
    expect(_prior_justified(
        "CPI family is unrelated, using empirical Bayes") is False,
        "a predicate-negated subject does not name the prior")
    expect(_prior_justified(
        "Empirical Bayes (excluding unrelated FOMC rows) from T-009"),
        "a name after a negated parenthetical still counts")
    expect(_prior_justified(
        "Empirical Bayes from non-farm payrolls family T-009"),
        "'non-farm' is a name, not a negation")
    expect(_prior_justified(
        "Empirical Bayes from rates, FX, etc. Kalshi market"),
        "'etc.' before a proper noun does not split the clause")
    expect(_prior_justified(
        "CPI family with no unrelated rows, empirical bayes"),
        "a negation scoping over rows does not un-name the family")
    # --- Fix-delta round 10 (Carbon r5-fix9 review, MINOR verdict):
    # a cent unit is word-bounded ('$5 cost' parses as $5); the
    # sentence-end pattern is shared and case-insensitive; a name
    # counts only before the first negation in its comma-part; an
    # acronym ('CPI') is a name even at a sentence start.
    expect(_stated_net_edge("Net edge: $0.05 cost-adjusted") == 5.0,
           "a dollar figure before a c-word parses")
    expect(_stated_net_edge("Net edge: $5 cents") is None,
           "a dollar figure with a spelled-out cent unit fails")
    expect(_prior_justified(
        "No related market in CPI family, using empirical Bayes")
        is False,
        "a name after 'No' in its comma-part does not justify")
    expect(_prior_justified(
        "Empirical Bayes from T-009 (excluding unrelated FOMC rows)"),
        "a name before a parenthetical negation still counts")
    expect(_prior_justified(
        "No history etc. Empirical Bayes from T-009"),
        "a sentence ending in 'etc.' still ends the clause")
    expect(_prior_justified("Empirical Bayes (Cf. CPI family)"),
           "a capitalised abbreviation is still an abbreviation")
    expect(_prior_justified("CPI family, empirical bayes"),
           "an acronym names the justification at a sentence start")
    # --- Fix-delta round 9 (Carbon r5-fix8 review, BLOCKER verdict):
    # a '$' figure carrying a cent unit fails closed; the prior
    # note is split into abbreviation-aware clauses once.
    expect(_stated_net_edge("Net edge: $5c") is None,
           "a dollar figure with a cent unit fails closed")
    expect(_stated_net_edge("Net edge: 5.0 - $5c") is None,
           "a later dollar-plus-cent term fails closed")
    expect(_prior_justified("Empirical Bayes (cf. CPI family)"),
           "an abbreviation dot is not a sentence start")
    expect(_prior_justified("no history. empirical bayes from T-009"),
           "a lowercase sentence start still ends the clause")
    expect(_prior_justified("Empirical Bayes from e.g. T-009"),
           "an abbreviation dot does not split the clause")
    # --- Fix-delta round 8 (Carbon r5-fix7 review, MINOR verdict):
    # dollars convert at their own term, not as a total; the name
    # must sit in the same clause as the trigger; an abbreviation
    # dot does not end a clause.
    expect(_stated_net_edge("Net edge: 5.0 - $0.03") == 2.0,
           "a mixed bare+dollar edge converts the dollar term")
    expect(_stated_net_edge("Net edge: 5.0c - $0.03") == 2.0,
           "a cent-minus-dollar edge converts the dollar term")
    expect(_stated_net_edge("Net edge: 5.0 - ($0.02 + $0.01)") == 2.0,
           "a dollar group converts per term")
    expect(not _prior_justified(
        "No related market in CPI family; using empirical Bayes"),
        "a name in another clause does not justify the trigger")
    expect(not _prior_justified(
        "no empirical e.g. empirical bayes from T-009"),
        "an abbreviation dot does not reset the negation window")
    expect(not _prior_justified(
        "not a valid vs. related market T-009"),
        "'vs.' does not reset the negation window")
    expect(_prior_justified(
        "No prior history. Empirical Bayes from T-009"),
        "a negation in an earlier sentence does not retract")
    # --- Fix-delta round 7 (Carbon r5-fix6 review, MINOR verdict):
    # negation is per-clause and per-match; 'I' is not a name.
    # (The round-7 mixed-units assertion moved to round 8: a
    # dollar term now converts at its own term, '5.0 - $0.03'
    # is 2.0, not 4.97.)
    expect(_prior_justified(
        "No related market; using empirical Bayes from CPI family"),
        "a negated first match does not hide a valid second clause")
    expect(_prior_justified(
        "No prior history. Empirical Bayes from T-009"),
        "a negation in an earlier sentence does not retract")
    expect(not _prior_justified(
        "empirical bayes from what I call a market"),
        "the pronoun 'I' is not a name")
    # Probationary negations with a leftover plan file (T-018's plan
    # exists): a graduated status takes the full path.
    grad = ("## T-018\n- **Status:** Graduated from probationary "
            "(armed 2026-11-25)\n")
    expect(not is_probationary(grad, "T-018"),
           "'Graduated from probationary' is not probationary")
    expect(not is_probationary(
        "## T-018\n- **Status:** PAPER (not probationary)\n", "T-018"),
        "'PAPER (not probationary)' is not probationary")
    # S-069 window mention is not the trade date.
    s069 = ("## T-XXX\n- **Status:** DRAFT\n"
            "- **Note:** 2026-11-20 fee regime note.\n"
            "- **Entry trigger:** S-069 window Nov 21\u2013Dec 31, 2026; "
            "buy on Dec 10 CPI print.\n")
    expect(_thesis_trade_date(s069, None) == date(2026, 12, 10),
           f"S-069 window must not be the trade date: "
           f"{_thesis_trade_date(s069, None)}")
    # Planned legs: greedy tickers, no clause bridging, Nx honoured,
    # unnamed restatement deduped.
    legs_head = ("## T-XXX\n- **Status:** DRAFT\n"
                 "- **Size:** \u226410 contracts per leg, \u22642 legs\n"
                 "- **Entry trigger:** BUY YES KXBTC-26APR17-T85000 @ 40c; "
                 "BUY YES KXETH-26APR17-T3000 @ 40c\n")
    legs, _ml = _parse_planned_positions(legs_head)
    expect(legs is not None and len(legs) == 2
           and {l["name"] for l in legs}
           == {"KXBTC-26APR17-T85000", "KXETH-26APR17-T3000"},
           f"two same-price legs on different tickers: {legs}")
    stop_head = ("## T-XXX\n- **Status:** DRAFT\n"
                 "- **Size:** \u226410 contracts per leg\n"
                 "- **Entry trigger:** SELL YES KXFOO (resting near 40c); "
                 "stop-loss @ 85c\n")
    legs, _ml = _parse_planned_positions(stop_head)
    expect(not legs, f"stop-loss @ 85c must not be a leg: {legs}")
    restate_head = ("## T-XXX\n- **Status:** DRAFT\n"
                    "- **Size:** \u226410 contracts per leg\n"
                    "- **Entry trigger:** BUY YES KXFOO @ 40c "
                    "(BUY YES at the 40c ask)\n")
    legs, _ml = _parse_planned_positions(restate_head)
    expect(legs is not None and len(legs) == 1,
           f"named + unnamed restatement is one leg: {legs}")
    qty_head = ("## T-XXX\n- **Status:** DRAFT\n"
                "- **Size:** \u226410 contracts per leg\n"
                "- **Entry trigger:** BUY 20x YES KXFOO @ 40c\n")
    legs, _ml = _parse_planned_positions(qty_head)
    expect(legs is not None and legs[0]["contracts"] == 20,
           f"explicit 20x must measure 20, not max_contracts: {legs}")
    # Timeline ordering: date-only close sorts after same-day orders;
    # same-instant order before close.
    expect(_ts_key("2026-04-10", "close_pnl")
           > _ts_key("2026-04-10T14:30:00Z", "order"),
           "date-only close must sort after same-day timed orders")
    expect(_ts_key("2026-04-10T14:30:00Z", "order")
           < _ts_key("2026-04-10T14:30:00Z", "close_pnl"),
           "same-instant order must sort before close")
    # Fee direction: 'BUY NO (short YES)' is a BUY — a 1c stated fee
    # at a 50c entry understates the true 2c fee and must FAIL.
    buy_short = ("## T-XXX\n- **Status:** DRAFT\n"
                 "- **Economics:** BUY NO (short YES) at 50c, "
                 "net edge = 5.0c - 50.0c - 1.0c = -46.0c\n")
    c = check_fee_math("T-XXX", buy_short)
    expect(c.status == "FAIL" and "understates" in c.expected,
           f"'BUY NO (short YES)' fee must be judged at the 50c entry: "
           f"{c.line()}")
    # PMUS coefficient: (S-069) form collected, typo caught,
    # correlation ignored.
    pmus_ok = ("## T-XXX\n- **Status:** DRAFT\n"
               "- **Entry trigger:** buy YES on PMUS @ 45c\n"
               "- **Note:** PMUS fee coefficient (S-069): 0.02085\n")
    c = check_fee_math("T-XXX", pmus_ok)
    expect(c.status == "FAIL"
           and "coefficient verified but no fee" in c.found,
           f"PMUS (S-069) coefficient must be collected: {c.line()}")
    pmus_typo = pmus_ok.replace("0.02085", "2.085")
    c = check_fee_math("T-XXX", pmus_typo)
    expect(c.status == "FAIL" and "2.085" in c.found,
           f"'coefficient 2.085' typo must fail: {c.line()}")
    pmus_corr = ("## T-XXX\n- **Status:** DRAFT\n"
                 "- **Entry trigger:** buy YES on PMUS @ 45c\n"
                 "- **Note:** correlation coefficient 0.85\n")
    c = check_fee_math("T-XXX", pmus_corr)
    expect(c.status == "FAIL" and "no coefficient claimed" in c.found,
           f"'correlation coefficient' is not a fee coefficient: {c.line()}")
    # Per-claim venue: cross-venue bullet prices each row at its own
    # venue; a (PMUS)-labelled sizing bullet resolves PMUS.
    xv = ("Buy PMUS YES (ask 50c -> 5 contracts); "
          "buy Kalshi NO (ask 50c -> 5 contracts)")
    expect(_claim_venue(xv, xv.index("ask 50c"), xv) == "pmus",
           "first row of a cross-venue table is PMUS")
    expect(_claim_venue(xv, xv.rindex("ask 50c"), xv) == "kalshi",
           "second row of a cross-venue table is Kalshi")
    pmus_size = "- **Sizing (PMUS):** ask 50c -> 5 contracts"
    expect(_claim_venue(pmus_size, pmus_size.index("ask 50c"),
                        pmus_size) == "pmus",
           "'- **Sizing (PMUS):**' row is PMUS")
    # Red-team weekly skip: weekly SERIES are real verdicts; weekly
    # REVIEWS are skipped.
    expect(_recorded_redteam_verdicts(
        "- **2026-11-19:** Weekly jobless claims red-team -> "
        "VERDICT: KILL") == [("KILL", None)],
        "weekly jobless claims KILL must be recorded")
    expect(_recorded_redteam_verdicts(
        "- **Red-team (weekly EIA):** VERDICT: PASS") == [("PASS", None)],
        "weekly EIA PASS must be recorded")
    expect(_recorded_redteam_verdicts(
        "- **2026-11-19:** weekly red-team -> VERDICT: KILL") == [],
        "a genuine weekly red-team review is skipped")
    # Catalyst: ISO dates count; times/rates do not.
    iso_sec = ("## T-XXX\n- **Status:** DRAFT\n"
               "- **Entry trigger:** CPI print 2026-11-25\n")
    c = check_catalyst("T-XXX", iso_sec)
    expect(c.status == "FAIL" and "not found in catalysts.md" in c.found,
           f"ISO catalyst date must be extracted: {c.line()}")
    time_sec = ("## T-XXX\n- **Status:** DRAFT\n"
                "- **Entry trigger:** CPI Dec 08:30 ET\n")
    c = check_catalyst("T-XXX", time_sec)
    expect(c.status == "FAIL" and "no dated catalyst" in c.found,
           f"'Dec 08:30' is a time, not a catalyst date: {c.line()}")
    rate_sec = ("## T-XXX\n- **Status:** DRAFT\n"
                "- **Entry trigger:** FOMC Dec 4.25%\n")
    c = check_catalyst("T-XXX", rate_sec)
    expect(c.status == "FAIL" and "no dated catalyst" in c.found,
           f"'Dec 4.25%' is a rate, not a catalyst date: {c.line()}")

    # --- P&L / concentration are read from the bullet that labels
    # them, not from prose elsewhere in the header.
    paren_gross = good.replace(
        "net paper P&L: +$4.92 after fees",
        "Paper P&L: $1.00 (gross), -$2.00 (net)")
    bars = parse_arming_bars(paren_gross)
    expect(bars["paper_pnl"] == -2.00,
           f"'(gross), (net)' P&L must parse -2.00, got {bars['paper_pnl']}")
    inv_only = """
- **Status:** PAPER
- **Mechanism:** M-06 anchoring.
- **Invalidation:** halt if largest trade loss > cap: 5%
"""
    bars = parse_arming_bars(inv_only)
    expect(bars["concentration"] is None,
           f"Invalidation prose must not supply concentration, got "
           f"{bars['concentration']}")
    range_pnl = good.replace("net paper P&L: +$4.92 after fees",
                             "Paper P&L: $2–$4 net")
    bars = parse_arming_bars(range_pnl)
    expect(bars["paper_pnl"] is None,
           f"a '$2–$4' range is not a stated P&L, got {bars['paper_pnl']}")

    # --- Cited transcript must be the latest journal run's transcript.
    expect(_transcript_matches_journal(
        "gemini_logs/2026-11-18_195508_redteam-T-018.md",
        {"ts": "2026-11-18T19:55:08Z"}),
        "same-second transcript/journal timestamps must match")
    expect(not _transcript_matches_journal(
        "gemini_logs/2026-11-18_195508_redteam-T-018.md",
        {"ts": "2026-11-19T02:35:44Z"}),
        "an older transcript must not stand in for a later journal run")
    expect(not _transcript_matches_journal(
        "gemini_logs/redteam-T-018.md", {"ts": "2026-11-18T19:55:08Z"}),
        "a transcript without a timestamp cannot be tied to a run")
    expect(not _transcript_matches_journal(
        "gemini_logs/2026-11-18_195508_redteam-T-018.md",
        {"ts": "2026-11-18T19:55:08"}),
        "a naive journal timestamp cannot prove the run (fail closed)")

    # --- Frozen legacy set: pre-revamp armed/closed theses report N/A
    # (retrospective only) on checks 1/3/5; T-012's timeline risk still
    # verifies (bucket + max per-position PASS), and T-010/T-011 stay
    # overall FAIL (no factors.json entry, no dated catalyst).
    for tid in ("T-001", "T-002", "T-005", "T-007", "T-008", "T-009",
                "T-010", "T-011", "T-012", "T-016"):
        expect(tid in LEGACY_THESIS_IDS,
               f"{tid} should be in the frozen legacy set")
    expect("T-014" not in LEGACY_THESIS_IDS,
           "T-014 (DRAFT, no fills) must not be legacy")
    expect("T-018" not in LEGACY_THESIS_IDS,
           "T-018 (KILLED, never armed) must not be legacy")
    r012 = {c.name.split(".")[0]: c for c in run_gate("T-012")}
    expect(r012["1"].status == "N/A", f"T-012 check 1: {r012['1'].line()}")
    expect(r012["3"].status == "PASS", f"T-012 check 3: {r012['3'].line()}")
    expect(r012["4"].status == "PASS", f"T-012 check 4: {r012['4'].line()}")
    expect(r012["5"].status == "FAIL", f"T-012 check 5: {r012['5'].line()}")
    r010 = {c.name.split(".")[0]: c for c in run_gate("T-010")}
    expect(r010["1"].status == "N/A", f"T-010 check 1: {r010['1'].line()}")
    expect(r010["4"].status == "FAIL", f"T-010 check 4: {r010['4'].line()}")

    if failures:
        print("SELFTEST FAILED:")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("SELFTEST OK: T-009 PASS (1/2/5 N/A legacy, 3/4/6 PASS), "
          "T-018 FAIL (4 factors.json, 5 red-team EXIT); exact-integer "
          "fees, PMUS S-069 boundaries, sign handling + strict bars "
          "parser verified")
    return 0


def main():
    ap = argparse.ArgumentParser(
        description=(__doc__ or "gate_check.py").partition("\n")[0])
    ap.add_argument("--thesis", help="thesis id, e.g. T-019")
    ap.add_argument("--selftest", action="store_true",
                    help="run the T-009/T-018 selftest")
    ap.add_argument("--pre-redteam", action="store_true",
                    help="mechanical math only; check 5 reports N/A "
                         "(no red-team verdict exists yet)")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    if not args.thesis:
        ap.error("--thesis or --selftest is required")
    try:
        results = run_gate(args.thesis, pre_redteam=args.pre_redteam)
    except SystemExit as e:
        print(f"ERROR: {e}")
        return 2
    except Exception as e:  # noqa: BLE001 - never traceback on the CLI
        print(f"ERROR: {type(e).__name__}: {e}")
        return 2
    for c in results:
        print(c.line())
    failed = [c for c in results if c.status not in ("PASS", "N/A")]
    ok = bool(results) and not failed
    # A PASS built only on N/A checks is retrospective (a legacy
    # thesis's evidence predates the bars-as-numbers discipline), not
    # a live arming pass — say so. And an empty result list is an
    # error, not a 'FAIL (0 check(s) failed)'.
    if not results:
        print("OVERALL: FAIL (no checks ran)")
        return 1
    qualifier = ""
    if ok and all(c.status == "N/A" for c in results):
        qualifier = " (RETROSPECTIVE: all checks N/A, legacy record)"
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}"
          f"{' (PRE-REDTEAM)' if args.pre_redteam else ''}{qualifier} "
          f"({len(failed)} check(s) failed)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

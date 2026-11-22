# Code review — gate-check-codereview-r5-part1 (2026-11-22)

- model: gemini-4-carbon
- thinking: medium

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
diff --git a/scanner/gate_check.py b/scanner/gate_check.py
new file mode 100644
index 0000000..8151114
--- /dev/null
+++ b/scanner/gate_check.py
@@ -0,0 +1,1185 @@
+#!/usr/bin/env python3
+"""gate_check.py — mechanical gate check (revamp item 12a, methodology.md SS2).
+
+A deterministic checker that verifies a thesis draft mechanically BEFORE it
+reaches Gemini red-team — and, once a red-team PASS is on file, before
+arming. A thesis failing this gate goes back for revision without spending
+a red-team run (or an arming decision). It enforces the bars; it never
+relaxes them. Exit 0 = PASS, 1 = FAIL, 2 = usage error.
+
+Usage:
+  gate_check.py --thesis T-019              full gate (all six checks)
+  gate_check.py --thesis T-019 --pre-redteam
+      mechanical math only (checks 1-4 + 6); check 5 reports N/A
+      ("not yet run") because no red-team verdict can exist yet.
+      This is the mode the revamp means by "before Gemini sees it".
+  gate_check.py --selftest                  T-009 must PASS, T-018 must FAIL
+
+What it checks (one line of output per check):
+  1. arming-bars  SS2 six graduation bars stated with numbers in theses.md
+                   (full path), or the SS2b replacement for probationary
+                   theses (mechanism + invalidation + +EV; bars 1-3 replaced
+                   by the bayes bar, bar 5 deferred to check 5).
+  2. bayes-math   SS2b inputs present (prior, observations, catalyst) and the
+                   posterior / MC / factor / size math RECOMPUTED via
+                   bayes_arm.py and compared to the thesis's claimed numbers.
+                   Full-path theses: N/A.
+  3. fee-math     Kalshi taker fee recomputed from the thesis's stated fee
+                   claims and from its order rows in live_trades.jsonl;
+                   net edge recomputed. PMUS legs: the taker coefficient
+                   checked against the S-069 rebate window (net 0.02085
+                   Nov 21-Dec 31 2026, gross 0.0695 outside).
+  4. cap-math     factors.json entry exists (the live harness FAILS CLOSED
+                   without one); portfolio read from the bayes plan and
+                   cross-checked against the NEWEST dated cap statement in
+                   OTHER thesis sections (never the candidate's own
+                   unverified figure; 10% tolerance — equity moves; a
+                   statement >30 days older than the latest trade is
+                   stale); caps recomputed in integer cents via
+                   sizing.cap_cents; per-position max loss and
+                   factor-bucket max checked for the candidate's planned
+                   positions plus currently-open lots rebuilt from
+                   live_trades.jsonl (order + close_pnl). A corrupt line
+                   in the trade journal fails the check: a skipped row
+                   would hide open risk.
+  5. redteam      Latest arming-scope verdict recorded in the thesis text,
+                   with its transcript in gemini_logs/ agreeing; journal
+                   cross-check on arming rows only (weekly/position rows
+                   excluded). PASS clears ONLY on a trailing fenced-JSON
+                   PASS (the constructive red-team format); a prose
+                   KEEP/EXIT never clears a new draft. (Old transcripts are
+                   human-read only for the PASS decision, per
+                   second_opinion.py.)
+  6. catalyst     The thesis's trigger is a named, dated catalyst that
+                   appears in catalysts.md (same month-day + event keyword
+                   on a curated bullet).
+
+Fee math is EXACT integer arithmetic here, not the float formula in
+live_trade.py: ceil(0.07*C*P*(1-P)) with P in cents is
+(7*C*p*(100-p) + 9999) // 10000. live_trade.py's math.ceil on floats
+overcharges by 1c at exact-integer fees (4 contracts at 50c: exact 7c,
+float 8c, because 0.07*100 == 7.000000000000001). The checker verifies
+against the TRUE rule and flags journal rows that disagree; the float
+quirk in live_trade.py is a separate follow-up, not something this
+checker can fix.
+
+Deliberate duplication (do not "fix" by importing): the fee helpers,
+the trailing-JSON verdict parser, and the lot accounting here mirror
+live_trade.py / pmus_pairs.py / second_opinion.py instead of importing
+them, because importing any of those pulls in the live-trading module
+graph (keys, clients, order paths) — which a mechanical gate checker
+must never touch. The only imports beyond the stdlib are bayes_arm and
+sizing (pure math). If a mirrored formula ever drifts from its source,
+the selftest's recomputation checks (T-009's 14 journal rows, T-018's
+stated fee/edge) are the tripwire.
+
+Legacy rule (retrospective only, NOT a relaxation): a thesis in the
+frozen LEGACY_THESIS_IDS set (armed/settled/closed before the
+2026-11-20 bars-as-numbers discipline) reports N/A on checks 1, 3,
+and 5 with the reason stated. The set is frozen because the cutoff is
+in the past — a post-revamp thesis can never earn N/A by being listed
+or by a stray pre-cutoff date. A DRAFT/PAPER thesis never gets N/A on
+those checks: missing evidence FAILS. The overall verdict is PASS
+iff no check FAILs.
+"""
+import argparse
+import calendar
+import json
+import math
+import re
+import sys
+from datetime import date, datetime, timedelta, timezone
+from functools import lru_cache
+from pathlib import Path
+from zoneinfo import ZoneInfo
+
+import bayes_arm
+import sizing as sz
+
+BASE = Path(__file__).resolve().parent
+REPO = BASE.parent
+THESES = BASE / "theses.md"
+CATALYSTS = BASE / "catalysts.md"
+FACTORS = BASE / "factors.json"
+JOURNAL = BASE / "results" / "second_opinion.jsonl"
+TRADES = BASE / "results" / "live_trades.jsonl"
+GEMINI_LOGS = REPO / "gemini_logs"
+
+# Bars, from methodology.md SS2 / SS2b / SS6 (never widen these here).
+PAPER_TRADES_MIN = 10
+SIGNAL_DAYS_MIN = 20
+CONCENTRATION_MAX_PCT = 40.0
+LEGACY_CUTOFF = date(2026, 11, 20)  # revamp: bars-as-numbers discipline
+
+# PMUS taker-fee regime (sources.md S-069; mirrors pmus_pairs.py).
+# 70% API taker rebate Nov 21-Dec 31, 2026: net 0.0695 * 0.30 = 0.02085.
+# Coefficients as exact rationals: net 2085/100000, gross 695/10000.
+PMUS_NET_NUM, PMUS_NET_DEN = 2085, 10 ** 7     # per-contract fee denominator
+PMUS_GROSS_NUM, PMUS_GROSS_DEN = 695, 10 ** 6
+PMUS_NET_COEF = 0.02085
+PMUS_GROSS_COEF = 0.0695
+PMUS_REBATE_START = date(2026, 11, 21)
+PMUS_REBATE_END = date(2026, 12, 31)  # inclusive
+
+ET = ZoneInfo("America/New_York")
+
+
+def _pmus_rebate_day(when):
+    """The ET calendar day of a trade, for the S-069 window. A naive
+    datetime is ambiguous — the VM's local date is not the trade's ET
+    date (2026-11-21T01:30Z is Nov 20 20:30 EST, pre-rebate) — and
+    raises instead of guessing."""
+    if isinstance(when, str):
+        s = when.strip()
+        try:
+            when = date.fromisoformat(s)
+        except ValueError:
+            if s.endswith(("Z", "z")):
+                s = s[:-1] + "+00:00"
+            try:
+                when = datetime.fromisoformat(s)
+            except ValueError:
+                raise ValueError(f"PMUS date {when!r} is not an ISO date")
+    if isinstance(when, datetime):
+        if when.tzinfo is None:
+            raise ValueError("PMUS datetime has no timezone (ET day is "
+                             "ambiguous)")
+        return when.astimezone(ET).date()
+    if isinstance(when, date):
+        return when
+    raise ValueError(f"PMUS date {when!r} is not a date/datetime")
+
+
+def _is_pmus_rebate(when):
+    d = _pmus_rebate_day(when)
+    return PMUS_REBATE_START <= d <= PMUS_REBATE_END
+
+MONTH_ABBR = [m.lower() for m in calendar.month_abbr if m]
+MONTH_FULL = [m.lower() for m in calendar.month_name if m]
+# month number -> spellings that can appear in text ("sept" included;
+# calendar has no "sept").
+MONTH_NAMES = {i + 1: [MONTH_ABBR[i], MONTH_FULL[i]] + (
+    ["sept"] if i + 1 == 9 else []) for i in range(12)}
+MONTH_NUM = {}
+for _n, _names in MONTH_NAMES.items():
+    for _nm in _names:
+        MONTH_NUM[_nm] = _n
+# Month words that are also ordinary English words: only trust them
+# capitalised ("May 5" is a date; "may 5c" is a modal + a price).
+AMBIGUOUS_MONTHS = {"may", "march"}
+# Event keywords check 6 recognises (catalyst families in catalysts.md).
+EVENT_KEYWORDS = ("cpi", "ppi", "fomc", "payroll", "minutes",
+                  "retail sales", "pce", "gdp", "opex", "election",
+                  "midterm")
+
+
+def pmus_fee_coefficient(when):
+    """PMUS taker coefficient for a date (S-069 window, ET calendar days)."""
+    return PMUS_NET_COEF if _is_pmus_rebate(when) else PMUS_GROSS_COEF
+
+
+def _whole_int(x, label):
+    """A whole number (for prices in cents and contract counts): int()
+    would silently truncate 28.999999999999996 (0.29*100) to 28 and
+    turn dollar inputs (0.50) into 0. A float rounds only when within
+    1e-9 of an integer; 1.5 raises instead of truncating to 1. A bool
+    is not a number (True == 1 in Python)."""
+    if isinstance(x, bool):
+        raise ValueError(f"{label} {x!r} is a bool, not a number")
+    try:
+        f = float(x)
+    except (TypeError, ValueError):
+        raise ValueError(f"{label} {x!r} is not numeric")
+    if not math.isfinite(f) or abs(f - round(f)) > 1e-9:
+        raise ValueError(f"{label} {x!r} is not a whole number")
+    return int(round(f))
+
+
+def _price_int(price_c):
+    """A price in cents must be a whole number of cents."""
+    return _whole_int(price_c, "price")
+
+
+def _count_int(count):
+    """A contract count must be a positive integer."""
+    n = _whole_int(count, "count")
+    if n <= 0:
+        raise ValueError(f"count {count!r} must be > 0")
+    return n
+
+
+def _num(x):
+    """float(x), but a bool is not a number: JSON `true` must not
+    become a 1.0 price, prior, or portfolio (True == 1 in Python).
+    Raises ValueError on bools and non-numerics."""
+    if isinstance(x, bool):
+        raise ValueError(f"{x!r} is a bool, not a number")
+    return float(x)
+
+
+VENUE_ALIASES = {"kalshi": "kalshi", "pmus": "pmus",
+                 "polymarket": "pmus", "polymarket_us": "pmus",
+                 "polymarket us": "pmus"}
+
+
+def _venue(name):
+    """Normalise a venue spelling; unknown venues raise instead of
+    silently falling back to Kalshi fees."""
+    v = VENUE_ALIASES.get(str(name or "").strip().lower())
+    if v is None:
+        raise ValueError(f"unknown venue {name!r}")
+    return v
+
+
+def kalshi_fee_cents(count, price_c):
+    """Kalshi taker fee per order, ceil'd to the cent — EXACT integer math.
+
+    ceil(0.07 * C * P * (1-P)) with P = price_c/100 is
+    ceil(7*C*p*(100-p) / 10000). live_trade.py's math.ceil on floats
+    overcharges by 1c when the exact fee is an integer (4 @ 50c: 7c
+    exact, 8c float); the checker verifies the true rule.
+    """
+    n = _count_int(count)
+    p = _price_int(price_c)
+    if not 0 < p < 100:
+        raise ValueError(f"Kalshi price {p}c outside (0, 100)")
+    return (7 * n * p * (100 - p) + 9999) // 10000
+
+
+def pmus_fee_cents(count, price_c, when):
+    """PMUS taker fee per order, ceil'd, min 1c — exact integer math.
+
+    ceil(coef * C * p * (1-p) * 100) with p = price_c/100 is
+    ceil(coef_num * C * p * (100-p) / (coef_den * 100)); the rationals
+    above fold the /100 into the denominator. The net/gross branch is
+    taken on the DATE WINDOW directly, never on a float comparison
+    (0.02085 == 0.02085 is exact here, but the window is the source
+    of truth, not the float)."""
+    n = _count_int(count)
+    p = _price_int(price_c)
+    if not 0 < p < 100:
+        raise ValueError(f"PMUS price {p}c outside (0, 100)")
+    num, den = ((PMUS_NET_NUM, PMUS_NET_DEN)
+                if _is_pmus_rebate(when)
+                else (PMUS_GROSS_NUM, PMUS_GROSS_DEN))
+    return max(1, (num * n * p * (100 - p) + den - 1) // den)
+
+
+def fee_cents(count, price_c, venue, when=None):
+    """Taker fee per order for a venue ('kalshi' | 'pmus')."""
+    v = _venue(venue)
+    if v == "pmus":
+        if when is None:
+            raise ValueError("fee_cents: PMUS fee needs a date (S-069 "
+                             "window is date-dependent)")
+        return pmus_fee_cents(count, price_c, when)
+    return kalshi_fee_cents(count, price_c)
+
+
+class Check:
+    """One gate-check result: name, expected, found, status."""
+
+    def __init__(self, name, expected, found, status):
+        assert status in ("PASS", "FAIL", "N/A")
+        self.name = name
+        self.expected = expected
+        self.found = found
+        self.status = status
+
+    def line(self):
+        return (f"[{self.status:^4}] {self.name} | expected: {self.expected} "
+                f"| found: {self.found}")
+
+
+# ------------------------------------------------------------ cached reads
+
+@lru_cache(maxsize=None)
+def _read_text(path):
+    return Path(path).read_text(encoding="utf-8")
+
+
+@lru_cache(maxsize=None)
+def _read_json(path):
+    """A JSON file as a dict. Malformed JSON or a non-object raises
+    ValueError (never a traceback): run_gate fails the dependent check
+    closed on it."""
+    try:
+        data = json.loads(_read_text(path))
+    except json.JSONDecodeError as e:
+        raise ValueError(f"{path}: malformed JSON ({e})")
+    if not isinstance(data, dict):
+        raise ValueError(f"{path}: JSON is not an object")
+    return data
+
+
+@lru_cache(maxsize=None)
+def _read_jsonl(path):
+    """JSONL rows as (rows_tuple, problem_or_None). Corrupt lines and
+    missing files are REPORTED, never silently skipped: a corrupt line
+    in the trade journal undercounts open lots, and a corrupt line in
+    the red-team journal can hide a KILL — the checks that depend on
+    the file must fail closed on it. A line that parses as valid JSON
+    but is not an object (null, 123, [...]) is corrupt too. The
+    problem travels WITH the rows (no module-global state), so a
+    caller can never read the rows without seeing the problem."""
+    rows = []
+    problems = []
+    try:
+        text = _read_text(path)
+    except FileNotFoundError:
+        return (), "missing file"
+    for i, line in enumerate(text.splitlines(), 1):
+        if not line.strip():
+            continue
+        try:
+            row = json.loads(line)
+        except json.JSONDecodeError:
+            problems.append(i)
+            continue
+        if isinstance(row, dict):
+            rows.append(row)
+        else:
+            problems.append(i)
+    problem = (f"{len(problems)} corrupt line(s): "
+               f"{', '.join(map(str, problems[:3]))}" if problems else None)
+    return tuple(rows), problem
+
+
+def _jsonl_rows(path):
+    """JSONL rows for a path (the cached _read_jsonl read). Rows alone
+    do NOT carry the problem: a caller that depends on the file must
+    also check _jsonl_problem (same cached read, no extra I/O)."""
+    return _read_jsonl(path)[0]
+
+
+def _jsonl_problem(path):
+    """Human-readable problem for a JSONL source, or None."""
+    return _read_jsonl(path)[1]
+
+
+def _norm_text(s):
+    """Normalise minus signs so a negative number never parses as
+    positive. U+2212 (unicode minus) always becomes '-'. An en/em-dash
+    becomes '-' only in unary-minus position: after start / ':' / '('
+    / '=', or spaced after a word ('net –$2.00'). A dash between two
+    numbers ('$2–$4', '$2 – $4') is a RANGE and keeps its dash, and
+    a dash attached to a word ('Paper P&L—$5.50') is punctuation."""
+    s = str(s).replace("\u2212", "-")
+
+    def _dash(m):
+        ws, before = m.group(1), s[:m.start()].rstrip()
+        if before and (before[-1].isdigit() or before[-1] == "$"):
+            return m.group(0)  # range dash between numbers: keep
+        if ws:
+            return ws + "-"  # spaced dash after a word: unary minus
+        if not before or before[-1] in ":(=":
+            return "-"  # attached dash at start / after : ( =
+        return m.group(0)  # attached dash after a word: punctuation
+
+    return re.sub(r"(\s*)[–—](?=\s*\$?[\d])", _dash, s)
+
+
+def _to_float(s):
+    """'$-4.92' / '-$4.92' / '+3.2' / '1,234.5' -> float. Signs matter:
+    a negative number must never parse as positive."""
+    return float(_norm_text(s).replace(",", "").replace("$", "")
+                 .replace(" ", ""))
+
+
+# ---------------------------------------------------------------- helpers
+
+def thesis_section(thesis_id):
+    text = _read_text(THESES)
+    m = re.search(rf"^## {re.escape(thesis_id)}\b(.*?)(?=^## |\Z)",
+                  text, re.M | re.S)
+    if not m:
+        raise SystemExit(f"thesis {thesis_id} not found in theses.md")
+    # Normalise unicode minus/dash once here: every downstream regex
+    # then sees ASCII '-', so a unicode-minus negative can never
+    # parse as positive.
+    return _norm_text(m.group(0).strip())
+
+
+def _bullets(section):
+    """Split a thesis section into its top-level '- ' bullets (with
+    their indented continuation lines attached)."""
+    return re.split(r"(?m)(?=^- )", section)
+
+
+def _is_journal_bullet(bullet):
+    """A dated journal entry: '- 2026-..', '- **Note 2026-..', '- **Note:**
+    2026-..', or '- **Note (2026-..):**'. The Note must carry a FULL
+    ISO date: '- Note: 2026-2027 cycle' is not a journal bullet, and
+    a definition bullet that merely mentions a year ('- **Note:** No
+    trading during 2026 FOMC blackout') is NOT one either — the bold
+    may close before the date ('Note:** 2026-..'), so an optional
+    '**' is allowed between the colon and the date."""
+    first = bullet.splitlines()[0] if bullet.splitlines() else ""
+    return bool(re.match(
+        r"^- (?:\*\*)?(?:Note\s+20\d\d-\d\d-\d\d"
+        r"|Note:?\s*(?:\*\*)?\s*20\d\d-\d\d-\d\d"
+        r"|Note\s*\(20\d\d-\d\d-\d\d\)|20\d\d-\d\d-\d\d)", first))
+
+
+def all_sections():
+    """theses.md split into (thesis_id, section) in file order."""
+    text = _read_text(THESES)
+    out = []
+    for m in re.finditer(r"^## (T-\d+)\b(.*?)(?=^## |\Z)", text, re.M | re.S):
+        out.append((m.group(1), _norm_text(m.group(0).strip())))
+    return out
+
+
+def status_of(section):
+    """The '**Status:** ...' header bullet (anchored to the header, so
+    a journal note mentioning **Status:** cannot shadow a missing
+    header bullet; the colon may sit inside or outside the bold)."""
+    m = re.search(r"^\s*-\s*\*\*Status:?\*\*:?\s*([^\n]+)",
+                  header_of(section), re.M)
+    return m.group(1).strip() if m else ""
+
+
+def header_of(section):
+    """Header bullets: the section's definition bullets (Status,
+    Hypothesis, Mechanism, Entry trigger, ...) with the dated journal
+    bullets removed. Journal entries are interleaved with definition
+    bullets in theses.md (a Note can sit between Status and
+    Hypothesis), so this FILTERS bullets rather than truncating at the
+    first journal line — truncating would discard definition bullets
+    that follow a Note. Journal bullets are evidence, not the trade
+    definition — fee/catalyst/bar parsing must not mine them."""
+    return "".join(b for b in _bullets(section)
+                   if not _is_journal_bullet(b))
+
+
+# Legacy theses, FROZEN at the 2026-11-20 revamp. The cutoff is in the
+# past, so this set cannot grow: a post-revamp thesis can never earn
+# N/A by being listed, by having a pre-cutoff paper note, or by a
+# stray date in the LIVE-ARMED section (the dynamic inference this
+# replaces had exactly that fail-open). Ground truth, verified
+# 2026-11-21 against theses.md + live_trades.jsonl:
+# - LIVE-ARMED list at revamp (armed, listed 2026-10-02): T-001,
+#   T-002, T-005, T-007, T-008, T-009. (T-001/T-002/T-005/T-008 never
+#   filled; the list is the arming record.)
+# - First live fill before the cutoff: T-012 (2026-10-22), T-016
+#   (2026-11-04).
+# - Closed before the cutoff with live-trade evidence in the status
+#   line, predating the journal's coverage (first journal fill is
+#   2026-10-03): T-010 (invalidated 2026-10-02, '-7c fee'), T-011
+#   (settled 2026-10-02, '+$4.68 realized: 5x YES @ 6c avg').
+# A DRAFT/PAPER thesis is never in this set: missing evidence FAILS.
+LEGACY_THESIS_IDS = frozenset({
+    "T-001", "T-002", "T-005", "T-007", "T-008", "T-009",
+    "T-010", "T-011", "T-012", "T-016",
+})
+
+
+def is_legacy_armed(thesis_id, section=None):
+    """Already-armed/settled/closed thesis whose record predates the
+    2026-11-20 bars-as-numbers discipline: its pre-arming evidence
+    checks report N/A (retrospective only), never a pass. Membership
+    is the frozen set above, not a live inference. (section is kept
+    for call-site compatibility and ignored.)"""
+    return thesis_id in LEGACY_THESIS_IDS
+
+
+def is_probationary(section, thesis_id):
+    """Probationary (SS2b) iff the status/title says so, or a bayes plan
+    file exists for a thesis that has not graduated. A leftover plan
+    file must not keep an armed/settled/closed/graduated thesis on the
+    probationary path, and negations ('not probationary', 'graduated
+    from probationary', 'no longer probationary', 'formerly
+    probationary', 'non-probationary', 'ex-probationary') do not
+    count: a thesis that GRADUATED from probationary takes the full
+    path. A malformed plan file is not probationary evidence (the
+    bayes check fails on it separately); it must not raise here."""
+    status = status_of(section).lower()
+    title = section.splitlines()[0].lower() if section.splitlines() else ""
+    text = re.sub(r"(not|no longer|formerly|graduated from)\s+"
+                  r"probationary", "", f"{status} {title}")
+    text = re.sub(r"ex-probationary|non-probationary", "", text)
+    if "probationary" in text:
+        return True
+    if re.match(r"(armed|settled|closed|live|graduated|paper)"
+                r"(?![\w-])", status):
+        return False
+    try:
+        plan = load_bayes_plan(thesis_id)
+    except ValueError:
+        return False
+    if plan is None:
+        return False
+    return not re.match(r"(armed|settled|closed|live)(?![\w-])", status)
+
+
+def _month_day_matches(s):
+    """Yield (pos, month, day, year|None) for each valid 'Month D' in s.
+
+    Guards: 'may'/'march' only count capitalised; the day must be a
+    real calendar day (Feb 30 / Nov 31 rejected — Feb 29 allowed when
+    no year is given, since the year is unknown); the day must not be
+    a strike ('Dec 25c'), a time ('Dec 08:30'), or the first two
+    digits of a year ('Nov 2026')."""
+    names = "|".join(sorted(MONTH_NUM, key=len, reverse=True))
+    pat = (r"\b(" + names + r")\.?\s+0?(\d{1,2})(?:st|nd|rd|th)?(?!\d)"
+           r"(?:\s*,?\s*(\d{4}))?")
+    for m in re.finditer(pat, s, re.I):
+        word = m.group(1)
+        if word.lower() in AMBIGUOUS_MONTHS and not word[:1].isupper():
+            continue
+        day = int(m.group(2))
+        year = int(m.group(3)) if m.group(3) else None
+        if not 1 <= day <= 31:
+            continue
+        if day > calendar.monthrange(year or 2000, MONTH_NUM[word.lower()])[1]:
+            continue
+        after = s[m.end():]
+        if after.startswith("c"):
+            continue  # 'Dec 25c' is a strike price, not a date
+        if re.match(r":\d", after):
+            continue  # 'Dec 08:30' is a time, not a date
+        if re.match(r"\.\d|%|¢", after):
+            continue  # 'Dec 4.5%' / 'Dec 25%' / 'Dec 25¢' are rates
+            # and prices, not dates
+        yield (m.start(), MONTH_NUM[word.lower()], day, year)
+
+
+def parse_month_day(s):
+    """First 'Month D' / 'Month D, YYYY' in s -> (month, day, year|None).
+    Accepts full names, 3-letter abbreviations, 'Sept', and ordinal
+    suffixes ('Dec 1st'). See _month_day_matches for the guards."""
+    for _pos, month, day, year in _month_day_matches(s):
+        return (month, day, year)
+    return None
+
+
+def _first_date(text, default_year=None):
+    """The EARLIEST-OCCURRING date in text: ISO 'YYYY-MM-DD' or
+    'Month D[, YYYY]'. The first date in the text wins — an ISO expiry
+    later in a bullet must not outrank the bullet's own leading date
+    ('Oct 15: for 2026-12-31 contract' is Oct 15), and an ISO date in
+    a plan catalyst must not be skipped for an earlier header line.
+    Yearless dates take their year from the TEXT itself (the first
+    year-bearing date in it) or from an explicit default_year — NEVER
+    from the wall clock: a 2026 thesis run in Jan 2027 must still read
+    'Dec 10' as 2026-12-10, and 'Jan 15' in a 2026 record as
+    2026-01-15. With no year available anywhere, a yearless date is
+    not a date."""
+    if default_year is None:
+        for m in re.finditer(r"(20\d\d-\d\d-\d\d)", text):
+            try:
+                default_year = date.fromisoformat(m.group(1)).year
+                break
+            except ValueError:
+                continue
+        if default_year is None:
+            for _pos, _mo, _d, y in _month_day_matches(text):
+                if y is not None:
+                    default_year = y
+                    break
+    best = None  # (pos, date)
+    for m in re.finditer(r"(20\d\d-\d\d-\d\d)", text):
+        try:
+            d = date.fromisoformat(m.group(1))
+        except ValueError:
+            continue
+        if best is None or m.start() < best[0]:
+            best = (m.start(), d)
+    for pos, month, day, year in _month_day_matches(text):
+        if year is None and default_year is None:
+            continue  # yearless and no year context: not a date
+        try:
+            d = date(year or default_year, month, day)
+        except ValueError:
+            continue
+        if best is None or pos < best[0]:
+            best = (pos, d)
+    return best[1] if best else None
+
+
+def has_pmus_legs(header):
+    """True iff the header states PMUS trade legs, not a mere
+    cross-venue mention ('PMUS BBO reads', 'PMUS screen'). Three
+    forms count: venue-first ('PMUS — buy YES at 45c', 'Polymarket
+    US: sell NO @ 30c'), venue adjacent to a price ('PMUS @ 45c'),
+    or action-then-venue ('buy YES on PMUS'). The verb and the venue
+    must sit in the SAME clause (no ','/';'/'.' between them):
+    'When PMUS BBO reads > 55c, buy Kalshi YES @ 50c' is a Kalshi
+    thesis cross-checking PMUS, and 'Buy Kalshi YES at 45c and sell
+    PMUS YES at 52c' IS a PMUS thesis (the 'sell PMUS' leg). A verb
+    followed by 'kalshi' ('PMUS buy Kalshi YES') is a Kalshi leg,
+    not a PMUS one."""
+    venue = r"\b(?:pmus|polymarket(?:\s+us)?)\b"
+    # Venue-first: verb in the same clause after the venue, followed
+    # by its side ('PMUS — buy YES', 'Polymarket US: sell NO'). The
+    # side requirement stops 'PMUS screen says sell' (a signal
+    # description, not a leg) from matching, and the 12-char label
+    # gap stops 'PMUS screen says sell NO'.
+    for m in re.finditer(
+            venue + r"[^,;.\n]{0,12}?\b(?:buy|sell)\b\s+(?:\d+\s*x\s+)?"
+            r"(?:YES|NO)\b", header, re.I):
+        if "kalshi" in m.group(0).lower():
+            continue
+        if re.match(r"\s+kalshi\b", header[m.end():m.end() + 12], re.I):
+            continue  # the verb is 'buy Kalshi ...'
+        return True
+    # Venue adjacent to a price ('PMUS @ 45c').
+    if re.search(venue + r".{0,20}?@", header, re.I):
+        return True
+    # Action-then-venue: same clause, no 'kalshi' between verb and
+    # venue.
+    kgap = r"(?:(?!\bkalshi\b)[^,;.\n]){0,40}?"
+    if re.search(r"\b(?:buy|sell)\b" + kgap + venue, header, re.I):
+        return True
+    return False
+
+
+def load_bayes_plan(thesis_id):
+    path = BASE / f"{thesis_id}_bayes_plan.json"
+    if not path.exists():
+        return None
+    return _read_json(path)
+
+
+def load_bayes_out(thesis_id):
+    path = BASE / f"{thesis_id}_bayes_out.json"
+    if not path.exists():
+        return None
+    return _read_json(path)
+
+
+# (latest_cap_statement lives with check 4, below: it needs _bullets
+# and _bullet_date.)
+
+# ------------------------------------------------------- red-team parsing
+
+# Trailing fenced-JSON verdict block (mirrors second_opinion.py's
+# JSON_BLOCK_RE + parse_redteam_verdict; see module docstring for why
+# this is a local copy, not an import).
+JSON_BLOCK_RE = re.compile(
+    r"```(?:[ \t]*json\b)?((?:(?!```).)*)```\s*\Z", re.S | re.I)
+OLD_VERDICT_RE = re.compile(
+    r"VERDICT:\s*(KILL|REVISE|PASS|EXIT|KEEP|REDUCE)\b", re.I)
+OLD_TO_NEW = {"EXIT": "KILL", "KEEP": "PASS", "REDUCE": "REVISE"}
+
+
+def parse_json_verdict(text):
+    """Verdict from a trailing fenced ```json block, else None.
+
+    A PASS carrying repairs is NO VERDICT (fail closed); a REVISE with
+    no complete repairs is NO VERDICT. Matches parse_redteam_verdict
+    for the verdict decision (repairs not returned here). Round-2
+    coercion is not applied: a round-2 REVISE is not a PASS either
+    way, so the gate outcome is identical. Top-level keys are
+    lowercased first: {"verdict": "PASS", "Repairs": [...]} is a PASS
+    with repairs, i.e. NO VERDICT."""
+    if not isinstance(text, str):
+        return None
+    m = JSON_BLOCK_RE.search(text)
+    if not m:
+        return None
+    try:
+        data = json.loads(m.group(1))
+    except json.JSONDecodeError:
+        return None
+    if not isinstance(data, dict):
+        return None
+    data = {str(k).lower(): v for k, v in data.items()}
+    verdict = data.get("verdict")
+    verdict = verdict.strip().upper() if isinstance(verdict, str) else None
+    if verdict not in ("KILL", "REVISE", "PASS"):
+        return None
+    if verdict == "PASS" and data.get("repairs"):
+        return None
+    if verdict == "REVISE":
+        raw = data.get("repairs")
+        if not isinstance(raw, list) or not raw:
+            return None
+        for r in raw:
+            if not isinstance(r, dict):
+                return None
+            low = {str(k).lower(): v for k, v in r.items()}
+            if not all(isinstance(low.get(k), str) and low[k].strip()
+                       for k in ("problem", "fix", "verify")):
+                return None
+    return verdict
+
+
+def prose_verdict(text):
+    """Last prose 'VERDICT: X' line (old KEEP/REDUCE/EXIT era), new-mapped.
+    REPORTING ONLY: a prose verdict never clears the gate (see check 5)."""
+    if not isinstance(text, str):
+        return None
+    hits = OLD_VERDICT_RE.findall(text)
+    if not hits:
+        return None
+    v = hits[-1].upper()
+    return OLD_TO_NEW.get(v, v)
+
+
+def journal_arming_rows(thesis_id):
+    """Arming-scope red-team journal rows for a thesis, in order.
+
+    Mirrors second_opinion._redteam_rows (mode redteam, scope defaults
+    to arming). Two guards the old journal needs, because pre-revamp
+    rows carry no scope field:
+    - prompt_ctx starting with 'weekly' is a weekly position check;
+    - a scope-less row whose prompt_ctx describes a live position
+      ('live +5 ...' / 'live -5 ...') is a position check on an open
+      book, not an arming attempt (e.g. T-007, 2026-10-05).
+    An explicit scope field always wins over both guards. A position
+    KILL must never gate arming."""
+    rows = []
+    for row in _jsonl_rows(JOURNAL):
+        if row.get("mode") != "redteam" or row.get("thesis") != thesis_id:
+            continue
+        if row.get("scope", "arming") != "arming":
+            continue
+        if "scope" not in row:
+            ctx = str(row.get("prompt_ctx", ""))
+            if ctx.lower().startswith("weekly"):
+                continue
+            if re.search(r"live\s+[+-]?\d", ctx, re.I):
+                continue
+        rows.append(row)
+    return rows
+
+
+# ------------------------------------------------------------- check 1
+
+def _find_num(patterns, section):
+    """First matching number across patterns, sign-preserving.
+
+    Unicode minus is normalised first (see _norm_text). A match whose
+    number is immediately followed by 'gross' is skipped: 'Paper P&L:
+    $1.00 gross, -$2.00 net' must never report +$1.00 as the net P&L."""
+    section = _norm_text(section)
+    for pat in patterns:
+        for m in re.finditer(pat, section, re.I | re.S):
+            after = section[m.end():m.end() + 20]
+            if re.match(r"\s*gross\b", after, re.I):
+                continue
+            try:
+                return _to_float(m.group(1))
+            except ValueError:
+                continue
+    return None
+
+
+def _label_offset(bullet, keywords):
+    """Offset just after a field label ('keyword:' / 'keyword=' — the
+    gap may cross a parenthesised threshold, '(<40%): 55%') or a bold
+    bullet label ('- **Concentration:** ...') inside one bullet.
+    Returns None when the keyword is mere prose in the bullet ('halt
+    if largest trade loss > cap: 5%' is an Invalidation rule, not a
+    stated concentration)."""
+    for kw in keywords:
+        m = re.search(rf"\b{kw}\b(?:\*\*)?\s*(?:\([^)]*\)\s*)?[:=]",
+                      bullet, re.I)
+        if m:
+            return m.end()
+    lm = re.match(r"\s*-\s*\*\*([^*]*)\*\*", bullet)
+    if lm and any(re.search(rf"\b{kw}\b", lm.group(1), re.I)
+                  for kw in keywords):
+        rest = bullet[lm.end():]
+        m2 = re.match(r"\s*(?:\([^)]*\)\s*)?[:=]?", rest)
+        return lm.end() + (m2.end() if m2 else 0)
+    return None
+
+
+def _labelled_number(head, keywords, value_re):
+    """First value_re number after a field/bullet label for keywords,
+    within a single bullet (stopping at a nested sub-bullet). The
+    search never crosses into another bullet: a threshold in one
+    bullet cannot supply another bullet's value."""
+    head = _norm_text(head)
+    for b in _bullets(head):
+        off = _label_offset(b, keywords)
+        if off is None:
+            continue
+        rest = re.split(r"\n\s+-\s", b[off:], maxsplit=1)[0]
+        m = re.search(value_re, rest, re.I)
+        if m:
+            try:
+                return _to_float(m.group(1))
+            except ValueError:
+                continue
+    return None
+
+
+def _pnl_number(head):
+    """Net paper P&L as stated in its bullet: the first number after
+    the 'paper P&L' / 'net paper P&L' label that is not a gross figure
+    and not one end of a range. 'Gross' may sit before the number
+    ('gross +$5.00, net -$2.00') or after it ('$1.00 (gross), -$2.00
+    (net)'); a number inside a note-paren ('(bar > $0.01 net)',
+    '(+$2.00 net on winners)') is a threshold/note, never the value;
+    a number followed by a range dash ('$2–$4', '$2 – $4') states no
+    single value. Among the remaining candidates, a number explicitly
+    marked 'net' wins, else the first one. The number pattern requires
+    a digit (a bare ',' is not a number)."""
+    head = _norm_text(head)
+    num = r"([+-]?\$?[\d,]*\d\.?\d*|\$[+-]?[\d,]*\d\.?\d*)"
+    note_paren = re.compile(r"\([^)]*(?:bar|>|<|\bvs\b|currently|"
+                            r"on winners)[^)]*\)")
+    for b in _bullets(head):
+        off = _label_offset(b, ["paper p&l", "net paper p&l"])
+        if off is None:
+            continue
+        rest = re.split(r"\n\s+-\s", b[off:], maxsplit=1)[0]
+        note_spans = [(m.start(), m.end())
+                      for m in note_paren.finditer(rest)]
+        cands = []  # (value_str, net_marked)
+        for m in re.finditer(num, rest):
+            if any(s <= m.start() < e for s, e in note_spans):
+                continue  # inside a note-paren: not the value
+            after = rest[m.end():m.end() + 16]
+            before = rest[max(0, m.start() - 16):m.start()]
+            if re.match(r"\s*[–—]\s*\$?[\d]|-\$?[\d]", after):
+                return None  # a range ('$2–$4', '$2 – $4')
+            if re.search(r"gross\s*[:=]?\s*$", before, re.I) \
+                    or re.match(r"\s*\(?\s*gross\b", after, re.I):
+                continue  # gross figure, not the net P&L
+            net_marked = bool(re.search(r"net\b", before + " " + after,
+                                        re.I))
+            cands.append((m.group(1), net_marked))
+        for val, net_marked in cands:
+            if net_marked:
+                try:
+                    return _to_float(val)
+                except ValueError:
+                    continue
+        for val, _nm in cands:
+            try:
+                return _to_float(val)
+            except ValueError:
+                continue
+    return None
+
+
+def parse_arming_bars(section):
+    """Extract the six SS2 bars as stated with numbers, from the header
+    bullets (journal notes must not supply them). Returns dict.
+
+    Bars must be stated in the canonical 'label: number' form. The
+    separator is MANDATORY (':=' not '[:=]?'): 'Net paper P&L
+    2026-11-21: -$4.50' must not capture the year 2026 as the P&L.
+    The reversed 'N paper trades' form is accepted only at the start
+    of a bullet, so 'minimum 10 paper trades (currently 3)' and '20
+    trading days rolling window' in Mechanism prose do not pass bar 1.
+    P&L and concentration are read from the bullet that LABELS them
+    (a 'largest trade' mention inside an Invalidation rule, or a
+    threshold in parens, is not the stated value)."""
+    head = header_of(section)
+    num = r"([+-]?\$?[\d,]*\d\.?\d*|\$[+-]?[\d,]*\d\.?\d*)"
+    bars = {}
+    bars["paper_trades"] = _find_num(
+        [rf"paper trades?\s*:\s*{num}",
+         rf"paper trades?\s*=\s*{num}",
+         rf"(?m)^\s*-\s*{num}\s+paper trades?\b"],
+        head)
+    bars["signal_days"] = _find_num(
+        [rf"signal (?:data|days?)\s*:\s*{num}\s*(?:(?:trading )?days?)?",
+         rf"signal (?:data|days?)\s*=\s*{num}\s*(?:(?:trading )?days?)?",
+         rf"(?m)^\s*-\s*{num}\s+trading days?\b"],
+        head)
+    bars["paper_pnl"] = _pnl_number(head)
+    bars["concentration"] = _labelled_number(
+        head, ["concentration", "largest single trade", "largest trade"],
+        r"([+-]?[\d.]+)\s*%")
+    bars["avg_edge"] = _find_num(
+        [r"average edge\s*[:=]\s*([+-]?[\d.]+)\s*c",
+         r"avg\.?\s*edge\s*[:=]\s*([+-]?[\d.]+)\s*c"],
+        head)
+    bars["mechanism"] = bool(re.search(
+        r"^\s*-\s*\*\*(?:Mechanism|Hypothesis|Edge source)", head, re.M))
+    bars["invalidation"] = bool(re.search(
+        r"^\s*-\s*\*\*(?:Invalidation|Exit / invalidation)", head, re.M))
+    return bars
+
+
+def _stated_net_edge(head):
+    """The thesis's STATED net edge (a value, not the bar), computed
+    from its own arithmetic: 'net edge: +15.9c', 'net edge =
+    19.9 - 3 - 1 = 15.9c', 'net edge = 5.0c - 7.5c' (a subtraction =
+    -2.5c). The chain is N-term (2, 3, 4+ terms; per-term 'c' optional)
+    and the COMPUTED value is returned — a stated result that
+    disagrees with its own arithmetic ('5.0c - 3.0c - 4.0c = +2.0c')
+    is -2.0c, not +2.0c. 'net edge >= 2c' is the BAR, not a value: the
+    gap may not cross an '=' (so 'taker fee = 2c' later on the same
+    line cannot supply the value), and the '=' of '>=' is rejected by
+    the lookbehind. The chain's whitespace is [ \\t]* so it cannot
+    cross a newline into a following bullet ('- 5 contracts' is not a
+    term). Returns float or None."""
+    head = _norm_text(head)
+    for m in re.finditer(
+            r"net edge[^\n=:]{0,40}?(?<![><])[:=]\s*([+-]?[\d.]+)"
+            r"\s*c?((?:[ \t]*[-+][ \t]*[+-]?[\d.]+[ \t]*c?)*)",
+            head, re.I):
+        try:
+            v = float(m.group(1))
+            for op, term in re.findall(r"([-+])[ \t]*([+-]?[\d.]+)",
+                                       m.group(2)):
+                t = float(term)
+                v = v + t if op == "+" else v - t
+            # Cent figure: round to 2dp (19.9-3-1 is 15.8999... in
+            # binary floating point, not 15.9).
+            return round(v, 2)
+        except ValueError:
+            continue
+    return None
+
+
+def check_arming_bars(thesis_id, section, probationary):
+    """Check 1: the six SS2 bars stated with numbers (or SS2b replacement)."""
+    bars = parse_arming_bars(section)
+    # Legacy first: a thesis armed before the 2026-11-20 bars-as-numbers
+    # discipline reports N/A (retrospective only), whichever path it
+    # took — including a probationary thesis armed by direct order.
+    # The test is an actual 'Arming bars' BULLET in the header, not
+    # any mention in the section ('+ the T-003 arming bars ...' in a
+    # journal note is not this thesis's bars block).
+    has_bars_block = bool(re.search(
+        r"^\s*-\s*\*\*Arming bars", header_of(section), re.M))
+    if not has_bars_block and is_legacy_armed(thesis_id, section):
+        return Check("1. arming-bars",
+                     "six SS2 bars stated with numbers",
+                     f"LEGACY: armed pre-revamp (frozen legacy set), "
+                     f"record predates bars-as-numbers ({LEGACY_CUTOFF}); "
+                     f"retrospective only, not a pass", "N/A")
+    if probationary:
+        # SS2b replaces bars 1-3 (evidence) with the bayes bar (check 2);
+        # bars 4 (mechanism + invalidation) and 6 (+EV) still apply here,
+        # bar 5 (red-team PASS) is check 5. The net edge must be a
+        # STATED value ('net edge: -2.5c' / 'net edge = ... = -3.0c'):
+        # 'net edge >= 2c/pair' is the bar, not a stated edge, and must
+        # not parse as +2.0c.
+        net_edge = _stated_net_edge(header_of(section))
+        missing = []
+        if not bars["mechanism"]:
+            missing.append("mechanism not stated")
+        if not bars["invalidation"]:
+            missing.append("invalidation rule not stated")
+        if net_edge is None:
+            missing.append("net edge not stated with numbers")
+        elif net_edge <= 0:
+            missing.append(f"net edge {net_edge}c not > 0c (+EV bar)")
+        if missing:
+            return Check("1. arming-bars",
+                         "SS2b: mechanism + invalidation + net edge > 0c "
+                         "(bars 1-3 via bayes, bar 5 via check 5)",
+                         "; ".join(missing), "FAIL")
+        return Check("1. arming-bars",
+                     "SS2b: mechanism + invalidation + net edge > 0c",
+                     f"mechanism + invalidation stated; "
+                     f"net edge +{net_edge}c", "PASS")
+    # Full path: all six bars must be stated with numbers.
+    problems = []
+    n_trades = bars["paper_trades"]
+    n_days = bars["signal_days"]
+    if n_trades is None and n_days is None:
+        problems.append("bar 1: paper-trade count / signal days not stated")
+    elif not ((n_trades is not None and n_trades >= PAPER_TRADES_MIN)
+              or (n_days is not None and n_days >= SIGNAL_DAYS_MIN)):
+        problems.append(f"bar 1: {n_trades} paper trades / {n_days} days "
+                        f"below {PAPER_TRADES_MIN} trades or "
+                        f"{SIGNAL_DAYS_MIN} days")
+    if bars["paper_pnl"] is None:
+        problems.append("bar 2: net paper P&L not stated")
+    elif bars["paper_pnl"] <= 0:
+        problems.append(f"bar 2: net paper P&L ${bars['paper_pnl']:.2f} "
+                        f"not positive")
+    if bars["concentration"] is None:
+        problems.append("bar 3: largest-trade concentration not stated")
+    elif bars["concentration"] > CONCENTRATION_MAX_PCT:
+        problems.append(f"bar 3: concentration {bars['concentration']}% "
+                        f"> {CONCENTRATION_MAX_PCT:g}%")
+    if not bars["mechanism"]:
+        problems.append("bar 4: mechanism not stated")
+    if not bars["invalidation"]:
+        problems.append("bar 4: invalidation rule not stated")
+    # Bar 5 (red-team PASS) is check 5; bar 6 (avg edge +EV after fees).
+    if bars["avg_edge"] is None:
+        problems.append("bar 6: average edge after fees not stated")
+    elif bars["avg_edge"] <= 0:
+        problems.append(f"bar 6: average edge {bars['avg_edge']}c not > 0c")
+    if problems:
+        return Check("1. arming-bars",
+                     "six SS2 bars stated with numbers and clearing "
+                     "thresholds (bar 5 via check 5)",
+                     "; ".join(problems), "FAIL")
+    return Check("1. arming-bars",
+                 "six SS2 bars stated with numbers and clearing thresholds",
+                 f"paper trades {n_trades}, signal days {n_days}; paper "
+                 f"P&L +${bars['paper_pnl']:.2f}; concentration "
+                 f"{bars['concentration']}%; avg edge +{bars['avg_edge']}c",
+                 "PASS")
+
+
+# ------------------------------------------------------------- check 2
+
+def _validate_bayes_plan(plan):
+    """Plan inputs must be well-formed before any math runs. Returns a
+    list of problems (empty = usable). The prior must be present as an
+    object stating mu AND sigma — SS2b requires an explicit prior, no
+    silent default (a missing key must not fall back to PRIOR_MU /
+    PRIOR_SIGMA). A non-dict plan, a non-list positions field, and
+    non-finite numbers (json.loads accepts NaN/Infinity) are problems,
+    not defaults."""
+    problems = []
+    if not isinstance(plan, dict):
+        return ["bayes plan is not a JSON object"]
+    prior = plan.get("prior")
+    if not isinstance(prior, dict):
+        problems.append("prior not stated in plan (SS2b requires an "
+                        "explicit prior, no silent default)")
+        return problems
+    if "mu" not in prior or "sigma" not in prior:
+        problems.append("prior must state mu and sigma explicitly (no "
+                        "silent default)")
+        return problems
+    try:
+        mu0 = _num(prior["mu"])
+        sig0 = _num(prior["sigma"])
+    except (TypeError, ValueError):
+        return ["prior mu/sigma not numeric"]
+    if not (math.isfinite(mu0) and math.isfinite(sig0)):
+        problems.append("prior mu/sigma not finite")
+    if sig0 <= 0:
+        problems.append(f"prior sigma {sig0} not > 0")
+    obs = plan.get("observations", [])
+    if not isinstance(obs, list) or not obs:
+        problems.append("no observations in plan")
+    else:
+        for o in obs:
+            try:
+                if isinstance(o, (tuple, list)):
+                    x, s = _num(o[0]), _num(o[1])
+                else:
+                    x, s = _num(o), 2.0
+            except (TypeError, ValueError, IndexError):
+                problems.append(f"malformed observation {o!r}")
+                continue
+            if not math.isfinite(x) or not math.isfinite(s) or s <= 0:
+                problems.append(f"observation {[x, s]} has non-finite "
+                                f"value or sigma <= 0")
+    if not plan.get("catalyst"):
+        problems.append("no catalyst in plan")
+    if not isinstance(plan.get("positions"), list) \
+            or not plan.get("positions"):
+        problems.append("no positions in plan")
+    try:
+        portfolio = _num(plan.get("portfolio_cents"))
+    except (TypeError, ValueError):
+        problems.append("portfolio_cents not numeric in plan")
+    else:
+        if not math.isfinite(portfolio) or portfolio <= 0:
+            problems.append(f"portfolio_cents {portfolio} not finite "
+                            f"and > 0")
+    return problems
+
+
+def _resolve_plan_positions(plan, when):
+    """Plan positions as bayes_arm dicts with fee_c resolved in ONE
+    pass: a missing fee_c is filled with the TRUE amortised per-order
+    fee (fee_cents(n, entry) / n — not fee_cents(1, entry), which
+    overstates a multi-contract order's per-contract fee ~5x); a
+    STATED fee_c must not understate it (an understated fee_c games
+    the MC tail-loss check; a stated fee ABOVE the true fee is
+    conservative and accepted). Returns (positions, problems).
+    contracts must be a positive integer (0 would divide by zero),
+    entry_c finite whole cents, venue known."""
+    positions, problems = [], []
+    for p in plan.get("positions", []):
+        if not isinstance(p, dict):
+            problems.append(f"plan position {p!r} is not an object")
+            continue
+        name = p.get("name", "")
+        try:
+            n = _count_int(p.get("contracts"))
+            entry = _num(p.get("entry_c"))
+            venue = str(p.get("venue", "kalshi")).lower()
+            true_pc = fee_cents(n, entry, venue, when) / n
+        except (TypeError, ValueError, KeyError) as e:
+            problems.append(f"position {name}: unverifiable ({e})")
+            continue
+        if not math.isfinite(entry):
+            problems.append(f"position {name}: entry_c not finite")
+            continue
+        q = dict(p)
+        q["contracts"] = n
+        q["entry_c"] = entry
+        stated = q.get("fee_c")
+        if stated is None:
+            # Missing fee_c is filled with the TRUE amortised
+            # per-order fee (bayes_arm treats fee_c as PER CONTRACT).
+            q["fee_c"] = true_pc
+        else:
+            try:
+                stated = _num(stated)
+            except (TypeError, ValueError):
+                problems.append(f"position {name}: fee_c not numeric")
+                continue
+            if not math.isfinite(stated):
+                problems.append(f"position {name}: fee_c not finite")
+                continue
+            if stated < true_pc - 1e-9:
+                problems.append(
+                    f"position {name}: stated fee_c {stated}c "
+                    f"understates true amortised fee {true_pc:.2f}c/"
+                    f"contract")
+                continue
+            q["fee_c"] = stated
+        positions.append(q)
+    return positions, problems
+
+
+def check_bayes_math(thesis_id, section, probationary):
+    """Check 2: SS2b inputs present; posterior math recomputed via bayes_arm."""
+    if not probationary:
+        return Check("2. bayes-math",
+                     "SS2b posterior recomputed (probationary theses only)",
+                     "full-path thesis, no bayes plan", "N/A")
+    plan = load_bayes_plan(thesis_id)
+    if plan is None:
+        return Check("2. bayes-math",
+                     "bayes plan file present with prior/observations",
+                     f"missing {thesis_id}_bayes_plan.json", "FAIL")
+    problems = _validate_bayes_plan(plan)
+    if problems:
+        return Check("2. bayes-math",
+                     "prior N(0,3), well-formed observations, catalyst, "
+                     "positions, portfolio in plan",
+                     "; ".join(problems), "FAIL")
+    mu0 = _num(plan["prior"]["mu"])
+    sig0 = _num(plan["prior"]["sigma"])
+    if (mu0, sig0) != (bayes_arm.PRIOR_MU, bayes_arm.PRIOR_SIGMA):
+        note = str(plan["prior"].get("note", ""))
+        # A justification must be POSITIVE: negations ('unrelated',
+        # 'no empirical', 'not empirical', 'without related', ...) all
+        # contain the keywords as substrings.
+        negated = any(b in note.lower() for b in (
+            "unrelated", "no empirical", "not empirical",
+            "without related", "no related", "not related"))
+        justified = bool(re.search(
+            r"empirical\s+bayes|related\s+(thesis|theses|family|market)",
+            note, re.I)) and not negated
+        if not justified:
+            problems.append(
+                f"non-default prior N({mu0},{sig0}) without a named "
+                f"empirical-Bayes justification")
+    when = _thesis_trade_date(section, plan)
+    positions, fee_problems = _resolve_plan_positions(plan, when)
+    problems.extend(fee_problems)
+    if problems:
+        return Check("2. bayes-math",
+                     "prior N(0,3), well-formed observations, catalyst, "
+                     "positions, portfolio in plan; stated fees not "
+                     "understated",
+                     "; ".join(problems), "FAIL")
+    obs = plan["observations"]
+    portfolio = _num(plan["portfolio_cents"])
+    try:
+        m_n, s_n = bayes_arm.update_posterior(mu0, sig0, obs)
+        ac = bayes_arm.arm_check(m_n, s_n)
+        # The recomputed posterior is OVERWRITTEN into the positions

```


## Review

### 1. BLOCKERs

1. **Check 1 (`_stated_net_edge`) silently drops subtraction terms after any word/unit/paren, passing negative-EV theses (fail-open):**
   ```python
   for m in re.finditer(
           r"net edge[^\n=:]{0,40}?(?<![><])[:=]\s*([+-]?[\d.]+)"
           r"\s*c?((?:[ \t]*[-+][ \t]*[+-]?[\d.]+[ \t]*c?)*)",
           head, re.I):
   ```
   - `m.group(2)` stops as `""` the moment any word, slash-unit, `¢`, or paren follows the first term, returning `m.group(1)` alone:
     - `"Net edge = 5.0c gross - 7.5c fee = -2.5c"` -> returns **`+5.0`** (`PASS`).
     - `"Net edge: 5c/pair - 7c/pair = -2c/pair"` (cf. `c/pair` on line 784) -> returns **`+5.0`** (`PASS`).
     - `"Net edge: 5.0c (gross) - 7.5c (fees) = -2.5c"` or `"5.0¢ - 7.5¢ = -2.5¢"` -> returns **`+5.0`** (`PASS`).

2. **Markdown bold labels (`**Label:**`) fail in `parse_arming_bars` and `_stated_net_edge`, and can fall through to threshold numbers in prose (fail-open / false-fail):**
   ```python
   bars["paper_trades"] = _find_num([rf"paper trades?\s*:\s*{num}", ...], head)
   bars["signal_days"] = _find_num([rf"signal (?:data|days?)\s*:\s*{num}...", ...], head)
   bars["avg_edge"] = _find_num([r"average edge\s*[:=]\s*([+-]?[\d.]+)\s*c", ...], head)
   ```
   - Unlike `status_of` (line 430) and `_label_offset` (lines 650–658), `paper_trades`, `signal_days`, `avg_edge`, and `_stated_net_edge` do not allow `**` before/after `:`. Standard bullets like `- **Paper trades:** 15`, `- **Average edge:** +3.5c`, or `- **Net edge:** +3.5c` return `None`.
   - Worse, on `- **Net edge:** -2.5c (below net edge = 2.0c bar)`, `_stated_net_edge` fails on `:**`, advances `re.finditer` to `net edge = 2.0c`, and returns **`+2.0`** (`PASS`) on a `-2.5c` thesis.

3. **Check 1 (`signal_days`) parses ISO years (`2026-..`) and non-day units as signal days (fail-open on Bar 1):**
   ```python
   bars["signal_days"] = _find_num(
       [rf"signal (?:data|days?)\s*:\s*{num}\s*(?:(?:trading )?days?)?",
   ```
   - Because `(?:(?:trading )?days?)?` is optional, `"Signal data: 2026-11-01 to 2026-11-05 (4 days)"` captures `{num} = "2026"` -> `2026.0 >= 20`, passing Bar 1 on 4 days of data. `"Signal data: 24 hours"` similarly passes as `24.0` days.

4. **Check 1 (`_pnl_number` + `_norm_text`) can flip negative P&L / corrupt numbers via `"net"` preference and spaced em-dashes:**
   ```python
   return re.sub(r"(\s*)[–—](?=\s*\$?[\d])", _dash, s)
   ...
   for val, net_marked in cands:
       if net_marked:
           return _to_float(val)
   ```
   - In `_pnl_number`, any later candidate in the bullet near the word `"net"` overrides the primary stated figure: `- **Paper P&L:** -$2.00 (12 trades, +$0.50 net last week)` skips `note_paren` and returns **`+$0.50`** (`PASS`) instead of `-$2.00`.
   - In `_norm_text`, lookahead `(?=\s*\$?[\d])` treats spaced punctuation dashes (`" — 10"`) and unit ranges (`"2c – 4c"`, where `before[-1] == 'c'`) as unary minuses (`" - 10"`, `"2c - 4c"`). For example, `"net edge: 5.0c — 10 contracts"` becomes `"net edge: 5.0c - 10 contracts"` -> `_stated_net_edge` computes **`-5.0c`**.

5. **`_first_date` borrows `default_year` from unrelated dates in `text`, misclassifying the S-069 PMUS rebate window (`2026-11-21`..`2026-12-31`):**
   ```python
   for m in re.finditer(r"(20\d\d-\d\d-\d\d)", text):
       ...
       default_year = date.fromisoformat(m.group(1)).year
       break
   ...
   d = date(year or default_year, month, day)
   ```
   - A Nov/Dec 2027 thesis citing a 2026 baseline (`"Dec 10 CPI; calibrated since 2026-10-01"`) sets `default_year = 2026` and resolves `"Dec 10"` to `2026-12-10` — inside the expired 2026 rebate window, undercharging PMUS fees by **3.3x** (`0.02085` vs `0.0695`).
   - Conversely, `"Dec 20 entry for 2027-01-29 FOMC"` in Dec 2026 sets `default_year = 2027` and resolves `"Dec 20"` to `2027-12-20` (charging `0.0695` gross during the active rebate).

6. **`has_pmus_legs` misses cross-venue pairs and `polymarket_us` (fail-open), while false-positiving on Kalshi `@` prices:**
   ```python
   venue = r"\b(?:pmus|polymarket(?:\s+us)?)\b"
   ...
   if re.search(venue + r".{0,20}?@", header, re.I):
       return True
   kgap = r"(?:(?!\bkalshi\b)[^,;.\n]){0,40}?"
   if re.search(r"\b(?:buy|sell)\b" + kgap + venue, header, re.I):
       return True
   ```
   - **False negatives:** `"Buy Kalshi YES at 45c and PMUS NO at 50c"` returns `False` (`"kalshi"` blocks `kgap`, no second `buy`, no `@`). `"polymarket_us"` (in `VENUE_ALIASES`, line 215) fails `\b` after `polymarket` because `_` is `\w`. `"Leg 2 (PMUS): 10x NO at 50c"` also returns `False`.
   - **False positive:** `venue + r".{0,20}?@"` crosses `,` and `"kalshi"`, so `"vs PMUS, buy Kalshi @ 50c"` returns `True`, contradicting lines 593–595.

7. **Malformed `{thesis_id}_bayes_plan.json` silently skips Check 2 (`N/A`) or raises uncaught `ValueError`:**
   ```python
   try:
       plan = load_bayes_plan(thesis_id)
   except ValueError:
       return False
   ```
   - Contrary to the docstring (*"the bayes check fails on it separately"*), when status is `DRAFT` without `"probationary"` in the title/status, `is_probationary` returns `False` on malformed JSON, causing `check_bayes_math` (line 869) to return `N/A ("full-path thesis, no bayes plan")` instead of `FAIL`.
   - Conversely, when `"probationary"` *is* in the status/title, `load_bayes_plan(thesis_id)` on line 872 is unguarded by `try/except ValueError`.
   - Also on line 489, `re.match(r"(armed|settled|closed|live|graduated|paper)(?![\w-])", status)` rejects `"LIVE-ARMED"` (due to `-` failing `(?![\w-])`) and bolded `"**ARMED**"`, misclassifying graduated theses with a leftover plan file as probationary.

---

### 2. MINORs

- **Check 2 non-default prior justification (lines 888–900):** Error message requires `"a named empirical-Bayes justification"`, but `r"empirical\s+bayes|related\s+(thesis|theses|family|market)"` accepts bare `"empirical bayes"` with no thesis/source ID named, while substring `"unrelated" in note.lower()` rejects valid notes like `"Empirical Bayes from T-009 (excluding unrelated FOMC rows)"`.
- **`_num` exception contract (lines 204–211):** Docstring states `"Raises ValueError on bools and non-numerics"`, but `float(None)` / `float([])` raises `TypeError`.
- **Cached mutable dict in `_read_json` (lines 293–304):** `@lru_cache` returns the same `dict` instance across calls; any in-place mutation by a caller corrupts subsequent reads (e.g., in `--selftest`).
- **Observation arity in `_validate_bayes_plan` (lines 834–844):** `[x, s, extra]` passes validation (`o[0], o[1]`) and scalar observations default `s = 2.0`, but raw `obs` is passed unchanged to `bayes_arm.update_posterior(mu0, sig0, obs)`.

---

### 2b. PONYTAIL Pass

1. **BLOCKER-class complexity — 250+ lines of prose-NLP regexes for Check 1 / venue / dates (`_norm_text`, `_label_offset`, `_labelled_number`, `_pnl_number`, `parse_arming_bars`, `_stated_net_edge`, `has_pmus_legs`):**
   - Legacy theses are *already* exempted via `LEGACY_THESIS_IDS`. Post-revamp theses have no reason to permit dozen-way free-text variations (`"$1.00 gross, -$2.00 net"`, inline arithmetic chains, yearless dates) that directly caused BLOCKERs 1–6.
   - **Simpler alternative:** Require canonical `key: value` sub-bullets under `- **Arming bars:**` (or parse all header fields with one strict `bullet_field(head, label)` helper instead of four competing extractors `_find_num`, `_labelled_number`, `_pnl_number`, `_stated_net_edge`), cutting ~120 lines and closing the prose-fallthrough bugs.

2. **Dead code & fake backwards-compatibility in a new file:**
   - `is_legacy_armed(thesis_id, section=None)` (lines 462–468): unused `section=None` `"kept for call-site compatibility"` in a brand-new file. Delete the function and use `thesis_id in LEGACY_THESIS_IDS`.
   - `is_probationary` line 500: `return not re.match(r"(armed|settled|closed|live)(?![\w-])", status)` is unreachable for any match because line 489 already returned `False` on a strict superset; replace line 500 with `return True`.

3. **Redundant fee / JSONL wrappers:**
   - `kalshi_fee_cents`, `pmus_fee_cents`, `fee_cents`, `_price_int` (lines 193–195, 226–272): Kalshi `(7, 10**4)` and PMUS `(2085, 10**7)` / `(695, 10**6)` share the exact integer formula `(num * n * p * (100 - p) + den - 1) // den` (for `n >= 1, 0 < p < 100`, result is always `>= 1`, making `max(1, ...)` on line 258 dead). Collapse into `fee_cents` (~12 lines total).
   - `_jsonl_rows` and `_jsonl_problem` (lines 338–350): two 1-line tuple-index wrappers undo line 317's safety invariant (*"a caller can never read the rows without seeing the problem"*) — `journal_arming_rows` (line 699) immediately reads `_jsonl_rows(JOURNAL)` without checking `_jsonl_problem`! Delete both wrappers and unpack `rows, problem = _read_jsonl(path)` at call sites.

4. **Duplicated fee math, verdict parser, and lot accounting (lines 55–71):**
   - Duplicating `live_trade.py` / `pmus_pairs.py` / `second_opinion.py` logic leaves `live_trade.py`'s known 1c float `math.ceil` bug live on the money path while asserting a different rule here. Put pure, client-free fee/verdict/lot helpers in `sizing.py` (already imported here) or a pure `fees.py` module and import from both places.

---

### 3. Cannot Judge From Diff Alone

1. **Diff is truncated at line 910 of 1,185** (mid-`check_bayes_math`): the remainder of Check 2, all of Check 3 (`fee-math`), Check 4 (`cap-math` / open-lot reconstruction / `latest_cap_statement`), Check 5 (`redteam` / `_jsonl_problem(JOURNAL)` handling), Check 6 (`catalyst`), `_thesis_trade_date`, `run_gate`, CLI handling, and `--selftest` are missing from the prompt and could not be reviewed. Also cannot tell whether `timedelta`, `timezone`, `pmus_fee_coefficient`, `load_bayes_out`, `prose_verdict`, `all_sections`, `parse_month_day`, or `EVENT_KEYWORDS` are used after line 910 or are dead code.
2. **`bayes_arm.py` and `sizing.py` contracts:** cannot verify `bayes_arm.update_posterior` / `arm_check` signatures (e.g., whether scalar observations in `obs` are supported) or `PRIOR_MU` / `PRIOR_SIGMA`.
3. **Kalshi discounted/maker fee schedules:** `kalshi_fee_cents` hardcodes the standard `0.07` taker multiplier; cannot verify whether any theses trade discounted index brackets (`0.035`) or maker orders.

VERDICT: BLOCKER

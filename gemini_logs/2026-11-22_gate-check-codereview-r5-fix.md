# Code review — gate-check-codereview-r5-fix (2026-11-22)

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
diff --git a/home/hatch/workspace/kalshi-lab-tools/gate_check_r5_prefixed.py b/scanner/gate_check.py
index 8151114..c7f4f71 100644
--- a/home/hatch/workspace/kalshi-lab-tools/gate_check_r5_prefixed.py
+++ b/scanner/gate_check.py
@@ -84,11 +84,13 @@ iff no check FAILs.
 """
 import argparse
 import calendar
+import copy
 import json
 import math
 import re
 import sys
 from datetime import date, datetime, timedelta, timezone
+from decimal import Decimal, ROUND_CEILING
 from functools import lru_cache
 from pathlib import Path
 from zoneinfo import ZoneInfo
@@ -211,7 +213,8 @@ def _count_int(count):
 def _num(x):
     """float(x), but a bool is not a number: JSON `true` must not
     become a 1.0 price, prior, or portfolio (True == 1 in Python).
-    Raises ValueError on bools and non-numerics."""
+    Raises ValueError on bools; ValueError or TypeError on
+    non-numerics (float(None) is a TypeError)."""
     if isinstance(x, bool):
         raise ValueError(f"{x!r} is a bool, not a number")
     return float(x)
@@ -276,6 +279,25 @@ def fee_cents(count, price_c, venue, when=None):
     return kalshi_fee_cents(count, price_c)
 
 
+def _ceil_claim_cents(coef_s, count, p1s, p2s):
+    """Exact fee cents for a ceil(...) claim: ceil(coef*C*p1*p2*100).
+
+    Decimal from the raw strings: sub-cent PMUS prices (p1=0.025 is
+    2.5c) are exact here, where round(p1*100) banker's-rounds 2.5 to 2
+    and understates the fee. Whole-cent claims agree with the
+    integer-cent helpers exactly (including exact-integer fees).
+    A zero count or a zero/one price is not a trade: the integer
+    helpers reject them, so this does too."""
+    p1 = Decimal(p1s)
+    p2 = Decimal(p2s)
+    if count <= 0:
+        raise ValueError(f"ceil claim count {count} not > 0")
+    if not 0 < p1 < 1 or not 0 < p2 < 1:
+        raise ValueError(f"ceil claim price {p1s} outside (0, 1)")
+    return int((Decimal(coef_s) * count * p1 * p2 * 100)
+               .to_integral_value(rounding=ROUND_CEILING))
+
+
 class Check:
     """One gate-check result: name, expected, found, status."""
 
@@ -299,10 +321,9 @@ def _read_text(path):
 
 
 @lru_cache(maxsize=None)
-def _read_json(path):
-    """A JSON file as a dict. Malformed JSON or a non-object raises
-    ValueError (never a traceback): run_gate fails the dependent check
-    closed on it."""
+def _read_json_raw(path):
+    """Cached JSON parse (private): the returned dict is SHARED — never
+    hand it to a caller that might mutate it (see _read_json)."""
     try:
         data = json.loads(_read_text(path))
     except json.JSONDecodeError as e:
@@ -312,16 +333,18 @@ def _read_json(path):
     return data
 
 
+def _read_json(path):
+    """A JSON file as a dict (a fresh deep copy per call: the cached
+    object must never be mutated by a caller). Malformed JSON or a
+    non-object raises ValueError (never a traceback): run_gate fails
+    the dependent check closed on it."""
+    return copy.deepcopy(_read_json_raw(path))
+
+
 @lru_cache(maxsize=None)
-def _read_jsonl(path):
-    """JSONL rows as (rows_tuple, problem_or_None). Corrupt lines and
-    missing files are REPORTED, never silently skipped: a corrupt line
-    in the trade journal undercounts open lots, and a corrupt line in
-    the red-team journal can hide a KILL — the checks that depend on
-    the file must fail closed on it. A line that parses as valid JSON
-    but is not an object (null, 123, [...]) is corrupt too. The
-    problem travels WITH the rows (no module-global state), so a
-    caller can never read the rows without seeing the problem."""
+def _read_jsonl_raw(path):
+    """Cached JSONL parse (private): the returned row dicts are SHARED
+    — never hand them to a caller that might mutate them."""
     rows = []
     problems = []
     try:
@@ -345,6 +368,21 @@ def _read_jsonl(path):
     return tuple(rows), problem
 
 
+def _read_jsonl(path):
+    """JSONL rows as (rows_tuple, problem_or_None) — a fresh deep copy
+    of the rows per call (the cached objects must never be mutated).
+    Corrupt lines and missing files are REPORTED, never silently
+    skipped: a corrupt line in the trade journal undercounts open
+    lots, and a corrupt line in the red-team journal can hide a KILL
+    — the checks that depend on the file must fail closed on it. A
+    line that parses as valid JSON but is not an object (null, 123,
+    [...]) is corrupt too. The problem travels WITH the rows (no
+    module-global state), so a caller can never read the rows without
+    seeing the problem."""
+    rows, problem = _read_jsonl_raw(path)
+    return tuple(copy.deepcopy(r) for r in rows), problem
+
+
 def _jsonl_rows(path):
     """JSONL rows for a path (the cached _read_jsonl read). Rows alone
     do NOT carry the problem: a caller that depends on the file must
@@ -361,9 +399,12 @@ def _norm_text(s):
     """Normalise minus signs so a negative number never parses as
     positive. U+2212 (unicode minus) always becomes '-'. An en/em-dash
     becomes '-' only in unary-minus position: after start / ':' / '('
-    / '=', or spaced after a word ('net –$2.00'). A dash between two
-    numbers ('$2–$4', '$2 – $4') is a RANGE and keeps its dash, and
-    a dash attached to a word ('Paper P&L—$5.50') is punctuation."""
+    / '=', or spaced after a word AND followed by '$' ('net –$2.00').
+    A dash between two numbers ('$2–$4', '$2 – $4') is a RANGE and
+    keeps its dash, a dash attached to a word ('Paper P&L—$5.50') is
+    punctuation, and a spaced dash before a bare number ('5.0c — 10
+    contracts', '2c – 4c') is punctuation, not a minus: converting
+    it would invent a subtraction ('5.0c - 10 contracts' = -5.0c)."""
     s = str(s).replace("\u2212", "-")
 
     def _dash(m):
@@ -371,7 +412,12 @@ def _norm_text(s):
         if before and (before[-1].isdigit() or before[-1] == "$"):
             return m.group(0)  # range dash between numbers: keep
         if ws:
-            return ws + "-"  # spaced dash after a word: unary minus
+            # Spaced dash after a word: a minus only before a money
+            # figure ('net –$2.00'); before a bare number it is an
+            # aside or a unit range ('5.0c — 10 contracts').
+            if re.match(r"\s*\$", s[m.end():]):
+                return ws + "-"
+            return m.group(0)
         if not before or before[-1] in ":(=":
             return "-"  # attached dash at start / after : ( =
         return m.group(0)  # attached dash after a word: punctuation
@@ -474,15 +520,6 @@ LEGACY_THESIS_IDS = frozenset({
 })
 
 
-def is_legacy_armed(thesis_id, section=None):
-    """Already-armed/settled/closed thesis whose record predates the
-    2026-11-20 bars-as-numbers discipline: its pre-arming evidence
-    checks report N/A (retrospective only), never a pass. Membership
-    is the frozen set above, not a live inference. (section is kept
-    for call-site compatibility and ignored.)"""
-    return thesis_id in LEGACY_THESIS_IDS
-
-
 def is_probationary(section, thesis_id):
     """Probationary (SS2b) iff the status/title says so, or a bayes plan
     file exists for a thesis that has not graduated. A leftover plan
@@ -492,8 +529,12 @@ def is_probationary(section, thesis_id):
     probationary', 'non-probationary', 'ex-probationary') do not
     count: a thesis that GRADUATED from probationary takes the full
     path. A malformed plan file is not probationary evidence (the
-    bayes check fails on it separately); it must not raise here."""
-    status = status_of(section).lower()
+    bayes check fails on it separately); it must not raise here.
+    The status word is matched on a word boundary: 'LIVE-ARMED' and
+    a bolded '**ARMED**' are terminal states too (a hyphen after the
+    word does not un-match it), while 'lively' / 'paper-trading'
+    still do not match ('paper-trading' is a paper thesis)."""
+    status = status_of(section).lower().lstrip("*").strip()
     title = section.splitlines()[0].lower() if section.splitlines() else ""
     text = re.sub(r"(not|no longer|formerly|graduated from)\s+"
                   r"probationary", "", f"{status} {title}")
@@ -501,7 +542,7 @@ def is_probationary(section, thesis_id):
     if "probationary" in text:
         return True
     if re.match(r"(armed|settled|closed|live|graduated|paper)"
-                r"(?![\w-])", status):
+                r"(?!\w)", status):
         return False
     try:
         plan = load_bayes_plan(thesis_id)
@@ -509,7 +550,7 @@ def is_probationary(section, thesis_id):
         return False
     if plan is None:
         return False
-    return not re.match(r"(armed|settled|closed|live)(?![\w-])", status)
+    return True  # a plan exists and the status matched no terminal word
 
 
 def _month_day_matches(s):
@@ -608,8 +649,11 @@ def has_pmus_legs(header):
     thesis cross-checking PMUS, and 'Buy Kalshi YES at 45c and sell
     PMUS YES at 52c' IS a PMUS thesis (the 'sell PMUS' leg). A verb
     followed by 'kalshi' ('PMUS buy Kalshi YES') is a Kalshi leg,
-    not a PMUS one."""
-    venue = r"\b(?:pmus|polymarket(?:\s+us)?)\b"
+    not a PMUS one. A bare side + price after the venue ('PMUS NO at
+    50c', 'Leg 2 (PMUS): 10x NO at 50c') is a leg too: no verb, but a
+    side and a price in the same clause is a trade, not a mention
+    ('PMUS NO vote' has no price and does not match)."""
+    venue = r"\b(?:pmus|polymarket(?:[_\s]+us)?)\b"
     # Venue-first: verb in the same clause after the venue, followed
     # by its side ('PMUS — buy YES', 'Polymarket US: sell NO'). The
     # side requirement stops 'PMUS screen says sell' (a signal
@@ -623,8 +667,21 @@ def has_pmus_legs(header):
         if re.match(r"\s+kalshi\b", header[m.end():m.end() + 12], re.I):
             continue  # the verb is 'buy Kalshi ...'
         return True
-    # Venue adjacent to a price ('PMUS @ 45c').
-    if re.search(venue + r".{0,20}?@", header, re.I):
+    # Venue-first with a bare side + price ('PMUS NO at 50c', 'Leg 2
+    # (PMUS): 10x NO at 50c'). The 12-char label gap stops 'PMUS
+    # screen says sell NO'; the price requirement stops 'PMUS NO
+    # vote'; a 'kalshi' in the match is a Kalshi leg, not a PMUS one.
+    for m in re.finditer(
+            venue + r"[^,;.\n]{0,12}?(?:\d+\s*x\s+)?(?:YES|NO)\b"
+            r"[^,;.\n]{0,12}?(?:@|at)\s*\$?\d", header, re.I):
+        if "kalshi" in m.group(0).lower():
+            continue
+        return True
+    # Venue adjacent to a price ('PMUS @ 45c'). The gap may not cross
+    # a clause boundary (',', ';', '.') — 'vs PMUS, buy Kalshi @ 50c'
+    # is a Kalshi leg — and a 'kalshi' in the gap is one too.
+    m = re.search(venue + r"[^,;.\n]{0,20}?@", header, re.I)
+    if m and "kalshi" not in m.group(0).lower():
         return True
     # Action-then-venue: same clause, no 'kalshi' between verb and
     # venue.
@@ -648,8 +705,7 @@ def load_bayes_out(thesis_id):
     return _read_json(path)
 
 
-# (latest_cap_statement lives with check 4, below: it needs _bullets
-# and _bullet_date.)
+# (latest_cap_statement lives with check 4, below: it needs _bullets.)
 
 # ------------------------------------------------------- red-team parsing
 
@@ -815,8 +871,11 @@ def _pnl_number(head):
     (net)'); a number inside a note-paren ('(bar > $0.01 net)',
     '(+$2.00 net on winners)') is a threshold/note, never the value;
     a number followed by a range dash ('$2–$4', '$2 – $4') states no
-    single value. Among the remaining candidates, a number explicitly
-    marked 'net' wins, else the first one. The number pattern requires
+    single value. Among the remaining candidates, a number whose
+    immediately-preceding label is 'net' ('gross +$5.00, net -$2.00')
+    wins, else the first one: a trailing 'net' ('+$0.50 net last
+    week') is a qualifier on that week's figure, not the label of
+    the stated P&L. The number pattern requires
     a digit (a bare ',' is not a number)."""
     head = _norm_text(head)
     num = r"([+-]?\$?[\d,]*\d\.?\d*|\$[+-]?[\d,]*\d\.?\d*)"
@@ -840,7 +899,7 @@ def _pnl_number(head):
             if re.search(r"gross\s*[:=]?\s*$", before, re.I) \
                     or re.match(r"\s*\(?\s*gross\b", after, re.I):
                 continue  # gross figure, not the net P&L
-            net_marked = bool(re.search(r"net\b", before + " " + after,
+            net_marked = bool(re.search(r"net\s*[:=]?\s*$", before,
                                         re.I))
             cands.append((m.group(1), net_marked))
         for val, net_marked in cands:
@@ -869,18 +928,36 @@ def parse_arming_bars(section):
     trading days rolling window' in Mechanism prose do not pass bar 1.
     P&L and concentration are read from the bullet that LABELS them
     (a 'largest trade' mention inside an Invalidation rule, or a
-    threshold in parens, is not the stated value)."""
+    threshold in parens, is not the stated value). Labels may be
+    bolded ('- **Paper trades:** 15', '- **Paper trades**: 15'):
+    the '**' may sit on either side of the separator. Signal days
+    must be a count of days, not a date or another unit: 'Signal
+    data: 2026-11-01 to 2026-11-05 (4 days)' and 'Signal data: 24
+    hours' state no day count (a bare 4-digit year is not one
+    either)."""
     head = header_of(section)
     num = r"([+-]?\$?[\d,]*\d\.?\d*|\$[+-]?[\d,]*\d\.?\d*)"
+    bold = r"(?:\*\*)?"  # '**' may sit on either side of the separator
+    # A day count is not a date continuation ('2026-11-01'), not a
+    # non-day unit ('24 hours'), and not a bare year ('2026'). The
+    # terminator lookahead stops the number regex backtracking to a
+    # prefix ('202' of '2026-11-01', '2' of '24 hours') that would
+    # defeat the guards.
+    not_date = r"(?!\s*-\d)"
+    not_unit = r"(?!\s*(?:hours?|minutes?|seconds?|weeks?|months?|years?)\b)"
+    not_year = r"(?!(?:19|20)\d\d(?![\d,]))"
+    end = r"(?=\s|$|[,.;:)\n])"
     bars = {}
     bars["paper_trades"] = _find_num(
-        [rf"paper trades?\s*:\s*{num}",
-         rf"paper trades?\s*=\s*{num}",
+        [rf"paper trades?{bold}\s*:\s*{bold}\s*{not_year}{num}{end}",
+         rf"paper trades?{bold}\s*=\s*{bold}\s*{not_year}{num}{end}",
          rf"(?m)^\s*-\s*{num}\s+paper trades?\b"],
         head)
     bars["signal_days"] = _find_num(
-        [rf"signal (?:data|days?)\s*:\s*{num}\s*(?:(?:trading )?days?)?",
-         rf"signal (?:data|days?)\s*=\s*{num}\s*(?:(?:trading )?days?)?",
+        [rf"signal (?:data|days?){bold}\s*:\s*{bold}\s*{not_year}{num}"
+         rf"{not_date}{not_unit}\s*(?:(?:trading )?days?)?{end}",
+         rf"signal (?:data|days?){bold}\s*=\s*{bold}\s*{not_year}{num}"
+         rf"{not_date}{not_unit}\s*(?:(?:trading )?days?)?{end}",
          rf"(?m)^\s*-\s*{num}\s+trading days?\b"],
         head)
     bars["paper_pnl"] = _pnl_number(head)
@@ -888,8 +965,8 @@ def parse_arming_bars(section):
         head, ["concentration", "largest single trade", "largest trade"],
         r"([+-]?[\d.]+)\s*%")
     bars["avg_edge"] = _find_num(
-        [r"average edge\s*[:=]\s*([+-]?[\d.]+)\s*c",
-         r"avg\.?\s*edge\s*[:=]\s*([+-]?[\d.]+)\s*c"],
+        [rf"average edge{bold}\s*[:=]\s*{bold}\s*([+-]?[\d.]+)\s*c",
+         rf"avg\.?\s*edge{bold}\s*[:=]\s*{bold}\s*([+-]?[\d.]+)\s*c"],
         head)
     bars["mechanism"] = bool(re.search(
         r"^\s*-\s*\*\*(?:Mechanism|Hypothesis|Edge source)", head, re.M))
@@ -902,31 +979,52 @@ def _stated_net_edge(head):
     """The thesis's STATED net edge (a value, not the bar), computed
     from its own arithmetic: 'net edge: +15.9c', 'net edge =
     19.9 - 3 - 1 = 15.9c', 'net edge = 5.0c - 7.5c' (a subtraction =
-    -2.5c). The chain is N-term (2, 3, 4+ terms; per-term 'c' optional)
-    and the COMPUTED value is returned — a stated result that
-    disagrees with its own arithmetic ('5.0c - 3.0c - 4.0c = +2.0c')
-    is -2.0c, not +2.0c. 'net edge >= 2c' is the BAR, not a value: the
-    gap may not cross an '=' (so 'taker fee = 2c' later on the same
-    line cannot supply the value), and the '=' of '>=' is rejected by
-    the lookbehind. The chain's whitespace is [ \\t]* so it cannot
-    cross a newline into a following bullet ('- 5 contracts' is not a
-    term). Returns float or None."""
+    -2.5c). The chain is N-term (2, 3, 4+ terms; per-term 'c'/'¢'
+    optional) and the COMPUTED value is returned — a stated result
+    that disagrees with its own arithmetic ('5.0c - 3.0c - 4.0c =
+    +2.0c') is -2.0c, not +2.0c. Terms may carry words/units between
+    them ('5.0c gross - 7.5c fee', '5c/pair - 7c/pair', '5.0c (gross)
+    - 7.5c (fees)'), and the label may be bolded ('- **Net edge:**
+    -2.5c'). The chain stops at a second '=' (the stated result),
+    a clause boundary (',', ';', newline), or a gap containing a
+    digit ('- 10 contracts' is a count, not a term). 'net edge >= 2c'
+    is the BAR, not a value: '>'/'<' may not appear between the label
+    and its separator, and the '=' of '>=' is rejected. Returns float
+    or None."""
     head = _norm_text(head)
-    for m in re.finditer(
-            r"net edge[^\n=:]{0,40}?(?<![><])[:=]\s*([+-]?[\d.]+)"
-            r"\s*c?((?:[ \t]*[-+][ \t]*[+-]?[\d.]+[ \t]*c?)*)",
-            head, re.I):
+    label_re = re.compile(
+        r"net edge(?:\s*\*\*)?[^\n=:><]{0,40}?(?<![><])[:=]"
+        r"(?:\s*\*\*)?", re.I)
+    for lm in label_re.finditer(head):
+        # The expression runs to the first '=' (stated result),
+        # newline, ',' or ';' — never into the next clause.
+        tail = head[lm.end():]
+        expr = re.split(r"[=,\n;]", tail, maxsplit=1)[0]
+        fm = re.search(r"([+-]?[\d.]+)\s*(?:c|¢)?", expr)
+        if not fm:
+            continue
         try:
-            v = float(m.group(1))
-            for op, term in re.findall(r"([-+])[ \t]*([+-]?[\d.]+)",
-                                       m.group(2)):
-                t = float(term)
-                v = v + t if op == "+" else v - t
-            # Cent figure: round to 2dp (19.9-3-1 is 15.8999... in
-            # binary floating point, not 15.9).
-            return round(v, 2)
+            v = float(fm.group(1))
         except ValueError:
             continue
+        pos = fm.end()
+        while True:
+            tm = re.search(r"([+-])\s*([+-]?[\d.]+)\s*(?:c|¢)?",
+                           expr[pos:])
+            if not tm:
+                break
+            gap = expr[pos:pos + tm.start()]
+            if re.search(r"\d", gap):
+                break  # a digit in the gap: not a chain term
+            try:
+                t = float(tm.group(2))
+            except ValueError:
+                break
+            v = v + t if tm.group(1) == "+" else v - t
+            pos += tm.end()
+        # Cent figure: round to 2dp (19.9-3-1 is 15.8999... in
+        # binary floating point, not 15.9).
+        return round(v, 2)
     return None
 
 
@@ -941,7 +1039,7 @@ def check_arming_bars(thesis_id, section, probationary):
     # journal note is not this thesis's bars block).
     has_bars_block = bool(re.search(
         r"^\s*-\s*\*\*Arming bars", header_of(section), re.M))
-    if not has_bars_block and is_legacy_armed(thesis_id, section):
+    if not has_bars_block and thesis_id in LEGACY_THESIS_IDS:
         return Check("1. arming-bars",
                      "six SS2 bars stated with numbers",
                      f"LEGACY: armed pre-revamp (frozen legacy set), "
@@ -1054,6 +1152,14 @@ def _validate_bayes_plan(plan):
         for o in obs:
             try:
                 if isinstance(o, (tuple, list)):
+                    # Exactly [x, sigma]: a 3-element observation would
+                    # raise inside update_posterior's unpack — reject
+                    # it here with the cause, not via the recompute
+                    # catch.
+                    if len(o) != 2:
+                        problems.append(f"malformed observation {o!r} "
+                                        f"(expected [x, sigma])")
+                        continue
                     x, s = _num(o[0]), _num(o[1])
                 else:
                     x, s = _num(o), 2.0
@@ -1137,6 +1243,18 @@ def _resolve_plan_positions(plan, when):
 def check_bayes_math(thesis_id, section, probationary):
     """Check 2: SS2b inputs present; posterior math recomputed via bayes_arm."""
     if not probationary:
+        # A malformed plan file is not a full-path thesis: is_probationary
+        # swallows the parse error (it must not raise there), so a DRAFT
+        # with a broken plan would otherwise report N/A here instead
+        # of FAIL.
+        try:
+            load_bayes_plan(thesis_id)
+        except ValueError:
+            return Check("2. bayes-math",
+                         "bayes plan file parseable (a malformed plan "
+                         "is not a full-path thesis)",
+                         f"{thesis_id}_bayes_plan.json is malformed",
+                         "FAIL")
         return Check("2. bayes-math",
                      "SS2b posterior recomputed (probationary theses only)",
                      "full-path thesis, no bayes plan", "N/A")
@@ -1155,15 +1273,25 @@ def check_bayes_math(thesis_id, section, probationary):
     sig0 = _num(plan["prior"]["sigma"])
     if (mu0, sig0) != (bayes_arm.PRIOR_MU, bayes_arm.PRIOR_SIGMA):
         note = str(plan["prior"].get("note", ""))
-        # A justification must be POSITIVE: negations ('unrelated',
-        # 'no empirical', 'not empirical', 'without related', ...) all
-        # contain the keywords as substrings.
-        negated = any(b in note.lower() for b in (
-            "unrelated", "no empirical", "not empirical",
-            "without related", "no related", "not related"))
-        justified = bool(re.search(
+        # A justification must be POSITIVE and NAMED. A negation counts
+        # only when it modifies the justification itself ('no empirical
+        # Bayes', 'unrelated family'): a negation elsewhere in the
+        # note ('excluding unrelated FOMC rows') does not retract it.
+        # And a bare 'empirical bayes' with no source — a thesis /
+        # source id, or a named family / thesis / market / source —
+        # is not a named justification.
+        jm = re.search(
             r"empirical\s+bayes|related\s+(thesis|theses|family|market)",
-            note, re.I)) and not negated
+            note, re.I)
+        negated = bool(jm) and bool(re.search(
+            r"\b(no|not|without|unrelated|never|non)\b",
+            note[max(0, jm.start() - 30):jm.start()], re.I))
+        named = bool(jm) and (
+            jm.group(0).lower().startswith("related")
+            or re.search(r"\b[TSH]-\d+\b", note)
+            or re.search(r"\b(family|thesis|market|source)\b",
+                         note, re.I))
+        justified = bool(jm) and bool(named) and not negated
         if not justified:
             problems.append(
                 f"non-default prior N({mu0},{sig0}) without a named "
@@ -1238,6 +1366,10 @@ def check_bayes_math(thesis_id, section, probationary):
         return Check("2. bayes-math",
                      "bayes_out.json present and parseable",
                      str(e), "FAIL")
+    # Claim-vs-recompute tolerances, one table for both comparisons
+    # (bayes_out.json vs the thesis text, and the thesis text vs the
+    # recomputation): mean 0.05c, P 0.01, MC 0.01.
+    tols = {"mean": 0.05, "p": 0.01, "mc": 0.01}
     if out is not None:
         try:
             out_claimed = {
@@ -1258,22 +1390,17 @@ def check_bayes_math(thesis_id, section, probationary):
                              f"bayes_out.json {k}={v} is not finite",
                              "FAIL")
         for k, v in out_claimed.items():
-            if abs(v - claimed[k]) > {"mean": 0.05, "p": 0.01,
-                                      "mc": 0.01}[k]:
+            if abs(v - claimed[k]) > tols[k]:
                 return Check("2. bayes-math",
                              "bayes_out.json agrees with the thesis text",
                              f"bayes_out.json {k}={v} disagrees with "
                              f"thesis text {k}={claimed[k]}", "FAIL")
-    diffs = []
-    if abs(claimed["mean"] - recomputed["mean"]) > 0.05:
-        diffs.append(f"mean claimed {claimed['mean']}c recomputed "
-                     f"{recomputed['mean']}c")
-    if abs(claimed["p"] - recomputed["p"]) > 0.01:
-        diffs.append(f"P claimed {claimed['p']} recomputed "
-                     f"{recomputed['p']}")
-    if abs(claimed["mc"] - recomputed["mc"]) > 0.01:
-        diffs.append(f"MC claimed {claimed['mc']} recomputed "
-                     f"{recomputed['mc']}")
+    labels = {"mean": "mean", "p": "P", "mc": "MC"}
+    diffs = [f"{labels[k]} claimed {claimed[k]}"
+             f"{'c' if k == 'mean' else ''} recomputed {recomputed[k]}"
+             f"{'c' if k == 'mean' else ''}"
+             for k in ("mean", "p", "mc")
+             if abs(claimed[k] - recomputed[k]) > tols[k]]
     if diffs:
         return Check("2. bayes-math",
                      "recomputed posterior matches claimed numbers",
@@ -1347,7 +1474,7 @@ def _claim_venue(text, pos, header):
     cross-venue claim, while a PMUS-only bullet without a PMUS token
     is still priced PMUS)."""
     m = None
-    for vm in re.finditer(r"\b(pmus|polymarket(?:\s+us)?|kalshi)\b",
+    for vm in re.finditer(r"\b(pmus|polymarket(?:[_\s]+us)?|kalshi)\b",
                           text[:pos], re.I):
         m = vm
     if m:
@@ -1402,28 +1529,26 @@ def check_fee_math(thesis_id, section):
             return Check("3. fee-math",
                          "ceil claim's (p, 1-p) sum to 1",
                          f"claim has p={p1}, 1-p={p2}", "FAIL")
-        price_c = int(round(p1 * 100)) if p1 <= 1 else int(round(p1))
+        # Exact decimal fee (see _ceil_claim_cents): the integer-cent
+        # helpers cannot price a sub-cent PMUS tick, and rounding the
+        # price to whole cents first understates the fee. The regime
+        # (net vs gross) is the claimed coefficient here; the date
+        # regime is checked separately in (c) below.
         try:
-            if coef_s == "0.07":
-                got = kalshi_fee_cents(count, price_c)
-            elif coef_s == "0.02085":
-                # Net regime: verify the arithmetic under the claimed
-                # coefficient (the date regime is checked separately
-                # in (c) below); PMUS_REBATE_START is in-window.
-                got = pmus_fee_cents(count, price_c, PMUS_REBATE_START)
-            else:  # "0.0695": gross regime, day before the window.
-                got = pmus_fee_cents(count, price_c,
-                                     PMUS_REBATE_START - timedelta(days=1))
-        except ValueError as e:
+            got = _ceil_claim_cents(coef_s, count, m.group(3),
+                                    m.group(4))
+        except (ValueError, ArithmeticError) as e:
             return Check("3. fee-math",
                          "ceil claim's price/count valid",
                          str(e), "FAIL")
         if got != fee:
             return Check("3. fee-math",
-                         f"fee ceil({coef_s}*{count}*{price_c / 100}"
-                         f"*{1 - price_c / 100}) = {got}c",
+                         f"fee ceil({coef_s}*{count}*{m.group(3)}*"
+                         f"{m.group(4)}) = {got}c",
                          f"thesis claims {fee}c", "FAIL")
-        details.append(f"fee {fee}c at {price_c}c x{count} recomputes")
+        _pc = Decimal(m.group(3)) * 100
+        _ps = (f"{int(_pc)}c" if _pc == int(_pc) else m.group(3))
+        details.append(f"fee {fee}c at {_ps} x{count} recomputes")
         fee_verified = True
     # A symbolic formula mention ('ceil(0.07·p·(1-p))') is not a
     # claim; only a ceil mention WITH a claimed result on the same
@@ -1435,11 +1560,24 @@ def check_fee_math(thesis_id, section):
         # must sit right after the call's closing paren ('= 1c'), not
         # anywhere later on the line — a symbolic 'ceil(0.07·p·(1-p))'
         # mention followed later in the same bullet by 'price = 40c'
-        # is not a fee claim. (The first ')' closes the call when
-        # there are no nested parens; with nested parens — '(1-p)' —
-        # the tail after it is ')' or prose, never '= Nc'.) A negative
-        # claimed result ('= -1c') is a claim too.
-        close = section.find(")", m.start())
+        # is not a fee claim. The close is depth-counted: with nested
+        # parens the first ')' does NOT close the call, so a numeric
+        # '(1 - 0.40)' must not end the scan early — 'ceil(0.08 * 10 *
+        # 0.40 * (1 - 0.40)) = 1c' (wrong constant) is a claim and must
+        # fail. A negative claimed result ('= -1c') is a claim too.
+        depth = 0
+        close = -1
+        for i in range(m.start(), len(section)):
+            ch = section[i]
+            if ch == "(":
+                depth += 1
+            elif ch == ")":
+                depth -= 1
+                if depth == 0:
+                    close = i
+                    break
+            elif ch == "\n":
+                break  # the claim must sit on one line
         tail = section[close + 1:close + 21] if close >= 0 else ""
         if re.match(r"\s*=\s*-?[\d.]+\s*c", tail):
             line_end = section.find("\n", m.start())
@@ -1545,10 +1683,11 @@ def check_fee_math(thesis_id, section):
     # Maker/resting rows (marketable False) pay no taker fee and are
     # skipped, not verified. A row without est_fee_cents fails: its
     # fee is unverifiable.
-    if _jsonl_problem(TRADES):
+    trades_prob = _jsonl_problem(TRADES)
+    if trades_prob:
         return Check("3. fee-math",
                      "live_trades.jsonl readable without corrupt lines",
-                     _jsonl_problem(TRADES), "FAIL")
+                     trades_prob, "FAIL")
     n_verified, bad, skipped = 0, [], 0
     for row in _jsonl_rows(TRADES):
         if row.get("thesis") != thesis_id or row.get("kind") != "order":
@@ -1652,7 +1791,7 @@ def check_fee_math(thesis_id, section):
     else:
         details.append("PMUS N/A (no PMUS legs)")
     if not fee_verified and not pmus_ok:
-        if is_legacy_armed(thesis_id, section):
+        if thesis_id in LEGACY_THESIS_IDS:
             return Check("3. fee-math",
                          "fee math stated in thesis or present in journal",
                          "LEGACY: thesis never traded and states no fee "
@@ -1751,7 +1890,11 @@ def build_timeline(factors):
     open lots (for candidate bucketing). A lot closed to zero via
     orders resets its accumulated fees, and a lot flipped in one order
     keeps only the new direction's fee — a later reopened lot must not
-    inherit closed-direction fees.
+    inherit closed-direction fees. A partial close pro-rates the entry
+    fees to the contracts still open; the closing order's fee is
+    realised on the closed contracts, not open exposure (adding it to
+    the shrunk lot would charge 1 remaining contract the entry fees
+    of all 100 plus the exit fee of the 99 closed).
     Unparseable order rows, unknown actions, non-positive counts,
     non-finite prices, and missing/corrupt est_fee_cents on TAKER
     orders are ERRORS (returned, not dropped): hiding open risk is
@@ -1891,18 +2034,24 @@ def build_timeline(factors):
                 total = lot["qty"] * lot["avg_c"] + dq * price
                 lot["qty"] += dq
                 lot["avg_c"] = total / lot["qty"] if lot["qty"] else 0.0
+                fee_mode = "add"
             elif abs(dq) <= abs(lot["qty"]):
                 lot["qty"] += dq  # partial close keeps the lot average
+                fee_mode = "prorate"
             else:
                 lot["qty"] += dq  # flip: remainder opens at trade price
                 lot["avg_c"] = price
-            flipped = (prev_qty != 0 and lot["qty"] != 0
-                       and (prev_qty > 0) != (lot["qty"] > 0))
+                fee_mode = "flip"
             if lot["qty"] == 0:
                 lot["fees_c"] = 0.0
                 lot["avg_c"] = 0.0
-            elif flipped:
+            elif fee_mode == "flip":
                 lot["fees_c"] = fee  # only the new direction's fee
+            elif fee_mode == "prorate":
+                # Entry fees pro-rate to the contracts still open; the
+                # closing order's fee is realised, not open exposure.
+                lot["fees_c"] = (lot["fees_c"] * abs(lot["qty"])
+                                 / abs(prev_qty))
             else:
                 lot["fees_c"] += fee
         else:  # close_pnl flattens every side of that thesis/ticker
@@ -1956,13 +2105,13 @@ def _parse_planned_positions(section):
     'Do not BUY; SELL YES X at the 10c bid' is a SELL at 10c, not a
     BUY."""
     head = header_of(section)
-    m = re.search(r"≤\s*(\d+)\s*contracts per leg", head)
+    m = re.search(r"(?:≤|<=)\s*(\d+)\s*contracts per leg", head)
     if not m:
         m = re.search(r"(\d+)\s*contracts per leg", head)
     if not m:
         return None, None
     max_contracts = int(m.group(1))
-    mm = re.search(r"(?:≤|<=)\s*(\d+)\s*legs?\b", head)
+    mm = re.search(r"(?:≤|<=|max\s+)(\d+)\s*legs?\b", head)
     max_legs = int(mm.group(1)) if mm else None
     legs, seen = [], set()
 
@@ -2026,15 +2175,6 @@ def _parse_planned_positions(section):
     return (legs, max_legs) if legs else (None, None)
 
 
-def _bullet_date(bullet, default_year=None):
-    """First date in a bullet: the earliest-occurring ISO or 'Month D'
-    date in the bullet (an expiry later in the bullet must not outrank
-    the bullet's own leading date). Yearless dates take default_year
-    (the containing section's year) or the bullet's own year-bearing
-    date — never the wall clock. Else None."""
-    return _first_date(bullet, default_year)
-
-
 def latest_cap_statement(exclude_thesis=None):
     """Latest dated cap statement in OTHER thesis sections:
     'cap ... P% x/of $V.dd' (x, ×, *, or 'of'; '~$260' without cents
@@ -2059,7 +2199,7 @@ def latest_cap_statement(exclude_thesis=None):
                 pass
         for b in _bullets(section):
             for m in re.finditer(pat, b, re.I):
-                found.append((_bullet_date(b, sy), order,
+                found.append((_first_date(b, sy), order,
                               int(round(float(m.group(2).replace(",", ""))
                                         * 100)), tid))
                 order += 1
@@ -2072,12 +2212,14 @@ def latest_cap_statement(exclude_thesis=None):
 
 
 def _latest_trade_date():
+    # UTC-normalised via _parse_ts: a trade at 2026-10-30T21:00-04:00
+    # is 2026-10-31 in UTC, not 2026-10-30 (the lexical [:10] slice).
     latest = None
     for row in _jsonl_rows(TRADES):
-        try:
-            d = date.fromisoformat(str(row.get("ts", ""))[:10])
-        except ValueError:
+        dt, _has_time = _parse_ts(row.get("ts", ""))
+        if dt is None:
             continue
+        d = dt.date()
         latest = d if latest is None else max(latest, d)
     return latest
 
@@ -2143,8 +2285,7 @@ def _portfolio_cents(thesis_id, plan):
                           f"${plan_v / 100:.2f} vs {other_tid} "
                           f"${other_v / 100:.2f}")
         return plan_v, (f"plan ${plan_v / 100:.2f}, corroborated by "
-                        f"{other_tid} ${other_v / 100:.2f}"
-                        + (f" ({other_d})" if other_d else ""))
+                        f"{other_tid} ${other_v / 100:.2f} ({other_d})")
     if plan_v is not None:
         note = (f"plan ${plan_v / 100:.2f} (independent statement "
                 f"stale/undated, not used as corroboration)"
@@ -2162,17 +2303,17 @@ def _portfolio_cents(thesis_id, plan):
                              " (undated)")
                           + f", latest trade {latest_trade}")
         return other_v, (f"{other_tid} cap statement "
-                         f"${other_v / 100:.2f}"
-                         + (f" ({other_d})" if other_d else ""))
+                         f"${other_v / 100:.2f} ({other_d})")
     return None, "no portfolio value in plan or another thesis's cap statement"
 
 
 def check_cap_math(thesis_id, section, probationary):
     """Check 4: factor registry, caps from live portfolio, bucket math."""
-    if _jsonl_problem(TRADES):
+    trades_prob = _jsonl_problem(TRADES)
+    if trades_prob:
         return Check("4. cap-math",
                      "live_trades.jsonl readable without corrupt lines",
-                     _jsonl_problem(TRADES), "FAIL")
+                     trades_prob, "FAIL")
     factors = _read_json(FACTORS)
     entry = factors.get(thesis_id)
     if not isinstance(entry, dict) or not entry.get("factor"):
@@ -2243,7 +2384,7 @@ def check_cap_math(thesis_id, section, probationary):
                              "planned positions in the bayes plan "
                              "well-formed with verified fees",
                              "; ".join(pos_problems), "FAIL")
-        elif is_legacy_armed(thesis_id, section):
+        elif thesis_id in LEGACY_THESIS_IDS:
             planned = []  # retrospective: timeline path below, not a
             # $0 candidate pass — a closed thesis's live risk is what
             # the journal can verify.
@@ -2252,7 +2393,7 @@ def check_cap_math(thesis_id, section, probationary):
                          "planned positions present in the bayes plan",
                          "probationary thesis with no planned positions "
                          "in its bayes plan", "FAIL")
-    elif not is_legacy_armed(thesis_id, section):
+    elif not thesis_id in LEGACY_THESIS_IDS:
         planned, max_legs = _parse_planned_positions(section)
         if not planned:
             return Check("4. cap-math",
@@ -2273,7 +2414,12 @@ def check_cap_math(thesis_id, section, probationary):
         ml_c = _position_max_loss_cents(p, when)
         planned_sum_c += ml_c
         if p.get("name"):
-            key = (str(p["name"]), str(p.get("side", "yes")).lower())
+            # Tickers are case-insensitive identifiers: the thesis may
+            # write 'kxcpi-...' while the journal logs 'KXCPI-...'.
+            # Both sides of the dedup key are normalised, or the open
+            # lot is counted on top of the planned position.
+            key = (str(p["name"]).upper(),
+                   str(p.get("side", "yes")).lower())
             planned_by_key[key] = planned_by_key.get(key, 0.0) + ml_c
         elif ml_c > pos_cap_c + 1e-9:
             problems.append(f"planned unnamed {p.get('side', 'yes')} "
@@ -2291,11 +2437,14 @@ def check_cap_math(thesis_id, section, probationary):
         # oversize). Scanned in the header only (journal bullets must
         # not match), and each row is priced at ITS leg's venue — a
         # Kalshi row on a cross-venue thesis must not be validated
-        # against the lower PMUS fee.
+        # against the lower PMUS fee. Ask rows are BUYs (max loss
+        # n*ask+fee); bid rows are SELLs (max loss n*(100-bid)+fee) —
+        # a bid-only table must not escape the check.
         header = header_of(section)
         for bullet in _bullets(header):
-            for m in re.finditer(r"ask (\d+)c (?:→|->) (\d+) contracts?\b",
-                                 bullet):
+            for m in re.finditer(
+                    r"(ask|bid) (\d+)c (?:→|->) (\d+) contracts?\b",
+                    bullet):
                 # Each row is priced at ITS leg's venue: the nearest
                 # venue mention before the row in the bullet (a
                 # cross-venue single-bullet table prices each row at
@@ -2303,20 +2452,23 @@ def check_cap_math(thesis_id, section, probationary):
                 # (PMUS):** ask 50c -> 5 contracts') resolves PMUS
                 # from the header's single-venue fallback.
                 bvenue = _claim_venue(bullet, m.start(), header)
-                ask, n = int(m.group(1)), int(m.group(2))
+                is_bid = m.group(1).lower() == "bid"
+                px, n = int(m.group(2)), int(m.group(3))
                 try:
-                    true_fee = fee_cents(n, ask, bvenue, when)
+                    true_fee = fee_cents(n, px, bvenue, when)
                 except ValueError as e:
                     return Check("4. cap-math",
                                  "size-table fee computable",
                                  str(e), "FAIL")
-                if n * ask + true_fee > pos_cap_c + 1e-9:
+                ml_c = (n * (100 - px) + true_fee if is_bid
+                        else n * px + true_fee)
+                if ml_c > pos_cap_c + 1e-9:
                     return Check(
                         "4. cap-math",
-                        f"size table ask {ask}c -> {n} contracts fits cap "
-                        f"${pos_cap:.2f} at true per-order fee",
-                        f"{n} x {ask}c + fee {true_fee}c = "
-                        f"${(n * ask + true_fee) / 100:.2f} exceeds cap",
+                        f"size table {m.group(1)} {px}c -> {n} contracts "
+                        f"fits cap ${pos_cap:.2f} at true per-order fee",
+                        f"{'sell' if is_bid else 'buy'} {n} x {px}c + "
+                        f"fee {true_fee}c = ${ml_c / 100:.2f} exceeds cap",
                         "FAIL")
         details.append(f"planned legs sum ${planned_sum_c / 100:.2f} "
                        f"(each <= per-position cap ${pos_cap:.2f})")
@@ -2345,8 +2497,13 @@ def check_cap_math(thesis_id, section, probationary):
                 continue
             lot_ml = (sz.lot_max_loss_c(lot["qty"], lot["avg_c"])
                       + lot["fees_c"])
-            if th == thesis_id and (tk, s) in planned_by_key:
-                bucket_c += max(0.0, lot_ml - planned_by_key[(tk, s)])
+            # Same normalisation as the planned side of the key (see
+            # above): a lowercase ticker in the thesis must still
+            # dedup against the journal's uppercase ticker.
+            lk = ((str(tk).upper(), str(s).lower())
+                  if isinstance(tk, str) and isinstance(s, str) else None)
+            if th == thesis_id and lk is not None and lk in planned_by_key:
+                bucket_c += max(0.0, lot_ml - planned_by_key[lk])
             else:
                 bucket_c += lot_ml
         bucket = bucket_c / 100.0
@@ -2392,20 +2549,21 @@ def _transcript_matches_journal(transcript, journal_row):
     if not transcript or not isinstance(journal_row, dict):
         return False
     m = re.search(r"(\d{4}-\d{2}-\d{2})_(\d{2})(\d{2})(\d{2})",
-                  transcript)
+                  Path(transcript).name)
     if not m:
         return False
     try:
-        t_ts = datetime(int(m.group(1)[:4]), int(m.group(1)[5:7]),
-                        int(m.group(1)[8:10]), int(m.group(2)),
-                        int(m.group(3)), int(m.group(4)),
-                        tzinfo=timezone.utc)
+        t_ts = datetime.strptime(
+            m.group(0), "%Y-%m-%d_%H%M%S").replace(tzinfo=timezone.utc)
         j_ts = datetime.fromisoformat(
             str(journal_row.get("ts", "")).replace("Z", "+00:00"))
     except ValueError:
         return False
     if j_ts.tzinfo is None:
-        j_ts = j_ts.replace(tzinfo=timezone.utc)
+        # A naive journal timestamp is ambiguous: assuming UTC could
+        # match the wrong run (a local-time writer is 4-5h off) —
+        # fail closed instead.
+        return False
     return abs((t_ts - j_ts).total_seconds()) <= 300
 
 
@@ -2460,10 +2618,11 @@ def check_redteam(thesis_id, section, pre_redteam=False):
         return Check("5. redteam",
                      "arming-scope red-team verdict PASS + transcript",
                      "not yet run (pre-redteam mode)", "N/A")
-    if _jsonl_problem(JOURNAL):
+    journal_prob = _jsonl_problem(JOURNAL)
+    if journal_prob:
         return Check("5. redteam",
                      "second_opinion.jsonl readable without corrupt lines",
-                     _jsonl_problem(JOURNAL), "FAIL")
+                     journal_prob, "FAIL")
     recorded = _recorded_redteam_verdicts(section)
     journal = journal_arming_rows(thesis_id)
     journal_latest = None  # (verdict, via_json) of the LATEST arming row
@@ -2479,7 +2638,7 @@ def check_redteam(thesis_id, section, pre_redteam=False):
             else:
                 journal_undecidable = True
     if not recorded and journal_latest is None and not journal_undecidable:
-        if is_legacy_armed(thesis_id, section):
+        if thesis_id in LEGACY_THESIS_IDS:
             return Check("5. redteam",
                          "arming-scope red-team verdict PASS + transcript",
                          "LEGACY: armed pre-revamp (frozen legacy set), "
@@ -2686,8 +2845,9 @@ def check_catalyst(thesis_id, section):
 def run_gate(thesis_id, pre_redteam=False):
     """All six checks; a checker error fails its check closed (never a
     traceback, never a silent pass). The record load itself is inside
-    the guard too: a malformed bayes-plan JSON (raised inside
-    is_probationary) must not traceback either."""
+    the guard too: a malformed bayes-plan JSON must not traceback
+    either (is_probationary swallows it by design; check 2 fails on
+    a malformed plan file explicitly)."""
     try:
         section = thesis_section(thesis_id)
         probationary = is_probationary(section, thesis_id)
@@ -3024,6 +3184,59 @@ def selftest():
            "'Dec 4.5%' is a rate, not a date")
     expect(_first_date("Dec 25\u00a2 FOMC") is None,
            "'Dec 25\u00a2' is a price, not a date")
+    # --- Round-5 (Carbon r5) regressions: bold bar labels, net-edge
+    # chains with words/units, signal-day guards, P&L 'net' label,
+    # PMUS bare side+price / polymarket_us / clause-bound '@',
+    # LIVE-ARMED status, sub-cent ceil claims.
+    expect(parse_arming_bars(
+        "- **Paper trades:** 15")["paper_trades"] == 15.0,
+        "'- **Paper trades:** 15' must parse 15")
+    expect(parse_arming_bars(
+        "- **Signal days:** 24")["signal_days"] == 24.0,
+        "'- **Signal days:** 24' must parse 24")
+    expect(parse_arming_bars(
+        "- **Average edge:** +3.5c")["avg_edge"] == 3.5,
+        "'- **Average edge:** +3.5c' must parse 3.5")
+    expect(parse_arming_bars(
+        "- Signal data: 2026-11-01 to 2026-11-05 (4 days)"
+        )["signal_days"] is None,
+        "'Signal data: 2026-11-01...' must not parse 2026 as days")
+    expect(parse_arming_bars(
+        "- Signal data: 24 hours")["signal_days"] is None,
+        "'Signal data: 24 hours' must not parse as 24 days")
+    expect(parse_arming_bars(
+        "- **Paper P&L:** -$2.00 (12 trades, +$0.50 net last week)"
+        )["paper_pnl"] == -2.00,
+        "'-$2.00 (12 trades, +$0.50 net last week)' must parse -2.00")
+    expect(_stated_net_edge("Net edge = 5.0c gross - 7.5c fee = -2.5c")
+           == -2.5,
+           "'net edge = 5.0c gross - 7.5c fee' is -2.5c, not +5.0c")
+    expect(_stated_net_edge("Net edge: 5c/pair - 7c/pair = -2c/pair")
+           == -2.0,
+           "'net edge: 5c/pair - 7c/pair' is -2.0c, not +5.0c")
+    expect(_stated_net_edge(
+        "- **Net edge:** -2.5c (below net edge = 2.0c bar)") == -2.5,
+        "bold '- **Net edge:** -2.5c' must not fall through to the "
+        "2.0c bar")
+    expect(_stated_net_edge("net edge: 5.0c \u2014 10 contracts") == 5.0,
+           "'net edge: 5.0c \u2014 10 contracts' is 5.0c, not -5.0c")
+    expect(has_pmus_legs("Buy Kalshi YES at 45c and PMUS NO at 50c"),
+           "'PMUS NO at 50c' after a Kalshi leg is a PMUS leg")
+    expect(has_pmus_legs("Leg 2 (PMUS): 10x NO at 50c"),
+           "'Leg 2 (PMUS): 10x NO at 50c' is a PMUS leg")
+    expect(has_pmus_legs("polymarket_us: buy YES at 45c"),
+           "'polymarket_us: buy YES' is a PMUS leg")
+    expect(not has_pmus_legs("vs PMUS, buy Kalshi @ 50c"),
+           "'vs PMUS, buy Kalshi @ 50c' is a Kalshi leg, not PMUS")
+    expect(not is_probationary(
+        "## T-018\n- **Status:** LIVE-ARMED (2026-11-25)\n", "T-018"),
+        "'LIVE-ARMED' with a leftover plan file is not probationary")
+    expect(_ceil_claim_cents("0.02085", 100, "0.025", "0.975") == 6,
+           "sub-cent PMUS ceil claim (2.5c x100) must price 6c, not "
+           "the 5c from rounding to 2c")
+    expect(_ceil_claim_cents("0.07", 4, "0.50", "0.50") == 7
+           and kalshi_fee_cents(4, 50) == 7,
+           "exact-integer ceil claim must agree with the helper (7c)")
     # Probationary negations with a leftover plan file (T-018's plan
     # exists): a graduated status takes the full path.
     grad = ("## T-018\n- **Status:** Graduated from probationary "
@@ -3183,6 +3396,10 @@ def selftest():
     expect(not _transcript_matches_journal(
         "gemini_logs/redteam-T-018.md", {"ts": "2026-11-18T19:55:08Z"}),
         "a transcript without a timestamp cannot be tied to a run")
+    expect(not _transcript_matches_journal(
+        "gemini_logs/2026-11-18_195508_redteam-T-018.md",
+        {"ts": "2026-11-18T19:55:08"}),
+        "a naive journal timestamp cannot prove the run (fail closed)")
 
     # --- Frozen legacy set: pre-revamp armed/closed theses report N/A
     # (retrospective only) on checks 1/3/5; T-012's timeline risk still
@@ -3253,8 +3470,6 @@ def main():
     qualifier = ""
     if ok and all(c.status == "N/A" for c in results):
         qualifier = " (RETROSPECTIVE: all checks N/A, legacy record)"
-    elif ok and not any(c.status == "PASS" for c in results):
-        qualifier = " (no check passed)"
     print(f"OVERALL: {'PASS' if ok else 'FAIL'}"
           f"{' (PRE-REDTEAM)' if args.pre_redteam else ''}{qualifier} "
           f"({len(failed)} check(s) failed)")

```


## Review

### 1. BLOCKERs

* **Spaced en/em-dash before negative cent or unitless edge parses as positive:**
  ```python
  if ws:
      if re.match(r"\s*\$", s[m.end():]):
          return ws + "-"
      return m.group(0)
  ```
  In `_norm_text`, changing `ws + "-"` to only trigger before `$` causes spaced en/em-dashes before cent or bare figures—such as `Net edge: –2.5c`, `Average edge: –3.5c`, or `net –2.5c`—to leave the en/em-dash (`–`/`—`) intact. Downstream `_stated_net_edge` and `parse_arming_bars` skip past the un-normalized dash and match `2.5c` / `3.5c` as **positive** (+2.5c / +3.5c), silently inverting negative edges into passing positive ones. To distinguish `5.0c — 10 contracts` (binary punctuation after an operand) from `Net edge: –2.5c` (unary minus after `:` / `=` / label), check `before` for a preceding separator or non-number rather than requiring `$` after the dash.

* **Hyphenated word inside prose treated as subtraction in `_stated_net_edge`:**
  ```python
  while True:
      tm = re.search(r"([+-])\s*([+-]?[\d.]+)\s*(?:c|¢)?",
                     expr[pos:])
      if not tm:
          break
      gap = expr[pos:pos + tm.start()]
      if re.search(r"\d", gap):
          break  # a digit in the gap: not a chain term
  ```
  Because `tm` has no left-boundary guard against word characters, any hyphenated numeric modifier in trailing parentheticals or prose before `,`/`=`/`\n` is subtracted from net edge. For example:
  * `Net edge: 5.0c (post-fee 2-leg arb)` → `tm` matches `-2` inside `2-leg`? (`gap` has `2`, so `2-leg` breaks on `\d`, **but** `Net edge: 5.0c (T-2 settlement)` or `Net edge: 5.0c (non-0 maker rebate)` or `Net edge: 5.0c (sub-1c slip)` has no digit before `-`, so `-2` / `-0` / `-1` is subtracted from `5.0c`, yielding `3.0c` / `4.0c`!).
  Require `(?<!\w)` before `([+-])` (or require whitespace before binary `-` when `gap` is non-empty) and stop chain scanning at `(` unless parens are balanced.

* **Short sell fee on Kalshi/PMUS miscomputed at `100 - bid` vs `bid` (or vice versa) in size table:**
  ```python
  is_bid = m.group(1).lower() == "bid"
  px, n = int(m.group(2)), int(m.group(3))
  try:
      true_fee = fee_cents(n, px, bvenue, when)
  ```
  `kalshi_fee_cents` is symmetric around 50c (`p * (1 - p)`), so `px` vs `100 - px` happens to match for `0.07 * p * (1-p)`. **However**, verify whether PMUS (`pmus_fee_cents`) is symmetric in `p` vs `1-p` (on Polymarket/PMUS, selling YES at `bid` = buying NO at `100 - bid`, and if PMUS fees are proportional to notional/premium or asymmetric, `fee_cents(n, px, ...)` vs `fee_cents(n, 100 - px, ...)` will diverge). *(If `pmus_fee_cents` also uses `p*(1-p)`, downgrade to MINOR; see Section 3).*

---

### 2. MINORs

* **Non-default prior justification trivially bypassed in `check_bayes_math`:**
  ```python
  named = bool(jm) and (
      jm.group(0).lower().startswith("related")
      or re.search(r"\b[TSH]-\d+\b", note)
      or re.search(r"\b(family|thesis|market|source)\b",
                   note, re.I))
  ```
  Any note saying `"empirical bayes from related market"` or `"empirical bayes (no source, same market)"` (where `no` is >30 chars away or after `jm`) satisfies `named` without naming *which* thesis, family, or market, because the generic words `market` / `family` / `thesis` / `source` themselves satisfy `named`.
* **`_portfolio_cents` formatting when `other_d` is `None`:**
  ```python
  return other_v, (f"{other_tid} cap statement "
                   f"${other_v / 100:.2f} ({other_d})")
  ```
  Removed `if other_d else ""`. If `other_d` can still be `None` when `latest_trade is None` (no trades in journal yet), this now renders `(None)` in check output.
* **`not thesis_id in LEGACY_THESIS_IDS` (line 2396):** Idiomatic Python is `thesis_id not in LEGACY_THESIS_IDS` (consistent with lines 1042, 1794, 2387, 2641).
* **Hyphenated words in `is_probationary`:** Changing `(?![\w-])` to `(?!\w)` means `paper-only` or `live-test` matches `paper` / `live` and returns `False` (non-probationary) even if a bayes plan exists. Confirm `live-*` statuses cannot be probationary.

---

### 2b. PONYTAIL pass

* **`copy.deepcopy` on every `_read_json` / `_read_jsonl` call:**
  ```python
  def _read_json(path):
      return copy.deepcopy(_read_json_raw(path))
  ...
  def _read_jsonl(path):
      rows, problem = _read_jsonl_raw(path)
      return tuple(copy.deepcopy(r) for r in rows), problem
  ```
  `gate_check.py` is a read-only checker. Deep-copying the entire trade journal (`TRADES`) and red-team journal (`JOURNAL`) on every `_jsonl_rows` / `_jsonl_problem` call (each check calls BOTH `_jsonl_problem(TRADES)` and `_jsonl_rows(TRADES)`, deep-copying every row in `live_trades.jsonl` **twice per check** just to inspect `problem` on the first call!) adds helpers and quadratic-ish copy churn for hypothetical callers mutating dicts.
  *Simpler alternative:* At minimum, `_jsonl_problem(path)` should read `_read_jsonl_raw(path)[1]` without deep-copying all rows just to throw `rows` away; better yet, fix any mutating caller (if one even exists) instead of adding `_read_json_raw` / `_read_jsonl_raw` + `copy.deepcopy`.

* **Manual paren-depth loop in `check_fee_math` (lines 1568–1580):**
  13 lines of character-by-character paren counting to find `= Nc` on the same line. Since a `ceil(...)` claim sits on a single line, `line = section[m.start():section.find("\n", m.start())]` (handling `-1`) or matching `ceil\((?:[^()\n]|\([^()\n]*\))*\)` collapses lines 1568–1582 into a 2-line regex match.

---

### 3. Missing context (cannot judge from diff alone)

* **`pmus_fee_cents` implementation:** Not in diff hunk—needed to verify whether PMUS taker fees on a short/SELL at `bid` (`px`) equal `pmus_fee_cents(n, px, when)` or `pmus_fee_cents(n, 100 - px, when)`, and whether `_ceil_claim_cents` matches `pmus_fee_cents` rounding at exact integer boundaries.
* **`_parse_ts` implementation:** Called in `_latest_trade_date()` (`dt, _has_time = _parse_ts(...)`). Cannot verify from the diff alone how `_parse_ts` handles date-only strings (returning `date` vs `datetime`—calling `dt.date()` raises `AttributeError` if `_parse_ts` ever returns a `datetime.date`) or naive timestamps.
* **`_first_date` and `_find_num` implementations:** Needed to verify `_find_num` capture-group indexing with the newly added lookaheads in `parse_arming_bars`.

VERDICT: BLOCKER

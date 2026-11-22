# Code review — gate-check-codereview-r5-fix3 (2026-11-22)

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
diff --git a/tmp/r5fix2/base.py b/scanner/gate_check.py
index c7f4f71..d0c96e8 100644
--- a/tmp/r5fix2/base.py
+++ b/scanner/gate_check.py
@@ -398,13 +398,20 @@ def _jsonl_problem(path):
 def _norm_text(s):
     """Normalise minus signs so a negative number never parses as
     positive. U+2212 (unicode minus) always becomes '-'. An en/em-dash
-    becomes '-' only in unary-minus position: after start / ':' / '('
-    / '=', or spaced after a word AND followed by '$' ('net –$2.00').
-    A dash between two numbers ('$2–$4', '$2 – $4') is a RANGE and
-    keeps its dash, a dash attached to a word ('Paper P&L—$5.50') is
-    punctuation, and a spaced dash before a bare number ('5.0c — 10
-    contracts', '2c – 4c') is punctuation, not a minus: converting
-    it would invent a subtraction ('5.0c - 10 contracts' = -5.0c)."""
+    becomes '-' in unary-minus position: at start, after ':' / '(' /
+    '=', or spaced after a label/word and before a cent/money figure
+    ('Net edge: –2.5c', 'net –2.5c', 'net –$2.00'). A dash between
+    two numbers ('$2–$4', '$2 – $4') is a RANGE and keeps its dash,
+    a dash attached to a word ('Paper P&L—$5.50') is punctuation,
+    and a spaced dash before a COUNT ('5.0c — 10 contracts', '2c –
+    4c', 'Dec 10 — Jan 11', 'Jan — Feb 11') is punctuation, not a
+    minus: converting it would invent a subtraction ('5.0c - 10
+    contracts' = -5.0c). The discriminator is what FOLLOWS the
+    dash: a cent/money figure ('3.0c', '$2.00') is a minus, a count
+    ('10 contracts', '2x cap') or a date ('Jan 11') is an aside.
+    After an operand the dash is a minus only inside an equation
+    ('5.0c – 7.5c = -2.5c', where '=' follows in the clause); a
+    bare '2c – 4c' is a range."""
     s = str(s).replace("\u2212", "-")
 
     def _dash(m):
@@ -412,10 +419,29 @@ def _norm_text(s):
         if before and (before[-1].isdigit() or before[-1] == "$"):
             return m.group(0)  # range dash between numbers: keep
         if ws:
-            # Spaced dash after a word: a minus only before a money
-            # figure ('net –$2.00'); before a bare number it is an
-            # aside or a unit range ('5.0c — 10 contracts').
-            if re.match(r"\s*\$", s[m.end():]):
+            # Spaced dash. A money figure after the dash is a minus
+            # ('net –$2.00'); after a separator (':', '=', '(') it
+            # is a unary minus ('Net edge: –2.5c'). After an operand
+            # ('5.0c – 7.5c') it is a minus only inside an equation
+            # ('=' later in the clause); a bare '2c – 4c' is a
+            # range. After a word it is a minus before a cent/money
+            # figure ('gross – 3.0c') and an aside before a count
+            # ('(gross) – 10 contracts') or a date ('Jan — Feb 11').
+            after = s[m.end():]
+            if re.match(r"\s*\$", after):
+                return ws + "-"
+            if before and before[-1] in ":=(,":
+                return ws + "-"
+            if re.search(r"\d\s*(?:c|¢|%|contracts?|pairs?|legs?|"
+                         r"trades?)?\s*$", before):
+                clause = re.split(r"[\n,;]", after, maxsplit=1)[0]
+                if (re.match(r"\s*[+-]?[\d.]+\s*(?:c(?!\w)|cents?|¢)",
+                               after)
+                        and "=" in clause):
+                    return ws + "-"
+                return m.group(0)
+            if re.match(r"\s*[+-]?[\d.]+\s*(?:c(?!\w)|cents?|¢|%)",
+                          after):
                 return ws + "-"
             return m.group(0)
         if not before or before[-1] in ":(=":
@@ -975,6 +1001,78 @@ def parse_arming_bars(section):
     return bars
 
 
+def _chain_value(expr):
+    """Value of a 'first number + signed terms' fragment: '5.0c gross
+    - 7.5c fee' -> -2.5. A sign before '(' distributes over the whole
+    group ('5 - (2 + 1)' -> 2, not 5 - 2 + 1 = 4). A sign glued to a
+    word is a hyphen, not a term ('(T-2 settlement)' subtracts
+    nothing); only 'c'/'C' after a digit is a unit ('5.0c-7.5c' is a
+    subtraction, '2d-1' is an identifier). A digit in a gap ends the
+    chain. Returns None if no number is found."""
+    fm = re.search(r"([+-]?[\d.]+)\s*(?:c|¢)?", expr)
+    if not fm:
+        return None
+    # A leading number glued to a word is a hyphenated label, not a
+    # value ('(T-2 settlement)' states no edge).
+    if fm.start() > 0 and expr[fm.start() - 1].isalpha():
+        prev = expr[fm.start() - 2] if fm.start() >= 2 else ""
+        if not prev.isdigit():
+            return None
+    try:
+        v = float(fm.group(1))
+    except ValueError:
+        return None
+    pos = fm.end()
+    while True:
+        tm = re.search(r"([+-])\s*(\(+)?\s*([+-]?[\d.]+)"
+                       r"\s*(?:c|¢)?", expr[pos:])
+        if not tm:
+            break
+        gap = expr[pos:pos + tm.start()]
+        if re.search(r"\d", gap):
+            break  # a digit in the gap: not a chain term
+        # A sign glued to a word is a hyphen, not an operator:
+        # '(T-2 settlement)', '(non-0 maker rebate)', '(sub-1c
+        # slip)'. Only 'c'/'C' after a digit is a unit ('5.0c-7.5c'
+        # is a subtraction; '2d-1' is an identifier): skip the
+        # hyphenated word and keep scanning.
+        sign_i = pos + tm.start()
+        if sign_i > 0 and expr[sign_i - 1].isalpha():
+            prev = expr[sign_i - 2] if sign_i >= 2 else ""
+            if not (prev.isdigit() and expr[sign_i - 1] in "cC"):
+                pos += tm.end()
+                continue
+        if tm.group(2):
+            # Distribute the sign over the whole group: find the
+            # matching ')' (depth-counted) and sum the interior
+            # with the same rules (recursion handles nesting).
+            open_i = pos + tm.start() + tm.group(0).find("(")
+            depth, close_i = 0, None
+            for i in range(open_i, len(expr)):
+                if expr[i] == "(":
+                    depth += 1
+                elif expr[i] == ")":
+                    depth -= 1
+                    if depth == 0:
+                        close_i = i
+                        break
+            if close_i is None:
+                break
+            inner = _chain_value(expr[open_i + 1:close_i])
+            if inner is None:
+                break
+            v = v + inner if tm.group(1) == "+" else v - inner
+            pos = close_i + 1
+            continue
+        try:
+            t = float(tm.group(3))
+        except ValueError:
+            break
+        v = v + t if tm.group(1) == "+" else v - t
+        pos += tm.end()
+    return v
+
+
 def _stated_net_edge(head):
     """The thesis's STATED net edge (a value, not the bar), computed
     from its own arithmetic: 'net edge: +15.9c', 'net edge =
@@ -984,10 +1082,14 @@ def _stated_net_edge(head):
     that disagrees with its own arithmetic ('5.0c - 3.0c - 4.0c =
     +2.0c') is -2.0c, not +2.0c. Terms may carry words/units between
     them ('5.0c gross - 7.5c fee', '5c/pair - 7c/pair', '5.0c (gross)
-    - 7.5c (fees)'), and the label may be bolded ('- **Net edge:**
+    - 7.5c (fees)', '5.0c - (7.5c fee)'), and the label may be bolded
+    ('- **Net edge:**
     -2.5c'). The chain stops at a second '=' (the stated result),
     a clause boundary (',', ';', newline), or a gap containing a
-    digit ('- 10 contracts' is a count, not a term). 'net edge >= 2c'
+    digit ('- 10 contracts' is a count, not a term). A sign glued to
+    a word is a hyphen, not a term ('(T-2 settlement)' does not
+    subtract 2). A range ('2c – 4c') states no single edge and is
+    skipped. 'net edge >= 2c'
     is the BAR, not a value: '>'/'<' may not appear between the label
     and its separator, and the '=' of '>=' is rejected. Returns float
     or None."""
@@ -1000,28 +1102,16 @@ def _stated_net_edge(head):
         # newline, ',' or ';' — never into the next clause.
         tail = head[lm.end():]
         expr = re.split(r"[=,\n;]", tail, maxsplit=1)[0]
-        fm = re.search(r"([+-]?[\d.]+)\s*(?:c|¢)?", expr)
-        if not fm:
+        # A range ('net edge: 2c – 4c') states no single edge: the
+        # low end is not the stated value. (An aside count, '5.0c
+        # — 10 contracts', has no cent unit after the dash and is
+        # not a range.)
+        if re.search(r"[–—]\s*\$?\s*[+-]?[\d.]+\s*"
+                     r"(?:c(?!\w)|cents?|¢)", expr):
             continue
-        try:
-            v = float(fm.group(1))
-        except ValueError:
+        v = _chain_value(expr)
+        if v is None:
             continue
-        pos = fm.end()
-        while True:
-            tm = re.search(r"([+-])\s*([+-]?[\d.]+)\s*(?:c|¢)?",
-                           expr[pos:])
-            if not tm:
-                break
-            gap = expr[pos:pos + tm.start()]
-            if re.search(r"\d", gap):
-                break  # a digit in the gap: not a chain term
-            try:
-                t = float(tm.group(2))
-            except ValueError:
-                break
-            v = v + t if tm.group(1) == "+" else v - t
-            pos += tm.end()
         # Cent figure: round to 2dp (19.9-3-1 is 15.8999... in
         # binary floating point, not 15.9).
         return round(v, 2)
@@ -1278,8 +1368,12 @@ def check_bayes_math(thesis_id, section, probationary):
         # Bayes', 'unrelated family'): a negation elsewhere in the
         # note ('excluding unrelated FOMC rows') does not retract it.
         # And a bare 'empirical bayes' with no source — a thesis /
-        # source id, or a named family / thesis / market / source —
-        # is not a named justification.
+        # source id, or a QUALIFIED family / thesis / market / source
+        # ('CPI family', not 'no source' / 'same market' / 'a family'
+        # / 'without source') — is not a named justification. A
+        # bare 'related market' is not named either: it asserts
+        # relatedness without naming the source ('related family
+        # T-009' passes on the id).
         jm = re.search(
             r"empirical\s+bayes|related\s+(thesis|theses|family|market)",
             note, re.I)
@@ -1287,10 +1381,13 @@ def check_bayes_math(thesis_id, section, probationary):
             r"\b(no|not|without|unrelated|never|non)\b",
             note[max(0, jm.start() - 30):jm.start()], re.I))
         named = bool(jm) and (
-            jm.group(0).lower().startswith("related")
-            or re.search(r"\b[TSH]-\d+\b", note)
-            or re.search(r"\b(family|thesis|market|source)\b",
-                         note, re.I))
+            re.search(r"\b[TSH]-\d+\b", note)
+            or re.search(
+                r"\b(?!(?:a|an|the|this|that|these|those|from|"
+                r"without|with|no|same|any|unknown|unnamed|other|"
+                r"related|per|via|of|in|on|for|to|and|or)\b)"
+                r"\w+\s+(family|thesis|market|source)\b",
+                note, re.I))
         justified = bool(jm) and bool(named) and not negated
         if not justified:
             problems.append(
@@ -2393,7 +2490,7 @@ def check_cap_math(thesis_id, section, probationary):
                          "planned positions present in the bayes plan",
                          "probationary thesis with no planned positions "
                          "in its bayes plan", "FAIL")
-    elif not thesis_id in LEGACY_THESIS_IDS:
+    elif thesis_id not in LEGACY_THESIS_IDS:
         planned, max_legs = _parse_planned_positions(section)
         if not planned:
             return Check("4. cap-math",
@@ -3237,6 +3334,54 @@ def selftest():
     expect(_ceil_claim_cents("0.07", 4, "0.50", "0.50") == 7
            and kalshi_fee_cents(4, 50) == 7,
            "exact-integer ceil claim must agree with the helper (7c)")
+    # --- Fix-delta round 2 (Carbon r5-fix review): unary en/em-dash
+    # after a label is a minus (fail-open before: 'Net edge: –2.5c'
+    # parsed as +2.5c), while a spaced dash after an operand stays
+    # punctuation; hyphenated words are not chain terms.
+    expect(_stated_net_edge("Net edge: \u20132.5c") == -2.5,
+           "'Net edge: \u20132.5c' is -2.5c, not +2.5c")
+    expect(_stated_net_edge("Net edge: \u20142.5c") == -2.5,
+           "'Net edge: \u20142.5c' is -2.5c, not +2.5c")
+    expect(_norm_text("net \u20132.5c") == "net -2.5c",
+           "'net \u20132.5c' normalises to a minus")
+    expect(_norm_text("5.0c \u2014 10 contracts")
+           == "5.0c \u2014 10 contracts",
+           "'5.0c \u2014 10 contracts' keeps its dash (not a minus)")
+    expect(_stated_net_edge("Net edge: 5.0c (T-2 settlement)") == 5.0,
+           "'(T-2 settlement)' is a hyphen, not a -2c term")
+    expect(_stated_net_edge("Net edge: 5.0c (sub-1c slip)") == 5.0,
+           "'(sub-1c slip)' is a hyphen, not a -1c term")
+    expect(_stated_net_edge("Net edge: 5.0c - (7.5c fee)") == -2.5,
+           "'5.0c - (7.5c fee)' subtracts the parenthesised term")
+    expect(_stated_net_edge("Net edge: 5.0c\u22127.5c") == -2.5,
+           "unspaced unicode minus is still a subtraction")
+    expect(parse_arming_bars(
+        "- Average edge: \u20133.5c")["avg_edge"] == -3.5,
+        "'Average edge: \u20133.5c' parses -3.5")
+    # --- Fix-delta round 3 (Carbon r5-fix2 review): a sign before
+    # '(' distributes over the group; a spaced dash before a count
+    # stays punctuation; an en-dash subtraction inside an equation
+    # is a minus; a bare range states no single edge.
+    expect(_stated_net_edge("Net edge: 5.0c - (2.0c + 1.5c fees)")
+           == 1.5,
+           "'5.0c - (2.0c + 1.5c fees)' distributes to 1.5c")
+    expect(_stated_net_edge("Net edge: 5.0c - ((2.0c + 1.0c) fees)")
+           == 2.0,
+           "nested parens distribute too")
+    expect(_stated_net_edge(
+        "Net edge: 5.0c (gross) \u2013 10 contracts") == 5.0,
+        "'(gross) \u2013 10 contracts' is an aside, not -10c")
+    expect(_stated_net_edge("Net edge: 5.0c net \u2014 2x cap") == 5.0,
+           "'net \u2014 2x cap' is an aside, not -2c")
+    expect(_stated_net_edge("Net edge: 5.0c \u2013 7.5c = -2.5c")
+           == -2.5,
+           "an en-dash subtraction inside an equation is a minus")
+    expect(_stated_net_edge("net edge: 2c \u2013 4c") is None,
+           "a bare range '2c \u2013 4c' states no single edge")
+    expect(_stated_net_edge("Net edge: 5.0c (2d-1 settlement)") == 5.0,
+           "'2d-1' is an identifier, not a subtraction")
+    expect(_norm_text("Jan \u2014 Feb 11") == "Jan \u2014 Feb 11",
+           "'Jan \u2014 Feb 11' keeps its dash")
     # Probationary negations with a leftover plan file (T-018's plan
     # exists): a graduated status takes the full path.
     grad = ("## T-018\n- **Status:** Graduated from probationary "

```


## Review

### 1. BLOCKERs

* **Parenthesized leading groups fail to parse properly (fail-open / wrong math in `_chain_value`)**
  ```python
  +    fm = re.search(r"([+-]?[\d.]+)\s*(?:c|¢)?", expr)
  ...
  +    pos = fm.end()
  +    while True:
  +        tm = re.search(r"([+-])\s*(\(+)?\s*([+-]?[\d.]+)"
  ...
  +        if tm.group(2):
  ...
  +            open_i = pos + tm.start() + tm.group(0).find("(")
  ...
  +            if close_i is None:
  +                break
  ```
  Two bugs when an expression starts with `(` (including the nested case tested in `selftest`):
  1. `-(2.0c + 1.0c)`: `fm` skips `-(`, grabs `+2.0`, and computes `+2.0 + 1.0 = +3.0` instead of `-3.0` (sign flip!).
  2. `5.0c - ((2.0c - 1.0c) + 1.5c)`: On the recursive call `_chain_value("(2.0c - 1.0c) + 1.5c")`, `fm` ignores the leading `(` and matches `2.0c`. When `tm` matches `- 1.0c`, there is no `(`. `pos` advances past `1.0c`, ignoring the closing `)` in the next gap, and adds `+ 1.5c`. That works by accident for `+`, **but** for `5.0c - (-(2.0c - 1.0c) + 1.5c)` or `((2.0c + 1.0c) - (0.5c + 0.5c))` where `tm` hits `(` inside an unclosed leading `(`, `depth` counting only scans from `open_i` forward, or `fm` drops a leading `-(` sign. Specifically: `_stated_net_edge("Net edge: -(2.5c + 1.0c)")` returns **`+3.5`** instead of **`-3.5`**.

* **Unspaced unicode/en-dash subtraction with `$` or `%` silently drops the subtraction or flips sign**
  ```python
  +        if before and (before[-1].isdigit() or before[-1] == "$"):
  +            return m.group(0)  # range dash between numbers: keep
  ```
  and in `_chain_value`:
  ```python
  +        sign_i = pos + tm.start()
  +        if sign_i > 0 and expr[sign_i - 1].isalpha():
  +            prev = expr[sign_i - 2] if sign_i >= 2 else ""
  +            if not (prev.isdigit() and expr[sign_i - 1] in "cC"):
  +                pos += tm.end()
  +                continue
  ```
  1. `"5cents-7.5cents"` or `"5c gross-7.5c fee"` (unspaced hyphen/unicode-minus after a word): `expr[sign_i - 1]` is `'s'`, which is `isalpha()` and not in `"cC"`. `_chain_value` treats `-7.5` as a hyphenated label, skips it (`pos += tm.end()`), and returns **`+5.0`** instead of **`-2.5`**!
  2. `"Net edge: 5.0c–7.5c = -2.5c"` (unspaced en-dash in an equation, or after `c`): `ws` is empty (assuming `ws` is leading whitespace before the dash in `_norm_text`), `before[-1]` is `'c'`. Neither `if ws:` nor `before[-1] in ":(="` triggers, so `–` is kept, and `_stated_net_edge` sees a range `– 7.5c` and returns `None` instead of `-2.5` (or if followed by `$` without `c`, returns `+5.0`!).
  3. Dollar edges in `_chain_value`: `"Net edge: $0.05 - $0.08"` — `fm` grabs `0.05`. Next, `tm` searches ` - $0.08`: `([+-])\s*(\(+)?\s*([+-]?[\d.]+)` **fails to match** `- $0.08` because `$` sits between `-` and `0.08`! `tm` returns `None` (or matches a later term), so `_stated_net_edge("Net edge: $0.05 - $0.08")` returns **`+0.05`** instead of `-0.03` (sign flip on negative edge!).

* **Range check in `_stated_net_edge` misses ranges where only the second bound has the unit (`2 – 4c`) or uses `%` / `$`**
  Wait: for `"net edge: 2 – 4c"`, `_norm_text` runs first? Let's check: in `_norm_text("net edge: 2 – 4c")`: `before` ends in `2 ` (matches `\d\s*$`), `clause` has no `=`, so `_norm_text` keeps `–`. Then `_stated_net_edge` checks `r"[–—]\s*\$?\s*[+-]?[\d.]+\s*(?:c(?!\w)|cents?|¢)"` which matches `– 4c` and skips it. **However**, for `"Net edge: 2c – 4"` (unit on first number, omitted on second, e.g. `"2.0c – 4.0"` or `"$0.02 – $0.04"`): `_norm_text` keeps `–`, the range regex in `_stated_net_edge` fails to match because `4` / `$0.04` has no `c|cents|¢` suffix, and `_chain_value` parses the first number and stops at `4` (digit in gap or end), returning **`+2.0`** (or **`+0.02`**) for a range or `2.0c – -4.0c`! Even worse: `"Net edge: -4c – 2c"` matches, wait `"Net edge: -4 – -2"` -> `_norm_text` keeps `–`, `_stated_net_edge` range regex misses `-2` (no `c`), `_chain_value` sees `-4` then `-2` (gap is ` – `, no digit in gap!), and computes `-4 - 2 = -6`!

### 2. MINORs

* **Stopword list in `check_bayes_math` is easily bypassed by English verbs/adverbs/adjectives**
  ```python
  +            or re.search(
  +                r"\b(?!(?:a|an|the|this|that|these|those|from|"
  +                r"without|with|no|same|any|unknown|unnamed|other|"
  +                r"related|per|via|of|in|on|for|to|and|or)\b)"
  +                r"\w+\s+(family|thesis|market|source)\b",
  ```
  Phrases like `"empirical bayes using prior family"`, `"similar market"`, `"broad family"`, `"external source"`, `"single market"`, `"parent thesis"`, `"our thesis"` all match `\w+\s+(family|thesis|market|source)` without naming any concrete market/family.

* **`_chain_value` allows double signs in `tm` without parentheses (`5.0c - -2.5c` vs `5.0c + -2.5c`)**
  `tm` captures `group(1)` (`[+-]`) and `group(3)` (`[+-]?[\d.]+`). For `"5.0c - -2.5c"`, `group(1)` is `-`, `t = float("-2.5") = -2.5`, `v - t = 7.5` (correct math), **except** when `tm.group(2)` (`(`) is present: `"5.0c - (-2.5c + 1.0c)"` works (`fm` inside gets `-2.5`), whereas `"5.0c - -(2.5c + 1.0c)"` fails to match `(` in `group(2)` because the second `-` precedes `(`, so it skips `(` and mis-distributes the sign (`5.0 - 2.5 + 1.0 = 3.5` instead of `8.5`).

### 2b. PONYTAIL pass

* **PONYTAIL (BLOCKER-class: regex prose-math parser vs structured fields / strict grammar)**
  You are now on "Fix-delta round 3" of trying to teach regexes to distinguish English prose, dates (`Jan — Feb 11`), counts (`— 10 contracts`), identifiers (`2d-1`, `T-2`), ranges (`2c – 4c`), and nested parenthesized arithmetic (`5.0c - ((2.0c + 1.0c) fees)`) inside free-text Markdown fields. Every round adds 50+ lines of lookbehind/lookahead regex soup and introduces new fail-open edge cases (see BLOCKERs above: `-(2c + 1c)`, `$0.05 - $0.08`, `gross-7.5c`).
  **Simpler alternative:** Since `gate_check.py` is an internal gate validator on your own thesis documents, **fail closed on ambiguous syntax** instead of guessing prose intent:
  1. Require `Net edge:` in thesis docs to be a plain numeric value in cents (e.g., `Net edge: -2.5c` or `Net edge: +1.5c = 5.0c - 3.5c` with strict `<num>c [+-] <num>c` tokens), and **return a `FAIL` check** if `Net edge:` contains unparseable characters, en/em-dashes without spaces, ranges, or prose inside arithmetic—rather than silently returning `None` or skipping terms.
  2. If arithmetic evaluation must stay, strip allowed unit/annotation suffixes first (e.g., `\([A-Za-z][^)]*\)` for non-numeric parenthetical notes like `(T-2 settlement)` or `(gross)`), tokenize strictly, and use `ast.parse(..., mode='eval')` walking only `Constant`, `UnaryOp(UAdd/USub)`, and `BinOp(Add/Sub)`—about 20 lines of deterministic AST walking instead of 72 lines of `_chain_value` regexes + 30 lines of `_norm_text` context-sensitive dash heuristics.

### 3. Missing context

* Definition of `m` (the regex driving `_dash(m)` in `_norm_text` around line 410) is outside the diff context—specifically what `before` and `ws` capture, and whether `_norm_text` runs on `head` before `_stated_net_edge` is called in production (as opposed to `selftest` calling `_stated_net_edge` directly on raw `\u2013` strings—wait: `selftest` calls `_stated_net_edge("Net edge: \u20132.5c")` directly and expects `-2.5`, implying `_stated_net_edge` calls `_norm_text` in lines 993–999 just outside the diff hunk).
* Callers of `_stated_net_edge`: whether returning `None` on a range (`net edge: 2c – 4c`) fails closed (triggers a gate `FAIL` downstream for missing stated net edge) or fails open (skips the net-edge consistency check). If `None` skips the check, skipping ranges is a fail-open BLOCKER.

VERDICT: BLOCKER

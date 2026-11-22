# Code review — gate-check-codereview-r5-fix2 (2026-11-22)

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
index c7f4f71..94a86ff 100644
--- a/tmp/r5fix2/base.py
+++ b/scanner/gate_check.py
@@ -398,13 +398,16 @@ def _jsonl_problem(path):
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
+    '=', or spaced after a label/word ('Net edge: –2.5c', 'net
+    –2.5c'). A dash between two numbers ('$2–$4', '$2 – $4') is a
+    RANGE and keeps its dash, a dash attached to a word
+    ('Paper P&L—$5.50') is punctuation, and a spaced dash after an
+    operand ('5.0c — 10 contracts', '2c – 4c', 'Dec 10 — Jan 11') is
+    punctuation, not a minus: converting it would invent a
+    subtraction ('5.0c - 10 contracts' = -5.0c). The operand test is
+    a trailing number (with an optional unit): 'net –2.5c' has no
+    trailing number, so it is a minus."""
     s = str(s).replace("\u2212", "-")
 
     def _dash(m):
@@ -412,12 +415,16 @@ def _norm_text(s):
         if before and (before[-1].isdigit() or before[-1] == "$"):
             return m.group(0)  # range dash between numbers: keep
         if ws:
-            # Spaced dash after a word: a minus only before a money
-            # figure ('net –$2.00'); before a bare number it is an
-            # aside or a unit range ('5.0c — 10 contracts').
+            # Spaced dash: a minus before a money figure ('net
+            # –$2.00') or after a label ('Net edge: –2.5c'); after
+            # an operand ('5.0c — 10 contracts') it is an aside or
+            # a unit range.
             if re.match(r"\s*\$", s[m.end():]):
                 return ws + "-"
-            return m.group(0)
+            if re.search(r"\d\s*(?:c|¢|%|contracts?|pairs?|legs?|"
+                         r"trades?)?\s*$", before):
+                return m.group(0)
+            return ws + "-"
         if not before or before[-1] in ":(=":
             return "-"  # attached dash at start / after : ( =
         return m.group(0)  # attached dash after a word: punctuation
@@ -984,10 +991,13 @@ def _stated_net_edge(head):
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
+    subtract 2). 'net edge >= 2c'
     is the BAR, not a value: '>'/'<' may not appear between the label
     and its separator, and the '=' of '>=' is rejected. Returns float
     or None."""
@@ -1009,13 +1019,24 @@ def _stated_net_edge(head):
             continue
         pos = fm.end()
         while True:
-            tm = re.search(r"([+-])\s*([+-]?[\d.]+)\s*(?:c|¢)?",
-                           expr[pos:])
+            tm = re.search(r"([+-])\s*\(?\s*([+-]?[\d.]+)"
+                           r"\s*(?:c|¢)?", expr[pos:])
             if not tm:
                 break
             gap = expr[pos:pos + tm.start()]
             if re.search(r"\d", gap):
                 break  # a digit in the gap: not a chain term
+            # A sign glued to a word is a hyphen, not an operator:
+            # '(T-2 settlement)', '(non-0 maker rebate)', '(sub-1c
+            # slip)'. A unit letter after a digit IS an operator
+            # ('5.0c-7.5c' — the 'c' is a unit, not a word): skip
+            # the hyphenated word and keep scanning.
+            sign_i = pos + tm.start()
+            if sign_i > 0 and expr[sign_i - 1].isalpha():
+                prev = expr[sign_i - 2] if sign_i >= 2 else ""
+                if not prev.isdigit():
+                    pos += tm.end()
+                    continue
             try:
                 t = float(tm.group(2))
             except ValueError:
@@ -1278,8 +1299,9 @@ def check_bayes_math(thesis_id, section, probationary):
         # Bayes', 'unrelated family'): a negation elsewhere in the
         # note ('excluding unrelated FOMC rows') does not retract it.
         # And a bare 'empirical bayes' with no source — a thesis /
-        # source id, or a named family / thesis / market / source —
-        # is not a named justification.
+        # source id, or a QUALIFIED family / thesis / market / source
+        # ('CPI family', not 'no source' / 'same market' / 'related
+        # market') — is not a named justification.
         jm = re.search(
             r"empirical\s+bayes|related\s+(thesis|theses|family|market)",
             note, re.I)
@@ -1289,8 +1311,10 @@ def check_bayes_math(thesis_id, section, probationary):
         named = bool(jm) and (
             jm.group(0).lower().startswith("related")
             or re.search(r"\b[TSH]-\d+\b", note)
-            or re.search(r"\b(family|thesis|market|source)\b",
-                         note, re.I))
+            or re.search(
+                r"\b(?!no\b|same\b|any\b|unknown\b|unnamed\b"
+                r"|other\b|related\b)\w+\s+"
+                r"(family|thesis|market|source)\b", note, re.I))
         justified = bool(jm) and bool(named) and not negated
         if not justified:
             problems.append(
@@ -2393,7 +2417,7 @@ def check_cap_math(thesis_id, section, probationary):
                          "planned positions present in the bayes plan",
                          "probationary thesis with no planned positions "
                          "in its bayes plan", "FAIL")
-    elif not thesis_id in LEGACY_THESIS_IDS:
+    elif thesis_id not in LEGACY_THESIS_IDS:
         planned, max_legs = _parse_planned_positions(section)
         if not planned:
             return Check("4. cap-math",
@@ -3237,6 +3261,30 @@ def selftest():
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
     # Probationary negations with a leftover plan file (T-018's plan
     # exists): a graduated status takes the full path.
     grad = ("## T-018\n- **Status:** Graduated from probationary "

```


## Review

**1. BLOCKERs**

* **Parenthesised sum/difference in `_stated_net_edge` evaluates with wrong signs (silent wrong net-edge number).**
  ```python
  tm = re.search(r"([+-])\s*\(?\s*([+-]?[\d.]+)"
                 r"\s*(?:c|¢)?", expr[pos:])
  ```
  Adding `\(?` lets `- (a + b)` parse as `- a + b` instead of `- a - b`. For example, `"Net edge: 5.0c - (2.0c + 1.5c fees)"` has a true net edge of `+1.5c`, which previously stopped at `(` (returning `5.0c` or letting downstream checks catch it) or didn't match `- (`, whereas now it evaluates `5.0 - 2.0 + 1.5 = +4.5c` — inflating the computed net edge by `3.0c` and potentially passing a failing thesis through the gate. Either distribute the sign across `(...)` up to the matching `)` or only match `(` if no `+`/`-` appears before the closing `)`.

* **Spaced en/em-dash aside before a positive number turns into a subtraction in `_norm_text` / `_stated_net_edge`.**
  ```python
  if re.search(r"\d\s*(?:c|¢|%|contracts?|pairs?|legs?|"
               r"trades?)?\s*$", before):
      return m.group(0)
  return ws + "-"
  ```
  When `before` ends with a word instead of one of those seven units—e.g. `"Net edge: 5.0c gross – 3.0c after fees"` or `"Net edge: 5.0c (gross) – 10 contracts"` or `"5.0c net — 2x cap"`—`before` ends in `gross` / `)` / `net`, so `_norm_text` now converts `–` / `—` to `-`. `_stated_net_edge` then subtracts the following number (`5.0 - 3.0 = 2.0c` or `5.0 - 10 = -5.0c`), violating the docstring's own guarantee (*"converting it would invent a subtraction"*). And if an actual subtraction is written with an en-dash and a unit on the left (`"5.0c – 7.5c = -2.5c"`), the regex *keeps* `–`, so `_stated_net_edge` drops the `- 7.5c` term and returns `+5.0c` instead of `-2.5c`!

**2. MINORs**

* **Alphanumeric identifier with digit before hyphen is treated as subtraction in `_stated_net_edge`:**
  ```python
  if sign_i > 0 and expr[sign_i - 1].isalpha():
      prev = expr[sign_i - 2] if sign_i >= 2 else ""
      if not prev.isdigit():
          pos += tm.end()
          continue
  ```
  Only `'c'` (cents) is a single-letter unit after a digit here; allowing *any* `isalpha()` after a digit means `"5.0c (2d-1 settlement)"` or `"5.0c (Q1a-2)"` (if the digit is at `fm.end()` or similar, though `gap` digit check catches inner digits, an initial term like `5d-2` if matched would subtract 2). Tightening `not prev.isdigit()` to `not (prev.isdigit() and expr[sign_i - 1] in "cC")` matches the comment (*"the 'c' is a unit"*).
* **`check_bayes_math` stoplist is trivial to bypass with articles/prepositions:**
  ```python
  r"\b(?!no\b|same\b|any\b|unknown\b|unnamed\b"
  r"|other\b|related\b)\w+\s+"
  r"(family|thesis|market|source)\b"
  ```
  Phrases like `"a family"`, `"the market"`, `"this thesis"`, `"from source"`, `"without source"` all match `\w+\s+source` and pass `named = True` on `"empirical bayes without source"`.
* **Comment vs. test mismatch in `_norm_text`:** Docstring says `'Dec 10 — Jan 11'` is preserved by the operand test, which happens to work (`10` is a trailing digit), though `'Jan — Feb 11'` will become `'Jan - Feb 11'`.

**2b. PONYTAIL pass**

* **PONYTAIL:** In `check_bayes_math`, line 1310:
  `jm.group(0).lower().startswith("related")` makes `"related"` in the negative lookahead on line 1316 (`|related\b`) dead for `related (thesis|family|market)` (already short-circuited True on line 1310, which also contradicts the new comment on line 1303 claiming `'related market'` is *"not a named justification"*!). Decide whether `"related market"` is valid or not; right now line 1306+1310 accepts it while line 1303+1316 tries to reject it.

**3. Missing context**

* Cannot see the regex producing `m` (`before`, `ws`) in `_norm_text` (lines ~405–414) or how `fm` and `expr` are constructed and accumulated in `_stated_net_edge` (lines ~995–1045).
* Cannot see downstream callers of `_norm_text` beyond `_stated_net_edge` and `parse_arming_bars` to know what other prose patterns get fed into it.

VERDICT: BLOCKER

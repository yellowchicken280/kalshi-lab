# Code review — gate-check-codereview-r5-fix8 (2026-11-22)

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
diff --git a/tmp/r5fix2/base_fix7.py b/scanner/gate_check.py
index ebce70f..a25a1b3 100644
--- a/tmp/r5fix2/base_fix7.py
+++ b/scanner/gate_check.py
@@ -1023,28 +1023,27 @@ def _matching_paren(s, open_i):
 
 
 def _chain_value(expr):
-    """Value of a 'first number + signed terms' fragment: '5.0c gross
-    - 7.5c fee' -> -2.5. Returns (value, all_dollar): all_dollar is
-    True only when EVERY parsed term was dollar-denominated ('$0.05
-    - $0.08' -> (-0.03, True); a '$' inside an annotation that was
-    never parsed ('5.0 - 2.5 ($100 notional)') does not count — the
-    caller converts dollars to cents only on parsed terms, so a
-    fully parenthesised dollar expression ('($0.05 - $0.02)') still
-    converts, while a mixed '5.0 - $0.03' (a bare term plus a dollar
-    term) does not get 100x-inflated. A sign before '(' distributes over the whole group
-    ('5 - (2 + 1)' -> 2, not 5 - 2 + 1 = 4), including a LEADING
-    group ('-(2.5c + 1.0c)' -> -3.5; a leading annotation group
-    ('(gross) 5.0c') is skipped and the rest is parsed, with a
-    leading sign applied to the rest's FIRST term only ('-(fee)
-    2.0c + 5.0c' -> +3.0, not -7.0). A double sign flips ('5 -
-    -2.5' -> 7.5, '5 - -(2 + 1)' -> 8.5). A sign glued to a word is
-    a hyphen, not a term ('(T-2 settlement)' subtracts nothing);
-    only 'c'/'C' after a digit is a unit ('5.0c-7.5c' is a
-    subtraction, '2d-1' is an identifier) — except a VALUE word
-    ('gross', 'net', 'fee', 'cent', 'cost', 'loss' and plurals):
-    '5c gross-7.5c' is a spaceless subtraction. A digit in a gap
-    ends the chain; an unclosed or unparseable group fails closed
-    (None). Returns (None, False) if no number is found.
+    """Value in CENTS of a 'first number + signed terms' fragment:
+    '5.0c gross - 7.5c fee' -> -2.5. A '$' figure converts to cents
+    AT ITS OWN TERM ('$0.05 - $0.08' -> -3.0; '5.0 - $0.03' -> 2.0,
+    not 4.97 and not 497.0), so a '$' inside an annotation that was
+    never parsed ('5.0 - 2.5 ($100 notional)') does not convert
+    anything, and a fully parenthesised dollar expression
+    ('($0.05 - $0.02)') still converts. A sign before '('
+    distributes over the whole group ('5 - (2 + 1)' -> 2, not
+    5 - 2 + 1 = 4), including a LEADING group ('-(2.5c + 1.0c)' ->
+    -3.5; a leading annotation group ('(gross) 5.0c') is skipped and
+    the rest is parsed, with a leading sign applied to the rest's
+    FIRST term only ('-(fee) 2.0c + 5.0c' -> +3.0, not -7.0). A
+    double sign flips ('5 - -2.5' -> 7.5, '5 - -(2 + 1)' -> 8.5). A
+    sign glued to a word is a hyphen, not a term ('(T-2 settlement)'
+    subtracts nothing); only 'c'/'C' after a digit is a unit
+    ('5.0c-7.5c' is a subtraction, '2d-1' is an identifier) —
+    except a VALUE word ('gross', 'net', 'fee', 'cent', 'cost',
+    'loss' and plurals): '5c gross-7.5c' is a spaceless
+    subtraction. A digit in a gap ends the chain; an unclosed or
+    unparseable group fails closed (None). Returns None if no number
+    is found.
 
     The term loop is a small hand scanner, not one regex: a single
     term regex cannot match '- (-(2 + 1))' — the sign, the second
@@ -1060,8 +1059,8 @@ def _chain_value(expr):
         open_i = m0.start(2)
         close_i = _matching_paren(expr, open_i)
         if close_i is None:
-            return None, False  # unclosed group: no value
-        inner, inner_dollar = _chain_value(expr[open_i + 1:close_i])
+            return None  # unclosed group: no value
+        inner = _chain_value(expr[open_i + 1:close_i])
         if inner is None:
             # Annotation group ('(gross) 5.0c', '(T-2 settlement)
             # 5.0c'): skip it and parse the rest — but the leading
@@ -1075,25 +1074,25 @@ def _chain_value(expr):
                     else ("-" + rest.lstrip("+"))
             return _chain_value(rest)
         v = -inner if m0.group(1) == "-" else inner
-        all_dollar = inner_dollar
         pos = close_i + 1
     else:
         fm = re.search(
             r"([+-]?)\s*\$?\s*(\d+(?:\.\d+)?|\.\d+)"
             r"\s*(?:c|¢)?", expr)
         if not fm:
-            return None, False
+            return None
         # A leading number glued to a word is a hyphenated label, not
         # a value ('(T-2 settlement)' states no edge).
         if fm.start() > 0 and expr[fm.start() - 1].isalpha():
             prev = expr[fm.start() - 2] if fm.start() >= 2 else ""
             if not prev.isdigit():
-                return None, False
+                return None
         try:
             v = float((fm.group(1) or "") + fm.group(2))
         except ValueError:
-            return None, False
-        all_dollar = "$" in fm.group(0)
+            return None
+        if "$" in fm.group(0):
+            v *= 100  # dollar figure -> cents, at its own term
         pos = fm.end()
     while True:
         # Next '+'/'-' at or after pos.
@@ -1146,11 +1145,10 @@ def _chain_value(expr):
             # the subtraction.
             close_i = _matching_paren(expr, j)
             if close_i is None:
-                return None, False
-            inner, inner_dollar = _chain_value(expr[j + 1:close_i])
+                return None
+            inner = _chain_value(expr[j + 1:close_i])
             if inner is None:
-                return None, False
-            all_dollar = all_dollar and inner_dollar
+                return None
             v = v + inner if sign == "+" else v - inner
             pos = close_i + 1
             continue
@@ -1159,15 +1157,15 @@ def _chain_value(expr):
             expr[j:])
         if not m3:
             break
-        if "$" not in m3.group(0):
-            all_dollar = False
         try:
             t = float(m3.group(1))
         except ValueError:
             break
+        if "$" in m3.group(0):
+            t *= 100  # dollar figure -> cents, at its own term
         v = v + t if sign == "+" else v - t
         pos = j + m3.end()
-    return v, all_dollar
+    return v
 
 
 def _stated_net_edge(head):
@@ -1208,20 +1206,9 @@ def _stated_net_edge(head):
                      r"|[–—]\s*\$?\s*[+-]?[\d.]+\s*(?=$|[,;)\n])",
                      expr):
             continue
-        v, all_dollar = _chain_value(expr)
+        v = _chain_value(expr)
         if v is None:
             continue
-        # Dollar-denominated edges ('$0.05 - $0.08') are dollars,
-        # not cents — convert when EVERY parsed term was
-        # dollar-denominated, but only when no cent figure appears
-        # (a mixed '5.0c - $0.03' is gibberish; leave it). A '$'
-        # inside an annotation that was never parsed ('5.0 - 2.5
-        # ($100 notional)') does not convert, and neither does a
-        # mixed '5.0 - $0.03' (a bare term means the units are not
-        # uniformly dollars).
-        if all_dollar and not re.search(
-                r"[\d.]\s*(?:c(?!\w)|cents?|¢)", expr):
-            v = round(v * 100, 2)
         # Cent figure: round to 2dp (19.9-3-1 is 15.8999... in
         # binary floating point, not 15.9).
         return round(v, 2)
@@ -1467,32 +1454,47 @@ def _named_generic_word(note):
 
 def _prior_justified(note):
     """Is a non-default prior's note a POSITIVE, NAMED empirical-Bayes
-    justification? A negation counts only when it modifies the
-    justification itself ('no empirical Bayes', 'unrelated family'),
-    and only within its own clause: a negation in an earlier clause
-    ('No prior history. Empirical Bayes from T-009') does not
-    retract a later justification, and a negated first match does
-    not hide a valid later one ('No related market; using empirical
-    Bayes from CPI family'). A bare 'empirical bayes' with no
-    source — a thesis / source id, or a qualified family / thesis /
-    market / source (see _named_generic_word) — is not a named
-    justification ('related family T-009' passes on the id)."""
-    matches = list(re.finditer(
-        r"empirical\s+bayes|related\s+(thesis|theses|family|market)",
-        note, re.I))
-    if not matches:
-        return False
-    if not (re.search(r"\b[TSH]-\d+\b", note)
-            or _named_generic_word(note)):
-        return False
-    for jm in matches:
+    justification? The NAME must sit in the same clause as a
+    non-negated justification trigger: a name in another clause
+    ('No related market in CPI family; using empirical Bayes')
+    does not justify the trigger. A negation counts only when it
+    modifies the justification itself ('no empirical Bayes',
+    'unrelated family'), and only within its own clause: a negation
+    in an earlier clause ('No prior history. Empirical Bayes from
+    T-009') does not retract a later justification, and a negated
+    first match does not hide a valid later one ('No related market;
+    using empirical Bayes from CPI family'). An abbreviation dot
+    does not end a clause ('no empirical e.g. empirical Bayes'
+    stays negated). A bare 'empirical bayes' with no source — a
+    thesis / source id, or a qualified family / thesis / market /
+    source (see _named_generic_word) — is not a named justification
+    ('related family T-009' passes on the id)."""
+    for jm in re.finditer(
+            r"empirical\s+bayes|related\s+(thesis|theses|family|market)",
+            note, re.I):
         window = note[max(0, jm.start() - 30):jm.start()]
-        # Stop the window at a clause boundary: a negation in an
-        # earlier sentence does not negate this clause.
-        window = re.split(r"[.!?;,\n]", window)[-1]
-        if not re.search(r"\b(no|not|without|unrelated|never|non)\b",
-                         window, re.I):
-            return True  # at least one non-negated justification
+        # Stop the window at a clause boundary — but only a real
+        # one: a '.' ends a clause only before a capitalised word
+        # ('No prior history. Empirical Bayes'), not inside an
+        # abbreviation ('e.g.', 'vs.'). The window is cut at the
+        # trigger, so a capitalised trigger needs the trailing
+        # '. ' to count too — the capital after it is the sentence
+        # start the lookahead cannot see.
+        pat = r"(?<=[.!?])\s+(?=[A-Z])|[,;\n]"
+        if note[jm.start()].isupper():
+            pat += r"|(?<=[.!?])\s*$"
+        window = re.split(pat, window)[-1]
+        if re.search(r"\b(no|not|without|unrelated|never|non)\b",
+                     window, re.I):
+            continue  # this trigger is negated; try the next one
+        # The clause containing this trigger must carry the name.
+        c0 = max(note.rfind(c, 0, jm.start()) for c in ".!?;\n") + 1
+        ends = [note.find(c, jm.end()) for c in ".!?;\n"]
+        c1 = min([i for i in ends if i >= 0] or [len(note)])
+        clause = note[c0:c1]
+        if (re.search(r"\b[TSH]-\d+\b", clause)
+                or _named_generic_word(clause)):
+            return True
     return False
 
 
@@ -3590,12 +3592,33 @@ def selftest():
            "a negated justification does not count")
     expect(not _prior_justified("empirical bayes"),
            "a bare 'empirical bayes' does not name anything")
+    # --- Fix-delta round 8 (Carbon r5-fix7 review, MINOR verdict):
+    # dollars convert at their own term, not as a total; the name
+    # must sit in the same clause as the trigger; an abbreviation
+    # dot does not end a clause.
+    expect(_stated_net_edge("Net edge: 5.0 - $0.03") == 2.0,
+           "a mixed bare+dollar edge converts the dollar term")
+    expect(_stated_net_edge("Net edge: 5.0c - $0.03") == 2.0,
+           "a cent-minus-dollar edge converts the dollar term")
+    expect(_stated_net_edge("Net edge: 5.0 - ($0.02 + $0.01)") == 2.0,
+           "a dollar group converts per term")
+    expect(not _prior_justified(
+        "No related market in CPI family; using empirical Bayes"),
+        "a name in another clause does not justify the trigger")
+    expect(not _prior_justified(
+        "no empirical e.g. empirical bayes from T-009"),
+        "an abbreviation dot does not reset the negation window")
+    expect(not _prior_justified(
+        "not a valid vs. related market T-009"),
+        "'vs.' does not reset the negation window")
+    expect(_prior_justified(
+        "No prior history. Empirical Bayes from T-009"),
+        "a negation in an earlier sentence does not retract")
     # --- Fix-delta round 7 (Carbon r5-fix6 review, MINOR verdict):
-    # dollars convert only when every parsed term was dollar-
-    # denominated; negation is per-clause and per-match; 'I' is
-    # not a name.
-    expect(_stated_net_edge("Net edge: 5.0 - $0.03") == 4.97,
-           "a mixed bare+dollar edge is not 100x-inflated")
+    # negation is per-clause and per-match; 'I' is not a name.
+    # (The round-7 mixed-units assertion moved to round 8: a
+    # dollar term now converts at its own term, '5.0 - $0.03'
+    # is 2.0, not 4.97.)
     expect(_prior_justified(
         "No related market; using empirical Bayes from CPI family"),
         "a negated first match does not hide a valid second clause")

```


## Review

### 1. BLOCKERs

* **Double-scaling on `$X.Xc` / `$X¢` inputs**
  ```python
  fm = re.search(
      r"([+-]?)\s*\$?\s*(\d+(?:\.\d+)?|\.\d+)"
      r"\s*(?:c|¢)?", expr)
  ...
  if "$" in fm.group(0):
      v *= 100  # dollar figure -> cents, at its own term
  ```
  (and identically on `m3` at lines 1157–1165, though `m3`'s regex is outside the diff).
  Previously, the caller explicitly guarded against `c` / `cents` / `¢` before multiplying by 100 (`if all_dollar and not re.search(r"[\d.]\s*(?:c(?!\w)|cents?|¢)", expr)`). Now, a sloppy "$0.05c" or "$5c" matches both `$` and `c` and scales by 100 anyway (`$5c` -> `500.0` cents; `$0.05 cents` -> `5.0` vs `$5 cents` -> `500.0`). If `gate_check` compares stated net edge against computed net edge in cents to gate trades/research, a typo like `$5c` silently passes or fails with a 100x error. Exclude `c`/`¢`/`cent` on the same term when `$` is present (or fail closed to `None` on `$...c`).

### 2. MINORs

* **Inconsistent sentence-boundary rules inside `_prior_justified`:**
  * In the negation window: `pat = r"(?<=[.!?])\s+(?=[A-Z])|[,;\n]"` requires `[A-Z]` after `.!?`—so lowercase sentence starts (`"no history. empirical bayes from T-009"`) treat `. ` as an abbreviation and falsely negate the second sentence, while `"No history. Empirical..."` passes. Also `?` and `!` are treated like abbreviation dots unless followed by `[A-Z]`.
  * In the clause-name extraction two lines below:
    ```python
    c0 = max(note.rfind(c, 0, jm.start()) for c in ".!?;\n") + 1
    ends = [note.find(c, jm.end()) for c in ".!?;\n"]
    ```
    Here `.` unconditionally splits the clause (unlike `pat` right above it), and `,` does *not* split `clause` (unlike `pat` right above it). Consequence 1: `"Empirical Bayes from e.g. T-009"` or `"Empirical Bayes (cf. CPI family)"` truncates `clause` at the dot in `e.g.` / `cf.` and falsely rejects a valid named justification. Consequence 2: `"In CPI family, no related market, so using empirical Bayes"` lets the name cross `,` into the final clause while the negation stops at `,`, falsely accepting an unnamed trigger.

### 2b. PONYTAIL pass

* **Split once per clause instead of three bespoke boundary scanners (`_prior_justified`, lines 1472–1497):**
  You currently split `window` with lookbehind/lookahead regexes + a conditional `isupper()` patch, then separately scan backwards and forwards with `rfind`/`find` over a *different* punctuation set to slice `clause`.
  Simpler alternative (fixes both MINOR bugs above and shrinks the function): split `note` into clauses once on sentence/semicolon boundaries that ignore common abbreviations (`re.split(r";|\n|(?<!\be\.g)(?<!\bi\.e)(?<!\bvs)(?<!\bcf)[.!?](?:\s+|$)", note, flags=re.I)`), then for each clause check `for jm in trigger_re.finditer(clause):` with `window = clause[max(0, jm.start()-30):jm.start()].rsplit(",", 1)[-1]` and check the name in `clause`. Collapses lines 1472–1497 (~26 lines) into ~12 lines with one consistent definition of a clause.

### 3. Missing context

* **Other callers of `_chain_value`:** Its return type changed from `(value, all_dollar)` tuple to scalar `float | None`. `_stated_net_edge` and recursive calls inside `_chain_value` are updated, and `selftest()` appears to run, so other callers in `gate_check.py` would likely crash if un-updated, but external imports or untested branches in `gate_check.py` aren't visible here.
* **`m3` regex definition (around line 1155, just above hunk):** Cannot see whether `m3` matches `c`/`¢` alongside `$` the same way `fm` does, or how `m3` handles signs/whitespace around `$`.

VERDICT: BLOCKER

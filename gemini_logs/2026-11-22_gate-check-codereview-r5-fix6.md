# Code review — gate-check-codereview-r5-fix6 (2026-11-22)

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
diff --git a/tmp/r5fix2/base_fix5.py b/scanner/gate_check.py
index 287facb..92e3de4 100644
--- a/tmp/r5fix2/base_fix5.py
+++ b/scanner/gate_check.py
@@ -1024,19 +1024,26 @@ def _matching_paren(s, open_i):
 
 def _chain_value(expr):
     """Value of a 'first number + signed terms' fragment: '5.0c gross
-    - 7.5c fee' -> -2.5. A sign before '(' distributes over the whole
-    group ('5 - (2 + 1)' -> 2, not 5 - 2 + 1 = 4), including a
-    LEADING group ('-(2.5c + 1.0c)' -> -3.5; a leading annotation
-    group ('(gross) 5.0c') is skipped and the rest is parsed). A
-    double sign flips ('5 - -2.5' -> 7.5, '5 - -(2 + 1)' -> 8.5). A
-    '$' before a number is a dollar figure ('$0.05 - $0.08' -> -0.03
-    dollars; the caller converts to cents). A sign glued to a word
-    is a hyphen, not a term ('(T-2 settlement)' subtracts nothing);
+    - 7.5c fee' -> -2.5. Returns (value, saw_dollar): saw_dollar is
+    True when a '$' directly preceded a parsed term ('$0.05 -
+    $0.08' -> (-0.03, True); a '$' inside an annotation that was
+    never parsed ('5.0 - 2.5 ($100 notional)') does not count — the
+    caller converts dollars to cents only on parsed terms, so a
+    fully parenthesised dollar expression ('($0.05 - $0.02)') still
+    converts. A sign before '(' distributes over the whole group
+    ('5 - (2 + 1)' -> 2, not 5 - 2 + 1 = 4), including a LEADING
+    group ('-(2.5c + 1.0c)' -> -3.5; a leading annotation group
+    ('(gross) 5.0c') is skipped and the rest is parsed, with a
+    leading sign applied to the rest's FIRST term only ('-(fee)
+    2.0c + 5.0c' -> +3.0, not -7.0). A double sign flips ('5 -
+    -2.5' -> 7.5, '5 - -(2 + 1)' -> 8.5). A sign glued to a word is
+    a hyphen, not a term ('(T-2 settlement)' subtracts nothing);
     only 'c'/'C' after a digit is a unit ('5.0c-7.5c' is a
     subtraction, '2d-1' is an identifier) — except a VALUE word
     ('gross', 'net', 'fee', 'cent', 'cost', 'loss' and plurals):
     '5c gross-7.5c' is a spaceless subtraction. A digit in a gap
-    ends the chain. Returns None if no number is found.
+    ends the chain; an unclosed or unparseable group fails closed
+    (None). Returns (None, False) if no number is found.
 
     The term loop is a small hand scanner, not one regex: a single
     term regex cannot match '- (-(2 + 1))' — the sign, the second
@@ -1052,35 +1059,46 @@ def _chain_value(expr):
         open_i = m0.start(2)
         close_i = _matching_paren(expr, open_i)
         if close_i is None:
-            return None  # unclosed group: no value
-        inner = _chain_value(expr[open_i + 1:close_i])
+            return None, False  # unclosed group: no value
+        inner, inner_dollar = _chain_value(expr[open_i + 1:close_i])
         if inner is None:
             # Annotation group ('(gross) 5.0c', '(T-2 settlement)
-            # 5.0c'): skip it and parse the rest as the value — but
-            # the leading sign still applies ('-(gross) 5.0c' is
-            # -5.0c, not +5.0c).
-            rest = _chain_value(expr[close_i + 1:])
-            if rest is None:
-                return None
-            return -rest if m0.group(1) == "-" else rest
+            # 5.0c'): skip it and parse the rest — but the leading
+            # sign applies to the rest's FIRST term only, not the
+            # whole chain ('-(fee) 2.0c + 5.0c' is -2.0 + 5.0).
+            # Combine it with a sign the rest already carries
+            # ('-(fee) -2.5c' is +2.5c: two minuses flip).
+            rest = expr[close_i + 1:]
+            lead = m0.group(1)
+            if lead in "+-":
+                m_rs = re.match(r"\s*([+-])", rest)
+                if m_rs:
+                    rs = m_rs.group(1)
+                    eff = "-" if (lead == "-") != (rs == "-") else "+"
+                    rest = eff + rest[m_rs.end():]
+                else:
+                    rest = lead + rest
+            return _chain_value(rest)
         v = -inner if m0.group(1) == "-" else inner
+        saw_dollar = inner_dollar
         pos = close_i + 1
     else:
         fm = re.search(
             r"([+-]?)\s*\$?\s*(\d+(?:\.\d+)?|\.\d+)"
             r"\s*(?:c|¢)?", expr)
         if not fm:
-            return None
+            return None, False
         # A leading number glued to a word is a hyphenated label, not
         # a value ('(T-2 settlement)' states no edge).
         if fm.start() > 0 and expr[fm.start() - 1].isalpha():
             prev = expr[fm.start() - 2] if fm.start() >= 2 else ""
             if not prev.isdigit():
-                return None
+                return None, False
         try:
             v = float((fm.group(1) or "") + fm.group(2))
         except ValueError:
-            return None
+            return None, False
+        saw_dollar = "$" in fm.group(0)
         pos = fm.end()
     while True:
         # Next '+'/'-' at or after pos.
@@ -1126,16 +1144,18 @@ def _chain_value(expr):
         if j < len(expr) and expr[j] == "(":
             # Group term: distribute the sign over the whole group
             # (recursion handles nesting and a sign inside the
-            # group, e.g. '- (-(2 - 1) + 1.5)'). A group with no
-            # number in it ('5.0c - (TBD)') is an unknown term, not
-            # an annotation: fail closed instead of silently
-            # dropping the subtraction.
+            # group, e.g. '- (-(2 - 1) + 1.5)'). An unclosed group
+            # ('5.0c - (2.0c + 1.0c') or a group with no number in
+            # it ('5.0c - (TBD)') is an unknown term, not an
+            # annotation: fail closed instead of silently dropping
+            # the subtraction.
             close_i = _matching_paren(expr, j)
             if close_i is None:
-                break
-            inner = _chain_value(expr[j + 1:close_i])
+                return None, False
+            inner, inner_dollar = _chain_value(expr[j + 1:close_i])
             if inner is None:
-                return None
+                return None, False
+            saw_dollar = saw_dollar or inner_dollar
             v = v + inner if sign == "+" else v - inner
             pos = close_i + 1
             continue
@@ -1144,13 +1164,15 @@ def _chain_value(expr):
             expr[j:])
         if not m3:
             break
+        if "$" in m3.group(0):
+            saw_dollar = True
         try:
             t = float(m3.group(1))
         except ValueError:
             break
         v = v + t if sign == "+" else v - t
         pos = j + m3.end()
-    return v
+    return v, saw_dollar
 
 
 def _stated_net_edge(head):
@@ -1191,16 +1213,16 @@ def _stated_net_edge(head):
                      r"|[–—]\s*\$?\s*[+-]?[\d.]+\s*(?=$|[,;)\n])",
                      expr):
             continue
-        v = _chain_value(expr)
+        v, saw_dollar = _chain_value(expr)
         if v is None:
             continue
         # Dollar-denominated edges ('$0.05 - $0.08') are dollars,
-        # not cents — convert, but only when no cent figure appears
-        # (a mixed '5.0c - $0.03' is gibberish; leave it) and the
-        # '$' is on a real term, not a trailing annotation
-        # ('5.0 - 2.5 ($100 notional)' stays 2.5c).
-        bare = re.sub(r"\([^)]*\)", "", expr)
-        if "$" in bare and not re.search(
+        # not cents — convert when a '$' directly preceded a parsed
+        # term, but only when no cent figure appears (a mixed '5.0c
+        # - $0.03' is gibberish; leave it). A '$' inside an
+        # annotation that was never parsed ('5.0 - 2.5 ($100
+        # notional)') does not convert.
+        if saw_dollar and not re.search(
                 r"[\d.]\s*(?:c(?!\w)|cents?|¢)", expr):
             v = round(v * 100, 2)
         # Cent figure: round to 2dp (19.9-3-1 is 15.8999... in
@@ -1421,6 +1443,49 @@ def _resolve_plan_positions(plan, when):
     return positions, problems
 
 
+def _prior_justified(note):
+    """Is a non-default prior's note a POSITIVE, NAMED empirical-Bayes
+    justification? A negation counts only when it modifies the
+    justification itself ('no empirical Bayes', 'unrelated family'):
+    a negation elsewhere in the note ('excluding unrelated FOMC
+    rows') does not retract it. And a bare 'empirical bayes' with
+    no source — a thesis / source id, or a family / thesis / market
+    / source qualified by a capitalised name ('CPI family', 'Senate
+    control thesis') — is not a named justification. A bare
+    adjective ('similar market', 'our thesis', 'a family',
+    'without source', 'related market') does not name anything
+    ('related family T-009' passes on the id). Every generic-word
+    match is examined (the first may be unqualified while a later
+    one is named: 'our market uses empirical Bayes from CPI
+    family'), and a capital at the start of the note or a sentence
+    ('Related market.') does not count as a name."""
+    jm = re.search(
+        r"empirical\s+bayes|related\s+(thesis|theses|family|market)",
+        note, re.I)
+    if not jm:
+        return False
+    if re.search(r"\b(no|not|without|unrelated|never|non)\b",
+                 note[max(0, jm.start() - 30):jm.start()], re.I):
+        return False  # negated justification
+    if re.search(r"\b[TSH]-\d+\b", note):
+        return True  # named by id
+    for gm in re.finditer(
+            r"\b(?:famil(?:y|ies)|thes(?:is|es)|markets?|sources?)\b",
+            note, re.I):
+        before = note[:gm.start()]
+        words = [(m.group(0), m.start()) for m in
+                 re.finditer(r"[A-Za-z][\w-]*", before)]
+        for w, wi in words[-2:]:
+            if not w[0].isupper():
+                continue
+            # Sentence-start capital (start of the note, or after
+            # '.', '!', '?', or a newline) is not a name.
+            if re.search(r"(?:^|[.!?\n])\s*$", before[:wi]):
+                continue
+            return True
+    return False
+
+
 def check_bayes_math(thesis_id, section, probationary):
     """Check 2: SS2b inputs present; posterior math recomputed via bayes_arm."""
     if not probationary:
@@ -1465,44 +1530,7 @@ def check_bayes_math(thesis_id, section, probationary):
         # ('similar market', 'our thesis', 'a family', 'without
         # source', 'related market') does not name anything
         # ('related family T-009' passes on the id).
-        jm = re.search(
-            r"empirical\s+bayes|related\s+(thesis|theses|family|market)",
-            note, re.I)
-        negated = bool(jm) and bool(re.search(
-            r"\b(no|not|without|unrelated|never|non)\b",
-            note[max(0, jm.start() - 30):jm.start()], re.I))
-        # The generic word must be qualified by a NAME: a capitalised
-        # word in the two words before it ('CPI family', 'Senate
-        # control thesis'). A bare adjective ('similar market',
-        # 'our thesis', 'a family', 'without source') does not name
-        # anything. Every generic-word match is examined (the first
-        # may be unqualified while a later one is named: 'our market
-        # uses empirical Bayes from CPI family'), and a capital at
-        # the start of the note or a sentence ('Related market.')
-        # does not count as a name.
-        named_generic = False
-        for gm in re.finditer(
-                r"\b(?:famil(?:y|ies)|thes(?:is|es)|market|source)s?\b",
-                note, re.I):
-            before = note[:gm.start()]
-            words = [(m.group(0), m.start()) for m in
-                     re.finditer(r"[A-Za-z][\w-]*", before)]
-            for w, wi in words[-2:]:
-                if not w[0].isupper():
-                    continue
-                j = wi - 1
-                while j >= 0 and note[j] in " \t":
-                    j -= 1
-                if wi == 0 or (j >= 0 and note[j] in ".!?"):
-                    continue  # sentence-start capital: not a name
-                named_generic = True
-                break
-            if named_generic:
-                break
-        named = bool(jm) and (
-            re.search(r"\b[TSH]-\d+\b", note) or named_generic)
-        justified = bool(jm) and bool(named) and not negated
-        if not justified:
+        if not _prior_justified(note):
             problems.append(
                 f"non-default prior N({mu0},{sig0}) without a named "
                 f"empirical-Bayes justification")
@@ -3531,6 +3559,38 @@ def selftest():
     expect(_stated_net_edge("Net edge: 5.0 - 2.5 ($100 notional)")
            == 2.5,
            "a '$' in a trailing annotation does not convert to cents")
+    # --- Fix-delta round 6 (Carbon r5-fix5 review): dollar conversion
+    # tracks parsed '$' terms; unclosed groups fail closed; a leading
+    # sign applies to the first term only after an annotation group.
+    expect(_stated_net_edge("Net edge: ($0.05 - $0.02)") == 3.0,
+           "a fully parenthesised dollar edge converts")
+    expect(_stated_net_edge("Net edge: 5.0c - (2.0c + 1.0c") is None,
+           "an unclosed group fails closed")
+    expect(_stated_net_edge("Net edge: -(fee) 2.0c + 5.0c") == 3.0,
+           "a leading minus applies to the first term only")
+    expect(_stated_net_edge("Net edge: -(fee) -2.5c") == 2.5,
+           "a leading minus plus a signed first term flips once")
+    # Prior-justification helper: named by id or by a capitalised
+    # qualifier; bare adjectives and sentence-start capitals do not
+    # name anything; every generic-word match is examined.
+    expect(_prior_justified(
+        "Empirical Bayes from T-009 (excluding unrelated FOMC rows)"),
+        "'Empirical Bayes from T-009' is justified (id)")
+    expect(_prior_justified("empirical bayes from the CPI family"),
+           "'CPI family' is justified")
+    expect(_prior_justified(
+        "our market uses empirical Bayes from CPI family"),
+        "a later named family counts even if the first word does not")
+    expect(not _prior_justified("Related market. empirical bayes"),
+           "a sentence-start 'Related market' does not name anything")
+    expect(not _prior_justified("empirical bayes, similar market"),
+           "'similar market' does not name anything")
+    expect(not _prior_justified("empirical bayes without source"),
+           "'without source' does not name anything")
+    expect(not _prior_justified("no empirical Bayes from T-009"),
+           "a negated justification does not count")
+    expect(not _prior_justified("empirical bayes"),
+           "a bare 'empirical bayes' does not name anything")
     # Probationary negations with a leftover plan file (T-018's plan
     # exists): a graduated status takes the full path.
     grad = ("## T-018\n- **Status:** Graduated from probationary "

```


## Review

### 1. BLOCKERs
None.

### 2. MINORs

* **Mixed-unit gibberish silently mispriced if units lack `c`/`¢`:**
  In `_chain_value` / `_stated_net_edge`:
  ```python
  saw_dollar = saw_dollar or inner_dollar
  ...
  if saw_dollar and not re.search(
          r"[\d.]\s*(?:c(?!\w)|cents?|¢)", expr):
      v = round(v * 100, 2)
  ```
  `saw_dollar` is `True` if *any* parsed term had `$`, not *all*. On a mixed-unit expression without explicit `c` labels (e.g., `5.0 - $0.03` where the author mixed bare cents and `$` dollars), `v` evaluates to `4.97` and then gets multiplied by `100` to `497.0` cents. Requiring `all_dollar` (every parsed numeric term had `$` or inherited `$` from a `$`-prefixed group, or checking `not saw_bare_number` alongside `saw_dollar`) prevents silent 100x scaling on mixed bare/dollar inputs.

* **Negation false-negative when first justification match is negated, or preceding clause has "no/not":**
  In `_prior_justified`:
  ```python
  jm = re.search(
      r"empirical\s+bayes|related\s+(thesis|theses|family|market)",
      note, re.I)
  if not jm:
      return False
  if re.search(r"\b(no|not|without|unrelated|never|non)\b",
               note[max(0, jm.start() - 30):jm.start()], re.I):
      return False  # negated justification
  ```
  1. `re.search` only checks the *first* match. `"No related market; using empirical Bayes from CPI family"` matches `related market` first, sees `No`, and returns `False` despite a valid second clause. Iterating `re.finditer` for at least one non-negated match fixes this.
  2. The 30-char window crosses sentence/clause boundaries (`"No prior history. Empirical Bayes from T-009"` returns `False` because `"No "` is 18 chars before `"Empirical"`). Stopping the backward window at `[.!?;,\n]` avoids false rejections.

* **Pronoun `"I"` counts as a capitalized name in `_prior_justified`:**
  `"empirical bayes: in a market I..."` won't match, but `"empirical bayes — as I noted in a related market"` has `words[-2:]` before `market` if structured like `"empirical bayes from what I call a market"` (`I` is uppercase and not at sentence start). Trivial to exclude `w == "I"`.

* **Duplicate comment left behind in `check_bayes_math`:**
  Lines 1525–1532 retain the 10-line block comment explaining `_prior_justified`'s internals right above `if not _prior_justified(note):`, duplicating `_prior_justified`'s new docstring.

### 2b. PONYTAIL pass

* **PONYTAIL: Single-use helper extraction + duplicated prose (`_prior_justified`).**
  `_prior_justified` was extracted strictly so `selftest()` could unit-test it directly rather than testing through `check_bayes_math`, and its 15-line docstring duplicates the inline comment left at its sole call site in `check_bayes_math`. At minimum, delete the orphaned 15-line comment block in `check_bayes_math` above `if not _prior_justified(note):`.

* **PONYTAIL: Verbose sign-Protected string surgery in `_chain_value` (lines 1071–1081).**
  ```python
  rest = expr[close_i + 1:]
  lead = m0.group(1)
  if lead in "+-":
      m_rs = re.match(r"\s*([+-])", rest)
      if m_rs:
          rs = m_rs.group(1)
          eff = "-" if (lead == "-") != (rs == "-") else "+"
          rest = eff + rest[m_rs.end():]
      else:
          rest = lead + rest
  return _chain_value(rest)
  ```
  If `lead != "-"`, prepending `"+"` or flipping `+-` is a no-op on `_chain_value(rest)` (except when `rest` starts with an unsigned label, where `+` vs nothing behaves identically). Collapses to 4 lines:
  ```python
  rest = expr[close_i + 1:].lstrip()
  if m0.group(1) == "-":
      rest = ("+" + rest[1:]) if rest.startswith("-") else ("-" + rest.lstrip("+"))
  return _chain_value(rest)
  ```
  (Note: if `rest` starts with `"- "` followed by spaces, `.lstrip()` inside/around handles it cleanly: `m_rs = re.match(r"\s*([+-])\s*", rest)` -> 3 lines.)

### 3. Missing context
* Line 1056–1058 (`m0` regex before the diff hunk) and lines 1095–1143 (the operator/gap scanning loop in `_chain_value`) are outside the diff. Cannot verify whether `$(0.05 - 0.02)` (dollar sign *outside* parens) is matched by `m0` or `m3`, or how unclosed parens inside gap annotations behave.

VERDICT: MINOR

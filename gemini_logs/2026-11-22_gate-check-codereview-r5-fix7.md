# Code review — gate-check-codereview-r5-fix7 (2026-11-22)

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
diff --git a/tmp/r5fix2/base_fix6.py b/scanner/gate_check.py
index 92e3de4..ebce70f 100644
--- a/tmp/r5fix2/base_fix6.py
+++ b/scanner/gate_check.py
@@ -1024,13 +1024,14 @@ def _matching_paren(s, open_i):
 
 def _chain_value(expr):
     """Value of a 'first number + signed terms' fragment: '5.0c gross
-    - 7.5c fee' -> -2.5. Returns (value, saw_dollar): saw_dollar is
-    True when a '$' directly preceded a parsed term ('$0.05 -
-    $0.08' -> (-0.03, True); a '$' inside an annotation that was
+    - 7.5c fee' -> -2.5. Returns (value, all_dollar): all_dollar is
+    True only when EVERY parsed term was dollar-denominated ('$0.05
+    - $0.08' -> (-0.03, True); a '$' inside an annotation that was
     never parsed ('5.0 - 2.5 ($100 notional)') does not count — the
     caller converts dollars to cents only on parsed terms, so a
     fully parenthesised dollar expression ('($0.05 - $0.02)') still
-    converts. A sign before '(' distributes over the whole group
+    converts, while a mixed '5.0 - $0.03' (a bare term plus a dollar
+    term) does not get 100x-inflated. A sign before '(' distributes over the whole group
     ('5 - (2 + 1)' -> 2, not 5 - 2 + 1 = 4), including a LEADING
     group ('-(2.5c + 1.0c)' -> -3.5; a leading annotation group
     ('(gross) 5.0c') is skipped and the rest is parsed, with a
@@ -1066,21 +1067,15 @@ def _chain_value(expr):
             # 5.0c'): skip it and parse the rest — but the leading
             # sign applies to the rest's FIRST term only, not the
             # whole chain ('-(fee) 2.0c + 5.0c' is -2.0 + 5.0).
-            # Combine it with a sign the rest already carries
-            # ('-(fee) -2.5c' is +2.5c: two minuses flip).
-            rest = expr[close_i + 1:]
-            lead = m0.group(1)
-            if lead in "+-":
-                m_rs = re.match(r"\s*([+-])", rest)
-                if m_rs:
-                    rs = m_rs.group(1)
-                    eff = "-" if (lead == "-") != (rs == "-") else "+"
-                    rest = eff + rest[m_rs.end():]
-                else:
-                    rest = lead + rest
+            # A leading '-' flips a sign the rest already carries
+            # ('-(fee) -2.5c' is +2.5c).
+            rest = expr[close_i + 1:].lstrip()
+            if m0.group(1) == "-":
+                rest = ("+" + rest[1:]) if rest.startswith("-") \
+                    else ("-" + rest.lstrip("+"))
             return _chain_value(rest)
         v = -inner if m0.group(1) == "-" else inner
-        saw_dollar = inner_dollar
+        all_dollar = inner_dollar
         pos = close_i + 1
     else:
         fm = re.search(
@@ -1098,7 +1093,7 @@ def _chain_value(expr):
             v = float((fm.group(1) or "") + fm.group(2))
         except ValueError:
             return None, False
-        saw_dollar = "$" in fm.group(0)
+        all_dollar = "$" in fm.group(0)
         pos = fm.end()
     while True:
         # Next '+'/'-' at or after pos.
@@ -1155,7 +1150,7 @@ def _chain_value(expr):
             inner, inner_dollar = _chain_value(expr[j + 1:close_i])
             if inner is None:
                 return None, False
-            saw_dollar = saw_dollar or inner_dollar
+            all_dollar = all_dollar and inner_dollar
             v = v + inner if sign == "+" else v - inner
             pos = close_i + 1
             continue
@@ -1164,15 +1159,15 @@ def _chain_value(expr):
             expr[j:])
         if not m3:
             break
-        if "$" in m3.group(0):
-            saw_dollar = True
+        if "$" not in m3.group(0):
+            all_dollar = False
         try:
             t = float(m3.group(1))
         except ValueError:
             break
         v = v + t if sign == "+" else v - t
         pos = j + m3.end()
-    return v, saw_dollar
+    return v, all_dollar
 
 
 def _stated_net_edge(head):
@@ -1213,16 +1208,18 @@ def _stated_net_edge(head):
                      r"|[–—]\s*\$?\s*[+-]?[\d.]+\s*(?=$|[,;)\n])",
                      expr):
             continue
-        v, saw_dollar = _chain_value(expr)
+        v, all_dollar = _chain_value(expr)
         if v is None:
             continue
         # Dollar-denominated edges ('$0.05 - $0.08') are dollars,
-        # not cents — convert when a '$' directly preceded a parsed
-        # term, but only when no cent figure appears (a mixed '5.0c
-        # - $0.03' is gibberish; leave it). A '$' inside an
-        # annotation that was never parsed ('5.0 - 2.5 ($100
-        # notional)') does not convert.
-        if saw_dollar and not re.search(
+        # not cents — convert when EVERY parsed term was
+        # dollar-denominated, but only when no cent figure appears
+        # (a mixed '5.0c - $0.03' is gibberish; leave it). A '$'
+        # inside an annotation that was never parsed ('5.0 - 2.5
+        # ($100 notional)') does not convert, and neither does a
+        # mixed '5.0 - $0.03' (a bare term means the units are not
+        # uniformly dollars).
+        if all_dollar and not re.search(
                 r"[\d.]\s*(?:c(?!\w)|cents?|¢)", expr):
             v = round(v * 100, 2)
         # Cent figure: round to 2dp (19.9-3-1 is 15.8999... in
@@ -1443,32 +1440,14 @@ def _resolve_plan_positions(plan, when):
     return positions, problems
 
 
-def _prior_justified(note):
-    """Is a non-default prior's note a POSITIVE, NAMED empirical-Bayes
-    justification? A negation counts only when it modifies the
-    justification itself ('no empirical Bayes', 'unrelated family'):
-    a negation elsewhere in the note ('excluding unrelated FOMC
-    rows') does not retract it. And a bare 'empirical bayes' with
-    no source — a thesis / source id, or a family / thesis / market
-    / source qualified by a capitalised name ('CPI family', 'Senate
-    control thesis') — is not a named justification. A bare
+def _named_generic_word(note):
+    """Is a family / thesis / market / source word in the note
+    qualified by a NAME? A capitalised word in the two words before
+    it ('CPI family', 'Senate control thesis') names it; a bare
     adjective ('similar market', 'our thesis', 'a family',
-    'without source', 'related market') does not name anything
-    ('related family T-009' passes on the id). Every generic-word
-    match is examined (the first may be unqualified while a later
-    one is named: 'our market uses empirical Bayes from CPI
-    family'), and a capital at the start of the note or a sentence
-    ('Related market.') does not count as a name."""
-    jm = re.search(
-        r"empirical\s+bayes|related\s+(thesis|theses|family|market)",
-        note, re.I)
-    if not jm:
-        return False
-    if re.search(r"\b(no|not|without|unrelated|never|non)\b",
-                 note[max(0, jm.start() - 30):jm.start()], re.I):
-        return False  # negated justification
-    if re.search(r"\b[TSH]-\d+\b", note):
-        return True  # named by id
+    'without source') does not. The pronoun 'I' is not a name, and
+    a capital at the start of the note or a sentence ('Related
+    market.') is not a name either."""
     for gm in re.finditer(
             r"\b(?:famil(?:y|ies)|thes(?:is|es)|markets?|sources?)\b",
             note, re.I):
@@ -1476,7 +1455,7 @@ def _prior_justified(note):
         words = [(m.group(0), m.start()) for m in
                  re.finditer(r"[A-Za-z][\w-]*", before)]
         for w, wi in words[-2:]:
-            if not w[0].isupper():
+            if not w[0].isupper() or w == "I":
                 continue
             # Sentence-start capital (start of the note, or after
             # '.', '!', '?', or a newline) is not a name.
@@ -1486,6 +1465,37 @@ def _prior_justified(note):
     return False
 
 
+def _prior_justified(note):
+    """Is a non-default prior's note a POSITIVE, NAMED empirical-Bayes
+    justification? A negation counts only when it modifies the
+    justification itself ('no empirical Bayes', 'unrelated family'),
+    and only within its own clause: a negation in an earlier clause
+    ('No prior history. Empirical Bayes from T-009') does not
+    retract a later justification, and a negated first match does
+    not hide a valid later one ('No related market; using empirical
+    Bayes from CPI family'). A bare 'empirical bayes' with no
+    source — a thesis / source id, or a qualified family / thesis /
+    market / source (see _named_generic_word) — is not a named
+    justification ('related family T-009' passes on the id)."""
+    matches = list(re.finditer(
+        r"empirical\s+bayes|related\s+(thesis|theses|family|market)",
+        note, re.I))
+    if not matches:
+        return False
+    if not (re.search(r"\b[TSH]-\d+\b", note)
+            or _named_generic_word(note)):
+        return False
+    for jm in matches:
+        window = note[max(0, jm.start() - 30):jm.start()]
+        # Stop the window at a clause boundary: a negation in an
+        # earlier sentence does not negate this clause.
+        window = re.split(r"[.!?;,\n]", window)[-1]
+        if not re.search(r"\b(no|not|without|unrelated|never|non)\b",
+                         window, re.I):
+            return True  # at least one non-negated justification
+    return False
+
+
 def check_bayes_math(thesis_id, section, probationary):
     """Check 2: SS2b inputs present; posterior math recomputed via bayes_arm."""
     if not probationary:
@@ -1519,17 +1529,6 @@ def check_bayes_math(thesis_id, section, probationary):
     sig0 = _num(plan["prior"]["sigma"])
     if (mu0, sig0) != (bayes_arm.PRIOR_MU, bayes_arm.PRIOR_SIGMA):
         note = str(plan["prior"].get("note", ""))
-        # A justification must be POSITIVE and NAMED. A negation counts
-        # only when it modifies the justification itself ('no empirical
-        # Bayes', 'unrelated family'): a negation elsewhere in the
-        # note ('excluding unrelated FOMC rows') does not retract it.
-        # And a bare 'empirical bayes' with no source — a thesis /
-        # source id, or a family / thesis / market / source qualified
-        # by a capitalised name ('CPI family', 'Senate control
-        # thesis') — is not a named justification. A bare adjective
-        # ('similar market', 'our thesis', 'a family', 'without
-        # source', 'related market') does not name anything
-        # ('related family T-009' passes on the id).
         if not _prior_justified(note):
             problems.append(
                 f"non-default prior N({mu0},{sig0}) without a named "
@@ -3591,6 +3590,21 @@ def selftest():
            "a negated justification does not count")
     expect(not _prior_justified("empirical bayes"),
            "a bare 'empirical bayes' does not name anything")
+    # --- Fix-delta round 7 (Carbon r5-fix6 review, MINOR verdict):
+    # dollars convert only when every parsed term was dollar-
+    # denominated; negation is per-clause and per-match; 'I' is
+    # not a name.
+    expect(_stated_net_edge("Net edge: 5.0 - $0.03") == 4.97,
+           "a mixed bare+dollar edge is not 100x-inflated")
+    expect(_prior_justified(
+        "No related market; using empirical Bayes from CPI family"),
+        "a negated first match does not hide a valid second clause")
+    expect(_prior_justified(
+        "No prior history. Empirical Bayes from T-009"),
+        "a negation in an earlier sentence does not retract")
+    expect(not _prior_justified(
+        "empirical bayes from what I call a market"),
+        "the pronoun 'I' is not a name")
     # Probationary negations with a leftover plan file (T-018's plan
     # exists): a graduated status takes the full path.
     grad = ("## T-018\n- **Status:** Graduated from probationary "

```


## Review

1. BLOCKERs: None.

2. MINORs:
- **Mixed cent/dollar arithmetic produces silent unit nonsense**: In `_chain_value` / `_stated_net_edge` (and explicitly asserted in `selftest` line 3597: `expect(_stated_net_edge("Net edge: 5.0 - $0.03") == 4.97, ...)`), `5.0` (cents) minus `$0.03` (3 cents) evaluates to `4.97` cents instead of `2.0` cents or `None` (rejected as mixed-unit gibberish). While it avoids the 100x inflation (`497.0`), subtracting raw dollars from raw cents is still wrong math if downstream gate checks compare this number against actual cent edges.
- **Period-splitting breaks on abbreviations**: In `_prior_justified` (`window = re.split(r"[.!?;,\n]", window)[-1]`), an abbreviation dot between a negation and the target phrase resets the clause window, allowing a negated justification through (e.g., `"no empirical e.g. empirical bayes from T-009"` or `"not a valid vs. related market T-009"`).
- **Name decoupled from positive clause**: In `_prior_justified`, `re.search(r"\b[TSH]-\d+\b", note) or _named_generic_word(note)` checks the entire `note` rather than the non-negated clause. `"No related market in CPI family; using empirical Bayes"` passes because `"CPI family"` provides the name globally while `"using empirical Bayes"` provides the un-negated trigger.

2b. PONYTAIL pass:
- **Single-use helper extraction (`_named_generic_word`)**: Extracted from `_prior_justified` with only one call site (`gate_check.py:1443-1466`), duplicating a 9-line docstring explaining rules already documented on `_prior_justified`. Collapse the `any(...)` loop inline inside `_prior_justified` (or only run it after finding a non-negated match in `matches`, saving work on negated notes) and delete `_named_generic_word` + its docstring (~12 lines saved).
- **`matches = list(re.finditer(...))` materialization**: In `_prior_justified` (`gate_check.py:1480-1496`), you materialize `matches` into a list just to check `if not matches:` before checking the name regex. Put the `for jm in re.finditer(...)` loop first to find a non-negated match, break/check the name condition once if found, and drop the `list(...)` and `if not matches:` guard (~5 lines collapsed).

3. Missing context:
- In `_chain_value`, lines 1072-1076: when `m0.group(1) == "+"` and `rest` starts with `"+"` or `"-"`, `rest` is passed straight to `_chain_value(rest)`. Cannot verify from the diff alone that `fm = re.search(...)` at lines 1085-1093 properly handles a leading `+` (e.g., `+(fee) +2.5c` or `-(fee) -2.5c` turning into `+2.5c`), though the previous code also produced `"+" + ...` so this is likely handled by `fm`.
- How `_stated_net_edge` is consumed by its caller (whether `4.97` vs `2.0` on `"5.0 - $0.03"` fails safely as a mismatch against computed edge or causes a false pass/fail).

VERDICT: MINOR

# Code review — gate-check-codereview-r5-fix9 (2026-11-22)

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
diff --git a/tmp/r5fix2/base_fix8.py b/scanner/gate_check.py
index a25a1b3..d002cf3 100644
--- a/tmp/r5fix2/base_fix8.py
+++ b/scanner/gate_check.py
@@ -1078,7 +1078,7 @@ def _chain_value(expr):
     else:
         fm = re.search(
             r"([+-]?)\s*\$?\s*(\d+(?:\.\d+)?|\.\d+)"
-            r"\s*(?:c|¢)?", expr)
+            r"\s*(c|¢)?", expr)
         if not fm:
             return None
         # A leading number glued to a word is a hyphenated label, not
@@ -1087,6 +1087,11 @@ def _chain_value(expr):
             prev = expr[fm.start() - 2] if fm.start() >= 2 else ""
             if not prev.isdigit():
                 return None
+        # A '$' figure carrying a cent unit ('$5c', '$0.05c',
+        # '$5 cents') is contradictory — $5 is 500c, 5c is 5c —
+        # so it fails closed instead of scaling 100x on a typo.
+        if "$" in fm.group(0) and fm.group(3):
+            return None
         try:
             v = float((fm.group(1) or "") + fm.group(2))
         except ValueError:
@@ -1153,10 +1158,14 @@ def _chain_value(expr):
             pos = close_i + 1
             continue
         m3 = re.match(
-            r"\$?\s*([+-]?(?:\d+(?:\.\d+)?|\.\d+))\s*(?:c|¢)?",
+            r"\$?\s*([+-]?(?:\d+(?:\.\d+)?|\.\d+))\s*(c|¢)?",
             expr[j:])
         if not m3:
             break
+        # '$' + cent unit on one term ('$5c') is contradictory:
+        # fail closed (see the fm guard above).
+        if "$" in m3.group(0) and m3.group(2):
+            return None
         try:
             t = float(m3.group(1))
         except ValueError:
@@ -1445,8 +1454,12 @@ def _named_generic_word(note):
             if not w[0].isupper() or w == "I":
                 continue
             # Sentence-start capital (start of the note, or after
-            # '.', '!', '?', or a newline) is not a name.
-            if re.search(r"(?:^|[.!?\n])\s*$", before[:wi]):
+            # '.', '!', '?', or a newline) is not a name. A '.'
+            # inside a common abbreviation ('cf. CPI family') is
+            # not a sentence start.
+            if re.search(r"(?:^|(?<!\be\.g)(?<!\bi\.e)(?<!\bvs)"
+                        r"(?<!\bcf)(?<!\betc)[.!?\n])\s*$",
+                        before[:wi]):
                 continue
             return True
     return False
@@ -1454,47 +1467,40 @@ def _named_generic_word(note):
 
 def _prior_justified(note):
     """Is a non-default prior's note a POSITIVE, NAMED empirical-Bayes
-    justification? The NAME must sit in the same clause as a
-    non-negated justification trigger: a name in another clause
-    ('No related market in CPI family; using empirical Bayes')
-    does not justify the trigger. A negation counts only when it
-    modifies the justification itself ('no empirical Bayes',
-    'unrelated family'), and only within its own clause: a negation
-    in an earlier clause ('No prior history. Empirical Bayes from
-    T-009') does not retract a later justification, and a negated
-    first match does not hide a valid later one ('No related market;
-    using empirical Bayes from CPI family'). An abbreviation dot
-    does not end a clause ('no empirical e.g. empirical Bayes'
-    stays negated). A bare 'empirical bayes' with no source — a
-    thesis / source id, or a qualified family / thesis / market /
-    source (see _named_generic_word) — is not a named justification
-    ('related family T-009' passes on the id)."""
-    for jm in re.finditer(
-            r"empirical\s+bayes|related\s+(thesis|theses|family|market)",
-            note, re.I):
-        window = note[max(0, jm.start() - 30):jm.start()]
-        # Stop the window at a clause boundary — but only a real
-        # one: a '.' ends a clause only before a capitalised word
-        # ('No prior history. Empirical Bayes'), not inside an
-        # abbreviation ('e.g.', 'vs.'). The window is cut at the
-        # trigger, so a capitalised trigger needs the trailing
-        # '. ' to count too — the capital after it is the sentence
-        # start the lookahead cannot see.
-        pat = r"(?<=[.!?])\s+(?=[A-Z])|[,;\n]"
-        if note[jm.start()].isupper():
-            pat += r"|(?<=[.!?])\s*$"
-        window = re.split(pat, window)[-1]
-        if re.search(r"\b(no|not|without|unrelated|never|non)\b",
-                     window, re.I):
-            continue  # this trigger is negated; try the next one
-        # The clause containing this trigger must carry the name.
-        c0 = max(note.rfind(c, 0, jm.start()) for c in ".!?;\n") + 1
-        ends = [note.find(c, jm.end()) for c in ".!?;\n"]
-        c1 = min([i for i in ends if i >= 0] or [len(note)])
-        clause = note[c0:c1]
-        if (re.search(r"\b[TSH]-\d+\b", clause)
-                or _named_generic_word(clause)):
-            return True
+    justification? The note is split into clauses ONCE, on ';' /
+    newline / sentence punctuation that is NOT inside a common
+    abbreviation ('e.g.', 'i.e.', 'vs.', 'cf.', 'etc.') — one
+    definition of a clause for both the negation window and the
+    name check, so the two cannot disagree about where a clause
+    ends. Inside one clause, a negation counts only when it modifies
+    the justification itself ('no empirical Bayes', 'unrelated
+    family'), and only before the last comma ('no source,
+    empirical Bayes from T-009' is not negated by the earlier
+    comma-part); a negated first trigger does not hide a valid later
+    one. The NAME must sit in the same clause as a non-negated
+    trigger ('No related market in CPI family; using empirical
+    Bayes' does not justify the trigger), and the name is a thesis
+    / source id or a qualified family / thesis / market / source
+    (see _named_generic_word) — a bare 'empirical bayes' with no
+    source is not a named justification ('related family T-009'
+    passes on the id). A comma does NOT split the clause for the
+    name ('Empirical Bayes, from CPI family' is named)."""
+    clauses = re.split(
+        r";|\n|(?<!\be\.g)(?<!\bi\.e)(?<!\bvs)(?<!\bcf)"
+        r"(?<!\betc)[.!?](?:\s+|$)", note, flags=re.I)
+    for clause in clauses:
+        for jm in re.finditer(
+                r"empirical\s+bayes|related\s+(thesis|theses|family|"
+                r"market)", clause, re.I):
+            window = clause[max(0, jm.start() - 30):jm.start()]
+            window = window.rsplit(",", 1)[-1]
+            if re.search(
+                    r"\b(no|not|without|unrelated|never|non)\b",
+                    window, re.I):
+                continue  # this trigger is negated; try the next one
+            if (re.search(r"\b[TSH]-\d+\b", clause)
+                    or _named_generic_word(clause)):
+                return True
     return False
 
 
@@ -3592,6 +3598,19 @@ def selftest():
            "a negated justification does not count")
     expect(not _prior_justified("empirical bayes"),
            "a bare 'empirical bayes' does not name anything")
+    # --- Fix-delta round 9 (Carbon r5-fix8 review, BLOCKER verdict):
+    # a '$' figure carrying a cent unit fails closed; the prior
+    # note is split into abbreviation-aware clauses once.
+    expect(_stated_net_edge("Net edge: $5c") is None,
+           "a dollar figure with a cent unit fails closed")
+    expect(_stated_net_edge("Net edge: 5.0 - $5c") is None,
+           "a later dollar-plus-cent term fails closed")
+    expect(_prior_justified("Empirical Bayes (cf. CPI family)"),
+           "an abbreviation dot is not a sentence start")
+    expect(_prior_justified("no history. empirical bayes from T-009"),
+           "a lowercase sentence start still ends the clause")
+    expect(_prior_justified("Empirical Bayes from e.g. T-009"),
+           "an abbreviation dot does not split the clause")
     # --- Fix-delta round 8 (Carbon r5-fix7 review, MINOR verdict):
     # dollars convert at their own term, not as a total; the name
     # must sit in the same clause as the trigger; an abbreviation

```


## Review

**1. BLOCKERs**

None.

**2. MINORs**

- **Bypass on spelled-out `"cents"` and `"$"` followed by `"c"`-words:**
  ```python
          # A '$' figure carrying a cent unit ('$5c', '$0.05c',
          # '$5 cents') is contradictory — $5 is 500c, 5c is 5c —
          # so it fails closed instead of scaling 100x on a typo.
          if "$" in fm.group(0) and fm.group(3):
              return None
  ```
  The regex `(c|¢)?` is not word-bounded (`(?!\w)`):
  1. `"$5 cents"`: `fm.group(3)` matches the `"c"` of `"cents"`, failing closed *only by accident* unless downstream code rejects trailing `"ents"`. Worse, `"$5 cost"` or `"$5 cap"` also matches `fm.group(3) == 'c'` and falsely fails closed on a valid dollar figure followed by a word starting with `c`.
  2. In `_chain_value` (both `fm` and `m3`), if downstream code scales based on `"$"` or `"c"`, check whether `(?:cents?|c|¢)(?!\w)` is needed so `"$5 cost"` isn't rejected while `"$5 cents"` is properly caught.

- **Case-sensitivity mismatch on abbreviation lookbehinds in `_named_generic_word`:**
  ```python
              if re.search(r"(?:^|(?<!\be\.g)(?<!\bi\.e)(?<!\bvs)"
                          r"(?<!\bcf)(?<!\betc)[.!?\n])\s*$",
                          before[:wi]):
  ```
  `_prior_justified` passes `flags=re.I` to its abbreviation lookbehind regex, whereas `_named_generic_word` omits `flags=re.I`. `"Empirical Bayes (Cf. CPI family)"` or `"(VS. CPI family)"` will treat `CPI` as a sentence-start capital and reject it.

- **Comma-separated false-positive name leaking across sub-clauses in `_prior_justified`:**
  ```python
            window = window.rsplit(",", 1)[-1]
  ...
            if (re.search(r"\b[TSH]-\d+\b", clause)
                    or _named_generic_word(clause)):
                return True
  ```
  Because commas split the negation window (`rsplit(",", 1)[-1]`) but *not* the `clause` checked for a name, `"No related market in CPI family, using empirical Bayes"` evaluates `"using empirical Bayes"` as non-negated, then finds `"CPI family"` in `clause` from the negated half before the comma and returns `True`. Also note the docstring typo: `"only before the last comma"` is backwards (it checks *after* the last comma before the trigger).

- **Abbreviation followed by newline or punctuation splits or misbehaves:**
  In `r";|\n|(?<!\be\.g)...[.!?](?:\s+|$)"`, `e.g.,` has a comma after `.`, so `[.!?](?:\s+|$)` doesn't split (good), and in `_named_generic_word`, `e.g., CPI family` has `, ` before `CPI`, so `[.!?\n]\s*$` doesn't match (also fine). However, a sentence actually ending in `etc.` (`"No related markets etc. Empirical Bayes from bar"`) will NOT split into two clauses because `(?<!\betc)\.` suppresses the split; `"No"` is likely >30 chars back so it usually survives, or if `<30` chars (`"No history etc. Empirical Bayes from T-009"`), `"No"` negates the second sentence.

**2b. PONYTAIL pass**

- **Duplicated abbreviation-dot regex (lines 1460–1462 and 1488–1490):**
  The exact 5-lookbehind pattern `(?<!\be\.g)(?<!\bi\.e)(?<!\bvs)(?<!\bcf)(?<!\betc)` is written twice (once without `re.I`, causing the bug above). Hoist a module constant `_NON_ABBR_END = r"(?<!\be\.g)(?<!\bi\.e)(?<!\bvs)(?<!\bcf)(?<!\betc)[.!?]"` and reuse with `re.I` in both places.
- **Capture group proliferation in `fm` (line 1081):**
  Changing `(?:c|¢)?` to `(c|¢)?` shifts any subsequent capture group indices if anything after line 1096 references `fm.group(...)` (cannot see below line 1096, see section 3). Even if safe, `m3` and `fm` share the same term grammar and `$`+`c` check; verify whether downstream uses `fm.group(3)` instead of re-checking `"c"`/`"¢"`.

**3. Missing context**

- **Lines 1095–1157 and 1170–1200 of `_chain_value`:** Cannot see how `fm` and `m3` convert `$` vs `c`/`¢` into units, whether changing `(?:c|¢)?` to capturing `(c|¢)?` shifted group numbers used below line 1095, or whether trailing characters after `fm` / `m3` (like `"$5 cost"` vs `"$5 cents"`) are validated or ignored. If `"$5 cost"` previously parsed `$5` cleanly in prose like `"Net edge: $0.05 cost-adjusted"`, the unanchored `(c|¢)?` matching `"c"` in `"cost"` is a regression (potentially BLOCKER if `_chain_value` parses free-text notes).
- **Caller of `_prior_justified` and `_stated_net_edge`:** Appears to be a research/thesis markdown linter (`gate_check.py`) rather than live order execution, though it gates trading theses.

VERDICT: MINOR

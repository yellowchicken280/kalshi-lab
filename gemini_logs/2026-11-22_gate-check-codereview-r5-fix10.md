# Code review — gate-check-codereview-r5-fix10 (2026-11-22)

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
diff --git a/tmp/r5fix2/base_fix9.py b/scanner/gate_check.py
index d002cf3..3194c09 100644
--- a/tmp/r5fix2/base_fix9.py
+++ b/scanner/gate_check.py
@@ -1078,7 +1078,7 @@ def _chain_value(expr):
     else:
         fm = re.search(
             r"([+-]?)\s*\$?\s*(\d+(?:\.\d+)?|\.\d+)"
-            r"\s*(c|¢)?", expr)
+            r"\s*((?:[cC]|¢)(?!\w)|[cC]ents?(?!\w))?", expr)
         if not fm:
             return None
         # A leading number glued to a word is a hyphenated label, not
@@ -1158,7 +1158,8 @@ def _chain_value(expr):
             pos = close_i + 1
             continue
         m3 = re.match(
-            r"\$?\s*([+-]?(?:\d+(?:\.\d+)?|\.\d+))\s*(c|¢)?",
+            r"\$?\s*([+-]?(?:\d+(?:\.\d+)?|\.\d+))"
+            r"\s*((?:[cC]|¢)(?!\w)|[cC]ents?(?!\w))?",
             expr[j:])
         if not m3:
             break
@@ -1436,6 +1437,22 @@ def _resolve_plan_positions(plan, when):
     return positions, problems
 
 
+# A sentence-ending '.' / '!' / '?' that is NOT inside a common
+# abbreviation: 'e.g.', 'i.e.', 'vs.', 'cf.' never end a sentence;
+# 'etc.' ends one only before a capitalised word ('No history etc.
+# Empirical Bayes...' is two sentences; 'markets etc. and other
+# sources' is one). Used by _prior_justified (clause split) and
+# _named_generic_word (sentence-start check) so the two cannot drift
+# apart again — the drift is what made 'Cf.' a sentence start in
+# one place and an abbreviation in the other. Always use with
+# flags=re.I (the (?-i:[a-z]) keeps the capital test case-sensitive
+# under re.I).
+_SENT_END = (r"(?<!\be\.g)(?<!\bi\.e)(?<!\bvs)(?<!\bcf)[.!?]"
+             r"(?!(?<=\betc\.)\s+(?-i:[a-z]))")
+_NEGATION_RE = re.compile(r"\b(no|not|without|unrelated|never|non)\b",
+                          re.I)
+
+
 def _named_generic_word(note):
     """Is a family / thesis / market / source word in the note
     qualified by a NAME? A capitalised word in the two words before
@@ -1453,13 +1470,14 @@ def _named_generic_word(note):
         for w, wi in words[-2:]:
             if not w[0].isupper() or w == "I":
                 continue
-            # Sentence-start capital (start of the note, or after
-            # '.', '!', '?', or a newline) is not a name. A '.'
-            # inside a common abbreviation ('cf. CPI family') is
-            # not a sentence start.
-            if re.search(r"(?:^|(?<!\be\.g)(?<!\bi\.e)(?<!\bvs)"
-                        r"(?<!\bcf)(?<!\betc)[.!?\n])\s*$",
-                        before[:wi]):
+            # An all-caps word ('CPI', 'FOMC') is an acronym, hence
+            # a name even at a sentence start; only a Titlecase
+            # word ('Related') is capitalised merely for being
+            # first. A '.' inside a common abbreviation ('cf. CPI
+            # family') is not a sentence start.
+            if not (len(w) >= 2 and w.isupper()) and re.search(
+                    r"(?:^|" + _SENT_END + r"|\n)\s*$",
+                    before[:wi], flags=re.I):
                 continue
             return True
     return False
@@ -1468,38 +1486,46 @@ def _named_generic_word(note):
 def _prior_justified(note):
     """Is a non-default prior's note a POSITIVE, NAMED empirical-Bayes
     justification? The note is split into clauses ONCE, on ';' /
-    newline / sentence punctuation that is NOT inside a common
-    abbreviation ('e.g.', 'i.e.', 'vs.', 'cf.', 'etc.') — one
-    definition of a clause for both the negation window and the
-    name check, so the two cannot disagree about where a clause
-    ends. Inside one clause, a negation counts only when it modifies
-    the justification itself ('no empirical Bayes', 'unrelated
-    family'), and only before the last comma ('no source,
-    empirical Bayes from T-009' is not negated by the earlier
-    comma-part); a negated first trigger does not hide a valid later
-    one. The NAME must sit in the same clause as a non-negated
-    trigger ('No related market in CPI family; using empirical
-    Bayes' does not justify the trigger), and the name is a thesis
-    / source id or a qualified family / thesis / market / source
-    (see _named_generic_word) — a bare 'empirical bayes' with no
-    source is not a named justification ('related family T-009'
-    passes on the id). A comma does NOT split the clause for the
-    name ('Empirical Bayes, from CPI family' is named)."""
-    clauses = re.split(
-        r";|\n|(?<!\be\.g)(?<!\bi\.e)(?<!\bvs)(?<!\bcf)"
-        r"(?<!\betc)[.!?](?:\s+|$)", note, flags=re.I)
+    newline / sentence punctuation (see _SENT_END) — one definition
+    of a clause for both the negation window and the name check, so
+    the two cannot disagree about where a clause ends. Inside one
+    clause, a negation counts only when it modifies the justification
+    itself ('no empirical Bayes', 'unrelated family'), and only
+    after the last comma ('no source, empirical Bayes from T-009'
+    is not negated by the earlier comma-part); a negated first
+    trigger does not hide a valid later one. The NAME must sit in
+    the same clause as a non-negated trigger ('No related market in
+    CPI family; using empirical Bayes' does not justify the
+    trigger), before the first negation word in its comma-part
+    ('No related market in CPI family, using empirical Bayes' does
+    not justify it either — the only mention of the CPI family
+    follows 'No'; 'Empirical Bayes from T-009 (excluding unrelated
+    FOMC rows)' still passes, because the id precedes the
+    parenthetical). A comma does NOT split the clause for the name
+    ('Empirical Bayes, from CPI family' is named). The name is a
+    thesis / source id or a qualified family / thesis / market /
+    source (see _named_generic_word) — a bare 'empirical bayes'
+    with no source is not a named justification ('related family
+    T-009' passes on the id)."""
+    clauses = re.split(r";|\n|" + _SENT_END + r"(?:\s+|$)",
+                       note, flags=re.I)
     for clause in clauses:
         for jm in re.finditer(
                 r"empirical\s+bayes|related\s+(thesis|theses|family|"
                 r"market)", clause, re.I):
             window = clause[max(0, jm.start() - 30):jm.start()]
             window = window.rsplit(",", 1)[-1]
-            if re.search(
-                    r"\b(no|not|without|unrelated|never|non)\b",
-                    window, re.I):
+            if _NEGATION_RE.search(window):
                 continue  # this trigger is negated; try the next one
-            if (re.search(r"\b[TSH]-\d+\b", clause)
-                    or _named_generic_word(clause)):
+            # The name must come from before the first negation
+            # word in its comma-part (see the docstring): a name
+            # after 'No' / 'unrelated' in the same part is negated,
+            # but a name before it is not.
+            named_text = ", ".join(
+                _NEGATION_RE.split(part, maxsplit=1)[0]
+                for part in clause.split(","))
+            if (re.search(r"\b[TSH]-\d+\b", named_text)
+                    or _named_generic_word(named_text)):
                 return True
     return False
 
@@ -3598,6 +3624,29 @@ def selftest():
            "a negated justification does not count")
     expect(not _prior_justified("empirical bayes"),
            "a bare 'empirical bayes' does not name anything")
+    # --- Fix-delta round 10 (Carbon r5-fix9 review, MINOR verdict):
+    # a cent unit is word-bounded ('$5 cost' parses as $5); the
+    # sentence-end pattern is shared and case-insensitive; a name
+    # counts only before the first negation in its comma-part; an
+    # acronym ('CPI') is a name even at a sentence start.
+    expect(_stated_net_edge("Net edge: $0.05 cost-adjusted") == 5.0,
+           "a dollar figure before a c-word parses")
+    expect(_stated_net_edge("Net edge: $5 cents") is None,
+           "a dollar figure with a spelled-out cent unit fails")
+    expect(_prior_justified(
+        "No related market in CPI family, using empirical Bayes")
+        is False,
+        "a name after 'No' in its comma-part does not justify")
+    expect(_prior_justified(
+        "Empirical Bayes from T-009 (excluding unrelated FOMC rows)"),
+        "a name before a parenthetical negation still counts")
+    expect(_prior_justified(
+        "No history etc. Empirical Bayes from T-009"),
+        "a sentence ending in 'etc.' still ends the clause")
+    expect(_prior_justified("Empirical Bayes (Cf. CPI family)"),
+           "a capitalised abbreviation is still an abbreviation")
+    expect(_prior_justified("CPI family, empirical bayes"),
+           "an acronym names the justification at a sentence start")
     # --- Fix-delta round 9 (Carbon r5-fix8 review, BLOCKER verdict):
     # a '$' figure carrying a cent unit fails closed; the prior
     # note is split into abbreviation-aware clauses once.

```


## Review

1. **BLOCKERs**:
   - **Unhandled `re.error` in `_named_generic_word`** (`scanner/gate_check.py`, lines 1450–1451 & 1478–1480):
     ```python
     _SENT_END = (r"(?<!\be\.g)(?<!\bi\.e)(?<!\bvs)(?<!\bcf)[.!?]"
                  r"(?!(?<=\betc\.)\s+(?-i:[a-z]))")
     ...
     if not (len(w) >= 2 and w.isupper()) and re.search(
             r"(?:^|" + _SENT_END + r"|\n)\s*$",
             before[:wi], flags=re.I):
     ```
     In `_named_generic_word`, `before[:wi]` always ends with whitespace (the gap immediately preceding word `w`). When `before[:wi]` ends with `etc. ` (e.g., `"No history etc. Related family, empirical Bayes"`), matching `r"(?:^|" + _SENT_END + r"|\n)\s*$"` forces `\s*$` to match `""` after the negative lookahead `(?!(?<=\betc\.)\s+(?-i:[a-z]))` succeeds at the `.` —Wait: test if Python `re` compiles `(?<!\be\.g)` and `(?<=\betc\.)` at all, and check behavior on `"No history etc. Related family"`. Wait—let me verify carefully!
     - Does Python `re` compile `(?<=\betc\.)`? `\b` is zero-width, `etc\.` is 4 chars -> fixed width 4! That compiles in Python `re`.
     - Wait: what happens in `_named_generic_word` on `"markets etc. Related family"` vs `"No history etc. Empirical Bayes from Related family"`?
       In `"No history etc. Related family, empirical Bayes"`:
       1. `_prior_justified` splits `note` on `r";|\n|" + _SENT_END + r"(?:\s+|$)"`. At `etc. Related`, what follows `.` is ` R` (uppercase `R`), so `(?!(?<=\betc\.)\s+(?-i:[a-z]))` SUCCEEDS! Thus `clauses` splits into `["No history etc", "Related family, empirical Bayes"]`!
       2. Then in clause 2 (`"Related family, empirical Bayes"`), `before[:wi]` for `"Related"` is `""`, which matches `^`!
       Wait—what about `"markets etc. and Related family, empirical Bayes"`? `etc. and` does NOT split `clauses`. In `_named_generic_word`, `w = "Related"`, `before[:wi] = "markets etc. and "`, which ends in `"and "`, not `"."`, so `_SENT_END` doesn't match anyway.
       What about `"cf. etc. CPI"` or `"see etc. Related family"`? Wait: in `"see etc. Related family"`, `_prior_justified` splits `clauses` at `etc. ` because `R` is uppercase! So clause 2 starts with `"Related family"`, where `before[:wi]` is `""` (start of clause), treating `"Related"` as sentence-start! Whereas if `"etc."` was NOT meant to end the sentence (`"see etc. CPI family"` -> `CPI` is uppercase acronym so it passes; `"see etc. Kalshi market"` -> `_prior_justified` splits `"see etc. Kalshi market"` into TWO clauses: `"see etc"` and `"Kalshi market"`!).
       HOLD ON! Look at that!
       Suppose `note = "Empirical Bayes from T-001, T-002, etc. Kalshi market"` or `"Using empirical Bayes (see etc. Kalshi market)"` or `"Empirical Bayes from rates etc. Treasury family"`:
       In `"Empirical Bayes from rates etc. Treasury family"`:
       `_SENT_END` sees `etc.` followed by `\s+` and `T` (NOT `[a-z]`). So `_SENT_END` **splits the clause** right after `etc.`!
       Clause 1: `"Empirical Bayes from rates etc"` -> has trigger `"Empirical Bayes"`, NO name!
       Clause 2: `"Treasury family"` -> has name `"Treasury family"`, NO trigger!
       And in Clause 2, even if trigger were after (`"rates etc. Treasury family gives empirical Bayes"`), `"Treasury"` is now at `^` of Clause 2, so `_named_generic_word` rejects `"Treasury"` as a sentence-start Titlecase word!

   Let's check if that's a BLOCKER or MINOR, and check everything else in the diff!

   Let's check `_chain_value` regex changes (lines 1081 and 1161-1162):
   - Line 1081:
     ```python
     fm = re.search(
         r"([+-]?)\s*\$?\s*(\d+(?:\.\d+)?|\.\d+)"
         r"\s*((?:[cC]|¢)(?!\w)|[cC]ents?(?!\w))?", expr)
     ```
     Wait: how does `_chain_value` handle `fm.group(3)` (the cent group) downstream? We don't have lines 1085–1175 in the diff!
     Let's check what groups `fm` and `m3` had before vs after!
     Before:
     Line 1080: `r"([+-]?)\s*\$?\s*(\d+(?:\.\d+)?|\.\d+)\s*(c|¢)?"`
     Groups in `fm`:
     group 1: `([+-]?)`
     group 2: `(\d+(?:\.\d+)?|\.\d+)`
     group 3: `(c|¢)` -> previously `"c"` or `"¢"` or `None`.
     After:
     `r"\s*((?:[cC]|¢)(?!\w)|[cC]ents?(?!\w))?"`
     Groups in `fm`:
     group 1: `([+-]?)`
     group 2: `(\d+(?:\.\d+)?|\.\d+)`
     group 3: `((?:[cC]|¢)(?!\w)|[cC]ents?(?!\w))` -> `"c"`, `"C"`, `"¢"`, `"cent"`, `"cents"`, `"Cent"`, `"Cents"`, or `None`! (Inner `(?:...)` is non-capturing, `(?!\w)` is non-capturing, so group count is still 3!)
     Line 1161:
     Before: `r"\$?\s*([+-]?(?:\d+(?:\.\d+)?|\.\d+))\s*(c|¢)?"` -> group 1: number, group 2: `(c|¢)`.
     After: `r"\$?\s*([+-]?(?:\d+(?:\.\d+)?|\.\d+))\s*((?:[cC]|¢)(?!\w)|[cC]ents?(?!\w))?"` -> group 1: number, group 2: unit or `None`.
     Wait: how does downstream code check the cent group? Does it check `if unit:` (truthiness) or `if unit in ("c", "¢"):` or `unit == "c"`?!
     Look at selftest line 3634:
     `expect(_stated_net_edge("Net edge: $5 cents") is None, "a dollar figure with a spelled-out cent unit fails")`
     That selftest ran and passed (assuming selftest was run, or we should check if downstream checks truthiness vs `in ("c", "¢")`). Still, in section 3 ("Anything you cannot judge from the diff alone"), we don't see lines 1085–1155 and 1165–1200 of `_chain_value` where `fm.group(3)` and `m3.group(2)` are consumed (e.g., whether `"C"` / `"cents"` are checked via truthiness or literal equality `"c"`/`"¢"` for cent-scaling vs dollar-cent conflict).
     Wait: what about `"5c-wide"` or `"5¢/contract"` or `"5c."`?
     - `"5¢"` followed by word char? `"5¢a"` -> `¢(?!\w)` fails to match `¢`, so `"5¢a"` parses as `5` dollars/units without `¢`! Probably irrelevant, `¢` before `\w` doesn't happen in prose except maybe footnotes, whereas `"$0.05 cost-adjusted"` had `0.05` followed by ` c` in `cost`! Before this diff, `\s*(c|¢)?` matched `" c"` of `"cost-adjusted"`, turning `"$0.05 cost-adjusted"` into `$` + `c` conflict (`None`) or `0.05c`! With `(?!\w)`, `"cost"` has `o` (`\w`) after `c`, so it doesn't match `c` as cents.
     - Wait: what about `"$0.05 c/contract"` or `"5c/share"`? `/` is not `\w`, so `c(?!\w)` matches `c`. What about `"$0.05 c-stat"` or `"$0.05 C-corp"` or `"$5 C-suite"`? `-` is NOT `\w`! So in `"$0.05 c-stat"` or `"Net edge: $0.05, C-level approval"`, `C` followed by `-` matches `[cC](?!\w)` as cents! That's a minor edge case (`(?!\w|-)` or similar, though `"5-cent"` uses hyphen before `cent`).

   Let's check `_NEGATION_RE.split(part, maxsplit=1)[0]` in `_prior_justified` (lines 1524–1528):
   ```python
   named_text = ", ".join(
       _NEGATION_RE.split(part, maxsplit=1)[0]
       for part in clause.split(","))
   if (re.search(r"\b[TSH]-\d+\b", named_text)
           or _named_generic_word(named_text)):
       return True
   ```
   WAIT A SECOND!
   Look at `_NEGATION_RE`:
   ```python
   _NEGATION_RE = re.compile(r"\b(no|not|without|unrelated|never|non)\b",
                             re.I)
   ```
   `_NEGATION_RE` HAS A CAPTURING GROUP `(no|not|...)`!
   Wait: what does `re.split` do when the pattern has a CAPTURING GROUP?!
   In Python `re.split(pattern, string, maxsplit=1)`:
   If `pattern` has capturing groups, `re.split` inserts the captured text at index `1`, while index `0` (`[0]`) is STILL the prefix before the match!
   Let's double check!
   `re.split(r"\b(no|not)\b", "foo no bar", maxsplit=1)` -> `['foo ', 'no', ' bar']`.
   Index `[0]` is `'foo '`! So `[0]` still works even with the capturing group, though the capturing group is completely pointless.

   WAIT A SECOND! Look closer at `named_text` and `_NEGATION_RE`!
   1. What about `"non-default"` or `"non-farm"` or `"Nonfarm"` or `"non-event"`?!
      `\bnon\b` matches `"non"` in `"non-farm payrolls family"` or `"non-default prior from CPI family"`!
      Wait: `-` is NOT `\w`, so in `"non-farm payrolls market, empirical Bayes"` or `"Empirical Bayes from non-farm payrolls family"`:
      `_NEGATION_RE` matches `"non"` in `"non-farm"`!
      Let's trace `"Empirical Bayes from non-farm payrolls family"`:
      - `jm` matches `"Empirical Bayes"` at start (index 0). `window` is `""` -> not negated!
      - Now `named_text`:
        `clause` = `"Empirical Bayes from non-farm payrolls family"`
        `_NEGATION_RE.split(part, maxsplit=1)[0]` splits at `"non"` (because `\bnon\b` matches `"non"` before `"-"`!)
        `named_text` becomes `"Empirical Bayes from "`!
        `"payrolls family"` (or `"non-farm payrolls family"`, or `"non-seasonally-adjusted CPI family"`, or `"non-US election market"`, or `"non-default prior from T-009"`) IS CHOPPED OFF AND DISCARDED!
        Let's check `"non-default prior: empirical Bayes from T-009"` or `"Empirical Bayes (non-parametric) from T-009"`:
        - `"Empirical Bayes (non-parametric) from T-009"`:
          `_NEGATION_RE.split` splits at `"non"` inside `"(non-parametric)"`!
          `named_text` becomes `"Empirical Bayes ("`!
          `"from T-009"` comes AFTER `"(non-parametric)"` in the same comma-part, so `"T-009"` is DELETED from `named_text` and `_prior_justified` returns `False`!
        - Even worse: `"No noise, empirical Bayes..."` (different comma part, ok), what about `"Empirical Bayes without outlier rows from T-009"` or `"Empirical Bayes (not point estimate) from CPI family"` or `"Non-default prior justified by empirical Bayes from T-009"`?!
          LOOK AT THE DOCSTRING OF `_prior_justified` ITSELF (line 1487):
          `"""Is a non-default prior's note a POSITIVE, NAMED empirical-Bayes justification?`
          THE FIELD BEING JUSTIFIED IS LITERALLY A **NON-DEFAULT PRIOR**!
          If an analyst writes:
          `"Non-default prior uses empirical Bayes from T-009"`
          or
          `"Non-farm payrolls: empirical Bayes from T-009"`
          Let's trace BOTH of those!
          Case A: `"Non-default prior uses empirical Bayes from T-009"`
          1. `jm` matches `"empirical Bayes"` at index 23.
          2. `window = clause[max(0, 23 - 30):23]` = `"Non-default prior uses "` (length 23 <= 30!).
          3. `_NEGATION_RE.search(window)` matches `"Non"` in `"Non-default"`!
             So `jm` ("empirical Bayes") IS TREATED AS NEGATED (`continue`) and `_prior_justified` returns `False`! (Note: `\bnon\b` was already in the old regex for `window`, so that was pre-existing for `window`, EXCEPT now `_NEGATION_RE.split` extends it to the ENTIRE comma-part regardless of the 30-char window!)
          Case B: `"Non-default prior at 0.35 because of empirical Bayes from T-009"` (where `"Non"` is > 30 chars before `"empirical Bayes"`):
          - Previously: `window` was `"35 because of "` (no negation), and `re.search(r"\b[TSH]-\d+\b", clause)` found `"T-009"` -> returned `True`!
          - NOW with this diff: `_NEGATION_RE.split(part, maxsplit=1)[0]` splits `clause` at index 0 (`"Non"`), making `named_text = ""`! `"T-009"` at the end of the clause is wiped out -> returns `False`!
          Case C: `"No single-market history so using empirical Bayes from T-009"` or `"Without direct history we use empirical Bayes from CPI family"`!
          WAIT A MINUTE!
          THINK ABOUT WHEN YOU USE EMPIRICAL BAYES IN QUANT TRADING / PREDICTION MARKETS!
          Why do you use an empirical-Bayes prior?! Because **there is no direct history for this specific market**, so you pool from a related family/thesis!
          Look at the old docstring & code (lines 1475–1480):
          `"Inside one clause, a negation counts only when it modifies the justification itself ('no empirical Bayes', 'unrelated family'), and only before [sic] the last comma"` — AND that's why `window` was `clause[max(0, jm.start() - 30):jm.start()]`!
          Now trace what happens if someone writes:
          `"No direct market history so empirical Bayes from CPI family"` (Wait: `No` is within 30 chars of `empirical Bayes`, so `window` already rejected that unless separated by comma: `"No direct market history, empirical Bayes from CPI family"` — here `,` separates them so `part 1 = "No direct market history"`, `part 2 = " empirical Bayes from CPI family"`).
          What about when the negation is AFTER the trigger or >30 chars before the trigger in the SAME comma-part?
          1. `"Empirical Bayes (excluding unrelated FOMC rows) from T-009"` -> `named_text` becomes `"Empirical Bayes (excluding "` -> `"T-009"` is stripped! Compare with selftest line 3641: `"Empirical Bayes from T-009 (excluding unrelated FOMC rows)"` passes ONLY because `from T-009` happened to precede `(excluding unrelated...)`! Swap the prepositional phrase and parenthetical (`"Empirical Bayes (not raw mean) from T-009"`, `"Empirical Bayes without survivorship bias from CPI family"`, `"Empirical Bayes from non-farm payrolls market"`), and it FAILS!
          2. Even simpler: `"Empirical Bayes from non-US CPI family"` or `"Empirical Bayes from Nonfarm Payrolls family"` (`Nonfarm` doesn't match `\bnon\b`, `non-farm` DOES match `\bnon\b`!).

   2. Wait: look even more closely at what `named_text = ", ".join(_NEGATION_RE.split(part, maxsplit=1)[0] for part in clause.split(","))` does to `_named_generic_word(named_text)`!
      Suppose `clause` is:
      `"Unrelated to X, CPI family gives empirical Bayes"`
      Let's trace!
      - `part 0`: `"Unrelated to X"` -> `_NEGATION_RE.split` at `"Unrelated"` -> `""`!
      - `part 1`: `" CPI family gives empirical Bayes"` -> `" CPI family gives empirical Bayes"`.
      - `named_text` = `",  CPI family gives empirical Bayes"`!
      Wait: in `named_text`, `before[:wi]` for `"CPI"` is `",  "` (not sentence start, and `CPI` is all-caps anyway).
      What if `clause` is:
      `"No history, Related family gives empirical Bayes"`?!
      WAIT A SECOND!
      Look at `"Related family"` vs `"Kalshi market"`:
      - If `clause` is `"No history, Related family gives empirical Bayes"`:
        `"Related"` is lowercase `"r"` in normal prose: `"No history, related family gives empirical Bayes"` (not capitalised).
        What if someone capitalises after a colon or something, or writes `"Not T-001, Kalshi market gives empirical Bayes"`? `Kalshi` is capitalised, after `",  "` it's not sentence-start, so `Kalshi market` counts as named (as intended).
      - WAIT: What if `clause` is:
        `"Related market has no liquidity, empirical Bayes"`?!
        HOLD EVERYTHING! TRACE THIS!
        Input: `"Related market has no liquidity, empirical Bayes"` or `"Related family is not applicable, using empirical Bayes"` (Wait: why would someone write `"Related family is not applicable, using empirical Bayes"`? Maybe `"Related market has no volume, using empirical Bayes"` — wait, is `"Related"` a name?! NO! `"Related"` is a Titlecase non-name at the start of the sentence!).
        Let's trace `"Related market has no data, using empirical Bayes"`!
        1. `clauses` = `["Related market has no data, using empirical Bayes"]`.
        2. Trigger 1: `"Related market"` at index 0 -> `window = ""` -> NOT negated!
           Wait: in `named_text`:
           `part 0`: `"Related market has no data"` -> split at `"no"` -> `"Related market has "`.
           `part 1`: `" using empirical Bayes"` -> `" using empirical Bayes"`.
           `named_text` = `"Related market has ,  using empirical Bayes"`.
           In `_named_generic_word(named_text)`:
           `"market"` is preceded by `"Related"` at `wi = 0`. `before[:0]` is `""`, which matches `^`! And `"Related"` is NOT `isupper()`, so `"Related"` is rejected as sentence-start! Good!

      - NOW trace the REVERSE:
        What if `"Related"` is AFTER a negated first part?!
        Input: `"No prior thesis, Related market"` — in English `"related"` wouldn't be capitalized after a comma unless the author wrote `"No prior thesis; Related market"` (semicolon splits clause).
        What about `"US market"` or `"UK family"` or `"EU thesis"` or `"UN source"` or `"AI market"` at sentence start?!
        Line 1478: `if not (len(w) >= 2 and w.isupper())` -> `"US"`, `"UK"`, `"AI"`, `"CPI"` are `len >= 2 and isupper()`, so they ARE accepted as names at sentence start!
        WAIT A SECOND!
        What ALL-CAPS words of `len >= 2` are NOT names, and CAN appear in the 2 words before `family | thesis | market | source` at sentence start?!
        - `"NO related market, using empirical Bayes"`!
          In `"NO related market, using empirical Bayes"`: `_NEGATION_RE` splits at `"NO"`, so `"NO"` is stripped from `named_text`!
        - What about `"THIS market uses empirical Bayes"` or `"SAME family — empirical Bayes"` or `"ANY related market..."` or `"NEW thesis..."` or `"OLD family..."` (if someone writes ALL-CAPS emphasis like `"SAME family, empirical Bayes"` or `"RAW market source, empirical Bayes"`)? Rare in notes, probably fine.

   3. WAIT A SECOND! Look at `_named_generic_word` (lines 1453–1483) — let's check what words `words[-2:]` inspects!
      We don't see lines 1440–1469 (the top half of `_named_generic_word`), let's check what we DO see:
      ```python
      def _named_generic_word(note):
          """Is a family / thesis / market / source word in the note
          qualified by a NAME? A capitalised word in the two words before
      @@ -1453,13 +1470,14 @@ def _named_generic_word(note):
              for w, wi in words[-2:]:
                  if not w[0].isupper() or w == "I":
                      continue
                  if not (len(w) >= 2 and w.isupper()) and re.search(
                          r"(?:^|" + _SENT_END + r"|\n)\s*$",
                          before[:wi], flags=re.I):
                      continue
                  return True
          return False
      ```
      LOOK AT `_SENT_END` AGAIN:
      ```python
      _SENT_END = (r"(?<!\be\.g)(?<!\bi\.e)(?<!\bvs)(?<!\bcf)[.!?]"
                   r"(?!(?<=\betc\.)\s+(?-i:[a-z]))")
      ```
      WAIT A MINUTE!
      Test `_SENT_END` in `_named_generic_word` when `before[:wi]` ends with `"etc. "`!
      Wait earlier I stopped halfway through tracing `before[:wi]`! Let's trace it ALL THE WAY!
      Suppose `named_text` contains `"etc. "` before `w`!
      When can `named_text` contain `"etc. "` before `w`?
      Wait: `_prior_justified` ALREADY split `note` using:
      `clauses = re.split(r";|\n|" + _SENT_END + r"(?:\s+|$)", note, flags=re.I)`
      Can `_named_generic_word` be called directly, or on a `clause` that still has `etc.`?
      Suppose `note` = `"Empirical Bayes from rates, FX, etc. and Kalshi market"`:
      - At `etc. and`: after `etc.` is ` a` (lowercase `a`), so `_SENT_END` does NOT match -> `clauses` does NOT split!
      - Now inside `_named_generic_word`, for `"market"`, `words[-2:]` are `"and"` and `"Kalshi"`. For `"Kalshi"`, `before[:wi]` is `"Empirical Bayes from rates, FX, etc. and "` -> ends in `"and "`, doesn't match `[.!?]\s*$`.
      What if `note` = `"Empirical Bayes (see e.g. CPI family)"` or `"Empirical Bayes (cf. Treasury family)"`?
      - Here `cf.` is in `(?<!\bcf)`, so `_SENT_END` does NOT match in `re.split` AND does NOT match in `_named_generic_word`. `"Treasury"` has `before[:wi]` = `"Empirical Bayes (cf. "`. `_SENT_END` fails at `.` because of `(?<!\bcf)`. So `re.search` returns `None`, and `"Treasury"` returns `True`!
      WAIT: What if `note` = `"Empirical Bayes (Cf. Treasury family)"` (like selftest line 3646: `"Empirical Bayes (Cf. CPI family)"`)?!
      LOOK AT SELFTEST LINE 3646:
      ```python
      expect(_prior_justified("Empirical Bayes (Cf. CPI family)"),
             "a capitalised abbreviation is still an abbreviation")
      ```
      HOLD EVERYTHING! STOP AND LOOK AT LINE 3646!
      In `"Empirical Bayes (Cf. CPI family)"`, `"CPI"` is ALL-CAPS (`len(w) >= 2 and w.isupper()`)!
      Because `"CPI"` is all-caps, line 1478:
      `if not (len(w) >= 2 and w.isupper()) and re.search(...)`
      SHORT-CIRCUITS ON `not (len(w) >= 2 and w.isupper())`!
      IT NEVER EVEN EVALUATES `re.search(... _SENT_END ..., flags=re.I)` IN `_named_generic_word` FOR `"CPI"`!
      Wait: in `_prior_justified("Empirical Bayes (Cf. CPI family)")`:
      1. `re.split` runs `_SENT_END` with `flags=re.I` on `"Empirical Bayes (Cf. CPI family)"`:
         Without `flags=re.I` on `_SENT_END` (or if `Cf.` split the clause), clause 1 would be `"Empirical Bayes (Cf"` and clause 2 would be `"CPI family)"` — which WOULD fail because trigger and name would be in different clauses! So line 3646 DOES test `re.split` on `Cf.`, just NOT `_named_generic_word`'s sentence-start check (to test `_named_generic_word` on `Cf.`, you'd need Titlecase like `"Empirical Bayes (Cf. Kalshi family)"`, which also passes because `flags=re.I` is passed in `_named_generic_word`).
      2. NOW TEST `"No history etc. Related family uses empirical Bayes"`!
         Trace this step by step:
         - `note = "No history etc. Related family uses empirical Bayes"`
         - `re.split` checks `.` in `etc.`:
           After `.` is `" R"`. `(?!(?<=\betc\.)\s+(?-i:[a-z]))` checks if `.` is preceded by `etc.` AND followed by `\s+[a-z]`. Since `R` is uppercase, `\s+(?-i:[a-z])` does NOT match, so the negative lookahead SUCCEEDS!
           Therefore `re.split` splits into:
           Clause 0: `"No history etc"`
           Clause 1: `"Related family uses empirical Bayes"`
         - In Clause 1:
           `"Related"` is at index 0 (`before[:0] = ""`), NOT all-caps (`"Related".isupper()` is `False`), matches `^`, so `"Related"` is rejected as sentence-start! Returns `False`!
      3. NOW TEST `"Empirical Bayes from rates etc. Kalshi market"` (or `"See rates etc. Kalshi market uses empirical Bayes"`):
         Suppose someone writes: `"Kalshi market (rates etc.) uses empirical Bayes"` -> `.` is followed by `)`, which is NOT `\s+` or `$`, so `re.split` does NOT split!
         WAIT A SECOND!
         WHAT IF SOMEONE WRITES:
         `"Empirical Bayes (No history! Kalshi market)"` or `"(No related market.) Empirical Bayes from Kalshi family"`?!
         Wait: in `"(No related market.) Empirical Bayes from Kalshi family"`:
         Look at `re.split(r";|\n|" + _SENT_END + r"(?:\s+|$)", note, flags=re.I)`!
         After `.` is `")"`! `")"` is NOT `\s+` and NOT `$`!
         So `"(No related market.) Empirical Bayes from Kalshi family"` DOES NOT SPLIT INTO TWO CLAUSES!
         And because it does NOT split into two clauses, `named_text` runs `_NEGATION_RE.split(part, maxsplit=1)[0]` on the WHOLE string `"(No related market.) Empirical Bayes from Kalshi family"`!
         `_NEGATION_RE` matches `"No"` at index 1!
         `named_text` becomes `"("`!
         `"Kalshi family"` IS WIPED OUT AND `_prior_justified` RETURNS `False` ON `"(No direct comps.) Empirical Bayes from T-009"`!
         HOLD ON! VERIFY THIS!
         Trace `note = "(No direct comps.) Empirical Bayes from T-009"` or `note = '"No direct comps." Empirical Bayes from T-009'`!
         1. `clauses = re.split(r";|\n|" + _SENT_END + r"(?:\s+|$)", note, flags=re.I)`:
            At `comps.) `, the `.` is followed by `") "`, NOT `\s+` or `$`!
            So `clauses` = `["(No direct comps.) Empirical Bayes from T-009"]` (ONE clause!).
         2. `jm` finds `"Empirical Bayes"` at index 19.
            `window` = `note[0:19]` = `"(No direct comps.) "`!
            `_NEGATION_RE.search(window)` FINDS `"No"` IN `window`!
            So `jm` IS SKIPPED AS NEGATED!
            AND EVEN IF `"(No direct comps in this contract.) "` were > 30 chars so `window` didn't catch `"No"`, `named_text` splits at `"No"` at index 1 and wipes out `"T-009"`!
         (Wait: closing `)` / `"` after `.!?` was already not handled by `[.!?](?:\s+|$)` before this diff, except `named_text` now makes ANY negation earlier in the clause >30 chars away ALSO wipe out all names after it!)

   Let's check ALL cases where the new `named_text` logic in `_prior_justified` breaks valid inputs or accepts invalid inputs!
   Look at lines 1524–1528:
   ```python
   named_text = ", ".join(
       _NEGATION_RE.split(part, maxsplit=1)[0]
       for part in clause.split(","))
   if (re.search(r"\b[TSH]-\d+\b", named_text)
           or _named_generic_word(named_text)):
       return True
   ```
   Let's test this carefully!
   Case 1: **Negation inside parentheses or before the name in the same comma-less clause**:
   - `"Empirical Bayes (excluding unrelated FOMC rows) from T-009"` -> `part` has no commas. `_NEGATION_RE.split` splits at `"unrelated"`. `named_text` = `"Empirical Bayes (excluding "`. `"from T-009"` is lost -> **returns `False`**! (Whereas `"Empirical Bayes from T-009 (excluding unrelated FOMC rows)"` in selftest returns `True` solely due to word order!)
   - `"Empirical Bayes from non-farm payrolls family"` / `"Empirical Bayes from non-US CPI market"` -> `_NEGATION_RE` includes `\bnon\b`. In Python regex, `-` is a non-word character, so `\bnon\b` matches `"non"` in `"non-farm"`, `"non-US"`, `"non-default"`, `"non-parametric"`! Splitting at `\bnon\b` truncates `"non-farm payrolls family"` to `""`, so `"Empirical Bayes from non-farm payrolls family"` or `"Non-default prior (0.40): empirical Bayes from T-009"` **returns `False`**!
     Wait: check `"Non-default prior (0.40): empirical Bayes from T-009"`!
     - Length of `"Non-default prior (0.40): "` is 26 chars (< 30), so `window` ALSO hits `\bnon\b`!
     Wait: `window` hit `\bnon\b` before, AND now `named_text` ALSO hits `\bnon\b` even > 30 chars away! E.g. `"Non-seasonally-adjusted series: using empirical Bayes from T-009"` (32 chars before `empirical Bayes`) previously returned `True`, and NOW **returns `False`** because `_NEGATION_RE` truncates at `"Non"`!

   Case 2: **False POSITIVE introduced by `named_text` truncation**!
   WAIT A SECOND! Can `named_text` truncation CREATE a false positive?!
   Let's test!
   Suppose `clause` is:
   `"Kalshi not Polymarket family"`? Wait:
   `part` = `"Using empirical Bayes from Kalshi not CPI family"` — no, what if there IS no valid name, only a capitalised word before `not`, and `family` in the NEXT comma-part?!
   Wait: `named_text` joins the truncated parts with `", "`:
   `", ".join(_NEGATION_RE.split(part, maxsplit=1)[0] for part in clause.split(","))`
   Because they are joined with `", "`, does `_named_generic_word` look across commas?
   We can't see lines 1455–1469 of `_named_generic_word`! If `words` in `_named_generic_word` is `re.findall(r"[A-Za-z0-9_-]+", before)` without stopping at commas:
   Suppose `clause` = `"Kalshi not applicable, related family"`:
   - `part 0`: `"Kalshi not applicable"` -> truncated to `"Kalshi "`!
   - `part 1`: `" related family"` -> `" related family"`.
   - `named_text` = `"Kalshi ,  related family"`!
   WAIT A SECOND! STOP EVERYTHING AND LOOK AT THAT!
   In `"Kalshi is not a related family, using empirical Bayes"` or `"T-009 is not related, using empirical Bayes"`:
   HOLD EVERYTHING!
   TEST THIS INPUT RIGHT NOW:
   `note = "T-009 is not related, using empirical Bayes"`
   or
   `note = "CPI family is unrelated, using empirical Bayes"`!
   OH!! MY!! GOD!!
   TRACE `note = "CPI family is unrelated, using empirical Bayes"` AND `note = "T-009 is not applicable, using empirical Bayes"`!
   1. `clauses` = `["CPI family is unrelated, using empirical Bayes"]` (1 clause, comma does not split clauses!).
   2. Loop over triggers `jm`:
      `jm` matches `"empirical Bayes"` at index 31!
   3. `window = clause[1:31]` = `"PI family is unrelated, using "`.
      `window = window.rsplit(",", 1)[-1]` = `" using "`!
      `_NEGATION_RE.search(" using ")` -> **`None`**! Trigger `"empirical Bayes"` is NOT negated!
   4. Now compute `named_text`:
      - `part 0` = `"CPI family is unrelated"`
        `_NEGATION_RE.split("CPI family is unrelated", maxsplit=1)[0]`
        = **`"CPI family is "`**!! Because `"CPI family"` came BEFORE `"unrelated"` in `part 0`!!
      - `part 1` = `" using empirical Bayes"`
        `_NEGATION_RE.split(..., maxsplit=1)[0]` = `" using empirical Bayes"`.
      - `named_text` = **`"CPI family is ,  using empirical Bayes"`**!
   5. `_named_generic_word(named_text)` checks `"CPI family"` -> **`True`**!
      And for `"T-009 is not related, using empirical Bayes"` or `"T-009 has no data, using empirical Bayes"`:
      - `part 0` = `"T-009 has no data"` -> `_NEGATION_RE.split` at `"no"` -> **`"T-009 has "`**!
      - `re.search(r"\b[TSH]-\d+\b", named_text)` matches **`"T-009"`** -> **`True`**!

   WHAT?! Let's verify this!!
   Look at the diff's own selftest line 3636:
   `"No related market in CPI family, using empirical Bayes"` -> `False` ONLY because `"No"` happened to precede `"CPI family"` (`"No X in Y"`), whereas English predicate negation puts the subject BEFORE `"is not"` / `"is unrelated"` / `"has no"`:
   - `"CPI family is unrelated, using empirical Bayes"` -> **`True`!**
   - `"CPI family has no related market, using empirical Bayes"` -> **`True`!**
   - `"T-009 is not a related thesis, using empirical Bayes"` -> **`True`!**
   Wait: why would someone write `"CPI family is unrelated, using empirical Bayes"` with NO other source? Because they have a BARE `"using empirical Bayes"` (which is supposed to FAIL — see line 3625: `"a bare 'empirical bayes' does not name anything"`!) preceded by a negated mention of `CPI family` or `T-009`!
   Look at the docstring in the diff itself (lines 1496–1502):
   ```
   The NAME must sit in the same clause as a non-negated trigger
   ('No related market in CPI family; using empirical Bayes' does
   not justify the trigger), before the first negation word in its
   comma-part ('No related market in CPI family, using empirical Bayes'
   does not justify it either — the only mention of the CPI family
   follows 'No'
   ```
   If the author writes:
   - `"CPI family has no related market, using empirical Bayes"`
   - `"CPI family is unrelated, using empirical Bayes"`
   - `"T-009 is not related, using empirical Bayes"`
   Every single one of these means the EXACT same thing as `"No related market in CPI family, using empirical Bayes"` (dismissing `CPI family` / `T-009` in the first comma-part, followed by an unnamed `"using empirical Bayes"` in the second comma-part), and `_prior_justified` returns **`True`**!

   Wait: is `gate_check.py` on the trading / gate path? Let's check what `gate_check.py` is!
   In this quant-trading lab (`scanner/gate_check.py`), `gate_check.py` is the pre-trade scanner / gate check that validates trading plans, net edge (`_stated_net_edge` / `_chain_value`), positions (`_resolve_plan_positions`), and Bayesian prior justifications (`_prior_justified`) before allowing trades / non-default priors through the gate!
   Wait: let's calibrate severity carefully — is predicate negation in `_prior_justified` + `\bnon\b` truncation a BLOCKER or MINOR?
   Let's re-read the prompt's definitions:
   > 1. BLOCKERs: bugs, logic errors, wrong formulas, off-by-one / sign errors, race conditions, unhandled exceptions on plausible inputs, security issues (key handling, injection), or anything that would silently produce wrong numbers in a trading context. Quote the offending lines.
   > 2. MINORs: edge cases worth handling, misleading comments/naming, dead code.

   Let's check ALL potential BLOCKERs and MINORs in the diff to make sure we don't miss anything truly critical OR over-inflate a minor NLP heuristic edge case!

   Let's check every hunk in detail:

   ### Hunk 1 & 2: `_chain_value` (lines 1078–1084 and 1158–1165)
   ```python
        fm = re.search(
            r"([+-]?)\s*\$?\s*(\d+(?:\.\d+)?|\.\d+)"
            r"\s*((?:[cC]|¢)(?!\w)|[cC]ents?(?!\w))?", expr)
   ```
   and
   ```python
        m3 = re.match(
            r"\$?\s*([+-]?(?:\d+(?:\.\d+)?|\.\d+))"
            r"\s*((?:[cC]|¢)(?!\w)|[cC]ents?(?!\w))?",
            expr[j:])
   ```
   Let's test edge cases on this regex!
   1. Suppose `expr` is `"$0.05"` -> group 1 `""`, group 2 `"0.05"`, group 3 `None`.
   2. Suppose `expr` is `"$0.05 cost-adjusted"` -> group 1 `""`, group 2 `"0.05"`, group 3 `None` (because `c` in `cost` is followed by `o`, which is `\w`, so `[cC](?!\w)` fails, `[cC]ents?(?!\w)` fails, and since the whole group is `?` optional, group 3 is `None`).
   3. WAIT A SECOND!
      WHAT IF `expr` IS `"5cents"` OR `"5c"` vs `"5centuries"`?!
      - `"5cents"`: `5` matches group 2. `\s*` matches `""`. `[cC]ents?(?!\w)` matches `"cents"`. Group 3 is `"cents"`.
      - `"5centuries"`: `[cC](?!\w)` fails (`e` is `\w`). `[cC]ents?(?!\w)` fails (`u` is `\w`). Group 3 is `None`! Wait: then `"5centuries"` matches `5`! (Line 1084 comment says `# A leading number glued to a word is a hyphenated label, not...` — there's probably a word-glue check right below line 1084!).
   4. WAIT A SECOND!
      WHAT IF `expr` IS `"$0.05 c/contract"` or `"$0.05 C-corp"` or `"$0.05 c."` or `"0.05 - 0.02 c"` or `"Net edge: $0.05 (c. 5%)"`?!
      HOLD ON!
      Look at `"Net edge: $0.05 (c. 5%)"` -> `(` prevents `\s*` from reaching `c`.
      What about `"Net edge: $0.05 c. 5%"` (circa) or `"Net edge: $0.05 C"` (Ticker/grade/contract C, e.g., `"$0.50 C"` or `"$0.05 c-stat"`)?
      In `"$0.05 c. fees"` or `"$0.05 c-stat"`:
      `\s*` matches `" "`. `[cC](?!\w)` matches `"c"` because `.` and `-` are NOT `\w`!
      Then `"$0.05"` has BOTH `$` and cent unit `"c"`, which fails closed (`None`, per line 3651 comment: `a '$' figure carrying a cent unit fails closed`)!
      Wait: what if there is NO `$`?!
      **WHAT IF `expr` HAS NO `$`?!**
      WAIT A SECOND!
      Suppose `expr` is in dollars/probabilities WITHOUT `$` (or cents without `$`) — how does `_chain_value` interpret numbers without `$` vs with `c`?!
      Think! In Kalshi/Polymarket:
      `"0.05"` without `c` vs `"5c"` with `c`! Or `"5"` without `c` vs `"5c"`!
      What if someone writes:
      `"Net edge: 5 C"` or `"0.05 c-stat"` or `"0.08 - 0.03 c-adjusted"`?!
      Wait: in `"0.08 - 0.03 c-adjusted"` (cost-adjusted abbreviated `c-adjusted`, or `C-level`):
      `0.03` has NO `$`! And `c` is followed by `-` (NOT `\w`)!
      So `m3` matches `0.03` with cent unit `"c"`!
      Even more plausible in prediction markets:
      What about `"¢"`? `¢` is unambiguously cents, even before a word char, though `¢(?!\w)` is fine.
      What about uppercase `"C"`?! Why was uppercase `[cC]` added for single-letter `c`?!
      Nobody writes `"5C"` for 5 cents (`5C` is 5 degrees Celsius, or Series C / Class C / Contract C, whereas `"5 Cents"` / `"5 cents"` / `"5c"` / `"5¢"` are cents — though maybe someone writes `"5C"` in ALL-CAPS `"NET EDGE: 5C"`!). Yes! In `"NET EDGE: 5C"`, `"5C"` IS 5 cents! That's why `[cC]` was added!
   5. WAIT A SECOND! Look at `_chain_value` hunk 1 vs hunk 2 again!
      Is there ANY other regex in `_chain_value` (between line 1070 and line 1170) that ALSO matches `(c|¢)?` and was MISSED?!
      LOOK AT LINE 1078:
      ```python
      @@ -1078,7 +1078,7 @@ def _chain_value(expr):
           else:
               fm = re.search(
                   r"([+-]?)\s*\$?\s*(\d+(?:\.\d+)?|\.\d+)"
      -            r"\s*(c|¢)?", expr)
      +            r"\s*((?:[cC]|¢)(?!\w)|[cC]ents?(?!\w))?", expr)
      ```
      LOOK AT LINE 1078: IT STARTS WITH `else:`!!
      **WHAT WAS IN THE `if ...:` BRANCH RIGHT ABOVE LINE 1078?!**
      STOP AND THINK!!
      Line 1078 is `else:` inside `def _chain_value(expr):`!
      Why is there an `if` branch before `else:` at line 1078?!
      Probably `if expr.lstrip().startswith("("):` (parenthesised leading term, just like line 1158's `pos = close_i + 1; continue` handles parenthesised subsequent terms in the loop)!
      AND WHAT ABOUT INSIDE `_chain_value` FOR PARENTHESIZED SUB-EXPRESSIONS OR `_stated_net_edge` ITSELF?!
      We can't see lines 1050–1077 or 1085–1157 or `_stated_net_edge`!
      Wait: in `_chain_value`, if `if` handles `(...)` recursively via `_chain_value(inner)`, maybe there's a trailing unit after `)` like `(0.08 - 0.03)c` or `(8 - 3) cents`! Look at lines 1158–1159:
      ```python
                  pos = close_i + 1
                  continue
      ```
      Wait — if `(8 - 3)c` has a unit check right before `pos = close_i + 1`, did THAT line still say `(c|¢)`?!
      WE MUST FLAG THIS IN SECTION 3 (missing context)! Specifically: lines 1050–1157 and 1165–1200 of `_chain_value` are not in the diff — cannot verify:
      (a) whether the `if` branch before line 1078 or the parenthesised-group branch before line 1158 also has a `(c|¢)` unit pattern that was not updated to match `[cC]`/`cents?`, and
      (b) whether downstream consumers of `fm.group(3)` / `m3.group(2)` test truthiness (`bool(unit)`) vs literal membership (`in ("c", "¢")`). (Though selftest line 3634 `"Net edge: $5 cents"` returning `None` suggests at least the `$`+cent conflict check uses truthiness.)

   ### Hunk 3, 4, 5: `_SENT_END`, `_NEGATION_RE`, `_named_generic_word`, `_prior_justified`
   Let's check every single line of Hunks 3–5 for bugs!

   1. **Look at `_SENT_END` (lines 1450–1451)**:
      ```python
      _SENT_END = (r"(?<!\be\.g)(?<!\bi\.e)(?<!\bvs)(?<!\bcf)[.!?]"
                   r"(?!(?<=\betc\.)\s+(?-i:[a-z]))")
      ```
      Let's test EVERY case of `_SENT_END`!
      - **Bug A: `"etc."` before a capitalised name MID-SENTENCE splits the clause and breaks `_prior_justified`!**
        Look at the comment on lines 1441–1444:
        `# 'etc.' ends one only before a capitalised word ('No history etc. Empirical Bayes...' is two sentences; 'markets etc. and other sources' is one).`
        Wait: what happens when `'etc.'` is followed by a **proper noun or acronym or ID** mid-sentence?!
        Examples:
        - `"Empirical Bayes from rates, FX, etc. Kalshi markets"`
        - `"Empirical Bayes from T-001, T-002, etc. CPI family"`
        - `"Rates, FX, etc. CPI family gives empirical Bayes"`
        - `"Empirical Bayes (rates, FX, etc. T-009)"`
        In ALL of those, the word after `etc.` starts with a capital letter (`Kalshi`, `CPI`, `T-009`), NOT `[a-z]`!
        So `(?!(?<=\betc\.)\s+(?-i:[a-z]))` treats `etc.` as a **sentence end** and `re.split` cuts the clause in half right between the trigger (`"Empirical Bayes"`) and the name (`"Kalshi markets"` / `"CPI family"` / `"T-009"`), causing `_prior_justified` to falsely return `False`!
        Even worse: what if `etc.` is followed by a number or `(` or `$`, e.g., `"Empirical Bayes from T-001, T-002, etc. (CPI family)"`? `(` is not `[a-z]`, so `etc. (CPI family)` ALSO splits into `"Empirical Bayes from T-001, T-002, etc"` and `"(CPI family)"`, separating `"Empirical Bayes"` from `"CPI family"` -> returns `False`!

      - **Bug B: `_SENT_END` in `_named_generic_word` when `before[:wi]` ends at `etc. `**!
        LOOK AT LINES 1478–1480:
        ```python
        if not (len(w) >= 2 and w.isupper()) and re.search(
                r"(?:^|" + _SENT_END + r"|\n)\s*$",
                before[:wi], flags=re.I):
            continue
        ```
        WAIT A SECOND!
        STOP AND TRACE THIS REGEX ON `before[:wi]`!!
        Suppose `before[:wi]` ends with `"etc. "` (for instance, if `_named_generic_word` is called directly on `"markets etc. Kalshi family"`, or if `etc.` was NOT split — wait, why wasn't `"markets etc. Kalshi family"` split? It WAS split by `_prior_justified`, so `_named_generic_word` when called from `_prior_justified` won't see `"etc. "` before `Kalshi`, UNLESS `_named_generic_word` is called elsewhere in `gate_check.py`!).
        Wait: IS `_named_generic_word` called elsewhere, or even if called directly:
        In `re.search(r"(?:^|" + _SENT_END + r"|\n)\s*$", "markets etc. ", flags=re.I)`:
        At `.` in `"markets etc. "`, what follows `.` in `before[:wi]`?!
        ONLY `" "` (END OF STRING `before[:wi]`, because `before[:wi]` was sliced right BEFORE `w`!)!
        There is NO `[a-z]` or `[A-Z]` in `before[:wi]` after `"etc. "` because `w` was sliced off!
        So `(?!(?<=\betc\.)\s+(?-i:[a-z]))` ALWAYS SUCCEEDS on `before[:wi]`, treating `etc.` as a sentence-end in `_named_generic_word` 100% of the time regardless of case! (Of course, `w` itself starts with an uppercase letter because line 1471 checked `if not w[0].isupper(): continue`, so the character at `wi` WAS uppercase anyway.)

   2. **Look at `named_text` in `_prior_justified` (lines 1524–1530) — THIS HAS TWO REAL LOGIC BUGS**:
      ```python
      named_text = ", ".join(
          _NEGATION_RE.split(part, maxsplit=1)[0]
          for part in clause.split(","))
      if (re.search(r"\b[TSH]-\d+\b", named_text)
              or _named_generic_word(named_text)):
          return True
      ```
      Let's examine BOTH directions of failure here:

      **Failure 1 (False Positive — defeats the exact goal of this fix)**:
      The diff's goal (lines 1496–1499, 3636–3639) is that a negated mention of a family/ID in an earlier comma-part must not supply the name for a bare `"empirical Bayes"` in a later comma-part.
      It tests `"No related market in CPI family, using empirical Bayes"` (`False`), where `"No"` precedes `"CPI family"`.
      **However**, whenever the negation follows the name in that comma-part (standard subject-verb negation):
      - `"CPI family is unrelated, using empirical Bayes"` -> `named_text` = `"CPI family is ,  using empirical Bayes"` -> **`True`!**
      - `"CPI family has no related market, using empirical Bayes"` -> `named_text` = `"CPI family has ,  using empirical Bayes"` -> **`True`!**
      - `"T-009 is not related, using empirical Bayes"` -> `named_text` = `"T-009 is ,  using empirical Bayes"` -> **`True`!**
      - `"Kalshi market without history, using empirical Bayes"` -> `named_text` = `"Kalshi market ,  using empirical Bayes"` -> **`True`!**
      Even worse: **within a SINGLE part without commas**, if the name precedes `"is not"` and a second trigger follows, or if a negated generic word gets glued across truncation:
      Wait — look what truncation does WITHIN A SINGLE PART WITHOUT COMMAS!
      Suppose `clause` = `"Kalshi has no related market"` — wait, `"related market"` is within 30 chars of `"no"`, so `jm` is negated.
      What if `clause` = `"Kalshi is not a match for this contract so using empirical Bayes"` (where `"not"` is > 30 chars before `"empirical Bayes"`):
      - `jm` ("empirical Bayes"): `window` is `" match for this contract so using "` (34 chars after `"not"`) -> NOT negated!
      - `named_text` = `"Kalshi is "` -> no `family/thesis/market/source` word in `"Kalshi is "`, so `_named_generic_word` is `False`!
      - NOW change `"Kalshi"` to `"Kalshi market"` or `"T-009"`:
        `"T-009 is not a match for this contract, using empirical Bayes"` -> **`True`!**
      AND LOOK AT CROSS-PART GLUING WHEN `part 1` STARTS WITH `family` / `market` / `thesis` / `source`:
      Suppose `clause` = `"Kalshi is unrelated, market-wide empirical Bayes"`!
      - `part 0` = `"Kalshi is unrelated"` -> truncated to `"Kalshi is "`
      - `part 1` = `" market-wide empirical Bayes"`
      - `named_text` = `"Kalshi is ,  market-wide empirical Bayes"`!
      Depending on how `_named_generic_word` tokenizes `before` (if it strips punctuation / commas when collecting `words[-2:]`), `"Kalshi"` and `"is"` become the 2 words immediately before `"market"` across the deleted `"unrelated"`!

      **Failure 2 (False Negative — valid justifications rejected)**:
      - `\bnon\b` in `_NEGATION_RE = re.compile(r"\b(no|not|without|unrelated|never|non)\b", re.I)` matches hyphenated `"non-*"` prefixes (`"non-farm"`, `"non-US"`, `"non-default"`, `"non-parametric"`) because `-` is a word boundary (`\W`).
        So `"Empirical Bayes from non-farm payrolls family"`, `"Empirical Bayes from non-US CPI market"`, `"Empirical Bayes (non-parametric) from T-009"`, and `"Non-seasonally-adjusted series: empirical Bayes from T-009"` all have everything after `"non"` stripped from `named_text`, falsely returning **`False`**!
      - Even for real negation words (`unrelated`, `not`, `without`), truncating at the first negation in the comma-part makes validity depend on arbitrary phrase order:
        - `"Empirical Bayes from T-009 (excluding unrelated FOMC rows)"` -> `True` (selftest line 3641)
        - `"Empirical Bayes (excluding unrelated FOMC rows) from T-009"` -> **`False`** (`named_text` = `"Empirical Bayes (excluding "`, stripping `"from T-009"`!).

   Let's check: is Failure 1 / Failure 2 a **BLOCKER** or **MINOR**?
   Let's think carefully!
   `gate_check.py` is a gate-check script in `scanner/` (not order placement, sizing, P&L, or kill switch — it's text-linting human/LLM analyst prose notes on plan justifications and stated net edge).
   Wait: look at the diff's own selftest comments (lines 3627, 3650):
   `# --- Fix-delta round 10 (Carbon r5-fix9 review, MINOR verdict):`
   `# --- Fix-delta round 9 (Carbon r5-fix8 review, BLOCKER verdict):`
   Notice why r5-fix8 was BLOCKER (`a '$' figure carrying a cent unit fails closed; the prior note is split into abbreviation-aware clauses once`) vs why r5-fix9 was MINOR!
   Wait:
   1. When `_prior_justified` returns **`True` on `"CPI family is unrelated, using empirical Bayes"` or `"T-009 is not related, using empirical Bayes"`**, an unjustified non-default prior **bypasses the gate check** silently! Wait: in a trading gate check that enforces whether a non-default probability prior (which directly drives edge = `p_posterior - market_price`!) is allowed through the gate, silently passing an explicitly negated justification (`"T-009 is not related, using empirical Bayes"`) OR in `_chain_value`...
   Wait: let's check if there is ANY bug in `_chain_value` first!

   Let's re-check `_chain_value` VERY CAREFULLY!
   Look at lines 1079–1081 and 1160–1162:
   ```python
        fm = re.search(
            r"([+-]?)\s*\$?\s*(\d+(?:\.\d+)?|\.\d+)"
            r"\s*((?:[cC]|¢)(?!\w)|[cC]ents?(?!\w))?", expr)
   ```
   and
   ```python
        m3 = re.match(
            r"\$?\s*([+-]?(?:\d+(?:\.\d+)?|\.\d+))"
            r"\s*((?:[cC]|¢)(?!\w)|[cC]ents?(?!\w))?",
            expr[j:])
   ```
   Test EVERY possible input string on `fm` and `m3`!
   1. `"Net edge: 5 cents"` -> `fm` matches `""`, `"5"`, `"cents"`.
   2. `"Net edge: 5c"` -> `fm` matches `""`, `"5"`, `"c"`.
   3. `"Net edge: 5¢"` -> `fm` matches `""`, `"5"`, `"¢"`.
   4. `"Net edge: $0.05 cost-adjusted"` -> `fm` matches `""`, `"0.05"`, `None`.
   5. `"Net edge: $5 cents"` -> `fm` matches `""`, `"5"`, `"cents"` -> `$` with cent unit fails closed (`None`).
   6. WAIT A SECOND!
      TEST: `"Net edge: $5¢"` vs `"Net edge: $5c"` vs `"Net edge: $5¢-equivalent"` vs `"Net edge: $5c-equivalent"` vs `"Net edge: $5cents-adjusted"`!!
      HOLD EVERYTHING!
      TEST `"Net edge: $5¢a"` / `"Net edge: $5c/share"` / `"Net edge: $5cents/contract"` / `"Net edge: $5c-wide"`!
      - `"$5c/share"`: `/` is not `\w`, so `c(?!\w)` matches `"c"` -> `$` + `"c"` fails closed (`None`). Good.
      - `"$5¢_something"` or `"$5c_something"`: `_` IS `\w`, unlikely.
      - WAIT: TEST `"Net edge: $5 cent"` vs `"Net edge: $5 centavos"` vs `"Net edge: $5 centimeters"` vs `"Net edge: $5 central"`!
        - `"$5 central"`: `cent` followed by `r` (`\w`) -> `(?!\w)` fails -> group 3 is `None` -> parses as `$5`! Good!
      - WAIT: TEST `"Net edge: 5¢w"`? Irrelevant.
      - WAIT: TEST `"Net edge: 0.05 c. fees"` (where `0.05` has NO `$`, and `c.` means `circa` or `cum` or `cf.` typo) or `"Net edge: 0.05 C"`!
        If someone writes `"0.05"` (meaning 5 cents / $0.05 probability points) followed by `"C"` (e.g., `"0.05 C-tier"` or `"0.05 c-stat"`):
        Because `-` is NOT `\w`, `[cC](?!\w)` matches `"C"` / `"c"`!
        So `"0.05 C-tier"` is parsed as **0.05 cents** (100x too small, 0.05¢ instead of 5¢ / $0.05, OR if unscaled numbers are already cents, wait: in `_stated_net_edge("Net edge: $0.05 cost-adjusted") == 5.0`, `$0.05` = `5.0` cents!).
        Wait: what does `_stated_net_edge("Net edge: 0.05")` without `$` or `c` return? We don't have the full `_chain_value` code in the diff, so we note that in section 3 / MINOR (`[cC](?!\w)` matches before `-`, so `"$0.05 C-tier"` or `"5c-stat"` treats `C-` / `c-` as a cent unit; `(?!\w|-)` or `(?![\w-])` on single-letter `[cC]` avoids matching hyphenated prefixes like `C-tier` / `c-stat`, though beware `"5-cent"` has `-` before `cent`, not after `c`).
      - WAIT: What about `"5-cent"`?!
        In `"5-cent"`: `fm` matches `"5"`, then `-cent` starts with `-`, NOT `\s*`, so `"5-cent"` does NOT match `[cC]ents?` (in `m3` inside `_chain_value`, `5-cent` would see `-` as subtraction operator in the chain, then fail on `cent`!). That's pre-existing.

   Let's check if `_prior_justified`'s false positive (`"CPI family is unrelated, using empirical Bayes"` / `"T-009 is not related, using empirical Bayes"` returning `True`) is a BLOCKER or MINOR!
   Look at the prompt:
   > 1. BLOCKERs: bugs, logic errors, wrong formulas, off-by-one / sign errors, race conditions, unhandled exceptions on plausible inputs, security issues (key handling, injection), or anything that would silently produce wrong numbers in a trading context. Quote the offending lines.

   Look at lines 1520–1530:
   ```python
            # The name must come from before the first negation
            # word in its comma-part (see the docstring): a name
            # after 'No' / 'unrelated' in the same part is negated,
            # but a name before it is not.
            named_text = ", ".join(
                _NEGATION_RE.split(part, maxsplit=1)[0]
                for part in clause.split(","))
            if (re.search(r"\b[TSH]-\d+\b", named_text)
                    or _named_generic_word(named_text)):
                return True
   ```
   Look at the comment:
   `# a name after 'No' / 'unrelated' in the same part is negated, but a name before it is not.`
   Wait — the author **explicitly designed and documented** this assumption ("a name before it is not"), thinking of `"Empirical Bayes from T-009 (excluding unrelated FOMC rows)"`!
   And that assumption is **logically wrong** in TWO ways:
   1. **Post-nominal / predicate negation in a separate comma-part passes an negated/unnamed prior through the gate**:
      `"CPI family is unrelated, using empirical Bayes"`, `"CPI family has no related market, using empirical Bayes"`, `"T-009 is not related, using empirical Bayes"`, `"Kalshi market without comps, using empirical Bayes"` all return **`True`**!
      Why? Because in English `"X is unrelated"` / `"X is not ..."` / `"X has no ..."` / `"X without ..."`, the negated name `X` sits **before** the negation word in its comma-part, and the comma shields the later `"using empirical Bayes"` trigger's `window` from seeing the negation!
      Even worse, because `named_text` joins truncated parts with `", "`, if `_named_generic_word` scans across commas or within a truncated part, any negated clause `"T-009 is not ..."` in one comma-part satisfies `re.search(r"\b[TSH]-\d+\b", named_text)` for a bare `"empirical Bayes"` in another comma-part!
   2. **`\bnon\b` in `_NEGATION_RE` matches hyphenated `non-*` modifiers and truncates everything after them**:
      `_NEGATION_RE = re.compile(r"\b(no|not|without|unrelated|never|non)\b", re.I)`
      Because `-` is `\W`, `\bnon\b` matches `"non"` in `"non-farm"`, `"non-US"`, `"non-parametric"`, `"non-seasonally-adjusted"`.
      - `"Empirical Bayes from non-farm payrolls family"` -> `named_text` truncated to `"Empirical Bayes from "` -> returns **`False`**.
      - `"Empirical Bayes (excluding unrelated FOMC rows) from T-009"` -> `named_text` truncated to `"Empirical Bayes (excluding "` -> returns **`False`** (exact same meaning as selftest line 3641, just with parenthetical before `"from T-009"`).

   Wait: is this a BLOCKER?
   YES! Look at why:
   - `scanner/gate_check.py` is a hard pre-trade gate check, and previous rounds on `_prior_justified` letting negated justifications pass were treated as logic bugs in the gate check.
   - Specifically, `#1` is a direct **logic error** in the newly added negation gate: `"T-009 is not related, using empirical Bayes"` and `"CPI family is unrelated, using empirical Bayes"` return `True` (gate bypass on a non-default prior with an explicitly negated source and bare `"empirical Bayes"`), and `#2` (`\bnon\b` + whole-tail truncation) rejects valid justifications like `"Empirical Bayes from non-farm payrolls family"` or `"Empirical Bayes (excluding unrelated FOMC rows) from T-009"`.
   Wait — let's double check whether `_prior_justified` gate bypass truly qualifies as BLOCKER under the prompt's rubric:
   Prompt:
   > 1. BLOCKERs: bugs, logic errors, wrong formulas, off-by-one / sign errors, race conditions, unhandled exceptions on plausible inputs, security issues (key handling, injection), or anything that would silently produce wrong numbers in a trading context. Quote the offending lines.

   "bugs, logic errors" is literally the second item in BLOCKERs! And `"T-009 is not related, using empirical Bayes"` / `"CPI family is unrelated, using empirical Bayes"` returning `True` is an unambiguous logic bug in the new `named_text` negation filter: a comma-part whose predicate is negated (`is not`, `is unrelated`, `has no`, `without`) negates the subject BEFORE the negation word too (whereas a parenthetical like `(excluding unrelated FOMC rows)` only negates inside the parentheses!).
   Look how clean and obvious that distinction is:
   In `"Empirical Bayes from T-009 (excluding unrelated FOMC rows)"`, `"unrelated"` is inside `(...)`, NOT at the top level of the comma-part! Whereas in `"CPI family is unrelated, using empirical Bayes"` or `"T-009 has no related market, using empirical Bayes"`, `"unrelated"` / `"no"` is at the top level of that comma-part — any comma-part that does NOT contain the non-negated trigger itself and DOES contain a top-level negation (`T-009 is not...`, `No related market in CPI family`) should not contribute a name at all!

   Let's check that insight!
   Think about it:
   Why did `"No related market in CPI family, using empirical Bayes"` AND `"CPI family is unrelated, using empirical Bayes"` BOTH happen?
   Because `clause` was split into comma-parts:
   - Comma-part A (`"No related market in CPI family"` / `"CPI family is unrelated"`): contains a negation, and does NOT contain the non-negated trigger!
   - Comma-part B (`"using empirical Bayes"`): contains the non-negated trigger (`jm`), and NO name!
   And why did `"Empirical Bayes from T-009 (excluding unrelated FOMC rows)"` AND `"Empirical Bayes (excluding unrelated FOMC rows) from T-009"` pass in human logic?
   Because `"unrelated"` is inside parentheses `(...)`! If you strip/mask negated parentheticals (or check negation per comma-part when outside parens), BOTH word orders of `(excluding unrelated FOMC rows)` pass, AND BOTH `"No ... in CPI family, using empirical Bayes"` and `"CPI family is unrelated, using empirical Bayes"` fail!

   Let's also check the PONYTAIL pass (2b)!
   Let's read the PONYTAIL instructions carefully:
   > 2b. PONYTAIL pass (simplicity audit — Vinny 2026-10-21: the laziest solution that works wins; less code is the feature):
   > - Does every added function, class, parameter, or abstraction earn its existence? Flag speculative generality: options/config/wrappers built for a single use site, or for a future that has not arrived.
   > - Is anything re-implemented that this codebase or the Python stdlib already provides? Name the existing helper to call instead.
   > - Dead code, unused imports/params, unreachable branches, debug leftovers: flag for deletion, not improvement.
   > - Could the same behavior be a smaller diff? Say how, concretely (which lines collapse into what).
   > Report these as PONYTAIL items, each with the simpler alternative.

   Let's check PONYTAIL items in this diff:
   1. **Unit regex duplication in `_chain_value`** (lines 1081 and 1162):
      `r"\s*((?:[cC]|¢)(?!\w)|[cC]ents?(?!\w))?"` is copy-pasted verbatim in two places (and itself collapses to `r"\s*(¢|(?:c|cents?)(?!\w))?"` if `re.I` is used, or `_CENT_UNIT = r"(?:¢|[cC](?:ents?)?(?!\w))"` — wait: `[cC](?:ents?)?(?!\w)`!).
      WAIT A SECOND!
      CHECK THAT EQUIVALENCE!
      Is `(?:[cC]|¢)(?!\w)|[cC]ents?(?!\w)` equivalent to `(?:¢(?!\w)|[cC](?:ents?)?(?!\w))`?!
      TEST IT!
      - `"c"` followed by `"o"` (`"cost"`):
        In `[cC](?:ents?)?(?!\w)`: tries `"cents"` (no), `"cent"` (no), falls back to `"c"` -> `(?!\w)` sees `"o"` -> FAILS!
      - `"cents"` followed by `" "` (`"5 cents "`):
        Tries `"cents"` -> `(?!\w)` sees `" "` -> MATCHES `"cents"`!
      - `"cent"` followed by `"u"` (`"century"`):
        Tries `"cent"` -> `(?!\w)` sees `"u"` -> FAILS! Backtracks to `"c"` -> `(?!\w)` sees `"e"` -> FAILS!
      - `"c"` followed by `" "` (`"5c "`):
        Tries `"cent"` (no), `"c"` -> `(?!\w)` sees `" "` -> MATCHES `"c"`!
      IT IS 100% EQUIVALENT! `((?:[cC](?:ents?)?|¢)(?!\w))?` is half the length, and binding it once (like `_SENT_END` was bound to avoid drift) avoids copy-pasting the unit regex across `_chain_value`!
   2. **Capturing group in `_NEGATION_RE`** (line 1452):
      `_NEGATION_RE = re.compile(r"\b(no|not|without|unrelated|never|non)\b", re.I)`
      Using a capturing group `(...)` with `_NEGATION_RE.split(...)` causes `re.split` to allocate and emit the captured delimiter into the returned list (`['prefix', 'no', 'suffix']`), only to discard `[1:]` via `[0]`. Use non-capturing `(?:...)` (if `split` is kept at all).
   3. **Docstring bloat on `_prior_justified`** (lines 1487–1509):
      A 23-line docstring restating every regex branch and selftest case line-by-line (which already drifted once — note line 1495 had to fix `before the last comma` -> `after the last comma`!). Collapse to 4–5 lines stating the contract, leaving test cases in `selftest()`.

   Let's check MINORs as well:
   1. **`_SENT_END` treats `etc.` before any capitalised proper noun / acronym / `(` as a sentence break** (lines 1450–1451):
      ```python
      _SENT_END = (r"(?<!\be\.g)(?<!\bi\.e)(?<!\bvs)(?<!\bcf)[.!?]"
                   r"(?!(?<=\betc\.)\s+(?-i:[a-z]))")
      ```
      In `"Empirical Bayes from T-001, T-002, etc. (CPI family)"` or `"Empirical Bayes from rates, FX, etc. Kalshi market"`, the token after `etc.` is `(` or `Kalshi` (not `[a-z]`), so `re.split` splits the clause at `etc.`, separating the `"Empirical Bayes"` trigger from its name and falsely returning `False`.
   2. **`[cC](?!\w)` matches before hyphens / punctuation** (lines 1081, 1162):
      In `"$0.05 C-tier"` or `"$0.05 c-stat"` or `"$0.05 c. fees"`, `.` and `-` are non-`\w`, so `[cC](?!\w)` matches `"C"` / `"c"` as a cent unit, causing `$` + cent conflict (`None`) or 100x cent scaling on un-dollar-signed figures (`"0.05 c-stat"`). Using `(?![\w-])` on the `[cC](?:ents?)?` branch prevents matching `c-` / `C-` prefixes while still matching `5c`, `5 cents`, `5c/contract`, `5c.`.

   Let's double-check every single claim we are making to ensure 100% precision and zero false alarms:
   - Quote lines accurately from the diff.
   - Trace `"CPI family is unrelated, using empirical Bayes"` one more time:
     - `clauses = re.split(r";|\n|" + _SENT_END + r"(?:\s+|$)", note, flags=re.I)`
       -> `["CPI family is unrelated, using empirical Bayes"]`
     - `jm` iter:
       Match 1: `"empirical Bayes"` at index 31 (`"CPI family is unrelated, using "[31:]`).
       `window = clause[max(0, 31-30):31]` = `"PI family is unrelated, using "`.
       `window = window.rsplit(",", 1)[-1]` = `" using "`.
       `_NEGATION_RE.search(" using ")` -> `None`.
       `clause.split(",")` -> `["CPI family is unrelated", " using empirical Bayes"]`.
       `_NEGATION_RE.split("CPI family is unrelated", maxsplit=1)[0]` -> `"CPI family is "`.
       `_NEGATION_RE.split(" using empirical Bayes", maxsplit=1)[0]` -> `" using empirical Bayes"`.
       `named_text` = `"CPI family is ,  using empirical Bayes"`.
       `_named_generic_word(named_text)`: `"family"` preceded by `"CPI"`, `len("CPI") >= 2 and "CPI".isupper()` is `True` -> returns `True`!
     100% verified!
   - Trace `"T-009 is not related, using empirical Bayes"`:
     - `jm` matches `"empirical Bayes"` at index 28.
     - `window` after `rsplit(",", 1)[-1]` is `" using "` -> not negated.
     - `named_text` = `"T-009 is ,  using empirical Bayes"`.
     - `re.search(r"\b[TSH]-\d+\b", named_text)` matches `"T-009"` -> returns `True`!
     100% verified!
   - Trace `"Empirical Bayes from non-farm payrolls family"` and `"Empirical Bayes (excluding unrelated FOMC rows) from T-009"`:
     - `"Empirical Bayes from non-farm payrolls family"`:
       `jm` matches `"Empirical Bayes"` at 0 -> `window = ""` -> not negated.
       `_NEGATION_RE` matches `"non"` in `"non-farm"` (`\b` between ` ` and `n`, `\b` between `n` and `-`).
       `named_text` = `"Empirical Bayes from "`.
       No `[TSH]-\d+`, no `family/thesis/market/source` in `named_text` -> returns `False`!
     - `"Empirical Bayes (excluding unrelated FOMC rows) from T-009"`:
       `jm` matches `"Empirical Bayes"` at 0 -> `window = ""` -> not negated.
       `_NEGATION_RE` matches `"unrelated"`.
       `named_text` = `"Empirical Bayes (excluding "`.
       `"T-009"` was after `"unrelated"` -> stripped -> returns `False`!
     100% verified!

   Keep the response concrete, terse, no praise, exact format requested, ending with `VERDICT: BLOCKER`.### 1. BLOCKERs

1. **Predicate negation bypasses `_prior_justified`, while `\bnon\b` and post-parenthetical names falsely fail** (`scanner/gate_check.py`, lines 1452–1453, 1524–1530):
   ```python
   _NEGATION_RE = re.compile(r"\b(no|not|without|unrelated|never|non)\b",
                             re.I)
   ...
               named_text = ", ".join(
                   _NEGATION_RE.split(part, maxsplit=1)[0]
                   for part in clause.split(","))
               if (re.search(r"\b[TSH]-\d+\b", named_text)
                       or _named_generic_word(named_text)):
                   return True
   ```
   - **Gate bypass (false positive)**: Keeping text before the first negation in each comma-part assumes negation always precedes the name (`"No related market in CPI family, ..."`). Standard predicate negation puts the subject *before* the negation word:
     - `"CPI family is unrelated, using empirical Bayes"` -> `named_text` = `"CPI family is ,  using empirical Bayes"` -> **returns `True`**.
     - `"T-009 is not related, using empirical Bayes"` -> `named_text` = `"T-009 is ,  using empirical Bayes"` -> **returns `True`**.
     - `"Kalshi market without comps, using empirical Bayes"` -> **returns `True`**.
     In all of these, `window.rsplit(",", 1)[-1]` shields `"empirical Bayes"` from the earlier negation, and `named_text` retains the negated name from the earlier comma-part, letting an unnamed/negated non-default prior through the gate.
   - **False rejection on hyphenated `non-*` and word order**:
     - Because `-` is `\W`, `\bnon\b` matches `"non"` in `"non-farm"`, `"non-US"`, `"non-parametric"`, etc. `"Empirical Bayes from non-farm payrolls family"` truncates `named_text` to `"Empirical Bayes from "` and **returns `False`**.
     - Truncating the rest of the comma-part makes validity depend on phrase order: `"Empirical Bayes from T-009 (excluding unrelated FOMC rows)"` passes, whereas `"Empirical Bayes (excluding unrelated FOMC rows) from T-009"` strips `"from T-009"` and **returns `False`**.
   - **Fix**: Strip/ignore parentheticals that contain `_NEGATION_RE` first, drop any comma-part containing top-level `_NEGATION_RE` entirely (a negated comma-part cannot supply a positive name regardless of whether the name is before or after `"not"`/`"unrelated"`), and prevent `\bnon\b` from matching hyphenated non-negation prefixes like `non-farm` / `non-US` (or require `non-?related` if that was the target).

---

### 2. MINORs

1. **`_SENT_END` splits clauses mid-sentence when `etc.` precedes a proper noun, acronym, ID, or `(`** (`scanner/gate_check.py`, lines 1450–1451, 1510–1511):
   ```python
   _SENT_END = (r"(?<!\be\.g)(?<!\bi\.e)(?<!\bvs)(?<!\bcf)[.!?]"
                r"(?!(?<=\betc\.)\s+(?-i:[a-z]))")
   ```
   The negative lookahead only suppresses splitting when `etc.` is followed by `\s+[a-z]`. In `"Empirical Bayes from T-001, T-002, etc. (CPI family)"` or `"Empirical Bayes from rates, FX, etc. Kalshi market"`, the next character after `\s+` is `(` or `K`, so `re.split` breaks the clause at `etc.` and separates the trigger from its name, returning `False`.

2. **`[cC](?!\w)` matches single-letter `c`/`C` before hyphens** (`scanner/gate_check.py`, lines 1081, 1162):
   ```python
   r"\s*((?:[cC]|¢)(?!\w)|[cC]ents?(?!\w))?"
   ```
   `-` is not `\w`, so `"$0.05 C-tier"` or `"$0.05 c-stat"` matches `"C"`/`"c"` as a cent unit (failing closed on `$`, or scaling un-dollar-signed `"0.05 c-stat"` as cents). Use `(?![\w-])` on the `[cC](?:ents?)?` branch.

---

### 2b. PONYTAIL pass

1. **Duplicated and verbose cent-unit regex** (`scanner/gate_check.py`, lines 1081, 1162):
   `((?:[cC]|¢)(?!\w)|[cC]ents?(?!\w))?` is copy-pasted in two places in `_chain_value` (the exact pattern that caused `_SENT_END` drift). Collapse both branches into one shared constant:
   ```python
   _CENT_UNIT = r"((?:¢|[cC](?:ents?)?)(?![\w-]))?"
   ```
2. **Unnecessary capturing group in `_NEGATION_RE`** (`scanner/gate_check.py`, line 1452):
   `r"\b(no|not|without|unrelated|never|non)\b"` uses a capturing group, causing `_NEGATION_RE.split(...)` to materialize captured delimiters in the split list. Use non-capturing `(?:...)`.
3. **23-line docstring duplicating implementation details** (`scanner/gate_check.py`, lines 1487–1509):
   `_prior_justified`'s docstring narrates every regex branch and test vector in prose (already drifting once — see the `before` -> `after` fix on line 1494). Collapse to a 4-line contract summary and let `selftest()` hold the examples.

---

### 3. Missing context (cannot judge from diff alone)

1. **`_chain_value` lines 1050–1077, 1085–1157, and 1165–1200**:
   - Line 1078 begins with `else:`; cannot verify whether the preceding `if` branch or the parenthesised-expression branch ending at line 1158 (`pos = close_i + 1`) has another `(c|¢)` unit regex that was not updated.
   - Cannot verify that all downstream checks on `fm.group(3)` and `m3.group(2)` test truthiness rather than `in ("c", "¢")` when scaling bare cent figures like `"5 cents"` or `"5C"` (selftest line 3634 only tests `"$5 cents"` -> `None`, not `"5 cents"` -> `5.0`).
2. **`_named_generic_word` lines 1456–1469**:
   - Cannot see how `before` and `words` are tokenized (specifically whether punctuation/commas block `words[-2:]` from matching a capitalised word across a comma boundary).

VERDICT: BLOCKER

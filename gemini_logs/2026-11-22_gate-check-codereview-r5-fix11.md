# Code review — gate-check-codereview-r5-fix11 (2026-11-22)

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
diff --git a/tmp/r5fix2/base_fix10.py b/scanner/gate_check.py
index 3194c09..1f2641c 100644
--- a/tmp/r5fix2/base_fix10.py
+++ b/scanner/gate_check.py
@@ -1078,7 +1078,7 @@ def _chain_value(expr):
     else:
         fm = re.search(
             r"([+-]?)\s*\$?\s*(\d+(?:\.\d+)?|\.\d+)"
-            r"\s*((?:[cC]|¢)(?!\w)|[cC]ents?(?!\w))?", expr)
+            r"\s*" + _CENT_UNIT, expr)
         if not fm:
             return None
         # A leading number glued to a word is a hyphenated label, not
@@ -1159,7 +1159,7 @@ def _chain_value(expr):
             continue
         m3 = re.match(
             r"\$?\s*([+-]?(?:\d+(?:\.\d+)?|\.\d+))"
-            r"\s*((?:[cC]|¢)(?!\w)|[cC]ents?(?!\w))?",
+            r"\s*" + _CENT_UNIT,
             expr[j:])
         if not m3:
             break
@@ -1437,20 +1437,66 @@ def _resolve_plan_positions(plan, when):
     return positions, problems
 
 
+# A cent unit after a number: 'c' / 'C' / '¢' / 'cent' / 'cents'.
+# Word-bounded AND hyphen-bounded ('$5 cost' is a dollar figure,
+# '$0.05 C-tier' is a tier label, not cents; '$5 cents' IS a cent
+# unit and contradicts the '$'). Shared by the two term regexes in
+# _chain_value so they cannot drift apart.
+_CENT_UNIT = r"((?:¢|[cC](?:ents?)?)(?![\w-]))?"
 # A sentence-ending '.' / '!' / '?' that is NOT inside a common
 # abbreviation: 'e.g.', 'i.e.', 'vs.', 'cf.' never end a sentence;
-# 'etc.' ends one only before a capitalised word ('No history etc.
-# Empirical Bayes...' is two sentences; 'markets etc. and other
-# sources' is one). Used by _prior_justified (clause split) and
-# _named_generic_word (sentence-start check) so the two cannot drift
-# apart again — the drift is what made 'Cf.' a sentence start in
-# one place and an abbreviation in the other. Always use with
-# flags=re.I (the (?-i:[a-z]) keeps the capital test case-sensitive
-# under re.I).
+# 'etc.' ends a list, not a sentence — it ends one only before a
+# new sentence, and a new sentence here starts with the trigger
+# phrase ('No history etc. Empirical Bayes...' splits; 'rates, FX,
+# etc. Kalshi market' and 'etc. (CPI family)' do not). Used by
+# _prior_justified (clause split) and _named_generic_word
+# (sentence-start check) so the two cannot drift apart again — the
+# drift is what made 'Cf.' a sentence start in one place and an
+# abbreviation in the other. Always use with flags=re.I.
 _SENT_END = (r"(?<!\be\.g)(?<!\bi\.e)(?<!\bvs)(?<!\bcf)[.!?]"
-             r"(?!(?<=\betc\.)\s+(?-i:[a-z]))")
-_NEGATION_RE = re.compile(r"\b(no|not|without|unrelated|never|non)\b",
-                          re.I)
+             r"(?!(?<=\betc\.)(?!"
+             r"\s+(?:empirical\s+bayes|related\s+"
+             r"(?:thesis|theses|family|market))))")
+# A negation word. 'non' counts only as a standalone word, never
+# as a hyphenated prefix ('non-farm payrolls' is a name, not a
+# negation). Non-capturing: _strip_negated_parens embeds the
+# pattern in a larger regex.
+_NEGATION_RE = re.compile(
+    r"\b(?:no|not|without|unrelated|never|non(?![\w-]))\b", re.I)
+# Predicate negation inside a comma-part: the subject before it is
+# negated ('CPI family is unrelated', 'T-009 is not related',
+# 'CPI family has no related market', 'Kalshi market without
+# comps'). 'has/have no' counts only before 'related'/'unrelated'
+# ('T-009 has no missing rows' still names T-009; 'CPI family with
+# no unrelated rows' still names the family — the negation scopes
+# over the rows, not the subject).
+_PRED_NEG_RE = re.compile(
+    r"\b(?:is|was|are|were)\s+(?:not|unrelated|never)\b"
+    r"|\b(?:has|have)\s+no\s+(?:related|unrelated)\b"
+    r"|\bwithout\b", re.I)
+
+
+def _strip_negated_parens(text):
+    """Drop (...) groups containing a negation word ('(excluding
+    unrelated FOMC rows)', '(no source)'). A negated parenthetical
+    scopes only over its own contents, so removing it lets a name
+    on either side survive regardless of word order. Loops to
+    handle nesting."""
+    pat = re.compile(r"\([^()]*" + _NEGATION_RE.pattern + r"[^()]*\)",
+                     re.I)
+    prev = None
+    while prev != text:
+        prev = text
+        text = pat.sub("", text)
+    return text
+
+
+def _is_negated_part(part):
+    """Is this comma-part negated as a source? True when it starts
+    with a negation word ('No related market...', 'no source') or
+    contains a predicate negation (see _PRED_NEG_RE)."""
+    p = part.strip()
+    return bool(_NEGATION_RE.match(p)) or bool(_PRED_NEG_RE.search(p))
 
 
 def _named_generic_word(note):
@@ -1459,8 +1505,9 @@ def _named_generic_word(note):
     it ('CPI family', 'Senate control thesis') names it; a bare
     adjective ('similar market', 'our thesis', 'a family',
     'without source') does not. The pronoun 'I' is not a name, and
-    a capital at the start of the note or a sentence ('Related
-    market.') is not a name either."""
+    a Titlecase capital at the start of the note or a sentence
+    ('Related market.') is not a name either — but an all-caps
+    acronym ('CPI', 'FOMC') is a name even there."""
     for gm in re.finditer(
             r"\b(?:famil(?:y|ies)|thes(?:is|es)|markets?|sources?)\b",
             note, re.I):
@@ -1485,31 +1532,26 @@ def _named_generic_word(note):
 
 def _prior_justified(note):
     """Is a non-default prior's note a POSITIVE, NAMED empirical-Bayes
-    justification? The note is split into clauses ONCE, on ';' /
-    newline / sentence punctuation (see _SENT_END) — one definition
-    of a clause for both the negation window and the name check, so
-    the two cannot disagree about where a clause ends. Inside one
-    clause, a negation counts only when it modifies the justification
-    itself ('no empirical Bayes', 'unrelated family'), and only
-    after the last comma ('no source, empirical Bayes from T-009'
-    is not negated by the earlier comma-part); a negated first
-    trigger does not hide a valid later one. The NAME must sit in
-    the same clause as a non-negated trigger ('No related market in
-    CPI family; using empirical Bayes' does not justify the
-    trigger), before the first negation word in its comma-part
-    ('No related market in CPI family, using empirical Bayes' does
-    not justify it either — the only mention of the CPI family
-    follows 'No'; 'Empirical Bayes from T-009 (excluding unrelated
-    FOMC rows)' still passes, because the id precedes the
-    parenthetical). A comma does NOT split the clause for the name
-    ('Empirical Bayes, from CPI family' is named). The name is a
-    thesis / source id or a qualified family / thesis / market /
-    source (see _named_generic_word) — a bare 'empirical bayes'
-    with no source is not a named justification ('related family
-    T-009' passes on the id)."""
+    justification? The note is split into clauses ONCE (see
+    _SENT_END). Inside one clause, a negation counts only when it
+    modifies the justification itself, and only after the last comma;
+    a negated first trigger does not hide a valid later one. The NAME
+    must sit in the same clause as a non-negated trigger, in a
+    comma-part that is not negated as a source (see
+    _is_negated_part — a part starting with 'No', or whose subject
+    is predicate-negated, cannot supply a name). Negated
+    parentheticals are stripped first, so a name on either side of
+    one survives. The name is a thesis / source id or a qualified
+    family / thesis / market / source (see _named_generic_word); a
+    bare 'empirical bayes' with no source is not a named
+    justification. A comma does NOT split the clause for the name
+    ('Empirical Bayes, from CPI family' is named). Known limits: a
+    bare postpositive 'unrelated' with no copula ('CPI family
+    unrelated') is not caught."""
     clauses = re.split(r";|\n|" + _SENT_END + r"(?:\s+|$)",
                        note, flags=re.I)
     for clause in clauses:
+        clause = _strip_negated_parens(clause)
         for jm in re.finditer(
                 r"empirical\s+bayes|related\s+(thesis|theses|family|"
                 r"market)", clause, re.I):
@@ -1517,13 +1559,9 @@ def _prior_justified(note):
             window = window.rsplit(",", 1)[-1]
             if _NEGATION_RE.search(window):
                 continue  # this trigger is negated; try the next one
-            # The name must come from before the first negation
-            # word in its comma-part (see the docstring): a name
-            # after 'No' / 'unrelated' in the same part is negated,
-            # but a name before it is not.
             named_text = ", ".join(
-                _NEGATION_RE.split(part, maxsplit=1)[0]
-                for part in clause.split(","))
+                part for part in clause.split(",")
+                if not _is_negated_part(part))
             if (re.search(r"\b[TSH]-\d+\b", named_text)
                     or _named_generic_word(named_text)):
                 return True
@@ -3624,6 +3662,28 @@ def selftest():
            "a negated justification does not count")
     expect(not _prior_justified("empirical bayes"),
            "a bare 'empirical bayes' does not name anything")
+    # --- Fix-delta round 11 (Carbon r5-fix10 review, BLOCKER verdict):
+    # a cent unit is hyphen-bounded; a negated parenthetical is
+    # stripped before the name check; a comma-part whose subject is
+    # predicate-negated cannot supply a name; 'etc.' ends a clause
+    # only before the trigger phrase.
+    expect(_stated_net_edge("Net edge: $0.05 C-tier") == 5.0,
+           "a dollar figure before a hyphenated c-word parses")
+    expect(_prior_justified(
+        "CPI family is unrelated, using empirical Bayes") is False,
+        "a predicate-negated subject does not name the prior")
+    expect(_prior_justified(
+        "Empirical Bayes (excluding unrelated FOMC rows) from T-009"),
+        "a name after a negated parenthetical still counts")
+    expect(_prior_justified(
+        "Empirical Bayes from non-farm payrolls family T-009"),
+        "'non-farm' is a name, not a negation")
+    expect(_prior_justified(
+        "Empirical Bayes from rates, FX, etc. Kalshi market"),
+        "'etc.' before a proper noun does not split the clause")
+    expect(_prior_justified(
+        "CPI family with no unrelated rows, empirical bayes"),
+        "a negation scoping over rows does not un-name the family")
     # --- Fix-delta round 10 (Carbon r5-fix9 review, MINOR verdict):
     # a cent unit is word-bounded ('$5 cost' parses as $5); the
     # sentence-end pattern is shared and case-insensitive; a name

```


## Review

### 1. BLOCKERs

* **Nested parentheticals corrupt outer clauses instead of scoping locally**
  ```python
  def _strip_negated_parens(text):
      ...
      pat = re.compile(r"\([^()]*" + _NEGATION_RE.pattern + r"[^()]*\)",
                       re.I)
      prev = None
      while prev != text:
          prev = text
          text = pat.sub("", text)
      return text
  ```
  If an *inner* parenthetical does NOT contain a negation word (`(e.g. CPI)`), it is not stripped on pass 1, leaving `(` and `)` inside an *outer* negated parenthetical (`(no source (e.g. CPI) found)`), so `[^()]*` never matches the outer group and the negated name `CPI` survives. Conversely, if an *inner* parenthetical DOES contain a negation word (`(T-009 (no missing rows) empirical bayes)`), pass 1 strips `(no missing rows)`, exposing `T-009  empirical bayes` inside outer parens with no negation left—or if the outer parens had another negation, strips the valid `T-009` too.

* **Regression: valid comma-part discarded when a negated clause or prepositional phrase follows the valid justification**
  ```python
  _PRED_NEG_RE = re.compile(
      r"\b(?:is|was|are|were)\s+(?:not|unrelated|never)\b"
      r"|\b(?:has|have)\s+no\s+(?:related|unrelated)\b"
      r"|\bwithout\b", re.I)
  ...
  named_text = ", ".join(
      part for part in clause.split(",")
      if not _is_negated_part(part))
  ```
  Previously, `_NEGATION_RE.split(part, maxsplit=1)[0]` preserved any name *before* the negation word in a comma-less clause. Now `_is_negated_part` drops the *entire* `part` if `_PRED_NEG_RE` matches anywhere inside it:
  1. `"Empirical Bayes from T-009 without FOMC outliers"` (no commas) contains `\bwithout\b` → `_is_negated_part` is `True` → `named_text` becomes `""` → returns `False` on a valid justification.
  2. `"Empirical Bayes from CPI family while FOMC family is unrelated"` contains `is unrelated` → entire part dropped → returns `False`.
  3. Conversely, `"Empirical Bayes from no CPI family"` has no comma, does not start with a negation word, and does not match `_PRED_NEG_RE`: `window` (`"Empirical Bayes "`) has no negation, `_is_negated_part` is `False`, so `"CPI family"` is now falsely accepted as a positive named justification (previously rejected because `"CPI family"` came after `"no"`).

* **`_CENT_UNIT` defined 360 lines after `_chain_value` references it**
  ```python
  # line 1081:
  r"\s*" + _CENT_UNIT, expr)
  ...
  # line 1445:
  _CENT_UNIT = r"((?:¢|[cC](?:ents?)?)(?![\w-]))?"
  ```
  If anything at module import time (between lines 1085 and 1445) calls `_chain_value`, this raises `NameError: name '_CENT_UNIT' is not defined`. Define module constants *before* functions that reference them.

---

### 2. MINORs

* **Module-level regex recompiled on every call**
  ```python
  def _strip_negated_parens(text):
      pat = re.compile(r"\([^()]*" + _NEGATION_RE.pattern + r"[^()]*\)",
                       re.I)
  ```
  Hoist `_NEG_PAREN_RE` to module level alongside `_NEGATION_RE`.

* **`_SENT_END` after `etc.` misses sentences starting with anything other than the exact trigger words**
  ```python
  _SENT_END = (r"(?<!\be\.g)(?<!\bi\.e)(?<!\bvs)(?<!\bcf)[.!?]"
               r"(?!(?<=\betc\.)(?!"
               r"\s+(?:empirical\s+bayes|related\s+"
               r"(?:thesis|theses|family|market))))")
  ```
  `"No related market in CPI family etc. Using empirical Bayes"` will NOT split at `etc.` because the next sentence starts with `"Using"`, not `"empirical bayes"`. As a result, `"CPI family"` leaks across the sentence boundary into the second sentence and falsely justifies `"Using empirical Bayes"`. Also, `_SENT_END` is shared with `_named_generic_word` (per the comment), where hardcoding `empirical bayes | related ...` as the only possible sentence start after `etc.` breaks general sentence-start detection.

---

### 2b. PONYTAIL pass

* **Round 11 of regex Whac-A-Mole on English prose grammar (`_SENT_END`, `_NEGATION_RE`, `_PRED_NEG_RE`, `_strip_negated_parens`, `_is_negated_part`)**
  The selftest comment literally says `# --- Fix-delta round 11`. You now have 5 interlocking regexes with double-negative lookaheads (`(?!(?<=\betc\.)(?!...))`) trying to parse English negation scope, copulas, prepositional phrases, and abbreviations out of a free-text `note` field—and as shown in BLOCKERs above, fixing 5 synthetic adversarial strings broke 3 equally natural ones.
  *Simpler alternative:* Require structured fields or an explicit citation tag in the plan/schema (e.g., `prior_source: "T-009"` or `[source: CPI family]`) instead of NLP-via-regex on free-form prose, collapsing ~110 lines of brittle English parser into a 5-line tag/field check.

---

### 3. Missing context

* **Lines 1085–1437 and `_chain_value` callers / capture-group consumers:** In `_chain_value`, the old regex was `((?:[cC]|¢)(?!\w)|[cC]ents?(?!\w))?` (1 capture group) and `_CENT_UNIT` is `((?:¢|[cC](?:ents?)?)(?![\w-]))?` (also 1 capture group), which preserves group indices, and hyphen-bounding means `"10c-20c"` no longer matches `"10c"` as cents (it matches `"10"` with no cent unit, then `- 20c`). Cannot tell without the rest of `_chain_value` whether `"10c-20c"` or `"5c-off"` is meant to reject or compute arithmetic, or whether anything between lines 1085 and 1445 invokes `_chain_value` at import time.
* **`_named_generic_word` body (lines 1510–1530):** The docstring was updated to claim all-caps acronyms at sentence start count while Titlecase does not, and `_named_generic_word` shares `_SENT_END`, whose `etc.` behavior changed completely in this diff; cannot verify how `_named_generic_word` uses `_SENT_END` without seeing lines 1510–1530.

VERDICT: BLOCKER

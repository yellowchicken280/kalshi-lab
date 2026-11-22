# Code review — gate-check-codereview-r5-fix5 (2026-11-22)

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
diff --git a/tmp/r5fix2/base_fix4.py b/scanner/gate_check.py
index d9a97eb..287facb 100644
--- a/tmp/r5fix2/base_fix4.py
+++ b/scanner/gate_check.py
@@ -1008,6 +1008,20 @@ def parse_arming_bars(section):
     return bars
 
 
+def _matching_paren(s, open_i):
+    """Index of the ')' matching the '(' at open_i (depth-counted),
+    or None if unclosed."""
+    depth = 0
+    for i in range(open_i, len(s)):
+        if s[i] == "(":
+            depth += 1
+        elif s[i] == ")":
+            depth -= 1
+            if depth == 0:
+                return i
+    return None
+
+
 def _chain_value(expr):
     """Value of a 'first number + signed terms' fragment: '5.0c gross
     - 7.5c fee' -> -2.5. A sign before '(' distributes over the whole
@@ -1036,26 +1050,25 @@ def _chain_value(expr):
     m0 = re.match(r"([+-]?)\s*(\(+)", expr)
     if m0:
         open_i = m0.start(2)
-        depth, close_i = 0, None
-        for i in range(open_i, len(expr)):
-            if expr[i] == "(":
-                depth += 1
-            elif expr[i] == ")":
-                depth -= 1
-                if depth == 0:
-                    close_i = i
-                    break
+        close_i = _matching_paren(expr, open_i)
         if close_i is None:
             return None  # unclosed group: no value
         inner = _chain_value(expr[open_i + 1:close_i])
         if inner is None:
             # Annotation group ('(gross) 5.0c', '(T-2 settlement)
-            # 5.0c'): skip it and parse the rest as the value.
-            return _chain_value(expr[close_i + 1:])
+            # 5.0c'): skip it and parse the rest as the value — but
+            # the leading sign still applies ('-(gross) 5.0c' is
+            # -5.0c, not +5.0c).
+            rest = _chain_value(expr[close_i + 1:])
+            if rest is None:
+                return None
+            return -rest if m0.group(1) == "-" else rest
         v = -inner if m0.group(1) == "-" else inner
         pos = close_i + 1
     else:
-        fm = re.search(r"([+-]?)\s*\$?\s*([\d.]+)\s*(?:c|¢)?", expr)
+        fm = re.search(
+            r"([+-]?)\s*\$?\s*(\d+(?:\.\d+)?|\.\d+)"
+            r"\s*(?:c|¢)?", expr)
         if not fm:
             return None
         # A leading number glued to a word is a hyphenated label, not
@@ -1092,7 +1105,11 @@ def _chain_value(expr):
                 if not wm or wm.group(1).lower() not in (
                         "gross", "net", "fee", "fees", "cent", "cents",
                         "cost", "costs", "loss"):
-                    m2 = re.search(r"[+-]?[\d.]+", expr[sign_i + 1:])
+                    # Anchored match: an unanchored search would run
+                    # past the hyphenated word and eat a LATER real
+                    # term ('5.0c pre-fee - 2.0c' must keep '- 2.0c').
+                    m2 = re.match(r"[+-]?(?:\d+(?:\.\d+)?|\.\d+)",
+                                  expr[sign_i + 1:])
                     pos = sign_i + 1 + (m2.end() if m2 else 0)
                     continue
         sign = expr[sign_i]
@@ -1108,26 +1125,23 @@ def _chain_value(expr):
                 j += 1
         if j < len(expr) and expr[j] == "(":
             # Group term: distribute the sign over the whole group
-            # (depth-counted; recursion handles nesting and a sign
-            # inside the group, e.g. '- (-(2 - 1) + 1.5)').
-            depth, close_i = 0, None
-            for i in range(j, len(expr)):
-                if expr[i] == "(":
-                    depth += 1
-                elif expr[i] == ")":
-                    depth -= 1
-                    if depth == 0:
-                        close_i = i
-                        break
+            # (recursion handles nesting and a sign inside the
+            # group, e.g. '- (-(2 - 1) + 1.5)'). A group with no
+            # number in it ('5.0c - (TBD)') is an unknown term, not
+            # an annotation: fail closed instead of silently
+            # dropping the subtraction.
+            close_i = _matching_paren(expr, j)
             if close_i is None:
                 break
             inner = _chain_value(expr[j + 1:close_i])
             if inner is None:
-                break
+                return None
             v = v + inner if sign == "+" else v - inner
             pos = close_i + 1
             continue
-        m3 = re.match(r"\$?\s*([+-]?[\d.]+)\s*(?:c|¢)?", expr[j:])
+        m3 = re.match(
+            r"\$?\s*([+-]?(?:\d+(?:\.\d+)?|\.\d+))\s*(?:c|¢)?",
+            expr[j:])
         if not m3:
             break
         try:
@@ -1182,8 +1196,11 @@ def _stated_net_edge(head):
             continue
         # Dollar-denominated edges ('$0.05 - $0.08') are dollars,
         # not cents — convert, but only when no cent figure appears
-        # (a mixed '5.0c - $0.03' is gibberish; leave it).
-        if "$" in expr and not re.search(
+        # (a mixed '5.0c - $0.03' is gibberish; leave it) and the
+        # '$' is on a real term, not a trailing annotation
+        # ('5.0 - 2.5 ($100 notional)' stays 2.5c).
+        bare = re.sub(r"\([^)]*\)", "", expr)
+        if "$" in bare and not re.search(
                 r"[\d.]\s*(?:c(?!\w)|cents?|¢)", expr):
             v = round(v * 100, 2)
         # Cent figure: round to 2dp (19.9-3-1 is 15.8999... in
@@ -1454,18 +1471,34 @@ def check_bayes_math(thesis_id, section, probationary):
         negated = bool(jm) and bool(re.search(
             r"\b(no|not|without|unrelated|never|non)\b",
             note[max(0, jm.start() - 30):jm.start()], re.I))
-        gm = re.search(r"\b(family|thesis|market|source)\b",
-                       note, re.I)
         # The generic word must be qualified by a NAME: a capitalised
         # word in the two words before it ('CPI family', 'Senate
         # control thesis'). A bare adjective ('similar market',
         # 'our thesis', 'a family', 'without source') does not name
-        # anything; a sentence-start capital does not count (only
-        # the two words before the generic word are examined).
-        before_words = re.findall(r"[A-Za-z][\w-]*",
-                                  note[:gm.start()] if gm else "")
-        named_generic = bool(gm) and any(
-            w[0].isupper() for w in before_words[-2:])
+        # anything. Every generic-word match is examined (the first
+        # may be unqualified while a later one is named: 'our market
+        # uses empirical Bayes from CPI family'), and a capital at
+        # the start of the note or a sentence ('Related market.')
+        # does not count as a name.
+        named_generic = False
+        for gm in re.finditer(
+                r"\b(?:famil(?:y|ies)|thes(?:is|es)|market|source)s?\b",
+                note, re.I):
+            before = note[:gm.start()]
+            words = [(m.group(0), m.start()) for m in
+                     re.finditer(r"[A-Za-z][\w-]*", before)]
+            for w, wi in words[-2:]:
+                if not w[0].isupper():
+                    continue
+                j = wi - 1
+                while j >= 0 and note[j] in " \t":
+                    j -= 1
+                if wi == 0 or (j >= 0 and note[j] in ".!?"):
+                    continue  # sentence-start capital: not a name
+                named_generic = True
+                break
+            if named_generic:
+                break
         named = bool(jm) and (
             re.search(r"\b[TSH]-\d+\b", note) or named_generic)
         justified = bool(jm) and bool(named) and not negated
@@ -3482,6 +3515,22 @@ def selftest():
            "a range with the unit on the first bound only is a range")
     expect(_stated_net_edge("Net edge: -4 \u2013 -2") is None,
            "a negative range states no single edge")
+    # --- Fix-delta round 5 (Carbon r5-fix4 review): the hyphen skip
+    # must not eat a later real term; a subtracted unparseable group
+    # fails closed; a leading sign survives an annotation group.
+    expect(_stated_net_edge("Net edge: 5.0c pre-fee - 2.0c") == 3.0,
+           "'pre-fee - 2.0c' keeps the later subtraction")
+    expect(_stated_net_edge("Net edge: 5.0c pre-tax - 7.5c") == -2.5,
+           "'pre-tax - 7.5c' keeps the later subtraction")
+    expect(_stated_net_edge("Net edge: 5.0c - (TBD)") is None,
+           "'5.0c - (TBD)' is an unknown subtraction, not 5.0c")
+    expect(_stated_net_edge("Net edge: -(gross) 5.0c") == -5.0,
+           "a leading minus survives an annotation group")
+    expect(_stated_net_edge("Net edge: e.g. 5.0c - 2.0c") == 3.0,
+           "'e.g.' does not abort the parse")
+    expect(_stated_net_edge("Net edge: 5.0 - 2.5 ($100 notional)")
+           == 2.5,
+           "a '$' in a trailing annotation does not convert to cents")
     # Probationary negations with a leftover plan file (T-018's plan
     # exists): a graduated status takes the full path.
     grad = ("## T-018\n- **Status:** Graduated from probationary "

```


## Review

**1. BLOCKERs**

* **100x net-edge miscalculation on parenthesized dollar expressions:**
  ```python
  bare = re.sub(r"\([^)]*\)", "", expr)
  if "$" in bare and not re.search(
          r"[\d.]\s*(?:c(?!\w)|cents?|¢)", expr):
      v = round(v * 100, 2)
  ```
  `re.sub(r"\([^)]*\)", "", expr)` unconditionally strips all parenthesized groups—not just annotations, but also valid arithmetic groups that `_chain_value` evaluated! 
  1. For `($0.05 - $0.02)` or `$0.05 - ($0.02 + $0.01)`: `v` evaluates to `0.03`. If the `$` signs were all inside parentheses (e.g. `($0.05 - $0.02)` or `0.05 - ($0.02)`), `bare` has no `$`, so `v` is NOT multiplied by 100 (`0.03c` instead of `3.0c`).
  2. For nested annotations like `5.0 - 2.5 ($100 (max) notional)`: the non-nested regex strips `(max)`, leaving `5.0 - 2.5 ($100  notional)`, so `$` remains in `bare` and `2.5` is multiplied by 100 into `250.0c`!

* **Silent truncation on unclosed parenthesized subtraction (fails open instead of closed):**
  ```python
  close_i = _matching_paren(expr, j)
  if close_i is None:
      break
  ```
  Line 1054 returns `None` when a leading `(` is unclosed, and line 1138 was specifically changed to `return None` so `5.0c - (TBD)` fails closed instead of dropping the subtraction. Yet line 1134–1135 still `break`s on `close_i is None`, meaning a typo like `5.0c - (2.0c + 1.0c` silently drops the entire subtracted group and returns `+5.0c`! Should `return None`.

* **Sign distribution bug after leading annotation group:**
  ```python
  rest = _chain_value(expr[close_i + 1:])
  if rest is None:
      return None
  return -rest if m0.group(1) == "-" else rest
  ```
  If `expr` is `-(fee) 2.0c + 5.0c`, the `-` belongs to the first term (`-2.0 + 5.0 = +3.0`), NOT the entire remainder of the chain. Negating `rest = _chain_value(" 2.0c + 5.0c")` turns `+ 5.0c` into `- 5.0c`, returning `-7.0c` instead of `+3.0c`!

---

**2. MINORs**

* **Newline / whitespace blindspot in sentence-start check (`check_bayes_math`):**
  ```python
  while j >= 0 and note[j] in " \t":
      j -= 1
  if wi == 0 or (j >= 0 and note[j] in ".!?"):
      continue  # sentence-start capital: not a name
  ```
  `note[j] in " \t"` misses `\n` and `\r` (multi-line markdown notes or bullet points), `j < 0` (when `note` has leading spaces, so `wi > 0` and `j == -1`), and closing quotes/parens after punctuation like `."` or `.)`. Use `j < 0 or note[j] in ".!?\n"` after `str.isspace()` (and optionally skip `)"'`).
* **Plural typo in `check_bayes_math` regex:** `r"\b(?:famil(?:y|ies)|thes(?:is|es)|market|source)s?\b"` matches nonsense words `familys`, `thesiss`, `thesess` because `s?` applies to the whole alternation instead of `(?:markets?|sources?)`.
* **Missing selftests for `check_bayes_math`:** The diff adds 6 selftests for `_stated_net_edge` / `_chain_value`, but zero selftests for the rewritten `check_bayes_math` logic.

---

**2b. PONYTAIL pass**

* **Sentence-start backward character scan (`check_bayes_math`, lines 1490–1499):** Manually indexing backwards with `while j >= 0` is verbose and buggy (missed leading spaces / newlines). Collapse lines 1490–1499 into a regex check on `before[:wi]`:
  ```python
  if w[0].isupper() and not re.search(r"(?:^|[.!?\n])\s*$", before[:wi]):
      named_generic = True
      break
  ```

---

**3. Context missing**

* Cannot see lines 1069–1104 of `_chain_value` (how `pos` and `sign_i` advance, or how hyphenated labels on the first term are skipped) or lines 1150–1195 of `_stated_net_edge` (how `expr` is sliced out of `head` before `$` conversion).
* Cannot see if `gate_check.py` sits strictly offline (CI markdown linter) or gates live deployment/sizing automatedly.

VERDICT: BLOCKER

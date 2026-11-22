# Code review — gate-check-codereview-r5-fix4 (2026-11-22)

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
diff --git a/tmp/r5fix2/base_fix3.py b/scanner/gate_check.py
index d0c96e8..d9a97eb 100644
--- a/tmp/r5fix2/base_fix3.py
+++ b/scanner/gate_check.py
@@ -446,6 +446,13 @@ def _norm_text(s):
             return m.group(0)
         if not before or before[-1] in ":(=":
             return "-"  # attached dash at start / after : ( =
+        # Attached dash after a unit inside an equation ('5.0c–7.5c =
+        # -2.5c') is a minus; a bare '2c–4c' is a range.
+        if re.match(r"\s*\$?\s*[+-]?[\d.]+\s*(?:c(?!\w)|cents?|¢)",
+                    s[m.end():]):
+            clause = re.split(r"[\n,;]", s[m.end():], maxsplit=1)[0]
+            if "=" in clause:
+                return "-"
         return m.group(0)  # attached dash after a word: punctuation
 
     return re.sub(r"(\s*)[–—](?=\s*\$?[\d])", _dash, s)
@@ -1004,51 +1011,107 @@ def parse_arming_bars(section):
 def _chain_value(expr):
     """Value of a 'first number + signed terms' fragment: '5.0c gross
     - 7.5c fee' -> -2.5. A sign before '(' distributes over the whole
-    group ('5 - (2 + 1)' -> 2, not 5 - 2 + 1 = 4). A sign glued to a
-    word is a hyphen, not a term ('(T-2 settlement)' subtracts
-    nothing); only 'c'/'C' after a digit is a unit ('5.0c-7.5c' is a
-    subtraction, '2d-1' is an identifier). A digit in a gap ends the
-    chain. Returns None if no number is found."""
-    fm = re.search(r"([+-]?[\d.]+)\s*(?:c|¢)?", expr)
-    if not fm:
-        return None
-    # A leading number glued to a word is a hyphenated label, not a
-    # value ('(T-2 settlement)' states no edge).
-    if fm.start() > 0 and expr[fm.start() - 1].isalpha():
-        prev = expr[fm.start() - 2] if fm.start() >= 2 else ""
-        if not prev.isdigit():
+    group ('5 - (2 + 1)' -> 2, not 5 - 2 + 1 = 4), including a
+    LEADING group ('-(2.5c + 1.0c)' -> -3.5; a leading annotation
+    group ('(gross) 5.0c') is skipped and the rest is parsed). A
+    double sign flips ('5 - -2.5' -> 7.5, '5 - -(2 + 1)' -> 8.5). A
+    '$' before a number is a dollar figure ('$0.05 - $0.08' -> -0.03
+    dollars; the caller converts to cents). A sign glued to a word
+    is a hyphen, not a term ('(T-2 settlement)' subtracts nothing);
+    only 'c'/'C' after a digit is a unit ('5.0c-7.5c' is a
+    subtraction, '2d-1' is an identifier) — except a VALUE word
+    ('gross', 'net', 'fee', 'cent', 'cost', 'loss' and plurals):
+    '5c gross-7.5c' is a spaceless subtraction. A digit in a gap
+    ends the chain. Returns None if no number is found.
+
+    The term loop is a small hand scanner, not one regex: a single
+    term regex cannot match '- (-(2 + 1))' — the sign, the second
+    sign, the parens and the number all sit at different depths,
+    and a regex that requires the number right after '(' matches
+    the INNER sign instead of distributing the outer one."""
+    expr = expr.strip()
+    # Leading sign+group: '-(2.5c + 1.0c)', '((2.0c + 1.0c) - ...)'.
+    # Without this the first number inside is read unsigned (a sign
+    # flip: '-(2.5 + 1.0)' would parse as +3.5).
+    m0 = re.match(r"([+-]?)\s*(\(+)", expr)
+    if m0:
+        open_i = m0.start(2)
+        depth, close_i = 0, None
+        for i in range(open_i, len(expr)):
+            if expr[i] == "(":
+                depth += 1
+            elif expr[i] == ")":
+                depth -= 1
+                if depth == 0:
+                    close_i = i
+                    break
+        if close_i is None:
+            return None  # unclosed group: no value
+        inner = _chain_value(expr[open_i + 1:close_i])
+        if inner is None:
+            # Annotation group ('(gross) 5.0c', '(T-2 settlement)
+            # 5.0c'): skip it and parse the rest as the value.
+            return _chain_value(expr[close_i + 1:])
+        v = -inner if m0.group(1) == "-" else inner
+        pos = close_i + 1
+    else:
+        fm = re.search(r"([+-]?)\s*\$?\s*([\d.]+)\s*(?:c|¢)?", expr)
+        if not fm:
             return None
-    try:
-        v = float(fm.group(1))
-    except ValueError:
-        return None
-    pos = fm.end()
+        # A leading number glued to a word is a hyphenated label, not
+        # a value ('(T-2 settlement)' states no edge).
+        if fm.start() > 0 and expr[fm.start() - 1].isalpha():
+            prev = expr[fm.start() - 2] if fm.start() >= 2 else ""
+            if not prev.isdigit():
+                return None
+        try:
+            v = float((fm.group(1) or "") + fm.group(2))
+        except ValueError:
+            return None
+        pos = fm.end()
     while True:
-        tm = re.search(r"([+-])\s*(\(+)?\s*([+-]?[\d.]+)"
-                       r"\s*(?:c|¢)?", expr[pos:])
-        if not tm:
+        # Next '+'/'-' at or after pos.
+        m = re.search(r"[+-]", expr[pos:])
+        if not m:
             break
-        gap = expr[pos:pos + tm.start()]
+        sign_i = pos + m.start()
+        gap = expr[pos:sign_i]
         if re.search(r"\d", gap):
             break  # a digit in the gap: not a chain term
         # A sign glued to a word is a hyphen, not an operator:
         # '(T-2 settlement)', '(non-0 maker rebate)', '(sub-1c
         # slip)'. Only 'c'/'C' after a digit is a unit ('5.0c-7.5c'
-        # is a subtraction; '2d-1' is an identifier): skip the
-        # hyphenated word and keep scanning.
-        sign_i = pos + tm.start()
+        # is a subtraction; '2d-1' is an identifier) — except a
+        # VALUE word before the sign ('5c gross-7.5c' is a spaceless
+        # subtraction): skip the hyphenated word (sign + number)
+        # and keep scanning.
         if sign_i > 0 and expr[sign_i - 1].isalpha():
             prev = expr[sign_i - 2] if sign_i >= 2 else ""
             if not (prev.isdigit() and expr[sign_i - 1] in "cC"):
-                pos += tm.end()
-                continue
-        if tm.group(2):
-            # Distribute the sign over the whole group: find the
-            # matching ')' (depth-counted) and sum the interior
-            # with the same rules (recursion handles nesting).
-            open_i = pos + tm.start() + tm.group(0).find("(")
+                wm = re.search(r"([A-Za-z]+)$", expr[:sign_i])
+                if not wm or wm.group(1).lower() not in (
+                        "gross", "net", "fee", "fees", "cent", "cents",
+                        "cost", "costs", "loss"):
+                    m2 = re.search(r"[+-]?[\d.]+", expr[sign_i + 1:])
+                    pos = sign_i + 1 + (m2.end() if m2 else 0)
+                    continue
+        sign = expr[sign_i]
+        j = sign_i + 1
+        while j < len(expr) and expr[j] in " \t":
+            j += 1
+        if j < len(expr) and expr[j] in "+-":
+            # Double sign flips ('5 - -2.5' -> 7.5).
+            if expr[j] == "-":
+                sign = "+" if sign == "-" else "-"
+            j += 1
+            while j < len(expr) and expr[j] in " \t":
+                j += 1
+        if j < len(expr) and expr[j] == "(":
+            # Group term: distribute the sign over the whole group
+            # (depth-counted; recursion handles nesting and a sign
+            # inside the group, e.g. '- (-(2 - 1) + 1.5)').
             depth, close_i = 0, None
-            for i in range(open_i, len(expr)):
+            for i in range(j, len(expr)):
                 if expr[i] == "(":
                     depth += 1
                 elif expr[i] == ")":
@@ -1058,18 +1121,21 @@ def _chain_value(expr):
                         break
             if close_i is None:
                 break
-            inner = _chain_value(expr[open_i + 1:close_i])
+            inner = _chain_value(expr[j + 1:close_i])
             if inner is None:
                 break
-            v = v + inner if tm.group(1) == "+" else v - inner
+            v = v + inner if sign == "+" else v - inner
             pos = close_i + 1
             continue
+        m3 = re.match(r"\$?\s*([+-]?[\d.]+)\s*(?:c|¢)?", expr[j:])
+        if not m3:
+            break
         try:
-            t = float(tm.group(3))
+            t = float(m3.group(1))
         except ValueError:
             break
-        v = v + t if tm.group(1) == "+" else v - t
-        pos += tm.end()
+        v = v + t if sign == "+" else v - t
+        pos = j + m3.end()
     return v
 
 
@@ -1102,16 +1168,24 @@ def _stated_net_edge(head):
         # newline, ',' or ';' — never into the next clause.
         tail = head[lm.end():]
         expr = re.split(r"[=,\n;]", tail, maxsplit=1)[0]
-        # A range ('net edge: 2c – 4c') states no single edge: the
-        # low end is not the stated value. (An aside count, '5.0c
-        # — 10 contracts', has no cent unit after the dash and is
-        # not a range.)
+        # A range ('net edge: 2c – 4c', '2c – 4', '-4 – -2') states
+        # no single edge: the low end is not the stated value. (An
+        # aside count, '5.0c — 10 contracts', has a count word after
+        # the number and is not a range.)
         if re.search(r"[–—]\s*\$?\s*[+-]?[\d.]+\s*"
-                     r"(?:c(?!\w)|cents?|¢)", expr):
+                     r"(?:c(?!\w)|cents?|¢)"
+                     r"|[–—]\s*\$?\s*[+-]?[\d.]+\s*(?=$|[,;)\n])",
+                     expr):
             continue
         v = _chain_value(expr)
         if v is None:
             continue
+        # Dollar-denominated edges ('$0.05 - $0.08') are dollars,
+        # not cents — convert, but only when no cent figure appears
+        # (a mixed '5.0c - $0.03' is gibberish; leave it).
+        if "$" in expr and not re.search(
+                r"[\d.]\s*(?:c(?!\w)|cents?|¢)", expr):
+            v = round(v * 100, 2)
         # Cent figure: round to 2dp (19.9-3-1 is 15.8999... in
         # binary floating point, not 15.9).
         return round(v, 2)
@@ -1368,26 +1442,32 @@ def check_bayes_math(thesis_id, section, probationary):
         # Bayes', 'unrelated family'): a negation elsewhere in the
         # note ('excluding unrelated FOMC rows') does not retract it.
         # And a bare 'empirical bayes' with no source — a thesis /
-        # source id, or a QUALIFIED family / thesis / market / source
-        # ('CPI family', not 'no source' / 'same market' / 'a family'
-        # / 'without source') — is not a named justification. A
-        # bare 'related market' is not named either: it asserts
-        # relatedness without naming the source ('related family
-        # T-009' passes on the id).
+        # source id, or a family / thesis / market / source qualified
+        # by a capitalised name ('CPI family', 'Senate control
+        # thesis') — is not a named justification. A bare adjective
+        # ('similar market', 'our thesis', 'a family', 'without
+        # source', 'related market') does not name anything
+        # ('related family T-009' passes on the id).
         jm = re.search(
             r"empirical\s+bayes|related\s+(thesis|theses|family|market)",
             note, re.I)
         negated = bool(jm) and bool(re.search(
             r"\b(no|not|without|unrelated|never|non)\b",
             note[max(0, jm.start() - 30):jm.start()], re.I))
+        gm = re.search(r"\b(family|thesis|market|source)\b",
+                       note, re.I)
+        # The generic word must be qualified by a NAME: a capitalised
+        # word in the two words before it ('CPI family', 'Senate
+        # control thesis'). A bare adjective ('similar market',
+        # 'our thesis', 'a family', 'without source') does not name
+        # anything; a sentence-start capital does not count (only
+        # the two words before the generic word are examined).
+        before_words = re.findall(r"[A-Za-z][\w-]*",
+                                  note[:gm.start()] if gm else "")
+        named_generic = bool(gm) and any(
+            w[0].isupper() for w in before_words[-2:])
         named = bool(jm) and (
-            re.search(r"\b[TSH]-\d+\b", note)
-            or re.search(
-                r"\b(?!(?:a|an|the|this|that|these|those|from|"
-                r"without|with|no|same|any|unknown|unnamed|other|"
-                r"related|per|via|of|in|on|for|to|and|or)\b)"
-                r"\w+\s+(family|thesis|market|source)\b",
-                note, re.I))
+            re.search(r"\b[TSH]-\d+\b", note) or named_generic)
         justified = bool(jm) and bool(named) and not negated
         if not justified:
             problems.append(
@@ -3382,6 +3462,26 @@ def selftest():
            "'2d-1' is an identifier, not a subtraction")
     expect(_norm_text("Jan \u2014 Feb 11") == "Jan \u2014 Feb 11",
            "'Jan \u2014 Feb 11' keeps its dash")
+    # --- Fix-delta round 4 (Carbon r5-fix3 review): the chain is a
+    # hand scanner now — leading groups, double signs, '$' figures,
+    # unitless ranges.
+    expect(_stated_net_edge("Net edge: -(2.5c + 1.0c)") == -3.5,
+           "a leading negated group distributes: -(2.5 + 1.0) = -3.5")
+    expect(_stated_net_edge(
+        "Net edge: 5.0c - (-(2.0c - 1.0c) + 1.5c)") == 4.5,
+        "a negated group inside a group distributes")
+    expect(_stated_net_edge("Net edge: 5.0c - -(2.5c + 1.0c)") == 8.5,
+           "a double minus before a group flips it")
+    expect(_stated_net_edge("Net edge: 5c gross-7.5c fee") == -2.5,
+           "'gross-7.5c' is a spaceless subtraction")
+    expect(_stated_net_edge("Net edge: 5.0c\u20137.5c = -2.5c") == -2.5,
+           "an unspaced en-dash inside an equation is a minus")
+    expect(_stated_net_edge("Net edge: $0.05 - $0.08") == -3.0,
+           "dollar edges convert to cents")
+    expect(_stated_net_edge("net edge: 2c \u2013 4") is None,
+           "a range with the unit on the first bound only is a range")
+    expect(_stated_net_edge("Net edge: -4 \u2013 -2") is None,
+           "a negative range states no single edge")
     # Probationary negations with a leftover plan file (T-018's plan
     # exists): a graduated status takes the full path.
     grad = ("## T-018\n- **Status:** Graduated from probationary "

```


## Review

**1. BLOCKERs**

* **Broken parenthesis matching on multiple leading `(` in `_chain_value`** (`scanner/gate_check.py`, lines 1036–1050):
  ```python
    m0 = re.match(r"([+-]?)\s*(\(+)", expr)
    if m0:
        open_i = m0.start(2)
        depth, close_i = 0, None
        for i in range(open_i, len(expr)):
            ...
        inner = _chain_value(expr[open_i + 1:close_i])
  ```
  The docstring explicitly advertises `'((2.0c + 1.0c) - ...)'` as a supported case (line 1033). In `((2.0c + 1.0c) - 0.5c)`, `open_i` is `0`, `depth` reaches `2` then returns to `0` at the **outer** `)` at the end of the string, and `expr[open_i + 1:close_i]` slices `(2.0c + 1.0c) - 0.5c` — works only when the outer parens wrap the *entire* expression. On `((2.0c + 1.0c)) - 0.5c` it works, on `(2.0c + 1.0c) - 0.5c` it works, **Wait** — actually `open_i` is `m0.start(2)` (index of the *first* `(`), so `close_i` matches that first `(`, and `expr[open_i + 1:close_i]` is indeed the interior of the outermost `(`. Withdraw that part; however, look at the annotation fallback right below it:
  ```python
        inner = _chain_value(expr[open_i + 1:close_i])
        if inner is None:
            # Annotation group ('(gross) 5.0c', '(T-2 settlement)
            # 5.0c'): skip it and parse the rest as the value.
            return _chain_value(expr[close_i + 1:])
  ```
  If `expr` has a leading minus before an annotation group or before an unparseable group — e.g. `-(gross) 5.0c` or `Net edge: - (est.) 2.5c` — `m0.group(1) == "-"` is silently dropped when recursing on `expr[close_i + 1:]`, flipping `-2.5c` to `+2.5c` on net-edge validation. Worse, if `expr` is `(5.0c` (unclosed) vs `(see note) -2.5c`: `(see note) - 2.5c` parses `expr[close_i + 1:]` = `- 2.5c` as `-2.5`, whereas `(5.0c) - (bad)` breaks out of the loop at line 1126 (`if inner is None: break`) and silently returns `+5.0` instead of `None` or skipping an trailing annotation! Specifically:
  - `5.0c - (T-2 settlement)` -> `inner` is `None` -> `break` -> returns `5.0` (acceptable for trailing annotation `(T-2 settlement)` ONLY if preceded by space, here preceded by `-`!).
  - `5.0c - (TBD)` -> returns `5.0` silently dropping the subtracted unknown term! (Pre-existing, though now paired with asymmetric leading behavior.)
  - Leading `-(est) 2.5c` -> returns `+2.5` (sign error!).

* **Hyphen-skip bug in `_chain_value` stops on ordinary words without digits** (`scanner/gate_check.py`, lines 1088–1097):
  ```python
        if sign_i > 0 and expr[sign_i - 1].isalpha():
            prev = expr[sign_i - 2] if sign_i >= 2 else ""
            if not (prev.isdigit() and expr[sign_i - 1] in "cC"):
                wm = re.search(r"([A-Za-z]+)$", expr[:sign_i])
                if not wm or wm.group(1).lower() not in (
                        "gross", "net", "fee", "fees", "cent", "cents",
                        "cost", "costs", "loss"):
                    m2 = re.search(r"[+-]?[\d.]+", expr[sign_i + 1:])
                    pos = sign_i + 1 + (m2.end() if m2 else 0)
                    continue
  ```
  Look at `m2 = re.search(r"[+-]?[\d.]+", expr[sign_i + 1:])`! `re.search` is **unanchored**!
  Suppose `expr` is `"5.0c pre-fee - 2.0c"` or `"5.0c mark-to-market - 1.5c"` or `"5.0c (bid-ask) - 2.0c"`:
  1. `v = 5.0`.
  2. Next `[+-]` is the hyphen in `pre-fee` (or `bid-ask`).
  3. `expr[sign_i - 1]` is `'e'` (alpha), word is `"pre"` (not in whitelist).
  4. `m2 = re.search(r"[+-]?[\d.]+", "fee - 2.0c")` searches **all the way across the string** and matches `"- 2.0"` (specifically `2.0` or `-2.0` if spaceless)!
  5. `pos` jumps **past `- 2.0c`**, completely eating the real `- 2.0c` subtraction!
  Result: `_stated_net_edge("Net edge: 5.0c pre-tax - 7.5c")` or `"5.0c bid-ask - 7.5c"` or `"5.0c mid-market - 7.5c"` silently evaluates to **`+5.0`** instead of **`-2.5`**! In a gate check guarding negative-net-edge trades, turning `-2.5c` into `+5.0c` lets a losing trade pass the gate. `m2` MUST be `re.match` (anchored at `sign_i + 1`), not `re.search`.

* **First-match-only bug & sentence-start bypass in `check_bayes_math`** (`scanner/gate_check.py`, lines 1457–1470):
  ```python
        gm = re.search(r"\b(family|thesis|market|source)\b",
                       note, re.I)
        ...
        before_words = re.findall(r"[A-Za-z][\w-]*",
                                  note[:gm.start()] if gm else "")
        named_generic = bool(gm) and any(
            w[0].isupper() for w in before_words[-2:])
  ```
  Two bugs here:
  1. `re.search` only inspects the **first** occurrence of `family|thesis|market|source` in `note`. If `note` says `"In this market, empirical Bayes from CPI family"`, `gm` matches the first word `"market"` (`before_words = ["In", "this"]`), wait — `"In"` is capitalised so that accidentally passes for the wrong reason! Conversely, if `note` says `"our market uses empirical Bayes from CPI family"`, `gm` matches `"market"` (`before_words = ["our"]` -> `False`) and **ignores `"CPI family"` later in the note**, falsely rejecting a valid thesis!
  2. The comment claims *"a sentence-start capital does not count (only the two words before the generic word are examined)"*, which is false whenever the sentence starts 1 or 2 words before `gm`: e.g. `"Related market."`, `"Same market."`, `"This thesis uses empirical Bayes."`, or `"... prior. Related market"` — `"Related"` / `"This"` is capitalised at sentence start and sits in `before_words[-2:]`, so `"Related market"` at the start of a note or sentence **passes** `named_generic` despite the docstring explicitly stating `'related market' does not name anything`!

---

**2. MINORs**

* **Dollar conversion corrupted when cent-like word or `$` appears in annotation** (`scanner/gate_check.py`, lines 1186–1188):
  `if "$" in expr and not re.search(r"[\d.]\s*(?:c(?!\w)|cents?|¢)", expr):` — if `expr` is `"5.0 - 2.5 ($100 notional)"` (unitless cents with a `$` in a trailing paren gap before any digit stops the chain), `"$"` is in `expr` and no `c` unit is present, multiplying `2.5` by `100` -> `250.0c`. Check whether `$` actually preceded a parsed term rather than `"$" in expr`.
* **Bare `.` matches `[\d.]+`** (`scanner/gate_check.py`, lines 1058, 1095, 1130): `fm = re.search(r"([+-]?)\s*\$?\s*([\d.]+)\s*(?:c|¢)?", expr)` — if `expr` starts with `"e.g. 5.0c - 2.0c"`, `fm` matches the first `"."` after `'g'`, fails the `isalpha()` check (returns `None`!) or hits `except ValueError: return None`, aborting on `"..."` / `"e.g."` before ever reaching `5.0c`. Use `\d+(?:\.\d+)?|\.\d+` instead of `[\d.]+`.
* **Plural `"theses"` omitted in `gm` regex** (`scanner/gate_check.py`, line 1457): `jm` matches `related\s+(thesis|theses|family|market)` (includes `theses`), while `gm` only matches `\b(family|thesis|market|source)\b` (omits `theses`, `families`, `markets`, `sources`).

---

**2b. PONYTAIL pass**

* **`_chain_value` hand-rolled parser + `_norm_text` heuristic** (`scanner/gate_check.py`, lines 449–455, 1011–1139): You now have ~135 lines of fragile regex/character-by-character arithmetic parsing (with recursion, paren depth loops in two places, word whitelists, double-sign handling, dollar scaling, and context-sensitive en-dash rewriting) to evaluate prose arithmetic in markdown thesis notes.
  - At minimum, collapse the duplicated parenthesis-matching loop (lines 1039–1047 and 1114–1122) into a 6-line helper `_matching_paren(s, open_i)`.
  - More fundamentally: if `gate_check.py` controls the thesis markdown template, require a machine-readable numeric field (e.g. `Net edge (cents): -2.5`) instead of building an ever-growing natural-language algebra parser (this is already "Fix-delta round 4").

---

**3. Context missing**

* Cannot see all callers of `_norm_text` and `_chain_value` outside the diff hunks (e.g. `parse_arming_bars` or other `check_*` functions) to verify whether `$`-stripping in `_chain_value` (which returns raw dollars without `* 100`, relying on `"caller converts to cents"`) silently breaks **other** callers of `_chain_value` that expect cents and do not have `_stated_net_edge`'s `* 100` conversion! If any other caller calls `_chain_value("$0.05")`, it will receive `0.05` (interpreted as 0.05 cents instead of 5 cents) — check all call sites of `_chain_value`.

VERDICT: BLOCKER

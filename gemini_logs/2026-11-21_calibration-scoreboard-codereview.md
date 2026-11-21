# Code review — calibration-scoreboard (2026-11-21)

- model: gemini-4-carbon
- thinking: high
- scope: scoped diff only (scanner/calibration.py + scanner/family_scoreboard.py); review_code.py default would have swept in the concurrent second_opinion.py workstream diff, so the same prompt/model was run via gemini_ask.py directly on the scoped diff.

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
diff --git a/scanner/calibration.py b/scanner/calibration.py
index a8369c0..7032f5b 100644
--- a/scanner/calibration.py
+++ b/scanner/calibration.py
@@ -127,7 +127,11 @@ def cmd_settle(a):
                 print(f"{r['ticker']}: lookup failed ({e})")
                 continue
             result = (m.get("result") or "").lower()
-            if m.get("status") == "settled" and result in ("yes", "no"):
+            # Kalshi markets land in "finalized" with the result populated
+            # (Oct CPI legs verified 2026-11-20: status "finalized",
+            # result "yes"/"no"); accept both terminal states, mirroring
+            # clv_tracker.kalshi_result.
+            if m.get("status") in ("settled", "finalized") and result in ("yes", "no"):
                 r["outcome"] = 1 if result == "yes" else 0
                 r["settled_at"] = datetime.now(timezone.utc).astimezone().isoformat(
                     timespec="seconds"
diff --git a/scanner/family_scoreboard.py b/scanner/family_scoreboard.py
index 5cc99fa..4a939ce 100644
--- a/scanner/family_scoreboard.py
+++ b/scanner/family_scoreboard.py
@@ -255,10 +255,14 @@ def parse_graduations(path):
         # the last T-NNN, which must not be attributed to it.
         body = re.split(r"\n## ", body, maxsplit=1)[0]
         # Tolerate bold formatting: "Tracking hypothesis:** H-NNN" as
-        # well as "Tracking hypothesis: H-NNN". The match must stay on
-        # the same line ([ \t]*, not \s*). A line may credit more than
-        # one hypothesis, so capture all H-NNN on it.
-        m = re.search(r"Tracking hypothesis:\*{0,2}[ \t]*([^\n]*)", body)
+        # well as "Tracking hypothesis: H-NNN". The words must be
+        # separated by spaces on one line — except that a line break may
+        # split "Tracking" from "hypothesis:" (T-018: "Tracking" ends
+        # one line, "hypothesis: H-092" starts the next), so allow
+        # exactly one newline there (not bare concatenation, so
+        # "Trackinghypothesis:" does not match). A line may credit
+        # more than one hypothesis, so capture all H-NNN on it.
+        m = re.search(r"Tracking(?:[ \t]+|[ \t]*\n[ \t]*)hypothesis:\*{0,2}[ \t]*([^\n]*)", body)
         if m:
             hids = list(dict.fromkeys(re.findall(r"H-\d{3,}", m.group(1))))
             if hids:

```


## Review

1. **BLOCKERs**
None.

2. **MINORs**
- `scanner/family_scoreboard.py:265`:
  ```python
  m = re.search(r"Tracking(?:[ \t]+|[ \t]*\n[ \t]*)hypothesis:\*{0,2}[ \t]*([^\n]*)", body)
  ```
  Hard-wrapped prose (the reason T-018 split `Tracking\nhypothesis:`) can just as easily wrap immediately after the colon (`Tracking hypothesis:\nH-092`) or mid-list (`Tracking hypothesis: H-091,\nH-092`). Because `[ \t]*([^\n]*)` stops at `\n`, the first case silently drops the graduation (`hids == []`) and the second silently drops wrapped `H-NNN` IDs.
- `scanner/calibration.py:134`:
  ```python
  if m.get("status") in ("settled", "finalized") and result in ("yes", "no"):
  ```
  Kalshi finalized markets that settle via split/rule-modification (`result == "scalar"` with `settlement_value`) or void (`result == ""`) skip this branch. Unless handled in the unseen `else` path, `cmd_settle` will re-query those tickers on every future run and leave them permanently unsettled.

2b. **PONYTAIL pass**
- `scanner/calibration.py:130-134` — **Re-implemented helper**: The comment notes `mirroring clv_tracker.kalshi_result`. Maintaining a second inline copy of Kalshi terminal-state resolution is why `calibration.py` missed `"finalized"` in the first place. Import and call `clv_tracker.kalshi_result` directly instead of duplicating the status/`result` check and adding a 4-line sync comment.
- `scanner/family_scoreboard.py:258-265` — **Smaller diff**: Collapse lines 258–265 into:
  ```python
  # well as "Tracking hypothesis: H-NNN" and a line wrap between the words.
  # Keep the value match on one line ([ \t]*, not \s*); capture all H-NNN on it.
  m = re.search(r"Tracking\s+hypothesis:\*{0,2}[ \t]*([^\n]*)", body)
  ```
  `\s+` already requires >=1 whitespace char (so `"Trackinghypothesis:"` still cannot match). The only string `(?:[ \t]+|[ \t]*\n[ \t]*)` rejects that `\s+` accepts is a paragraph ending in bare `Tracking` (no punctuation), a blank line, and the next paragraph starting with literal `hypothesis:`.

3. **Cannot judge from diff alone**
- `scanner/clv_tracker.py` (`kalshi_result` signature/return contract) and `scanner/calibration.py` lines <127 and >137: whether `cmd_settle` can delegate the API lookup + resolution directly to `clv_tracker.kalshi_result`, and how the `else` branch handles finalized non-binary (`scalar`/void) markets.
- Whether outputs of `calibration.py` or `family_scoreboard.py` feed automated sizing/family-gating on the live money path, and whether the graduation markdown file contains wraps after `hypothesis:`.

VERDICT: MINOR

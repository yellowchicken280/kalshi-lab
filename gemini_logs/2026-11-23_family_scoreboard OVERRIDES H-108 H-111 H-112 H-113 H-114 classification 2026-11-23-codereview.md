# Code review — family_scoreboard OVERRIDES H-108 H-111 H-112 H-113 H-114 classification 2026-11-23 (2026-11-23)

- model: gemini-4-carbon
- thinking: high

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
diff --git a/scanner/family_scoreboard.py b/scanner/family_scoreboard.py
index 7d8b0f4..e161735 100644
--- a/scanner/family_scoreboard.py
+++ b/scanner/family_scoreboard.py
@@ -100,6 +100,17 @@ OVERRIDES = {
                               # has no "weather" keyword (KXHIGHNY temp ladder)
     "H-105": "weather",       # Overnight NWS whiplash sigma test; title has
                               # no "weather" keyword (KXHIGH* temp ladders)
+    "H-108": "btc-vol",       # 5-day ladder basis-risk control (H-106's
+                              # control); title has no "btc" keyword
+    "H-111": "weather",       # Large-revision NWS beta; title/hypothesis
+                              # text has no "weather" keyword (temp ladders)
+    "H-112": "fed-term-structure",  # Jan-Mar spread vs ZQ-implied spread;
+                              # keyword rule would catch "zq" -> level-gap,
+                              # but it is a term-structure slope test (H-101)
+    "H-113": "weather",       # ASOS 1xxxx boundary lag; title/hypothesis
+                              # text has no "weather" keyword (temp ladders)
+    "H-114": "fed-term-structure",  # M-05 cross-tenor transmission lag;
+                              # keyword rule would catch "zq" -> level-gap
 }
 
 # Families closed by Vinny's direction regardless of their mechanical

```


## Review

CLEAN
VERDICT: CLEAN

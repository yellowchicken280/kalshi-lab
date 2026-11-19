# Code review — H-100 scoreboard override (2026-11-19) (2026-11-19)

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
diff --git a/scanner/family_scoreboard.py b/scanner/family_scoreboard.py
index 74865b0..5cc99fa 100644
--- a/scanner/family_scoreboard.py
+++ b/scanner/family_scoreboard.py
@@ -92,6 +92,8 @@ OVERRIDES = {
                               # same family as H-069
     "H-093": "btc-vol",       # 5-day ladder weekend split; title/hypothesis
                               # text has no "btc" keyword (KXBTCD 5-day ladder)
+    "H-100": "weather",       # NWS revision-lag test; title/hypothesis text
+                              # has no "weather" keyword (KXHIGHNY temp ladder)
 }
 
 # Families closed by Vinny's direction regardless of their mechanical

```


## Review

1. BLOCKERs: None.
2. MINORs: None.
2b. PONYTAIL: None.
3. Cannot judge from diff alone:
   - Whether `"H-100"` already appeared earlier in `OVERRIDES` (duplicate dict keys in Python silently overwrite earlier entries without raising).
   - Whether `"weather"` matches the exact canonical family string expected by `scanner/family_scoreboard.py` (or the closed-families list right below line 99).
   - Whether hypothesis `H-100` actually corresponds to the NWS revision-lag / `KXHIGHNY` test in your hypothesis registry.

VERDICT: CLEAN

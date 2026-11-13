# Code review — scoreboard-H084-override (2026-11-13)

- model: gemini-4-argon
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
diff --git a/scanner/family_scoreboard.md b/scanner/family_scoreboard.md
index 538c63d..7b7a2ff 100644
--- a/scanner/family_scoreboard.md
+++ b/scanner/family_scoreboard.md
@@ -10,11 +10,11 @@ Per-family notes are hand-written commentary in the script's NOTES dict, current
 |-----:|--------|---:|-----:|----:|----:|------:|--------:|-------:|--------:|-------:|-------------:|--------|
 | 1 | sums | 9 | 3 | 5 | 1 | 0 | 0 | 0 | 0 | 1 | 33% | dead |
 | 2 | cross-venue | 17 | 3 | 4 | 7 | 1 | 1 | 1 | 0 | 1 | 21% | live |
-| 3 | btc-vol | 6 | 0 | 1 | 1 | 0 | 4 | 0 | 0 | 1 | 0% | live |
+| 3 | btc-vol | 7 | 0 | 1 | 1 | 0 | 5 | 0 | 0 | 1 | 0% | live |
 | 4 | fed-term-structure | 4 | 0 | 1 | 2 | 0 | 1 | 0 | 0 | 1 | 0% | live |
 | 5 | weather | 5 | 2 | 2 | 0 | 0 | 1 | 0 | 0 | 0 | 50% | live |
 | 6 | print-response | 4 | 0 | 0 | 0 | 1 | 2 | 1 | 0 | 0 | — | live |
-| 7 | component-to-aggregate | 3 | 0 | 0 | 2 | 0 | 1 | 0 | 0 | 0 | 0% | live |
+| 7 | component-to-aggregate | 3 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 0% | live |
 | 8 | awards | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0% | live |
 | 9 | fundamentals | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0% | live |
 | 10 | flow | 2 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0% | live |
@@ -39,7 +39,7 @@ Liquid books agree to the cent (H-030/H-032/H-034: mean |dev| 0.25-0.44c). Gaps
 
 Graduated theses: T-015.
 
-### btc-vol (6 entries; members: H-010, H-011, H-072, H-074, H-076, H-078)
+### btc-vol (7 entries; members: H-010, H-011, H-072, H-074, H-076, H-078, H-085)
 
 Mixed, live. Weekend compression is a calendar artifact (H-072/H-078: weekday mean |dev| 3.7% vs weekend 37.6%); the ladder over-responds to IV crushes (H-074, ~140%); the 5-day tail richness (H-076, +11-14c) is the open question, with S-051 / S-052 adjudicating whether the smile or the tape explains it.
 
@@ -99,6 +99,12 @@ Kalshi tracks the sportsbook consensus within ~1c on average (H-062: mean 1.02c,
 
 The ladder tracks the nowcast within noise (H-045/H-052: between bars, and the print beat both anchors); the Nov ladder's mu is anchored near -0.02% while the nowcast is volatile (H-068/H-077). No lottery premium on CPI tails (H-005). Early-month nowcasts are unanchored: never use a day-2 nowcast as ground truth.
 
+## Unclassified entries
+
+These entries matched no keyword rule and no override — add an override in `family_scoreboard.py` OVERRIDES:
+
+H-084
+
 ## Method
 
 Classification: keyword rules in `family_scoreboard.py` RULES (checked in order against the entry title plus its Hypothesis line), OVERRIDES for entries the rules miss. A thesis counts as graduated only on an explicit 'Tracking hypothesis' or 'Graduation package' line in `scanner/theses.md` — T-016 does not count for H-069 (the thesis came first; H-069 is its standing test). Graduated theses: H-033→T-013, H-039→T-015, H-042→T-014, H-072→T-017. Graduation measures the pipeline reaching a draft, not a trade — arm status lives in theses.md, not here.
diff --git a/scanner/family_scoreboard.py b/scanner/family_scoreboard.py
index 6946b47..260f118 100644
--- a/scanner/family_scoreboard.py
+++ b/scanner/family_scoreboard.py
@@ -79,6 +79,8 @@ OVERRIDES = {
     "H-083": "level-gap",     # "cross-venue level gap" vs the ZQ bucket:
                               # the comparison is Kalshi vs futures, not
                               # Kalshi vs another venue
+    "H-084": "btc-vol",       # title/hypothesis text has no "btc" keyword;
+                              # its Market line is the KXBTCD daily ladder
 }
 
 # Families closed by Vinny's direction regardless of their mechanical

```


## Review

1. BLOCKERs: None.

2. MINORs:
- **Stale generated output (`scanner/family_scoreboard.md`):** `family_scoreboard.py` was updated to add `"H-084": "btc-vol"` to `OVERRIDES`, yet the committed `scanner/family_scoreboard.md` appears to have been generated *before* that edit. In the markdown diff, `btc-vol` only lists 7 entries (having added `H-085`, not `H-084`), and `H-084` is still listed under the newly added `## Unclassified entries` section:
  ```markdown
  +## Unclassified entries
  +
  +These entries matched no keyword rule and no override — add an override in `family_scoreboard.py` OVERRIDES:
  +
  +H-084
  ```
  Re-run `family_scoreboard.py` to regenerate `family_scoreboard.md` so `H-084` moves into `btc-vol` (bringing it to 8 entries) and the `Unclassified entries` section disappears.

2b. PONYTAIL pass: None.

3. Missing context:
- The contents of the hypothesis log (specifically `H-084`, `H-085`, and whichever `component-to-aggregate` entry changed status) are not in the diff, so we cannot verify that `btc-vol` is the right family for `H-084` beyond trusting the comment.

VERDICT: MINOR

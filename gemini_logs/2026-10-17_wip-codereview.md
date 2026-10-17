# Code review — wip (2026-10-17)

- model: gemini-4-argon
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
3. Anything you cannot judge from the diff alone (say what context is missing).

Be concrete and terse. Do not praise. If the diff is clean, say CLEAN and
stop. End with one line: VERDICT: CLEAN | MINOR | BLOCKER.

Diff:
```diff
diff --git a/scanner/watch_batch_0012_20261016.py b/scanner/watch_batch_0012_20261016.py
index 7b478d2..5a821eb 100644
--- a/scanner/watch_batch_0012_20261016.py
+++ b/scanner/watch_batch_0012_20261016.py
@@ -86,16 +86,16 @@ for leg, fair in [("B45", round(B45, 4))] + [(f"E{k}", R[k]) for k in range(45,
     mid = M[leg]
     side = "yes" if fair > mid else "no"  # direction a trigger would imply
     rows.append(("T-002", f"RSENATESEATS-27-{leg}", side, fair, mid,
-                 "2027 Senate R seats", "2026-11-03", "copula rho=0.65"))
+                 f"R seats {leg}", "2026-11-03", "copula rho=0.65 + true sim tails"))
 rows.append(
     ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "no", 0.08, 0.115,
-     "Derrick Henry 18356+ career rush yds", "2030-01-01",
+     "Derrick Henry 18356 rush yds", "2028-01-01",
      "comp-based upper bound 0.08"),
 )
 for sfx, fair, mid in T9:
     side = "yes" if fair > mid else "no"
     rows.append(("T-009", f"KXCPI-26OCT-{sfx}", side, fair, mid,
-                 "Oct 2026 CPI m/m", "2026-11-10", "nowcast 0.2688 2026-10-14"))
+                 "Oct 2026 CPI m/m", "2026-11-10", "nowcast 0.2688 2026-10-16"))
 
 for thesis, ticker, side, fair, market, event, event_date, src in rows:
     calibration.cmd_record(SimpleNamespace(

```


## Review

1. **BLOCKERs**: None.

2. **MINORs**:
- **Inconsistent `event` granularity across multi-leg baskets**:
  ```python
  +                 f"R seats {leg}", "2026-11-03", "copula rho=0.65 + true sim tails"))
  ```
  `T-002` now embeds `{leg}` into `event`, whereas `T-009` (`"Oct 2026 CPI m/m"`) uses a shared `event` string across all legs. If `calibration` groups mutually exclusive legs by `event` (e.g., for Brier/log-score normalization or exposure tracking), per-leg strings will break grouping.

3. **Cannot judge from diff alone**:
- **Contract expiration & `event_date` usage (`T-005`)**: Changing `KXNFLCAREERRSHYDS-DHENRY-18356` `event_date` from `"2030-01-01"` to `"2028-01-01"` cannot be verified without the Kalshi contract rules and the implementation of `calibration.cmd_record` (e.g., whether `event_date` drives capital-lockup/annualization math or resolution queries).
- **Upstream calculation of `B45` and `R[k]`**: Cannot verify from this hunk whether the upstream simulation code was actually updated to match the new label `"copula rho=0.65 + true sim tails"`, or if the nowcast value `0.2688` in `T-009` actually remained unchanged between `2026-10-14` and `2026-10-16`.

VERDICT: MINOR

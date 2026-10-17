# Code review — watch batch 20:12 PT 2026-10-16 (calibration+Kelly, data-only from reviewed template) (2026-10-17)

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
3. Anything you cannot judge from the diff alone (say what context is missing).

Be concrete and terse. Do not praise. If the diff is clean, say CLEAN and
stop. End with one line: VERDICT: CLEAN | MINOR | BLOCKER.

Diff:
```diff
diff --git a/scanner/watch_batch_2012_20261016.py b/scanner/watch_batch_2012_20261016.py
new file mode 100644
index 0000000..77593ad
--- /dev/null
+++ b/scanner/watch_batch_2012_20261016.py
@@ -0,0 +1,111 @@
+#!/usr/bin/env python3
+"""Batch calibration + paper-Kelly rows for the 20:12 PT 2026-10-16 watch run.
+
+Fairs computed fresh this run:
+- T-001: senate_model.py live (rho=0.65) -> 59.0% vs control mid 62.5
+  (CONTROLS-2026-D 62/63, sp1; gap 3.5c < 8c; Polymarket 64.5, 2c off
+  Kalshi mid < 5c -> no cross-check note). 31/35 races on quotes; ALL 14
+  competitive on market quotes (>=10/14 OK). No fire.
+- T-002: senate_model.py --dist (rho=0.65) printout, exact P(R seats=k);
+  TRUE sim tails via raw simulate() totals (AGENTS.md lesson 2026-10-14).
+  Mids from 0313Z reads; spreads 1-2c all <=8c; E56/E57 ask-only ->
+  excluded. Max |model-mid| = 4.07c on E50 (0.0893 vs 13.0) -- no 10c
+  flag. Stays research.
+- T-005: comp-based upper bound 0.08 (standing) vs mid 11.5 (7/16, sp9).
+  No trigger (needs bid >= 30c).
+- T-009: nowcast UNCHANGED 0.2688 (changed=false; sigma 0.19).
+  Trigger (a) FIRED mechanically on T0.0 (96/97 sp1 mid 96.5 vs fair
+  87.53, gap 8.97c rich), T0.1 (85/87 sp2 mid 86.0 vs fair 73.41, gap
+  12.59c rich), T0.2 (64/65 sp1 mid 64.5 vs fair 53.94, gap 10.56c rich)
+  -- NO ADD anywhere: 2026-10-12 EXIT standing decision; live 2/2 legs at
+  thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53).
+  T0.3 book widened to 26/35 (sp9, mid 30.5 vs fair 33.46, gap 2.96c)
+  -> spread-invalid, excluded from calibration this run (HOLD per
+  10/10 precedent). Vinny 08:41 PT standing close-trigger on +5 T0.3
+  (executable YES bid >= fair 33.46): bid is 26 - not met, HOLDS.
+  Mids monotone - no (b) inversion. Invalidation not tripped
+  (nowcast unchanged) - all positions hold.
+- T-007 pair: 80-leg screen, ONE qualifying pair (28-T1.5 87.0 sp12 vs
+  29-T1.5 68.5 sp3, gap 18.5c < 25c, only qualifying pair) -> no fire;
+  live +5 29FEB01-T1.5 @ ~68.6 HOLDS (exit only if gap <10c or
+  pair-avg fair converges); unrealized vs 68.5 mid: ~-0.5c.
+- T-003 PMUS screen 13/13 ok, all edges -2..-7c (books aligned) -
+  no FLAG/NOTE; read-only.
+- T-008 CLV snapshot OK (24 legs, 1 Odds API credit) - measurement only.
+- Step 6b H-011 skipped (20:xx, not 14:xx).
+Quotes: prod top-of-book this run (results/watch-reads-20261017-0313Z.json).
+No trades, no fills, no cancels. No new LIVE-ARMED theses, no new sprints
+-> step 10 skip. Realized P&L unchanged (live +$1.02, demo +$4.92; no
+close_pnl rows today -> $10/day kill not tripped).
+"""
+import sys
+from types import SimpleNamespace
+from pathlib import Path
+
+sys.path.insert(0, str(Path(__file__).resolve().parent))
+import calibration, kelly
+import senate_model
+
+KELLY_NOTE = ("no trade this run; Kelly stays paper-only (2026-10-07 decision); "
+              "nowcast unchanged 0.2688 -> T-009 (a) mechanical fire on "
+              "T0.0/T0.1/T0.2 (rich); NO ADD per 2026-10-12 standing - live 2/2 "
+              "legs at thesis max, demo 2/2; T0.3 sp9 spread-invalid, HOLD per "
+              "precedent; Vinny close-trigger (bid>=33.46) not met on T0.3 "
+              "(bid 26); T-007 gap 18.5c no fire, live +5 29FEB01-T1.5 holds; "
+              "all hold")
+
+# TRUE sim tails (rho=0.65): sum raw simulate() totals, R<=44 / R>=58.
+# seat_distribution only bins Dem 40..60; ~2.9% of sims fall outside.
+probs, _, _ = senate_model.assemble_probs()
+# seed=7: same RNG as senate_model --dist (seat_distribution default),
+# so B45/A57 tails are draw-consistent with the R[45..55] bins above.
+totals = senate_model.simulate(probs, rho=0.65, seed=7)
+n = len(totals)
+B45 = sum(1 for k in totals if 100 - k <= 44) / n
+A57 = sum(1 for k in totals if 100 - k >= 58) / n
+print(f"B45 P(R<=44)={B45:.4f}  A57 P(R>=58)={A57:.4f}", file=sys.stderr)
+
+# R-seats fairs (rho=0.65) from this run's --dist printout (exact P(R=k))
+R = {45: 0.0615, 46: 0.0938, 47: 0.1058, 48: 0.1072, 49: 0.1012,
+     50: 0.0893, 51: 0.0811, 52: 0.0676, 53: 0.0525, 54: 0.0384,
+     55: 0.0275}
+# batch mids (0313Z), spreads 1-2c all <=8c; E56/E57 ask-only -> excluded
+M = {"B45": 0.090, "E45": 0.075, "E46": 0.095, "E47": 0.145, "E48": 0.145,
+     "E49": 0.125, "E50": 0.130, "E51": 0.085, "E52": 0.055, "E53": 0.045,
+     "E54": 0.025, "E55": 0.025, "A57": 0.025}
+
+# T-009 fairs: N(nowcast=0.2688, 0.19^2); mids 0313Z; spread<=5c legs recorded
+# (T0.3 sp9, T0.8+ ask-only -> excluded)
+T9 = [("T-0.1", 0.9533, 0.985), ("T0.0", 0.8753, 0.965),
+      ("T0.1", 0.7341, 0.860), ("T0.2", 0.5394, 0.645),
+      ("T0.4", 0.1701, 0.125), ("T0.5", 0.0694, 0.025),
+      ("T0.6", 0.0224, 0.025), ("T0.7", 0.0057, 0.025)]
+
+rows = [
+    ("T-001", "CONTROLS-2026-D", "no", 0.590, 0.625,
+     "2026 Senate control", "2026-11-03", "copula rho=0.65"),
+]
+for leg, fair in [("B45", round(B45, 4))] + [(f"E{k}", R[k]) for k in range(45, 56)] + [("A57", round(A57, 4))]:
+    mid = M[leg]
+    side = "yes" if fair > mid else "no"  # direction a trigger would imply
+    rows.append(("T-002", f"RSENATESEATS-27-{leg}", side, fair, mid,
+                 f"R seats {leg}", "2026-11-03", "copula rho=0.65 + true sim tails"))
+rows.append(
+    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "no", 0.08, 0.115,
+     "Derrick Henry 18356 rush yds", "2028-01-01",
+     "comp-based upper bound 0.08"),
+)
+for sfx, fair, mid in T9:
+    side = "yes" if fair > mid else "no"
+    rows.append(("T-009", f"KXCPI-26OCT-{sfx}", side, fair, mid,
+                 "Oct 2026 CPI m/m", "2026-11-10", "nowcast 0.2688 2026-10-16"))
+
+for thesis, ticker, side, fair, market, event, event_date, src in rows:
+    calibration.cmd_record(SimpleNamespace(
+        thesis=thesis, ticker=ticker, event=event, event_date=event_date,
+        fair=fair, market=market, fair_source=src, force=False))
+    kelly.cmd_log(SimpleNamespace(
+        thesis=thesis, ticker=ticker, side=side, fair=fair, market=market,
+        actual_contracts=0, actual_notional_cents=0.0, note=KELLY_NOTE))
+
+print(f"\nDONE: {len(rows)} calibration rows upserted, {len(rows)} kelly rows logged")

```


## Review

1. **BLOCKERs**: None.

2. **MINORs**:
- `probs, _, _ = senate_model.assemble_probs()` (line 59) calls `assemble_probs()` without explicit arguments, whereas the hardcoded `R` dictionary (lines 69–71) comes from an earlier CLI `--dist` printout. If `assemble_probs()` fetches live quotes or if underlying data files change between the CLI run and this script's execution, `B45`/`A57` will not be draw-consistent with `R[45..55]` despite sharing `seed=7`.
- Importing this module executes all simulations and database writes immediately at import time (no `if __name__ == "__main__":` guard).

3. **Cannot judge from diff alone**:
- Whether `senate_model.simulate` defaults (`n_sims`, etc.) match the defaults used by `senate_model.py --dist` when generating the hardcoded `R` values.
- Whether the hardcoded market mids in `M`, `T9`, and `rows` accurately transcribe `results/watch-reads-20261017-0313Z.json`.
- Whether `KXCPI-26OCT-T0.x` contract strike conventions (strict `>` vs `>=`) match the normal CDF evaluations used to produce the hardcoded `T9` fairs from `N(0.2688, 0.19^2)`.

VERDICT: MINOR

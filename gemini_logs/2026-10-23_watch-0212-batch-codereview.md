# Code review — watch-0212-batch (2026-10-23)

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
diff --git a/scanner/watch_batch_0212_20261023.py b/scanner/watch_batch_0212_20261023.py
new file mode 100644
index 0000000..07d8049
--- /dev/null
+++ b/scanner/watch_batch_0212_20261023.py
@@ -0,0 +1,113 @@
+#!/usr/bin/env python3
+"""watch_batch_0212_20261023.py — 2026-10-23 02:12 PT thesis-watch batch:
+calibration rows (fresh fair + executable quote) + paper-Kelly rows (0 contracts actual, no trades).
+
+T-001: model P(Dem control, rho=0.65)=0.622 vs CONTROLS-2026-D 68/69
+ (sp1, mid 0.685; gap 6.3c < 8c); Polymarket 68.5 (0c vs Kalshi mid < 5c,
+ no cross-check note); 35/35 on market quotes, missing_competitive=[] -
+ no fire.
+T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-2c, all <=8c).
+ Exact-leg fairs from this run's senate_model.py --dist (rho=0.65); tails
+ B45/A57 from TRUE sim totals this run (n=40000, seed 7, assemble_probs live
+ probs; B45=0.1172, A57=0.0243 per AGENTS.md). Max |model-mid| = 9.13c (E48:
+ 0.1137 vs 20.5) - no 10c fire (15th screen); T-002 stays research/dead.
+T-005: KXNFLCAREERRSHYDS-DHENRY-18356 7/16 (sp9, mid 11.5) - bid 7c < 30c
+ trigger, no fire. Fair 0.08 comp-based upper bound per body.
+T-007: 11 qualifying pairs in the 80-leg screen (gaps 13.5-20.5c), NO ADD per
+ 2026-10-12 EXIT standing; live +5 29FEB01-T1.5 @ ~68.6 HOLDS.
+T-009: (a) fired mechanically on T0.0 (mid 97.5 vs fair 85.79, gap 11.71c,
+ rich), T0.1 (mid 88.5 vs fair 70.70, gap 17.80c, rich), T0.2 (mid 61.0 vs
+ fair 50.73, gap 10.27c, rich), T0.4 (mid 6.5 vs fair 15.05, gap 8.55c,
+ cheap) - NO ADD per 2026-10-12 EXIT standing; live +5 T0.3 / -5 T0.4 at
+ thesis max, demo -2 T0.2 / -5 T0.3. T-0.1 (gap 4.01c) / T0.3 (gap 6.13c) /
+ T0.5 (gap 4.43c) < 8c no fire; T0.6-T1.0 bidless - excluded from
+ calibration. Standing close-trigger on live +5 T0.3 (executable YES bid >=
+ fair 30.58): bid 24 - not met, HOLDS. Mids monotone - no (b) inversion
+ (t009_inversions=[]). Invalidation not tripped (nowcast 0.2535 unchanged,
+ delta 0bp) - all positions hold.
+ Live +10 KXNBAGAME-26OCT21MINMIA-MIA is Vinny's personal trade, not managed.
+ No live/demo orders, fills, or cancels; realized P&L $0 today both books
+ (live +$0.75, demo +$4.92 cumulative; kill not tripped). No new series.
+T-003 PMUS: 13/13 ok, all edges -2..-6c - no FLAG/NOTE; read-only.
+CLV snapshot: SKIPPED (Odds API quota exhausted, resets Nov 1; measurement
+ only). H-011 skipped (02:xx, not 14:xx). Step 10 skipped - no new
+ LIVE-ARMED theses (T-013 DRAFT), no new sprints.
+Report gate: silent.
+"""
+import subprocess
+from pathlib import Path
+
+SC = Path(__file__).resolve().parent
+PY = str(SC.parent / ".venv" / "bin" / "python")
+DATE = "2026-10-23"
+RUN = "02:12 PT"
+
+rows = [
+    # (thesis, ticker, event, event_date, fair, market, fair_source, kelly_side)
+    ("T-001", "CONTROLS-2026-D", "Senate control 2026 - Dem", "2026-11-03",
+     0.622, 0.685, "copula rho=0.65 2026-10-23", "no"),
+    # T-002: exact legs rho=0.65; B45/A57 true-sim tails (fresh this run)
+    ("T-002", "RSENATESEATS-27-B45", "R seats <=44", "2026-11-03",
+     0.1172, 0.095, "copula rho=0.65; tails true-sim n=40000 seed 7", "yes"),
+    ("T-002", "RSENATESEATS-27-E45", "R seats 45", "2026-11-03",
+     0.0708, 0.085, "copula rho=0.65", "no"),
+    ("T-002", "RSENATESEATS-27-E46", "R seats 46", "2026-11-03",
+     0.1029, 0.105, "copula rho=0.65", "no"),
+    ("T-002", "RSENATESEATS-27-E47", "R seats 47", "2026-11-03",
+     0.1146, 0.135, "copula rho=0.65", "no"),
+    ("T-002", "RSENATESEATS-27-E48", "R seats 48", "2026-11-03",
+     0.1137, 0.205, "copula rho=0.65", "no"),
+    ("T-002", "RSENATESEATS-27-E49", "R seats 49", "2026-11-03",
+     0.1024, 0.105, "copula rho=0.65", "no"),
+    ("T-002", "RSENATESEATS-27-E50", "R seats 50", "2026-11-03",
+     0.0882, 0.115, "copula rho=0.65", "no"),
+    ("T-002", "RSENATESEATS-27-E51", "R seats 51", "2026-11-03",
+     0.0730, 0.065, "copula rho=0.65", "yes"),
+    ("T-002", "RSENATESEATS-27-E52", "R seats 52", "2026-11-03",
+     0.0606, 0.055, "copula rho=0.65", "yes"),
+    ("T-002", "RSENATESEATS-27-E53", "R seats 53", "2026-11-03",
+     0.0463, 0.035, "copula rho=0.65", "yes"),
+    ("T-002", "RSENATESEATS-27-E54", "R seats 54", "2026-11-03",
+     0.0355, 0.020, "copula rho=0.65", "yes"),
+    ("T-002", "RSENATESEATS-27-E55", "R seats 55", "2026-11-03",
+     0.0243, 0.015, "copula rho=0.65", "yes"),
+    ("T-002", "RSENATESEATS-27-A57", "R seats >=58", "2026-11-03",
+     0.0243, 0.015, "copula rho=0.65; tails true-sim n=40000 seed 7", "yes"),
+    # T-005: fair 0.08 comp-based upper bound per body; 7/16 sp9, bid 7c < 30c trigger
+    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "Henry 18,356 rush yds", "2031-01-01",
+     0.08, 0.115, "comp-based upper bound 0.08", "no"),
+    # T-009: nowcast 0.2535 (unchanged, delta 0bp), sigma 0.19; sp<=5c only
+    ("T-009", "KXCPI-26OCT-T-0.1", "Oct 2026 CPI m/m", "2026-11-10",
+     0.9449, 0.985, "nowcast 0.2535 2026-10-23", "no"),
+    ("T-009", "KXCPI-26OCT-T0.0", "Oct 2026 CPI m/m", "2026-11-10",
+     0.8579, 0.975, "nowcast 0.2535 2026-10-23", "no"),
+    ("T-009", "KXCPI-26OCT-T0.1", "Oct 2026 CPI m/m", "2026-11-10",
+     0.7070, 0.885, "nowcast 0.2535 2026-10-23", "no"),
+    ("T-009", "KXCPI-26OCT-T0.2", "Oct 2026 CPI m/m", "2026-11-10",
+     0.5073, 0.610, "nowcast 0.2535 2026-10-23", "no"),
+    ("T-009", "KXCPI-26OCT-T0.3", "Oct 2026 CPI m/m", "2026-11-10",
+     0.3058, 0.245, "nowcast 0.2535 2026-10-23", "yes"),
+    ("T-009", "KXCPI-26OCT-T0.4", "Oct 2026 CPI m/m", "2026-11-10",
+     0.1505, 0.065, "nowcast 0.2535 2026-10-23", "yes"),
+    ("T-009", "KXCPI-26OCT-T0.5", "Oct 2026 CPI m/m", "2026-11-10",
+     0.0593, 0.015, "nowcast 0.2535 2026-10-23", "yes"),
+]
+
+n_cal, n_kelly = 0, 0
+for thesis, ticker, event, edate, fair, market, fsrc, side in rows:
+    r = subprocess.run(
+        [PY, "calibration.py", "record", "--thesis", thesis, "--ticker", ticker,
+         "--event", event, "--event-date", edate, "--fair", str(fair),
+         "--market", str(market), "--fair-source", fsrc],
+        cwd=SC, capture_output=True, text=True)
+    assert r.returncode == 0, (ticker, r.stderr[:200])
+    n_cal += 1
+    k = subprocess.run(
+        [PY, "kelly.py", "log", "--thesis", thesis, "--ticker", ticker,
+         "--side", side, "--fair", str(fair), "--market", str(market),
+         "--actual-contracts", "0", "--actual-notional-cents", "0.0",
+         "--note", f"watch {DATE} {RUN}; no trades"],
+        cwd=SC, capture_output=True, text=True)
+    assert k.returncode == 0, (ticker, k.stderr[:200])
+    n_kelly += 1
+print(f"calibration rows upserted: {n_cal}; paper-Kelly rows logged: {n_kelly}; actual contracts 0 (no trades)")

```


## Review

**1. BLOCKERs**
None.

**2. MINORs**
- **Redundant column `kelly_side`**: In every row, `side` is deterministically `"yes" if fair > market else "no"`. Hardcoding it in 22 tuples invites a copy-paste sign error on future batches. Compute it in the loop (`side = "yes" if fair > market else "no"`) and drop the 8th tuple element.

**2b. PONYTAIL pass**
- **One-off script committed to `scanner/`**: `watch_batch_0212_20261023.py` is a timestamped single-run data-entry script that spawns 44 sequential Python subprocesses (`calibration.py` and `kelly.py`). If calibration/kelly logging is a recurring watch-batch step, import the underlying functions from `calibration` and `kelly` directly instead of `subprocess.run([PY, ...])` 44 times, and don't accumulate one file per watch run in `scanner/` unless git-tracked batch scripts are an explicit audit-trail requirement.
- **`n_cal` / `n_kelly` counters**: Both always equal `len(rows)` if the loop completes (since `assert` aborts otherwise). Delete both counters and print `len(rows)`.

**3. Missing context**
- Cannot verify whether `calibration.py` and `kelly.py` expect `fair` and `market` as YES-side probabilities when `--side no` is passed to `kelly.py` (or if `kelly.py` internally flips `1 - fair` / `1 - market`).
- Cannot verify the live market quotes or `senate_model.py` outputs from the diff alone.

VERDICT: MINOR

#!/usr/bin/env python3
"""Watch 2026-10-20 12:12 PT: calibration upserts + paper-Kelly rows (23 each).

Reads: results/watch-reads-20261020-1913Z.json.

Step 0: nowcast 0.2688 unchanged (changed=false, delta 0bp, sigma 0.19) -
stale-nowcast no-add rule applies normally. Step 0b: away=false.
Step 10: skipped - no new LIVE-ARMED theses, no new sprints.
Step 6b H-011 skipped (12:xx, not 14:xx). T-008 CLV snapshot SKIPPED
(Odds API quota exhausted; measurement only).

T-001: model P(Dem control, rho=0.65)=60.7% vs CONTROLS-2026-D 64/65
(sp1, mid 64.5; gap 3.8c < 8c); Polymarket 64.5 (0c vs Kalshi mid < 5c,
no cross-check note); 14/14 competitive races on market quotes
(32/35 total; KY, NE priors) - no fire.
T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads 1c, all <=8c).
Exact-leg fairs from this run's senate_model.py --dist (rho=0.65); tails
B45/A57 from TRUE sim totals (n=40000, seed 7, assemble_probs live probs;
B45=0.1245, A57=0.0250 per AGENTS.md). Max |model-mid| = 7.76c (E48:
0.1074 vs 18.5) - no 10c flag, stays research.
T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c, no trigger (needs bid >=30c);
fair 0.08 vs mid 0.115.
T-007: pair FIRED mechanically (28-T1.5 86.0 sp4 vs 29-T1.5 65.5 sp9,
gap 20.5c, only qualifying pair in 80-leg screen) - NO ADD per 2026-10-12
EXIT standing decision; live +5 29FEB01-T1.5 HOLDS (exit only if gap <10c
or pair-avg fair converges; pair-avg mid 75.75 vs fair ~77.75).
T-009: (a) FIRED mechanically on T0.1 (82/84 sp2, mid 83.0 vs fair 73.41,
gap 9.59c, rich), T0.3 (23/24 sp1, mid 23.5 vs fair 33.46, gap 9.96c,
cheap) - NO ADD per 2026-10-12 EXIT standing decision; live +5 T0.3 /
-5 T0.4 at thesis max, demo -2 T0.2 @ -48 / -5 T0.3 @ -53. T-0.1 (gap
3.17c) / T0.0 (gap 5.47c) / T0.2 (gap 0.56c) / T0.5 (gap 5.44c) / T0.4
(gap 7.51c) < 8c - no fire. Vinny standing close-trigger on T0.3 (YES
bid >= fair): bid 23 < 33.46, HOLDS. T0.6-T0.9 bidless - excluded from
calibration; T1.0 included with fair clamped to 2e-05 (norm_cdf underflow,
per 2026-10-19 20:12/22:12 precedent). Mids monotone - no (b) inversion.
Invalidation not tripped (nowcast unchanged) - all positions hold.
T-003 PMUS: 13/13 ok, all edges -1..-7c (books aligned) - no FLAG/NOTE;
read-only, no action.
No live/demo orders, fills, or cancels; realized P&L unchanged (live
+$1.02, demo +$4.92 cumulative; $10/day kill not tripped). No new series.
No errors. Report gate: silent.
kelly side = "yes" if fair > market else "no" (yes-space; kelly.py
complements internally). No trades this run; Kelly stays paper-only.
"""
import subprocess, sys

V = sys.executable
NOTE = "watch 2026-10-20 12:12 PT; no trades; Kelly stays paper-only"
CAL = "calibration.py"
KELLY = "kelly.py"

# (thesis, ticker, event, event_date, fair, market, fair_source)
rows = [
    ("T-001", "CONTROLS-2026-D", "Dem control Senate 2026", "2026-11-03",
     0.607, 0.645, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-B45", "R seats<=44", "2026-11-03",
     0.1245, 0.085, "copula rho=0.65 true-sim tails seed7"),
    ("T-002", "RSENATESEATS-27-E45", "R seats=45", "2026-11-03", 0.0681, 0.085, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E46", "R seats=46", "2026-11-03", 0.0999, 0.095, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E47", "R seats=47", "2026-11-03", 0.1079, 0.125, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E48", "R seats=48", "2026-11-03", 0.1074, 0.185, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E49", "R seats=49", "2026-11-03", 0.0996, 0.095, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E50", "R seats=50", "2026-11-03", 0.0877, 0.115, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E51", "R seats=51", "2026-11-03", 0.0771, 0.065, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E52", "R seats=52", "2026-11-03", 0.0633, 0.055, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E53", "R seats=53", "2026-11-03", 0.0497, 0.035, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E54", "R seats=54", "2026-11-03", 0.0369, 0.025, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E55", "R seats=55", "2026-11-03", 0.0254, 0.015, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-A57", "R seats>=58", "2026-11-03",
     0.0250, 0.015, "copula rho=0.65 true-sim tails seed7"),
    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "Derrick Henry 18356+ career rush yds",
     "2029-01-01", 0.08, 0.115, "comp-based upper bound"),
    ("T-009", "KXCPI-26OCT-T-0.1", "Oct CPI m/m > -0.1%", "2026-11-10", 0.9533, 0.985, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.0", "Oct CPI m/m > 0.0%", "2026-11-10", 0.8753, 0.930, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.1", "Oct CPI m/m > 0.1%", "2026-11-10", 0.7341, 0.830, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.2", "Oct CPI m/m > 0.2%", "2026-11-10", 0.5394, 0.545, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.3", "Oct CPI m/m > 0.3%", "2026-11-10", 0.3346, 0.235, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.4", "Oct CPI m/m > 0.4%", "2026-11-10", 0.1701, 0.095, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.5", "Oct CPI m/m > 0.5%", "2026-11-10", 0.0694, 0.015, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T1.0", "Oct CPI m/m > 1.0%", "2026-11-10", 2e-05, 0.015, "nowcast 0.2688 2026-10-20 fair-clamped"),
]

def run(*args):
    r = subprocess.run([V, args[0], *args[1:]], capture_output=True, text=True)
    if r.returncode != 0:
        print("FAIL", args[1:], r.stderr.strip()[:200])
        sys.exit(1)

n = 0
for th, tk, ev, evd, f, m, src in rows:
    run(CAL, "record", "--thesis", th, "--ticker", tk, "--event", ev,
        "--event-date", evd, "--fair", str(f), "--market", str(m),
        "--fair-source", src)
    side = "yes" if f > m else "no"
    run(KELLY, "log", "--thesis", th, "--ticker", tk, "--side", side,
        "--fair", str(f), "--market", str(m),
        "--actual-contracts", "0", "--actual-notional-cents", "0.0",
        "--note", NOTE)
    n += 1
print(f"OK: {n} calibration rows upserted, {n} paper-Kelly rows logged")

#!/usr/bin/env python3
"""Watch 2026-10-20 00:12 PT: calibration upserts + paper-Kelly rows (24 each).

T-001: model P(Dem control, rho=0.65)=0.603 vs CONTROLS-2026-D 62/63
(sp1, mid 0.625; gap 2.2c < 8c); Polymarket 64.5 (2c vs Kalshi mid < 5c,
no cross-check note); 32/35 races on Kalshi quotes (KY/NE/SD priors),
14/14 competitive on market quotes - no fire.
T-002: 14/15 two-sided (E57 ask-only excluded; spreads 1-2c, all <=8c).
Exact-leg fairs from this run's senate_model.py --dist (rho=0.65);
tails B45/A57 from TRUE sim totals (n=40000, seed 7, live probs via
assemble_probs; B45 P(R<=44)=0.1223, A57 P(R>=58)=0.0251 per AGENTS.md).
Max |model-mid| = 6.22c (E48: 0.1078 vs 17.0) - no 10c flag, stays
research.
T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c, no trigger (needs >=30c).
T-007: one qualifying pair (28-T1.5 85.0 sp6 vs 29-T1.5 65.5 sp9,
gap 19.5c) - FIRED mechanically, NO ADD per 2026-10-12 EXIT standing;
live +5 29FEB01-T1.5 @ ~68.6 HOLDS (exit only if gap < 10c or pair-avg
fair converges).
T-009: (a) FIRED mechanically on T0.1 (rich, gap 12.09), T0.3 (cheap,
gap 9.96), T0.4 (cheap, gap 12.51) - NO ADD per 2026-10-12 EXIT
standing; live 2/2 legs at thesis max (+5 T0.3 @ ~24 avg, -5 T0.4 @
~21.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.0 (gap 6.47c) and
T0.2 (gap 6.56c) no fire; T0.5 (gap 5.44c) no fire; T1.0 gap 1.5c no
fire. Vinny standing close-trigger on +5 T0.3 (YES bid >= fair 33.46):
bid 23 - not met, HOLDS. Mids monotone - no (b) inversion.
Invalidation not tripped (nowcast 0.2688 unchanged) - all positions hold.
T-003 PMUS screen: 13/13 pairs ok, edges -1..-7c - no FLAG/NOTE;
read-only, no action.
T-008 CLV: skipped (Odds API quota still exhausted).
Nowcast unchanged (changed=false) - the stale-nowcast no-add rule applies
normally.
kelly side = "yes" if fair > market else "no" (yes-space; kelly.py
complements internally). T1.0 fair clamped 2e-05 per 10-17 precedent
(log-loss needs nonzero). No trades this run; Kelly stays paper-only.
"""
import subprocess, sys

V = sys.executable
NOTE = "watch 2026-10-20 00:12 PT; no trades; Kelly stays paper-only"
CAL = "calibration.py"
KELLY = "kelly.py"

# (thesis, ticker, event, event_date, fair, market, fair_source)
rows = [
    ("T-001", "CONTROLS-2026-D", "Dem control Senate 2026", "2026-11-03",
     0.603, 0.625, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-B45", "R seats<=44", "2026-11-03",
     0.1223, 0.100, "copula rho=0.65 true-sim tails seed7"),
    ("T-002", "RSENATESEATS-27-E45", "R seats=45", "2026-11-03", 0.0676, 0.075, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E46", "R seats=46", "2026-11-03", 0.0988, 0.095, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E47", "R seats=47", "2026-11-03", 0.1064, 0.125, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E48", "R seats=48", "2026-11-03", 0.1078, 0.170, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E49", "R seats=49", "2026-11-03", 0.1002, 0.095, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E50", "R seats=50", "2026-11-03", 0.0886, 0.125, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E51", "R seats=51", "2026-11-03", 0.0774, 0.085, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E52", "R seats=52", "2026-11-03", 0.0637, 0.075, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E53", "R seats=53", "2026-11-03", 0.0508, 0.045, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E54", "R seats=54", "2026-11-03", 0.0377, 0.025, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E55", "R seats=55", "2026-11-03", 0.0258, 0.015, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E56", "R seats=56", "2026-11-03", 0.0169, 0.015, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-A57", "R seats>=58", "2026-11-03",
     0.0251, 0.025, "copula rho=0.65 true-sim tails seed7"),
    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "Derrick Henry 18356+ career rush yds",
     "2029-01-01", 0.08, 0.115, "comp-based upper bound"),
    ("T-009", "KXCPI-26OCT-T-0.1", "Oct CPI m/m > -0.1%", "2026-11-10", 0.9533, 0.985, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.0", "Oct CPI m/m > 0.0%", "2026-11-10", 0.8753, 0.940, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.1", "Oct CPI m/m > 0.1%", "2026-11-10", 0.7341, 0.855, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.2", "Oct CPI m/m > 0.2%", "2026-11-10", 0.5394, 0.605, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.3", "Oct CPI m/m > 0.3%", "2026-11-10", 0.3346, 0.235, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.4", "Oct CPI m/m > 0.4%", "2026-11-10", 0.1701, 0.045, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.5", "Oct CPI m/m > 0.5%", "2026-11-10", 0.0694, 0.015, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T1.0", "Oct CPI m/m > 1.0%", "2026-11-10", 0.00002, 0.015, "nowcast 0.2688 2026-10-20"),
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

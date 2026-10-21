#!/usr/bin/env python3
"""Watch 2026-10-20 18:12 PT: calibration upserts + paper-Kelly rows (23 each).

T-001: implied P(Dem control, rho=0.65)=61.2% vs CONTROLS-2026-D mid 64.5
(64/65, sp1); gap 3.3c < 8c; Polymarket 63.5 (1c vs Kalshi < 5c, no note);
14/14 competitive races on market quotes (missing=[]; >=10/14 OK).
T-002: --dist rho=0.65 exact R45-55 + B45/A57 tail rows this run; E56/E57 ask-only excluded
(spreads 1-3c all <=8c); true-sim tails B45 0.1211 / A57 0.0248
(n=40000, seed=7, rho=0.65, live probs via assemble_probs, R=100-D).
Max |model-mid| = 8.6c (E48: 0.1090 vs 19.5) - no 10c flag, stays research.
T-003 PMUS: 13/13 ok, all edges -1..-7c - no FLAG/NOTE; read-only.
T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c < 30c trigger, no fire.
T-007: one qualifying pair (28FEB01-T1.5 86.0 sp4 vs 29FEB01-T1.5 60.5
sp19, gap 25.5c) FIRED mechanically - NO ADD per 2026-10-12 EXIT standing
decision; live +5 29FEB01-T1.5 @ ~68.6 at thesis max, HOLDS (gap >= 10c).
T-009 (a) FIRED mechanically on T0.1 (rich, gap 9.59c), T0.3 (cheap,
gap 15.96c), T0.4 (cheap, gap 14.01c) - NO ADD: EXIT standing decision;
live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3.
Vinny standing close-trigger on +5 T0.3 (YES bid >= fair 33.46): bid 17,
not met, HOLDS. T0.6-T0.8, T1.0 bidless (no mid) - excluded from
calibration. Mids monotone - no (b) inversion. Invalidation not tripped
(nowcast 0.2688 unchanged) - all positions hold. No trades; Kelly stays
paper-only. Reads: results/watch-reads-20261021-0114Z.json.
"""
import subprocess, sys

V = sys.executable
NOTE = "watch 2026-10-20 18:12 PT; no trades; Kelly stays paper-only"
CAL = "calibration.py"
KELLY = "kelly.py"

# (thesis, ticker, event, event_date, fair, market, fair_source)
rows = [
    ("T-001", "CONTROLS-2026-D", "Dem control Senate 2026", "2026-11-03",
     0.612, 0.645, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-B45", "R seats<=44", "2026-11-03",
     0.1211, 0.095, "copula rho=0.65 true-sim tails seed7"),
    ("T-002", "RSENATESEATS-27-E45", "R seats=45", "2026-11-03", 0.0684, 0.085, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E46", "R seats=46", "2026-11-03", 0.1017, 0.095, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E47", "R seats=47", "2026-11-03", 0.1110, 0.125, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E48", "R seats=48", "2026-11-03", 0.1090, 0.195, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E49", "R seats=49", "2026-11-03", 0.1004, 0.100, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E50", "R seats=50", "2026-11-03", 0.0884, 0.115, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E51", "R seats=51", "2026-11-03", 0.0755, 0.065, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E52", "R seats=52", "2026-11-03", 0.0617, 0.055, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E53", "R seats=53", "2026-11-03", 0.0491, 0.035, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E54", "R seats=54", "2026-11-03", 0.0362, 0.025, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E55", "R seats=55", "2026-11-03", 0.0248, 0.015, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-A57", "R seats>=58", "2026-11-03",
     0.0248, 0.015, "copula rho=0.65 true-sim tails seed7"),
    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "Derrick Henry 18356+ career rush yds",
     "2029-01-01", 0.08, 0.115, "comp-based upper bound"),
    ("T-009", "KXCPI-26OCT-T-0.1", "Oct CPI m/m > -0.1%", "2026-11-10", 0.9533, 0.985, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.0", "Oct CPI m/m > 0.0%", "2026-11-10", 0.8753, 0.925, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.1", "Oct CPI m/m > 0.1%", "2026-11-10", 0.7341, 0.830, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.2", "Oct CPI m/m > 0.2%", "2026-11-10", 0.5394, 0.475, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.3", "Oct CPI m/m > 0.3%", "2026-11-10", 0.3346, 0.175, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.4", "Oct CPI m/m > 0.4%", "2026-11-10", 0.1701, 0.030, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.5", "Oct CPI m/m > 0.5%", "2026-11-10", 0.0694, 0.015, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.9", "Oct CPI m/m > 0.9%", "2026-11-10", 0.0002, 0.015, "nowcast 0.2688 2026-10-20"),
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

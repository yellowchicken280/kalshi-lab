#!/usr/bin/env python3
"""Watch 2026-10-22 00:12 PT: calibration upserts + paper-Kelly rows (21 each).

T-001: implied P(Dem control, rho=0.65)=62.8% vs CONTROLS-2026-D mid 66.5
(66/67, sp1); gap 3.7c < 8c; Polymarket 66.5 (0c vs Kalshi < 5c, no note);
33/35 races on market quotes, 14/14 competitive OK (missing=[]) - no fire.
T-002: --dist rho=0.65 + true-sim tails this run (B45 0.1255 / A57 0.0234,
n=40000, seed 7, live probs via assemble_probs); 13/15 two-sided
(E56/E57 ask-only excluded; spreads 1c on the rest, all <=8c).
Max |model-mid| = 9.53c (E48: 0.1147 vs 21.0, sp2) - 13th 10c screen,
HOLD; T-002 candidate stays DEAD per tiebreaker, T-012 is the live path.
T-003 PMUS: 13/13 ok, all edges -2..-7c - no FLAG/NOTE; read-only.
T-005: DHENRY 7/15 (sp8, mid 11.0) - bid 7c < 30c trigger, no fire.
T-007: 1 qualifying pair (28-T1.5 84.5 sp7 vs 29-T1.5 57.5 sp25, gap 27.0c)
- mechanical fire, NO ADD: live +5 29FEB01-T1.5 @ ~68.6 at thesis max +
2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or
pair-avg fair converges to entry; pair-avg mid 71.0).
T-009 (a) FIRED mechanically on T0.0 (96/97, sp1, mid 96.5 vs fair 85.79,
gap 10.71c, rich), T0.1 (80/81, sp1, mid 80.5 vs fair 70.70, gap 9.80c,
rich), T0.4 (4/7, sp3, mid 5.5 vs fair 15.05, gap 9.55c, cheap) - NO ADD:
EXIT standing decision; live +5 T0.3 / -5 T0.4 at thesis max, demo -2
T0.2 / -5 T0.3. T0.2 (sp6), T0.3 (sp7) fail the <=5c rule. Vinny standing
close-trigger on +5 T0.3 (YES bid >= fair 30.58): bid 19, not met, HOLDS.
Mids monotone - no (b) inversion. Invalidation not tripped (nowcast 0.2535
unchanged) - all positions hold.
T-012: exit check - PM exactly-48 bid/ask 17/18, mid 17.5 (fresh <1h,
unchanged since execution); Kalshi E48 20/22 (NO bid 78). Exit (a):
78 >= 82.5-1 = 81.5? NO. Exit (b): 17.5 >= 20? NO. No rule ambiguity.
HOLDS to settlement. Mark: NO bid 78 vs our 79 entry = ~-1c/ct unrealized.
Live fills: none this run. Live positions stand: +5 KXCPI-26OCT-T0.3,
-5 KXCPI-26OCT-T0.4, +5 KXUSCPIYEAR-29FEB01-T1.5 @ ~68.6, -6
RSENATESEATS-27-E48 (NO 6ct @ 79c); demo -2 KXCPI-26OCT-T0.2 / -5
KXCPI-26OCT-T0.3.
Infra note: VM redeployed overnight; /etc unit + proxy.env wiped. Rebuilt
via scanner/egress_ensure.sh (fast-path/no-op when healthy); tunnel up,
SOCKS egress verified Los Angeles CA (34.102.110.135), Kalshi prod API
reachable through it. kalshi_client fail-loud routing worked throughout.
No trades; Kelly stays paper-only. Reads: results/watch-reads-20261022-0802Z.json.
"""
import subprocess, sys

V = sys.executable
NOTE = "watch 2026-10-22 00:12 PT; no trades; Kelly stays paper-only"
CAL = "calibration.py"
KELLY = "kelly.py"

# (thesis, ticker, event, event_date, fair, market, fair_source)
rows = [
    ("T-001", "CONTROLS-2026-D", "Dem control Senate 2026", "2026-11-03",
     0.628, 0.665, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-B45", "R seats<=44", "2026-11-03",
     0.1255, 0.095, "copula rho=0.65 true-sim tails seed7"),
    ("T-002", "RSENATESEATS-27-E45", "R seats=45", "2026-11-03", 0.0707, 0.085, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E46", "R seats=46", "2026-11-03", 0.1012, 0.105, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E47", "R seats=47", "2026-11-03", 0.1140, 0.125, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E48", "R seats=48", "2026-11-03", 0.1147, 0.210, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E49", "R seats=49", "2026-11-03", 0.1016, 0.105, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E50", "R seats=50", "2026-11-03", 0.0866, 0.115, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E51", "R seats=51", "2026-11-03", 0.0723, 0.055, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E52", "R seats=52", "2026-11-03", 0.0587, 0.055, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E53", "R seats=53", "2026-11-03", 0.0463, 0.035, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E54", "R seats=54", "2026-11-03", 0.0345, 0.025, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E55", "R seats=55", "2026-11-03", 0.0236, 0.015, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-A57", "R seats>=58", "2026-11-03",
     0.0234, 0.015, "copula rho=0.65 true-sim tails seed7"),
    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "Derrick Henry 18356+ career rush yds",
     "2029-01-01", 0.08, 0.110, "comp-based upper bound"),
    ("T-009", "KXCPI-26OCT-T0.0", "Oct CPI m/m > 0.0%", "2026-11-10", 0.8579, 0.965, "nowcast 0.2535 2026-10-22"),
    ("T-009", "KXCPI-26OCT-T0.1", "Oct CPI m/m > 0.1%", "2026-11-10", 0.7070, 0.805, "nowcast 0.2535 2026-10-22"),
    ("T-009", "KXCPI-26OCT-T0.4", "Oct CPI m/m > 0.4%", "2026-11-10", 0.1505, 0.055, "nowcast 0.2535 2026-10-22"),
    ("T-009", "KXCPI-26OCT-T0.5", "Oct CPI m/m > 0.5%", "2026-11-10", 0.0593, 0.015, "nowcast 0.2535 2026-10-22"),
    ("T-009", "KXCPI-26OCT-T0.9", "Oct CPI m/m > 0.9%", "2026-11-10", 0.0001, 0.015, "nowcast 0.2535 2026-10-22"),
    ("T-009", "KXCPI-26OCT-T1.0", "Oct CPI m/m > 1.0%", "2026-11-10", 0.00002, 0.015, "nowcast 0.2535 2026-10-22"),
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

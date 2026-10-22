#!/usr/bin/env python3
"""Watch 2026-10-21 18:12 PT: calibration upserts + paper-Kelly rows (22 each).

T-001: implied P(Dem control, rho=0.65)=62.8% vs CONTROLS-2026-D mid 66.5
(66/67, sp1); gap 3.7c < 8c; Polymarket 66.5 (0c vs Kalshi < 5c, no note);
14/14 competitive races on market quotes (missing=[]) - no fire.
T-002: --dist rho=0.65 exact R45-54 + E48 + true-sim tails this run
(B45 0.1205 / A57 0.0255, n=40000, seed=7, live probs via assemble_probs);
E55/E56/E57 bidless excluded (spreads 1-2c on the rest, all <=8c).
Max |model-mid| = 10.04c (E48: 0.1146 vs 21.5) - 11th 10c screen, HOLD;
T-002 candidate stays DEAD per tiebreaker, T-012 is the live path.
T-003 PMUS: 13/13 ok, all edges -2..-7c - no FLAG/NOTE; read-only.
T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c < 30c trigger, no fire.
T-007: 0 qualifying pairs in 80-leg screen (5th) - live +5 29FEB01-T1.5
@ ~68.6 HOLDS (no exit signal without a pair).
T-009 (a) FIRED mechanically on T0.0 (94/97, sp3, mid 95.5 vs fair 85.79,
gap 9.71c, rich), T0.3 (19/20, sp1, mid 19.5 vs fair 30.58, gap 11.08c,
cheap), T0.4 (4/5, sp1, mid 4.5 vs fair 15.05, gap 10.55c, cheap) - NO
ADD: EXIT standing decision; live +5 T0.3 / -5 T0.4 at thesis max,
demo -2 T0.2 / -5 T0.3. Vinny standing close-trigger on +5 T0.3 (YES bid
>= fair 30.58): bid 19, not met, HOLDS. Mids monotone - no (b) inversion.
Invalidation not tripped (nowcast 0.2535 unchanged) - all positions hold.
T-012: trigger STILL PRINTS (PM exact-48 bid/ask 17/18, mid 17.5 <1h fresh;
Kalshi E48 21/22, NO ask 79c <= 80c, spread 1c <= 5c, YES-bid contra 2011ct
>= 12ct, post-fee edge ~+2.3c/ct >= +1.5c) - API-path 403 blocks; alerted
to Vinny for manual in-app placement (standing route); CA egress fix
building in parallel (18:52 subagent, read-only verification).
Live book: +10 KXNBAGAME-26OCT21MINMIA-MIA still showing, no lab journal
record - Vinny's personal position, not managed.
No trades; Kelly stays paper-only. Reads: results/watch-reads-20261022-0158Z.json.
"""
import subprocess, sys

V = sys.executable
NOTE = "watch 2026-10-21 18:12 PT; no trades; Kelly stays paper-only"
CAL = "calibration.py"
KELLY = "kelly.py"

# (thesis, ticker, event, event_date, fair, market, fair_source)
rows = [
    ("T-001", "CONTROLS-2026-D", "Dem control Senate 2026", "2026-11-03",
     0.628, 0.665, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-B45", "R seats<=44", "2026-11-03",
     0.1205, 0.095, "copula rho=0.65 true-sim tails seed7"),
    ("T-002", "RSENATESEATS-27-E45", "R seats=45", "2026-11-03", 0.0709, 0.085, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E46", "R seats=46", "2026-11-03", 0.1046, 0.105, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E47", "R seats=47", "2026-11-03", 0.1155, 0.125, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E48", "R seats=48", "2026-11-03", 0.1146, 0.215, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E49", "R seats=49", "2026-11-03", 0.1014, 0.105, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E50", "R seats=50", "2026-11-03", 0.0864, 0.105, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E51", "R seats=51", "2026-11-03", 0.0713, 0.065, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E52", "R seats=52", "2026-11-03", 0.0582, 0.055, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E53", "R seats=53", "2026-11-03", 0.0459, 0.035, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E54", "R seats=54", "2026-11-03", 0.0345, 0.020, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-A57", "R seats>=58", "2026-11-03",
     0.0255, 0.015, "copula rho=0.65 true-sim tails seed7"),
    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "Derrick Henry 18356+ career rush yds",
     "2029-01-01", 0.08, 0.115, "comp-based upper bound"),
    ("T-009", "KXCPI-26OCT-T-0.1", "Oct CPI m/m > -0.1%", "2026-11-10", 0.9449, 0.985, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.0", "Oct CPI m/m > 0.0%", "2026-11-10", 0.8579, 0.955, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.1", "Oct CPI m/m > 0.1%", "2026-11-10", 0.7070, 0.780, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.2", "Oct CPI m/m > 0.2%", "2026-11-10", 0.5073, 0.585, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.3", "Oct CPI m/m > 0.3%", "2026-11-10", 0.3058, 0.195, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.4", "Oct CPI m/m > 0.4%", "2026-11-10", 0.1505, 0.045, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.5", "Oct CPI m/m > 0.5%", "2026-11-10", 0.0593, 0.015, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.9", "Oct CPI m/m > 0.9%", "2026-11-10", 0.0001, 0.015, "nowcast 0.2535 2026-10-21"),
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

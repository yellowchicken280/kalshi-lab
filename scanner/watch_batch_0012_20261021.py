#!/usr/bin/env python3
"""Watch 2026-10-21 00:12 PT: calibration upserts + paper-Kelly rows (23 each).

T-001: model P(Dem control, rho=0.65)=0.611 vs CONTROLS-2026-D 65/66
(sp1, mid 0.655; gap 4.4c < 8c); Polymarket 64.5 (1c vs Kalshi mid < 5c,
no cross-check note); 32/35 on market quotes, all 14 competitive OK
(KY/NE priors) - no fire.
T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-2c, all
<=8c). Exact-leg fairs from this run's senate_model.py --dist (rho=0.65);
tails B45/A57 from TRUE sim totals (n=40000, seed=7, live probs via
assemble_probs; B45=R<=44 -> 0.1208, A57=R>=58 -> 0.0249 per AGENTS.md).
*** SECOND 10c SCREEN HIT IN A ROW: E48 mid 22.0 (21/23, sp2) vs fair
0.1087 -> gap 11.13c >= 10c. NO TRADE: T-002 entry trigger was never
defined in writing ("TBD pending a real 10c+ dislocation"); conservative
resolution per methodology s6 -> HOLD + digest line, no live/demo order
(precedent: 2026-10-20 22:12 run). Executable edge at YES bid 21 is only
10.13c pre-fee, book thin (11 @ 21); model (rho=0.65) could be the error,
not the market. All other legs max gap 2.71c (E50).
T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c < 30c trigger, no fire.
T-007: 80-leg screen, ZERO qualifying pairs (2nd run). Live +5 29FEB01-T1.5
@ ~68.6 HOLDS per 2026-10-12 EXIT standing (exit only if gap <10c or
pair-avg fair converges). Mark: bid 29 / ask 70 (sp41, wide), mid 49.5 ->
-19.1c/ct mid-mark.
T-009: (a) FIRED mechanically on T0.1 (rich, gap 9.09c), T0.3 (cheap,
gap 17.96c), T0.4 (cheap, gap 14.51c) - NO ADD per 2026-10-12 EXIT
standing; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3.
Ladder still repricing down: T0.3 mid 15.5, T0.4 mid 2.5 (nowcast
unchanged at 0.2688 - pure market move). Vinny standing close-trigger on
+5 T0.3 (YES bid >= fair 33.46): bid 15, not met, HOLDS. T0.0 gap 6.97c
<8c no fire; T0.6-T0.8 bidless, T1.0 fair rounds to 0.0000 (log-loss
unsafe) - excluded from calibration. Mids monotone - no inversion.
Invalidation not tripped (nowcast unchanged) - all positions hold.
Live marks: T0.3 long ~-11c/ct mid-mark (basis 26.5), T0.4 short +18.5c/ct
(deep in the money). Live +10 MIA NBA pre-game (tips ~19:30 PT): no journal
rows - treated as Vinny's personal trade, no action.
T-003 PMUS screen: 13/13 pairs ok, edges -1..-7c - no FLAG/NOTE;
read-only, no action.
T-008 CLV: snapshot self-skipped (Odds API quota exhausted, resets Nov 1;
measurement only).
Step 6b H-011 skipped (00:xx, not 14:xx). Step 10 skipped - no new
LIVE-ARMED theses, no new sprints. Nowcast unchanged (changed=false).
kelly side = "yes" if fair > market else "no" (yes-space; kelly.py
complements internally). T0.9 fair 0.0002 raw (nonzero, log-loss safe).
No trades this run; Kelly stays paper-only.
"""
import subprocess
import sys

V = sys.executable
NOTE = "watch 2026-10-21 00:12 PT; no trades; Kelly stays paper-only"
CAL = "calibration.py"
KELLY = "kelly.py"

# (thesis, ticker, event, event_date, fair, market, fair_source)
rows = [
    ("T-001", "CONTROLS-2026-D", "Dem control Senate 2026", "2026-11-03",
     0.611, 0.655, "copula rho=0.65"),
    # T-002: exact-leg fairs rho=0.65; tails true-sim (see docstring)
    ("T-002", "RSENATESEATS-27-B45", "R seats<=44", "2026-11-03",
     0.1208, 0.095, "copula rho=0.65 true-sim tails seed7"),
    ("T-002", "RSENATESEATS-27-E45", "R seats=45", "2026-11-03",
     0.0686, 0.085, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E46", "R seats=46", "2026-11-03",
     0.1016, 0.095, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E47", "R seats=47", "2026-11-03",
     0.1108, 0.125, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E48", "R seats=48", "2026-11-03",
     0.1087, 0.220, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E49", "R seats=49", "2026-11-03",
     0.1002, 0.095, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E50", "R seats=50", "2026-11-03",
     0.0879, 0.115, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E51", "R seats=51", "2026-11-03",
     0.0754, 0.065, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E52", "R seats=52", "2026-11-03",
     0.0617, 0.055, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E53", "R seats=53", "2026-11-03",
     0.0493, 0.035, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E54", "R seats=54", "2026-11-03",
     0.0362, 0.025, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E55", "R seats=55", "2026-11-03",
     0.0250, 0.015, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-A57", "R seats>=58", "2026-11-03",
     0.0249, 0.015, "copula rho=0.65 true-sim tails seed7"),
    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356",
     "Derrick Henry 18356+ career rush yds", "2029-01-01",
     0.08, 0.115, "comp-based upper bound"),
    # T-009: nowcast 0.2688 (2026-10-20), sigma 0.19; legs w/ mid & log-loss-safe fair
    ("T-009", "KXCPI-26OCT-T-0.1", "Oct CPI m/m > -0.1%", "2026-11-10",
     0.9533, 0.975, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.0", "Oct CPI m/m > 0.0%", "2026-11-10",
     0.8753, 0.945, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.1", "Oct CPI m/m > 0.1%", "2026-11-10",
     0.7341, 0.825, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.2", "Oct CPI m/m > 0.2%", "2026-11-10",
     0.5394, 0.525, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.3", "Oct CPI m/m > 0.3%", "2026-11-10",
     0.3346, 0.155, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.4", "Oct CPI m/m > 0.4%", "2026-11-10",
     0.1701, 0.025, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.5", "Oct CPI m/m > 0.5%", "2026-11-10",
     0.0694, 0.015, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.9", "Oct CPI m/m > 0.9%", "2026-11-10",
     0.0002, 0.015, "nowcast 0.2688 2026-10-20"),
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

print(f"DONE: {n} calibration rows upserted, {n} kelly rows logged")

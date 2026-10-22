#!/usr/bin/env python3
"""Watch 2026-10-22 02:12 PT: calibration upserts + paper-Kelly rows (22 each).

T-001: model P(Dem control, rho=0.65)=0.627 vs CONTROLS-2026-D 66/67
(sp1, mid 0.665; gap 3.8c < 8c); Polymarket 66.5 (0c vs Kalshi mid < 5c,
no cross-check note); 33/35 on market quotes, 14/14 competitive OK
(KY/NE priors) - no fire.
T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-3c, all
<=8c). Exact-leg fairs from this run's senate_model.py --dist (rho=0.65);
tails B45/A57 from TRUE sim totals (n=40000, seed=7, live probs via
assemble_probs; B45=R<=44 -> 0.1255, A57=R>=58 -> 0.0245 per AGENTS.md).
*** E48 12th consecutive 10c screen: mid 21.5 (20/23, sp3) vs fair
0.1147 -> gap 10.03c >= 10c. NO TRADE: T-002 entry trigger was never
defined in writing ("TBD pending a real 10c+ dislocation"); conservative
resolution per methodology s6 -> HOLD + digest line, no live/demo order
(precedent: 2026-10-20 22:12 run). The T-002 route is dead per the
e48-tiebreaker (rho=0.65 overstates correlation; market-implied rho
~0.15-0.25); T-012 is the live path on E48. All other legs max gap
2.87c (E50).
T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c < 30c trigger, no fire.
T-007: 80-leg screen, ONE qualifying pair this run: 28FEB01-T1.5 mid
84.5 (sp7) vs 29FEB01-T1.5 mid 60.0 (sp20), gap 24.5c - NO ADD per
2026-10-12 EXIT standing; live +5 29FEB01-T1.5 @ ~68.6 HOLDS (exit only
if gap <10c or pair-avg fair converges). Live mark: mid 60.0 ->
-8.6c/ct mid-mark.
T-009: nowcast 0.2535 unchanged (changed=false; sigma 0.19). (a) FIRED
mechanically on T0.0 (97/98, sp1, mid 97.5 vs fair 85.79, gap 11.71c,
rich), T0.1 (79/81, sp2, mid 80.0 vs fair 70.70, gap 9.30c, rich), T0.2
(57/62, sp5, mid 59.5 vs fair 50.73, gap 8.77c, rich), T0.4 (6/7, sp1,
mid 6.5 vs fair 15.05, gap 8.55c, cheap) - NO ADD per 2026-10-12 EXIT
standing; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3.
T0.3 mid 25.5 (25/26, sp1) - Vinny standing close-trigger (YES bid >=
fair 30.58): bid 25, not met, HOLDS. T-0.1 bidless, T0.6-T0.8 bidless,
T1.0 fair rounds to 0.0000 (log-loss unsafe) - excluded. Mids monotone -
no inversion. Invalidation not tripped (nowcast unchanged) - all
positions hold.
T-012: exit check - PM exactly-48 bid/ask 17/18, mid 17.5 (gamma-api
event 106193, fresh this run); Kalshi E48 20/23 sp3 -> NO bid 77;
exit (a) needs NO bid >= 81.5 (PM fair NO 82.5 - 1c) on 2 consecutive
runs: 77 < 81.5 not met; (b) PM mid 17.5 < 20 not met; (c) no resolution
ambiguity. HOLDS to settlement per exits.
T-003 PMUS screen: 13/13 pairs ok, edges -2..-7c - no FLAG/NOTE;
read-only, no action.
Live book: -6 E48 (T-012), +5 T0.3, -5 T0.4, +5 29FEB01-T1.5 - all hold.
Demo book: -2 T0.2, -5 T0.3 - hold. No live/demo orders, fills, or
cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss
kill not tripped). T-008 CLV snapshot skipped (Odds API quota exhausted,
resets Nov 1; measurement only). Step 6b H-011 skipped (02:xx, not
14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints.
No errors, no new series. Report gate: silent.
kelly side = "yes" if fair > market else "no" (yes-space; kelly.py
complements internally). No trades this run; Kelly stays paper-only.
"""
import subprocess
import sys

V = sys.executable
NOTE = "watch 2026-10-22 02:12 PT; no trades; Kelly stays paper-only"
CAL = "calibration.py"
KELLY = "kelly.py"

# (thesis, ticker, event, event_date, fair, market, fair_source)
rows = [
    ("T-001", "CONTROLS-2026-D", "Dem control Senate 2026", "2026-11-03",
     0.627, 0.665, "copula rho=0.65"),
    # T-002: exact-leg fairs rho=0.65; tails true-sim (see docstring)
    ("T-002", "RSENATESEATS-27-B45", "R seats<=44", "2026-11-03",
     0.1255, 0.095, "copula rho=0.65 true-sim tails seed7"),
    ("T-002", "RSENATESEATS-27-E45", "R seats=45", "2026-11-03",
     0.0707, 0.085, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E46", "R seats=46", "2026-11-03",
     0.1011, 0.105, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E47", "R seats=47", "2026-11-03",
     0.1138, 0.125, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E48", "R seats=48", "2026-11-03",
     0.1147, 0.215, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E49", "R seats=49", "2026-11-03",
     0.1012, 0.105, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E50", "R seats=50", "2026-11-03",
     0.0863, 0.115, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E51", "R seats=51", "2026-11-03",
     0.0722, 0.055, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E52", "R seats=52", "2026-11-03",
     0.0592, 0.055, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E53", "R seats=53", "2026-11-03",
     0.0462, 0.035, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E54", "R seats=54", "2026-11-03",
     0.0342, 0.025, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E55", "R seats=55", "2026-11-03",
     0.0240, 0.015, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-A57", "R seats>=58", "2026-11-03",
     0.0245, 0.015, "copula rho=0.65 true-sim tails seed7"),
    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356",
     "Derrick Henry 18356+ career rush yds", "2029-01-01",
     0.08, 0.115, "comp-based upper bound"),
    # T-009: nowcast 0.2535 (2026-10-21), sigma 0.19; legs w/ mid & log-loss-safe fair
    ("T-009", "KXCPI-26OCT-T0.0", "Oct CPI m/m > 0.0%", "2026-11-10",
     0.8579, 0.975, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.1", "Oct CPI m/m > 0.1%", "2026-11-10",
     0.7070, 0.800, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.2", "Oct CPI m/m > 0.2%", "2026-11-10",
     0.5073, 0.595, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.3", "Oct CPI m/m > 0.3%", "2026-11-10",
     0.3058, 0.255, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.4", "Oct CPI m/m > 0.4%", "2026-11-10",
     0.1505, 0.065, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.5", "Oct CPI m/m > 0.5%", "2026-11-10",
     0.0593, 0.020, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.9", "Oct CPI m/m > 0.9%", "2026-11-10",
     0.0001, 0.015, "nowcast 0.2535 2026-10-21"),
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
        "--fair", str(f), "--market", str(m), "--actual-contracts", "0",
        "--actual-notional-cents", "0", "--note", NOTE)
    n += 1
print(f"OK: {n} calibration rows + {n} Kelly rows upserted")

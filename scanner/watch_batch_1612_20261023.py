#!/usr/bin/env python3
"""Watch 2026-10-23 16:12 PT: calibration upserts + paper-Kelly rows (22 each).

Nowcast 0.2535 unchanged (changed=false; delta 0bp; sigma 0.19).
T-001: model P(Dem control, rho=0.65)=0.621 vs CONTROLS-2026-D 66/67
(sp1, mid 0.665; gap 4.4c < 8c); Polymarket Senate Dem 67.5
(1.0c vs Kalshi mid < 5c, no cross-check note); 34/35 races on market
quotes (KY prior), all 14 competitive on quotes - no fire.
T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads 1c, all
<=8c). Exact-leg fairs from this run's senate_model.py --dist
(rho=0.65); tails B45/A57 from TRUE sim totals (n=40000, seed 7,
rho=0.65, live probs via assemble_probs; totals are Dem seats so
B45=R<=44 -> D>=56 = 0.122925, A57=R>=58 -> D<=42 = 0.024325). Max
|model-mid| = 10.64c (E48: 0.1086 vs mid 21.5, sp1) - MECHANICAL
10c FLAG (2nd consecutive run >=10c; 14:12 was 10.05c) but NO ENTRY:
persistence gate needs >=5 consecutive runs, AND the SPR-002 E48
candidate is DEAD (PM exact-48 17.5% > 17% kill line; model lesson:
rho=0.65 overstates correlation, market-implied rho ~0.15-0.25 fails
the gate-3 rho-robustness haircut). Stays research.
T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c < 30c trigger, no fire.
T-007: 80-leg screen qualifying pairs include the T1.5 thesis pair:
28FEB01-T1.5 mid 85.5 (sp3) vs 29FEB01-T1.5 mid 67.5 (sp5), gap 18.0c
- NO ADD per 2026-10-12 EXIT standing; live +5 29FEB01-T1.5 @ ~68.6
HOLDS (exit only if gap <10c or pair-avg fair converges). Other
qualifying pairs (T2.0-T4.0 28/29, 29/30 T0.5/T1.0/T3.5/T4.0,
30/31 T2.0) outside the thesis strike - not traded.
T-009: nowcast 0.2535 unchanged. (a) FIRED mechanically on T0.0
(98/99, sp1, mid 98.5 vs fair 85.79, gap 12.71c, rich), T0.1 (89/90,
sp1, mid 89.5 vs fair 70.70, gap 18.80c, rich), T0.2 (62/65, sp3,
mid 63.5 vs fair 50.73, gap 12.77c, rich), T0.4 (6/8, sp2, mid 7.0
vs fair 15.05, gap 8.05c, cheap) - NO ADD per 2026-10-12 EXIT
standing; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 /
-5 T0.3. T0.3 gap 7.58c (<8c, cheap) - no fire. Vinny standing
close-trigger on +5 T0.3 (YES bid >= fair 30.58): bid 22, not met,
HOLDS. T0.5 (mid 1.5 vs fair 5.93, gap 4.43c) and T0.6 (mid 1.5 vs
fair 1.85, gap 0.35c) no fire; T-0.1 ask-only, T0.7-T1.0 bidless -
excluded from calibration. Mids monotone - no inversion.
Invalidation not tripped (nowcast unchanged) - all positions hold.
T-003 PMUS screen: 13/13 pairs ok, edges -2..-7c - no FLAG/NOTE;
read-only, no action.
Live marks: T0.3 +5 @ ~24.0 vs mid 23.0 -> -5c; T0.4 -5 @ ~21.4 vs
YES bid 6 -> +~77c; 29FEB01-T1.5 +5 @ ~68.6 vs mid 67.5 -> ~-5.5c.
Demo book: -2 T0.2 @ -48, -5 T0.3 @ -53 - hold. No live/demo orders,
fills, or cancels placed BY THIS RUN; realized P&L unchanged
(live +75c cumulative after 2026-10-22 T-012 exit; daily-loss kill
not tripped). T-008 CLV skipped (Odds API quota exhausted, resets
Nov 1; measurement only). Step 6b H-011 skipped (16:xx, not 14:xx).
Step 10 skipped - no new LIVE-ARMED theses, no new sprints.
No errors, no new series.
kelly side = "yes" if fair > market else "no" (yes-space; kelly.py
complements internally). No trades this run; Kelly stays paper-only.
"""
import subprocess
import sys

V = sys.executable
NOTE = "watch 2026-10-23 16:12 PT; no trades; Kelly stays paper-only"
CAL = "calibration.py"
KELLY = "kelly.py"

# (thesis, ticker, event, event_date, fair, market, fair_source)
rows = [
    ("T-001", "CONTROLS-2026-D", "Dem control Senate 2026", "2026-11-03",
     0.621, 0.665, "copula rho=0.65"),
    # T-002: exact-leg fairs rho=0.65 (this run's --dist); tails true-sim
    ("T-002", "RSENATESEATS-27-B45", "R seats<=44", "2026-11-03",
     0.122925, 0.085, "copula rho=0.65 true-sim tails seed7"),
    ("T-002", "RSENATESEATS-27-E45", "R seats=45", "2026-11-03",
     0.0761, 0.085, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E46", "R seats=46", "2026-11-03",
     0.1014, 0.085, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E47", "R seats=47", "2026-11-03",
     0.1107, 0.155, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E48", "R seats=48", "2026-11-03",
     0.1086, 0.215, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E49", "R seats=49", "2026-11-03",
     0.1007, 0.105, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E50", "R seats=50", "2026-11-03",
     0.0863, 0.115, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E51", "R seats=51", "2026-11-03",
     0.0736, 0.065, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E52", "R seats=52", "2026-11-03",
     0.0608, 0.055, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E53", "R seats=53", "2026-11-03",
     0.0470, 0.035, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E54", "R seats=54", "2026-11-03",
     0.0361, 0.015, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E55", "R seats=55", "2026-11-03",
     0.0248, 0.015, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-A57", "R seats>=58", "2026-11-03",
     0.024325, 0.015, "copula rho=0.65 true-sim tails seed7"),
    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356",
     "Derrick Henry 18356+ career rush yds", "2029-01-01",
     0.08, 0.115, "comp-based upper bound"),
    # T-009: nowcast 0.2535 (2026-10-21), sigma 0.19; legs w/ mid & spread<=5
    ("T-009", "KXCPI-26OCT-T0.0", "Oct CPI m/m > 0.0%", "2026-11-10",
     0.8579, 0.985, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.1", "Oct CPI m/m > 0.1%", "2026-11-10",
     0.7070, 0.895, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.2", "Oct CPI m/m > 0.2%", "2026-11-10",
     0.5073, 0.635, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.3", "Oct CPI m/m > 0.3%", "2026-11-10",
     0.3058, 0.23, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.4", "Oct CPI m/m > 0.4%", "2026-11-10",
     0.1505, 0.07, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.5", "Oct CPI m/m > 0.5%", "2026-11-10",
     0.0593, 0.015, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.6", "Oct CPI m/m > 0.6%", "2026-11-10",
     0.0185, 0.015, "nowcast 0.2535 2026-10-21"),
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

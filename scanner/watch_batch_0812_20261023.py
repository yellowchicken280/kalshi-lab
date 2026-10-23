#!/usr/bin/env python3
"""Watch 2026-10-23 08:12 PT: calibration upserts + paper-Kelly rows (21 each).

Nowcast 0.2535 unchanged (changed=false; delta 0bp; sigma 0.19).
T-001: model P(Dem control, rho=0.65)=0.620 vs CONTROLS-2026-D 67/68
(sp1, mid 0.675; gap 5.5c < 8c); Polymarket 67.5 (0c vs Kalshi mid
< 5c, no cross-check note); 14/14 competitive on market quotes
(KY, NE priors) - no fire.
T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads 1c, all
<=8c). Exact-leg fairs from this run's senate_model.py --dist
(rho=0.65); tails B45/A57 from TRUE sim totals (n=40000, seed 7,
live probs via assemble_probs; totals are Dem seats so
B45=R<=44 -> D>=56 = 0.114625, A57=R>=58 -> D<=42 = 0.023975). Max
|model-mid| = 9.00c (E48: 0.1135 vs mid 20.5, sp1) - NO 10c screen
this run. T-002 stays research/dead.
T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c < 30c trigger, no fire.
T-007: 80-leg screen, T1.5 pair: 28FEB01-T1.5 mid 85.5 (sp3) vs
29FEB01-T1.5 mid 67.5 (sp5), gap 18.0c - NO ADD per 2026-10-12
EXIT standing; live +5 29FEB01-T1.5 @ ~68.6 HOLDS (exit only if gap
<10c or pair-avg fair converges). Live mark: mid 67.5 -> -1.1c/ct
mid-mark. (Screen flagged other pairs today; thesis only trades T1.5.)
T-009: nowcast 0.2535 unchanged. (a) FIRED mechanically on T0.0
(98/99, sp1, mid 98.5 vs fair 85.79, gap 12.71c, rich), T0.1 (89/92,
sp3, mid 90.5 vs fair 70.70, gap 19.80c, rich), T0.2 (61/62, sp1,
mid 61.5 vs fair 50.73, gap 10.77c, rich), T0.3 (18/19, sp1,
mid 18.5 vs fair 30.58, gap 12.08c, cheap), T0.4 (6/7, sp1, mid 6.5
vs fair 15.05, gap 8.55c, cheap) - NO ADD per 2026-10-12 EXIT
standing; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3.
Vinny standing close-trigger on +5 T0.3 (YES bid >= fair 30.58):
bid 18, not met, HOLDS. Mids monotone - no inversion. Invalidation
not tripped (nowcast unchanged) - all positions hold.
T-003 PMUS screen: 13/13 pairs ok, edges -1..-6c - no FLAG/NOTE;
read-only, no action.
Demo book: -2 T0.2 @ -48, -5 T0.3 @ -53 - hold. No live/demo orders,
fills, or cancels placed BY THIS RUN (T-012 exit was the 2026-10-22
07:52 PT one-off); report gate: nothing fired this run - quiet.
Day realized (live, journal lots): -27c yesterday (T-012 exit);
cumulative +75c. Daily-loss kill (max($10, 10% venue)) not tripped.
T-008 CLV snapshot skipped (Odds API quota exhausted, resets Nov 1;
measurement only). Step 6b H-011 skipped (08:xx, not 14:xx).
Step 10 skipped - no new LIVE-ARMED theses, no new sprints.
No errors, no new series.
kelly side = "yes" if fair > market else "no" (yes-space; kelly.py
complements internally). No trades this run; Kelly stays paper-only.
"""
import subprocess
import sys

V = sys.executable
NOTE = "watch 2026-10-23 08:12 PT; no trades; Kelly stays paper-only"
CAL = "calibration.py"
KELLY = "kelly.py"

# (thesis, ticker, event, event_date, fair, market, fair_source)
rows = [
    ("T-001", "CONTROLS-2026-D", "Dem control Senate 2026", "2026-11-03",
     0.620, 0.675, "copula rho=0.65"),
    # T-002: exact-leg fairs rho=0.65 (this run's --dist); tails true-sim
    ("T-002", "RSENATESEATS-27-B45", "R seats<=44", "2026-11-03",
     0.114625, 0.095, "copula rho=0.65 true-sim tails seed7"),
    ("T-002", "RSENATESEATS-27-E45", "R seats=45", "2026-11-03",
     0.0710, 0.085, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E46", "R seats=46", "2026-11-03",
     0.1039, 0.105, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E47", "R seats=47", "2026-11-03",
     0.1145, 0.135, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E48", "R seats=48", "2026-11-03",
     0.1135, 0.205, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E49", "R seats=49", "2026-11-03",
     0.1025, 0.105, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E50", "R seats=50", "2026-11-03",
     0.0883, 0.115, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E51", "R seats=51", "2026-11-03",
     0.0737, 0.065, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E52", "R seats=52", "2026-11-03",
     0.0608, 0.055, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E53", "R seats=53", "2026-11-03",
     0.0468, 0.035, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E54", "R seats=54", "2026-11-03",
     0.0359, 0.015, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E55", "R seats=55", "2026-11-03",
     0.0242, 0.015, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-A57", "R seats>=58", "2026-11-03",
     0.023975, 0.015, "copula rho=0.65 true-sim tails seed7"),
    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356",
     "Derrick Henry 18356+ career rush yds", "2029-01-01",
     0.08, 0.115, "comp-based upper bound"),
    # T-009: nowcast 0.2535 (2026-10-21), sigma 0.19; legs w/ mid & log-loss-safe fair
    ("T-009", "KXCPI-26OCT-T0.0", "Oct CPI m/m > 0.0%", "2026-11-10",
     0.8579, 0.985, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.1", "Oct CPI m/m > 0.1%", "2026-11-10",
     0.7070, 0.905, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.2", "Oct CPI m/m > 0.2%", "2026-11-10",
     0.5073, 0.615, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.3", "Oct CPI m/m > 0.3%", "2026-11-10",
     0.3058, 0.185, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.4", "Oct CPI m/m > 0.4%", "2026-11-10",
     0.1505, 0.065, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.5", "Oct CPI m/m > 0.5%", "2026-11-10",
     0.0593, 0.015, "nowcast 0.2535 2026-10-21"),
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

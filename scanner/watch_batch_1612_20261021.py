#!/usr/bin/env python3
"""Watch 2026-10-21 16:12 PT: calibration upserts + paper-Kelly rows (23 each).

Reads: results/watch-reads-20261021-2312Z.json + fresh senate_model.py
(full + --dist, rho=0.65) and true-sim tails (n=40000, seed 7, rho=0.65,
live probs, no missing: B45=0.1218, A57=0.0257).

Step 0: nowcast 0.2535 unchanged (changed=false, delta 0bp).
Step 0b: away=false.
Step 6: CLV SKIPPED (Odds API quota exhausted; resets Nov 1).
Step 6b: skipped (16:xx, not 14:xx).
Step 10: T-012 added to LIVE-ARMED by sibling commit 5c4999d (16:45 PT) -
red-team already run + resolved in writing
(sprints/t012-redteam-resolution-2026-10-21.md); no fresh red-team needed.

T-001: model P(Dem control, rho=0.65)=62.5% vs CONTROLS-2026-D 66/67
(sp1, mid 66.5; gap 4.0c < 8c); Polymarket 66.5 (0c vs Kalshi < 5c, no
cross-check note); 35/35 race inputs (no missing), TX p_D=0.675 - no fire.
T-002: 12/15 two-sided with mids (E55/E56/E57 ask-only excluded; spreads
<=2c, all <=8c). E48 TENTH consecutive 10c screen (mid 22.0 sp2 vs fair
0.1121, gap 10.79c) - HOLD: SPR-002 E48 candidate DEAD per tiebreaker
(PM 17.5% >= 17% kill), T-012 re-entry BLOCKED AT VENUE (Kalshi 403),
and all politics legs venue-blocked on Kalshi anyway. No order.
T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c, no trigger (needs >=30c).
T-007: 80-leg screen, ZERO qualifying pairs (4th straight); live +5
29FEB01-T1.5 HOLDS per 2026-10-12 EXIT standing.
T-009: (a) FIRED mechanically on T0.0 (gap 10.21c sp2, rich), T0.3 (gap
11.08c sp1, cheap), T0.4 (gap 10.55c sp1, cheap) - NO ADD per 2026-10-12
EXIT standing; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3.
T0.1 gap 7.3c / T0.2 gap 7.77c - no fire. Mids monotone - no (b) inversion.
Standing close-trigger on +5 T0.3 (YES bid >= fair 30.58): bid 19 - not
met, HOLDS. Invalidation not tripped (nowcast unchanged) - all hold.
T-012: trigger PRINTED (PM exact-48 17/18 mid 17.5% fresh; Kalshi NO ask
79c, YES-bid contra 2013, spread 1c; post-fee edge +1.5c >= +1.5c gate) -
sibling agent attempted 16:45 PT, Kalshi REJECTED 403 ("not currently
allowed in Washington", Elections category). No fill, no position.
Status BLOCKED AT VENUE (commit 5c4999d). No re-attempt this run.
VENUE STRUCTURE: Kalshi economics-only for this account (T-001/T-002/
T-005/T-008/T-012 venue-blocked; only T-007/T-009 trade live on Kalshi);
PMUS is the politics venue (smoke position 1sh @64c unchanged).
T-003 PMUS: 13/13 ok, all edges -2..-6c (books aligned) - no FLAG/NOTE;
read-only, no action.
No live/demo orders, fills, or cancels this run; realized P&L unchanged
(live +$1.02, demo +$4.92 cumulative; kill not tripped). No new series.
No errors. Report gate: CHAT (T-012 trigger fired, venue refused 403).
kelly side = "yes" if fair > market else "no" (yes-space; kelly.py
complements internally). No trades this run; Kelly stays paper-only.
"""
import subprocess, sys

V = sys.executable
NOTE = "watch 2026-10-21 16:12 PT; T-012 venue-403; no trades; Kelly paper-only"
CAL = "calibration.py"
KELLY = "kelly.py"

# (thesis, ticker, event, event_date, fair, market, fair_source)
rows = [
    ("T-001", "CONTROLS-2026-D", "Dem control Senate 2026", "2026-11-03",
     0.625, 0.665, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-B45", "R seats<=44", "2026-11-03",
     0.1218, 0.095, "copula rho=0.65 true-sim tails seed7"),
    ("T-002", "RSENATESEATS-27-E45", "R seats=45", "2026-11-03", 0.0709, 0.085, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E46", "R seats=46", "2026-11-03", 0.1041, 0.105, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E47", "R seats=47", "2026-11-03", 0.1148, 0.125, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E48", "R seats=48", "2026-11-03", 0.1121, 0.220, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E49", "R seats=49", "2026-11-03", 0.1010, 0.105, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E50", "R seats=50", "2026-11-03", 0.0864, 0.110, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E51", "R seats=51", "2026-11-03", 0.0723, 0.065, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E52", "R seats=52", "2026-11-03", 0.0588, 0.055, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E53", "R seats=53", "2026-11-03", 0.0465, 0.030, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E54", "R seats=54", "2026-11-03", 0.0345, 0.025, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-A57", "R seats>=58", "2026-11-03",
     0.0257, 0.015, "copula rho=0.65 true-sim tails seed7"),
    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "Derrick Henry 18356+ career rush yds",
     "2029-01-01", 0.08, 0.115, "comp-based upper bound"),
    ("T-009", "KXCPI-26OCT-T-0.1", "Oct CPI m/m > -0.1%", "2026-11-10", 0.9449, 0.985, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.0", "Oct CPI m/m > 0.0%", "2026-11-10", 0.8579, 0.960, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.1", "Oct CPI m/m > 0.1%", "2026-11-10", 0.7070, 0.780, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.2", "Oct CPI m/m > 0.2%", "2026-11-10", 0.5073, 0.585, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.3", "Oct CPI m/m > 0.3%", "2026-11-10", 0.3058, 0.195, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.4", "Oct CPI m/m > 0.4%", "2026-11-10", 0.1505, 0.045, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.5", "Oct CPI m/m > 0.5%", "2026-11-10", 0.0593, 0.015, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.9", "Oct CPI m/m > 0.9%", "2026-11-10", 0.0001, 0.015, "nowcast 0.2535 2026-10-21"),
    ("T-012", "RSENATESEATS-27-E48", "R seats=48", "2026-11-03",
     0.175, 0.215, "PM-intl exact-48 mid 17.5 2026-10-21"),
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

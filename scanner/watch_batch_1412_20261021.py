#!/usr/bin/env python3
"""Watch 2026-10-21 14:12 PT: calibration upserts + paper-Kelly rows (23 each).

Reads: results/watch-reads-20261021-2113Z.json + fresh senate_model.py
(full + --dist) and true-sim tails (n=40000, seed 7, rho=0.65).

Step 0: nowcast 0.2535 unchanged (changed=false, delta 0bp) - stale-nowcast
no-add rule applies normally. Step 0b: away=false.
Step 10: skipped - no new LIVE-ARMED theses, no new sprints.
Step 6b H-011 done (14:xx): KXBTCD-26OCT2217 spot ~$84749.99, implied 1.43
vs realized 0.96 -> diff +0.46 vol pts; measurement only.
T-008 CLV snapshot SKIPPED (Odds API quota exhausted; resets Nov 1;
verified live via clv_tracker.py snapshot; measurement only).

T-001: model P(Dem control, rho=0.65)=62.0% vs CONTROLS-2026-D 65/66
(sp1, mid 65.5; gap 3.5c < 8c); Polymarket 66.5 (1c vs Kalshi mid < 5c,
no cross-check note); 33/35 race inputs, 14/14 competitive on market
quotes (KY, NE priors; >=10/14 OK) - no fire.
T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads <=2c, all <=8c).
Exact-leg fairs from this run's senate_model.py --dist (rho=0.65, live
probs); tails B45/A57 from TRUE sim totals (n=40000, seed 7, rho=0.65;
B45=0.1202, A57=0.0249 per AGENTS.md). E48 NINTH consecutive 10c screen
hit (mid 22.0 sp2 vs fair 0.1112, gap 10.88c) - HOLD per methodology s6
(entry trigger TBD; no live/demo order). All other legs max gap 2.52c
(B45).
T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c, no trigger (needs bid >=30c);
fair 0.08 vs mid 0.115.
T-007: 80-leg screen, ZERO qualifying pairs (3rd straight); live +5
29FEB01-T1.5 HOLDS per 2026-10-12 EXIT standing: pair gap 41.5c >= 10c
(28 leg 84/88 sp4, 29 leg 19/70 sp51, mids 86.0 vs 44.5). NOTE: 29 leg
spread (51c) exceeds the 25c invalidation line - held per 8-run precedent
(pairs-gap rule is the operative exit; exit now would lock in ~$2.5
realized on a reinterpretation, not a new trigger event); flagged as a
close call here and in the digest.
T-009: (a) FIRED mechanically on T0.0 (gap 10.21c sp2, rich), T0.1 (gap
9.8c sp1, rich), T0.3 (gap 10.58c sp2, cheap), T0.4 (gap 10.55c sp1,
cheap) - NO ADD per 2026-10-12 EXIT standing decision; live +5 T0.3 /
-5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3. T-0.1 (gap 4.01c) / T0.2
(gap 7.77c) / T0.5 (gap 4.43c) < 8c - no fire; T0.9 gap 1.49c; T0.6-T0.8
bidless, T1.0 no mid - excluded from calibration. Mids monotone - no (b)
inversion. Standing close-trigger on +5 T0.3 (YES bid >= fair 30.58):
bid 19 - not met, HOLDS. Invalidation not tripped (nowcast unchanged) -
all positions hold. Live +10 KXNBAGAME-26OCT21MINMIA-MIA is Vinny's
personal trade, not managed.
T-003 PMUS: 13/13 ok, all edges -2..-7c (books aligned) - no FLAG/NOTE;
read-only, no action. (The in-run background screen died; re-ran in
foreground.)
No live/demo orders, fills, or cancels; realized P&L $0 today both books
(live +$1.02, demo +$4.92 cumulative; $10/day kill not tripped). No new
series. No errors. Report gate: silent.
kelly side = "yes" if fair > market else "no" (yes-space; kelly.py
complements internally). No trades this run; Kelly stays paper-only.
"""
import subprocess, sys

V = sys.executable
NOTE = "watch 2026-10-21 14:12 PT; no trades; Kelly stays paper-only"
CAL = "calibration.py"
KELLY = "kelly.py"

# (thesis, ticker, event, event_date, fair, market, fair_source)
rows = [
    ("T-001", "CONTROLS-2026-D", "Dem control Senate 2026", "2026-11-03",
     0.620, 0.655, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-B45", "R seats<=44", "2026-11-03",
     0.1202, 0.095, "copula rho=0.65 true-sim tails seed7"),
    ("T-002", "RSENATESEATS-27-E45", "R seats=45", "2026-11-03", 0.0707, 0.085, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E46", "R seats=46", "2026-11-03", 0.1035, 0.105, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E47", "R seats=47", "2026-11-03", 0.1129, 0.125, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E48", "R seats=48", "2026-11-03", 0.1112, 0.220, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E49", "R seats=49", "2026-11-03", 0.1011, 0.105, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E50", "R seats=50", "2026-11-03", 0.0876, 0.110, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E51", "R seats=51", "2026-11-03", 0.0738, 0.065, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E52", "R seats=52", "2026-11-03", 0.0598, 0.055, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E53", "R seats=53", "2026-11-03", 0.0476, 0.030, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E54", "R seats=54", "2026-11-03", 0.0359, 0.025, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E55", "R seats=55", "2026-11-03", 0.0240, 0.015, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-A57", "R seats>=58", "2026-11-03",
     0.0249, 0.015, "copula rho=0.65 true-sim tails seed7"),
    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "Derrick Henry 18356+ career rush yds",
     "2029-01-01", 0.08, 0.115, "comp-based upper bound"),
    ("T-009", "KXCPI-26OCT-T-0.1", "Oct CPI m/m > -0.1%", "2026-11-10", 0.9449, 0.985, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.0", "Oct CPI m/m > 0.0%", "2026-11-10", 0.8579, 0.960, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.1", "Oct CPI m/m > 0.1%", "2026-11-10", 0.7070, 0.805, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.2", "Oct CPI m/m > 0.2%", "2026-11-10", 0.5073, 0.585, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.3", "Oct CPI m/m > 0.3%", "2026-11-10", 0.3058, 0.200, "nowcast 0.2535 2026-10-21"),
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

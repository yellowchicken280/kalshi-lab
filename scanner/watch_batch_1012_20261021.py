#!/usr/bin/env python3
"""Batch calibration + paper-Kelly rows for the 10:12 PT 2026-10-21 watch run.

Fairs computed fresh this run:
- T-001: senate_model.py live (rho=0.65) -> 61.5% vs CONTROLS-2026-D 65/66
  (sp1, mid 65.5; gap 4.0c < 8c). Polymarket US Senate-control 65.5 vs Kalshi
  65.5 (0c < 5c -> no cross-check note). >=10/14 competitive on quotes.
  No fire.
- T-002: senate_model.py --dist (rho=0.65) printout; TRUE sim tails via raw
  simulate() totals (AGENTS.md lesson 2026-10-14): computed below from
  assemble_probs live quotes (n=40000, seed=7, draw-consistent with bins).
  B45=0.1227, A57=0.0235. Mids from this run's reads (1713Z), spreads 1c
  all <=8c; E56/E57 ask-only -> excluded (13 legs). E48 SEVENTH consecutive
  10c screen hit (mid 21.5 sp1 vs fair 0.1095, gap 10.55c; YES bid 21 but
  yb_sz 0.74 - book essentially empty) -- HOLD per methodology s6 (entry
  trigger TBD; the 10c level is a screen flag, not a live trigger; model
  rho=0.65 could be the error). All other legs max gap 2.65c (E50).
- T-005: comp-based upper bound 0.08 (standing) vs mid 11.5 (7/16, sp9,
  two-sided). No trigger (needs bid >= 30c).
- T-009: nowcast unchanged (step 0, cpi_mom 0.2535, changed=false) ->
  stale-nowcast no-add rule still binds, plus the 2026-10-12 EXIT standing
  decision (NO NEW ENTRIES) binds -> no adds anywhere.
  Trigger (a) FIRED mechanically on T0.0 (95/96, sp1, mid 95.5 vs fair
  85.79, gap 9.71c, rich), T0.1 (81/82, sp1, mid 81.5 vs fair 70.70,
  gap 10.80c, rich), T0.3 (20/21, sp1, mid 20.5 vs fair 30.58, gap
  10.08c, cheap), T0.4 (4/5, sp1, mid 4.5 vs fair 15.05, gap 10.55c,
  cheap) -- NO ADD: EXIT standing; live +5 T0.3 / -5 T0.4 at thesis max
  (2-leg limit), demo -2 T0.2 / -5 T0.3. T-0.1 (gap 4.01c), T0.2
  (gap 7.27c), T0.5 (gap 4.43c), T0.9 (gap 1.49c) < 8c no fire;
  T0.6-T0.8 bidless; T1.0 fair 0.0 -> excluded (log-loss unsafe).
  Vinny's standing close-trigger on +5 T0.3 (executable YES bid >= fair
  33.46 as written): bid is 20 - not met, HOLDS. Mids monotone -- no (b)
  inversion. Invalidation not tripped (nowcast unchanged) - all positions
  hold.
- T-007 pair: 80-leg screen, ZERO qualifying pairs this run (3rd straight
  zero). Live +5 29FEB01-T1.5 @ ~68.6 HOLDS per 2026-10-12 EXIT standing.
- T-003 PMUS screen: 13/13 pairs read OK, all tagged ok (edges -2..-7c,
  books aligned) -- no FLAG/NOTE; read-only.
- T-008 CLV snapshot SKIPPED: Odds API quota still exhausted
  (OUT_OF_USAGE_CREDITS; resets Nov 1) -- measurement only.
- Step 6b H-011: not 14:xx local, skipped per schedule.
- Positions: live +10 KXNBAGAME-26OCT21MINMIA-MIA still shows with no lab
  journal record (Vinny's personal trade per 10-21 00:12 precedent) -- not
  managed by the watch. Lab positions unchanged: live +5 T0.3 / -5 T0.4 /
  +5 29FEB01-T1.5; demo -2 T0.2 @ -48 / -5 T0.3 @ -53.
Quotes: prod top-of-book this run (thesis_watch_reads.py save
results/watch-reads-20261021-1713Z.json).
No trades, no fills, no cancels this run. Realized P&L $0 today on both
books (live +$1.02 / demo +$4.92 cumulative) -- $10/day kill not tripped.
No new LIVE-ARMED theses, no new sprints -> step 10 skip.
"""
import math
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import senate_model

V = str(Path(__file__).resolve().parent / ".." / ".venv" / "bin" / "python")
CAL = "calibration.py"
KELLY = "kelly.py"

NOTE = ("no trade this run; Kelly stays paper-only (2026-10-07 decision); "
        "nowcast unchanged (step 0, 0.2535); T-009 (a) mechanical fires on "
        "T0.0 (rich, gap 9.71c, sp1), T0.1 (rich, gap 10.80c, sp1), T0.3 "
        "(cheap, gap 10.08c, sp1), T0.4 (cheap, gap 10.55c, sp1); NO ADD "
        "per 2026-10-12 EXIT standing - live +5 T0.3 / -5 T0.4 at thesis "
        "max, demo -2 T0.2 / -5 T0.3; close-trigger on +5 T0.3 (bid 20 < "
        "33.46 written) not met, HOLDS; T1.0 excluded (fair 0.0); T-002 "
        "E48 seventh 10c screen (gap 10.55c, sp1; book thin 0.74 @ 21) - "
        "HOLD per methodology s6 (trigger TBD); T-007 0 qualifying pairs "
        "(3rd straight zero), live +5 29FEB01-T1.5 HOLDS; T-003 PMUS 13/13 "
        "ok, no FLAG/NOTE; CLV snapshot skipped (Odds API quota exhausted); "
        "H-011 n/a (10:xx); all positions hold")

# TRUE sim tails (rho=0.65): sum raw simulate() totals, R<=44 / R>=58.
probs, _, _ = senate_model.assemble_probs()
totals = senate_model.simulate(probs, rho=0.65, seed=7)
n = len(totals)
B45 = sum(1 for k in totals if 100 - k <= 44) / n
A57 = sum(1 for k in totals if 100 - k >= 58) / n
print(f"B45 P(R<=44)={B45:.4f}  A57 P(R>=58)={A57:.4f}", file=sys.stderr)

# R-seats fairs (rho=0.65) from this run's --dist printout (exact P(R=k))
R = {45: 0.0684, 46: 0.1027, 47: 0.1120, 48: 0.1095, 49: 0.1004,
     50: 0.0885, 51: 0.0753, 52: 0.0613, 53: 0.0496, 54: 0.0358,
     55: 0.0244}
# batch mids (1713Z), spreads 1c all <=8c; E56/E57 ask-only -> excluded
M = {"B45": 0.095, "E45": 0.085, "E46": 0.105, "E47": 0.125, "E48": 0.215,
     "E49": 0.105, "E50": 0.115, "E51": 0.065, "E52": 0.055, "E53": 0.025,
     "E54": 0.025, "E55": 0.015, "A57": 0.015}

# T-009 fairs from this run's reads (nowcast 0.2535, sigma 0.19)
f09 = {"-0.1": 0.9449, "0.0": 0.8579, "0.1": 0.7070, "0.2": 0.5073,
       "0.3": 0.3058, "0.4": 0.1505, "0.5": 0.0593, "0.9": 0.0001}

# (thesis, ticker, event, event_date, fair, market, fair_source)
rows = [
    ("T-001", "CONTROLS-2026-D", "Dem control Senate 2026", "2026-11-03",
     0.615, 0.655, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-B45", "R seats<=44", "2026-11-03",
     round(B45, 4), 0.095, "copula rho=0.65 true-sim tails seed7"),
    ("T-002", "RSENATESEATS-27-E45", "R seats=45", "2026-11-03",
     0.0684, 0.085, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E46", "R seats=46", "2026-11-03",
     0.1027, 0.105, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E47", "R seats=47", "2026-11-03",
     0.1120, 0.125, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E48", "R seats=48", "2026-11-03",
     0.1095, 0.215, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E49", "R seats=49", "2026-11-03",
     0.1004, 0.105, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E50", "R seats=50", "2026-11-03",
     0.0885, 0.115, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E51", "R seats=51", "2026-11-03",
     0.0753, 0.065, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E52", "R seats=52", "2026-11-03",
     0.0613, 0.055, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E53", "R seats=53", "2026-11-03",
     0.0496, 0.025, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E54", "R seats=54", "2026-11-03",
     0.0358, 0.025, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E55", "R seats=55", "2026-11-03",
     0.0244, 0.015, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-A57", "R seats>=58", "2026-11-03",
     round(A57, 4), 0.015, "copula rho=0.65 true-sim tails seed7"),
    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356",
     "Derrick Henry 18356+ career rush yds", "2029-01-01",
     0.08, 0.115, "comp-based upper bound"),
    ("T-009", "KXCPI-26OCT-T-0.1", "Oct CPI m/m > -0.1%", "2026-11-10",
     f09["-0.1"], 0.985, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.0", "Oct CPI m/m > 0.0%", "2026-11-10",
     f09["0.0"], 0.955, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.1", "Oct CPI m/m > 0.1%", "2026-11-10",
     f09["0.1"], 0.815, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.2", "Oct CPI m/m > 0.2%", "2026-11-10",
     f09["0.2"], 0.580, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.3", "Oct CPI m/m > 0.3%", "2026-11-10",
     f09["0.3"], 0.205, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.4", "Oct CPI m/m > 0.4%", "2026-11-10",
     f09["0.4"], 0.045, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.5", "Oct CPI m/m > 0.5%", "2026-11-10",
     f09["0.5"], 0.015, "nowcast 0.2535 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.9", "Oct CPI m/m > 0.9%", "2026-11-10",
     f09["0.9"], 0.015, "nowcast 0.2535 2026-10-21"),
]


def run(*args):
    r = subprocess.run([V, args[0], *args[1:]], capture_output=True, text=True,
                       cwd=str(Path(__file__).resolve().parent))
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

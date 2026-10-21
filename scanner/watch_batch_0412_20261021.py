#!/usr/bin/env python3
"""Batch calibration + paper-Kelly rows for the 04:12 PT 2026-10-21 watch run.

Fairs computed fresh this run:
- T-001: senate_model.py live (rho=0.65) -> 61.2% vs control mid 65.5
  (CONTROLS-2026-D 65/66, sp1; gap 4.3c < 8c; Polymarket 64.5, 1c off
  Kalshi < 5c -> no cross-check note). 32/35 races on market quotes,
  all 14 competitive OK (>=10/14). No fire.
- T-002: senate_model.py --dist (rho=0.65) printout; TRUE sim tails via raw
  simulate() totals (AGENTS.md lesson 2026-10-14): computed below from
  assemble_probs live quotes (n=40000, seed=7, draw-consistent with bins).
  Mids from this run's reads (1113Z), spreads 1-4c all <=8c; E56/E57
  ask-only -> excluded (13 legs). E48 FOURTH consecutive 10c screen hit
  (mid 22.0 sp4 vs fair 0.1087, gap 11.13c; YES bid 20 -> 9.13c
  executable pre-fee) -- HOLD per methodology s6 (entry trigger TBD; the
  10c level is a screen flag, not a live trigger). Max other gap 2.66c
  (E50: 0.0884 vs 11.5).
- T-005: comp-based upper bound 0.08 (standing) vs mid 11.5 (7/16, sp9,
  two-sided). No trigger (needs bid >= 30c).
- T-009: nowcast UNCHANGED 0.2688 (changed=false; sigma 0.19).
  Trigger (a) FIRED mechanically on T0.1 (82/83, sp1, mid 82.5 vs fair
  73.41, gap 9.09c, rich), T0.3 (18/20, sp2, mid 19.0 vs fair 33.46,
  gap 14.46c, cheap), T0.4 (2/3, sp1, mid 2.5 vs fair 17.01, gap 14.51c,
  cheap) -- NO ADD: 2026-10-12 EXIT standing decision; live 2/2 legs at
  thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53).
  T0.2 spread tightened back (56/61, sp5) -> INCLUDED this run (<=5c).
  Vinny's standing close-trigger on +5 T0.3 (executable YES bid
  >= fair 33.46): bid is 18 - not met, HOLDS. Mids monotone -- no (b)
  inversion. Invalidation not tripped (nowcast unchanged) -- all
  positions hold.
- T-007 pair: 80-leg screen, ZERO qualifying pairs (3rd run); live +5
  29FEB01-T1.5 @ 68.6 HOLDS per 2026-10-12 EXIT standing.
- T-003 PMUS screen: 13/13 pairs read OK, all tagged ok (edges -1..-7c,
  books aligned) -- no FLAG/NOTE.
- T-008 CLV snapshot FAILED: Odds API quota still exhausted
  (OUT_OF_USAGE_CREDITS) -- snapshot skipped, no credit used; measurement
  only. NOT a code error; persists until the free monthly quota resets.
- Step 6b H-011: not 14:xx local, skipped per schedule.
- Positions: live book shows +10 KXNBAGAME-26OCT21MINMIA-MIA not present in
  the lab journal -- no lab record of opening it; treated as Vinny's
  personal trade, not managed by the watch. All lab positions unchanged.
Quotes: prod top-of-book this run (thesis_watch_reads.py save
results/watch-reads-20261021-1113Z.json).
No trades, no fills, no cancels this run. Realized P&L $0 today on both
books -- $10/day kill not tripped. No new LIVE-ARMED theses, no new
sprints -> step 10 skip. Argon review: MINOR, no BLOCKERs.
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import senate_model

V = str(Path(__file__).resolve().parent / ".." / ".venv" / "bin" / "python")
CAL = "calibration.py"
KELLY = "kelly.py"

NOTE = ("no trade this run; Kelly stays paper-only (2026-10-07 decision); "
        "nowcast unchanged 0.2688 -> T-009 (a) mechanical fires on T0.1 "
        "(rich, gap 9.09c, sp1), T0.3 (cheap, gap 14.46c, sp2), T0.4 "
        "(cheap, gap 14.51c, sp1); NO ADD per 2026-10-12 EXIT standing "
        "decision - live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / "
        "-5 T0.3; close-trigger on +5 T0.3 (bid 18 < fair 33.46) not met, "
        "HOLDS; T0.2 spread back to sp5, re-included; T-002 E48 fourth "
        "10c screen (gap 11.13c, sp4) - HOLD per methodology s6 (trigger "
        "TBD); T-007 80-leg screen 0 qualifying pairs, live +5 29FEB01-T1.5 "
        "HOLDS; T-003 PMUS 13/13 ok, no FLAG/NOTE; CLV snapshot skipped "
        "(Odds API quota exhausted); H-011 n/a (04:xx); all positions hold")

# TRUE sim tails (rho=0.65): sum raw simulate() totals, R<=44 / R>=58.
# seat_distribution only bins Dem 40..60; a few % of sims fall outside.
probs, _, _ = senate_model.assemble_probs()
# seed=7: same RNG as senate_model --dist (seat_distribution default),
# so B45/A57 tails are draw-consistent with the R[45..55] bins.
totals = senate_model.simulate(probs, rho=0.65, seed=7)
n = len(totals)
B45 = sum(1 for k in totals if 100 - k <= 44) / n
A57 = sum(1 for k in totals if 100 - k >= 58) / n
print(f"B45 P(R<=44)={B45:.4f}  A57 P(R>=58)={A57:.4f}", file=sys.stderr)

# R-seats fairs (rho=0.65) from this run's --dist printout (exact P(R=k))
R = {45: 0.0678, 46: 0.1017, 47: 0.1110, 48: 0.1087, 49: 0.1003,
     50: 0.0884, 51: 0.0754, 52: 0.0615, 53: 0.0489, 54: 0.0362,
     55: 0.0245}
# batch mids (1113Z), spreads 1-4c all <=8c; E56/E57 ask-only -> excluded
M = {"B45": 0.095, "E45": 0.085, "E46": 0.095, "E47": 0.125, "E48": 0.220,
     "E49": 0.095, "E50": 0.115, "E51": 0.065, "E52": 0.055, "E53": 0.035,
     "E54": 0.025, "E55": 0.015, "A57": 0.015}

# (thesis, ticker, event, event_date, fair, market, fair_source)
rows = [
    ("T-001", "CONTROLS-2026-D", "Dem control Senate 2026", "2026-11-03",
     0.612, 0.655, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-B45", "R seats<=44", "2026-11-03",
     round(B45, 4), 0.095, "copula rho=0.65 true-sim tails seed7"),
    ("T-002", "RSENATESEATS-27-E45", "R seats=45", "2026-11-03",
     0.0678, 0.085, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E46", "R seats=46", "2026-11-03",
     0.1017, 0.095, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E47", "R seats=47", "2026-11-03",
     0.1110, 0.125, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E48", "R seats=48", "2026-11-03",
     0.1087, 0.220, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E49", "R seats=49", "2026-11-03",
     0.1003, 0.095, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E50", "R seats=50", "2026-11-03",
     0.0884, 0.115, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E51", "R seats=51", "2026-11-03",
     0.0754, 0.065, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E52", "R seats=52", "2026-11-03",
     0.0615, 0.055, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E53", "R seats=53", "2026-11-03",
     0.0489, 0.035, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E54", "R seats=54", "2026-11-03",
     0.0362, 0.025, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E55", "R seats=55", "2026-11-03",
     0.0245, 0.015, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-A57", "R seats>=58", "2026-11-03",
     round(A57, 4), 0.015, "copula rho=0.65 true-sim tails seed7"),
    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356",
     "Derrick Henry 18356+ career rush yds", "2029-01-01",
     0.08, 0.115, "comp-based upper bound"),
    ("T-009", "KXCPI-26OCT-T-0.1", "Oct CPI m/m > -0.1%", "2026-11-10",
     0.9533, 0.985, "nowcast 0.2688 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.0", "Oct CPI m/m > 0.0%", "2026-11-10",
     0.8753, 0.945, "nowcast 0.2688 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.1", "Oct CPI m/m > 0.1%", "2026-11-10",
     0.7341, 0.825, "nowcast 0.2688 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.2", "Oct CPI m/m > 0.2%", "2026-11-10",
     0.5394, 0.585, "nowcast 0.2688 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.3", "Oct CPI m/m > 0.3%", "2026-11-10",
     0.3346, 0.190, "nowcast 0.2688 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.4", "Oct CPI m/m > 0.4%", "2026-11-10",
     0.1701, 0.025, "nowcast 0.2688 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.5", "Oct CPI m/m > 0.5%", "2026-11-10",
     0.0694, 0.015, "nowcast 0.2688 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T0.9", "Oct CPI m/m > 0.9%", "2026-11-10",
     0.0002, 0.015, "nowcast 0.2688 2026-10-21"),
    ("T-009", "KXCPI-26OCT-T1.0", "Oct CPI m/m > 1.0%", "2026-11-10",
     0.00002, 0.015,
     "nowcast 0.2688 2026-10-21 (fair clamped 2e-05 per 10-17 precedent)"),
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

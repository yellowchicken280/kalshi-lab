#!/usr/bin/env python3
"""Batch calibration + paper-Kelly rows for the 02:12 PT 2026-10-20 watch run.

Fairs computed fresh this run:
- T-001: senate_model.py live (rho=0.65) -> 60.3% vs control mid 62.5
  (CONTROLS-2026-D 62/63, sp1; gap 2.2c < 8c; Polymarket 64.5, 2c off
  Kalshi < 5c -> no cross-check note). 32/35 races on market quotes
  (KY/NE/SD priors), 14/14 competitive on quotes (>=10/14 OK). No fire.
- T-002: senate_model.py --dist (rho=0.65) printout; TRUE sim tails via raw
  simulate() totals (AGENTS.md lesson 2026-10-14): B45 P(R<=44)=0.1216,
  A57 P(R>=58)=0.0251 (n=40000, seed=7, live probs via assemble_probs).
  Mids from this run's reads, all spreads 1-3c <=8c; E57 ask-only ->
  excluded (14 legs incl E56 two-sided this run). Max |model-mid|
  = 5.68c on E48 (0.1082 vs 16.5) -- no 10c flag. Stays research.
- T-005: comp-based upper bound 0.08 (standing) vs mid 11.5 (7/16, sp9,
  two-sided). No trigger (needs bid >= 30c).
- T-009: nowcast UNCHANGED 0.2688 (changed=false; sigma 0.19).
  Trigger (a) FIRED mechanically on T0.1 (85/86, sp1, mid 85.5 vs fair
  73.41, gap 12.09c, rich), T0.3 (23/24, sp1, mid 23.5 vs fair 33.46,
  gap 9.96c, cheap), T0.4 (3/4, sp1, mid 3.5 vs fair 17.01, gap 13.51c,
  cheap) -- NO ADD: 2026-10-12 EXIT standing decision; live 2/2 legs at
  thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53).
  Vinny 08:41 PT standing close-trigger on +5 T0.3 (executable YES bid
  >= fair 33.46): bid is 23 - not met, HOLDS. Mids monotone -- no (b)
  inversion. Invalidation not tripped (nowcast unchanged) -- all
  positions hold.
- T-007 pair: FIRED (28-T1.5 85.0 sp6 vs 29-T1.5 65.5 sp9, gap 19.5c,
  only qualifying pair in 80-leg screen) -- NO ADD: live +5 29FEB01-T1.5
  @ 68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit
  only if gap <10c).
- T-003 PMUS screen: 13/13 pairs read OK, all tagged ok (edges -1..-7c,
  books aligned) -- no FLAG/NOTE.
- T-008 CLV snapshot FAILED: Odds API quota exhausted (OUT_OF_USAGE_CREDITS)
  -- snapshot skipped, no credit used; measurement only. NOT a code error;
  may persist until the free monthly quota resets.
- Step 6b H-011: not 14:xx local, skipped per schedule.
Quotes: prod top-of-book this run (thesis_watch_reads.py save
results/watch-reads-20261020-0913Z.json).
No trades this run. No new LIVE-ARMED theses, no new sprints -> step 10 skip.
"""
import subprocess
import sys
from pathlib import Path

V = str(Path(__file__).resolve().parent / ".." / ".venv" / "bin" / "python")
CAL = "calibration.py"
KELLY = "kelly.py"

NOTE = ("no trade this run; Kelly stays paper-only (2026-10-07 decision); "
        "nowcast unchanged 0.2688 -> T-009 (a) mechanical fires on T0.1 "
        "(rich, gap 12.09c, sp1), T0.3 (cheap, gap 9.96c, sp1), T0.4 "
        "(cheap, gap 13.51c, sp1); NO ADD per 2026-10-12 EXIT standing "
        "decision - live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / "
        "-5 T0.3; close-trigger on +5 T0.3 (bid 23 < fair 33.46) not met, "
        "HOLDS; T-007 pair FIRED (gap 19.5c), live +5 29FEB01-T1.5 @ 68.6 "
        "HOLDS; T-003 PMUS 13/13 ok, no FLAG/NOTE; CLV snapshot skipped "
        "(Odds API quota exhausted); H-011 n/a (02:xx); all positions hold")

# (thesis, ticker, event, event_date, fair, market, fair_source)
rows = [
    ("T-001", "CONTROLS-2026-D", "Dem control Senate 2026", "2026-11-03",
     0.603, 0.625, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-B45", "R seats<=44", "2026-11-03",
     0.1216, 0.100, "copula rho=0.65 true-sim tails seed7"),
    ("T-002", "RSENATESEATS-27-E45", "R seats=45", "2026-11-03", 0.0673, 0.075, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E46", "R seats=46", "2026-11-03", 0.0991, 0.095, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E47", "R seats=47", "2026-11-03", 0.1065, 0.125, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E48", "R seats=48", "2026-11-03", 0.1082, 0.165, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E49", "R seats=49", "2026-11-03", 0.1003, 0.095, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E50", "R seats=50", "2026-11-03", 0.0886, 0.125, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E51", "R seats=51", "2026-11-03", 0.0779, 0.085, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E52", "R seats=52", "2026-11-03", 0.0637, 0.075, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E53", "R seats=53", "2026-11-03", 0.0508, 0.045, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E54", "R seats=54", "2026-11-03", 0.0377, 0.025, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E55", "R seats=55", "2026-11-03", 0.0258, 0.015, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E56", "R seats=56", "2026-11-03", 0.0169, 0.015, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-A57", "R seats>=58", "2026-11-03",
     0.0251, 0.025, "copula rho=0.65 true-sim tails seed7"),
    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "Derrick Henry 18356+ career rush yds",
     "2029-01-01", 0.08, 0.115, "comp-based upper bound"),
    ("T-009", "KXCPI-26OCT-T-0.1", "Oct CPI m/m > -0.1%", "2026-11-10", 0.9533, 0.985, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.0", "Oct CPI m/m > 0.0%", "2026-11-10", 0.8753, 0.940, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.1", "Oct CPI m/m > 0.1%", "2026-11-10", 0.7341, 0.855, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.2", "Oct CPI m/m > 0.2%", "2026-11-10", 0.5394, 0.605, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.3", "Oct CPI m/m > 0.3%", "2026-11-10", 0.3346, 0.235, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.4", "Oct CPI m/m > 0.4%", "2026-11-10", 0.1701, 0.035, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.5", "Oct CPI m/m > 0.5%", "2026-11-10", 0.0694, 0.015, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T1.0", "Oct CPI m/m > 1.0%", "2026-11-10", 0.00002, 0.015, "nowcast 0.2688 2026-10-20 (fair clamped 2e-05 per 10-17 precedent)"),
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

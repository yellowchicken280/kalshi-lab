#!/usr/bin/env python3
"""Batch calibration + paper-Kelly rows for the 16:12 PT 2026-10-22 watch run.

Fairs computed fresh this run:
- T-001: senate_model.py live (rho=0.65) -> 63.0% vs CONTROLS-2026-D 68/69
  (sp1, mid 68.5; gap 5.5c < 8c). PMUS Senate-control 68.5 (0c vs Kalshi
  mid < 5c -> no cross-check note). No fire.
- T-002: senate_model.py --dist (rho=0.65) printout this run; TRUE sim tails
  via raw simulate() totals (AGENTS.md lesson 2026-10-14), seed 7,
  draw-consistent with earlier runs. Mids from this run's reads (2313Z):
  B45/E45-E54/A57 all two-sided, spreads all sp1 (<=8c); E55-E57 ask-only
  -> excluded (13 legs). E48: fair 0.1154 vs mid 20.5 -> gap 8.96c < 10c ->
  NO 10c screen this run. T-002 stays research (entry trigger TBD, dead
  per post-T-012 skeptic audit). All other legs max gap ~2.8c (E50).
- T-005: comp-based upper bound 0.08 (standing) vs mid 11.0 (7/15, sp8,
  two-sided). No trigger (needs bid >= 30c).
- T-009: nowcast unchanged (step 0, cpi_mom 0.2535, changed=false) ->
  stale-nowcast no-add rule still binds, plus the 2026-10-12 EXIT standing
  (NO NEW ENTRIES) binds -> no adds anywhere. Trigger (a) FIRED
  mechanically on T0.0 (97/98, sp1, mid 97.5 vs fair 85.79, gap 11.71c,
  rich), T0.1 (90/91, sp1, mid 90.5 vs fair 70.70, gap 19.80c, rich),
  T0.2 (58/60, sp2, mid 59.0 vs fair 50.73, gap 8.27c, rich) -- NO ADD:
  EXIT standing; live +5 T0.3 / -5 T0.4 at thesis max (2-leg limit),
  demo -2 T0.2 / -5 T0.3. T0.3 (gap 2.08c), T0.4 (gap 3.55c),
  T0.5 (gap 4.43c), T0.9 (gap 1.49c) < 8c no fire; T-0.1 bid-only,
  T0.6-T0.8 bidless, T1.0 fair 0.0 -> excluded from calibration.
  Vinny's standing close-trigger on +5 T0.3 (executable YES bid >= fair
  30.58): YES bid 28 - not met, HOLDS. Mids monotone -- no (b) inversion.
  Invalidation not tripped (nowcast unchanged) - all positions hold.
- T-007: 80-leg screen, 11 qualifying pairs this run (gaps 10.5-20.5c,
  both spreads <=13c) -- still NO ADD per 2026-10-12 EXIT standing.
  Live +5 29FEB01-T1.5 @ ~68.6 HOLDS (leg mid 67.5 sp5, invalidation not
  tripped). Live mark: mid 67.5 -> ~-1.1c/ct mid-mark.
- T-003 PMUS screen: 13/13 pairs read OK, all tagged ok (edges -7..-2c,
  books aligned) -- no FLAG/NOTE; read-only.
- T-008 CLV snapshot SKIPPED: Odds API quota still exhausted
  (OUT_OF_USAGE_CREDITS; resets Nov 1) -- measurement only.
- Step 6b H-011 skipped (16:xx, not 14:xx).
- T-012: FLAT -- exited 2026-10-22 07:52 PT (-27c realized, already
  reported by the 08:12 run).
- Positions: live +5 T0.3 / -5 T0.4 / +5 29FEB01-T1.5 (verified via
  live_trade.py positions this run); demo -2 T0.2 @ -48 / -5 T0.3 @ -53.
  Day realized (live, journal lots): -27c (the T-012 exit, already
  reported); cumulative live +$0.75. Daily-loss kill
  (max($10, 10% venue)) not tripped.
Quotes: prod top-of-book this run (thesis_watch_reads.py save
results/watch-reads-20261022-2313Z.json).
No trades, fills, or cancels placed by this run. Step 10: no new
LIVE-ARMED theses, no new sprint plans -> skipped. SPR-003 red-team stays
deferred (needs a T-NNN thesis graduation, per the 14:12 run).
Report gate: silent.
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
        "nowcast unchanged (step 0, 0.2535); T-009 (a) fires mechanically on "
        "T0.0 (rich, gap 11.71c, sp1), T0.1 (rich, gap 19.80c, sp1), T0.2 "
        "(rich, gap 8.27c, sp2) -- NO ADD per 2026-10-12 EXIT standing; "
        "live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3; "
        "close-trigger on +5 T0.3 (bid 28 < 30.58) not met, HOLDS; "
        "T-0.1 bid-only, T0.6-T0.8 bidless, T1.0 fair 0.0 excluded; "
        "T-002 E48 gap 8.96c (no 10c screen); T-007 11 qualifying pairs, "
        "NO ADD per EXIT standing, live +5 29FEB01-T1.5 HOLDS; "
        "T-003 PMUS 13/13 ok, no FLAG/NOTE; T-005 7/15 no fire; "
        "T-012 flat (-27c realized, already reported); "
        "day realized -27c (live), kill not tripped; CLV skipped (Odds "
        "quota exhausted); H-011 skipped (16:xx); SPR-003 red-team deferred; "
        "all positions hold")

# TRUE sim tails (rho=0.65): sum raw simulate() totals, R<=44 / R>=58.
probs, _, _ = senate_model.assemble_probs()
totals = senate_model.simulate(probs, rho=0.65, seed=7)
n = len(totals)
B45 = sum(1 for k in totals if 100 - k <= 44) / n
A57 = sum(1 for k in totals if 100 - k >= 58) / n
print(f"B45 P(R<=44)={B45:.4f}  A57 P(R>=58)={A57:.4f}", file=sys.stderr)

# R-seats fairs (rho=0.65) from this run's --dist printout (exact P(R=k))
R = {45: 0.0732, 46: 0.1065, 47: 0.1186, 48: 0.1154, 49: 0.1024,
     50: 0.0870, 51: 0.0716, 52: 0.0594, 53: 0.0452, 54: 0.0340}
# batch mids (2313Z), all sp1 <=8c; E55-E57 ask-only -> excluded
M = {"B45": 0.095, "E45": 0.085, "E46": 0.095, "E47": 0.135, "E48": 0.205,
     "E49": 0.095, "E50": 0.105, "E51": 0.055, "E52": 0.055, "E53": 0.025,
     "E54": 0.015, "A57": 0.015}

# T-009 fairs from this run's reads (nowcast 0.2535, sigma 0.19)
f09 = {"0.0": 0.8579, "0.1": 0.7070, "0.2": 0.5073, "0.3": 0.3058,
       "0.4": 0.1505, "0.5": 0.0593, "0.9": 0.0001}
m09 = {"0.0": 0.975, "0.1": 0.905, "0.2": 0.590, "0.3": 0.285,
       "0.4": 0.115, "0.5": 0.015, "0.9": 0.015}

# (thesis, ticker, event, event_date, fair, market, fair_source)
rows = [
    ("T-001", "CONTROLS-2026-D", "Dem control Senate 2026", "2026-11-03",
     0.630, 0.685, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-B45", "R seats<=44", "2026-11-03",
     round(B45, 4), 0.095, "copula rho=0.65 true-sim tails seed7"),
    ("T-002", "RSENATESEATS-27-E45", "R seats=45", "2026-11-03",
     0.0732, 0.085, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E46", "R seats=46", "2026-11-03",
     0.1065, 0.095, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E47", "R seats=47", "2026-11-03",
     0.1186, 0.135, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E48", "R seats=48", "2026-11-03",
     0.1154, 0.205, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E49", "R seats=49", "2026-11-03",
     0.1024, 0.095, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E50", "R seats=50", "2026-11-03",
     0.0870, 0.105, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E51", "R seats=51", "2026-11-03",
     0.0716, 0.055, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E52", "R seats=52", "2026-11-03",
     0.0594, 0.055, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E53", "R seats=53", "2026-11-03",
     0.0452, 0.025, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E54", "R seats=54", "2026-11-03",
     0.0340, 0.015, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-A57", "R seats>=58", "2026-11-03",
     round(A57, 4), 0.015, "copula rho=0.65 true-sim tails seed7"),
    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "Henry 18,356 rush yds",
     "2031-01-01", 0.08, 0.110, "comp-based upper bound"),
]
for k, m in f09.items():
    rows.append(("T-009", f"KXCPI-26OCT-T{k}", f"Oct CPI m/m >= {k}+0.05",
                "2026-11-13", m, m09[k], "nowcast 0.2535 sigma0.19"))

done_c, done_k = 0, 0
for thesis, ticker, event, ed, fair, market, src in rows:
    r = subprocess.run([V, CAL, "record", "--thesis", thesis,
                        "--ticker", ticker, "--event", event,
                        "--event-date", ed, "--fair", str(fair),
                        "--market", str(market), "--fair-source", src],
                       capture_output=True, text=True)
    if r.returncode == 0:
        done_c += 1
    else:
        print("CAL ERR", ticker, r.stderr[-200:], file=sys.stderr)

# Kelly rows: no trade this run -> actual-contracts 0, actual-notional 0.
kelly_rows = [
    ("T-001", "CONTROLS-2026-D", "no", 1 - 0.630, 1 - 0.685),  # fade rich mid
]
for k, m in M.items():
    t = f"RSENATESEATS-27-{k}"
    f = round(B45, 4) if k == "B45" else (round(A57, 4) if k == "A57" else R[int(k[1:])])
    side = "yes" if f > m else "no"
    pfair = f if side == "yes" else 1 - f
    pmark = m if side == "yes" else 1 - m
    kelly_rows.append(("T-002", t, side, round(pfair, 4), pmark))
kelly_rows.append(("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "no",
                   1 - 0.08, 1 - 0.110))
for k, m in f09.items():
    t = f"KXCPI-26OCT-T{k}"
    f, mk = m, m09[k]
    side = "yes" if f > mk else "no"
    pfair = f if side == "yes" else 1 - f
    pmark = mk if side == "yes" else 1 - mk
    kelly_rows.append(("T-009", t, side, round(pfair, 4), pmark))

for thesis, ticker, side, fair, market in kelly_rows:
    r = subprocess.run([V, KELLY, "log", "--thesis", thesis, "--ticker", ticker,
                        "--side", side, "--fair", str(fair),
                        "--market", str(market), "--actual-contracts", "0",
                        "--actual-notional-cents", "0", "--note", NOTE],
                       capture_output=True, text=True)
    if r.returncode == 0:
        done_k += 1
    else:
        print("KELLY ERR", ticker, r.stderr[-200:], file=sys.stderr)

print(f"calibration rows: {done_c}/{len(rows)}; kelly rows: {done_k}/{len(kelly_rows)}")

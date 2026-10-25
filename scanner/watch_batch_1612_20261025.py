#!/usr/bin/env python3
"""Batch calibration + paper-Kelly rows for the 16:12 PT 2026-10-25 watch run.

Fairs computed fresh this run:
- T-001: senate_model.py live (rho=0.65) -> 60.9% vs CONTROLS-2026-D 62/63
  (sp1, mid 62.5; gap 1.6c < 8c). Polymarket Senate-2026 Dem 65.5 (3.0c vs
  Kalshi mid < 5c -> no cross-check note). 34/35 on market quotes (KY
  prior), all 14 competitive on quotes -> no fire.
- T-002: senate_model.py --dist (rho=0.65) printout this run; TRUE sim tails
  via raw simulate() totals, seed 7. Mids from this run's reads (2316Z):
  B45/E45-E55/A57 all two-sided, spreads sp1 (<=8c); E44 empty, E56/E57
  ask-only -> excluded (13 calibration legs). E48: fair 0.1050 vs mid
  19.5 -> gap 9.00c -> NO 10c flag; SPR-002 E48 candidate stays DEAD
  per the 2026-10-21 tiebreaker -> no entry regardless.
- T-005: comp-based upper bound 0.08 (standing) vs mid 11.5 (7/16, sp9,
  two-sided). No trigger (needs bid >= 30c).
- T-009: nowcast unchanged (step 0, cpi_mom 0.2535, changed=false) ->
  2026-10-12 EXIT standing (NO NEW ENTRIES) binds -> no adds anywhere.
  Trigger (a) FIRED mechanically on T0.0 (98/99, sp1, mid 98.5 vs fair
  85.79, gap 12.71c, rich), T0.1 (89/90, sp1, mid 89.5 vs fair 70.70, gap
  18.80c, rich), T0.2 (62/66, sp4, mid 64.0 vs fair 50.73, gap 13.27c,
  rich), T0.3 (22/23, sp1, mid 22.5 vs fair 30.58, gap 8.08c, cheap),
  T0.4 (5/6, sp1, mid 5.5 vs fair 15.05, gap 9.55c, cheap; NEW fire vs
  12:12 no-fire 7.55c and 14:12 sp11 exclusion) -- NO ADD: EXIT
  standing; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5
  T0.3. T-0.1/T0.5/T0.6 <8c no fire, calibration-included; T0.7-T1.0
  bidless -> excluded. Vinny's standing close-trigger on +5 T0.3
  (executable YES bid >= fair 30.58): YES bid 22 - not met, HOLDS.
  Mids monotone -- no (b) inversion. Invalidation not tripped
  (nowcast unchanged) - all positions hold.
- T-007: 80-leg screen, 11 qualifying pairs this run (gaps 10.5-20.5c)
  -- still NO ADD per 2026-10-12 EXIT standing. Primary pair 28-T1.5
  85.5 sp3 vs 29-T1.5 68.0 sp4, gap 17.5c. Live +5 29FEB01-T1.5 @ ~68.6
  HOLDS (leg mid 68.0, invalidation not tripped).
- T-003 PMUS screen: 13/13 pairs read OK, all tagged ok (edges -8..-1c,
  books aligned) -- no FLAG/NOTE; read-only.
- T-008 CLV snapshot SKIPPED: Odds API quota still exhausted
  (OUT_OF_USAGE_CREDITS, verified live this run; resets Nov 1) --
  measurement only. Weekend slate not settled -> no settle/report.
- Step 6b H-011 skipped (16:xx, not 14:xx).
- T-012: FLAT -- exited 2026-10-22 07:52 PT.
- Positions: live +5 T0.3 / -5 T0.4 / +5 29FEB01-T1.5 (verified via
  live_trade.py positions this run); demo -2 T0.2 / -5 T0.3.
  No new fills; day realized (live, journal lots): $0 today.
  Daily-loss kill (max($10, 10% venue)) not tripped.
Quotes: prod top-of-book this run (thesis_watch_reads.py save
results/watch-reads-20261025-2316Z.json).
No trades, fills, or cancels placed by this run. Step 10: no new
LIVE-ARMED theses (T-013 still DRAFT), no new sprints -> skipped.
Report gate: silent.
BOOKKEEPING NOTE: the 10:12 and 14:12 PT runs' theses.md log lines are
missing (their live-journal notes exist at 17:17Z and 21:18Z); only the
12:12 line sits uncommitted in the working tree. This run's line is
appended below it; the 10:12/14:12 lines are NOT reconstructed here.
Kelly rows use the documented P(YES)/YES-price convention (kelly.py
converts by side internally) -- the same convention as the 10:12/12:12
batches; pre-10:12 no-side rows stored complements (see the 08:12 and
14:12 run notes; November flat-vs-Kelly analysis must flip those rows
first, plus the 06:12 batch's rows).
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
        "T0.0 (rich, gap 12.71c, sp1), T0.1 (rich, gap 18.80c, sp1), T0.2 "
        "(rich, gap 13.27c, sp4), T0.3 (cheap, gap 8.08c, sp1), T0.4 (cheap, "
        "gap 9.55c, sp1, NEW fire) -- NO ADD per 2026-10-12 EXIT standing; "
        "live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3; "
        "close-trigger on +5 T0.3 (bid 22 < 30.58) not met, HOLDS; "
        "T-0.1/T0.5/T0.6 calibration-included; T0.7-T1.0 bidless excluded; "
        "T-002 E48 gap 9.00c (no 10c flag, SPR-002 dead); T-007 11 "
        "qualifying pairs, NO ADD per EXIT standing, live +5 29FEB01-T1.5 "
        "HOLDS; T-003 PMUS 13/13 ok, no FLAG/NOTE; T-005 7/16 no fire; "
        "T-012 flat; day realized $0 (live), kill not tripped; CLV skipped "
        "(Odds quota exhausted, verified live); H-011 skipped (16:xx, not "
        "14:xx); all positions hold")

probs, _, _ = senate_model.assemble_probs()
totals = senate_model.simulate(probs, rho=0.65, seed=7)
n = len(totals)
B45 = sum(1 for k in totals if 100 - k <= 44) / n
A57 = sum(1 for k in totals if 100 - k >= 58) / n
print(f"B45 P(R<=44)={B45:.4f}  A57 P(R>=58)={A57:.4f}", file=sys.stderr)

# R-seats fairs (rho=0.65) from this run's --dist printout (exact P(R=k))
R = {45: 0.0733, 46: 0.0973, 47: 0.1077, 48: 0.1050, 49: 0.0992,
     50: 0.0861, 51: 0.0748, 52: 0.0622, 53: 0.0494, 54: 0.0377,
     55: 0.0263}
# batch mids (2316Z), all sp1 <=8c; E44 empty, E56/E57 ask-only -> excluded
M = {"B45": 0.075, "E45": 0.075, "E46": 0.095, "E47": 0.135, "E48": 0.195,
     "E49": 0.105, "E50": 0.115, "E51": 0.075, "E52": 0.055, "E53": 0.045,
     "E54": 0.015, "E55": 0.015, "A57": 0.015}

# T-009 fairs from this run's reads (nowcast 0.2535, sigma 0.19);
# all sp<=5 this run; T0.7-T1.0 bidless -> excluded
f09 = {"-0.1": 0.9449, "0.0": 0.8579, "0.1": 0.7070, "0.2": 0.5073,
       "0.3": 0.3058, "0.4": 0.1505, "0.5": 0.0593, "0.6": 0.0185}
m09 = {"-0.1": 0.985, "0.0": 0.985, "0.1": 0.895, "0.2": 0.640,
       "0.3": 0.225, "0.4": 0.055, "0.5": 0.015, "0.6": 0.015}

rows = [
    ("T-001", "CONTROLS-2026-D", "Dem control Senate 2026", "2026-11-03",
     0.609, 0.625, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-B45", "R seats<=44", "2026-11-03",
     round(B45, 4), 0.075, "copula rho=0.65 true-sim tails seed7"),
    ("T-002", "RSENATESEATS-27-E45", "R seats=45", "2026-11-03",
     0.0733, 0.075, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E46", "R seats=46", "2026-11-03",
     0.0973, 0.095, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E47", "R seats=47", "2026-11-03",
     0.1077, 0.135, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E48", "R seats=48", "2026-11-03",
     0.1050, 0.195, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E49", "R seats=49", "2026-11-03",
     0.0992, 0.105, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E50", "R seats=50", "2026-11-03",
     0.0861, 0.115, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E51", "R seats=51", "2026-11-03",
     0.0748, 0.075, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E52", "R seats=52", "2026-11-03",
     0.0622, 0.055, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E53", "R seats=53", "2026-11-03",
     0.0494, 0.045, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E54", "R seats=54", "2026-11-03",
     0.0377, 0.015, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E55", "R seats=55", "2026-11-03",
     0.0263, 0.015, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-A57", "R seats>=58", "2026-11-03",
     round(A57, 4), 0.015, "copula rho=0.65 true-sim tails seed7"),
    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "Henry 18,356 rush yds",
     "2031-01-01", 0.08, 0.115, "comp-based upper bound"),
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

kelly_rows = [
    # P(YES)/YES-price convention: kelly.py converts by side internally.
    ("T-001", "CONTROLS-2026-D", "no", 0.609, 0.625),
]
for k, m in M.items():
    t = f"RSENATESEATS-27-{k}"
    f = round(B45, 4) if k == "B45" else (round(A57, 4) if k == "A57" else R[int(k[1:])])
    side = "yes" if f > m else "no"
    kelly_rows.append(("T-002", t, side, f, m))
kelly_rows.append(("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "no",
                   0.08, 0.115))
for k, m in f09.items():
    t = f"KXCPI-26OCT-T{k}"
    f, mk = m, m09[k]
    side = "yes" if f > mk else "no"
    kelly_rows.append(("T-009", t, side, f, mk))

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

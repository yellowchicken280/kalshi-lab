#!/usr/bin/env python3
"""Batch calibration + paper-Kelly rows for the 22:12 PT 2026-10-23 watch run.

Fairs computed fresh this run:
- T-001: senate_model.py live (rho=0.65) -> 61.7% vs CONTROLS-2026-D 66/67
  (sp1, mid 66.5; gap 4.8c < 8c). Polymarket Senate-2026 Dem 67.5 (1.0c vs
  Kalshi mid < 5c -> no cross-check note). 34/35 on market quotes (one
  prior), all 14 competitive on quotes -> no fire.
- T-002: senate_model.py --dist (rho=0.65) printout this run; TRUE sim tails
  via raw simulate() totals (AGENTS.md lesson 2026-10-14), seed 7.
  Mids from this run's reads (0513Z): B45/E45-E55/A57 all two-sided, sp1,
  all <=8c -> 13 calibration legs; E56/E57 ask-only -> excluded. E48:
  fair 0.1079 vs mid 21.5 -> gap 10.71c >= 10c -> MECHANICAL FLAG,
  persistence streak 5/5 (14:12 10.05c, 16:12 10.64c, 18:12 10.59c,
  20:12 10.66c, 22:12 10.71c) -> gate 2 NOW MET mechanically. NO ENTRY:
  gate 3 stays failed per the 2026-10-21 tiebreaker (PM exact-48 anchor
  re-verified this run: bid 17/ask 19 mid 18.0%, still above the 17% kill
  line; NO @ 79c carries only ~+2.3c post-fee at that fair, below the 4c
  gate). E48 candidate stays DEAD; trigger remains for future legs/dates.
- T-005: comp-based upper bound 0.08 (standing) vs mid 11.5 (7/16, sp9,
  two-sided). No trigger (needs bid >= 30c).
- T-009: nowcast unchanged (step 0, cpi_mom 0.2535, changed=false) ->
  stale-nowcast no-add rule still binds, plus the 2026-10-12 EXIT standing
  (NO NEW ENTRIES) binds -> no adds anywhere. Trigger (a) FIRED
  mechanically on T0.0 (98/99, sp1, mid 98.5 vs fair 85.79, gap 12.71c,
  rich), T0.1 (89/90, sp1, mid 89.5 vs fair 70.70, gap 18.80c, rich),
  T0.2 (64/65, sp1, mid 64.5 vs fair 50.73, gap 13.77c, rich), T0.3
  (22/23, sp1, mid 22.5 vs fair 30.58, gap 8.08c, cheap), T0.4 (6/7, sp1,
  mid 6.5 vs fair 15.05, gap 8.55c, cheap) -- NO ADD: EXIT standing;
  live +5 T0.3 / -5 T0.4 at thesis max (2-leg limit), demo -2 T0.2 /
  -5 T0.3. T-0.1 one-sided this run (ya=null -> calibration-excluded),
  T0.5 (gap 4.43c, sp1), T0.6 (gap 0.35c, sp1) < 8c no fire;
  T0.7-T1.0 bidless -> excluded. Vinny's standing close-trigger on +5 T0.3
  (executable YES bid >= fair 30.58): YES bid 22 - not met, HOLDS. Mids
  monotone -- no (b) inversion. Invalidation not tripped (nowcast
  unchanged) - all positions hold.
- T-007: 80-leg screen, 11 qualifying pairs this run (gaps 10.5-20.0c) --
  still NO ADD per 2026-10-12 EXIT standing. Primary pair 28-T1.5 85.5
  sp3 vs 29-T1.5 67.5 sp5, gap 18.0c. Live +5 29FEB01-T1.5 @ ~68.6 HOLDS
  (leg mid 67.5, invalidation not tripped).
- T-003 PMUS screen: 13/13 pairs read OK, all tagged ok (edges -7..-1c,
  books aligned) -- no FLAG/NOTE; read-only.
- T-008 CLV snapshot self-skipped: Odds API quota exhausted
  (OUT_OF_USAGE_CREDITS; resets Nov 1) -- measurement only.
- Step 6b H-011 skipped (22:xx, not 14:xx).
- T-012: FLAT -- exited 2026-10-22 07:52 PT (-27c realized, already
  reported by the 08:12 run).
- Positions: live +5 T0.3 / -5 T0.4 / +5 29FEB01-T1.5 (verified via
  live_trade.py positions this run); demo -2 T0.2 / -5 T0.3.
  Day realized (live, journal lots): $0 today; cumulative live +$0.75.
  Daily-loss kill (max($10, 10% venue)) not tripped.
Quotes: prod top-of-book this run (thesis_watch_reads.py save
results/watch-reads-20261024-0513Z.json).
No trades, fills, or cancels placed by this run. Step 10: no new
LIVE-ARMED theses (T-013 still DRAFT), no new sprint plans -> skipped.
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
        "T0.0 (rich, gap 12.71c, sp1), T0.1 (rich, gap 18.80c, sp1), T0.2 "
        "(rich, gap 13.77c, sp1), T0.3 (cheap, gap 8.08c, sp1), T0.4 "
        "(cheap, gap 8.55c, sp1) -- NO ADD per 2026-10-12 EXIT standing; "
        "live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3; "
        "close-trigger on +5 T0.3 (bid 22 < 30.58) not met, HOLDS; "
        "T-0.1 one-sided (ya=null) calibration-excluded; T0.5/T0.6 "
        "spread-valid, calibration-included; T0.7-T1.0 bidless excluded; "
        "T-002 E48 gap 10.71c (mechanical flag, streak 5/5, gate 2 met; "
        "NO ENTRY - gate 3 dead per 2026-10-21 tiebreaker, PM exact-48 "
        "anchor re-verified 17/19 mid 18.0% above 17% kill line); "
        "T-007 11 qualifying pairs, NO ADD per EXIT standing, live "
        "+5 29FEB01-T1.5 HOLDS; T-003 PMUS 13/13 ok, no FLAG/NOTE; "
        "T-005 7/16 no fire; T-012 flat (-27c realized, already reported); "
        "day realized $0 (live), kill not tripped; CLV skipped "
        "(Odds quota exhausted); H-011 skipped (22:xx); all positions hold")

# TRUE sim tails (rho=0.65): sum raw simulate() totals, R<=44 / R>=58.
probs, _, _ = senate_model.assemble_probs()
totals = senate_model.simulate(probs, rho=0.65, seed=7)
n = len(totals)
B45 = sum(1 for k in totals if 100 - k <= 44) / n
A57 = sum(1 for k in totals if 100 - k >= 58) / n
print(f"B45 P(R<=44)={B45:.4f}  A57 P(R>=58)={A57:.4f}", file=sys.stderr)

# R-seats fairs (rho=0.65) from this run's --dist printout (exact P(R=k))
R = {45: 0.0743, 46: 0.0989, 47: 0.1097, 48: 0.1079, 49: 0.1003,
     50: 0.0873, 51: 0.0745, 52: 0.0619, 53: 0.0474, 54: 0.0369,
     55: 0.0248}
# batch mids (0513Z), all two-sided sp1 <=8c; E56/E57 ask-only -> excluded
M = {"B45": 0.075, "E45": 0.085, "E46": 0.095, "E47": 0.135, "E48": 0.215,
     "E49": 0.105, "E50": 0.115, "E51": 0.065, "E52": 0.055, "E53": 0.035,
     "E54": 0.025, "E55": 0.015, "A57": 0.015}

# T-009 fairs from this run's reads (nowcast 0.2535, sigma 0.19);
# T-0.1 one-sided this run (ya=null) -> calibration-excluded.
f09 = {"0.0": 0.8579, "0.1": 0.7070, "0.2": 0.5073, "0.3": 0.3058,
       "0.4": 0.1505, "0.5": 0.0593, "0.6": 0.0185}
m09 = {"0.0": 0.985, "0.1": 0.895, "0.2": 0.645, "0.3": 0.225,
       "0.4": 0.065, "0.5": 0.015, "0.6": 0.015}

# (thesis, ticker, event, event_date, fair, market, fair_source)
rows = [
    ("T-001", "CONTROLS-2026-D", "Dem control Senate 2026", "2026-11-03",
     0.617, 0.665, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-B45", "R seats<=44", "2026-11-03",
     round(B45, 4), 0.075, "copula rho=0.65 true-sim tails seed7"),
    ("T-002", "RSENATESEATS-27-E45", "R seats=45", "2026-11-03",
     0.0743, 0.085, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E46", "R seats=46", "2026-11-03",
     0.0989, 0.095, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E47", "R seats=47", "2026-11-03",
     0.1097, 0.135, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E48", "R seats=48", "2026-11-03",
     0.1079, 0.215, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E49", "R seats=49", "2026-11-03",
     0.1003, 0.105, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E50", "R seats=50", "2026-11-03",
     0.0873, 0.115, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E51", "R seats=51", "2026-11-03",
     0.0745, 0.065, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E52", "R seats=52", "2026-11-03",
     0.0619, 0.055, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E53", "R seats=53", "2026-11-03",
     0.0474, 0.035, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E54", "R seats=54", "2026-11-03",
     0.0369, 0.025, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E55", "R seats=55", "2026-11-03",
     0.0248, 0.015, "copula rho=0.65"),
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

# Kelly rows: no trade this run -> actual-contracts 0, actual-notional 0.
kelly_rows = [
    ("T-001", "CONTROLS-2026-D", "no", 1 - 0.617, 1 - 0.665),  # fade rich mid
]
for k, m in M.items():
    t = f"RSENATESEATS-27-{k}"
    f = round(B45, 4) if k == "B45" else (round(A57, 4) if k == "A57" else R[int(k[1:])])
    side = "yes" if f > m else "no"
    pfair = f if side == "yes" else 1 - f
    pmark = m if side == "yes" else 1 - m
    kelly_rows.append(("T-002", t, side, round(pfair, 4), pmark))
kelly_rows.append(("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "no",
                   1 - 0.08, 1 - 0.115))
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

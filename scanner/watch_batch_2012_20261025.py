#!/usr/bin/env python3
"""Watch batch 20:12 PT 2026-10-25: calibration + paper-Kelly rows only.

No trades this run. Reads: results/watch-reads-20261026-0315Z.json
(thesis_watch_reads.py) + senate_model.py live + --dist + pmus_pairs.py.
All numbers below are from THIS run's reads; nothing is carried over
except the standing fairs (nowcast unchanged 0.2535, sigma 0.19).

Run findings (see journal note for the full line):
- T-001: model 60.7% vs CONTROLS mid 62.5, gap 1.8c < 8c, no fire.
  PMUS 64.5 vs Kalshi mid 62.5 = 2.0c < 5c, no cross-check note.
- T-002: 13/15 two-sided (E44 empty, E56/E57 ask-only excluded; sp<=2
  all <=8c). Max |model-mid| = 5.53c on E48 (0.1047 vs 16.0).
  True-sim tails B45 0.1288 / A57 0.0265 (n=40000, seed 7). No 10c flag.
- T-005: DHENRY 7/15 (sp8, mid 11.0), bid 7c < 30c, no fire.
- T-007: 11 qualifying pairs in 80-leg screen; primary 28-T1.5 85.5 sp3
  vs 29-T1.5 68.0 sp4, gap 17.5c -- NO ADD per 2026-10-12 EXIT standing;
  live +5 29FEB01-T1.5 HOLDS (mid 68.0).
- T-009 (a) FIRED mechanically on T0.0 (gap 12.71c rich), T0.1
  (18.80c rich), T0.2 (13.27c rich), T0.3 (8.08c cheap), T0.4
  (10.55c cheap) -- NO ADD per 2026-10-12 EXIT standing; live +5 T0.3 /
  -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3. Close-trigger on +5
  T0.3 (bid 22 < fair 30.58) not met, HOLDS. No (b) inversion.
- T-003 PMUS: 13/13 ok, edges -8..-1c, no FLAG/NOTE; read-only.
- T-008 CLV: snapshot skipped (Odds API quota exhausted, verified live
  this run; resets Nov 1; measurement only; weekend slate not settled).
- Step 6b H-011 skipped (20:xx, not 14:xx). Step 10 skipped: no new
  LIVE-ARMED theses (T-013 still DRAFT), no new sprints.
- Positions unchanged; realized P&L $0 today both books (live +$0.75
  cumulative after 2026-10-22 T-012 exit); daily-loss kill not tripped.
"""

import subprocess
import sys

sys.path.insert(0, ".")
import senate_model  # noqa: E402

V = "../.venv/bin/python"
CAL = "calibration.py"
KELLY = "kelly.py"

NOTE = ("Watch 20:12 PT: no trades; T-009/T-007 mechanical fires NO ADD "
        "per 2026-10-12 EXIT standing; all positions hold")

probs, _, _ = senate_model.assemble_probs()
totals = senate_model.simulate(probs, rho=0.65, seed=7)
n = len(totals)
B45 = sum(1 for k in totals if 100 - k <= 44) / n
A57 = sum(1 for k in totals if 100 - k >= 58) / n
print(f"B45 P(R<=44)={B45:.4f}  A57 P(R>=58)={A57:.4f}", file=sys.stderr)

# R-seats fairs (rho=0.65) from this run's --dist printout (exact P(R=k))
R = {45: 0.0721, 46: 0.0961, 47: 0.1061, 48: 0.1047, 49: 0.0992,
     50: 0.0861, 51: 0.0758, 52: 0.0619, 53: 0.0495, 54: 0.0375,
     55: 0.0267}
# batch mids (0315Z), all sp<=2 <=8c; E44 empty, E56/E57 ask-only excluded
M = {"B45": 0.075, "E45": 0.075, "E46": 0.095, "E47": 0.135, "E48": 0.16,
     "E49": 0.105, "E50": 0.115, "E51": 0.075, "E52": 0.055, "E53": 0.045,
     "E54": 0.015, "E55": 0.015, "A57": 0.015}

# T-009 fairs from this run's reads (nowcast 0.2535, sigma 0.19);
# all sp<=5 this run; T0.7-T1.0 bidless -> excluded
f09 = {"-0.1": 0.9449, "0.0": 0.8579, "0.1": 0.7070, "0.2": 0.5073,
       "0.3": 0.3058, "0.4": 0.1505, "0.5": 0.0593, "0.6": 0.0185}
m09 = {"-0.1": 0.985, "0.0": 0.985, "0.1": 0.895, "0.2": 0.64,
       "0.3": 0.225, "0.4": 0.045, "0.5": 0.015, "0.6": 0.015}

rows = [
    ("T-001", "CONTROLS-2026-D", "Dem control Senate 2026", "2026-11-03",
     0.607, 0.625, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-B45", "R seats<=44", "2026-11-03",
     round(B45, 4), 0.075, "copula rho=0.65 true-sim tails seed7"),
    ("T-002", "RSENATESEATS-27-E45", "R seats=45", "2026-11-03",
     0.0721, 0.075, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E46", "R seats=46", "2026-11-03",
     0.0961, 0.095, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E47", "R seats=47", "2026-11-03",
     0.1061, 0.135, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E48", "R seats=48", "2026-11-03",
     0.1047, 0.16, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E49", "R seats=49", "2026-11-03",
     0.0992, 0.105, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E50", "R seats=50", "2026-11-03",
     0.0861, 0.115, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E51", "R seats=51", "2026-11-03",
     0.0758, 0.075, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E52", "R seats=52", "2026-11-03",
     0.0619, 0.055, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E53", "R seats=53", "2026-11-03",
     0.0495, 0.045, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E54", "R seats=54", "2026-11-03",
     0.0375, 0.015, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E55", "R seats=55", "2026-11-03",
     0.0267, 0.015, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-A57", "R seats>=58", "2026-11-03",
     round(A57, 4), 0.015, "copula rho=0.65 true-sim tails seed7"),
    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "Henry 18,356 rush yds",
     "2031-01-01", 0.08, 0.11, "comp-based upper bound"),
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
    ("T-001", "CONTROLS-2026-D", "no", 0.607, 0.625),
]
for k, m in M.items():
    t = f"RSENATESEATS-27-{k}"
    f = round(B45, 4) if k == "B45" else (round(A57, 4) if k == "A57" else R[int(k[1:])])
    side = "yes" if f > m else "no"
    kelly_rows.append(("T-002", t, side, f, m))
kelly_rows.append(("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "no",
                   0.08, 0.11))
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

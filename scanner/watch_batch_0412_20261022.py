#!/usr/bin/env python3
"""watch_batch_0412_20261022.py — one-shot calibration + paper-Kelly logging
for the 04:12 PT thesis-watch run. Fresh model fairs computed this run:
T-001 senate_model.py live (rho=0.65), T-002 --dist + raw sim tails
(n=40000, seed 7, rho=0.65), T-005 standing 0.08, T-009 nowcast 0.2535
sigma 0.19 (unchanged, checked 2026-10-22 04:12 PT). Market mids from
results/watch-reads-20261022-1113Z.json.
"""
import subprocess, sys

SC = "/home/hatch/workspace/kalshi/scanner"
V = "/home/hatch/workspace/kalshi/.venv/bin/python"

def run(args):
    r = subprocess.run([V] + args, cwd=SC, capture_output=True, text=True)
    if r.returncode != 0:
        print("FAIL", args[:4], r.stderr[-300:])
    return r.returncode == 0

rows = []
# (thesis, ticker, event, event-date, fair, market, fair-source, kelly-side)
R = [
 ("T-001", "CONTROLS-2026-D", "Dem control Senate 2026", "2026-11-03",
  0.629, 0.665, "copula rho=0.65 2026-10-22", "no"),
]
t2 = [
 ("RSENATESEATS-27-B45", "R seats<=44", 0.1258, 0.095, "raw sim n=40000 s7 2026-10-22"),
 ("RSENATESEATS-27-E45", "R seats=45", 0.0706, 0.085, "copula rho=0.65 2026-10-22"),
 ("RSENATESEATS-27-E46", "R seats=46", 0.1015, 0.095, "copula rho=0.65 2026-10-22"),
 ("RSENATESEATS-27-E47", "R seats=47", 0.1139, 0.125, "copula rho=0.65 2026-10-22"),
 ("RSENATESEATS-27-E48", "R seats=48", 0.1151, 0.215, "copula rho=0.65 2026-10-22"),
 ("RSENATESEATS-27-E49", "R seats=49", 0.1020, 0.105, "copula rho=0.65 2026-10-22"),
 ("RSENATESEATS-27-E50", "R seats=50", 0.0866, 0.115, "copula rho=0.65 2026-10-22"),
 ("RSENATESEATS-27-E51", "R seats=51", 0.0720, 0.065, "copula rho=0.65 2026-10-22"),
 ("RSENATESEATS-27-E52", "R seats=52", 0.0588, 0.055, "copula rho=0.65 2026-10-22"),
 ("RSENATESEATS-27-E53", "R seats=53", 0.0460, 0.035, "copula rho=0.65 2026-10-22"),
 ("RSENATESEATS-27-E54", "R seats=54", 0.0335, 0.020, "copula rho=0.65 2026-10-22"),
 ("RSENATESEATS-27-E55", "R seats=55", 0.0238, 0.015, "copula rho=0.65 2026-10-22"),
 ("RSENATESEATS-27-A57", "R seats>=58", 0.0242, 0.015, "raw sim n=40000 s7 2026-10-22"),
]
for t, ev, f, m, fs in t2:
    R.append(("T-002", t, ev, "2026-11-03", f, m, fs, "yes" if f > m else "no"))
R.append(("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356",
          "Derrick Henry 18356+ career rush yds", "2029-01-01",
          0.08, 0.115, "comp-based upper bound", "no"))
t9 = [
 ("KXCPI-26OCT-T0.0", "Oct CPI m/m > 0.0%", 0.8579, 0.975),
 ("KXCPI-26OCT-T0.1", "Oct CPI m/m > 0.1%", 0.7070, 0.805),
 ("KXCPI-26OCT-T0.2", "Oct CPI m/m > 0.2%", 0.5073, 0.595),
 ("KXCPI-26OCT-T0.3", "Oct CPI m/m > 0.3%", 0.3058, 0.250),
 ("KXCPI-26OCT-T0.4", "Oct CPI m/m > 0.4%", 0.1505, 0.065),
 ("KXCPI-26OCT-T0.5", "Oct CPI m/m > 0.5%", 0.0593, 0.015),
 ("KXCPI-26OCT-T0.9", "Oct CPI m/m > 0.9%", 0.0001, 0.015),
 ("KXCPI-26OCT-T1.0", "Oct CPI m/m > 1.0%", 0.0,    0.015),
]
for t, ev, f, m in t9:
    R.append(("T-009", t, ev, "2026-11-10", f, m,
              "nowcast 0.2535 sigma0.19 2026-10-22", "yes" if f > m else "no"))

ok = 0
for th, tk, ev, ed, f, m, fs, side in R:
    a = run(["calibration.py", "record", "--thesis", th, "--ticker", tk,
             "--event", ev, "--event-date", ed,
             "--fair", str(f), "--market", str(m), "--fair-source", fs])
    b = run(["kelly.py", "log", "--thesis", th, "--ticker", tk,
             "--side", side, "--fair", str(f), "--market", str(m),
             "--actual-contracts", "0", "--actual-notional-cents", "0",
             "--note", "watch 0412 PT 2026-10-22"])
    if a and b:
        ok += 1
print(f"logged {ok}/{len(R)} rows (calibration + kelly)")

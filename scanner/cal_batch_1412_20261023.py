#!/usr/bin/env python3
"""Calibration + paper-Kelly batch for the 2026-10-23 14:12 PT watch run.
Records fresh model fairs vs market mid-quotes (per task step 9: calibration
scores model fair vs leg/control mid; Kelly log is a paper flat-vs-Kelly
comparison dataset, measurement only, never sizes orders). No trades this run."""
import subprocess, sys
from pathlib import Path

SC = Path(__file__).resolve().parent
VPY = str(SC.parent / ".venv" / "bin" / "python")

# (thesis, ticker, event, event_date, fair, market, fair_source)
CAL = [
    ("T-001", "CONTROLS-2026-D", "Dem control Senate 2026", "2026-11-03",
     0.621, 0.675, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-B45", "R seats<=44", "2026-11-03",
     0.1216, 0.085, "copula rho=0.65 true-sim tails seed7"),
    ("T-002", "RSENATESEATS-27-E45", "R seats=45", "2026-11-03",
     0.0754, 0.085, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E46", "R seats=46", "2026-11-03",
     0.1015, 0.085, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E47", "R seats=47", "2026-11-03",
     0.1114, 0.155, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E48", "R seats=48", "2026-11-03",
     0.1095, 0.210, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E49", "R seats=49", "2026-11-03",
     0.1018, 0.105, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E50", "R seats=50", "2026-11-03",
     0.0864, 0.115, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E51", "R seats=51", "2026-11-03",
     0.0736, 0.065, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E52", "R seats=52", "2026-11-03",
     0.0605, 0.055, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E53", "R seats=53", "2026-11-03",
     0.0468, 0.035, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E54", "R seats=54", "2026-11-03",
     0.0357, 0.015, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E55", "R seats=55", "2026-11-03",
     0.0248, 0.015, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-A57", "R seats>=58", "2026-11-03",
     0.0242, 0.015, "copula rho=0.65 true-sim tails seed7"),
    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356",
     "Derrick Henry 18356+ career rush yds", "2029-01-01",
     0.08, 0.115, "comp-based upper bound"),
    ("T-009", "KXCPI-26OCT-T0.0", "Oct CPI m/m > 0.0%", "2026-11-10",
     0.8579, 0.985, "nowcast 0.2535 2026-10-23"),
    ("T-009", "KXCPI-26OCT-T0.1", "Oct CPI m/m > 0.1%", "2026-11-10",
     0.707, 0.895, "nowcast 0.2535 2026-10-23"),
    ("T-009", "KXCPI-26OCT-T0.2", "Oct CPI m/m > 0.2%", "2026-11-10",
     0.5073, 0.625, "nowcast 0.2535 2026-10-23"),
    ("T-009", "KXCPI-26OCT-T0.3", "Oct CPI m/m > 0.3%", "2026-11-10",
     0.3058, 0.22, "nowcast 0.2535 2026-10-23"),
    ("T-009", "KXCPI-26OCT-T0.4", "Oct CPI m/m > 0.4%", "2026-11-10",
     0.1505, 0.065, "nowcast 0.2535 2026-10-23"),
    ("T-009", "KXCPI-26OCT-T0.5", "Oct CPI m/m > 0.5%", "2026-11-10",
     0.0593, 0.015, "nowcast 0.2535 2026-10-23"),
    ("T-009", "KXCPI-26OCT-T0.6", "Oct CPI m/m > 0.6%", "2026-11-10",
     0.0185, 0.015, "nowcast 0.2535 2026-10-23"),
]

note = "watch 2026-10-23 14:12 PT; no trades"
n_cal = n_kelly = 0
for thesis, ticker, event, edate, fair, market, src in CAL:
    r = subprocess.run(
        [VPY, "calibration.py", "record", "--thesis", thesis,
         "--ticker", ticker, "--event", event, "--event-date", edate,
         "--fair", str(fair), "--market", str(market),
         "--fair-source", src],
        cwd=SC, capture_output=True, text=True)
    if r.returncode != 0:
        print("CAL FAIL", ticker, r.stderr[-200:]); sys.exit(1)
    n_cal += 1
    side = "yes" if fair > market else "no"
    r = subprocess.run(
        [VPY, "kelly.py", "log", "--thesis", thesis, "--ticker", ticker,
         "--side", side, "--fair", str(fair), "--market", str(market),
         "--actual-contracts", "0", "--actual-notional-cents", "0.0",
         "--note", note],
        cwd=SC, capture_output=True, text=True)
    if r.returncode != 0:
        print("KELLY FAIL", ticker, r.stderr[-200:]); sys.exit(1)
    n_kelly += 1

print(f"calibration rows: {n_cal}, kelly rows: {n_kelly}")

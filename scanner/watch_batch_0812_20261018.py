#!/usr/bin/env python3
"""08:12 PT watch run 2026-10-18: calibration + Kelly rows from the 1513Z reads.
Fair values computed fresh this run (1513Z reads + senate_model live/--dist)."""
import subprocess, sys
from pathlib import Path

S = Path("/home/hatch/workspace/kalshi/scanner")
PY = str(S.parent / ".venv" / "bin" / "python")
cal = [PY, str(S / "calibration.py"), "record"]
kel = [PY, str(S / "kelly.py"), "log"]
NOTE = "watch 2026-10-18 08:12 PT (1513Z reads)"

rows = [
    # (thesis, ticker, event, event_date, fair, market, fair_source, kelly_side)
    ("T-001", "CONTROLS-2026-D", "2026 Senate control", "2026-11-03",
     0.593, 0.625, "copula rho=0.65", "no"),
    # T-002: rho=0.65; tails = raw simulate() totals seed=7
    ("T-002", "RSENATESEATS-27-B45", "R seats B45", "2026-11-03",
     0.1244, 0.10, "copula rho=0.65 + true sim tails", "yes"),
    ("T-002", "RSENATESEATS-27-E45", "R seats E45", "2026-11-03",
     0.0648, 0.075, "copula rho=0.65", "no"),
    ("T-002", "RSENATESEATS-27-E46", "R seats E46", "2026-11-03",
     0.0935, 0.095, "copula rho=0.65", "no"),
    ("T-002", "RSENATESEATS-27-E47", "R seats E47", "2026-11-03",
     0.1048, 0.135, "copula rho=0.65", "no"),
    ("T-002", "RSENATESEATS-27-E48", "R seats E48", "2026-11-03",
     0.1058, 0.170, "copula rho=0.65", "no"),
    ("T-002", "RSENATESEATS-27-E49", "R seats E49", "2026-11-03",
     0.0999, 0.105, "copula rho=0.65", "no"),
    ("T-002", "RSENATESEATS-27-E50", "R seats E50", "2026-11-03",
     0.0889, 0.125, "copula rho=0.65", "no"),
    ("T-002", "RSENATESEATS-27-E51", "R seats E51", "2026-11-03",
     0.0789, 0.085, "copula rho=0.65", "no"),
    ("T-002", "RSENATESEATS-27-E52", "R seats E52", "2026-11-03",
     0.0675, 0.065, "copula rho=0.65", "yes"),
    ("T-002", "RSENATESEATS-27-E53", "R seats E53", "2026-11-03",
     0.0512, 0.045, "copula rho=0.65", "yes"),
    ("T-002", "RSENATESEATS-27-E54", "R seats E54", "2026-11-03",
     0.0390, 0.025, "copula rho=0.65", "yes"),
    ("T-002", "RSENATESEATS-27-E55", "R seats E55", "2026-11-03",
     0.0270, 0.025, "copula rho=0.65", "yes"),
    ("T-002", "RSENATESEATS-27-E56", "R seats E56", "2026-11-03",
     0.0182, 0.015, "copula rho=0.65", "yes"),
    ("T-002", "RSENATESEATS-27-A57", "R seats A57", "2026-11-03",
     0.0249, 0.025, "copula rho=0.65 + true sim tails", "no"),
    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "Derrick Henry 18356 rush yds",
     "2028-01-01", 0.08, 0.115, "comp-based upper bound 0.08", "no"),
    # T-009: spread<=5c legs only; nowcast 0.2688 unchanged this run
    ("T-009", "KXCPI-26OCT-T-0.1", "Oct 2026 CPI m/m", "2026-11-10",
     0.9533, 0.985, "nowcast 0.2688 2026-10-18", "no"),
    ("T-009", "KXCPI-26OCT-T0.0", "Oct 2026 CPI m/m", "2026-11-10",
     0.8753, 0.965, "nowcast 0.2688 2026-10-18", "no"),
    ("T-009", "KXCPI-26OCT-T0.1", "Oct 2026 CPI m/m", "2026-11-10",
     0.7341, 0.855, "nowcast 0.2688 2026-10-18", "no"),
    ("T-009", "KXCPI-26OCT-T0.2", "Oct 2026 CPI m/m", "2026-11-10",
     0.5394, 0.680, "nowcast 0.2688 2026-10-18", "no"),
    ("T-009", "KXCPI-26OCT-T0.5", "Oct 2026 CPI m/m", "2026-11-10",
     0.0694, 0.015, "nowcast 0.2688 2026-10-18", "yes"),
    ("T-009", "KXCPI-26OCT-T1.0", "Oct 2026 CPI m/m", "2026-11-10",
     0.00002, 0.015, "nowcast 0.2688 2026-10-18", "no"),  # true tail Phi((0.2688-1.05)/0.19)~1.96e-5; never 0.0 (log-loss domain)
]

n_cal = n_kel = 0
for th, tk, ev, ed, f, m, fs, side in rows:
    r = subprocess.run(cal + ["--thesis", th, "--ticker", tk, "--event", ev,
                              "--event-date", ed, "--fair", str(f),
                              "--market", str(m), "--fair-source", fs],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print("CAL FAIL", th, tk, r.stderr[-200:], file=sys.stderr)
    else:
        n_cal += 1
    r = subprocess.run(kel + ["--thesis", th, "--ticker", tk, "--side", side,
                              "--fair", str(f), "--market", str(m),
                              "--actual-contracts", "0",
                              "--actual-notional-cents", "0", "--note", NOTE],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print("KELLY FAIL", th, tk, r.stderr[-200:], file=sys.stderr)
    else:
        n_kel += 1
print(f"calibration rows: {n_cal}, kelly rows: {n_kel}")

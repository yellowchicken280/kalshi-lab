#!/usr/bin/env python3
"""Batch calibration + paper-Kelly rows for the 06:12 PT 2026-10-08 watch run."""
import sys
from types import SimpleNamespace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calibration, kelly

KELLY_NOTE = ("no trade this run; Kelly stays paper-only (2026-10-07 decision); "
              "nowcast 6d stale")

rows = [
    # (thesis, ticker, side, fair, market, event, event_date, fair_source)
    ("T-001", "CONTROLS-2026-D", "no", 0.603, 0.625,
     "2026 Senate control", "2026-11-03", "copula rho=0.65"),
    # T-002: rho=0.65 --dist this run vs ladder mids (spreads 1c, all <=8c; E57 excluded)
    ("T-002", "RSENATESEATS-27-B45", "no", 0.0397, 0.075,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E45", "yes", 0.0631, 0.055,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E46", "yes", 0.0959, 0.085,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E47", "no", 0.1107, 0.145,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E48", "no", 0.1107, 0.155,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E49", "no", 0.1026, 0.145,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E50", "no", 0.0914, 0.125,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E51", "yes", 0.0787, 0.065,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E52", "yes", 0.0659, 0.045,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E53", "yes", 0.0520, 0.035,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E54", "yes", 0.0375, 0.035,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E55", "yes", 0.0256, 0.025,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E56", "yes", 0.0168, 0.015,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-A57", "no", 0.0068, 0.025,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    # T-005: two-sided this run (7/16, sp 9c); comp-based bound 0.08
    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "no", 0.08, 0.115,
     "Derrick Henry 18356+ career rush yds", None, "comp-based upper bound 0.08"),
    # T-009: nowcast 0.22, sigma 0.19; all 12 legs spread <=5c
    ("T-009", "KXCPI-26OCT-T-0.1", "no", 0.9223, 0.930,
     "October 2026 CPI m/m", "2026-11-10", "nowcast 0.22 2026-10-02"),
    ("T-009", "KXCPI-26OCT-T0.0", "no", 0.8145, 0.885,
     "October 2026 CPI m/m", "2026-11-10", "nowcast 0.22 2026-10-02"),
    ("T-009", "KXCPI-26OCT-T0.1", "no", 0.6437, 0.710,
     "October 2026 CPI m/m", "2026-11-10", "nowcast 0.22 2026-10-02"),
    ("T-009", "KXCPI-26OCT-T0.2", "no", 0.4373, 0.440,
     "October 2026 CPI m/m", "2026-11-10", "nowcast 0.22 2026-10-02"),
    ("T-009", "KXCPI-26OCT-T0.3", "yes", 0.2469, 0.225,
     "October 2026 CPI m/m", "2026-11-10", "nowcast 0.22 2026-10-02"),
    ("T-009", "KXCPI-26OCT-T0.4", "no", 0.1130, 0.135,
     "October 2026 CPI m/m", "2026-11-10", "nowcast 0.22 2026-10-02"),
    ("T-009", "KXCPI-26OCT-T0.5", "no", 0.0412, 0.075,
     "October 2026 CPI m/m", "2026-11-10", "nowcast 0.22 2026-10-02"),
    ("T-009", "KXCPI-26OCT-T0.6", "no", 0.0118, 0.055,
     "October 2026 CPI m/m", "2026-11-10", "nowcast 0.22 2026-10-02"),
    ("T-009", "KXCPI-26OCT-T0.7", "no", 0.0026, 0.025,
     "October 2026 CPI m/m", "2026-11-10", "nowcast 0.22 2026-10-02"),
    ("T-009", "KXCPI-26OCT-T0.8", "no", 0.0005, 0.025,
     "October 2026 CPI m/m", "2026-11-10", "nowcast 0.22 2026-10-02"),
    ("T-009", "KXCPI-26OCT-T0.9", "no", 0.0001, 0.015,
     "October 2026 CPI m/m", "2026-11-10", "nowcast 0.22 2026-10-02"),
    ("T-009", "KXCPI-26OCT-T1.0", "no", 0.0000, 0.015,
     "October 2026 CPI m/m", "2026-11-10", "nowcast 0.22 2026-10-02"),
]

for thesis, ticker, side, fair, market, event, event_date, src in rows:
    calibration.cmd_record(SimpleNamespace(
        thesis=thesis, ticker=ticker, event=event, event_date=event_date,
        fair=fair, market=market, fair_source=src, force=False))
    kelly.cmd_log(SimpleNamespace(
        thesis=thesis, ticker=ticker, side=side, fair=fair, market=market,
        actual_contracts=0, actual_notional_cents=0.0, note=KELLY_NOTE))

print(f"\nDONE: {len(rows)} calibration rows upserted, {len(rows)} kelly rows logged")

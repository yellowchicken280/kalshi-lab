#!/usr/bin/env python3
"""Batch calibration + paper-Kelly rows for the 00:12 PT 2026-10-08 watch run."""
import sys
from types import SimpleNamespace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calibration, kelly

KELLY_NOTE = ("no trade this run; Kelly stays paper-only (2026-10-07 decision); "
              "nowcast 6d stale")

rows = [
    # (thesis, ticker, side, fair, market, event, event_date, fair_source)
    ("T-001", "CONTROLS-2026-D", "no", 0.599, 0.625,
     "2026 Senate control", "2026-11-03", "copula rho=0.65"),
    # T-002: rho=0.65 model vs ladder mids (spreads 1-2c, all <=8c)
    ("T-002", "RSENATESEATS-27-B45", "no", 0.0392, 0.075,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E45", "no", 0.0629, 0.065,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E46", "no", 0.0955, 0.105,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E47", "no", 0.1104, 0.145,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E48", "no", 0.1099, 0.155,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E49", "no", 0.1022, 0.145,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E50", "no", 0.0917, 0.130,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E51", "yes", 0.0799, 0.065,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E52", "yes", 0.0676, 0.050,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E53", "yes", 0.0530, 0.035,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E54", "yes", 0.0385, 0.035,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E55", "yes", 0.0256, 0.025,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E56", "yes", 0.0160, 0.015,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-A57", "no", 0.0068, 0.025,
     "2027 Senate R seats", "2026-11-03", "copula rho=0.65"),
    # T-009: nowcast 0.22, sigma 0.19; legs with spread <=5c (T0.0 excluded, sp 7c)
    ("T-009", "KXCPI-26OCT-T-0.1", "no", 0.9223, 0.930,
     "October 2026 CPI m/m", "2026-11-10", "nowcast 0.22 2026-10-02"),
    ("T-009", "KXCPI-26OCT-T0.1", "no", 0.6437, 0.685,
     "October 2026 CPI m/m", "2026-11-10", "nowcast 0.22 2026-10-02"),
    ("T-009", "KXCPI-26OCT-T0.2", "yes", 0.4373, 0.365,
     "October 2026 CPI m/m", "2026-11-10", "nowcast 0.22 2026-10-02"),
    ("T-009", "KXCPI-26OCT-T0.3", "yes", 0.2469, 0.210,
     "October 2026 CPI m/m", "2026-11-10", "nowcast 0.22 2026-10-02"),
    ("T-009", "KXCPI-26OCT-T0.4", "no", 0.1130, 0.135,
     "October 2026 CPI m/m", "2026-11-10", "nowcast 0.22 2026-10-02"),
    ("T-009", "KXCPI-26OCT-T0.5", "no", 0.0412, 0.065,
     "October 2026 CPI m/m", "2026-11-10", "nowcast 0.22 2026-10-02"),
    ("T-009", "KXCPI-26OCT-T0.6", "no", 0.0118, 0.065,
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

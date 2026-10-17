#!/usr/bin/env python3
"""Watch 10:12 PT 2026-10-17: calibration upserts + paper-Kelly rows.
Reads are from results/watch-reads-20261017-1714Z.json (this run).
Nowcast 0.2688 (unchanged). No trades this run -> all actual 0."""
import subprocess, sys

PY = "../.venv/bin/python"

def run(args):
    r = subprocess.run([PY] + args, capture_output=True, text=True)
    if r.returncode != 0:
        print("FAIL:", " ".join(args), r.stderr[-500:], file=sys.stderr)
        raise SystemExit(1)
    return r.stdout.strip()

# (thesis, ticker, event, event_date, fair, market, fair_source)
calib = [
    ("T-001", "CONTROLS-2026-D", "2026 Senate control", "2026-11-03", 0.589, 0.625,
     "copula rho=0.65"),
    # T-002 rho=0.65: R45-55 exact from --dist; B45/A57 true-sim tails (n=40000, seed 7)
    ("T-002", "RSENATESEATS-27-B45", "2026 Senate R seats", "2026-11-03", 0.1209, 0.085, "copula rho=0.65 tails"),
    ("T-002", "RSENATESEATS-27-E45", "2026 Senate R seats", "2026-11-03", 0.0612, 0.075, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E46", "2026 Senate R seats", "2026-11-03", 0.0926, 0.095, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E47", "2026 Senate R seats", "2026-11-03", 0.1054, 0.145, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E48", "2026 Senate R seats", "2026-11-03", 0.1073, 0.155, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E49", "2026 Senate R seats", "2026-11-03", 0.1011, 0.125, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E50", "2026 Senate R seats", "2026-11-03", 0.0896, 0.125, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E51", "2026 Senate R seats", "2026-11-03", 0.0812, 0.085, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E52", "2026 Senate R seats", "2026-11-03", 0.0683, 0.055, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E53", "2026 Senate R seats", "2026-11-03", 0.0525, 0.045, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E54", "2026 Senate R seats", "2026-11-03", 0.0386, 0.025, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E55", "2026 Senate R seats", "2026-11-03", 0.0276, 0.025, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-A57", "2026 Senate R seats", "2026-11-03", 0.0244, 0.025, "copula rho=0.65 tails"),
    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "Henry career rush yds", None, 0.08, 0.115,
     "comp-based upper bound"),
    # T-009: spread<=5c legs only (T0.8/T0.9/T1.0 ask-only excluded)
    ("T-009", "KXCPI-26OCT-T-0.1", "Oct 2026 CPI m/m", "2026-11-10", 0.9533, 0.985, "nowcast 0.2688 2026-10-17"),
    ("T-009", "KXCPI-26OCT-T0.0", "Oct 2026 CPI m/m", "2026-11-10", 0.8753, 0.965, "nowcast 0.2688 2026-10-17"),
    ("T-009", "KXCPI-26OCT-T0.1", "Oct 2026 CPI m/m", "2026-11-10", 0.7341, 0.860, "nowcast 0.2688 2026-10-17"),
    ("T-009", "KXCPI-26OCT-T0.2", "Oct 2026 CPI m/m", "2026-11-10", 0.5394, 0.615, "nowcast 0.2688 2026-10-17"),
    ("T-009", "KXCPI-26OCT-T0.3", "Oct 2026 CPI m/m", "2026-11-10", 0.3346, 0.295, "nowcast 0.2688 2026-10-17"),
    ("T-009", "KXCPI-26OCT-T0.4", "Oct 2026 CPI m/m", "2026-11-10", 0.1701, 0.145, "nowcast 0.2688 2026-10-17"),
    ("T-009", "KXCPI-26OCT-T0.5", "Oct 2026 CPI m/m", "2026-11-10", 0.0694, 0.025, "nowcast 0.2688 2026-10-17"),
    ("T-009", "KXCPI-26OCT-T0.6", "Oct 2026 CPI m/m", "2026-11-10", 0.0224, 0.025, "nowcast 0.2688 2026-10-17"),
    ("T-009", "KXCPI-26OCT-T0.7", "Oct 2026 CPI m/m", "2026-11-10", 0.0057, 0.025, "nowcast 0.2688 2026-10-17"),
]

# (thesis, ticker, side the trigger implies: yes=buy YES, no=buy NO)
kelly = [
    ("T-001", "CONTROLS-2026-D", "no"),
    ("T-002", "RSENATESEATS-27-B45", "yes"),
    ("T-002", "RSENATESEATS-27-E45", "no"),
    ("T-002", "RSENATESEATS-27-E46", "no"),
    ("T-002", "RSENATESEATS-27-E47", "no"),
    ("T-002", "RSENATESEATS-27-E48", "no"),
    ("T-002", "RSENATESEATS-27-E49", "no"),
    ("T-002", "RSENATESEATS-27-E50", "no"),
    ("T-002", "RSENATESEATS-27-E51", "no"),
    ("T-002", "RSENATESEATS-27-E52", "yes"),
    ("T-002", "RSENATESEATS-27-E53", "yes"),
    ("T-002", "RSENATESEATS-27-E54", "yes"),
    ("T-002", "RSENATESEATS-27-E55", "yes"),
    ("T-002", "RSENATESEATS-27-A57", "no"),
    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "no"),
    ("T-009", "KXCPI-26OCT-T-0.1", "no"),
    ("T-009", "KXCPI-26OCT-T0.0", "no"),
    ("T-009", "KXCPI-26OCT-T0.1", "no"),
    ("T-009", "KXCPI-26OCT-T0.2", "no"),
    ("T-009", "KXCPI-26OCT-T0.3", "yes"),
    ("T-009", "KXCPI-26OCT-T0.4", "yes"),
    ("T-009", "KXCPI-26OCT-T0.5", "yes"),
    ("T-009", "KXCPI-26OCT-T0.6", "no"),
    ("T-009", "KXCPI-26OCT-T0.7", "no"),
]

note = "watch 10:12 PT 2026-10-17: no trades (all firing legs NO ADD per standing)"

n = 0
for th, tk, ev, ed, fair, mkt, src in calib:
    args = ["calibration.py", "record", "--thesis", th, "--ticker", tk,
            "--event", ev, "--fair", str(fair), "--market", str(mkt),
            "--fair-source", src]
    if ed:
        args += ["--event-date", ed]
    run(args)
    n += 1

m = 0
kelly_by_tk = {(th, tk): s for th, tk, s in kelly}
for th, tk, ev, ed, fair, mkt, src in calib:
    s = kelly_by_tk[(th, tk)]
    run(["kelly.py", "log", "--thesis", th, "--ticker", tk, "--side", s,
         "--fair", str(fair), "--market", str(mkt),
         "--actual-contracts", "0", "--actual-notional-cents", "0",
         "--note", note])
    m += 1

print(f"calibration rows upserted: {n}, kelly rows logged: {m}")

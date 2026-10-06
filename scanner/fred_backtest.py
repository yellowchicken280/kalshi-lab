#!/usr/bin/env python3
"""fred_backtest.py — CPI nowcast-error calibration dataset for T-009.

Pulls CPIAUCSL history + ALFRED vintages from FRED and computes:
- std of m/m CPI (10y)
- std of naive 1-step forecast errors (random walk, trailing-3m mean)
- std of first-release vs latest revision noise (24m, ALFRED vintages)

Answers: is the T-009 nowcast sigma (0.13) defensible?
Writes scanner/results/fred_cpi_backtest.json
"""
import json
import statistics
import subprocess
import sys
from datetime import date
from pathlib import Path

FRED = [sys.executable, str(Path.home() / "workspace" / "skills" / "fred" / "bin" / "fred.py")]
OUT = Path(__file__).resolve().parent / "results" / "fred_cpi_backtest.json"


def fred(*args):
    r = subprocess.run([*FRED, *args], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise RuntimeError(f"fred failed: {r.stderr.strip()}")
    return json.loads(r.stdout)


def mom(obs):
    """month-over-month % from monthly index observations (date, value)."""
    vals = [(o["date"], float(o["value"])) for o in obs if o["value"] != "."]
    out = []
    for i in range(1, len(vals)):
        d, v = vals[i]
        _, pv = vals[i - 1]
        out.append((d, 100 * (v / pv - 1)))
    return out


def main():
    hist = fred("obs", "CPIAUCSL", "--observation-start", "2015-01-01",
                "--observation-end", "2026-08-01")
    mm = mom(hist)
    rates = [r for _, r in mm]

    # naive forecast errors
    rw_err = [rates[i] - rates[i - 1] for i in range(1, len(rates))]
    ma3_err = [rates[i] - statistics.mean(rates[max(0, i - 3):i])
               for i in range(3, len(rates))]

    # revision noise: first-release vintage vs latest, last 24 months
    revs = []
    latest_by_date = {d: v for d, v in
                      [(o["date"], float(o["value"])) for o in hist
                       if o["value"] != "."]}
    for d, _ in mm[-24:]:
        y, m, _ = (int(x) for x in d.split("-"))
        nm = m + 1 if m < 12 else 1
        ny = y if m < 12 else y + 1
        vintage = f"{ny}-{nm:02d}-20"  # after the M+1 release
        try:
            v = fred("obs", "CPIAUCSL", "--observation-start", d,
                     "--observation-end", d, "--vintage-dates", vintage)
            first = float(v[0]["value"]) if v and v[0]["value"] != "." else None
            latest = latest_by_date[d]
            if first:
                revs.append((d, first, latest))
        except Exception as e:
            print(f"vintage {d} failed: {e}", file=sys.stderr)

    idx_rev = [100 * (l / f - 1) for _, f, l in revs if f]

    result = {
        "as_of": date.today().isoformat(),
        "n_months": len(mm),
        "std_mom": round(statistics.pstdev(rates), 4),
        "std_rw_forecast_err": round(statistics.pstdev(rw_err), 4),
        "std_ma3_forecast_err": round(statistics.pstdev(ma3_err), 4),
        "n_revisions": len(idx_rev),
        "std_index_revision_pct": round(statistics.pstdev(idx_rev), 4) if len(idx_rev) > 1 else None,
        "mom_series_tail": [[d, round(r, 3)] for d, r in mm[-12:]],
    }
    OUT.write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

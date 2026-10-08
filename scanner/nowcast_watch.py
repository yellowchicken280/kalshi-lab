#!/usr/bin/env python3
"""Cleveland Fed inflation-nowcast change detector. Read-only, no keys needed.

Fetches the nowcast JSON the Cleveland Fed's own page loads
(/-/media/files/webcharts/inflationnowcasting/nowcast_month.json),
extracts the latest month-over-month CPI/Core CPI nowcast values, and
compares against the last-seen state in results/nowcast_state.json.

Usage:
  nowcast_watch.py check [--month 2026-10]
      Prints JSON: {month, cpi_mom, core_mom, prev_cpi_mom, delta_bp,
                    changed, checked_at}. 'changed' is true when the CPI
      nowcast moved >= 0.5bp vs last-seen. Updates the state file.
  nowcast_watch.py show
      Prints the current values without touching state.

Exit codes: 0 ok (even when unchanged), 1 fetch/parse failure.
The 2h thesis watch calls `check` as its step 0; on changed=true it
recomputes T-009 fairs from the fresh nowcast instead of the stale value.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
RESULTS = BASE / "results"
STATE = RESULTS / "nowcast_state.json"
FEED = ("https://www.clevelandfed.org/-/media/files/webcharts/"
        "inflationnowcasting/nowcast_month.json?sc_lang=en")
CHANGE_BP = 0.5  # flag a change of half a basis point or more


def fetch_nowcast(month: str | None = None) -> dict:
    req = urllib.request.Request(FEED, headers={"User-Agent": "kalshi-lab/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        charts = json.load(r)
    if month:
        matches = [c for c in charts
                   if c["chart"].get("subcaption") == month]
        if not matches:
            raise ValueError(f"no nowcast chart for {month}")
        chart = matches[0]
    else:
        chart = charts[-1]
    sub = chart["chart"].get("subcaption")
    out = {"month": sub}
    for s in chart["dataset"]:
        name = s["seriesname"]
        if name in ("CPI Inflation", "Core CPI Inflation"):
            vals = [float(x["value"]) for x in s["data"]
                    if str(x.get("value", "")).strip() not in ("",)]
            key = "cpi_mom" if name == "CPI Inflation" else "core_mom"
            out[key] = round(vals[-1], 4) if vals else None
    if out.get("cpi_mom") is None:
        raise ValueError("no CPI nowcast value in feed")
    return out


def load_state() -> dict:
    if STATE.exists():
        return json.loads(STATE.read_text())
    return {}


def cmd_show(a):
    print(json.dumps(fetch_nowcast(a.month), indent=1))


def cmd_check(a):
    now = fetch_nowcast(a.month)
    prev = load_state()
    prev_v = prev.get("cpi_mom")
    # Guard the month rollover: November's nowcast must never be diffed
    # against October's (a normal inter-month gap would fake a shock).
    # Also note 0.0 is falsy — compare with `is not None`, not truthiness.
    if prev_v is not None and prev.get("month") == now["month"]:
        delta_bp = round((now["cpi_mom"] - prev_v) * 100, 2)
        changed = abs(delta_bp) >= CHANGE_BP
    else:
        delta_bp = 0.0
        changed = False
    result = {
        "month": now["month"],
        "cpi_mom": now["cpi_mom"],
        "core_mom": now.get("core_mom"),
        "prev_cpi_mom": prev_v,
        "delta_bp": delta_bp,
        "changed": changed,
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }
    RESULTS.mkdir(exist_ok=True)
    STATE.write_text(json.dumps({**result, }, indent=1))
    print(json.dumps(result, indent=1))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--month", default=None)
    c.set_defaults(fn=cmd_check)
    s = sub.add_parser("show")
    s.add_argument("--month", default=None)
    s.set_defaults(fn=cmd_show)
    a = ap.parse_args()
    try:
        a.fn(a)
    except Exception as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(1)


if __name__ == "__main__":
    sys.exit(main())

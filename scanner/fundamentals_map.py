#!/usr/bin/env python3
"""fundamentals_map.py — render the fundamentals coverage map.

The map (fundamentals_map.json) tags every pair and core series with its
fundamental source: COVERED (live model + feed + thesis), PARTIAL (model
or feed exists but not wired/regular), NO_MODEL (modelable, no model),
STRUCTURAL (edge is mechanical, not fundamental), CLOSED.

Usage:
  fundamentals_map.py           render fundamentals_map.md + staleness table
  fundamentals_map.py --stale   only the staleness check
"""
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
MAP = BASE / "fundamentals_map.json"
OUT = BASE / "fundamentals_map.md"

CADENCE_SECS = {"2h": 3 * 3600, "daily": 30 * 3600, "weekly": 8 * 86400}


def staleness(entry):
    """(status, detail) for the entry's data feed."""
    f = entry.get("fundamental", {})
    cad = f.get("cadence")
    if not cad or cad == "manual":
        return ("n/a", "manual / no feed")
    cands = []
    if f.get("data_path"):
        cands = [BASE / f["data_path"]]
    elif f.get("data_glob"):
        cands = sorted(BASE.glob(f["data_glob"]),
                       key=lambda p: p.stat().st_mtime)
    if not cands or not cands[-1].exists():
        return ("STALE", f"missing {f.get('data_path') or f.get('data_glob')}")
    p = cands[-1]
    age_h = (time.time() - p.stat().st_mtime) / 3600
    limit_h = CADENCE_SECS.get(cad, 86400) / 3600
    if age_h > limit_h:
        return ("STALE", f"{p.name} {age_h:.1f}h old (limit {limit_h:.0f}h)")
    return ("fresh", f"{p.name} {age_h:.1f}h old")


def render():
    entries = json.loads(MAP.read_text())
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [f"# Fundamentals coverage map (generated {now})",
             "",
             "Every pair and core series tagged with its fundamental source. "
             "NO_MODEL rows are the opportunity list: modelable markets with "
             "no model yet.",
             "",
             "| key | markets | fundamental | feed | status | thesis |",
             "|---|---|---|---|---|---|"]
    stale_rows = []
    for e in entries:
        f = e.get("fundamental", {})
        src = f.get("source", "-")
        if f.get("script"):
            src += f" (`{f['script']}`)"
        feed, detail = staleness(e)
        if feed == "STALE":
            stale_rows.append((e["key"], detail))
        feed_s = {"fresh": "ok", "STALE": "**STALE**", "n/a": "n/a"}[feed]
        lines.append(f"| {e['key']} | {e['markets']} | {src} | {feed_s} "
                     f"| {f.get('status', '?')} | {e.get('thesis') or '-'} |")
    lines += ["",
              "## Opportunity list (NO_MODEL / PARTIAL, modelable)",
              ""]
    for e in entries:
        if e.get("fundamental", {}).get("status") in ("NO_MODEL", "PARTIAL"):
            lines.append(f"- **{e['key']}**: {e.get('opportunity', 'tbd')}")
    if stale_rows:
        lines += ["", "## Stale feeds", ""]
        for k, d in stale_rows:
            lines.append(f"- **{k}**: {d}")
    else:
        lines += ["", "No stale feeds.", ""]
    OUT.write_text("\n".join(lines) + "\n")
    print(f"wrote {OUT} ({len(entries)} entries, "
          f"{len(stale_rows)} stale feeds)")


def main():
    if "--stale" in sys.argv:
        for e in json.loads(MAP.read_text()):
            feed, detail = staleness(e)
            if feed == "STALE":
                print(f"STALE {e['key']}: {detail}")
        return
    render()


if __name__ == "__main__":
    main()

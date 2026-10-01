#!/usr/bin/env python3
"""New-market discovery sweep (public data only, read-only).

WHAT
    Pages the FULL open-market universe via /markets?status=open and diffs
    the set of series tickers against results/known_series.json, so newly
    listed series (e.g. ITF tennis matches posted intraday, new props, new
    sports) are noticed the same day instead of at the next manual scan.

WHY THIS ENDPOINT
    /trade-api/v2/events does NOT reliably return sports game series in its
    unfiltered feed (a 2,000-event pull on 2026-10-01 contained zero GAME
    series — not even KXNFLGAME — while /events?series_ticker=KXNFLGAME
    returned 5 events). /markets?status=open is the ground-truth listing:
    30,000+ open markets. Always discover from /markets, never from /events.

USAGE
    cd ~/workspace/kalshi/scanner && ../.venv/bin/python discover.py [--quiet]
    Exit 0 always (discovery must never break the cron). Prints new/vanished
    series; with --quiet prints only when something changed.

STATE
    results/known_series.json: {series_ticker: {first_seen_utc, last_seen_utc,
                                                open_markets, sample_titles}}
"""

import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

BASE = "https://api.elections.kalshi.com"
HERE = Path(__file__).parent
RESULTS = HERE / "results"
REGISTRY = RESULTS / "known_series.json"
SLEEP = 0.15

session = requests.Session()
session.headers.update({"User-Agent": "kalshi-lab-discover/0.1 (research)"})


def get(params):
    for attempt in range(3):
        try:
            r = session.get(BASE + "/trade-api/v2/markets", params=params, timeout=25)
        except requests.RequestException:
            time.sleep(2)
            continue
        if r.status_code == 429:
            time.sleep(5)
            continue
        r.raise_for_status()
        time.sleep(SLEEP)
        return r.json()
    raise RuntimeError("markets listing failed after retries")


def main():
    quiet = "--quiet" in sys.argv
    RESULTS.mkdir(exist_ok=True)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # Self-throttle: a full sweep pages 30k+ markets (~10-15 min). When run
    # from the 2h thesis-watch, skip unless the registry is older than 20h —
    # new *series* are rare; new *markets* in tracked series are caught by
    # the per-series queries in the watch itself.
    if REGISTRY.exists() and "--force" not in sys.argv:
        age_h = (time.time() - REGISTRY.stat().st_mtime) / 3600
        if age_h < 20:
            if not quiet:
                print(f"registry fresh ({age_h:.1f}h old), skipping sweep "
                      f"(use --force to override)")
            return 0

    series = {}  # series_ticker -> {count, titles}
    cursor, pages, total = None, 0, 0
    while True:
        params = {"status": "open", "limit": 1000}
        if cursor:
            params["cursor"] = cursor
        d = get(params)
        mkts = d.get("markets", [])
        for m in mkts:
            st = m.get("series_ticker") or "UNKNOWN"
            e = series.setdefault(st, {"count": 0, "titles": []})
            e["count"] += 1
            if len(e["titles"]) < 3 and m.get("title"):
                e["titles"].append(m["title"][:70])
        total += len(mkts)
        pages += 1
        cursor = d.get("cursor")
        if not cursor:
            break

    old = json.loads(REGISTRY.read_text()) if REGISTRY.exists() else {}
    new_series = sorted(s for s in series if s not in old)
    vanished = sorted(s for s in old if s not in series)

    reg = {}
    for st, e in series.items():
        prev = old.get(st, {})
        reg[st] = {
            "first_seen_utc": prev.get("first_seen_utc", now),
            "last_seen_utc": now,
            "open_markets": e["count"],
            "sample_titles": e["titles"],
        }
    REGISTRY.write_text(json.dumps(reg, indent=1))

    changed = bool(new_series or vanished)
    if not quiet or changed:
        print(f"[{now}] swept {total} open markets across {pages} pages "
              f"-> {len(series)} series")
        for st in new_series:
            print(f"  NEW SERIES: {st} ({series[st]['count']} markets) "
                  f"e.g. {series[st]['titles'][0] if series[st]['titles'] else '?'}")
        for st in vanished:
            print(f"  vanished: {st} (was {old[st].get('open_markets')} markets)")
        if not changed:
            print("  no new series since last sweep")
    return 0


if __name__ == "__main__":
    sys.exit(main())

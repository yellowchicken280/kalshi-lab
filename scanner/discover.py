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
    30,000+ open markets (in practice ~5M+ once auto-generated parlays and
    short-duration contracts are included; a full sweep takes ~60-75 min).
    Always discover from /markets, never from /events.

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


def series_of(market):
    """Derive the series ticker from a /markets list item.

    The /markets endpoint does NOT expose series_ticker (it only carries
    event_ticker), so the first hyphen segment of event_ticker is used,
    which matches Kalshi's series_ticker convention for all KX* series
    (KXNFLGAME, KXITFMATCH, KXFEDDECISION, ...) and most elections
    series (RSENATESEATS-27 -> RSENATESEATS, close enough for discovery).
    """
    ev = market.get("event_ticker") or ""
    return ev.split("-")[0] if ev else "UNKNOWN"


def main():
    try:
        quiet = "--quiet" in sys.argv
        RESULTS.mkdir(exist_ok=True)
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

        # Self-throttle: a full sweep pages ~5M+ open markets (~60-75 min, mostly
        # auto-generated parlay/short-duration contracts). When run from the 2h
        # thesis-watch, skip unless the registry is older than 20h —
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
        seen_cursors = set()
        deadline = time.time() + 45 * 60  # never eat the whole watch window
        last_heartbeat = time.time()
        complete = False
        while True:
            params = {"status": "open", "limit": 1000}
            if cursor:
                params["cursor"] = cursor
            d = get(params)
            mkts = d.get("markets", [])
            for m in mkts:
                st = series_of(m)
                e = series.setdefault(st, {"count": 0, "titles": []})
                e["count"] += 1
                if len(e["titles"]) < 3 and m.get("title"):
                    e["titles"].append(m["title"][:70])
            total += len(mkts)
            pages += 1
            cursor = d.get("cursor")
            # Heartbeat so supervisors don't kill a healthy sweep for silence.
            if time.time() - last_heartbeat > 300:
                print(f"[{now}] sweep in progress: {pages} pages, "
                      f"{total} markets, {len(series)} series so far", flush=True)
                last_heartbeat = time.time()
            if not cursor:
                complete = True
                break
            # Cursor can silently loop (re-scan the same region forever) — break
            # on repeat, on a generous page cap, or on the time budget. A
            # partial sweep must NOT rewrite the registry (false "vanished").
            if cursor in seen_cursors:
                print(f"[{now}] cursor repeated after {pages} pages "
                      f"({total} markets) — stopping, registry untouched", flush=True)
                break
            seen_cursors.add(cursor)
            if pages >= 8000:
                print(f"[{now}] page cap hit ({pages} pages, {total} markets) "
                      f"— stopping, registry untouched", flush=True)
                break
            if time.time() > deadline:
                print(f"[{now}] time budget hit ({pages} pages, {total} markets) "
                      f"— stopping, registry untouched", flush=True)
                break

        if not complete:
            return 0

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
    except Exception as e:
        try:
            stamp = now
        except NameError:
            stamp = "unknown-time"
        print(f"[{stamp}] discovery failed (exit 0 per contract): {e}")
        return 0

if __name__ == "__main__":
    sys.exit(main())

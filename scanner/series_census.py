#!/usr/bin/env python3
"""Enumerate every distinct series_ticker among open markets.

Lean: collects series -> count only, prints progress. Answers "what series
exist" without the full discover.py registry build.
"""
import json
import sys
import urllib.request
from collections import Counter
from pathlib import Path

KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
OUT = Path(__file__).parent / "results" / "series_census.json"


def get_json(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab/0.1"})
    return json.load(urllib.request.urlopen(req, timeout=timeout))


def main():
    counts = Counter()
    titles = {}
    cursor = None
    pages = 0
    total = 0
    while True:
        url = f"{KALSHI}/markets?status=open&limit=1000"
        if cursor:
            url += f"&cursor={cursor}"
        d = get_json(url)
        mkts = d.get("markets", [])
        for m in mkts:
            st = m.get("series_ticker") or m["ticker"].split("-")[0]
            counts[st] += 1
            if st not in titles:
                titles[st] = m.get("title", "")[:80]
        total += len(mkts)
        pages += 1
        cursor = d.get("cursor")
        if pages % 10 == 0:
            print(f"page {pages}: {total} markets, {len(counts)} series",
                  flush=True)
        if not cursor:
            break
    print(f"DONE: {total} open markets across {pages} pages, "
          f"{len(counts)} distinct series", flush=True)
    OUT.write_text(json.dumps(
        {"n_markets": total, "n_series": len(counts),
         "series": {s: {"count": c, "sample_title": titles[s]}
                    for s, c in counts.most_common()}},
        indent=1))
    # sports-flavored series to stdout for quick inspection
    sporty = {s: c for s, c in counts.items()
              if any(k in s.upper() for k in
                     ("NFL", "NBA", "MLB", "NHL", "TENNIS", "ATP", "WTA",
                      "ITF", "GOLF", "SOCCER", "UFC", "GAME", "MATCH",
                      "SERIES", "CHAMP"))}
    print(json.dumps(sporty, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()

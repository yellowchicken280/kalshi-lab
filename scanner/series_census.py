#!/usr/bin/env python3
"""Enumerate every distinct series_ticker among open markets.

Resumable: checkpoints progress (counts + cursor) to results/series_census.json
every 10 pages, retries transient failures with backoff. Re-running picks up
where it left off. Answers "what series exist" without the full registry build.
"""
import http.client
import json
import time
import urllib.request
import urllib.error
from collections import Counter
from pathlib import Path

KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
OUT = Path(__file__).parent / "results" / "series_census.json"


def get_json(url, timeout=30, retries=4):
    for attempt in range(retries):
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "kalshi-lab/0.1"})
            return json.load(urllib.request.urlopen(req, timeout=timeout))
        except (urllib.error.URLError, TimeoutError, ConnectionError,
                http.client.HTTPException) as e:
            wait = 2 ** attempt
            print(f"retry {attempt+1}/{retries} after {wait}s ({str(e)[:60]})",
                  flush=True)
            time.sleep(wait)
    raise RuntimeError(f"failed after {retries} retries: {url}")


def save(counts, titles, total, pages, cursor, limit, done=False):
    OUT.write_text(json.dumps(
        {"n_markets": total, "n_series": len(counts), "pages": pages,
         "done": done, "cursor": cursor, "limit": limit,
         "series": {s: {"count": c, "sample_title": titles.get(s, "")}
                    for s, c in counts.most_common()}},
        indent=1))


def main():
    counts = Counter()
    titles = {}
    total = 0
    pages = 0
    cursor = None
    limit = 1000
    if OUT.exists():
        prev = json.loads(OUT.read_text())
        if prev.get("done"):
            print("census already complete:", prev["n_markets"],
                  "markets,", prev["n_series"], "series")
            return
        cursor = prev.get("cursor")
        total = prev.get("n_markets", 0)
        pages = prev.get("pages", 0)
        limit = prev.get("limit", 1000)
        for s, v in prev.get("series", {}).items():
            counts[s] = v["count"]
            titles[s] = v.get("sample_title", "")
        print(f"resuming from page {pages} ({total} markets, "
              f"{len(counts)} series, limit={limit})", flush=True)
    while True:
        url = f"{KALSHI}/markets?status=open&limit={limit}"
        if cursor:
            url += f"&cursor={cursor}"
        try:
            d = get_json(url)
        except RuntimeError:
            # persistently truncated page: shrink page size, retry same cursor
            if limit > 50:
                limit //= 2
                print(f"halving page limit to {limit}, retrying cursor",
                      flush=True)
                save(counts, titles, total, pages, cursor, limit)
                continue
            raise
        mkts = d.get("markets", [])
        for m in mkts:
            st = m.get("series_ticker") or m["ticker"].split("-")[0]
            counts[st] += 1
            if st not in titles:
                titles[st] = m.get("title", "")[:80]
        total += len(mkts)
        pages += 1
        cursor = d.get("cursor")
        time.sleep(0.15)  # don't burst the public API into 429s
        if pages % 10 == 0:
            print(f"page {pages}: {total} markets, {len(counts)} series",
                  flush=True)
            save(counts, titles, total, pages, cursor, limit)
        if not cursor:
            break
    save(counts, titles, total, pages, cursor, limit, done=True)
    print(f"DONE: {total} open markets across {pages} pages, "
          f"{len(counts)} distinct series", flush=True)


if __name__ == "__main__":
    main()

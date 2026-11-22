#!/usr/bin/env python3
"""pmus_markets.py — Polymarket US public market enumeration (no auth needed).

Verified 2026-10-08 against https://gateway.polymarket.us:
- GET /v1/markets?limit=500&offset=N paginates cleanly (disjoint pages).
  No cursor or total in the response; page until a short page.
- `status=MARKET_STATUS_OPEN` as a query param is IGNORED server-side.
  Filter client-side on market["status"] == "MARKET_STATUS_OPEN".
- `active=true` returns active:true/closed:true junk — do not trust it.
- Default order returns resolved markets first; orderBy=volume&orderDirection=desc
  surfaces liquid open markets first.
- Universe is 200k+ markets; a full census is MANUAL ONLY (see --full).
- /v1/search ignores the query string (returns identical events) — broken.
- Market objects carry feeCoefficient (0.0695 everywhere sampled). Official fee
  schedule (docs.polymarket.us/fees): taker fee = ceil(0.0695*C*p*(1-p)) to the
  cent; maker rebate = -0.0125*C*p*(1-p). Taker formula empirically confirmed
  2026-10-08 (1c on a 90c buy AND on an 89.9c sell).

Commands:
  snapshot [--top N]   volume-sorted top-N markets -> results/pmus_markets.json
                      (default 2000; what the pair screener and discovery use)
  census              FULL offset-paged census of open markets (manual only;
                      200k+ markets, throttled, several minutes)
"""
import json
import random
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

GW = "https://gateway.polymarket.us"
BASE = Path(__file__).resolve().parent
RESULTS = BASE / "results"
OUT = RESULTS / "pmus_markets.json"

OPEN = "MARKET_STATUS_OPEN"


def _get(params, retries=5):
    url = GW + "/v1/markets?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={
        "Accept": "application/json",
        "User-Agent": "kalshi-lab-pmus/1 (research)",
    })
    last = None
    for i in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            last = e
            if i < retries - 1:
                time.sleep(min(10.0, 1.0 * 2 ** i) + random.uniform(0, 0.5))
    if last is None:  # retries <= 0: no urllib attempt ran
        raise RuntimeError("pmus_markets._get called with retries<=0")
    # 2026-11-22: pair_discover --refresh failed twice with IncompleteRead
    # on this endpoint — urllib truncations can persist across all 5 retries
    # on this VM (same quirk as the Odds API, Oct 4-6, and this gateway at
    # ~9MB on 2026-10-22). curl fetches the same payload fine, so fall back
    # to one curl attempt before giving up (no curl-side retries: urllib
    # already retried 5x, and one attempt keeps the worst case at the
    # 60s --max-time, inside the 70s subprocess timeout). HTTP errors
    # (4xx/5xx) are NOT retried via curl — a status error is a server
    # answer, not a truncated read. The URL carries no credentials (public
    # endpoint; limit/offset/orderBy only), so passing it to curl is safe.
    # Design matches the lab's two existing curl fallbacks
    # (clv_tracker.get_json, market_index.fetch_json_curl); there is no
    # shared HTTP helper to reuse (a dozen modules each own a fetcher).
    # stdout is captured as bytes and parsed by json.loads (UTF-8
    # natively): text=True would decode with the cron locale and break on
    # non-ASCII descriptions.
    if isinstance(last, urllib.error.HTTPError):
        raise last
    try:
        p = subprocess.run(
            ["curl", "-sSfL", "-g", "--max-time", "60",
             "-H", "Accept: application/json",
             "-H", "User-Agent: kalshi-lab-pmus/1 (research)", "--", url],
            capture_output=True, timeout=70)
        if p.returncode == 0 and p.stdout.strip():
            return json.loads(p.stdout)
        err = p.stderr.decode("utf-8", "replace")[:200]
        last = RuntimeError(f"curl exit {p.returncode}: {err} "
                            f"(urllib failed first: {last!r})")
    except Exception as e:
        raise e from last
    raise last


def slim(m):
    """Keep the fields the lab actually uses."""
    return {
        "id": m.get("id"),
        "slug": m.get("slug"),
        "question": m.get("question"),
        "status": m.get("status"),
        "category": m.get("category"),
        "marketType": m.get("marketType"),
        "outcomes": m.get("outcomes"),
        "feeCoefficient": m.get("feeCoefficient"),
        "endDate": m.get("endDate"),
        "description": (m.get("description") or "")[:500],
    }


def snapshot(top=2000, throttle=0.05):
    """Volume-sorted top-N; returns (all_slim, open_slim)."""
    out, off, limit = [], 0, 500
    while len(out) < top:
        d = _get({"limit": limit, "offset": off,
                  "orderBy": "volume", "orderDirection": "desc"})
        mkts = d.get("markets", [])
        if not mkts:
            break
        out.extend(slim(m) for m in mkts)
        if len(mkts) < limit:
            break
        off += limit
        time.sleep(throttle)
    out = out[:top]
    snap = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "top": top,
        "markets": out,
        "open": [m for m in out if m["status"] == OPEN],
    }
    RESULTS.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(snap, indent=1))
    return snap


def census(throttle=0.1, cap_pages=1000):
    """Full offset-paged census. MANUAL ONLY — 200k+ markets.

    Pages in default (id) order with dedupe by market id so insertions
    during the run can't silently shift-and-skip records."""
    seen, open_mkts, off, limit = set(), [], 0, 500
    for _ in range(cap_pages):
        d = _get({"limit": limit, "offset": off})
        mkts = d.get("markets", [])
        if not mkts:
            break
        for m in mkts:
            if m.get("id") in seen:
                continue
            seen.add(m.get("id"))
            if m.get("status") == OPEN:
                open_mkts.append(slim(m))
        if len(mkts) < limit:
            break
        off += limit
        time.sleep(throttle)
    snap = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "census": True,
        "markets_seen": len(seen),
        "open": open_mkts,
    }
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "pmus_census.json").write_text(json.dumps(snap, indent=1))
    return snap


def main():
    a = sys.argv[1] if len(sys.argv) > 1 else "snapshot"
    if a == "snapshot":
        top = int(sys.argv[2].split("=")[1]) if len(sys.argv) > 2 and sys.argv[2].startswith("--top=") else 2000
        s = snapshot(top=top)
        print(json.dumps({"markets": len(s["markets"]),
                          "open": len(s["open"]),
                          "open_politics": sum(1 for m in s["open"] if m["category"] == "politics"),
                          "out": str(OUT)}))
    elif a == "census":
        s = census()
        print(json.dumps({"markets_seen": s["markets_seen"],
                          "open": len(s["open"])}))
    else:
        sys.exit("usage: pmus_markets.py [snapshot [--top=N] | census]")


if __name__ == "__main__":
    main()

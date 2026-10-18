#!/usr/bin/env python3
"""Kalshi market-structure scanner (public data only).

WHAT IT MEASURES
    For a sample of open PROD markets, this scanner records:
      - best YES bid / implied YES ask (100 - best NO bid), spread in cents, mid price
      - top-3-level depth on each side (contracts resting)
      - YES-bid + NO-bid sums, flagging YES+NO > 102 as a possible fee-adjusted arb.
        (Math: buying YES costs the YES ask and buying NO costs the NO ask; on
        Kalshi YES ask = 100 - NO bid and NO ask = 100 - YES bid, so
        YES ask + NO ask = 200 - (YES bid + NO bid). Combined cost < 100c
        ⟺ YES bid + NO bid > 100c. Since exactly one side pays 100c at
        settlement, that locks a profit. The 102c bar leaves room for fees.)
      - last trade price / time / size
      - status, volume, 24h volume, open interest, liquidity, expiration

WHY
    Before any strategy trades a cent, we want to know whether mispricings
    actually exist in the wild: how wide spreads are, whether books are empty,
    and whether mechanical arbs (YES+NO < 100) ever print. This turns the
    "sports props are inefficient" thesis into numbers first.

SAFETY
    Uses ONLY public, unsigned endpoints on PROD (https://api.elections.kalshi.com).
    No API key, no signed requests, no authed endpoints, no orders. Read-only.

USAGE
    cd ~/workspace/kalshi/scanner
    ../../.venv/bin/python scan.py
    Writes results/scan-<ts>.json and results/summary-<ts>.txt
"""

import json
import random
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

BASE = "https://api.elections.kalshi.com"
HERE = Path(__file__).parent
RESULTS = HERE / "results"
SLEEP = 0.25          # politeness delay between API calls
MAX_MARKETS = 120     # total markets to scan (orderbook + trades each)
MAX_SPORTS = 70       # cap on sports markets within the sample
NON_SPORTS_TARGET = 50

# Liquid short-duration series that must ALWAYS be in the scan universe.
# (Random sampling kept missing them, which once led to the false conclusion
# that Kalshi's near-term board was illiquid. These are the highest-volume
# recurring markets: monthly Fed decisions, monthly CPI prints, BTC dailies.)
# KXITFMATCH/KXITFWMATCH added 2026-10-01: per-match ITF tennis, listed
# intraday, wide books — the less-efficient venue worth watching.
CORE_SERIES = ["KXFEDDECISION", "KXCPI", "KXBTCD", "KXETHD",
               "KXITFMATCH", "KXITFWMATCH", "KXATPMATCH", "KXWTAMATCH"]

SPORTS_KW = ("NFL", "NBA", "MLB", "NHL", "UFC", "GAME", "POINTS", "TOUCHDOWN",
             "MVP", "PLAYOFF", "SUPER BOWL", "WORLD SERIES", "CHAMPIONSHIP",
             "SOCCER", "GOLF", "TENNIS", "KNOCKOUT", "TITLE FIGHT", "MMA")

ARB_THRESHOLD = 102.0  # flag YES-bid + NO-bid ABOVE this (see docstring for math)

session = requests.Session()
session.headers.update({"User-Agent": "kalshi-lab-scanner/0.1 (research)"})


def get(path, params=None, retries=2):
    url = BASE + path
    for attempt in range(retries + 1):
        try:
            r = session.get(url, params=params, timeout=25)
        except requests.RequestException as e:
            if attempt == retries:
                raise
            time.sleep(2)
            continue
        if r.status_code == 429:
            time.sleep(5)
            continue
        r.raise_for_status()
        time.sleep(SLEEP)
        return r.json()
    raise RuntimeError(f"GET {path} failed after retries")


def is_sports(text):
    t = (text or "").upper()
    return any(k in t for k in SPORTS_KW)


def f(x, default=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


def parse_book(ob):
    """orderbook_fp: {yes_dollars: [[price$, n], ...] ascending, no_dollars: same}.

    yes_dollars holds resting YES bids (ascending) -> best bid = last.
    no_dollars holds resting NO bids (ascending) -> best NO bid = last.
    YES ask is implied: 100 - best NO bid. NO ask is implied: 100 - best YES bid.
    Returns dict in cents.
    """
    yes_lvls = ob.get("yes_dollars") or []
    no_lvls = ob.get("no_dollars") or []

    def to_cents(levels):
        out = []
        for lvl in levels:
            try:
                q = float(lvl[1])
                if q > 0:
                    out.append((round(float(lvl[0]) * 100), q))
            except (TypeError, ValueError, IndexError):
                continue
        return out

    yb = to_cents(yes_lvls)
    nb = to_cents(no_lvls)
    best_yb = yb[-1][0] if yb else None
    best_nb = nb[-1][0] if nb else None
    return {
        "yes_bids": yb,
        "no_bids": nb,
        "yes_best_bid": best_yb,
        "no_best_bid": best_nb,
        # implied asks via the other side's bids
        "yes_best_ask": (100 - best_nb) if best_nb is not None else None,
        "no_best_ask": (100 - best_yb) if best_yb is not None else None,
        "yes_depth_top3": round(sum(c for _, c in yb[-3:]), 2),
        "no_depth_top3": round(sum(c for _, c in nb[-3:]), 2),
    }


def scan_market(m, series_map):
    """Fetch orderbook + recent trades for one market; return record dict."""
    ticker = m["ticker"]
    rec = {
        "ticker": ticker,
        "event_ticker": m.get("event_ticker"),
        "series_ticker": series_map.get(m.get("event_ticker")),
        "title": m.get("title"),
        "category": "sports" if is_sports(
            f"{series_map.get(m.get('event_ticker'), '')} {m.get('title', '')}") else "other",
        "status": m.get("status"),
        "close_time": m.get("close_time"),
        "expiration_time": m.get("expiration_time"),
        "volume": f(m.get("volume_fp")),
        "volume_24h": f(m.get("volume_24h_fp")),
        "open_interest": f(m.get("open_interest_fp")),
        "liquidity": f(m.get("liquidity_dollars")),
    }

    # --- orderbook (primary source for bid/ask) ---
    try:
        ob = get(f"/trade-api/v2/markets/{ticker}/orderbook", {"depth": 5})
        book = parse_book(ob.get("orderbook_fp", {}))
        rec["book_source"] = "orderbook"
    except Exception as e:
        book = None
        rec["book_error"] = str(e)[:120]

    if book and (book["yes_best_bid"] is not None or book["no_best_bid"] is not None):
        yb, nb = book["yes_best_bid"], book["no_best_bid"]
        ya, na = book["yes_best_ask"], book["no_best_ask"]
    else:
        # fallback: snapshot bid/ask fields on the market (dollars -> cents)
        yb = round(f(m.get("yes_bid_dollars")) * 100) if m.get("yes_bid_dollars") else None
        ya = round(f(m.get("yes_ask_dollars")) * 100) if m.get("yes_ask_dollars") else None
        nb = round(f(m.get("no_bid_dollars")) * 100) if m.get("no_bid_dollars") else None
        na = round(f(m.get("no_ask_dollars")) * 100) if m.get("no_ask_dollars") else None
        rec["book_source"] = "snapshot-fallback"
        book = {"yes_depth_top3": None, "no_depth_top3": None}

    # zombie guard: no resting bids on either side, or degenerate 0/0 snapshot quotes.
    # (One-sided books are kept as-is: the resting bid is real, spread just can't be computed.)
    zombie = (yb is None and nb is None) or (yb == 0 and ya == 0)
    if zombie:
        yb = ya = nb = na = None
    rec["unquotable"] = zombie
    rec["one_sided"] = (not zombie) and (yb is None or nb is None)

    rec.update({
        "yes_bid": yb, "yes_ask": ya, "no_bid": nb, "no_ask": na,
        "yes_depth_top3": book["yes_depth_top3"],
        "no_depth_top3": book["no_depth_top3"],
        "empty_book": yb is None and nb is None,
    })
    if yb is not None and ya is not None:
        rec["spread"] = ya - yb
        rec["mid"] = round((ya + yb) / 2, 1)
    else:
        rec["spread"] = None
        rec["mid"] = None
    if yb is not None and nb is not None:
        rec["yes_no_bid_sum"] = yb + nb
        rec["arb_flag"] = (yb + nb) > ARB_THRESHOLD
    else:
        rec["yes_no_bid_sum"] = None
        rec["arb_flag"] = False
    # stub book: bids of <=2c on both sides = no real liquidity resting
    rec["stub_book"] = (yb is not None and nb is not None and yb <= 2 and nb <= 2)

    # --- recent trades ---
    try:
        tr = get("/trade-api/v2/markets/trades", {"ticker": ticker, "limit": 5})
        trades = tr.get("trades", [])
        if trades:
            t0 = trades[0]
            # normalize: express last trade as a YES-equivalent price
            if t0.get("yes_price_dollars") is not None:
                last_yes = round(float(t0["yes_price_dollars"]) * 100)
            elif t0.get("no_price_dollars") is not None:
                last_yes = round((1 - float(t0["no_price_dollars"])) * 100)
            else:
                last_yes = None
            rec["last_trade"] = {
                "yes_price": last_yes,
                "count": f(t0.get("count_fp")),
                "time": t0.get("created_time"),
                "n_recent": len(trades),
            }
        else:
            rec["last_trade"] = None
    except Exception as e:
        rec["last_trade"] = None
        rec["trades_error"] = str(e)[:120]
    return rec


def main():
    RESULTS.mkdir(exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    print(f"[{ts} UTC] paging open events...")
    events, cursor, series_map = [], None, {}
    while True:
        params = {"status": "open", "limit": 200}
        if cursor:
            params["cursor"] = cursor
        d = get("/trade-api/v2/events", params)
        for e in d.get("events", []):
            events.append(e)
            series_map[e["event_ticker"]] = e.get("series_ticker")
        cursor = d.get("cursor")
        if not cursor:
            break
    print(f"  {len(events)} open events")

    sports_events = [e for e in events
                     if is_sports(f"{e.get('series_ticker', '')} {e.get('title', '')}")]
    print(f"  {len(sports_events)} sports-related events")

    # --- collect sports markets (per-event listing) ---
    sports_markets = []
    for e in sports_events:
        if len(sports_markets) >= MAX_SPORTS:
            break
        try:
            d = get("/trade-api/v2/markets",
                    {"event_ticker": e["event_ticker"], "status": "open", "limit": 200})
            sports_markets.extend(d.get("markets", []))
        except Exception as ex:
            print(f"  warn: markets for {e['event_ticker']}: {ex}")
    sports_markets = sports_markets[:MAX_SPORTS]
    sports_tickers = {m["ticker"] for m in sports_markets}
    print(f"  {len(sports_markets)} sports markets selected")

    # --- core liquid short-duration series (always included) ---
    core_markets = []
    for series in CORE_SERIES:
        try:
            d = get("/trade-api/v2/markets",
                    {"series_ticker": series, "status": "open", "limit": 200})
            ms = sorted(d.get("markets", []), key=lambda m: m["ticker"])
            for m in ms[:8]:  # nearest-term legs (event date is in the ticker)
                if m["ticker"] not in sports_tickers:
                    core_markets.append(m)
                    sports_tickers.add(m["ticker"])
        except Exception as ex:
            print(f"  warn: core series {series}: {ex}")
    print(f"  {len(core_markets)} core short-duration markets selected")

    # --- random sample of non-sports markets via paged /markets ---
    others, cursor, pages = [], None, 0
    random.seed(7)
    while len(others) < NON_SPORTS_TARGET and pages < 20:
        params = {"status": "open", "limit": 200}
        if cursor:
            params["cursor"] = cursor
        d = get("/trade-api/v2/markets", params)
        mkts = d.get("markets", [])
        random.shuffle(mkts)
        for m in mkts:
            if m["ticker"] in sports_tickers:
                continue
            others.append(m)
            if len(others) >= NON_SPORTS_TARGET:
                break
        cursor = d.get("cursor")
        pages += 1
        if not cursor:
            break
    print(f"  {len(others)} non-sports markets sampled ({pages} pages)")

    targets = (core_markets + sports_markets + others)[:MAX_MARKETS]
    print(f"scanning {len(targets)} markets (orderbook + trades each)...")
    records = []
    for i, m in enumerate(targets, 1):
        try:
            records.append(scan_market(m, series_map))
        except Exception as ex:
            print(f"  warn: {m.get('ticker')}: {ex}")
        if i % 20 == 0:
            print(f"  ...{i}/{len(targets)}")

    # --- stats ---
    def median(xs):
        xs = sorted(x for x in xs if x is not None)
        if not xs:
            return None
        n = len(xs)
        return xs[n // 2] if n % 2 else round((xs[n // 2 - 1] + xs[n // 2]) / 2, 1)

    by_cat = {}
    for r in records:
        by_cat.setdefault(r["category"], []).append(r)
    stats = {
        "scan_ts_utc": ts,
        "markets_scanned": len(records),
        "by_category": {c: len(v) for c, v in by_cat.items()},
        "empty_books": sum(1 for r in records if r["empty_book"]),
        "stub_books": sum(1 for r in records if r.get("stub_book")),
        "unquotable": sum(1 for r in records if r.get("unquotable")),
        "one_sided": sum(1 for r in records if r.get("one_sided")),
        "quotable": sum(1 for r in records if not r.get("unquotable")),
        "median_spread_overall": median([r["spread"] for r in records
                                        if not r.get("unquotable")]),
        "median_spread_by_category": {c: median([r["spread"] for r in v
                                               if not r.get("unquotable")])
                                      for c, v in by_cat.items()},
        "arb_flags": sum(1 for r in records if r["arb_flag"]),
        "markets_with_trades": sum(1 for r in records if r.get("last_trade")),
    }

    out = {"meta": {"env": "prod-public-unsigned", "arb_threshold": ARB_THRESHOLD,
                    "note": "read-only; no auth, no orders"},
           "stats": stats, "markets": records}
    json_path = RESULTS / f"scan-{ts}.json"
    json_path.write_text(json.dumps(out, indent=1))
    print(f"wrote {json_path}")

    # --- human-readable summary ---
    lines = []
    lines.append(f"Kalshi market-structure scan — {ts} UTC (public PROD data, read-only)")
    lines.append(f"markets scanned: {stats['markets_scanned']} "
                 f"({stats['by_category']}) | two-sided: {stats['quotable'] - stats['one_sided']} | "
                 f"one-sided: {stats['one_sided']} | "
                 f"unquotable (zombie 0/0 quotes): {stats['unquotable']}")
    lines.append(f"empty books: {stats['empty_books']} | "
                 f"stub books (both bids <=2c): {stats['stub_books']} | "
                 f"with recent trades: {stats['markets_with_trades']} | "
                 f"arb flags (YES+NO bid > {ARB_THRESHOLD:g}): {stats['arb_flags']}")
    lines.append(f"median spread overall: {stats['median_spread_overall']}c")
    for c, med in stats["median_spread_by_category"].items():
        lines.append(f"  median spread [{c}]: {med}c")

    lines.append("\n== TOP 20 WIDEST SPREADS ==")
    ranked = sorted([r for r in records if r["spread"] is not None],
                    key=lambda r: -r["spread"])[:20]
    for r in ranked:
        lines.append(f"{r['spread']:>3}c  {r['ticker'][:34]:34s} "
                     f"bid {r['yes_bid']} / ask {r['yes_ask']}  "
                     f"vol {r['volume']:.0f}  {str(r['title'])[:60]}")

    lines.append(f"\n== ARB FLAGS (YES bid + NO bid > {ARB_THRESHOLD:g}) ==")
    lines.append("(buy YES at ask + buy NO at ask costs 200 - bid_sum < 100c)")
    flags = [r for r in records if r["arb_flag"]]
    if flags:
        for r in sorted(flags, key=lambda r: -r["yes_no_bid_sum"]):
            lines.append(f"sum={r['yes_no_bid_sum']:.0f}c  {r['ticker'][:34]:34s} "
                         f"YESbid {r['yes_bid']} NO bid {r['no_bid']}  "
                         f"{str(r['title'])[:60]}")
    else:
        lines.append("(none)")

    lines.append("\n== EMPTY BOOKS ==")
    empty = [r for r in records if r["empty_book"]]
    lines.append(f"{len(empty)} markets with no resting bids on either side")
    for r in empty[:15]:
        lines.append(f"  {r['ticker'][:40]:40s} {str(r['title'])[:60]}")

    txt_path = RESULTS / f"summary-{ts}.txt"
    txt_path.write_text("\n".join(lines) + "\n")
    print(f"wrote {txt_path}")
    print("\n".join(lines[:14]))


if __name__ == "__main__":
    main()

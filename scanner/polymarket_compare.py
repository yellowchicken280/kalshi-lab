#!/usr/bin/env python3
"""
polymarket_compare.py — cross-venue politics mispricing screen.

Compares Kalshi politics markets (executable bid/ask) against Polymarket's
free public API (gamma-api, no key needed) as a fair-value reference.

Two modes:
  1. Curated PAIRS: manually reviewed equivalent contracts -> price comparison
     with fee-aware flag thresholds.
  2. --discover: dump Kalshi politics series + Polymarket topic hits so new
     pairs can be reviewed (resolution wording MUST match before a pair is
     promoted to PAIRS — e.g. "leaves office" vs "departure announced" differ).

Outputs: results/poly-compare-<ts>.json and results/poly-summary-<ts>.txt

Read-only. No auth, no orders, no API keys.
"""
import json, os, sys, time, urllib.request, urllib.parse
from datetime import datetime, timezone

KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
GAMMA = "https://gamma-api.polymarket.com"

# Manually verified equivalent contracts. Do NOT add a pair until the
# resolution rules on both sides have been read and judged equivalent.
# poly_q: substring matched against Polymarket market question (first hit wins).
PAIRS = [
    {
        "name": "Warsh out as Fed Chair before 2027",
        "kalshi_ticker": "KXWARSHOUT-26JUL-27JAN01",
        "poly_q": "Will Warsh be out as Fed Chair by December 31, 2026?",
        "notes": ("Kalshi: 'leaves as chairman before Jan 1, 2027'. "
                  "Polymarket: 'departure officially announced by Dec 31, 2026'. "
                  "Announcement vs actual departure can differ by days; treat small gaps as noise."),
    },
]

POLITICS_KEYWORDS = [
    "fed", "federal reserve", "warsh", "powell", "fomc", "rate",
    "midterm", "house", "senate", "congress", "election", "president",
    "trump", "governor", "mayor", "speaker", "supreme court", "scotus",
    "tariff", "shutdown", "nomination", "confirmed", "impeach",
]

DISCOVER_TOPICS = ["fed chair", "midterms 2026", "trump", "senate 2026", "house 2026",
                   "supreme court", "tariffs"]

FLAG_THRESHOLD_CENTS = 5.0  # flag |kalshi_mid - poly_last| >= this (cents)


def get(url, params=None, retries=3):
    if params:
        url += "?" + urllib.parse.urlencode(params)
    # gamma-api.polymarket.com sits behind Cloudflare and 403s Python's
    # default urllib user-agent, so identify as a browser.
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/126.0.0.0 Safari/537.36",
        "Accept": "application/json",
    })
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception as e:
            if attempt == retries - 1:
                raise
            time.sleep(2 ** attempt)
    raise RuntimeError("unreachable")


def kalshi_market(ticker):
    d = get(f"{KALSHI}/markets/{ticker}")
    return d["market"]


def poly_search(query, limit=8):
    d = get(f"{GAMMA}/public-search", {"q": query, "limit": limit})
    return d.get("events", [])


def _as_list(v):
    # gamma search returns outcomes/outcomePrices as JSON-encoded strings
    if isinstance(v, str):
        try:
            return json.loads(v)
        except json.JSONDecodeError:
            return []
    return v or []


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def poly_find_market(question_substr):
    """Search Polymarket for a market whose question contains the substring."""
    for ev in poly_search(question_substr, limit=10):
        for m in ev.get("markets", []):
            if question_substr.lower() in (m.get("question") or "").lower():
                outcomes = _as_list(m.get("outcomes"))
                prices = _as_list(m.get("outcomePrices"))
                yes_last = None
                for o, p in zip(outcomes, prices):
                    if str(o).lower() == "yes":
                        yes_last = _f(p)
                return {
                    "event_title": ev.get("title"),
                    "question": m.get("question"),
                    # bestBid/bestAsk are executable YES quotes from gamma;
                    # fall back to last-trade price when the book is empty.
                    "yes_bid": _f(m.get("bestBid")),
                    "yes_ask": _f(m.get("bestAsk")),
                    "yes_last": yes_last,
                    "volume": m.get("volume"),
                    "description": (m.get("description") or "")[:400],
                    "end_date": ev.get("endDate"),
                }
    return None


def compare_pairs():
    results = []
    for pair in PAIRS:
        try:
            km = kalshi_market(pair["kalshi_ticker"])
        except Exception as e:
            results.append({"name": pair["name"], "error": f"kalshi fetch failed: {e}"})
            continue
        pm = poly_find_market(pair["poly_q"])
        # Prefer executable book quotes; fall back to last-trade price.
        p_bid = pm.get("yes_bid") if pm else None
        p_ask = pm.get("yes_ask") if pm else None
        if p_bid is None or p_ask is None:
            p_last = pm.get("yes_last") if pm else None
            poly_label = "last-trade (no live book)"
        else:
            p_last = (p_bid + p_ask) / 2
            poly_label = f"book {p_bid * 100:.1f}x{p_ask * 100:.1f}"
        if p_last is None:
            results.append({"name": pair["name"], "error": "polymarket market not found / no price"})
            continue
        try:
            k_bid = float(km["yes_bid_dollars"]) * 100
            k_ask = float(km["yes_ask_dollars"]) * 100
        except (TypeError, ValueError, KeyError):
            results.append({"name": pair["name"], "error": "kalshi market has no two-sided quote"})
            continue
        k_mid = (k_bid + k_ask) / 2
        p_cents = p_last * 100  # p_last is in dollars (book mid or last-trade)
        diff = k_mid - p_cents  # >0: kalshi richer than polymarket
        results.append({
            "name": pair["name"],
            "kalshi_ticker": pair["kalshi_ticker"],
            "kalshi_title": km.get("title"),
            "kalshi_yes_bid_c": round(k_bid, 1),
            "kalshi_yes_ask_c": round(k_ask, 1),
            "kalshi_mid_c": round(k_mid, 1),
            "poly_question": pm["question"],
            "poly_yes_c": round(p_cents, 1),
            "poly_price_type": poly_label,
            "poly_volume": pm.get("volume"),
            "diff_c": round(diff, 1),
            "flagged": abs(diff) >= FLAG_THRESHOLD_CENTS,
            "notes": pair["notes"],
        })
        time.sleep(0.3)
    return results


def discover():
    """Dump Kalshi politics series inventory + Polymarket topic hits for review."""
    series = {}
    cursor = ""
    pages = 0
    while pages < 15:
        params = {"limit": 200, "status": "open"}
        if cursor:
            params["cursor"] = cursor
        d = get(f"{KALSHI}/events", params)
        for e in d.get("events", []):
            blob = ((e.get("title") or "") + " " + (e.get("series_ticker") or "")).lower()
            if any(k in blob for k in POLITICS_KEYWORDS):
                st = e.get("series_ticker")
                series.setdefault(st, {"title": e.get("title"), "events": 0})
                series[st]["events"] += 1
        cursor = d.get("cursor", "")
        pages += 1
        if not cursor:
            break
        time.sleep(0.2)

    poly_hits = {}
    for topic in DISCOVER_TOPICS:
        evs = poly_search(topic, limit=6)
        poly_hits[topic] = [
            {"title": e.get("title"),
             "markets": [m.get("question") for m in e.get("markets", [])][:4]}
            for e in evs
        ]
        time.sleep(0.3)
    return {"kalshi_politics_series": series, "polymarket_topic_hits": poly_hits}


def main():
    # cwd-safe: resolve results dir from this file's location, not cwd
    results_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
    os.makedirs(results_dir, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    out = {"timestamp": ts, "pairs": compare_pairs()}
    if "--discover" in sys.argv:
        out["discovery"] = discover()

    with open(os.path.join(results_dir, f"poly-compare-{ts}.json"), "w") as f:
        json.dump(out, f, indent=2)

    flagged = [p for p in out["pairs"] if p.get("flagged")]
    errors = [p for p in out["pairs"] if p.get("error")]
    lines = [
        f"Polymarket cross-venue screen — {ts} UTC",
        f"Pairs checked: {len(out['pairs'])}, flagged (|diff| >= {FLAG_THRESHOLD_CENTS}c): {len(flagged)}, errors: {len(errors)}",
        "NOTE: Polymarket side uses its live book (bestBid/bestAsk) when available, else last-trade price.",
        "",
    ]
    for p in out["pairs"]:
        if p.get("error"):
            lines.append(f"  ERROR {p['name']}: {p['error']}")
            continue
        mark = " << FLAG" if p["flagged"] else ""
        lines.append(
            f"  {p['name']}: Kalshi {p['kalshi_yes_bid_c']}x{p['kalshi_yes_ask_c']} (mid {p['kalshi_mid_c']}) "
            f"vs Poly {p['poly_yes_c']} [{p['poly_price_type']}] -> diff {p['diff_c']:+.1f}c{mark}"
        )
    if "--discover" in sys.argv:
        disc = out["discovery"]["kalshi_politics_series"]
        lines += ["", f"Kalshi politics series found: {len(disc)}"]
        for st, info in sorted(disc.items(), key=lambda x: -x[1]["events"])[:25]:
            lines.append(f"  {st}: {info['events']} events e.g. {info['title'][:70]}")
    summary = "\n".join(lines)
    with open(os.path.join(results_dir, f"poly-summary-{ts}.txt"), "w") as f:
        f.write(summary + "\n")
    print(summary)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""pmus_pairs.py — T-003 Kalshi <-> Polymarket US pair screener. READ-ONLY.

For each curated pair in pmus_pairs.json (resolution wording hand-verified
before a pair is added): fetch the Kalshi prod top-of-book and the PMUS BBO
for the outcome slug AND the complementary slug, then compute the two
executable cross-venue directions for 1 contract/share:

  dir A: buy X on Kalshi @ yes_ask_K  + buy not-X on PMUS @ ask_P_comp
  dir B: buy X on PMUS @ ask_P        + buy not-X on Kalshi @ (100 - yes_bid_K)

edge_cents = 100 - (leg1 + leg2 + fee_K + fee_P).

Fees (taker, per 1 contract/share):
  Kalshi: ceil(0.07 * p * (1-p) * 100)          [live_trade.taker_fee_cents]
  PMUS:   ceil(0.0695 * p * (1-p) * 100)        [docs.polymarket.us/fees;
           empirically confirmed 2026-10-08: 1c on 90c buy and 89.9c sell]

No mids anywhere in the trigger math — you cross the spread or you have
nothing (Gemini Pro review 2026-10-08).

Paper log: results/pmus_pairs.jsonl gets one row per pair per run.
Console:  FLAG if edge >= 5.0c (the T-003 trade trigger)
          NOTE if edge >= 2.0c (worth watching)

This script NEVER places orders. T-003 stays research / paper-only; any
execution is manual paired execution per theses.md.
"""
import json
import math
import random
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(BASE.parent))
from live_trade import client, top_of_book, taker_fee_cents  # noqa: E402

PAIRS_FILE = BASE / "pmus_pairs.json"
JOURNAL = BASE / "results" / "pmus_pairs.jsonl"

GW = "https://gateway.polymarket.us"
FLAG_CENTS = 5.0
NOTE_CENTS = 2.0


def pmus_fee_cents(price_dollars):
    """PMUS taker fee per share, ceil'd to the cent (min 1c in practice)."""
    p = price_dollars
    return max(1, math.ceil(0.0695 * p * (1 - p) * 100))


def _fetch_json(url, retries=5):
    """GET with exponential backoff + jitter.

    The PMUS gateway (behind Cloudflare) intermittently drops connections
    (RemoteDisconnected / IncompleteRead, low-single-digit % of requests,
    bursty) even at gentle request rates — verified 2026-10-13: curl and
    single Python requests succeed while bursts fail, then recover on
    their own. Retries make the effective failure rate ~0.
    """
    last = None
    for i in range(retries):
        req = urllib.request.Request(url, headers={
            "Accept": "application/json",
            "User-Agent": "kalshi-lab-pmus/1 (research)",
        })
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            last = e
            time.sleep(min(8.0, 0.8 * 2 ** i) + random.uniform(0, 0.5))
    raise last


def pmus_bbo(slug):
    """Returns (bid, ask) in cents for the YES side of a PMUS market slug,
    defaulting a missing bid to 0 and a missing ask to 100, or (None, None)
    if the market is not open or the book is completely empty."""
    url = GW + "/v1/markets/" + urllib.parse.quote(slug) + "/bbo"
    try:
        md = _fetch_json(url)["marketData"]
    except Exception as e:
        raise RuntimeError(f"bbo fetch failed after retries ({type(e).__name__})") from e
    if md.get("state") != "MARKET_STATE_OPEN":
        return None, None
    best_bid = md.get("bestBid")
    best_ask = md.get("bestAsk")
    if best_bid is None and best_ask is None:
        return None, None
    bid = round(float(best_bid["value"]) * 100) if best_bid is not None else 0
    ask = round(float(best_ask["value"]) * 100) if best_ask is not None else 100
    return bid, ask


def check_pair(kc, pair):
    t = pair["kalshi_ticker"]
    try:
        yb_k, ya_k, _, _ = top_of_book(kc, t)
    except Exception as e:
        return {"pair": pair["name"], "error": f"kalshi book: {e}"}
    if yb_k is None or ya_k is None:
        return {"pair": pair["name"], "error": "kalshi book one-sided"}
    try:
        bid_p, ask_p = pmus_bbo(pair["pmus_yes_slug"])
    except Exception as e:
        return {"pair": pair["name"], "error": f"pmus bbo: {e}"}
    if ask_p is None:
        return {"pair": pair["name"], "error": "pmus book not open"}
    if pair.get("pmus_no_slug"):
        # complementary outcome is its own PMUS binary market
        try:
            _, ask_pc = pmus_bbo(pair["pmus_no_slug"])
        except Exception as e:
            return {"pair": pair["name"], "error": f"pmus bbo (no leg): {e}"}
        if ask_pc is None:
            return {"pair": pair["name"], "error": "pmus no-leg book not open"}
        no_desc = pair["pmus_no_slug"]
    else:
        # same-slug NO: buying NO @ q == selling YES @ (100-q), so the
        # executable buy-NO price is 100 - yes_bid.
        ask_pc = 100 - bid_p
        no_desc = pair["pmus_yes_slug"] + " (NO side)"

    # dir A: buy X on Kalshi @ ask, buy not-X on PMUS @ complementary ask
    cost_a = ya_k + ask_pc
    fee_a = taker_fee_cents(1, ya_k) + pmus_fee_cents(ask_pc / 100)
    edge_a = round(100 - cost_a - fee_a, 2)
    # dir B: buy X on PMUS @ ask, buy not-X on Kalshi @ (100 - yes_bid)
    no_k_ask = 100 - yb_k
    cost_b = ask_p + no_k_ask
    fee_b = pmus_fee_cents(ask_p / 100) + taker_fee_cents(1, no_k_ask)
    edge_b = round(100 - cost_b - fee_b, 2)

    return {
        "pair": pair["name"],
        "kalshi": {"ticker": t, "yes_bid": yb_k, "yes_ask": ya_k},
        "pmus": {"yes_slug": pair["pmus_yes_slug"],
                 "yes_bid": bid_p, "yes_ask": ask_p,
                 "no_ask": ask_pc, "no_via": no_desc},
        "dir_A_buyK_buyNotP": {"cost": cost_a, "fees": fee_a, "edge": edge_a},
        "dir_B_buyP_buyNotK": {"cost": cost_b, "fees": fee_b, "edge": edge_b},
    }


def main():
    if not PAIRS_FILE.exists():
        sys.exit(f"no pairs file at {PAIRS_FILE}")
    pairs = json.loads(PAIRS_FILE.read_text())
    kc = client()  # prod read; dies loudly if the key is missing
    ts = datetime.now(timezone.utc).isoformat()
    JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    results = []
    with open(JOURNAL, "a") as f:
        for p in pairs:
            r = check_pair(kc, p)
            r["ts"] = ts
            f.write(json.dumps(r) + "\n")
            results.append(r)
            time.sleep(0.4)  # don't burst-trip the gateway between reads
    for r in results:
        if "error" in r:
            print(f"SKIP {r['pair']}: {r['error']}")
            continue
        ea = r["dir_A_buyK_buyNotP"]["edge"]
        eb = r["dir_B_buyP_buyNotK"]["edge"]
        tag = "FLAG" if max(ea, eb) >= FLAG_CENTS else ("NOTE" if max(ea, eb) >= NOTE_CENTS else "ok")
        print(f"[{tag}] {r['pair']}: edgeA={ea}c edgeB={eb}c "
              f"(K {r['kalshi']['yes_bid']}/{r['kalshi']['yes_ask']}, "
              f"P {r['pmus']['yes_bid']}/{r['pmus']['yes_ask']}, P-no-ask {r['pmus']['no_ask']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

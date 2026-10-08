#!/usr/bin/env python3
"""watch_quotes.py — batch top-of-book fetcher for the thesis watch (PROD reads).

Prints one line per ticker: TICKER: YES bid X xSIZE / ask Y xSIZE2 (spread Sc)
Usage: watch_quotes.py TICKER [TICKER ...]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kalshi_client import KalshiClient

HOME = Path.home()
KEY_PEM = HOME / ".kalshi" / "prod-key.pem"
KEY_JSON = HOME / ".kalshi" / "prod-key.json"


def client():
    key_id = json.loads(KEY_JSON.read_text())["key_id"]
    return KalshiClient(env="prod", key_id=key_id, key_path=str(KEY_PEM))


def top_of_book(c, ticker):
    ob = c.get_orderbook(ticker, depth=10).get("orderbook_fp", {})

    def best(side):
        lvls = ob.get(side) or []
        px = [(float(p), float(q)) for p, q in lvls if p is not None]
        if not px:
            return None, 0
        top = max(p for p, _ in px)
        return round(top * 100), int(sum(q for p, q in px if p == top))

    yb, yb_sz = best("yes_dollars")
    nb, nb_sz = best("no_dollars")
    ya = 100 - nb if nb is not None else None
    sp = ya - yb if yb is not None and ya is not None else None
    return yb, ya, yb_sz, nb_sz, sp


def main():
    c = client()
    for t in sys.argv[1:]:
        try:
            yb, ya, yb_sz, nb_sz, sp = top_of_book(c, t)
            print(f"{t}: YES bid {yb} x{yb_sz} / ask {ya} x{nb_sz} (spread {sp}c)")
        except Exception as e:
            print(f"{t}: ERROR {e}")


if __name__ == "__main__":
    main()

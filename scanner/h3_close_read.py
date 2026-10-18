"""H-003 (b) festival-close read: 70th BFI London Film Festival closed Oct 18.

Reads the current order book for the 14 LFF-gala films mapped to
KXOSCARPIC-27 legs (baseline in results/h3_lff_mapping.json, captured
2026-10-06). Buzz read = any leg lifting off the 1c ask wall / a YES bid
appearing between baseline and festival close.

Read-only: no orders placed. Uses live_trade.client() (PROD).
Usage: python h3_close_read.py   # -> results/h3_lff_close.json
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(BASE.parent))
from live_trade import client  # noqa: E402  (prod-only client)

FILMS = [
    ("KXOSCARPIC-27-ELS", "Elsinore"),
    ("KXOSCARPIC-27-DEB", "The Debut"),
    ("KXOSCARPIC-27-INK", "Ink"),
    ("KXOSCARPIC-27-BEH", "Behemoth!"),
    ("KXOSCARPIC-27-BEI", "Being Heumann"),
    ("KXOSCARPIC-27-CLU", "Club Kid"),
    ("KXOSCARPIC-27-FAT", "Fatherland"),
    ("KXOSCARPIC-27-FJO", "Fjord"),
    ("KXOSCARPIC-27-ILO", "I Love Boosters"),
    ("KXOSCARPIC-27-MIN", "Minotaur"),
    ("KXOSCARPIC-27-PAP", "Paper Tiger"),
    ("KXOSCARPIC-27-TEN", "Tender Loving Care"),
    ("KXOSCARPIC-27-WIL", "Wild Horse Nine"),
    ("KXOSCARPIC-27-ART", "Artificial"),
]


def best_bid(ob, side):
    """Best (highest) bid price in cents + its size.

    Float cents — Kalshi has sub-cent ticks on 1c legs. Kalshi v2
    orderbook arrays are sorted ASCENDING by price, so the best bid is
    the max, not index [0]. Mirrors hypothesis_reads.book().
    """
    lvls = ob.get(side + "_dollars") or []
    px = [(float(p), float(q)) for p, q in lvls if p is not None and float(q or 0) > 0]
    if not px:
        return None, 0
    p, q = max(px, key=lambda x: x[0])
    return round(p * 100, 2), q


def main():
    c = client()
    ts = datetime.now(timezone.utc).isoformat()
    with open(BASE / "results" / "h3_lff_mapping.json") as f:
        base = json.load(f)
    base_map = {f["ticker"]: f for f in base["matched_films"]}
    rows = []
    for ticker, film in FILMS:
        try:
            ob = (c.get_orderbook(ticker, depth=10) or {}).get("orderbook_fp") or {}
        except Exception as e:  # noqa: BLE001
            rows.append({"ticker": ticker, "film": film, "ts": ts,
                         "error": str(e)})
            continue
        bid, bs = best_bid(ob, "yes")
        # YES ask = 100 - best NO bid (mirrors hypothesis_reads.book()).
        no_bid, no_bs = best_bid(ob, "no")
        yes_ask = round(100 - no_bid, 2) if no_bid is not None else None
        b = base_map[ticker]
        rows.append({
            "ticker": ticker, "film": film, "ts": ts,
            "yes_bid_c": bid, "yes_bid_size": bs,
            "yes_ask_c": yes_ask, "yes_ask_size": no_bs,
            "baseline_bid_c": b["yes_bid_c"], "baseline_ask_c": b["yes_ask_c"],
        })
        print(f"{ticker} {film}: bid {bid} ask {yes_ask}  "
              f"(baseline bid {b['yes_bid_c']} ask {b['yes_ask_c']})")
    out = {"read": "H-003 (b) festival-close", "ts": ts, "legs": rows}
    with open(BASE / "results" / "h3_lff_close.json", "w") as f:
        json.dump(out, f, indent=1)
    print("wrote results/h3_lff_close.json")


if __name__ == "__main__":
    main()

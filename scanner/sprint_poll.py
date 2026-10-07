#!/usr/bin/env python3
"""sprint_poll.py — tight top-of-book poller for sprint windows.

Polls prod orderbooks on a fixed cadence and appends one JSON line per
ticker per poll to the output file. Meant to be launched in the background
by a sprint worker; the worker monitors it and kills it at window end.

Usage:
  sprint_poll.py --tickers KXFEDDECISION-26OCT-H0 [...] --interval 20 \
      --duration-min 135 --out results/sprint-SPR-001.jsonl
"""
import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from watch_quotes import client, top_of_book


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tickers", nargs="+", required=True)
    ap.add_argument("--interval", type=float, default=20)
    ap.add_argument("--duration-min", type=float, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    c = client()
    end = time.time() + a.duration_min * 60
    n = 0
    while time.time() < end:
        t0 = time.time()
        ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
        for t in a.tickers:
            try:
                yb, ya, yb_sz, nb_sz, sp = top_of_book(c, t)
                row = {"ts": ts, "ticker": t, "yes_bid": yb, "yes_ask": ya,
                       "bid_size": yb_sz, "ask_size": nb_sz, "spread": sp}
            except Exception as e:  # noqa: BLE001
                row = {"ts": ts, "ticker": t, "error": str(e)[:200]}
            with out.open("a") as f:
                f.write(json.dumps(row) + "\n")
        n += 1
        time.sleep(max(0, a.interval - (time.time() - t0)))
    print(f"sprint_poll done: {n} polls -> {out}")


if __name__ == "__main__":
    main()

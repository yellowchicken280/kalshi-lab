#!/usr/bin/env python3
"""SPR-003 FOMC snapshot: executable books for the October and December
KXFEDDECISION legs plus CME FedWatch probabilities for both meetings.

One JSON per run (default: results/spr003_fomc_snapshot-<UTC ts>.json):
  {ts_utc, legs: {ticker: {event, status, result, yes_bid_c,
   yes_bid_sz, yes_ask_c, yes_ask_sz, mid_c, spread_c, yes_bids_top5,
   yes_asks_top5}}, leg_sums_c, fedwatch: {...}}

leg_sums_c per event: mid_sum_c over the legs that have a mid, with
n_mid/n_total counts (a one-sided tail leg has no mid — the sum must
say so, not silently drop it), plus the bracket bid_sum_c (missing
bid = 0) <= ~100 <= ask_sum_c (missing ask = 100).

Legs are queried per event WITHOUT a status filter so post-decision
reads keep the October legs (with their settled status recorded)
instead of silently dropping them: every read in the H-033 window
(2026-10-22 baseline, Oct 27 refresh, Oct 28/29 post-decision) has
the identical shape. Read-only.
"""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from live_trade import client  # noqa: E402

EVENTS = ("KXFEDDECISION-26OCT", "KXFEDDECISION-26DEC")
MEETINGS = ("2026-10-28", "2026-12-09")
RESULTS = Path(__file__).resolve().parent / "results"


def top_of_book(c, ticker):
    """Executable top of book from orderbook_fp (lists are bids,
    ascending; best = last). YES ask = 1 - best NO bid. Cents + sizes,
    plus top-5 depth both sides (YES asks derived as 1 - NO bid)."""
    ob = c.get_orderbook(ticker).get("orderbook_fp") or {}
    yd = ob.get("yes_dollars") or []
    nd = ob.get("no_dollars") or []
    out = {"yes_bid_c": None, "yes_bid_sz": None,
           "yes_ask_c": None, "yes_ask_sz": None,
           "mid_c": None, "spread_c": None,
           "yes_bids_top5": [], "yes_asks_top5": []}
    if yd:
        out["yes_bid_c"] = round(float(yd[-1][0]) * 100, 2)
        out["yes_bid_sz"] = float(yd[-1][1])
        out["yes_bids_top5"] = [[round(float(p) * 100, 2), float(s)]
                                for p, s in yd[-5:]][::-1]
    if nd:
        out["yes_ask_c"] = round((1 - float(nd[-1][0])) * 100, 2)
        out["yes_ask_sz"] = float(nd[-1][1])
        out["yes_asks_top5"] = [[round((1 - float(p)) * 100, 2), float(s)]
                                for p, s in nd[-5:]][::-1]
    if out["yes_bid_c"] is not None and out["yes_ask_c"] is not None:
        out["mid_c"] = round((out["yes_bid_c"] + out["yes_ask_c"]) / 2, 2)
        out["spread_c"] = round(out["yes_ask_c"] - out["yes_bid_c"], 2)
    return out


def list_legs(c):
    legs = {}
    for event in EVENTS:
        resp = c.list_markets(event_ticker=event, limit=200)
        for m in resp.get("markets", []):
            legs[m["ticker"]] = (event, m.get("status"), m.get("result"))
    return legs


def fedwatch():
    """Per-meeting isolation: a failed/expired meeting must not take
    the other meeting's probabilities down with it. FedWatch is a
    flaky third-party scrape (CME resets, FRED outages) — errors are
    recorded in the snapshot, never raised."""
    from cme_fedwatch import get_probabilities
    meetings, errors, trade_date = {}, {}, None
    for date in MEETINGS:
        try:
            probs = get_probabilities(date)
            trade_date = probs.get("trade_date", trade_date)
            for m in probs.get("meetings", []):
                if m["date"] == date:
                    meetings[date] = m["probabilities"]
            if date not in meetings:
                errors[date] = "meeting absent from FedWatch response"
        except Exception as e:  # noqa: BLE001 - recorded in snapshot
            errors[date] = "%s: %s" % (type(e).__name__, str(e)[:200])
    out = {"trade_date": trade_date, "meetings": meetings}
    if errors:
        out["errors"] = errors
    return out


def leg_sums(legs):
    sums = {}
    for row in legs.values():
        s = sums.setdefault(row["event"], {"mid_sum_c": 0.0, "n_mid": 0,
                                           "n_total": 0, "bid_sum_c": 0.0,
                                           "ask_sum_c": 0.0})
        s["n_total"] += 1
        s["bid_sum_c"] += row["yes_bid_c"] or 0.0
        s["ask_sum_c"] += (row["yes_ask_c"] if row["yes_ask_c"] is not None
                           else 100.0)
        if row["mid_c"] is not None:
            s["mid_sum_c"] = round(s["mid_sum_c"] + row["mid_c"], 2)
            s["n_mid"] += 1
    for s in sums.values():
        s["bid_sum_c"] = round(s["bid_sum_c"], 2)
        s["ask_sum_c"] = round(s["ask_sum_c"], 2)
    return sums


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    ts = datetime.now(timezone.utc)
    c = client()
    legs = {}
    for ticker, (event, status, result) in sorted(list_legs(c).items()):
        row = {"event": event, "status": status, "result": result}
        row.update(top_of_book(c, ticker))
        legs[ticker] = row
    snap = {"ts_utc": ts.isoformat(), "legs": legs,
            "leg_sums_c": leg_sums(legs), "fedwatch": fedwatch()}
    out = Path(args.out) if args.out else (
        RESULTS / ("spr003_fomc_snapshot-%s.json"
                   % ts.strftime("%Y%m%dT%H%M%SZ")))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(snap, indent=1))
    print(json.dumps({"wrote": str(out), "legs": len(legs),
                      "leg_sums_c": snap["leg_sums_c"],
                      "fedwatch_trade_date": snap["fedwatch"]["trade_date"]}))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Paper-Kelly sizing for the Kalshi lab. MEASUREMENT ONLY.

Computes what fractional-Kelly sizing WOULD have prescribed for a trade and
logs it next to what was actually traded. The live book keeps the flat
$5/order sizing Vinny approved on 2026-10-02; Kelly is tracked, never traded
(decision 2026-10-07: keep Kelly paper-only until calibration scores land).

Math (binary market, price and prob in 0..1, p = P(YES)):
  buy YES at c:  f* = (p - c) / (1 - c)
  buy NO at d:   f* = ((1-p) - d) / (1 - d)
f* is the full-Kelly fraction of bankroll to wager. We log 1/3 Kelly, which
survives edge overstatement up to ~3x (a 3x-overstated edge at 1/3 Kelly is
exactly full Kelly on the true edge).

Reference bankroll is fixed at $100 (10000c) so the series stays comparable
as live P&L moves; it is NOT the live account balance.

Usage:
  kelly.py calc --fair 0.113 --market 0.214 --side no
  kelly.py log --thesis T-009 --ticker KXCPI-26OCT-T0.4 --side no \\
      --fair 0.113 --market 0.214 --actual-contracts 5 \\
      --actual-notional-cents 500 --note "trigger fired, stale nowcast, no add"
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
RESULTS = BASE / "results"
LEDGER = RESULTS / "paper_kelly.jsonl"

import math

BANKROLL_CENTS = 10_000  # $100 reference bankroll, fixed for comparability
KELLY_FRAC = 1 / 3       # fractional Kelly used for the paper reference


def taker_fee_prob(price_paid: float) -> float:
    """Kalshi per-contract taker fee in probability units (0..1)."""
    if price_paid <= 0 or price_paid >= 1:
        return 0.0
    return math.ceil(0.07 * price_paid * (1.0 - price_paid) * 100.0) / 100.0


def kelly_fraction(p_yes: float, yes_price: float, side: str,
                   include_fee: bool = True) -> float:
    """Full-Kelly fraction of bankroll to wager (net of Kalshi taker fee).
    p_yes and yes_price in 0..1."""
    if side == "yes":
        win_prob, price_paid = p_yes, yes_price
    elif side == "no":
        win_prob, price_paid = 1 - p_yes, 1 - yes_price
    else:
        raise ValueError("side must be 'yes' or 'no'")
    eff_cost = price_paid + (taker_fee_prob(price_paid) if include_fee else 0.0)
    if eff_cost >= 1:
        return 0.0
    return max(0.0, min((win_prob - eff_cost) / (1 - eff_cost), 1.0))


def edge_cents(p_yes: float, yes_price: float, side: str,
               include_fee: bool = True) -> float:
    price_paid = yes_price if side == "yes" else (1 - yes_price)
    raw = (p_yes - yes_price) * 100 if side == "yes" else ((1 - p_yes) - (1 - yes_price)) * 100
    fee_c = taker_fee_prob(price_paid) * 100 if include_fee else 0.0
    return raw - fee_c


def paper_size(p_yes: float, yes_price_cents: float, side: str,
               bankroll_cents: int = BANKROLL_CENTS,
               frac: float = KELLY_FRAC) -> dict:
    """1/3-Kelly paper size. Returns notional (cents) and whole contracts."""
    yes_price = yes_price_cents / 100.0
    full = kelly_fraction(p_yes, yes_price, side)
    notional = full * frac * bankroll_cents
    # round: 0.29*100 = 28.999999999999996 makes 100-x = 71.00000000000001,
    # and 142.0 // 71.00000000000001 = 1.0 (truncates a whole contract)
    price_paid_cents = round(
        yes_price_cents if side == "yes" else 100 - yes_price_cents, 4)
    contracts = int(round(notional, 4) // price_paid_cents) \
        if price_paid_cents > 0 else 0
    return {
        "kelly_full_frac": round(full, 4),
        "kelly_frac_used": round(frac, 4),
        "bankroll_cents": bankroll_cents,
        "paper_notional_cents": round(notional, 1),
        "paper_contracts": contracts,
    }


def cmd_calc(a):
    r = paper_size(a.fair, a.market * 100, a.side)
    ec = edge_cents(a.fair, a.market, a.side)
    paid = a.market * 100 if a.side == "yes" else (1 - a.market) * 100
    print(f"side={a.side} fair_yes={a.fair:.3f} yes_price={a.market:.3f} net_edge={ec:+.1f}c")
    print(f"full Kelly frac: {r['kelly_full_frac']:.3f} | "
          f"1/3 Kelly: ${r['paper_notional_cents']/100:.2f} "
          f"({r['paper_contracts']} contracts @ {paid:.1f}c)")


def cmd_log(a):
    r = paper_size(a.fair, a.market * 100, a.side)
    row = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "thesis": a.thesis,
        "ticker": a.ticker,
        "side": a.side,
        "fair_p_yes": round(a.fair, 4),
        "market_yes_price": round(a.market, 4),
        "edge_cents": round(edge_cents(a.fair, a.market, a.side), 1),
        **r,
        "actual_contracts": a.actual_contracts,
        "actual_notional_cents": a.actual_notional_cents,
        "note": a.note or "",
    }
    RESULTS.mkdir(exist_ok=True)
    with open(LEDGER, "a") as f:
        f.write(json.dumps(row) + "\n")
    print(json.dumps(row, indent=1))


def cmd_report(_a):
    if not LEDGER.exists():
        print("no paper_kelly.jsonl yet")
        return
    rows = [json.loads(l) for l in open(LEDGER) if l.strip()]
    print(f"{len(rows)} paper-Kelly rows")
    tot_paper = sum(r["paper_notional_cents"] for r in rows) / 100
    tot_actual = sum(r["actual_notional_cents"] for r in rows) / 100
    print(f"total 1/3-Kelly notional: ${tot_paper:.2f} | total actual: ${tot_actual:.2f}")
    for r in rows[-10:]:
        print(f"  {r['ts'][:10]} {r['thesis']} {r['ticker']} {r['side']}: "
              f"edge {r['edge_cents']:+.1f}c -> kelly {r['paper_contracts']}x "
              f"vs actual {r['actual_contracts']}x")



def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("calc")
    c.add_argument("--fair", type=float, required=True, help="P(YES) 0..1")
    c.add_argument("--market", type=float, required=True, help="YES price 0..1")
    c.add_argument("--side", choices=["yes", "no"], required=True)
    c.set_defaults(fn=cmd_calc)
    lg = sub.add_parser("log")
    lg.add_argument("--thesis", required=True)
    lg.add_argument("--ticker", required=True)
    lg.add_argument("--side", choices=["yes", "no"], required=True)
    lg.add_argument("--fair", type=float, required=True)
    lg.add_argument("--market", type=float, required=True)
    lg.add_argument("--actual-contracts", type=int, default=0)
    lg.add_argument("--actual-notional-cents", type=float, default=0)
    lg.add_argument("--note", default="")
    lg.set_defaults(fn=cmd_log)
    rp = sub.add_parser("report")
    rp.set_defaults(fn=cmd_report)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""hurdle.py — timeframe-adjusted edge thresholds.

A fixed cent threshold (e.g. 8c) ignores the time value of locked
capital: a 5c edge held 3 weeks beats an 8c edge held a year on
annualized expected return. New theses size their trigger off a hurdle
rate instead (methodology.md section 2c).

  required_edge = max(noise_floor, (price + fee) * hurdle * T / 365)

- hurdle: annualized expected-return hurdle, default 0.25 (25%).
  Demanding enough to cover model risk; tunable per thesis with a
  written justification.
- noise_floor: 2.0c. Below this it's model noise no matter how fast
  the turnaround — the formula alone would bless 0.5c edges on 2-day
  holds, which is not a trade.
- T: calendar days from entry to resolution/catalyst.

Caveat, stated honestly: annualizing assumes you can redeploy at the
same rate all year, which you can't — opportunities are lumpy. The
hurdle is a ranking and discipline device, not a compounding forecast.
It answers "is this edge worth the lockup?" not "what will we earn
this year?"

Usage:
  hurdle.py --demo     CA-gov worked example (93c vs 95c ask)
  hurdle.py --edge E --price P --fee F --days T [--hurdle H] [--floor C]
"""
import argparse
import sys

DEFAULT_HURDLE = 0.25
DEFAULT_FLOOR = 2.0


def required_edge_cents(price_c, fee_c, days_to_resolve,
                        hurdle=DEFAULT_HURDLE, floor=DEFAULT_FLOOR):
    """Minimum edge (cents/contract, net of fees) to clear the hurdle."""
    if days_to_resolve <= 0:
        return floor
    time_based = (price_c + fee_c) * hurdle * days_to_resolve / 365.0
    return max(floor, time_based)


def annualized_return(edge_cents, price_c, fee_c, days_to_resolve):
    """Simple annualized expected return on deployed capital."""
    deployed = price_c + fee_c
    if deployed <= 0 or days_to_resolve <= 0:
        return float("nan")
    return 365.0 * edge_cents / (deployed * days_to_resolve)


def evaluate(edge_cents, price_c, fee_c, days_to_resolve,
             hurdle=DEFAULT_HURDLE, floor=DEFAULT_FLOOR):
    req = required_edge_cents(price_c, fee_c, days_to_resolve, hurdle, floor)
    ann = annualized_return(edge_cents, price_c, fee_c, days_to_resolve)
    return {"edge_c": round(edge_cents, 2),
            "required_c": round(req, 2),
            "annualized": round(ann, 3),
            "hurdle": hurdle,
            "clears": edge_cents >= req}


def demo():
    # CA gov: model fair 98.8%, fee 1c, 22 days to Nov 3.
    for ask in (95, 93):
        edge = 98.8 - ask - 1.0
        r = evaluate(edge, ask, 1.0, 22)
        print(f"ask {ask}c: edge {r['edge_c']}c, required {r['required_c']}c, "
              f"annualized {r['annualized']:.0%}, clears={r['clears']}")
    # Contrast: 8c edge on a 50c contract held a full year.
    r = evaluate(8.0, 50, 1.0, 365)
    print(f"8c edge, 50c, 365d: required {r['required_c']}c, "
          f"annualized {r['annualized']:.0%}, clears={r['clears']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--edge", type=float)
    ap.add_argument("--price", type=float)
    ap.add_argument("--fee", type=float, default=1.0)
    ap.add_argument("--days", type=float)
    ap.add_argument("--hurdle", type=float, default=DEFAULT_HURDLE)
    ap.add_argument("--floor", type=float, default=DEFAULT_FLOOR)
    a = ap.parse_args()
    if a.demo or a.edge is None:
        return demo()
    if a.price is None or a.days is None:
        ap.error("--price and --days are required when --edge is specified")
    import json
    print(json.dumps(evaluate(a.edge, a.price, a.fee, a.days,
                              a.hurdle, a.floor), indent=1))


if __name__ == "__main__":
    main()

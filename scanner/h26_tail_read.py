"""H-026 day-0 baseline + daily tail read: Senate tail-lottery premium.

Model-implied tail probs (senate_model.py TRUE sim tails: raw simulate()
totals, rho=0.65, seed=7 — same params as the standing T-002 watch) vs
Kalshi RSENATESEATS-27 B45 (R<=44) / A57 (R>=58) YES mids.

B45 fair = P(Dem seats >= 56); A57 fair = P(Dem seats <= 42).
(simulate() returns Dem seat totals per its docstring.)

Read-only: no orders placed. Uses live_trade.client() (PROD).
Usage: python h26_tail_read.py   # -> results/h26_tail_reads.jsonl
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(BASE.parent))
from live_trade import client  # noqa: E402  (prod-only client)
import senate_model as sm  # noqa: E402


def best_bid(ob, side):
    """Best (highest) bid price in cents (float — Kalshi has sub-cent ticks).

    Kalshi v2 orderbook arrays are sorted ASCENDING by price, so the
    best bid is the max, not index [0]. Mirrors hypothesis_reads.book().
    """
    lvls = ob.get(side + "_dollars") or []
    px = [float(p) for p, q in lvls if p is not None and float(q or 0) > 0]
    return round(max(px) * 100, 2) if px else None


def mid(c, ticker):
    ob = (c.get_orderbook(ticker, depth=10) or {}).get("orderbook_fp") or {}
    bid = best_bid(ob, "yes")
    no_bid = best_bid(ob, "no")
    ask = round(100 - no_bid, 2) if no_bid is not None else None
    m = round((bid + ask) / 2, 2) if bid is not None and ask is not None else None
    return bid, ask, m


def main():
    c = client()
    probs, detail, missing = sm.assemble_probs()
    # A missing competitive state means the model is running on fallback
    # priors — the tail probs would be garbage. Fail loud, not silent.
    # (RuntimeError, not assert: asserts vanish under `python -O`.)
    if missing:
        raise RuntimeError(f"competitive states without market quotes: {missing}")
    totals = sm.simulate(probs, 0.65, seed=7)
    n = len(totals)
    if n == 0:
        raise RuntimeError("senate_model.simulate() returned no totals")
    model_b45 = sum(1 for s in totals if s >= 56) / n   # Dem>=56 <=> R<=44
    model_a57 = sum(1 for s in totals if s <= 42) / n   # Dem<=42 <=> R>=58
    row = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "rho": 0.65, "seed": 7, "n_sims": n,
        "missing_competitive": missing,
        "model_b45_c": model_b45 * 100,
        "model_a57_c": model_a57 * 100,
    }
    for leg, key in (("RSENATESEATS-27-B45", "b45"), ("RSENATESEATS-27-A57", "a57")):
        bid, ask, m = mid(c, leg)
        row[f"kalshi_{key}_bid"] = bid
        row[f"kalshi_{key}_ask"] = ask
        row[f"kalshi_{key}_mid"] = m
        row[f"premium_{key}_c"] = (round(m - row[f"model_{key}_c"], 2)
                                  if m is not None else None)
        prem = (f"{row[f'premium_{key}_c']:.2f}c" if m is not None
                else "n/a (one-sided)")
        print(f"{leg}: model {row[f'model_{key}_c']:.2f}c, Kalshi bid {bid} "
              f"ask {ask} mid {m}, premium {prem}")
    out_path = BASE / "results" / "h26_tail_reads.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "a") as f:
        f.write(json.dumps(row) + "\n")
    print("appended results/h26_tail_reads.jsonl")


if __name__ == "__main__":
    main()

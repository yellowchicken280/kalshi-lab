#!/usr/bin/env python3
"""H-027: Kalshi Senate-control market vs the RSENATESEATS-27 ladder.

Mechanical parity with the VP-tiebreak handled as an interval:
  P(R control) = P(R seats >= 51) + P(R seats = 50) * P(R VP | 50-50)
so the ladder implies an interval, not a point:
  ladder_lo = sum YES mids(E51..E57) + mid(A57)          [= P(R>=51)]
  ladder_hi = ladder_lo + mid(E50)                        [= P(R>=50)]
The CONTROLS-2026-R mid should sit inside [ladder_lo, ladder_hi].
Metric: signed interval violation (positive = control above the band,
negative = control below the band).

Fail-loud rules (Argon BLOCKER fix 2026-10-19): every leg must resolve
to a mid or an explicit zero-bid; any fetch error or doubly-empty book
voids the day's ladder read (ladder values None) instead of silently
dropping the leg. Deep-OTM legs with an empty YES side but a quoted NO
side are treated as YES bid 0.00 (explicit, flagged in zero_bid_legs).

Appends one row per run to results/h27_control_reads.jsonl.
Free (Kalshi API only).
"""
import json, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results" / "h27_control_reads.jsonl"

LO_LEGS = [f"RSENATESEATS-27-E{k}" for k in range(51, 58)] + ["RSENATESEATS-27-A57"]
E50 = "RSENATESEATS-27-E50"
CONTROL = "CONTROLS-2026-R"


def get_json(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab/1.0"})
    return json.load(urllib.request.urlopen(req, timeout=timeout))


def yes_mid(ticker):
    """Return (mid_cents|None, note, zero_bid_flag)."""
    try:
        # No depth param: full book (<=99 levels/side). A depth-truncated
        # read risks slicing off the best bids if the API truncates from
        # the wrong end of the ascending-sorted arrays.
        ob = get_json(
            f"https://api.elections.kalshi.com/trade-api/v2/markets/{ticker}/orderbook",
            timeout=30,
        )
    except Exception as e:
        return None, f"fetch error: {e}", False
    # Kalshi v2 orderbook arrays are sorted ASCENDING by price; dollar strings
    fp = ob.get("orderbook_fp") or {}
    yes = [(float(p), float(c)) for p, c in (fp.get("yes_dollars") or []) if float(c) > 0]
    no = [(float(p), float(c)) for p, c in (fp.get("no_dollars") or []) if float(c) > 0]
    if not yes and not no:
        return None, "empty book both sides", False
    if not yes:
        # Deep OTM: nobody bids YES, but the NO side is quoted -> YES ~ 0.
        # Require a TIGHT no-bid (>= 0.90): a stub no-bid like 0.01 would
        # otherwise fake a 49.5c mid. Anything looser is an illiquid
        # book, not a priced zero.
        best_no_bid = max(p for p, _ in no)
        if best_no_bid < 0.90:
            return None, f"no YES levels and stub no-bid {best_no_bid:.2f}", False
        mid = (0.0 + (1 - best_no_bid)) / 2
        return round(mid * 100, 2), f"zero YES bid / no-bid {best_no_bid:.2f}", True
    best_bid = max(p for p, _ in yes)
    if not no:
        return None, "no NO levels (one-sided book)", False
    best_no_bid = max(p for p, _ in no)
    # Spread guard: a stub or crossed/locked book is not a quote.
    # 50c here is pathological-only; real legs run ~1-2c.
    spread = (1 - best_no_bid) - best_bid
    if not (0 <= spread <= 0.50):
        return None, f"bad spread (bid {best_bid:.2f} / no-bid {best_no_bid:.2f})", False
    # YES ask ~= 1 - NO bid  =>  mid = (YES bid + (1 - NO bid)) / 2
    mid = (best_bid + (1 - best_no_bid)) / 2
    return round(mid * 100, 2), f"bid {best_bid:.2f} / no-bid {best_no_bid:.2f}", False


def main():
    ts = datetime.now(timezone.utc).isoformat()
    leg_mids, notes, zero_bid = {}, {}, []
    missing = []
    for t in LO_LEGS + [E50]:
        m, note, zb = yes_mid(t)
        leg_mids[t] = m
        notes[t] = note
        if zb:
            zero_bid.append(t)
        if m is None:
            missing.append(t)
        print(f"{t}: mid={m} ({note})")
    cm, cnote, czb = yes_mid(CONTROL)
    print(f"{CONTROL}: mid={cm} ({cnote})")

    row = {"ts": ts, "leg_mids": leg_mids, "leg_notes": notes,
           "zero_bid_legs": zero_bid, "control_R_mid": cm,
           "control_note": cnote, "control_zero_bid": czb,
           "ladder_lo": None, "ladder_hi": None,
           "violation_c": None}
    if not missing and cm is not None:
        lo = round(sum(leg_mids[t] for t in LO_LEGS), 2)
        hi = round(lo + leg_mids[E50], 2)
        if cm > hi:
            viol = round(cm - hi, 2)
        elif cm < lo:
            viol = round(cm - lo, 2)  # negative: control below the band
        else:
            viol = 0.0
        row.update(ladder_lo=lo, ladder_hi=hi, violation_c=viol)
        print(f"ladder interval [{lo}, {hi}]  control {cm}  violation {viol}")
    else:
        print(f"VOID day: missing legs {missing}; control quotable: {cm is not None}")

    OUT.parent.mkdir(exist_ok=True)
    with open(OUT, "a") as f:
        f.write(json.dumps(row) + "\n")
    print(f"appended {OUT}")


if __name__ == "__main__":
    main()

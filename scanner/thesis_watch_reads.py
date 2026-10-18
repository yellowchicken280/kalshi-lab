#!/usr/bin/env python3
"""thesis_watch_reads.py — one-shot prod quote reads + trigger evaluation for
the 2h thesis watch. Covers: KXCPI-26OCT ladder (T-009),
KXUSCPIYEAR 8-strike x 10-year cross-year screen (T-007), RSENATESEATS-27
ladder (T-002), CONTROLS-2026-D (T-001 ref), DHENRY-18356 (T-005).
Reads via live_trade.client() (prod). Prints a compact eval report and
optionally records calibration + paper-Kelly rows (--record).
"""
import argparse
import json
import math
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from live_trade import client as prod_client

SIGMA = 0.19


def _load_nowcast():
    # Freshness-checked by the watch (step 0); state file is the book of record.
    # Fail LOUDLY if unreadable — silently falling back to a hardcoded value
    # would price the CPI ladder and evaluate triggers against stale data.
    p = Path(__file__).resolve().parent / "results" / "nowcast_state.json"
    try:
        return float(json.loads(p.read_text())["cpi_mom"])
    except Exception as e:
        raise RuntimeError(f"nowcast_state.json unreadable at {p}: {e}") from e


def norm_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def t009_fair(k, nowcast=None):
    if nowcast is None:
        nowcast = _load_nowcast()
    # leg TK: YES iff rounded print >= K+0.1 -> P(X >= K+0.05)
    return norm_cdf((nowcast - (k + 0.05)) / SIGMA) * 100


def top(c, ticker):
    try:
        ob = c.get_orderbook(ticker, depth=10).get("orderbook_fp") or {}
        time.sleep(0.05)  # ~109 reads/run; don't burst the prod API

        def best(side):
            lvls = ob.get(side) or []
            px = [
                (float(p), float(q))
                for p, q in lvls
                if p is not None and float(q or 0) > 0
            ]
            if not px:
                return None, 0
            top_px = max(p for p, _ in px)
            # round to integer cents: 0.29*100 = 28.999... breaks sp<=5 filters
            return round(top_px * 100), sum(q for p, q in px if p == top_px)

        yb, yb_sz = best("yes_dollars")
        nb, nb_sz = best("no_dollars")
        ya = 100 - nb if nb is not None else None
        sp = (ya - yb) if (yb is not None and ya is not None) else None
        mid = (yb + ya) / 2 if (sp is not None and sp >= 0) else None
        return {
            "yb": yb,
            "ya": ya,
            "yb_sz": yb_sz,
            "nb_sz": nb_sz,
            "sp": sp,
            "mid": mid,
        }
    except Exception as e:
        return {"err": str(e)[:80]}


def run_reads():
    nowcast = _load_nowcast()
    c = prod_client()
    out = {
        "nowcast": nowcast,
        "sigma": SIGMA,
        "t009": {},
        "t007": {},
        "t002": {},
        "t001_ctrl": None,
        "t005": None,
    }

    # --- T-009: Oct CPI ladder ---
    legs = [
        ("-0.1", -0.1), ("0.0", 0.0), ("0.1", 0.1), ("0.2", 0.2), ("0.3", 0.3),
        ("0.4", 0.4), ("0.5", 0.5), ("0.6", 0.6), ("0.7", 0.7), ("0.8", 0.8),
        ("0.9", 0.9), ("1.0", 1.0),
    ]
    for sfx, k in legs:
        t = f"KXCPI-26OCT-T{sfx}"
        q = top(c, t)
        f = t009_fair(k, nowcast=nowcast)
        q["fair"] = round(f, 2)
        if q.get("mid") is not None and q["sp"] is not None:
            q["gap"] = round(abs(f - q["mid"]), 2)
            q["fire_a"] = bool(0 <= q["sp"] <= 5 and abs(f - q["mid"]) >= 8)
        out["t009"][t] = q

    # (b) inversion check: adjacent legs, mid should be non-increasing in K
    ordered = [f"KXCPI-26OCT-T{s}" for s, _ in legs]
    invs = []
    for a, b in zip(ordered, ordered[1:]):
        qa, qb = out["t009"][a], out["t009"][b]
        if qa.get("mid") is not None and qb.get("mid") is not None:
            inv = qa["mid"] - qb["mid"]
            if inv < -2:
                depth_ok = min(
                    qa.get("yb_sz", 0), qa.get("nb_sz", 0),
                    qb.get("yb_sz", 0), qb.get("nb_sz", 0),
                ) >= 50
                invs.append((a, b, round(inv, 2), depth_ok))
    out["t009_inversions"] = invs

    # --- T-007: cross-year screen, 8 strikes x 10 years ---
    strikes = ["0.5", "1.0", "1.5", "2.0", "2.5", "3.0", "3.5", "4.0"]
    years = list(range(28, 38))
    grid = {}
    for y in years:
        for s in strikes:
            t = f"KXUSCPIYEAR-{y:02d}FEB01-T{s}"
            grid[t] = top(c, t)
    out["t007"]["grid_n"] = len(grid)
    pairs = []
    for i in range(len(years) - 1):
        for s in strikes:
            ta = f"KXUSCPIYEAR-{years[i]:02d}FEB01-T{s}"
            tb = f"KXUSCPIYEAR-{years[i+1]:02d}FEB01-T{s}"
            qa, qb = grid[ta], grid[tb]
            if qa.get("mid") is not None and qb.get("mid") is not None:
                gap = abs(qa["mid"] - qb["mid"])
                if gap >= 10 and 0 <= qa["sp"] <= 25 and 0 <= qb["sp"] <= 25:
                    pairs.append({
                        "a": ta, "ma": round(qa["mid"], 2), "sa": qa["sp"],
                        "b": tb, "mb": round(qb["mid"], 2), "sb": qb["sp"],
                        "gap": round(gap, 2),
                        "ask_a_contra": grid[ta].get("nb_sz"),
                        "bid_a_contra": grid[ta].get("yb_sz"),
                        "ask_b_contra": grid[tb].get("nb_sz"),
                        "bid_b_contra": grid[tb].get("yb_sz"),
                    })
    out["t007"]["qualifying_pairs"] = pairs

    # --- T-002: senate ladder ---
    slegs = ["B45"] + [f"E{k}" for k in range(45, 58)] + ["A57"]
    for s in slegs:
        t = f"RSENATESEATS-27-{s}"
        out["t002"][t] = top(c, t)

    # --- T-001 ref + T-005 ---
    out["t001_ctrl"] = {"ticker": "CONTROLS-2026-D", **top(c, "CONTROLS-2026-D")}
    q5 = top(c, "KXNFLCAREERRSHYDS-DHENRY-18356")
    q5["fire"] = bool(
        q5.get("yb") is not None and q5["yb"] >= 30
        and q5.get("sp") is not None and 0 <= q5["sp"] <= 40
    )
    out["t005"] = q5

    print(json.dumps(out, indent=None))
    ts = datetime.now(timezone.utc).strftime("%Y%m%d-%H%MZ")
    res_dir = Path(__file__).resolve().parent / "results"
    res_dir.mkdir(parents=True, exist_ok=True)
    res = res_dir / f"watch-reads-{ts}.json"
    res.write_text(json.dumps(out, indent=1))
    print("WROTE", res, file=sys.stderr)
    return out, res


def main():
    ap = argparse.ArgumentParser(description="2h thesis watch quote reader & evaluator")
    ap.add_argument(
        "--record",
        action="store_true",
        help="Also upsert calibration and paper-Kelly rows via watch_batch",
    )
    ap.add_argument("--note", default="", help="Optional Kelly/watch log note")
    args = ap.parse_args()
    _, res_path = run_reads()
    if args.record:
        import watch_batch
        watch_batch.record_from_reads(res_path, note=args.note)


if __name__ == "__main__":
    main()

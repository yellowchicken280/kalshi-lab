#!/usr/bin/env python3
"""thesis_watch_reads.py — one-shot prod quote reads + trigger evaluation for
the 2h thesis watch (22:12 PT run). Covers: KXCPI-26OCT ladder (T-009),
KXUSCPIYEAR 8-strike x 10-year cross-year screen (T-007), RSENATESEATS-27
ladder (T-002), CONTROLS-2026-D (T-001 ref), DHENRY-18356 (T-005).
Reads via live_trade.client() (prod). Prints a compact eval report.
"""
import json, math, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from live_trade import client as prod_client

# T-009 prices the OCTOBER ladder only: its fair uses the October nowcast.
# October ended 2026-10-31, so the month-end nowcast is final: 0.2421,
# verified 2026-11-02 via `nowcast_watch.py show --month 2026-10` (the feed
# still serves the archived October chart). A pinned constant is correct
# here -- the value cannot move again before the ladder settles (~Nov 10).
# Do NOT re-point this at nowcast_state.json: after the Nov 1 rollover it
# holds November's nowcast (0.5415), which mispriced every Oct leg on the
# 2026-11-02 07:12 PT run (T0.3 fair printed 84.32 vs correct 28.51).
NOWCAST, SIGMA = 0.2421, 0.19

def norm_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))

def t009_fair(k):
    # leg TK: YES iff rounded print >= K+0.1 -> P(X >= K+0.05)
    return norm_cdf((NOWCAST - (k + 0.05)) / SIGMA) * 100

c = prod_client()

def top(ticker):
    try:
        ob = c.get_orderbook(ticker, depth=10).get("orderbook_fp") or {}
        time.sleep(0.05)  # ~109 reads/run; don't burst the prod API
        def best(side):
            lvls = ob.get(side) or []
            px = [(float(p), float(q)) for p, q in lvls if p is not None]
            if not px:
                return None, 0
            top_px = max(p for p, _ in px)
            # round to integer cents: 0.29*100 = 28.999... breaks sp<=5 filters
            return round(top_px * 100), sum(q for p, q in px if p == top_px)
        yb, yb_sz = best("yes_dollars")
        nb, nb_sz = best("no_dollars")
        ya = 100 - nb if nb is not None else None
        sp = (ya - yb) if (yb is not None and ya is not None) else None
        mid = (yb + ya) / 2 if sp is not None else None
        return {"yb": yb, "ya": ya, "yb_sz": yb_sz, "nb_sz": nb_sz,
                "sp": sp, "mid": mid}
    except Exception as e:
        return {"err": str(e)[:80]}

out = {"t009": {}, "t007": {}, "t002": {}, "t001_ctrl": None, "t005": None}

# --- T-009: Oct CPI ladder ---
legs = [("-0.1", -0.1), ("0.0", 0.0), ("0.1", 0.1), ("0.2", 0.2), ("0.3", 0.3),
        ("0.4", 0.4), ("0.5", 0.5), ("0.6", 0.6), ("0.7", 0.7), ("0.8", 0.8),
        ("0.9", 0.9), ("1.0", 1.0)]
fairs = {}
for sfx, k in legs:
    t = f"KXCPI-26OCT-T{sfx}"
    q = top(t)
    f = t009_fair(k)
    fairs[t] = f
    q["fair"] = round(f, 2)
    if q.get("mid") is not None and q["sp"] is not None:
        q["gap"] = round(abs(f - q["mid"]), 2)
        q["fire_a"] = bool(q["sp"] <= 5 and abs(f - q["mid"]) >= 8)
    out["t009"][t] = q
# (b) inversion check: adjacent legs, mid should be non-increasing in K
ordered = [f"KXCPI-26OCT-T{s}" for s, _ in legs]
invs = []
for a, b in zip(ordered, ordered[1:]):
    qa, qb = out["t009"][a], out["t009"][b]
    if qa.get("mid") is not None and qb.get("mid") is not None:
        inv = qa["mid"] - qb["mid"]
        if inv < -2:
            depth_ok = min(qa.get("yb_sz", 0), qa.get("nb_sz", 0),
                           qb.get("yb_sz", 0), qb.get("nb_sz", 0)) >= 50
            invs.append((a, b, round(inv, 2), depth_ok))
out["t009_inversions"] = invs

# --- T-007: cross-year screen, 8 strikes x 10 years ---
strikes = ["0.5", "1.0", "1.5", "2.0", "2.5", "3.0", "3.5", "4.0"]
years = list(range(28, 38))
grid = {}
for y in years:
    for s in strikes:
        t = f"KXUSCPIYEAR-{y:02d}FEB01-T{s}"
        grid[t] = top(t)
out["t007"]["grid_n"] = len(grid)
pairs = []
for i in range(len(years) - 1):
    for s in strikes:
        ta, tb = f"KXUSCPIYEAR-{years[i]:02d}FEB01-T{s}", f"KXUSCPIYEAR-{years[i+1]:02d}FEB01-T{s}"
        qa, qb = grid[ta], grid[tb]
        if qa.get("mid") is not None and qb.get("mid") is not None:
            gap = abs(qa["mid"] - qb["mid"])
            if gap >= 10 and qa["sp"] <= 25 and qb["sp"] <= 25:
                pairs.append({"a": ta, "ma": round(qa["mid"], 2), "sa": qa["sp"],
                              "b": tb, "mb": round(qb["mid"], 2), "sb": qb["sp"],
                              "gap": round(gap, 2),
                              "ask_b_contra": grid[tb].get("nb_sz")})
out["t007"]["qualifying_pairs"] = pairs

# --- T-002: senate ladder ---
slegs = ["B45"] + [f"E{k}" for k in range(45, 58)] + ["A57"]
for s in slegs:
    t = f"RSENATESEATS-27-{s}"
    out["t002"][t] = top(t)

# --- T-001 ref + T-005 ---
out["t001_ctrl"] = {"ticker": "CONTROLS-2026-D", **top("CONTROLS-2026-D")}
q5 = top("KXNFLCAREERRSHYDS-DHENRY-18356")
q5["fire"] = bool(q5.get("yb") is not None and q5["yb"] >= 30 and
                  q5.get("sp") is not None and q5["sp"] <= 40)
out["t005"] = q5

print(json.dumps(out, indent=None))
from datetime import datetime, timezone
ts = datetime.now(timezone.utc).strftime("%Y%m%d-%H%MZ")
res = Path(__file__).resolve().parent / "results" / f"watch-reads-{ts}.json"
res.write_text(json.dumps(out, indent=1))
print("WROTE", res, file=sys.stderr)

#!/usr/bin/env python3
"""H-035 day-1: Kalshi RSENATESEATS-27 exact-seat legs vs PMUS
scc-senate-gop-2026-11-03 legs (event 59842), matched strikes 46-52.

dev = Kalshi E-leg YES mid - PMUS leg BBO mid, per strike.
Predicts mean |dev| >= 2c; REJECT if <= 1c.
Appends one row per strike to results/h35_seats_xvenue.jsonl.
Free (Kalshi orderbook + PMUS keyless gateway /bbo).
"""
import json, sys, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results" / "h35_seats_xvenue.jsonl"
sys.path.insert(0, str(ROOT))
from pmus_pairs import pmus_bbo

STRIKES = list(range(46, 53))  # 46..52
KALSHI = {k: f"RSENATESEATS-27-E{k}" for k in STRIKES}
PMUS = {k: f"scc-senate-gop-2026-11-03-{k}" for k in STRIKES}


def get_json(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab/1.0"})
    return json.load(urllib.request.urlopen(req, timeout=timeout))


def kalshi_yes_mid(ticker):
    """Return (mid_cents|None, note) using the h27 leg-read convention."""
    try:
        ob = get_json(
            f"https://api.elections.kalshi.com/trade-api/v2/markets/{ticker}/orderbook",
            timeout=30)
    except Exception as e:
        return None, f"fetch error: {e}"
    fp = ob.get("orderbook_fp") or {}
    yes = [(float(p), float(c)) for p, c in (fp.get("yes_dollars") or []) if float(c) > 0]
    no = [(float(p), float(c)) for p, c in (fp.get("no_dollars") or []) if float(c) > 0]
    if not yes and not no:
        return None, "empty book both sides"
    if not yes:
        best_no_bid = max(p for p, _ in no)
        if best_no_bid < 0.90:
            return None, f"no YES levels and stub no-bid {best_no_bid:.2f}"
        mid = (0.0 + (1 - best_no_bid)) / 2
        return round(mid * 100, 2), f"zero YES bid / no-bid {best_no_bid:.2f}"
    best_bid = max(p for p, _ in yes)
    if not no:
        return None, "no NO levels (one-sided book)"
    best_no_bid = max(p for p, _ in no)
    spread = round((1 - best_no_bid) - best_bid, 4)
    if not (0 <= spread <= 0.50):
        return None, f"bad spread (bid {best_bid:.2f} / no-bid {best_no_bid:.2f})"
    mid = (best_bid + (1 - best_no_bid)) / 2
    return round(mid * 100, 2), f"bid {best_bid:.2f} / no-bid {best_no_bid:.2f}"


def main():
    ts = datetime.now(timezone.utc).isoformat()
    devs = []
    for k in STRIKES:
        km, knote = kalshi_yes_mid(KALSHI[k])
        try:
            pbid, pask = pmus_bbo(PMUS[k])
        except Exception as e:
            pbid, pask = None, None
            pnote = f"pmus bbo error: {e}"
        else:
            pnote = f"pmus bid {pbid} / ask {pask}"
        pmid = round((pbid + pask) / 2, 2) if (pbid is not None and pask is not None) else None
        dev = round(km - pmid, 2) if (km is not None and pmid is not None) else None
        if dev is not None:
            devs.append(abs(dev))
        row = {"ts": ts, "strike": k, "kalshi_ticker": KALSHI[k],
               "kalshi_mid_c": km, "kalshi_note": knote,
               "pmus_slug": PMUS[k], "pmus_bid_c": pbid, "pmus_ask_c": pask,
               "pmus_mid_c": pmid, "pmus_note": pnote, "dev_c": dev}
        OUT.parent.mkdir(exist_ok=True)
        with open(OUT, "a") as f:
            f.write(json.dumps(row) + "\n")
        print(f"E{k}: kalshi {km} ({knote}) | pmus {pmid} ({pnote}) -> dev {dev}")
    if devs:
        print(f"mean |dev| over {len(devs)} paired strikes: {round(sum(devs)/len(devs),2)}c")
    else:
        print("no paired strikes quotable")


if __name__ == "__main__":
    main()

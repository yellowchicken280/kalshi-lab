"""Polymarket margin-of-victory ladder analyzer.

Pulls a margin ladder (e.g. "Michigan Senate Election Margin of Victory")
from Polymarket's public Gamma API, extracts the market-implied margin
distribution, and compares it bucket-by-bucket against a poll-based normal
model under your choice of poll average, systematic bias, and polling
error. Also prints a bias-scenario sweep: how the implied win probability
moves as you dial systematic bias from -4 to +4.

Usage:
  python margin_ladder.py --query "Michigan Senate Election Margin of Victory" \\
      --for "El-Sayed" --poll-margin 2.5 --bias 0 --sd 4.0

  --for         reference candidate: margins expressed in THEIR points
                (positive = they win). Default: the market favorite.
  --poll-margin poll-average margin for the reference candidate (points).
  --bias        systematic polling bias toward the reference candidate
                (points). Positive = polls understate them.
  --sd          total polling error sd (points). ~4.0 for state races
                ~3 weeks out is a sane default.

No keys needed (public Gamma API). Read-only.
"""

import argparse
import json
import math
import re
import sys
import urllib.parse
import urllib.request

GAMMA = "https://gamma-api.polymarket.com"
UA = {"User-Agent": "kalshi-lab/1.0"}


def phi(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def fetch_ladder(query):
    url = GAMMA + "/public-search?q=" + urllib.parse.quote(query)
    req = urllib.request.Request(url, headers=UA)
    d = json.load(urllib.request.urlopen(req, timeout=30))
    evs = d if isinstance(d, list) else d.get("events", [])
    cands = [e for e in evs if "margin of victory" in e.get("title", "").lower()]
    if not cands:
        titles = [e.get("title", "")[:60] for e in evs[:6]]
        sys.exit(f"no margin-of-victory event found for {query!r}. "
                 f"top hits: {titles}")
    return cands[0]


def parse_bucket(title):
    """'Rogers 9-12%' -> ('Rogers', 9, 12); 'Rogers 12%+' -> ('Rogers', 12, None)."""
    m = re.match(r"^(.*?)\s+(\d+)(?:-(\d+))?%(\+)?$", title.strip())
    if not m:
        return None
    name, lo, hi, plus = m.group(1), int(m.group(2)), m.group(3), m.group(4)
    hi = int(hi) if hi else None
    if plus:
        hi = None  # open-ended
    return name.strip(), lo, hi


def signed_range(name, lo, hi, ref):
    """Express a bucket as (lo, hi) margin points for the reference candidate."""
    if name == ref:
        return lo, hi if hi is not None else float("inf")
    # other candidate's win -> negative margin for ref
    if hi is None:
        return float("-inf"), -lo
    return -hi, -lo


def fetch_kalshi_winprob(series, ref):
    """Kalshi win-leg mid for the reference candidate from the live orderbook.

    Returns (prob_0_1, bid_c, ask_c, ticker) or (None, note).
    Matches the leg by the reference candidate's surname in yes_sub_title.
    """
    url = ("https://api.elections.kalshi.com/trade-api/v2/markets"
           f"?series_ticker={series}&status=open&limit=100")
    req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab"})
    mkts = json.load(urllib.request.urlopen(req, timeout=20)).get("markets", [])
    surname = ref.split()[-1].lower()
    cands = [m for m in mkts if surname in m.get("yes_sub_title", "").lower()]
    if not cands:
        return None, f"no leg matching {ref!r} in series {series}"
    m = cands[0]
    tkr = m["ticker"]
    ob_url = f"https://api.elections.kalshi.com/trade-api/v2/markets/{tkr}/orderbook?depth=5"
    ob_req = urllib.request.Request(ob_url, headers={"User-Agent": "kalshi-lab"})
    fp = json.load(urllib.request.urlopen(ob_req, timeout=20)).get("orderbook_fp") or {}

    def best(side):
        px = [float(p) for p, q in (fp.get(side) or []) if p is not None and float(q or 0) > 0]
        return round(max(px) * 100) if px else None

    yb, nb = best("yes_dollars"), best("no_dollars")
    if yb is None or nb is None:
        return None, f"{tkr} has no two-sided quote right now"
    b, a = yb, 100 - nb
    return (b + a) / 200, b, a, tkr


def analyze(query, ref, poll_margin, bias, sd, kalshi_series=None):
    ev = fetch_ladder(query)
    print(f"Event: {ev.get('title')}")
    buckets = []
    for m in ev.get("markets", []):
        p = parse_bucket(m.get("groupItemTitle", ""))
        if not p:
            continue
        name, lo, hi = p
        bb, ba = m.get("bestBid"), m.get("bestAsk")
        if bb is None or ba is None:
            continue
        buckets.append({"name": name, "lo": lo, "hi": hi,
                        "bid": float(bb), "ask": float(ba)})
    if not buckets:
        sys.exit("no parseable buckets with two-sided quotes")
    names = sorted({b["name"] for b in buckets})
    if ref is None:
        # default: market favorite
        tot = {n: sum((b["bid"] + b["ask"]) / 2 for b in buckets if b["name"] == n)
               for n in names}
        ref = max(tot, key=tot.get)
    if ref not in names:
        sys.exit(f"reference {ref!r} not among {names}")
    print(f"Reference: {ref} (margins in {ref} points, + = {ref} wins)\n")

    rows = []
    for b in buckets:
        slo, shi = signed_range(b["name"], b["lo"], b["hi"], ref)
        mid = (b["bid"] + b["ask"]) / 2
        rows.append({**b, "slo": slo, "shi": shi, "mid": mid,
                     "spread": b["ask"] - b["bid"]})
    overround = sum(r["mid"] for r in rows)
    for r in rows:
        r["mkt_p"] = r["mid"] / overround

    # Sort rows by signed lower bound and close continuity gaps at midpoints
    # between adjacent discrete bucket labels (e.g. [1,4], [5,8] -> [0,4.5], [4.5,8.5])
    rows_sorted = sorted(rows, key=lambda r: (r["slo"], r["shi"]))
    n_rows = len(rows_sorted)
    cont_bounds = []
    for i, r in enumerate(rows_sorted):
        clo = float("-inf") if i == 0 else (rows_sorted[i - 1]["shi"] + r["slo"]) / 2.0
        chi = float("inf") if i == n_rows - 1 else (r["shi"] + rows_sorted[i + 1]["slo"]) / 2.0
        cont_bounds.append((clo, chi))

    mu = poll_margin + bias
    for r, (clo, chi) in zip(rows_sorted, cont_bounds):
        plo = 0.0 if clo == float("-inf") else phi((clo - mu) / sd)
        phi_ = 1.0 if chi == float("inf") else phi((chi - mu) / sd)
        r["model_p"] = max(phi_ - plo, 0.0)
        r["edge"] = r["model_p"] - r["mkt_p"]

    # market-implied stats
    win_p = sum(r["mkt_p"] for r in rows if r["slo"] >= 0)
    exp_m = sum(r["mkt_p"] * mid_pt(r) for r in rows)
    model_win = phi(mu / sd)


    print(f"Market overround (sum of mids): {overround:.3f}")
    print(f"Market-implied P({ref} wins): {win_p:.1%}   "
          f"expected margin: {exp_m:+.1f} pts")
    print(f"Model: poll {poll_margin:+.1f} + bias {bias:+.1f} = {mu:+.1f}, "
          f"sd {sd:.1f} -> P({ref} wins) {model_win:.1%}")
    if kalshi_series:
        k = fetch_kalshi_winprob(kalshi_series, ref)
        if k[0] is None:
            print(f"Kalshi [{kalshi_series}]: {k[1]}")
        else:
            kp, kb, ka, kt = k
            gap = win_p - kp
            flag = "  <-- CROSS-VENUE FLAG" if abs(gap) >= 0.05 else ""
            print(f"Kalshi {kt}: {kb}/{ka} -> P({ref}) {kp:.1%} | "
                  f"vs Poly ladder {win_p:.1%}: gap {gap:+.1%}{flag}")

    print(f"\n{'bucket':>16} {'mkt bid':>7} {'mkt ask':>7} {'mkt mid':>7} "
          f"{'model':>6} {'edge':>7}  flag")
    for r in sorted(rows, key=lambda r: r["slo"]):
        lo_s = "-inf" if r["slo"] == float("-inf") else f"{r['slo']:+d}"
        hi_s = "+inf" if r["shi"] == float("inf") else f"{r['shi']:+d}"
        label = f"{r['name'][:10]} {lo_s}/{hi_s}"
        flag = ""
        if abs(r["edge"]) >= 0.05 and r["spread"] <= 0.10:
            flag = "BUY" if r["edge"] > 0 else "FADE"
        elif abs(r["edge"]) >= 0.05:
            flag = "(wide)"
        print(f"{label:>16} {r['bid']:7.3f} {r['ask']:7.3f} {r['mid']:7.3f} "
              f"{r['model_p']:6.1%} {r['edge']:+7.1%}  {flag}")

    print(f"\nBias sweep: P({ref} wins) at sd={sd:.1f}, poll={poll_margin:+.1f}")
    for b in (-4, -2, 0, 2, 4):
        print(f"  bias {b:+d}: {phi((poll_margin + b) / sd):.1%}")


def mid_pt(r):
    lo, hi = r["slo"], r["shi"]
    if hi == float("inf"):
        return lo + 4
    if lo == float("-inf"):
        return hi - 4
    return (lo + hi) / 2


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--query", required=True)
    ap.add_argument("--for", dest="ref", default=None)
    ap.add_argument("--poll-margin", type=float, default=0.0)
    ap.add_argument("--bias", type=float, default=0.0)
    ap.add_argument("--sd", type=float, default=4.0)
    ap.add_argument("--kalshi-series", default=None,
                    help="e.g. SENATEMI: cross-check Kalshi win-leg vs "
                         "the Polymarket ladder-implied win prob")
    a = ap.parse_args()
    analyze(a.query, a.ref, a.poll_margin, a.bias, a.sd,
            kalshi_series=a.kalshi_series)

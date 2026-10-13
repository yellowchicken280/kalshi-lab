#!/usr/bin/env python3
"""ca_gov_polls.py — CA governor 2026 polling aggregate + win-prob model.

Feeds the CA Governor pair fundamental (fundamentals_map.json: pair-ca-gov).
Race: Xavier Becerra (D) vs Steve Hilton (R), general election Nov 3, 2026
(top-two primary already held in June).

v1 methodology (simple, honest):
- Curated general-election polls below, each with a source URL. Secondary
  compilation (news reports of pollster releases); prefer primary pollster
  feeds in v2.
- Two-way share via proportional undecided allocation; margin = B - H.
- Weights: sqrt(n) x recency x sponsor (independent 1.0, partisan 0.4).
  Recency half-life 21 days to Election Day.
- Win prob: P(Becerra wins) = Phi(margin / (2 * sigma)), sigma = 4.5pts
  (polling error + 3-week drift), with a sensitivity table.
- Reported with and without partisan (campaign-commissioned) polls.

Limitations: no house-effects model; undecided allocation is proportional
(IVP's own model breaks 2:1 for Becerra, which would widen margins);
secondary sources. This is a fundamental cross-check, not a thesis.

Usage: ca_gov_polls.py [--no-market]   (default also fetches live pair prices)
"""
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(BASE.parent))

ELECTION = datetime(2026, 11, 3, tzinfo=timezone.utc)
SIGMA = 4.5  # pts of vote-share sd: polling error + drift to election day
HALF_LIFE_DAYS = 21.0

# (pollster, sponsor, start, end, n, becerra%, hilton%, undecided%, url)
POLLS = [
    ("PPIC", "independent", "2026-09-04", "2026-09-10", 1745, 60.0, 38.0, 2.0,
     "https://www.ppic.org/publication/ppic-statewide-survey-californians-and-their-government-september-2026/"),
    ("Berkeley IGS", "independent", "2026-09-15", "2026-09-20", 4512, 58.0, 33.0, 9.0,
     "https://www.desertsun.com/story/news/politics/elections/2026/09/30/where-becerra-and-hilton-stand-in-polls-ahead-of-cnn-governor-debate/92028763007/"),
    ("Berkeley IGS", "independent", "2026-08-01", "2026-08-31", None, 55.0, 37.0, 8.0,
     "https://www.desertsun.com/story/news/politics/elections/2026/09/30/where-becerra-and-hilton-stand-in-polls-ahead-of-cnn-governor-debate/92028763007/"),
    ("Manhattan Institute", "independent", "2026-10-01", "2026-10-08", None, 55.0, 38.0, 7.0,
     "https://manhattan.institute/article/californias-contradictions-survey-analysis-of-2026-voter-preferences-statewide-and-in-los-angeles"),
    ("Independent Voter Project", "independent", "2026-10-01", "2026-10-05", None, 48.0, 38.0, 11.0,
     "https://www.desertsun.com/story/news/politics/elections/2026/10/05/becerra-leads-hilton-but-governor-race-may-be-tightening-poll-finds/92102112007/"),
    ("Wolfson (Hilton campaign)", "partisan-R", "2026-08-14", "2026-08-16", 912, 49.2, 41.0, 9.8,
     "https://www.desertsun.com/story/news/politics/elections/2026/09/30/where-becerra-and-hilton-stand-in-polls-ahead-of-cnn-governor-debate/92028763007/"),
    ("Wolfson (Hilton campaign)", "partisan-R", "2026-10-01", "2026-10-02", 1020, 45.7, 40.1, 14.1,
     "https://nypost.com/2026/10/04/us-news/xavier-becerras-lead-over-steve-hilton-shrinks-to-5-6-points-in-new-california-governor-poll/"),
]

PHI = lambda z: 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def two_way_margin(b, h):
    tot = b + h
    return 200.0 * b / tot - 100.0  # Becerra two-way margin in pts


def weight(n, end, sponsor):
    days_old = max(0.0, (ELECTION - datetime.fromisoformat(end).replace(
        tzinfo=timezone.utc)).days - (ELECTION - datetime.now(timezone.utc)).days)
    rec = 0.5 ** (days_old / HALF_LIFE_DAYS)
    size = math.sqrt(n) if n else 30.0
    spon = 0.4 if sponsor.startswith("partisan") else 1.0
    return size * rec * spon


def aggregate(include_partisan=True):
    num = den = 0.0
    rows = []
    for p in POLLS:
        pollster, sponsor, s, e, n, b, h, u, url = p
        if not include_partisan and sponsor.startswith("partisan"):
            continue
        m = two_way_margin(b, h)
        w = weight(n, e, sponsor)
        num += w * m
        den += w
        rows.append({"pollster": pollster, "sponsor": sponsor, "end": e,
                     "n": n, "becerra": b, "hilton": h, "undecided": u,
                     "two_way_margin": round(m, 1), "weight": round(w, 1)})
    return num / den, rows


def win_prob(margin, sigma=SIGMA):
    return PHI(margin / (2.0 * sigma))


def market_prices():
    out = {}
    try:
        from live_trade import client, top_of_book
        kc = client()
        yb, ya, _, _ = top_of_book(kc, "KXGOVCA-26-XBEC")
        out["kalshi_XBEC"] = {"bid": yb, "ask": ya}
    except Exception as e:
        out["kalshi_XBEC"] = {"error": str(e)[:80]}
    try:
        import urllib.request, urllib.parse
        url = ("https://gateway.polymarket.us/v1/markets/"
               + urllib.parse.quote("ewc-usgub-ca-2026-11-03-xavbec") + "/bbo")
        req = urllib.request.Request(url, headers={"Accept": "application/json",
                                                   "User-Agent": "kalshi-lab/1"})
        md = json.loads(urllib.request.urlopen(req, timeout=20).read()
                        .decode())["marketData"]
        out["pmus_xavbec"] = {"bid": round(float(md["bestBid"]["value"]) * 100),
                              "ask": round(float(md["bestAsk"]["value"]) * 100)}
    except Exception as e:
        out["pmus_xavbec"] = {"error": str(e)[:80]}
    return out


def main():
    with_market = "--no-market" not in sys.argv
    out = {"ts": datetime.now(timezone.utc).isoformat(), "model": "v1"}
    for label, incl in (("all_polls", True), ("no_partisan", False)):
        m, rows = aggregate(incl)
        sens = {f"sigma_{s}": round(100 * win_prob(m, s), 1)
                for s in (3.5, 4.5, 6.0)}
        out[label] = {"n_polls": len(rows),
                      "agg_two_way_margin": round(m, 1),
                      "p_becerra_wins_pct": round(100 * win_prob(m), 1),
                      "sensitivity": sens,
                      "polls": rows}
    if with_market:
        out["market"] = market_prices()
        k = out["market"].get("kalshi_XBEC", {})
        if k.get("ask"):
            out["vs_market"] = {
                "model_fair_pct": out["no_partisan"]["p_becerra_wins_pct"],
                "kalshi_ask_c": k["ask"],
                "gap_c": round(out["no_partisan"]["p_becerra_wins_pct"] - k["ask"], 1),
            }
    jpath = BASE / "results" / "ca_gov_fundamental.jsonl"
    with open(jpath, "a") as f:
        f.write(json.dumps(out) + "\n")

    a = out["all_polls"]
    n = out["no_partisan"]
    print(f"Aggregate two-way margin: {a['agg_two_way_margin']} pts "
          f"({a['n_polls']} polls); ex-partisan: {n['agg_two_way_margin']} pts "
          f"({n['n_polls']} polls)")
    print(f"P(Becerra wins): {a['p_becerra_wins_pct']}% all / "
          f"{n['p_becerra_wins_pct']}% ex-partisan "
          f"(sigma 3.5/4.5/6.0: {n['sensitivity']})")
    if "vs_market" in out:
        v = out["vs_market"]
        print(f"Market: Kalshi XBEC ask {v['kalshi_ask_c']}c vs model "
              f"{v['model_fair_pct']}% -> gap {v['gap_c']:+.1f}c "
              f"(+ = model richer than market)")
    print(f"logged -> {jpath}")


if __name__ == "__main__":
    main()

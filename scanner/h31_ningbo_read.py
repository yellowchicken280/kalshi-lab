#!/usr/bin/env python3
"""H-031 day-N read: Ningbo Open home-nation premium, Polymarket vs Kalshi.

dev = PM outcome price - Kalshi YES mid, per player leg.
Splits legs by player nationality (Chinese vs non-Chinese).
Free: Kalshi API + Polymarket Gamma public API.
Appends to results/h31_ningbo.jsonl. Fail-loud on fetch errors.
"""
import datetime
import json
import sys
import time
import urllib.parse
import urllib.request

CHINESE_RAW = {"Guo Hanyu", "Yuan Yue", "Wang Xinyu", "Wang Yafan",
               "Bai Zhuoxuan", "Xiyu Wang", "Ma Yexin", "Zhu Lin", "Zhang Shuai",
               "Zheng Qinwen", "Wei Sijia"}


def norm(name):
    """Order-insensitive name key: 'Yuan Yue' and 'Yue Yuan' -> 'yue yuan'."""
    return " ".join(sorted(str(name).lower().split()))


CHINESE = {norm(n) for n in CHINESE_RAW}
CHINESE_LAST = {"guo", "yuan", "wang", "bai", "ma", "zhu", "zhang",
                "zheng", "wei"}


def is_chinese(name):
    """Full-name match OR family-name-token match (robust to
    last-name-only venue listings). Tokens are alphabetically sorted
    by norm(), so the family name is matched as ANY token, not
    toks[-1]; single-char initials are dropped."""
    n = norm(name)
    toks = [t for t in n.split() if len(t) > 1]
    return n in CHINESE or any(t in CHINESE_LAST for t in toks)

UA = {"User-Agent": "kalshi-lab/1.0"}
KALSHI = "https://api.elections.kalshi.com/trade-api/v2"


def get(url, timeout=30):
    req = urllib.request.Request(url, headers=UA)
    return json.load(urllib.request.urlopen(req, timeout=timeout))


def gamma_ningbo():
    # /public-search paginates via &page= (dict shape {'events': [...]}).
    seen = {}
    for page in range(1, 6):
        data = get("https://gamma-api.polymarket.com/public-search?q=Ningbo"
                   + (f"&page={page}" if page > 1 else ""))
        evs = data if isinstance(data, list) else data.get("events", [])
        if not evs:
            break
        for e in evs:
            t = e.get("title") or ""
            # "Ningbo Open" (tennis) only — the raw q=Ningbo search also
            # catches e.g. CBA basketball's Ningbo Rockets.
            if "Ningbo Open" in t and e.get("slug"):
                seen[e["slug"]] = e
        time.sleep(1)  # don't burst-trip the rate limiter (429s seen)
    return seen


def kalshi_ningbo():
    out, cursor = [], None
    while True:
        url = (f"{KALSHI}/markets?series_ticker=KXWTAMATCH&limit=200"
               f"&status=open" + (f"&cursor={cursor}" if cursor else ""))
        d = get(url)
        for m in d.get("markets", []):
            if "ningbo" in (m.get("rules_primary") or "").lower():
                out.append(m)
        cursor = d.get("cursor")
        if not cursor:
            break
    return out


def kalshi_mid_spread(c, ticker):
    """Canonical orderbook_fp parse: YES/NO lists are BIDS ascending;
    best bid = last element; YES ask = 1 - best NO bid. (AGENTS.md)
    Returns (mid, spread_c) or (None, None) if not two-sided."""
    ob = c.get_orderbook(ticker, depth=10).get("orderbook_fp", {}) or {}

    def best_bid(key):
        lvls = [(float(p), float(q)) for p, q in (ob.get(key) or [])
                if p is not None and float(q or 0) > 0]
        return max((p for p, _ in lvls), default=None)

    yb, nb = best_bid("yes_dollars"), best_bid("no_dollars")
    if yb is None or nb is None:
        return None, None
    mid, spread = (yb + (1.0 - nb)) / 2.0, ((1.0 - nb) - yb) * 100
    return mid, spread


def main():
    sys.path.insert(0, ".")
    from live_trade import client  # prod-only client
    c = client()

    gamma = gamma_ningbo()
    kalshi = kalshi_ningbo()
    print(f"gamma Ningbo events: {len(gamma)}; kalshi Ningbo markets: {len(kalshi)}",
          file=sys.stderr)

    # index kalshi legs by EVENT: both players must match the gamma
    # event's two outcomes, and the event dates must agree within 2 days.
    # (Argon BLOCKER: name-only cand[0] could pair different rounds.)
    now = datetime.datetime.now(datetime.timezone.utc)
    kalshi_events = {}
    for m in kalshi:
        p = norm(m.get("yes_sub_title") or "")
        if not p:
            continue
        ev = kalshi_events.setdefault(m["event_ticker"],
                                      {"players": {}, "occurrence": None})
        ev["players"][p] = m["ticker"]
        occ = m.get("occurrence_datetime") or m.get("expected_expiration_time")
        if occ:
            try:
                ev["occurrence"] = datetime.datetime.fromisoformat(
                    occ.replace("Z", "+00:00"))
            except Exception:
                pass

    day = now.date().isoformat()
    rows = []
    for slug, e in gamma.items():
        # liveness: only upcoming matches (startTime in the future),
        # and neither the event nor the market closed.
        try:
            st = datetime.datetime.fromisoformat(
                (e.get("startTime") or "").replace("Z", "+00:00"))
        except Exception:
            st = None
        if st is None or st <= now or e.get("closed"):
            continue
        mkts = e.get("markets") or []
        if not mkts:
            ev = get("https://gamma-api.polymarket.com/events?slug="
                     + urllib.parse.quote(slug))
            ev = ev[0] if isinstance(ev, list) and ev else {}
            mkts = ev.get("markets") or []
        # main match-winner market only: question == event title;
        # PM book must be genuinely quoted — outcomePrices falls back
        # to last-trade on illiquid books (Argon BLOCKER). Gate on a
        # real two-sided book: 0 < bid <= ask < 1, spread <= 5c.
        title = (e.get("title") or "").strip()

        def pm_quoted(m):
            try:
                bb, ba = float(m.get("bestBid")), float(m.get("bestAsk"))
            except (TypeError, ValueError):
                return False
            return 0.0 < bb <= ba < 1.0 and (ba - bb) <= 0.05

        mk = next((m for m in mkts
                   if (m.get("question") or "").strip() == title
                   and not m.get("closed") and pm_quoted(m)), None)
        if mk is None:
            continue
        # PM mid from the BBO, not outcomePrices: the display price is
        # the last trade (biased up to ±2.5c inside the 5c spread gate),
        # while the Kalshi side is measured at the BBO mid (Argon v4).
        # The market is binary on outs[0]: mid_A = (bb+ba)/2,
        # mid_B = 1 - mid_A.
        bb, ba = float(mk["bestBid"]), float(mk["bestAsk"])
        pm_spread_c = round((ba - bb) * 100, 2)
        pm_mids = [(bb + ba) / 2.0, 1.0 - (bb + ba) / 2.0]
        outs = mk.get("outcomes") or []
        if isinstance(outs, str):  # Gamma sometimes returns repr-strings
            try:
                outs = json.loads(outs)
            except Exception:
                outs = []
        if len(outs) != 2:  # binary match market only
            continue
        # event-level pairing: gamma's two outcomes must equal the
        # kalshi event's two players (order-insensitive), and the event
        # dates must agree within 2 days (Kalshi occurrence_datetimes
        # go stale when matches are rescheduled — seen 2026-10-21:
        # three Ningbo events still carried the original Oct 21
        # 08:00Z occurrence while Gamma had them at Oct 22 05:00–11:00Z).
        gout = {norm(o) for o in outs}
        kev = None
        for v in kalshi_events.values():
            if set(v["players"]) != gout:
                continue
            occ = v["occurrence"]
            if occ is None or st is None:
                continue
            if abs((st.date() - occ.date()).days) <= 2:
                kev = v
                break
        for out, pm_mid in zip(outs, pm_mids):
            out_n = norm(out)
            row = {"day": day, "gamma_slug": slug,
                   "gamma_title": e.get("title"), "player": str(out).strip(),
                   "pm_price": round(pm_mid, 4), "pm_spread_c": pm_spread_c,
                   "is_chinese": is_chinese(out),
                   "kalshi_ticker": None, "kalshi_mid": None, "dev_c": None}
            if kev is not None:
                ticker = kev["players"][out_n]
                row["kalshi_ticker"] = ticker
                mid, spread = kalshi_mid_spread(c, ticker)
                # stub-book gate: skip legs with >5c spreads
                if mid is not None and spread is not None and spread <= 5.0:
                    row["kalshi_mid"] = round(mid, 4)
                    row["kalshi_spread_c"] = round(spread, 2)
                    row["dev_c"] = round((pm_mid - mid) * 100, 2)
            rows.append(row)

    with open("results/h31_ningbo.jsonl", "a") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")

    # Match-level classification on ALL rows (not just paired):
    # the Kalshi spread gate is per-leg, so a match with one gated
    # leg must not be reclassified by its surviving leg (Argon v6).
    # Treatment = Chinese leg's dev in exactly-one-Chinese matches
    # (leg must be paired); control = mean |dev| over paired legs in
    # zero-Chinese matches (both legs must be paired); CN-vs-CN
    # matches excluded.
    by_match = {}
    for r in rows:
        by_match.setdefault(r["gamma_slug"], []).append(r)
    ch, nc = [], []
    for legs in by_match.values():
        n_cn = sum(1 for r in legs if r["is_chinese"])
        devs = [r["dev_c"] for r in legs if r["dev_c"] is not None]
        if n_cn == 1:
            d = next((r["dev_c"] for r in legs
                      if r["is_chinese"] and r["dev_c"] is not None), None)
            if d is not None:
                ch.append(d)
        elif n_cn == 0 and len(devs) == len(legs) and devs:
            nc.append(sum(abs(d) for d in devs) / len(devs))
    n_paired_matches = sum(1 for legs in by_match.values()
                           if any(r["dev_c"] is not None for r in legs))
    paired = [r for r in rows if r["dev_c"] is not None]

    def mean(x):
        return sum(x) / len(x) if x else float("nan")
    print(f"matches: {len(ch)} with a Chinese player, "
          f"{len(nc)} all-non-Chinese (fully paired)")
    print(f"Chinese legs: n={len(ch)} mean dev {mean(ch):+.2f}c  (predicts >=+2c)")
    print(f"non-Chinese matches: n={len(nc)} mean |dev| {mean(nc):.2f}c  (predicts <=1c)")
    for r in paired:
        tag = "CN" if r["is_chinese"] else "  "
        km = f"{r['kalshi_mid'] * 100:5.1f}" if r["kalshi_mid"] is not None else "  ---"
        print(f"  {tag} {r['player'][:22]:24s} PM {r['pm_price'] * 100:5.1f} "
              f"Kalshi {km} dev {r['dev_c']:+.2f}c")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""market_find.py — THE sanctioned existence check for Kalshi-lab markets.

Queries scanner/results/market_index.json (built by market_index.py from
FULL venue enumeration, never from search or hand registries).

Rules of use (2026-10-22 overhaul):
  * A match prints with venue + identifiers + the index's age.
  * NO match prints "NOT FOUND in index as of <build time>" — that is NOT
    proof a market does not exist. Refresh the index or probe the venue
    live (--live, or a direct per-ticker read) before saying so.

  market_find.py "senate seats 48 republican"
  market_find.py "world series" --venue pmus
  market_find.py RSENATESEATS-27-E48 --live

Fuzzy matching: case/punctuation-insensitive; party synonyms
(gop<->republican, dem<->democrat/democratic); bare numbers match as whole
tokens (a "48" query boosts the 48 leg, not 148/480).
--live fetches current BBO for the top matches: PMUS via the public
gateway /v1/markets/{slug}/bbo, Kalshi via live_trade.client() orderbook
(prod through the CA egress tunnel; clear error if the tunnel is down).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # for `from live_trade import client`
INDEX = HERE / "results" / "market_index.json"
PMUS = "https://gateway.polymarket.us"

SYNONYMS = {
    "gop": {"gop", "republican", "republicans"},
    "republican": {"gop", "republican", "republicans"},
    "republicans": {"gop", "republican", "republicans"},
    "dem": {"dem", "dems", "democrat", "democrats", "democratic"},
    "dems": {"dem", "dems", "democrat", "democrats", "democratic"},
    "democrat": {"dem", "dems", "democrat", "democrats", "democratic"},
    "democrats": {"dem", "dems", "democrat", "democrats", "democratic"},
    "democratic": {"dem", "dems", "democrat", "democrats", "democratic"},
    # venues label outrights interchangeably: "World Series Champion" (PMUS)
    # vs "World Series Winner" (Kalshi), "Super Bowl Champion" vs "Winner"
    "champion": {"champion", "champions", "winner", "winners"},
    "champions": {"champion", "champions", "winner", "winners"},
    "winner": {"winner", "winners", "champion", "champions"},
    "winners": {"winner", "winners", "champion", "champions"},
}


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def tokens(s: str) -> list[str]:
    return norm(s).split()


def expand(tok: str) -> set[str]:
    out = set(SYNONYMS.get(tok, {tok}))
    # light plural handling: control<->controls, seat<->seats
    for t in list(out):
        out.add(t + "s")
        if t.endswith("s") and len(t) > 3:
            out.add(t[:-1])
    return out


def haystack(rec: dict) -> str:
    return norm(" ".join(str(rec.get(k) or "") for k in
                         ("event_title", "question", "label", "event_slug",
                          "market", "desc")))


def score(rec: dict, q_norm: str, q_tokens: list[str],
          q_exp: list[set]) -> float:
    """q_exp: precomputed expand() sets, parallel to q_tokens."""
    if not q_norm:
        return 0.0
    hay = haystack(rec)
    hay_tok = set(hay.split())
    mkt_compact = norm(rec.get("market") or "").replace(" ", "")
    q_compact = q_norm.replace(" ", "")
    s = 0.0
    # Ticker-level signals are computed FIRST: the coverage gate below
    # must never veto an exact/fragment ticker hit (a fragment query like
    # SENATESEATS whole-token-matches nothing, yet is a precise search).
    exact = bool(q_compact) and mkt_compact == q_compact
    fragment = bool(q_compact) and len(q_compact) >= 4 \
        and q_compact in mkt_compact
    if exact:
        s += 500
    elif q_norm and q_norm in hay:
        s += 120
    if fragment:
        s += 200
    matched = 0
    for t, ex in zip(q_tokens, q_exp):
        # a long token may match inside the compact ticker instead of as
        # a whole word (query "SENATESEATS 48" vs ticker RSENATESEATS-27-E48)
        if (ex & hay_tok) or (len(t) >= 4 and t in mkt_compact):
            matched += 1
            s += 30
            if t.isdigit():
                s += 40  # numeric token present as a whole token
        elif t.isdigit():
            s -= 25  # a number was asked for and this record lacks it
    if q_exp and matched / len(q_exp) < 0.6 \
            and not (exact or fragment):
        return 0.0
    if len(q_tokens) >= 2 and matched == len(q_tokens):
        s += 40  # every query word present somewhere (any order/phrasing)
    # all query tokens inside the event title alone = the market IS this
    title_tok = set(tokens(rec.get("event_title") or ""))
    if q_exp and all(ex & title_tok for ex in q_exp):
        s += 80
    # combo/parlay wrappers embed plain-market phrases as components and
    # bury the real market; bury them instead unless the query asks.
    if "combo" not in q_tokens and ("combo" in norm(rec.get("market") or "")
                                    or "combo" in norm(rec.get("event_title")
                                                       or "")):
        s -= 150
    if rec.get("kind") == "market":
        s += 5
    return s


def fetch_pmus_bbo(slug: str) -> str:
    url = f"{PMUS}/v1/markets/{slug}/bbo"
    last = None
    for i in range(4):
        try:
            req = urllib.request.Request(url, headers={
                "User-Agent": "pmus-lab/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                d = json.load(r)["marketData"]
            bid = (d.get("bestBid") or {}).get("value")
            ask = (d.get("bestAsk") or {}).get("value")
            return (f"bid {bid} / ask {ask} "
                    f"(bidSz {d.get('bidShares')}, askSz {d.get('askShares')})")
        except Exception as e:
            last = e
            time.sleep(1.5 * (i + 1))
    return f"BBO fetch failed: {last!r}"


_KALSHI_CLIENT = None


def fetch_kalshi_book(ticker: str) -> str:
    global _KALSHI_CLIENT
    try:
        if _KALSHI_CLIENT is None:
            from live_trade import client
            _KALSHI_CLIENT = client()
        ob = _KALSHI_CLIENT.get_orderbook(ticker)["orderbook_fp"]
        yb = ob["yes_dollars"][-1] if ob["yes_dollars"] else None
        nb = ob["no_dollars"][-1] if ob["no_dollars"] else None
        if not yb and not nb:
            return "empty book"
        yes_bid = float(yb[0]) if yb else None
        yes_ask = round(1 - float(nb[0]), 4) if nb else None
        return (f"YES bid {yes_bid} x {yb[1] if yb else 0} / "
                f"YES ask {yes_ask} (implied by NO bid {nb[0] if nb else '-'})")
    except Exception as e:
        return f"book fetch failed: {e}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("query")
    ap.add_argument("--venue", choices=["pmus", "kalshi"])
    ap.add_argument("--limit", type=int, default=30)
    ap.add_argument("--per-event", type=int, default=8,
                    help="max records shown per event (0 = no cap); a "
                         "30-leg outright event must not bury other venues")
    ap.add_argument("--live", action="store_true",
                    help="fetch live BBO for the top matches")
    ap.add_argument("--live-limit", type=int, default=5)
    a = ap.parse_args()

    if not INDEX.exists():
        print(f"index missing: {INDEX} — run market_index.py first",
              file=sys.stderr)
        return 2
    blob = json.loads(INDEX.read_text())
    meta = blob.get("meta", {})
    gen = meta.get("generated_at")
    venues_meta = meta.get("venues", {})

    def _age_h(ts):
        if not ts:
            return None
        try:
            import calendar
            gt = time.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")
            return (time.time() - calendar.timegm(gt)) / 3600.0
        except Exception:
            return None

    # Freshness is PER VENUE: a resume or single-venue run restamps the
    # write time but must not make the other venue's older data look new.
    venue_ts = {v: (i.get("fetched_at") or gen)
                for v, i in venues_meta.items()}
    for v in venues_meta:
        if not venues_meta[v].get("fetched_at"):
            # legacy index without per-venue stamps: fall back to the
            # oldest record timestamp actually in the file for that venue
            rec_ts = [r.get("fetched_at") for r in blob.get("records", [])
                      if r.get("venue") == v and r.get("fetched_at")]
            if rec_ts:
                venue_ts[v] = min(rec_ts)
    oldest_ts = min(venue_ts.values()) if venue_ts else gen
    oldest_age = _age_h(oldest_ts)
    parts = []
    for v, i in venues_meta.items():
        ah = _age_h(venue_ts[v])
        parts.append(
            f"{v}={i.get('markets', i.get('series', '?'))} mkts"
            f"{'' if i.get('complete', True) else ' INCOMPLETE'}"
            f" (data {venue_ts[v]}, {ah:.1f}h old)"
            if ah is not None else
            f"{v}={i.get('markets', '?')} mkts (data age unknown)")
    print(f"index written {gen}; " + "; ".join(parts))
    if oldest_age is not None and oldest_age > 24:
        print("WARNING: oldest venue data is >24h old — refresh before "
              "relying on absence.")

    q_norm = norm(a.query)
    q_tokens = tokens(a.query)
    if not q_tokens:
        print("empty query — nothing to search for.")
        return 2
    q_exp = [expand(t) for t in q_tokens]
    scored = []
    for rec in blob.get("records", []):
        if a.venue and rec.get("venue") != a.venue:
            continue
        sc = score(rec, q_norm, q_tokens, q_exp)
        if sc > 0:
            scored.append((sc, rec))
    scored.sort(key=lambda x: -x[0])

    if not scored:
        print(f'NOT FOUND in index (oldest venue data as of {oldest_ts}) '
              f'for query "{a.query}". This is not proof the market does '
              "not exist — refresh the index (market_index.py) or probe "
              "the venue directly.")
        return 3

    print(f'{len(scored)} match(es), top {min(a.limit, len(scored))}:')
    live_done = 0
    shown = 0
    per_event: dict = {}
    for sc, rec in scored:
        if shown >= a.limit:
            break
        key = (rec["venue"], rec.get("event_slug") or rec.get("event_id"))
        if a.per_event and per_event.get(key, 0) >= a.per_event:
            continue
        per_event[key] = per_event.get(key, 0) + 1
        shown += 1
        print(f"  [{rec['venue']}/{rec['kind']}] {rec.get('market')}  "
              f"<- {rec.get('event_title')} :: {rec.get('label')} "
              f"(event {rec.get('event_id')}, ends {rec.get('end_date')})")
        if a.live and rec.get("kind") == "market" and live_done < a.live_limit:
            live_done += 1
            if rec["venue"] == "pmus":
                print(f"      live BBO: {fetch_pmus_bbo(rec['market'])}")
            else:
                print(f"      live book: {fetch_kalshi_book(rec['market'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Cross-venue fair-value check: Kalshi game markets vs devigged sportsbook consensus.

Idea: sportsbooks (esp. Pinnacle) are the sharpest pricing signal in sports. Devig
their moneylines into true probabilities, average across books -> consensus fair value.
If a Kalshi game contract trades far from consensus (beyond fees), that's a mechanical
mispricing worth flagging — no sports model needed.

Cost control: The Odds API free tier is 500 req/mo. This script pages Kalshi's PUBLIC
endpoints first (free, unlimited); it only calls The Odds API when Kalshi actually
lists game markets to compare against. No overlapping games -> 0 credits spent.

Usage: ../.venv/bin/python odds_compare.py
"""
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

from clv_tracker import TEAMS as NFL_TEAMS

KALSHI = "https://api.elections.kalshi.com"
ODDS = "https://api.the-odds-api.com"
KEY_PATH = Path.home() / ".kalshi" / "odds_api_key"
RESULTS = Path(__file__).parent / "results"
SLEEP = 0.25
FLAG_THRESHOLD_CENTS = 6.0  # flag deviations beyond fees + noise


def american_to_prob(o):
    o = float(o)
    if o > 0:
        return 100.0 / (o + 100.0)
    return abs(o) / (abs(o) + 100.0)


def devig_consensus(game):
    """Average devigged home-win probability across bookmakers."""
    probs = []
    for bm in game.get("bookmakers", []):
        for m in bm.get("markets", []):
            if m.get("key") != "h2h":
                continue
            outs = {o["name"]: o["price"] for o in m.get("outcomes", [])}
            if len(outs) != 2:
                continue
            raw = {k: american_to_prob(v) for k, v in outs.items()}
            total = sum(raw.values())
            if total <= 0:
                continue
            # home team fair prob
            home = game.get("home_team")
            if home in raw:
                probs.append(raw[home] / total)
    if not probs:
        return None
    return sum(probs) / len(probs)


def nickname(team):
    return team.split()[-1].lower()


def kalshi_game_markets():
    """Fetch NFL game markets directly via series_ticker.

    (Old approach title-matched the first 4000 open markets, which are all
    short-duration/parlay junk in a 5M+ universe — it never reached the
    sports books. Direct series probing works fine per-series.)
    """
    found = []
    cursor = None
    for _ in range(10):  # KXNFLGAME slate is small; 10 pages is plenty
        params = {"status": "open", "series_ticker": "KXNFLGAME", "limit": 1000}
        if cursor:
            params["cursor"] = cursor
        d = requests.get(f"{KALSHI}/trade-api/v2/markets", params=params, timeout=20).json()
        found.extend(d.get("markets", []))
        cursor = d.get("cursor")
        time.sleep(SLEEP)
        if not cursor:
            break
    return found


def main():
    RESULTS.mkdir(exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    games = kalshi_game_markets()
    print(f"Kalshi game-like markets found: {len(games)}")
    if not games:
        print("No game markets listed right now (they list closer to game time). 0 Odds API credits spent.")
        return

    key = KEY_PATH.read_text().strip()
    r = requests.get(f"{ODDS}/v4/sports/americanfootball_nfl/odds",
                     params={"apiKey": key, "regions": "us", "markets": "h2h",
                             "bookmakers": "pinnacle,draftkings,fanduel",
                             "oddsFormat": "american"},
                     timeout=30)
    print("Odds API quota remaining:", r.headers.get("x-requests-remaining"))
    if r.status_code == 401:
        # Quota exhausted (or key invalid) — degrade gracefully, no alert.
        print("Odds API 401 (quota exhausted or key invalid), skipping odds compare")
        return
    r.raise_for_status()
    odds_games = r.json()

    flags = []
    for m in games:
        title = m.get("title", "")
        tl = title.lower()
        for g in odds_games:
            home, away = g.get("home_team", ""), g.get("away_team", "")
            if not home or not away:
                continue
            if nickname(home) in tl and nickname(away) in tl:
                fair = devig_consensus(g)
                if fair is None:
                    continue
                try:
                    yes_bid = float(m["yes_bid_dollars"])
                    yes_ask = float(m["yes_ask_dollars"])
                except (KeyError, TypeError, ValueError):
                    continue
                mid = (yes_bid + yes_ask) / 2  # dollars, 0..1: already a probability
                # Which team the Kalshi YES refers to: parse the leg code from
                # the ticker (KXNFLGAME-<game>-<CODE>), not the title — both
                # legs of a game share one title mentioning both teams.
                leg = m.get("ticker", "").split("-")
                leg = leg[2] if len(leg) == 3 else ""
                leg_team = NFL_TEAMS.get(leg, "")
                if leg_team and nickname(leg_team) == nickname(home):
                    fair_prob = fair
                elif leg_team and nickname(leg_team) == nickname(away):
                    fair_prob = 1 - fair
                else:
                    # fallback: old title-order heuristic
                    first_nick = nickname(home) if tl.index(nickname(home)) < tl.index(nickname(away)) else nickname(away)
                    fair_prob = fair if first_nick == nickname(home) else 1 - fair
                kalshi_prob = mid
                diff_c = (kalshi_prob - fair_prob) * 100
                rec = {"kalshi_ticker": m.get("ticker"), "title": title,
                       "kalshi_mid_c": round(mid * 100, 1),
                       "consensus_fair_c": round(fair_prob * 100, 1),
                       "diff_c": round(diff_c, 1),
                       "yes_bid": yes_bid, "yes_ask": yes_ask,
                       "game": f"{away} @ {home}"}
                if abs(diff_c) >= FLAG_THRESHOLD_CENTS:
                    rec["flagged"] = True
                    flags.append(rec)
                break

    out = {"ts": ts, "games_compared": len(games), "flags": flags,
           "threshold_c": FLAG_THRESHOLD_CENTS}
    (RESULTS / f"odds-compare-{ts}.json").write_text(json.dumps(out, indent=1))
    print(f"compared {len(games)} markets, {len(flags)} flagged (>|{FLAG_THRESHOLD_CENTS}c| vs consensus)")
    for f in flags:
        print(f"  {f['diff_c']:+.1f}c  {f['title'][:70]}  kalshi {f['kalshi_mid_c']}c vs fair {f['consensus_fair_c']}c")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""CLV tracker: Kalshi NFL moneylines vs devigged sportsbook consensus.

The measurement rig behind T-008. Every snapshot records Kalshi's executable
quotes alongside the devigged multi-book consensus, so after games resolve we
can answer: were Kalshi's deviations real edge (did the price converge toward
the books / the outcome) or noise? The core metric is closing-line value.

Cost control: ONE Odds API credit per snapshot (whole-slate /odds request).
Kalshi reads are public and unlimited. Snapshots are skipped entirely when no
game kicks off within the next 7 days (0 credits spent).

Usage (run with cwd = scanner/):
  ../.venv/bin/python clv_tracker.py snapshot   # log one snapshot (1 credit)
  ../.venv/bin/python clv_tracker.py settle     # mark settled games, score them (free)
  ../.venv/bin/python clv_tracker.py report     # print the learning summary

Files:
  results/clv_snapshots.jsonl  append-only snapshots
  results/clv_games.json       per-game settle state + scores
"""
import json
import sys
import time
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

HERE = Path(__file__).parent
RESULTS = HERE / "results"
SNAP_PATH = RESULTS / "clv_snapshots.jsonl"
GAME_PATH = RESULTS / "clv_games.json"

KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
ODDS = "https://api.the-odds-api.com/v4"
KEY = (Path.home() / ".kalshi" / "odds_api_key").read_text().strip()

FLAG_DEV_C = 6.0   # T-008 trigger: |consensus - kalshi_mid| >= 6c
MAX_SPREAD_C = 3.0  # T-008 trigger: kalshi spread <= 3c
LOOKAHEAD_DAYS = 7

# Kalshi leg code -> Odds API team name
TEAMS = {
    "ARI": "Arizona Cardinals", "ATL": "Atlanta Falcons", "BAL": "Baltimore Ravens",
    "BUF": "Buffalo Bills", "CAR": "Carolina Panthers", "CHI": "Chicago Bears",
    "CIN": "Cincinnati Bengals", "CLE": "Cleveland Browns", "DAL": "Dallas Cowboys",
    "DEN": "Denver Broncos", "DET": "Detroit Lions", "GB": "Green Bay Packers",
    "HOU": "Houston Texans", "IND": "Indianapolis Colts", "JAX": "Jacksonville Jaguars",
    "KC": "Kansas City Chiefs", "LV": "Las Vegas Raiders", "LAR": "Los Angeles Rams",
    "LAC": "Los Angeles Chargers", "MIA": "Miami Dolphins", "MIN": "Minnesota Vikings",
    "NE": "New England Patriots", "NO": "New Orleans Saints", "NYG": "New York Giants",
    "NYJ": "New York Jets", "PHI": "Philadelphia Eagles", "PIT": "Pittsburgh Steelers",
    "SF": "San Francisco 49ers", "SEA": "Seattle Seahawks", "TB": "Tampa Bay Buccaneers",
    "TEN": "Tennessee Titans", "WSH": "Washington Commanders",
}


def get_json(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab/0.1"})
    return json.load(urllib.request.urlopen(req, timeout=timeout))


def american_to_prob(o):
    o = float(o)
    return 100.0 / (o + 100.0) if o > 0 else abs(o) / (abs(o) + 100.0)


def devig_consensus(bookmakers):
    """Mean devigged P(team) across books. Returns {team_name: prob}."""
    per_book = []
    for bm in bookmakers or []:
        for m in bm.get("markets", []):
            if m.get("key") != "h2h":
                continue
            outs = {o["name"]: o["price"] for o in m.get("outcomes", [])}
            if len(outs) != 2:
                continue
            raw = {k: american_to_prob(v) for k, v in outs.items()}
            tot = sum(raw.values())
            if tot <= 0:
                continue
            per_book.append({k: v / tot for k, v in raw.items()})
    if not per_book:
        return {}, 0
    teams = list(per_book[0].keys())
    return {t: sum(b[t] for b in per_book) / len(per_book) for t in teams}, len(per_book)


def kalshi_legs():
    """All KXNFLGAME legs -> {game_key: {team_code: ticker}}.

    game_key = '26OCT01PITCLE' (date+away+home as Kalshi codes it).
    """
    out = {}
    cursor = None
    while True:
        url = f"{KALSHI}/markets?series_ticker=KXNFLGAME&limit=200"
        if cursor:
            url += f"&cursor={cursor}"
        d = get_json(url)
        for m in d.get("markets", []):
            parts = m["ticker"].split("-")
            if len(parts) != 3 or m.get("status") not in ("active", "open"):
                continue
            game_key, leg = parts[1], parts[2]
            if leg not in TEAMS:
                continue
            out.setdefault(game_key, {})[leg] = m["ticker"]
        cursor = d.get("cursor")
        if not cursor:
            break
    return out


def orderbook_mid(ticker, depth=3):
    """(yes_bid_c, yes_ask_c) from the live orderbook. Ask implied via NO side."""
    try:
        d = get_json(f"{KALSHI}/markets/{ticker}/orderbook?depth={depth}")
    except Exception:
        return None, None
    fp = d.get("orderbook_fp", {}) or {}

    def best(side):
        px = [float(p) for p, _ in (fp.get(side) or []) if p is not None]
        return max(px) if px else None

    yb, nb = best("yes_dollars"), best("no_dollars")
    if yb is None or nb is None:
        return None, None
    return round(yb * 100), round(100 - nb * 100)


def cmd_snapshot():
    games = kalshi_legs()
    if not games:
        print("no active KXNFLGAME legs; 0 credits spent")
        return
    # Whole-slate odds in ONE request (1 credit).
    odds = get_json(
        f"{ODDS}/sports/americanfootball_nfl/odds"
        f"?apiKey={KEY}&regions=us&markets=h2h&oddsFormat=american"
    )
    now = datetime.now(timezone.utc)
    upcoming = [
        e for e in odds
        if (datetime.fromisoformat(e["commence_time"].replace("Z", "+00:00")) - now)
        < timedelta(days=LOOKAHEAD_DAYS)
    ]
    if not upcoming:
        print("no games within lookahead; 0 credits spent")
        return
    # Index odds events by team-code pair.
    name_to_code = {v: k for k, v in TEAMS.items()}
    ev_by_codes = {}
    for e in odds:
        a = name_to_code.get(e["away_team"])
        h = name_to_code.get(e["home_team"])
        if a and h:
            ev_by_codes[(a, h)] = e

    ts = now.isoformat()
    n = 0
    RESULTS.mkdir(exist_ok=True)
    with open(SNAP_PATH, "a") as f:
        for game_key, legs in games.items():
            codes = set(legs)
            ev = next(
                (ev_by_codes[(a, h)] for (a, h) in ev_by_codes
                 if a in codes and h in codes), None)
            if ev is None:
                continue
            commence = ev["commence_time"]
            if (datetime.fromisoformat(commence.replace("Z", "+00:00")) - now) > timedelta(days=LOOKAHEAD_DAYS):
                continue
            consensus, n_books = devig_consensus(ev.get("bookmakers"))
            if not consensus:
                continue
            for code, ticker in legs.items():
                team = TEAMS[code]
                cp = consensus.get(team)
                if cp is None:
                    continue
                bid, ask = orderbook_mid(ticker)
                time.sleep(0.15)
                if bid is None:
                    continue
                mid = (bid + ask) / 2
                spread = ask - bid
                dev = cp * 100 - mid
                f.write(json.dumps({
                    "ts": ts, "game": game_key, "team": team, "code": code,
                    "ticker": ticker, "commence": commence,
                    "kalshi_bid": bid, "kalshi_ask": ask,
                    "kalshi_mid": round(mid, 2), "spread": spread,
                    "consensus_p": round(cp, 4), "dev_c": round(dev, 2),
                    "n_books": n_books,
                    "flag": bool(abs(dev) >= FLAG_DEV_C and spread <= MAX_SPREAD_C),
                }) + "\n")
                n += 1
    print(f"snapshot {ts}: {n} legs logged (1 Odds API credit)")


def kalshi_result(ticker):
    """Settled result of a Kalshi market: 'yes' / 'no' / None."""
    try:
        d = get_json(f"{KALSHI}/markets/{ticker}")
    except Exception:
        return None
    m = d.get("market", d)
    if m.get("status") != "settled":
        return None
    return m.get("result")


def cmd_settle():
    state = json.loads(GAME_PATH.read_text()) if GAME_PATH.exists() else {}
    snaps = [json.loads(l) for l in open(SNAP_PATH)] if SNAP_PATH.exists() else []
    by_game = {}
    for s in snaps:
        by_game.setdefault(s["game"], []).append(s)
    for game, ss in by_game.items():
        if state.get(game, {}).get("settled"):
            continue
        tickers = {s["ticker"] for s in ss}
        results = {t: kalshi_result(t) for t in tickers}
        if not all(r in ("yes", "no") for r in results.values()):
            continue
        # Closing consensus = last pre-kickoff snapshot's consensus.
        ss_sorted = sorted(ss, key=lambda s: s["ts"])
        kickoff = min(s["commence"] for s in ss)
        pre = [s for s in ss_sorted if s["ts"] < kickoff] or ss_sorted
        closing = {}
        for s in pre:
            closing[s["code"]] = s["consensus_p"]
        scored = []
        for s in ss_sorted:
            if not s["flag"]:
                continue
            res = results[s["ticker"]]
            won = (res == "yes")
            # Hypothetical: buy the cheap leg at kalshi mid (long YES if dev>0,
            # i.e. consensus above kalshi; long NO i.e. short YES if dev<0).
            # P&L per contract in cents vs settlement, minus ~1.5c taker fee.
            entry = s["kalshi_mid"]
            if s["dev_c"] > 0:
                pnl = (100 if won else 0) - entry - 1.5
            else:
                pnl = entry - (100 if won else 0) - 1.5
            close_p = closing.get(s["code"], s["consensus_p"])
            clv = (close_p * 100 - entry) * (1 if s["dev_c"] > 0 else -1)
            scored.append({"ts": s["ts"], "team": s["team"], "dev_c": s["dev_c"],
                           "entry": entry, "won": won, "pnl_c": round(pnl, 1),
                           "clv_c": round(clv, 1)})
        state[game] = {
            "settled": True,
            "results": results,
            "n_snapshots": len(ss_sorted),
            "n_flags": len(scored),
            "trades": scored,
            "total_pnl_c": round(sum(t["pnl_c"] for t in scored), 1),
            "mean_clv_c": round(sum(t["clv_c"] for t in scored) / len(scored), 2) if scored else 0,
        }
        print(f"settled {game}: {len(scored)} flagged snapshots, "
              f"hypo P&L {state[game]['total_pnl_c']}c, mean CLV {state[game]['mean_clv_c']}c")
    GAME_PATH.write_text(json.dumps(state, indent=1))


def cmd_report():
    state = json.loads(GAME_PATH.read_text()) if GAME_PATH.exists() else {}
    settled = [g for g in state.values() if g.get("settled")]
    if not settled:
        snaps = [json.loads(l) for l in open(SNAP_PATH)] if SNAP_PATH.exists() else []
        games = sorted({s["game"] for s in snaps})
        flags = sum(1 for s in snaps if s["flag"])
        print(f"no settled games yet. {len(snaps)} snapshots across {len(games)} games, "
              f"{flags} flagged (>=6c dev, <=3c spread).")
        for s in sorted(snaps, key=lambda x: -abs(x["dev_c"]))[:5]:
            print(f"  {s['game']} {s['code']}: kalshi {s['kalshi_mid']}c vs "
                  f"consensus {s['consensus_p']*100:.1f}% (dev {s['dev_c']:+.1f}c)")
        return
    tpnl = sum(g["total_pnl_c"] for g in settled)
    tflags = sum(g["n_flags"] for g in settled)
    wins = sum(1 for g in settled for t in g["trades"] if t["won"])
    mean_clv = sum(g["mean_clv_c"] * g["n_flags"] for g in settled) / tflags if tflags else 0
    print(f"settled games: {len(settled)} | flagged snapshots: {tflags} | "
          f"win rate: {wins}/{tflags}")
    print(f"hypothetical P&L trading every flag: {tpnl}c")
    print(f"mean closing-line value per flag: {mean_clv:.2f}c "
          f"({'edge' if mean_clv > 0 else 'no edge'})")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "snapshot"
    {"snapshot": cmd_snapshot, "settle": cmd_settle, "report": cmd_report}[cmd]()

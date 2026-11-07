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
  ../.venv/bin/python clv_tracker.py live --game PITCLE --interval 300 \
      --start-at 2026-10-02T00:10:00Z --until 2026-10-02T03:30:00Z
      # in-play loop: every <interval>s, snapshot Kalshi live orderbooks vs
      # live book consensus (1 Odds API credit per iteration). Use to test
      # whether Kalshi/books diverge MORE during a match than pre-game.
  ../.venv/bin/python clv_tracker.py live_report --game PITCLE
      # divergence distribution: pre-kickoff vs in-play (free)

Files:
  results/clv_snapshots.jsonl  append-only snapshots
  results/clv_live.jsonl       append-only IN-PLAY snapshots
  results/clv_games.json       per-game settle state + scores

Two bands are scored: >=6c (the T-008 trade trigger) and >=3c (a learning
band that answers "would a 3-4c edge have been profitable?" without risking
the trade trigger on noise).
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
LIVE_PATH = RESULTS / "clv_live.jsonl"

KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
ODDS = "https://api.the-odds-api.com/v4"
KEY_PATH = Path.home() / ".kalshi" / "odds_api_key"


def _odds_key() -> str:
    return KEY_PATH.read_text().strip()


def _redact(msg: str) -> str:
    import re
    return re.sub(r"apiKey=[^&\s\"']+", "apiKey=REDACTED", str(msg))

FLAG_DEV_C = 6.0   # T-008 trade trigger: |consensus - kalshi_mid| >= 6c
WATCH_DEV_C = 3.0  # learning band: log looser deviations to answer
                   # "would a 3-4c edge have been profitable?" (measurement only)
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

# Kalshi leg-code variants that differ from the Odds API / TEAMS keys.
KALSHI_CODE_ALIASES = {"JAC": "JAX", "WAS": "WSH"}

# College codes (subset, extended as needed)
CFB_TEAMS = {
    "MIA": "Miami Hurricanes", "CLEM": "Clemson Tigers",
}

LEAGUES = {
    "nfl": {"series": "KXNFLGAME", "sport": "americanfootball_nfl",
            "teams": TEAMS},
    "cfb": {"series": "KXNCAAFGAME", "sport": "americanfootball_ncaaf",
            "teams": CFB_TEAMS},
}


def get_json(url, timeout=30):
    # 2026-10-04: the Odds API whole-slate response intermittently truncates
    # mid-body under urllib (IncompleteRead at exactly 32768/46884 bytes;
    # curl fetches it fine), so retry once on a fresh connection.
    # 2026-10-06: urllib truncations persisted across 4 retries this run
    # (consistently 16384 bytes short), so fall back to curl, which is
    # known-good on this VM, before giving up.
    import http.client
    import urllib.error
    last = None
    for attempt in range(2):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab/0.1"})
            return json.load(urllib.request.urlopen(req, timeout=timeout))
        except (http.client.IncompleteRead, http.client.RemoteDisconnected,
                urllib.error.URLError, ConnectionError) as e:
            last = e
    try:
        import subprocess
        out = subprocess.run(["curl", "-sS", "--max-time", str(timeout),
                              "-A", "kalshi-lab/0.1", url],
                             capture_output=True, text=True, timeout=timeout + 10)
        if out.returncode == 0 and out.stdout.strip():
            return json.loads(out.stdout)
    except Exception as e:
        last = e
    raise RuntimeError(f"GET failed: {_redact(last)}") from None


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


def kalshi_legs(series="KXNFLGAME", teams=TEAMS):
    """All legs of a game series -> {game_key: {team_code: ticker}}.

    game_key = '26OCT01PITCLE' (date+away+home as Kalshi codes it).
    Kalshi codes Jacksonville JAC / Washington WAS; the Odds API (and
    TEAMS) use JAX / WSH, so leg codes are normalized to the TEAMS keys
    on intake (2026-11-05 lesson: JAX@BAL and LAR@WSH were silently
    dropped from snapshots because JAC/WAS missed the TEAMS lookup).
    The ticker value stays the real Kalshi ticker; only the dict key
    is normalized.
    """
    out = {}
    cursor = None
    while True:
        url = f"{KALSHI}/markets?series_ticker={series}&limit=200"
        if cursor:
            url += f"&cursor={cursor}"
        d = get_json(url)
        for m in d.get("markets", []):
            parts = m["ticker"].split("-")
            if len(parts) != 3 or m.get("status") not in ("active", "open"):
                continue
            game_key, leg = parts[1], parts[2]
            leg = KALSHI_CODE_ALIASES.get(leg, leg)
            if leg not in teams:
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
        px = [
            float(p)
            for p, q in (fp.get(side) or [])
            if p is not None and float(q or 0) > 0
        ]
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
    now = datetime.now(timezone.utc)
    key = _odds_key()
    # Free /events pre-check (0 credits) before calling paid /odds (1 credit).
    evs = get_json(f"{ODDS}/sports/americanfootball_nfl/events?apiKey={key}")
    upcoming_evs = [
        e for e in evs
        if (datetime.fromisoformat(e["commence_time"].replace("Z", "+00:00")) - now)
        < timedelta(days=LOOKAHEAD_DAYS)
    ]
    if not upcoming_evs:
        print("no games within lookahead; 0 credits spent")
        return
    # Whole-slate odds in ONE request (1 credit).
    odds = get_json(
        f"{ODDS}/sports/americanfootball_nfl/odds"
        f"?apiKey={key}&regions=us&markets=h2h&oddsFormat=american"
    )
    if isinstance(odds, dict):
        # Error dict (e.g. quota exhausted) instead of event list.
        print(f"odds API error, skipping snapshot: {str(odds)[:120]}")
        return
    upcoming = [
        e for e in odds
        if (datetime.fromisoformat(e["commence_time"].replace("Z", "+00:00")) - now)
        < timedelta(days=LOOKAHEAD_DAYS)
    ]
    if not upcoming:
        print("no games with odds within lookahead (1 credit spent)")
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
                    "watch": bool(abs(dev) >= WATCH_DEV_C and spread <= MAX_SPREAD_C),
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
    # Kalshi sports markets land in "finalized" with the result populated;
    # accept both terminal states.
    if m.get("status") not in ("settled", "finalized"):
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
        # Parse to datetimes: lexicographic compare breaks because snapshot
        # ts has fractional seconds ("...+00:00") while commence ends "Z".
        def _dt(ts):
            return datetime.fromisoformat(ts.replace("Z", "+00:00"))
        ss_sorted = sorted(ss, key=lambda s: s["ts"])
        kickoff = min(_dt(s["commence"]) for s in ss)
        pre = [s for s in ss_sorted if _dt(s["ts"]) < kickoff] or ss_sorted
        closing = {}
        for s in pre:
            closing[s["code"]] = s["consensus_p"]
        scored = {"flag": [], "watch": []}
        for s in ss_sorted:
            res = results[s["ticker"]]
            # won = the TRADE won, not the event resolved YES. dev>0 trades
            # buy YES; dev<0 trades buy NO (short YES).
            won = (res == "yes") if s["dev_c"] > 0 else (res == "no")
            entry = s["kalshi_mid"]
            if s["dev_c"] > 0:
                pnl = (100 if won else 0) - entry - 1.5
            else:
                pnl = entry - (0 if won else 100) - 1.5
            close_p = closing.get(s["code"], s["consensus_p"])
            clv = (close_p * 100 - entry) * (1 if s["dev_c"] > 0 else -1)
            trade = {"ts": s["ts"], "team": s["team"], "dev_c": s["dev_c"],
                     "entry": entry, "won": won, "pnl_c": round(pnl, 1),
                     "clv_c": round(clv, 1)}
            if s.get("watch"):
                scored["watch"].append(trade)
            if s["flag"]:
                scored["flag"].append(trade)

        def band_stats(trades):
            n = len(trades)
            return {
                "n": n,
                "trades": trades,
                "total_pnl_c": round(sum(t["pnl_c"] for t in trades), 1),
                "win_rate": round(sum(1 for t in trades if t["won"]) / n, 3) if n else 0,
                "mean_clv_c": round(sum(t["clv_c"] for t in trades) / n, 2) if n else 0,
            }

        state[game] = {
            "settled": True,
            "results": results,
            "n_snapshots": len(ss_sorted),
            "flag": band_stats(scored["flag"]),    # >=6c: the T-008 strategy
            "watch": band_stats(scored["watch"]),  # >=3c: the learning band
        }
        print(f"settled {game}: flag {state[game]['flag']['n']} snaps "
              f"(P&L {state[game]['flag']['total_pnl_c']}c) | "
              f"watch {state[game]['watch']['n']} snaps "
              f"(P&L {state[game]['watch']['total_pnl_c']}c, "
              f"mean CLV {state[game]['watch']['mean_clv_c']}c)")
    GAME_PATH.write_text(json.dumps(state, indent=1))


def cmd_report():
    state = json.loads(GAME_PATH.read_text()) if GAME_PATH.exists() else {}
    settled = [g for g in state.values() if g.get("settled")]
    if not settled:
        snaps = [json.loads(l) for l in open(SNAP_PATH)] if SNAP_PATH.exists() else []
        games = sorted({s["game"] for s in snaps})
        flags = sum(1 for s in snaps if s["flag"])
        watches = sum(1 for s in snaps if s.get("watch"))
        print(f"no settled games yet. {len(snaps)} snapshots across {len(games)} games, "
              f"{flags} flagged (>=6c), {watches} in learning band (>=3c).")
        for s in sorted(snaps, key=lambda x: -abs(x["dev_c"]))[:5]:
            print(f"  {s['game']} {s['code']}: kalshi {s['kalshi_mid']}c vs "
                  f"consensus {s['consensus_p']*100:.1f}% (dev {s['dev_c']:+.1f}c)")
        return
    for band in ("flag", "watch"):
        n = sum(g[band]["n"] for g in settled)
        tpnl = sum(g[band]["total_pnl_c"] for g in settled)
        wins = sum(1 for g in settled for t in g[band]["trades"] if t["won"])
        mclv = sum(g[band]["mean_clv_c"] * g[band]["n"] for g in settled) / n if n else 0
        label = ">=6c (T-008 strategy)" if band == "flag" else ">=3c (learning band)"
        print(f"{label}: {len(settled)} games, {n} snapshots, "
              f"win rate {wins}/{n}, hypo P&L {tpnl}c, mean CLV {mclv:.2f}c "
              f"({'edge' if mclv > 0 else 'no edge'})")


def cmd_live():
    """In-play divergence loop for one game.

    Flags: --game PITCLE --interval 300 --start-at <UTC ISO> --until <UTC ISO>
    Each iteration: Kalshi live orderbooks (free) + one Odds API /odds call
    (1 credit). Logs to results/clv_live.jsonl with book freshness stamps so
    we can verify the books were actually updating in-play.
    """
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", required=True,
                    help="substring of the Kalshi game key, e.g. PITCLE")
    ap.add_argument("--league", default="nfl", choices=list(LEAGUES),
                    help="nfl (KXNFLGAME) or cfb (KXNCAAFGAME)")
    ap.add_argument("--interval", type=int, default=300)
    ap.add_argument("--start-at", default=None, help="UTC ISO, wait until then")
    ap.add_argument("--until", required=True, help="UTC ISO, stop after then")
    args = ap.parse_args(sys.argv[2:])
    lg = LEAGUES[args.league]
    series, sport, teams = lg["series"], lg["sport"], lg["teams"]

    until = datetime.fromisoformat(args.until.replace("Z", "+00:00"))
    if args.start_at:
        start = datetime.fromisoformat(args.start_at.replace("Z", "+00:00"))
        wait = (start - datetime.now(timezone.utc)).total_seconds()
        if wait > 0:
            print(f"live: waiting {wait/60:.0f} min until {args.start_at} "
                  f"(no credits spent waiting)")
            time.sleep(wait)

    # Validate the game exists before burning credits in the loop.
    legs = kalshi_legs(series=series, teams=teams)
    gkey = next((k for k in legs if args.game.upper() in k.upper()), None)
    if not gkey:
        print(f"live: no {series} game matching '{args.game}'")
        return
    tickers = legs[gkey]
    codes = set(tickers)
    name_to_code = {v: k for k, v in teams.items()}

    RESULTS.mkdir(exist_ok=True)
    n = 0
    while datetime.now(timezone.utc) < until:
        ts = datetime.now(timezone.utc).isoformat()
        try:
            odds = get_json(
                f"{ODDS}/sports/{sport}/odds"
                f"?apiKey={_odds_key()}&regions=us&markets=h2h&oddsFormat=american"
            )
        except Exception as e:
            print(f"live {ts}: odds api error: {str(e)[:80]}")
            time.sleep(args.interval)
            continue
        try:
            ev = next(
                (e for e in odds
                 if name_to_code.get(e["away_team"]) in codes
                 and name_to_code.get(e["home_team"]) in codes),
                None)
            if ev is None:
                print(f"live {ts}: game not in odds feed (maybe final)")
                time.sleep(args.interval)
                continue
            consensus, n_books = devig_consensus(ev.get("bookmakers"))
            # Freshness: are the books actually updating in-play?
            updates = [bm.get("last_update") for bm in ev.get("bookmakers", [])
                       if bm.get("last_update")]
            with open(LIVE_PATH, "a") as f:
                for code, ticker in tickers.items():
                    team = teams[code]
                    cp = consensus.get(team)
                    if cp is None:
                        continue
                    bid, ask = orderbook_mid(ticker)
                    time.sleep(0.15)
                    if bid is None:
                        continue
                    mid = (bid + ask) / 2
                    f.write(json.dumps({
                        "ts": ts, "game": gkey, "team": team, "code": code,
                        "ticker": ticker, "league": args.league,
                        "kalshi_bid": bid, "kalshi_ask": ask,
                        "kalshi_mid": round(mid, 2), "spread": ask - bid,
                        "consensus_p": round(cp, 4),
                        "dev_c": round(cp * 100 - mid, 2),
                        "n_books": n_books,
                        "book_updates": updates,
                    }) + "\n")
                    n += 1
            print(f"live {ts}: {gkey} logged ({n_books} books, "
                  f"latest book update {max(updates) if updates else '?'})",
                  flush=True)
        except Exception as e:
            print(f"live {ts}: iteration error (continuing): {str(e)[:120]}",
                  flush=True)
        time.sleep(args.interval)
    print(f"live loop done: {n} leg-snapshots for {gkey}")


def cmd_live_report():
    """Divergence distribution: pre-kickoff vs in-play, for one game.

    --kickoff <UTC ISO> splits the live rows themselves (for games whose
    pregame baseline came from the live loop's early rows, e.g. CFB where
    the 2h snapshot cron only covers NFL). Without it, pregame comes from
    clv_snapshots.jsonl as before.
    """
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", required=True)
    ap.add_argument("--kickoff", default=None,
                    help="UTC ISO; split live rows into pre/in-play at kickoff")
    args = ap.parse_args(sys.argv[2:])

    live = [json.loads(l) for l in open(LIVE_PATH)] if LIVE_PATH.exists() else []
    live = [s for s in live if args.game.upper() in s["game"].upper()]
    if not live:
        print(f"no live snapshots for '{args.game}' yet")
        return

    def dist(snaps, label):
        devs = [abs(s["dev_c"]) for s in snaps]
        devs.sort()
        nn = len(devs)
        print(f"{label}: n={nn} | mean|dev| {sum(devs)/nn:.2f}c | "
              f"max {devs[-1]:.1f}c | >=3c {sum(1 for d in devs if d >= 3)/nn:.0%} | "
              f">=4c {sum(1 for d in devs if d >= 4)/nn:.0%} | "
              f">=6c {sum(1 for d in devs if d >= 6)/nn:.0%}")

    if args.kickoff:
        ko = datetime.fromisoformat(args.kickoff.replace("Z", "+00:00"))
        pre_l = [s for s in live
                 if datetime.fromisoformat(s["ts"]) < ko]
        in_l = [s for s in live
                if datetime.fromisoformat(s["ts"]) >= ko]
        print("--- split at kickoff ---")
        if pre_l:
            dist(pre_l, "pre-kickoff ")
        else:
            print("pre-kickoff : n=0 (loop started after kickoff?)")
        dist(in_l, "in-play     ")
    else:
        snaps = [json.loads(l) for l in open(SNAP_PATH)] \
            if SNAP_PATH.exists() else []
        pre = [s for s in snaps if args.game.upper() in s["game"].upper()]
        if pre:
            dist(pre, "pre-kickoff ")
        else:
            print("pre-kickoff : n=0 (no baseline in clv_snapshots.jsonl)")
        dist(live, "in-play     ")
    # Book freshness check: were books updating during the game?
    ups = [u for s in live for u in s.get("book_updates", [])]
    if ups:
        print(f"book updates seen: {len(set(ups))} distinct timestamps "
              f"(latest {max(ups)})")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "snapshot"
    {"snapshot": cmd_snapshot, "settle": cmd_settle, "report": cmd_report,
     "live": cmd_live, "live_report": cmd_live_report}[cmd]()

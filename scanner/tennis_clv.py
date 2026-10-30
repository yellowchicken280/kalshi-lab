#!/usr/bin/env python3
"""Tennis CLV tracker: Kalshi ATP/WTA match markets vs sportsbook consensus.

KXATPMATCH / KXWTAMATCH are TOUR-level (China Open, Japan Open, ...), not
ITF — and the Odds API covers the same tournaments, so cross-venue CLV
works here. (ITF has no book feed; that stays a calibration-only market.)

Credit discipline: tournament discovery via /sports (free) and per-tournament
/events (free) to find matching event IDs, then ONE /odds?eventIds=...
request (1 credit) for exactly the matched events — never a whole-tournament
pull.

Usage (run with cwd = scanner/):
  ../.venv/bin/python tennis_clv.py snapshot   # log one snapshot (1 credit)
  ../.venv/bin/python tennis_clv.py settle     # mark settled, score (free)
  ../.venv/bin/python tennis_clv.py report     # learning summary (free)

Files:
  results/tennis_snapshots.jsonl  append-only snapshots
  results/tennis_games.json       per-match settle state + scores

Bands mirror the NFL tracker: >=6c trade trigger, >=3c learning band.
"""
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from clv_tracker import (get_json, devig_consensus, orderbook_mid,
                         kalshi_result)

HERE = Path(__file__).parent
RESULTS = HERE / "results"
SNAP_PATH = RESULTS / "tennis_snapshots.jsonl"
GAME_PATH = RESULTS / "tennis_games.json"

KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
ODDS = "https://api.the-odds-api.com/v4"
KEY_PATH = Path.home() / ".kalshi" / "odds_api_key"


def _odds_key() -> str:
    return KEY_PATH.read_text().strip()

SERIES = ("KXATPMATCH", "KXWTAMATCH")
FLAG_DEV_C = 6.0
WATCH_DEV_C = 3.0
MAX_SPREAD_C = 4.0  # tennis books run a touch wider than NFL; measure first


def _require_list(resp, what):
    """Fail loud on a non-list API response instead of dying with a bare
    TypeError downstream. The Odds API returns a quota-error STRING (or
    error dict) once the monthly quota is exhausted; iterating it as a
    list of events silently produces string-indices TypeErrors (seen
    Oct 19-29, H-001 BLOCKED). A fail-loud exit spends 0 credits and
    writes no snapshot rows."""
    if isinstance(resp, list):
        return resp
    detail = str(resp)[:300]
    raise SystemExit(
        f"FAIL LOUD: {what} returned a non-list response (likely Odds API "
        f"quota error): {detail}; no snapshot written, 0 credits spent")


def norm(name):
    return set(name.lower().replace(".", "").split())


def names_match(a, b):
    """Token-set equality or subset with >=2 shared tokens ('Bu Yunchaokete' ==
    'Yunchaokete Bu', 'Carlos Alcaraz Garfia' == 'Carlos Alcaraz', without
    colliding on single surnames)."""
    na, nb = norm(a), norm(b)
    if not na or not nb:
        return False
    return na == nb or ((na < nb or nb < na) and len(na & nb) >= 2)


def kalshi_matches():
    """{(series, game_key): {player_name: ticker}} for open ATP/WTA matches."""
    out = {}
    for series in SERIES:
        cursor = None
        while True:
            url = f"{KALSHI}/markets?series_ticker={series}&status=open&limit=200"
            if cursor:
                url += f"&cursor={cursor}"
            d = get_json(url)
            for m in d.get("markets", []):
                title = m.get("title", "")
                if not title.endswith(" wins"):
                    continue
                player = title[:-len(" wins")].strip()
                game_key = m["ticker"].split("-")[1]
                out.setdefault((series, game_key), {})[player] = m["ticker"]
            cursor = d.get("cursor")
            if not cursor:
                break
    return out


def odds_event_map(need_names):
    """{frozenset(player names): event} for odds events containing a needed player.

    Discovery (/sports, /events) is free; only matched events get an odds pull.
    """
    key = _odds_key()
    sports = _require_list(get_json(f"{ODDS}/sports?apiKey={key}"),
                           "Odds API /sports")
    tour_keys = [s["key"] for s in sports
                 if s["key"].startswith("tennis_") and s.get("active")]
    events = []
    for tk in tour_keys:
        try:
            evs = _require_list(
                get_json(f"{ODDS}/sports/{tk}/events?apiKey={key}"),
                f"Odds API /events ({tk})")
        except Exception:
            continue
        for e in evs:
            e["_tour"] = tk
            events.append(e)
    # index by player name
    by_player = {}
    for e in events:
        for side in (e["away_team"], e["home_team"]):
            by_player.setdefault(side, []).append(e)
    # match each kalshi player to odds events by name
    matched = {}
    for name in need_names:
        for oname, evs in by_player.items():
            if names_match(name, oname):
                for e in evs:
                    matched[e["id"]] = e
                break
    return matched


def cmd_snapshot():
    matches = kalshi_matches()
    if not matches:
        print("no open KXATPMATCH/KXWTAMATCH markets; 0 credits spent")
        return
    need = {p for legs in matches.values() for p in legs}
    matched = odds_event_map(need)
    if not matched:
        print("no odds events matched kalshi players; 0 credits spent")
        return
    ids = ",".join(matched)
    odds = _require_list(get_json(
        f"{ODDS}/sports/upcoming/odds?apiKey={_odds_key()}"
        f"&regions=us&markets=h2h&oddsFormat=american&eventIds={ids}"
    ), "Odds API /odds")
    ev_by_id = {e["id"]: e for e in odds}
    ts = datetime.now(timezone.utc).isoformat()
    n = 0
    RESULTS.mkdir(exist_ok=True)
    with open(SNAP_PATH, "a") as f:
        for (series, game_key), legs in matches.items():
            # find the odds event whose teams match BOTH players — any()
            # on one player misfires when a player has multiple events
            # listed (e.g. yesterday's match vs a different opponent)
            ev = None
            players = list(legs.keys())
            for eid, e in ev_by_id.items():
                teams = {e["away_team"], e["home_team"]}
                if len(players) == 2 and \
                   any(names_match(players[0], t) for t in teams) and \
                   any(names_match(players[1], t) for t in teams):
                    ev = e
                    break
            if ev is None:
                continue
            consensus, n_books = devig_consensus(ev.get("bookmakers"))
            if not consensus:
                continue
            for player, ticker in legs.items():
                cp = next((v for k, v in consensus.items()
                           if names_match(player, k)), None)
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
                    "ts": ts, "series": series, "game": game_key,
                    "player": player, "ticker": ticker,
                    "commence": ev["commence_time"], "tour": ev.get("_tour", ""),
                    "kalshi_bid": bid, "kalshi_ask": ask,
                    "kalshi_mid": round(mid, 2), "spread": spread,
                    "consensus_p": round(cp, 4), "dev_c": round(dev, 2),
                    "n_books": n_books,
                    "flag": bool(abs(dev) >= FLAG_DEV_C and spread <= MAX_SPREAD_C),
                    "watch": bool(abs(dev) >= WATCH_DEV_C and spread <= MAX_SPREAD_C),
                }) + "\n")
                n += 1
    print(f"tennis snapshot {ts}: {n} legs, {len(matched)} events "
          f"(1 Odds API credit)")


def cmd_settle():
    state = json.loads(GAME_PATH.read_text()) if GAME_PATH.exists() else {}
    snaps = [json.loads(l) for l in open(SNAP_PATH)] if SNAP_PATH.exists() else []
    by_game = {}
    for s in snaps:
        by_game.setdefault((s["series"], s["game"]), []).append(s)
    for key, ss in by_game.items():
        gk = f"{key[0]}-{key[1]}"
        if state.get(gk, {}).get("settled"):
            continue
        tickers = {s["ticker"] for s in ss}
        results = {t: kalshi_result(t) for t in tickers}
        if not all(r in ("yes", "no") for r in results.values()):
            continue
        ss_sorted = sorted(ss, key=lambda s: s["ts"])
        scored = {"flag": [], "watch": []}
        for s in ss_sorted:
            res = results[s["ticker"]]
            # won = the TRADE won: dev>0 buys YES, dev<0 buys NO.
            won = (res == "yes") if s["dev_c"] > 0 else (res == "no")
            entry = s["kalshi_mid"]
            if s["dev_c"] > 0:
                pnl = (100 if won else 0) - entry - 1.5
            else:
                pnl = entry - (0 if won else 100) - 1.5
            trade = {"ts": s["ts"], "player": s["player"], "dev_c": s["dev_c"],
                     "entry": entry, "won": won, "pnl_c": round(pnl, 1)}
            if s.get("watch"):
                scored["watch"].append(trade)
            if s["flag"]:
                scored["flag"].append(trade)

        def band_stats(trades):
            nn = len(trades)
            return {"n": nn, "trades": trades,
                    "total_pnl_c": round(sum(t["pnl_c"] for t in trades), 1),
                    "win_rate": round(sum(1 for t in trades if t["won"]) / nn, 3) if nn else 0}

        state[gk] = {"settled": True, "results": results,
                     "n_snapshots": len(ss_sorted),
                     "flag": band_stats(scored["flag"]),
                     "watch": band_stats(scored["watch"])}
        print(f"settled {gk}: flag {state[gk]['flag']['n']} "
              f"(P&L {state[gk]['flag']['total_pnl_c']}c) | "
              f"watch {state[gk]['watch']['n']} "
              f"(P&L {state[gk]['watch']['total_pnl_c']}c)")
    GAME_PATH.write_text(json.dumps(state, indent=1))


def cmd_report():
    state = json.loads(GAME_PATH.read_text()) if GAME_PATH.exists() else {}
    settled = [g for g in state.values() if g.get("settled")]
    snaps = [json.loads(l) for l in open(SNAP_PATH)] if SNAP_PATH.exists() else []
    if not settled:
        flags = sum(1 for s in snaps if s["flag"])
        watches = sum(1 for s in snaps if s.get("watch"))
        devs = sorted((abs(s["dev_c"]) for s in snaps), reverse=True)
        print(f"no settled matches yet. {len(snaps)} snapshots, "
              f"{flags} flagged (>=6c), {watches} in learning band (>=3c).")
        if devs:
            print(f"largest |dev|: {devs[0]:.1f}c, "
                  f"mean: {sum(devs)/len(devs):.2f}c")
        for s in sorted(snaps, key=lambda x: -abs(x["dev_c"]))[:5]:
            print(f"  {s['game']} {s['player']}: kalshi {s['kalshi_mid']}c vs "
                  f"consensus {s['consensus_p']*100:.1f}% (dev {s['dev_c']:+.1f}c, "
                  f"spread {s['spread']}c, {s['n_books']} books)")
        return
    for band in ("flag", "watch"):
        nn = sum(g[band]["n"] for g in settled)
        tpnl = sum(g[band]["total_pnl_c"] for g in settled)
        wins = sum(1 for g in settled for t in g[band]["trades"] if t["won"])
        label = ">=6c (trade)" if band == "flag" else ">=3c (learning)"
        print(f"{label}: {len(settled)} matches, {nn} snapshots, "
              f"win rate {wins}/{nn}, hypo P&L {tpnl}c")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "snapshot"
    {"snapshot": cmd_snapshot, "settle": cmd_settle,
     "report": cmd_report}[cmd]()

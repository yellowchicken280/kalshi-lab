# Code review — h19-s012-fix2 (2026-10-17)

- model: gemini-4-argon
- thinking: low

## Prompt (diff reviewed)

You are reviewing a code diff for a small quantitative-trading lab
(Kalshi/Polymarket US prediction markets, Python). Real money is on the line,
so correctness matters more than style.

For the diff below, report:
1. BLOCKERs: bugs, logic errors, wrong formulas, off-by-one / sign errors,
   race conditions, unhandled exceptions on plausible inputs, security issues
   (key handling, injection), or anything that would silently produce wrong
   numbers in a trading context. Quote the offending lines.
2. MINORs: edge cases worth handling, misleading comments/naming, dead code.
3. Anything you cannot judge from the diff alone (say what context is missing).

Be concrete and terse. Do not praise. If the diff is clean, say CLEAN and
stop. End with one line: VERDICT: CLEAN | MINOR | BLOCKER.

Diff:
```diff
diff --git a/scanner/mlb_game_pull.py b/scanner/mlb_game_pull.py
new file mode 100644
index 0000000..223577c
--- /dev/null
+++ b/scanner/mlb_game_pull.py
@@ -0,0 +1,303 @@
+#!/usr/bin/env python3
+"""S-012: Odds API MLB game moneylines (baseball_mlb) -> devigged consensus.
+
+One pull per game day (~1 Odds API credit). Matches each pull to the open
+KXMLBGAME event(s) for that game, reads the Kalshi order book for both legs
+(via live_trade.client(), PROD), and appends per-leg rows to
+results/h19_mlb_games.jsonl for H-019 (Kalshi favorite-leg mid vs devigged
+book consensus).
+
+CAUTION (lesson 2026-10-16): /odds returns DECIMAL odds by default. Always
+request oddsFormat=american (or convert with 1/price) before devigging with
+the American formula.
+
+Usage:
+  ../.venv/bin/python mlb_game_pull.py            # today's MLB games
+  ../.venv/bin/python mlb_game_pull.py --list      # list today's games, no pull
+"""
+import argparse
+import json
+import sys
+import urllib.parse
+import urllib.request
+from datetime import datetime, timedelta, timezone
+from pathlib import Path
+from zoneinfo import ZoneInfo
+
+sys.path.insert(0, str(Path(__file__).resolve().parent))
+from live_trade import client  # noqa: E402  (prod-only client)
+
+HERE = Path(__file__).resolve().parent
+ODDS = "https://api.the-odds-api.com/v4"
+KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
+ET = ZoneInfo("America/New_York")
+# Bookmaker freshness: drop h2h quotes older than this (stale books skew
+# the consensus; e.g. Bovada/MyBookie can lag by hours).
+MAX_BOOK_AGE_H = 12
+
+# Odds API full team name -> Kalshi leg code
+MLB_CODES = {
+    "Arizona Diamondbacks": "ARI", "Atlanta Braves": "ATL",
+    "Baltimore Orioles": "BAL", "Boston Red Sox": "BOS",
+    "Chicago Cubs": "CHC", "Chicago White Sox": "CWS",
+    "Cincinnati Reds": "CIN", "Cleveland Guardians": "CLE",
+    "Colorado Rockies": "COL", "Detroit Tigers": "DET",
+    "Houston Astros": "HOU", "Kansas City Royals": "KC",
+    "Los Angeles Angels": "LAA", "Los Angeles Dodgers": "LAD",
+    "Miami Marlins": "MIA", "Milwaukee Brewers": "MIL",
+    "Minnesota Twins": "MIN", "New York Mets": "NYM",
+    "New York Yankees": "NYY", "Philadelphia Phillies": "PHI",
+    "Pittsburgh Pirates": "PIT", "San Diego Padres": "SD",
+    "San Francisco Giants": "SF", "Seattle Mariners": "SEA",
+    "St. Louis Cardinals": "STL", "Tampa Bay Rays": "TB",
+    "Texas Rangers": "TEX", "Toronto Blue Jays": "TOR",
+    "Washington Nationals": "WSH",
+    # Odds API team naming for the Sacramento-era A's is uncertain
+    # ("Athletics" vs "Sacramento Athletics"); map both defensively.
+    # Kalshi leg-code filter below only admits codes Kalshi actually lists.
+    "Athletics": "ATH", "Sacramento Athletics": "ATH",
+}
+
+
+def _odds_key():
+    return (Path.home() / ".kalshi" / "odds_api_key").read_text().strip()
+
+
+def get_json(url, timeout=30):
+    req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab/0.1"})
+    with urllib.request.urlopen(req, timeout=timeout) as resp:
+        return json.load(resp)
+
+
+def american_to_prob(o):
+    o = float(o)
+    return 100.0 / (o + 100.0) if o > 0 else abs(o) / (abs(o) + 100.0)
+
+
+def devig_consensus(bookmakers, teams, now=None):
+    """Mean devigged P(team) across books -> (cons, n_books, n_stale_dropped,
+    all_stale).
+
+    `teams` = (away_name, home_name) as the Odds API names them; only those
+    two outcomes are averaged (a differently-named outcome in one book's
+    h2h market can't KeyError the average). Drops h2h quotes whose
+    bookmaker last_update is older than MAX_BOOK_AGE_H (stale books skew
+    the consensus). If every book is stale, falls back to the unfiltered
+    set and flags all_stale=True.
+    """
+    now = now or datetime.now(timezone.utc)
+    fresh, stale = [], []
+    for bm in bookmakers or []:
+        try:
+            age_h = (now - datetime.fromisoformat(
+                bm["last_update"].replace("Z", "+00:00"))).total_seconds() / 3600
+        except Exception:
+            age_h = 1e9
+        (fresh if age_h <= MAX_BOOK_AGE_H else stale).append(bm)
+    pool = fresh or stale
+    n_stale_dropped = len(stale) if fresh else 0
+    all_stale = not fresh
+    per_book = []
+    for bm in pool:
+        for m in bm.get("markets", []):
+            if m.get("key") != "h2h":
+                continue
+            outs = {o["name"]: o["price"] for o in m.get("outcomes", [])
+                    if o.get("name") in teams}
+            if len(outs) != 2:
+                continue
+            raw = {k: american_to_prob(v) for k, v in outs.items()}
+            tot = sum(raw.values())
+            if tot <= 0:
+                continue
+            per_book.append({k: v / tot for k, v in raw.items()})
+    if not per_book:
+        return {}, 0, n_stale_dropped, all_stale
+    cons = {t: sum(b[t] for b in per_book) / len(per_book) for t in teams}
+    return cons, len(per_book), n_stale_dropped, all_stale
+
+
+def kalshi_game_events():
+    """Open KXMLBGAME events -> {event_ticker: {leg_code: ticker}}.
+
+    Ticker format observed: KXMLBGAME-26OCT172000TBCLE-TB (series, event,
+    leg). Accepts any ticker whose last segment is a known leg code so a
+    future 4-segment variant (doubleheaders) doesn't silently drop.
+    """
+    out, cursor = {}, None
+    while True:
+        url = f"{KALSHI}/markets?series_ticker=KXMLBGAME&status=open&limit=200"
+        if cursor:
+            url += "&cursor=" + urllib.parse.quote(cursor)
+        d = get_json(url)
+        for m in d.get("markets", []):
+            parts = m["ticker"].split("-")
+            if len(parts) < 3 or parts[0] != "KXMLBGAME":
+                continue
+            event, leg = parts[1], parts[-1]
+            if leg not in MLB_CODES.values():
+                continue
+            out.setdefault(event, {})[leg] = m["ticker"]
+        cursor = d.get("cursor")
+        if not cursor:
+            break
+    return out
+
+
+# Locale-independent month map: %b depends on LC_TIME, so parse the
+# Kalshi event timestamp manually ('26OCT172000TBCLE' -> 2026-10-17 20:00 ET).
+_MON = {"JAN": 1, "FEB": 2, "MAR": 3, "APR": 4, "MAY": 5, "JUN": 6,
+        "JUL": 7, "AUG": 8, "SEP": 9, "OCT": 10, "NOV": 11, "DEC": 12}
+
+
+def event_et_datetime(event_ticker):
+    """'26OCT172000TBCLE' -> aware ET datetime of the event's start.
+
+    Returns None if the ticker segment doesn't parse (never silently
+    matches). Doubleheader-safe: the time component distinguishes G1/G2.
+    """
+    try:
+        seg = event_ticker  # e.g. 26OCT172000TBCLE
+        dt = datetime(2000 + int(seg[0:2]), _MON[seg[2:5].upper()],
+                      int(seg[5:7]), int(seg[7:9]), int(seg[9:11]),
+                      tzinfo=ET)
+        return dt
+    except Exception:
+        return None
+
+
+def book_mid(c, ticker):
+    """Best YES bid/ask in cents -> (mid_prob, bid_c, ask_c).
+
+    Keeps sub-cent float precision (orderbook_fp quotes in dollars support
+    tenth-cent ticks); drops zero-quantity phantom levels. Same
+    get_orderbook schema as hypothesis_reads.book() (verified in daily use).
+    """
+    ob = c.get_orderbook(ticker, depth=10).get("orderbook_fp", {})
+
+    def best(side):
+        lvls = ob.get(side) or []
+        px = [float(p) for p, q in lvls
+              if p is not None and float(q or 0) > 0]
+        if not px:
+            return None
+        return max(px) * 100.0
+
+    yb = best("yes_dollars")
+    nb = best("no_dollars")
+    ya = 100.0 - nb if nb is not None else None
+    if yb is None or ya is None:
+        return None, yb, ya
+    return (yb + ya) / 2 / 100.0, yb, ya
+
+
+def list_games_free():
+    """Today's MLB games via the FREE /events endpoint (no credits)."""
+    key = _odds_key()
+    evs = get_json(f"{ODDS}/sports/baseball_mlb/events?apiKey={key}")
+    now = datetime.now(timezone.utc)
+    upcoming = [e for e in evs
+                if e.get("commence_time")
+                and now <= datetime.fromisoformat(
+                    e["commence_time"].replace("Z", "+00:00"))
+                <= now + timedelta(hours=24)]
+    print(f"{len(upcoming)} MLB games in the next 24h (free /events list):")
+    for e in sorted(upcoming, key=lambda x: x["commence_time"]):
+        print(f"  {e['commence_time'][:16]}Z  {e['away_team']} @ {e['home_team']}")
+
+
+def main():
+    ap = argparse.ArgumentParser()
+    ap.add_argument("--list", action="store_true",
+                    help="list today's games via the free /events endpoint (no credits)")
+    args = ap.parse_args()
+    if args.list:
+        list_games_free()
+        return
+
+    key = _odds_key()
+    games = get_json(f"{ODDS}/sports/baseball_mlb/odds"
+                     f"?apiKey={key}&regions=us&markets=h2h&oddsFormat=american")
+    now = datetime.now(timezone.utc)
+    # "today's games" = next 24h of commence times (catches 8pm ET games
+    # that are tomorrow in UTC, e.g. 2026-10-18T00:00Z for an Oct 17 ET game)
+    todays = [g for g in games
+              if g.get("commence_time")
+              and now <= datetime.fromisoformat(
+                  g["commence_time"].replace("Z", "+00:00"))
+              <= now + timedelta(hours=24)]
+    print(f"{len(todays)} MLB games in the next 24h (as of {now.isoformat()[:16]}Z):")
+    for g in todays:
+        print(f"  {g['commence_time'][:16]}Z  {g['away_team']} @ {g['home_team']}")
+    if not todays:
+        return
+
+    events = kalshi_game_events()
+    c = client()
+    ts = datetime.now(timezone.utc).isoformat()
+    rows = []
+    for g in todays:
+        away = MLB_CODES.get(g["away_team"])
+        home = MLB_CODES.get(g["home_team"])
+        if not away or not home:
+            print(f"  skip {g['away_team']} @ {g['home_team']}: no Kalshi code map")
+            continue
+        # Match the Kalshi event by team codes AND first-pitch time: a
+        # postponed game's stale event (e.g. the rained-out Oct 16 ALCS
+        # Game 4) or a doubleheader's G1/G2 must not cross-match. Pick the
+        # candidate event whose encoded ET start is closest to the game's
+        # commence, requiring it within 3h.
+        commence = datetime.fromisoformat(
+            g["commence_time"].replace("Z", "+00:00"))
+        best_ev, best_gap = None, None
+        for ev, legs in events.items():
+            if away not in legs or home not in legs:
+                continue
+            edt = event_et_datetime(ev)
+            if edt is None:
+                continue
+            gap = abs((edt - commence).total_seconds())
+            if gap <= 3 * 3600 and (best_gap is None or gap < best_gap):
+                best_ev, best_gap = ev, gap
+        if best_ev is None:
+            game_et = commence.astimezone(ET).date().isoformat()
+            print(f"  no Kalshi event for {away}@{home} near {game_et}")
+            continue
+        ev, legs = best_ev, events[best_ev]
+        teams = (g["away_team"], g["home_team"])
+        cons, n_books, n_stale_dropped, all_stale = devig_consensus(
+            g.get("bookmakers"), teams, now)
+        if not cons:
+            print(f"  no book consensus for {away}@{home}")
+            continue
+        for team_name, code in ((g["away_team"], away), (g["home_team"], home)):
+            mid, b, a = book_mid(c, legs[code])
+            cp = cons.get(team_name)
+            dev_c = None if (mid is None or cp is None) else round((mid - cp) * 100, 2)
+            rows.append({
+                "ts": ts, "game": f"{away}@{home}",
+                "event": ev, "ticker": legs[code], "leg": code,
+                "kalshi_mid_c": None if mid is None else round(mid * 100, 2),
+                "kalshi_bid_c": None if b is None else round(b, 2),
+                "kalshi_ask_c": None if a is None else round(a, 2),
+                "consensus_c": None if cp is None else round(cp * 100, 2),
+                "dev_c": dev_c, "n_books": n_books,
+                "stale_books_dropped": n_stale_dropped,
+                "consensus_all_stale": all_stale,
+                "commence": g["commence_time"],
+            })
+            print(f"  {code}: Kalshi {rows[-1]['kalshi_mid_c']}c vs books "
+                  f"{rows[-1]['consensus_c']}c -> dev {dev_c}c "
+                  f"({n_books} books, {n_stale_dropped} stale dropped"
+                  f"{', ALL STALE' if all_stale else ''})")
+    if rows:
+        p = HERE / "results" / "h19_mlb_games.jsonl"
+        p.parent.mkdir(parents=True, exist_ok=True)
+        with p.open("a") as f:
+            for r in rows:
+                f.write(json.dumps(r) + "\n")
+        print(f"appended {len(rows)} rows to {p}")
+
+
+if __name__ == "__main__":
+    main()

```


## Review

### 1. BLOCKERs

* **Kalshi team code mismatches silently drop up to 6 MLB teams:**
  ```python
  "Arizona Diamondbacks": "ARI", ...
  "Chicago White Sox": "CWS", ...
  "Washington Nationals": "WSH", ...
  "Athletics": "ATH", "Sacramento Athletics": "ATH",
  ```
  Kalshi's `KXMLBGAME` series historically uses `AZ` (not `ARI`), `CHW` (not `CWS`), `WAS` (not `WSH`), and `OAK` (or `ATH`) depending on the season, and occasionally 3-letter codes like `KCR`, `SDP`, `SFG`, `TBR`. Because `kalshi_game_events()` filters with `if leg not in MLB_CODES.values(): continue`, any market using Kalshi's variant code is silently discarded during ingestion and will fail to match in `main()`.

* **Doubleheader / 4-segment tickers overwrite each other in `kalshi_game_events()`:**
  ```python
  parts = m["ticker"].split("-")
  if len(parts) < 3 or parts[0] != "KXMLBGAME":
      continue
  event, leg = parts[1], parts[-1]
  ...
  out.setdefault(event, {})[leg] = m["ticker"]
  ```
  The docstring claims to handle a "4-segment variant (doubleheaders)", e.g. `KXMLBGAME-26OCT172000TBCLE-G2-TB`. Extracting `event = parts[1]` drops the middle segment (`G2`), causing Game 1 and Game 2 to collide under the same `event` key in `out` and overwrite one another's leg tickers. Use `"-".join(parts[1:-1])` or `m["event_ticker"]` from the API payload.

* **Kalshi event tickers without a 4-digit HHMM time fail to parse (`event_et_datetime`):**
  ```python
  dt = datetime(2000 + int(seg[0:2]), _MON[seg[2:5].upper()],
                int(seg[5:7]), int(seg[7:9]), int(seg[9:11]),
                tzinfo=ET)
  ```
  Many Kalshi `KXMLBGAME` tickers do not include the `HHMM` timestamp in the ticker string (format is often `KXMLBGAME-25APR17TBCLE-TB` where `seg[7:11]` are team letters `TBCL`, raising `ValueError` on `int(seg[7:9])` and returning `None`). Even when time is present, if a game's scheduled start time shifts or is initially listed as TBD/placeholder while the ticker string stays static, the `gap <= 3 * 3600` check will fail to match. Why parse the ticker string instead of using the market's timestamp fields from the Kalshi API JSON?

---

### 2. MINORs

* **Bookmaker-level `last_update` vs market-level `last_update`:**
  ```python
  age_h = (now - datetime.fromisoformat(
      bm["last_update"].replace("Z", "+00:00"))).total_seconds() / 3600
  ```
  In The Odds API v4, each market entry inside `bm["markets"]` has its own `last_update` timestamp. Checking `bm["last_update"]` checks when the bookmaker metadata was updated, though in `/odds` they usually match when only `h2h` is requested. Using `m["last_update"]` inside the market loop is safer.

* **Home/Away ordering is not verified against the Kalshi ticker:**
  ```python
  if away not in legs or home not in legs:
      continue
  ```
  Checking set membership `{away, home}` matches even if Odds API and Kalshi disagree on which team is home (e.g., neutral-site games or makeup doubleheaders where home/away is swapped). This doesn't corrupt per-leg lookup since legs are keyed by team code, but `game: f"{away}@{home}"` could disagree with the event ticker.

* **API key in URL query string on exception:**
  If `urllib.request.urlopen` raises an `HTTPError` or `URLError`, the exception / traceback can log the full URL including `apiKey=...`.

---

### 3. Missing Context

* **`live_trade.client()` and `get_orderbook` schema:** Cannot verify from the diff alone that `c.get_orderbook(ticker, depth=10)` returns `{"orderbook_fp": {"yes_dollars": [[price, qty], ...], "no_dollars": ...}}` with bids sorted or unsorted (though `max(px)` handles unsorted bids properly assuming the array only contains bids).
* **Exact current-season `KXMLBGAME` ticker format:** Cannot verify whether Kalshi's current MLB markets always include `HHMM` in `parts[1]` or which exact 2/3-letter team abbreviations Kalshi's market-ops team is using this season.

VERDICT: BLOCKER

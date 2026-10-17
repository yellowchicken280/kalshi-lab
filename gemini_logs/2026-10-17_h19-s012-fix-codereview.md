# Code review — h19-s012-fix (2026-10-17)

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
index 0000000..964f951
--- /dev/null
+++ b/scanner/mlb_game_pull.py
@@ -0,0 +1,269 @@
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
+KEY = (Path.home() / ".kalshi" / "odds_api_key").read_text().strip()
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
+def devig_consensus(bookmakers, now=None):
+    """Mean devigged P(team) across books -> ({team: prob}, n_books, n_stale).
+
+    Drops h2h quotes whose bookmaker last_update is older than MAX_BOOK_AGE_H
+    (stale books skew the consensus). If every book is stale, falls back to
+    the unfiltered set and reports them all as stale.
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
+    n_stale = 0 if fresh else len(stale)
+    per_book = []
+    for bm in pool:
+        for m in bm.get("markets", []):
+            if m.get("key") != "h2h":
+                continue
+            outs = {o["name"]: o["price"] for o in m.get("outcomes", [])}
+            if len(outs) != 2:
+                continue
+            raw = {k: american_to_prob(v) for k, v in outs.items()}
+            tot = sum(raw.values())
+            if tot <= 0:
+                continue
+            per_book.append({k: v / tot for k, v in raw.items()})
+    if not per_book:
+        return {}, 0, n_stale
+    teams = list(per_book[0].keys())
+    cons = {t: sum(b[t] for b in per_book) / len(per_book) for t in teams}
+    return cons, len(per_book), n_stale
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
+def event_et_date(event_ticker):
+    """'26OCT172000TBCLE' -> '2026-10-17' (ET calendar date of the event)."""
+    try:
+        seg = event_ticker  # e.g. 26OCT172000TBCLE
+        day = datetime.strptime(seg[:7], "%y%b%d").date()  # 26OCT17
+        return day.isoformat()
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
+    evs = get_json(f"{ODDS}/sports/baseball_mlb/events?apiKey={KEY}")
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
+    games = get_json(f"{ODDS}/sports/baseball_mlb/odds"
+                     f"?apiKey={KEY}&regions=us&markets=h2h&oddsFormat=american")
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
+        # Match the Kalshi event by team codes AND the ET calendar date of
+        # first pitch: a postponed game's stale event (e.g. the rained-out
+        # Oct 16 ALCS Game 4) must not match today's game.
+        game_et = datetime.fromisoformat(
+            g["commence_time"].replace("Z", "+00:00")).astimezone(ET).date().isoformat()
+        match = None
+        for ev, legs in events.items():
+            if away in legs and home in legs and event_et_date(ev) == game_et:
+                match = (ev, legs)
+                break
+        if not match:
+            print(f"  no Kalshi event for {away}@{home} on {game_et}")
+            continue
+        ev, legs = match
+        cons, n_books, n_stale = devig_consensus(g.get("bookmakers"), now)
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
+                "stale_books_dropped": n_stale,
+                "commence": g["commence_time"],
+            })
+            print(f"  {code}: Kalshi {rows[-1]['kalshi_mid_c']}c vs books "
+                  f"{rows[-1]['consensus_c']}c -> dev {dev_c}c "
+                  f"({n_books} books, {n_stale} stale dropped)")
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

* **Doubleheaders overwrite and mis-match each other:**
  ```python
  event, leg = parts[1], parts[-1]
  ...
  out.setdefault(event, {})[leg] = m["ticker"]
  ```
  ```python
  for ev, legs in events.items():
      if away in legs and home in legs and event_et_date(ev) == game_et:
          match = (ev, legs)
          break
  ```
  MLB doubleheaders occur frequently (~30–50 times a season). They cause two distinct bugs here:
  1. If Kalshi uses a 4-segment ticker as anticipated in the docstring (`KXMLBGAME-26OCT17TBCLE-G1-TB`), `parts[1]` (`event`) is identical for Game 1 and Game 2, so Game 2's tickers overwrite Game 1's in `out[event]`.
  2. Even if Kalshi distinguishes `parts[1]` by start time (`26OCT171310TBCLE` vs `26OCT171910TBCLE`), the matching loop only checks `away in legs and home in legs and event_et_date(ev) == game_et` and immediately `break`s on the first dictionary entry. Both games from the Odds API on that date will be matched to the exact same Kalshi event, comparing Game 2's sportsbook odds (different starting pitchers!) against Game 1's Kalshi orderbook. Match on the timestamp encoded in the ticker (`seg[:11]`, `%y%b%d%H%M`) or `m["close_time"]`/`expected_expiration_time`, not just the date.

* **Inverted `n_stale` / `stale_books_dropped` calculation:**
  ```python
  pool = fresh or stale
  n_stale = 0 if fresh else len(stale)
  ...
  "stale_books_dropped": n_stale,
  ```
  When `fresh` is non-empty, `stale` books *were* dropped, yet `n_stale` is set to `0`. When `fresh` is empty, it falls back to using `stale` (so 0 books were dropped and all books used are stale), yet `stale_books_dropped` is set to `len(stale)`. Any downstream filter checking `stale_books_dropped` or assuming `n_books` are fresh when `stale_books_dropped == 0` will ingest corrupt metadata.

---

### 2. MINORs

* **Locale-dependent date parsing:**
  ```python
  day = datetime.strptime(seg[:7], "%y%b%d").date()  # 26OCT17
  ```
  `%b` parses month names according to the process's current `LC_TIME` locale. On a non-English locale, this will raise `ValueError` and `event_et_date` will silently return `None`, matching nothing.

* **Module-level file read crashes `--help` or imports if key is missing:**
  ```python
  KEY = (Path.home() / ".kalshi" / "odds_api_key").read_text().strip()
  ```
  Move inside `main()` or a helper so importing the module in tests doesn't fail with `FileNotFoundError`.

* **Fragile outcome key matching in `devig_consensus`:**
  ```python
  teams = list(per_book[0].keys())
  cons = {t: sum(b[t] for b in per_book) / len(per_book) for t in teams}
  ```
  If any bookmaker in the response has a non-h2h or slightly differently named outcome in its h2h market, `b[t]` raises `KeyError`. Safer to filter outcomes explicitly to `{g["away_team"], g["home_team"]}`.

* **Athletic's relocation naming:**
  ```python
  "Athletics": "ATH", "Sacramento Athletics": "ATH",
  ```
  Verify whether legacy feeds or Kalshi still use `"Oakland Athletics"` or `"OAK"` respectively.

---

### 3. Missing Context

* **`live_trade.client().get_orderbook(ticker, depth=10)` return schema:** Cannot verify from this diff alone whether `orderbook_fp` returns levels sorted or unsorted (though `max(px)` handles order for bids), or whether `yes_dollars` / `no_dollars` elements are always 2-tuples `[price, qty]`.
* **Exact Kalshi ticker naming for MLB:** Whether `KXMLBGAME` event tickers encode `away` vs `home` order (if an away/home series swaps venues mid-week or in a home-and-home, `away in legs and home in legs` is order-agnostic, which is fine unless Kalshi lists both in the same window).

VERDICT: BLOCKER

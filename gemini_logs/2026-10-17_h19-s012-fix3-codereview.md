# Code review — h19-s012-fix3 (2026-10-17)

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
index 0000000..1c1c297
--- /dev/null
+++ b/scanner/mlb_game_pull.py
@@ -0,0 +1,278 @@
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
+
+
+sys.path.insert(0, str(Path(__file__).resolve().parent))
+from live_trade import client  # noqa: E402  (prod-only client)
+
+HERE = Path(__file__).resolve().parent
+ODDS = "https://api.the-odds-api.com/v4"
+KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
+# Bookmaker freshness: drop h2h quotes older than this (stale books skew
+# the consensus; e.g. Bovada/MyBookie can lag by hours).
+MAX_BOOK_AGE_H = 12
+
+# (No team-code table: matching is by Kalshi's own yes_sub_title short
+# names, so Kalshi's code variants can never silently drop a game.)
+
+def _odds_key():
+    return (Path.home() / ".kalshi" / "odds_api_key").read_text().strip()
+
+
+def get_json(url, timeout=30):
+    req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab/0.1"})
+    try:
+        with urllib.request.urlopen(req, timeout=timeout) as resp:
+            return json.load(resp)
+    except Exception as e:
+        # Never leak the Odds API key into tracebacks/logs via the URL.
+        raise RuntimeError(f"GET failed: {str(e)[:200]}".replace(
+            _odds_key(), "apiKey=<redacted>")) from e
+
+
+def short_name(full):
+    """'Tampa Bay Rays' -> 'Tampa Bay' (matches Kalshi's yes_sub_title)."""
+    parts = full.split()
+    return " ".join(parts[:-1]) if len(parts) > 1 else full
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
+    """Open KXMLBGAME events.
+
+    Returns {event_ticker: {"legs": {leg_code: ticker},
+                            "names": {leg_code: yes_sub_title},
+                            "occurrence": occurrence_datetime or None}}.
+
+    Uses the API payload's own event_ticker / occurrence_datetime /
+    yes_sub_title fields — never parses team codes or timestamps out of
+    the ticker string, so Kalshi's team-code variants (AZ vs ARI, CHW vs
+    CWS, ...) and 4-segment doubleheader tickers can't silently drop or
+    cross-match games.
+    """
+    out, cursor = {}, None
+    while True:
+        url = f"{KALSHI}/markets?series_ticker=KXMLBGAME&status=open&limit=200"
+        if cursor:
+            url += "&cursor=" + urllib.parse.quote(cursor)
+        d = get_json(url)
+        for m in d.get("markets", []):
+            leg = m["ticker"].split("-")[-1]
+            ev = m.get("event_ticker") or "-".join(m["ticker"].split("-")[:-1])
+            e = out.setdefault(ev, {"legs": {}, "names": {},
+                                    "occurrence": m.get("occurrence_datetime")})
+            e["legs"][leg] = m["ticker"]
+            if m.get("yes_sub_title"):
+                e["names"][leg] = m["yes_sub_title"]
+        cursor = d.get("cursor")
+        if not cursor:
+            break
+    return out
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
+        away_short, home_short = short_name(g["away_team"]), short_name(g["home_team"])
+        # Match the Kalshi event by team-name SET (Kalshi's own
+        # yes_sub_title) AND occurrence time: a postponed game's stale
+        # event (e.g. the rained-out Oct 16 ALCS Game 4) or a
+        # doubleheader's G1/G2 must not cross-match. Pick the candidate
+        # event whose occurrence_datetime is closest to the game's
+        # commence, requiring it within 3h.
+        commence = datetime.fromisoformat(
+            g["commence_time"].replace("Z", "+00:00"))
+        best_ev, best_gap = None, None
+        for ev, info in events.items():
+            if set(info["names"].values()) != {away_short, home_short}:
+                continue
+            occ = info.get("occurrence")
+            try:
+                occ_dt = datetime.fromisoformat(occ.replace("Z", "+00:00"))
+            except Exception:
+                continue
+            gap = abs((occ_dt - commence).total_seconds())
+            if gap <= 3 * 3600 and (best_gap is None or gap < best_gap):
+                best_ev, best_gap = ev, gap
+        if best_ev is None:
+            print(f"  no Kalshi event for {g['away_team']} @ {g['home_team']}")
+            continue
+        info = events[best_ev]
+        legs, names = info["legs"], info["names"]
+        # map Odds API away/home onto Kalshi leg codes via the subtitles
+        leg_of = {v: k for k, v in names.items()}
+        away_leg, home_leg = leg_of[away_short], leg_of[home_short]
+        teams = (g["away_team"], g["home_team"])
+        cons, n_books, n_stale_dropped, all_stale = devig_consensus(
+            g.get("bookmakers"), teams, now)
+        if not cons:
+            print(f"  no book consensus for {away}@{home}")
+            continue
+        for team_name, code in ((g["away_team"], away_leg), (g["home_team"], home_leg)):
+            mid, b, a = book_mid(c, legs[code])
+            cp = cons.get(team_name)
+            dev_c = None if (mid is None or cp is None) else round((mid - cp) * 100, 2)
+            rows.append({
+                "ts": ts, "game": f"{away_leg}@{home_leg}",
+                "event": best_ev, "ticker": legs[code], "leg": code,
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

* **Broken MLB team-name stripping (`short_name`)**:
  ```python
  def short_name(full):
      """'Tampa Bay Rays' -> 'Tampa Bay' (matches Kalshi's yes_sub_title)."""
      parts = full.split()
      return " ".join(parts[:-1]) if len(parts) > 1 else full
  ```
  Dropping only the last word breaks for two-word MLB mascots: `"Boston Red Sox"` becomes `"Boston Red"`, `"Chicago White Sox"` becomes `"Chicago White"`, and `"Toronto Blue Jays"` becomes `"Toronto Blue"`. Also, teams sharing a city (NY Yankees/Mets, LA Dodgers/Angels, Chicago Cubs/White Sox) are frequently distinguished in Kalshi `yes_sub_title` (e.g., `"New York Y"` or `"NY Yankees"` vs `"New York"`). Every game involving these teams will fail the `set(info["names"].values()) != {away_short, home_short}` check and be silently skipped.

* **`NameError` crash when a game has no bookmaker odds**:
  ```python
          if not cons:
              print(f"  no book consensus for {away}@{home}")
              continue
  ```
  `away` and `home` are not defined anywhere in `main()`. If the Odds API returns an event early in the day before books post `h2h` lines, the script crashes mid-loop instead of continuing to the remaining games.

* **Kalshi v2 `/markets` endpoint does not return `occurrence_datetime` on market objects**:
  ```python
          for m in d.get("markets", []):
              ...
              e = out.setdefault(ev, {"legs": {}, "names": {},
                                      "occurrence": m.get("occurrence_datetime")})
  ```
  and
  ```python
              occ = info.get("occurrence")
              try:
                  occ_dt = datetime.fromisoformat(occ.replace("Z", "+00:00"))
              except Exception:
                  continue
  ```
  In Kalshi's v2 API, market objects returned by `/markets` contain `open_time`, `close_time`, `expiration_time`, and `expected_expiration_time` — not `occurrence_datetime`. Because `occ` is always `None`, `occ.replace(...)` raises `AttributeError`, caught by `except Exception: continue`, causing **100% of games to fail matching** (`no Kalshi event for ...`).

* **API key leak via exception chaining**:
  ```python
      except Exception as e:
          # Never leak the Odds API key into tracebacks/logs via the URL.
          raise RuntimeError(f"GET failed: {str(e)[:200]}".replace(
              _odds_key(), "apiKey=<redacted>")) from e
  ```
  Using `from e` attaches the original `urllib` exception (`__cause__`), whose unredacted message or `.url` attribute (on `HTTPError`) Python prints in full right above the `RuntimeError` in the traceback. Use `from None` (and note that if `_odds_key()` itself fails or is empty, `.replace("", ...)` corrupts the string).

---

### 2. MINORs

* **Cross-matching doubleheaders**:
  In `main()`, multiple games in `todays` can match the same `best_ev` (e.g., Game 1 and Game 2 of a traditional doubleheader are usually < 3.5 hours apart, so if only one Kalshi event is open or if both games are within 3h of one event's timestamp, both Odds API games map to the same Kalshi `event_ticker`).

---

### 3. Missing Context

* **`live_trade.client()`**: Cannot verify from this diff whether `c.get_orderbook(ticker, depth=10)` returns `"orderbook_fp"` with string/float tuples in `yes_dollars` / `no_dollars` (Kalshi's raw REST API returns `"orderbook": {"yes": [[price_cents, qty], ...], "no": ...}`, so this relies on `live_trade` using a wrapper or newer API version that provides `orderbook_fp`).
* **Kalshi's exact `yes_sub_title` strings for `KXMLBGAME`**: Needed to write the exact mapping from Odds API `full` team names.

VERDICT: BLOCKER

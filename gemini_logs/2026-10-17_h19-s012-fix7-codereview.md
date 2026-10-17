# Code review — h19-s012-fix7 (2026-10-17)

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
index 0000000..1302693
--- /dev/null
+++ b/scanner/mlb_game_pull.py
@@ -0,0 +1,335 @@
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
+        # from None: chaining (from e) would print the original urllib
+        # exception, whose message/url can carry the unredacted key.
+        # Redact BEFORE truncating so a cut can't split the key.
+        key = ""
+        try:
+            key = _odds_key()
+        except Exception:
+            pass
+        msg = str(e).replace(key, "apiKey=<redacted>") if key else str(e)
+        raise RuntimeError(f"GET failed: {msg[:200]}") from None
+
+
+def _words(s):
+    return s.lower().split()
+
+
+def subtitle_matches(sub, full):
+    """True if Kalshi's yes_sub_title appears as a contiguous word run
+    inside the Odds API team name.
+
+    Handles every Kalshi naming convention without a code table:
+    'Tampa Bay' in 'Tampa Bay Rays'; 'Boston Red Sox' in 'Boston Red Sox';
+    'Red Sox' in 'Boston Red Sox'. Same-city teams ('New York Yankees'
+    vs 'New York Mets') disambiguate by longest match in match_legs().
+    """
+    sw, fw = _words(sub), _words(full)
+    return any(fw[i:i + len(sw)] == sw for i in range(len(fw) - len(sw) + 1))
+
+
+def match_legs(names, away_full, home_full):
+    """Map Odds API (away, home) team names onto Kalshi leg codes.
+
+    names: {leg_code: yes_sub_title}. Returns (away_leg, home_leg) or
+    (None, None) when no unique bijection exists (never silently
+    cross-matches).
+    """
+    cands = {}
+    for team in (away_full, home_full):
+        c = [leg for leg, sub in names.items() if subtitle_matches(sub, team)]
+        # longest subtitle wins ties (disambiguates same-city teams)
+        c.sort(key=lambda leg: -len(_words(names[leg])))
+        cands[team] = c
+    ca, ch = cands[away_full], cands[home_full]
+    if not ca or not ch:
+        return None, None
+    if ca[0] != ch[0]:
+        return ca[0], ch[0]
+    # both prefer the same leg: try the runner-up on either side
+    if len(ca) > 1 and ca[1] != ch[0]:
+        return ca[1], ch[0]
+    if len(ch) > 1 and ch[1] != ca[0]:
+        return ca[0], ch[1]
+    return None, None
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
+
+    def market_age_h(bm, m):
+        # Prefer the h2h market's own last_update; the bookmaker-level
+        # stamp can reflect other markets. Missing stamp -> very stale.
+        for src in (m.get("last_update"), bm.get("last_update")):
+            try:
+                return (now - datetime.fromisoformat(
+                    src.replace("Z", "+00:00"))).total_seconds() / 3600
+            except Exception:
+                continue
+        return 1e9
+
+    fresh, stale = [], []
+    for bm in bookmakers or []:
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
+            entry = ({k: v / tot for k, v in raw.items()},
+                     market_age_h(bm, m))
+            (fresh if entry[1] <= MAX_BOOK_AGE_H else stale).append(entry)
+    pool = fresh or stale
+    n_stale_dropped = len(stale) if fresh else 0
+    all_stale = not fresh
+    per_book = [p for p, _ in pool]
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
+    used_events = set()
+    for g in todays:
+        # Match the Kalshi event by team names (Kalshi's own yes_sub_title,
+        # via match_legs) AND occurrence time: a postponed game's stale
+        # event (e.g. the rained-out Oct 16 ALCS Game 4) or a
+        # doubleheader's G1/G2 must not cross-match. Pick the candidate
+        # event whose occurrence_datetime is closest to the game's
+        # commence, requiring it within 3h.
+        commence = datetime.fromisoformat(
+            g["commence_time"].replace("Z", "+00:00"))
+        best_ev, best_gap, best_legs = None, None, None
+        for ev, info in events.items():
+            if ev in used_events:
+                continue  # one Kalshi event per Odds game: no doubleheader
+                          # cross-matching within a run
+            away_leg, home_leg = match_legs(
+                info["names"], g["away_team"], g["home_team"])
+            if away_leg is None:
+                continue
+            occ = info.get("occurrence")
+            try:
+                occ_dt = datetime.fromisoformat(occ.replace("Z", "+00:00"))
+            except Exception:
+                continue
+            gap = abs((occ_dt - commence).total_seconds())
+            if gap <= 3 * 3600 and (best_gap is None or gap < best_gap):
+                best_ev, best_gap = ev, gap
+                best_legs = (away_leg, home_leg)
+        if best_ev is None:
+            print(f"  no Kalshi event for {g['away_team']} @ {g['home_team']}")
+            continue
+        used_events.add(best_ev)
+        info = events[best_ev]
+        legs = info["legs"]
+        away_leg, home_leg = best_legs
+        teams = (g["away_team"], g["home_team"])
+        cons, n_books, n_stale_dropped, all_stale = devig_consensus(
+            g.get("bookmakers"), teams, now)
+        if not cons:
+            print(f"  no book consensus for {g['away_team']} @ {g['home_team']}")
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

* **Kalshi API v2 markets endpoint does not return `occurrence_datetime`**, causing every game to fail matching and silently drop:
  ```python
  e = out.setdefault(ev, {"legs": {}, "names": {},
                          "occurrence": m.get("occurrence_datetime")})
  ...
  occ = info.get("occurrence")
  try:
      occ_dt = datetime.fromisoformat(occ.replace("Z", "+00:00"))
  except Exception:
      continue
  ```
  In Kalshi Trade API v2, market objects on `/trade-api/v2/markets` have `expected_expiration_time`, `expiration_time`, `close_time`, and `open_time` — there is no `occurrence_datetime` field on the market object. `m.get("occurrence_datetime")` will always return `None`, `occ.replace(...)` will raise `AttributeError`, the `except Exception: continue` block will swallow it, and the script will report `"no Kalshi event for ..."` for every single game.

* **Punctuation / alias mismatch in `subtitle_matches` drops valid MLB teams (e.g., St. Louis Cardinals, Oakland Athletics)**:
  ```python
  def _words(s):
      return s.lower().split()
  ```
  If Kalshi's `yes_sub_title` is `"St. Louis"` or `"St Louis"` and The Odds API returns the other (or Kalshi uses `"Athletics"` / `"A's"` while Odds API uses `"Oakland Athletics"` / `"Athletics"`), `_words` does not normalize punctuation (`.`, `'`) or city-less aliases.

* **`match_legs` throws `ZeroDivisionError` if `away_full == home_full`** (or if `names` is malformed):
  Not a division error, but if `away_full == home_full` (corrupted feed), `cands` overwrites the key. More importantly, in `american_to_prob(o)`:
  ```python
  def american_to_prob(o):
      o = float(o)
      return 100.0 / (o + 100.0) if o > 0 else abs(o) / (abs(o) + 100.0)
  ```
  If a bookmaker returns invalid American odds in `(-100, 100)` (e.g. `0` or decimal odds `1.91` if `oddsFormat` parameter is ever ignored or changed), `american_to_prob` silently computes nonsensical probabilities (e.g., `o = 0` -> `0.0`, `o = 1.91` -> `0.981`). Assert `abs(o) >= 100`.

### 2. MINORs

* **Doubleheader greedy matching order in `main()`**:
  ```python
  for g in todays:
  ```
  `todays` is not sorted by `commence_time` before the matching loop (unlike in `list_games_free`). If `games` from the Odds API is out of chronological order during a doubleheader where G1 and G2 are < 3 hours apart (or one is delayed), greedy matching with `used_events` can pair the first-processed game with the wrong Kalshi event, leaving the other game with a worse match or no match. Sort `todays` by `commence_time` first.

* **Sub-optimal tie-breaking in `match_legs`**:
  ```python
  if len(ca) > 1 and ca[1] != ch[0]:
      return ca[1], ch[0]
  if len(ch) > 1 and ch[1] != ca[0]:
      return ca[0], ch[1]
  ```
  If both `ca` and `ch` have 2 candidates and `ca[0] == ch[0]`, this unconditionally forces `away` to take its runner-up `ca[1]` even if `ca[0]` was a 3-word match for `away` and only a 1-word match for `home`. (Unlikely to trigger with standard 2-leg Kalshi events where each `yes_sub_title` is distinct, but the fallback logic is asymmetric).

* **Unauthenticated public `get_json` for Kalshi markets**:
  `kalshi_game_events()` hits `https://api.elections.kalshi.com/trade-api/v2/markets` via raw `urllib` without auth headers or rate-limit backoff, whereas `live_trade.client()` is already imported and initialized.

### 3. Missing Context

* **`live_trade.client().get_orderbook(ticker, depth=10)` return schema**: Cannot verify from the diff alone that `c.get_orderbook` returns `{"orderbook_fp": {"yes_dollars": [[price, qty], ...], "no_dollars": ...}}` with bids sorted or unsorted (though `max(px)` handles sort order for bids).

VERDICT: BLOCKER

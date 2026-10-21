# Code review — h31-ningbo-v5 (2026-10-21)

- model: gemini-4-argon
- thinking: high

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
diff --git a/scanner/h31_ningbo_read.py b/scanner/h31_ningbo_read.py
new file mode 100644
index 0000000..a9c2e9b
--- /dev/null
+++ b/scanner/h31_ningbo_read.py
@@ -0,0 +1,259 @@
+#!/usr/bin/env python3
+"""H-031 day-N read: Ningbo Open home-nation premium, Polymarket vs Kalshi.
+
+dev = PM outcome price - Kalshi YES mid, per player leg.
+Splits legs by player nationality (Chinese vs non-Chinese).
+Free: Kalshi API + Polymarket Gamma public API.
+Appends to results/h31_ningbo.jsonl. Fail-loud on fetch errors.
+"""
+import datetime
+import json
+import sys
+import time
+import urllib.parse
+import urllib.request
+
+CHINESE_RAW = {"Guo Hanyu", "Yuan Yue", "Wang Xinyu", "Wang Yafan",
+               "Bai Zhuoxuan", "Xiyu Wang", "Ma Yexin", "Zhu Lin", "Zhang Shuai",
+               "Zheng Qinwen", "Wei Sijia"}
+
+
+def norm(name):
+    """Order-insensitive name key: 'Yuan Yue' and 'Yue Yuan' -> 'yue yuan'."""
+    return " ".join(sorted(str(name).lower().split()))
+
+
+CHINESE = {norm(n) for n in CHINESE_RAW}
+CHINESE_LAST = {"guo", "yuan", "wang", "bai", "ma", "zhu", "zhang",
+                "zheng", "wei"}
+
+
+def is_chinese(name):
+    """Full-name match OR family-name match (robust to last-name-only
+    venue listings)."""
+    toks = norm(name).split()
+    return norm(name) in CHINESE or (toks and toks[-1] in CHINESE_LAST)
+
+UA = {"User-Agent": "kalshi-lab/1.0"}
+KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
+
+
+def get(url, timeout=30):
+    req = urllib.request.Request(url, headers=UA)
+    return json.load(urllib.request.urlopen(req, timeout=timeout))
+
+
+def gamma_ningbo():
+    # /public-search paginates via &page= (dict shape {'events': [...]}).
+    seen = {}
+    for page in range(1, 6):
+        data = get("https://gamma-api.polymarket.com/public-search?q=Ningbo"
+                   + (f"&page={page}" if page > 1 else ""))
+        evs = data if isinstance(data, list) else data.get("events", [])
+        if not evs:
+            break
+        for e in evs:
+            t = e.get("title") or ""
+            # "Ningbo Open" (tennis) only — the raw q=Ningbo search also
+            # catches e.g. CBA basketball's Ningbo Rockets.
+            if "Ningbo Open" in t and e.get("slug"):
+                seen[e["slug"]] = e
+        time.sleep(1)  # don't burst-trip the rate limiter (429s seen)
+    return seen
+
+
+def kalshi_ningbo():
+    out, cursor = [], None
+    while True:
+        url = (f"{KALSHI}/markets?series_ticker=KXWTAMATCH&limit=200"
+               f"&status=open" + (f"&cursor={cursor}" if cursor else ""))
+        d = get(url)
+        for m in d.get("markets", []):
+            if "ningbo" in (m.get("rules_primary") or "").lower():
+                out.append(m)
+        cursor = d.get("cursor")
+        if not cursor:
+            break
+    return out
+
+
+def kalshi_mid_spread(c, ticker):
+    """Canonical orderbook_fp parse: YES/NO lists are BIDS ascending;
+    best bid = last element; YES ask = 1 - best NO bid. (AGENTS.md)
+    Returns (mid, spread_c) or (None, None) if not two-sided."""
+    ob = c.get_orderbook(ticker, depth=10).get("orderbook_fp", {}) or {}
+
+    def best_bid(key):
+        lvls = [(float(p), float(q)) for p, q in (ob.get(key) or [])
+                if p is not None and float(q or 0) > 0]
+        return max((p for p, _ in lvls), default=None)
+
+    yb, nb = best_bid("yes_dollars"), best_bid("no_dollars")
+    if yb is None or nb is None:
+        return None, None
+    mid, spread = (yb + (1.0 - nb)) / 2.0, ((1.0 - nb) - yb) * 100
+    return mid, spread
+
+
+def main():
+    sys.path.insert(0, ".")
+    from live_trade import client  # prod-only client
+    c = client()
+
+    gamma = gamma_ningbo()
+    kalshi = kalshi_ningbo()
+    print(f"gamma Ningbo events: {len(gamma)}; kalshi Ningbo markets: {len(kalshi)}",
+          file=sys.stderr)
+
+    # index kalshi legs by EVENT: both players must match the gamma
+    # event's two outcomes, and the event dates must agree within 2 days.
+    # (Argon BLOCKER: name-only cand[0] could pair different rounds.)
+    now = datetime.datetime.now(datetime.timezone.utc)
+    kalshi_events = {}
+    for m in kalshi:
+        p = norm(m.get("yes_sub_title") or "")
+        if not p:
+            continue
+        ev = kalshi_events.setdefault(m["event_ticker"],
+                                      {"players": {}, "occurrence": None})
+        ev["players"][p] = m["ticker"]
+        occ = m.get("occurrence_datetime") or m.get("expected_expiration_time")
+        if occ:
+            try:
+                ev["occurrence"] = datetime.datetime.fromisoformat(
+                    occ.replace("Z", "+00:00"))
+            except Exception:
+                pass
+
+    day = now.date().isoformat()
+    rows = []
+    for slug, e in gamma.items():
+        # liveness: only upcoming matches (startTime in the future),
+        # and neither the event nor the market closed.
+        try:
+            st = datetime.datetime.fromisoformat(
+                (e.get("startTime") or "").replace("Z", "+00:00"))
+        except Exception:
+            st = None
+        if st is None or st <= now or e.get("closed"):
+            continue
+        mkts = e.get("markets") or []
+        if not mkts:
+            ev = get("https://gamma-api.polymarket.com/events?slug="
+                     + urllib.parse.quote(slug))
+            ev = ev[0] if isinstance(ev, list) and ev else {}
+            mkts = ev.get("markets") or []
+        # main match-winner market only: question == event title;
+        # PM book must be genuinely quoted — outcomePrices falls back
+        # to last-trade on illiquid books (Argon BLOCKER). Gate on a
+        # real two-sided book: 0 < bid <= ask < 1, spread <= 5c.
+        title = (e.get("title") or "").strip()
+
+        def pm_quoted(m):
+            try:
+                bb, ba = float(m["bestBid"]), float(m["bestAsk"])
+            except (TypeError, ValueError):
+                return False
+            return 0.0 < bb <= ba < 1.0 and (ba - bb) <= 0.05
+
+        mk = next((m for m in mkts
+                   if (m.get("question") or "").strip() == title
+                   and not m.get("closed") and pm_quoted(m)), None)
+        if mk is None:
+            continue
+        # PM mid from the BBO, not outcomePrices: the display price is
+        # the last trade (biased up to ±2.5c inside the 5c spread gate),
+        # while the Kalshi side is measured at the BBO mid (Argon v4).
+        # The market is binary on outs[0]: mid_A = (bb+ba)/2,
+        # mid_B = 1 - mid_A.
+        bb, ba = float(mk["bestBid"]), float(mk["bestAsk"])
+        pm_spread_c = round((ba - bb) * 100, 2)
+        pm_mids = [(bb + ba) / 2.0, 1.0 - (bb + ba) / 2.0]
+        outs = mk.get("outcomes") or []
+        prices = mk.get("outcomePrices") or []
+        if isinstance(outs, str):  # Gamma sometimes returns repr-strings
+            try:
+                outs = json.loads(outs)
+            except Exception:
+                outs = []
+        if isinstance(prices, str):
+            try:
+                prices = json.loads(prices)
+            except Exception:
+                prices = []
+        if not outs or not prices or len(outs) != len(prices):
+            continue
+        # event-level pairing: gamma's two outcomes must equal the
+        # kalshi event's two players (order-insensitive), and the event
+        # dates must agree within 2 days (Kalshi occurrence_datetimes
+        # go stale when matches are rescheduled — seen 2026-10-21:
+        # three Ningbo events still carried the original Oct 21
+        # 08:00Z occurrence while Gamma had them at Oct 22 05:00–11:00Z).
+        gout = {norm(o) for o in outs}
+        kev = None
+        for v in kalshi_events.values():
+            if set(v["players"]) != gout:
+                continue
+            occ = v["occurrence"]
+            if occ is None or st is None:
+                continue
+            if abs((st.date() - occ.date()).days) <= 2:
+                kev = v
+                break
+        for (out, _pr), pm_mid in zip(zip(outs, prices), pm_mids):
+            out_n = norm(out)
+            row = {"day": day, "gamma_slug": slug,
+                   "gamma_title": e.get("title"), "player": str(out).strip(),
+                   "pm_price": round(pm_mid, 4), "pm_spread_c": pm_spread_c,
+                   "is_chinese": is_chinese(out),
+                   "kalshi_ticker": None, "kalshi_mid": None, "dev_c": None}
+            if kev is not None:
+                ticker = kev["players"][out_n]
+                row["kalshi_ticker"] = ticker
+                mid, spread = kalshi_mid_spread(c, ticker)
+                # stub-book gate: skip legs with >5c spreads
+                if mid is not None and spread is not None and spread <= 5.0:
+                    row["kalshi_mid"] = round(mid, 4)
+                    row["kalshi_spread_c"] = round(spread, 2)
+                    row["dev_c"] = round((pm_mid - mid) * 100, 2)
+            rows.append(row)
+
+    with open("results/h31_ningbo.jsonl", "a") as f:
+        for r in rows:
+            f.write(json.dumps(r) + "\n")
+
+    paired = [r for r in rows if r["dev_c"] is not None]
+    # Match-level classification (Argon v3): in a binary match
+    # dev_A + dev_B ~= 0, so leg-level buckets contaminate each other
+    # (a CN leg's opponent mirrors it into the control; CN-vs-CN
+    # matches cancel inside the treatment). Treatment = signed dev of
+    # the Chinese leg in exactly-one-Chinese matches; control = one
+    # |dev| per zero-Chinese match; CN-vs-CN matches excluded.
+    by_match = {}
+    for r in paired:
+        by_match.setdefault(r["gamma_slug"], []).append(r)
+    ch, nc = [], []
+    for legs in by_match.values():
+        n_cn = sum(1 for r in legs if r["is_chinese"])
+        if n_cn == 1:
+            ch.append(next(r["dev_c"] for r in legs if r["is_chinese"]))
+        elif n_cn == 0:
+            # average |dev| across the paired legs: the two Kalshi
+            # legs have independent books, so |dev_A| != |dev_B|
+            nc.append(sum(abs(r["dev_c"]) for r in legs) / len(legs))
+
+    def mean(x):
+        return sum(x) / len(x) if x else float("nan")
+    print(f"matches: {len(by_match)} paired ({len(ch)} with a Chinese player, "
+          f"{len(nc)} all-non-Chinese)")
+    print(f"Chinese legs: n={len(ch)} mean dev {mean(ch):+.2f}c  (predicts >=+2c)")
+    print(f"non-Chinese matches: n={len(nc)} mean |dev| {mean(nc):.2f}c  (predicts <=1c)")
+    for r in paired:
+        tag = "CN" if r["is_chinese"] else "  "
+        km = f"{r['kalshi_mid'] * 100:5.1f}" if r["kalshi_mid"] is not None else "  ---"
+        print(f"  {tag} {r['player'][:22]:24s} PM {r['pm_price'] * 100:5.1f} "
+              f"Kalshi {km} dev {r['dev_c']:+.2f}c")
+
+
+if __name__ == "__main__":
+    main()
diff --git a/scanner/hypotheses.md b/scanner/hypotheses.md
index 5c5d4f9..911f5e2 100644
--- a/scanner/hypotheses.md
+++ b/scanner/hypotheses.md
@@ -194,6 +194,15 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   hypothesis direction; the <2h bucket remains empty (needs the
   evening-PT read the watch owner was flagged about 9 times).
   Last new data Oct 18 (day 2) — not STALLED. Stays TESTING.
+  2026-10-21: NO NEW SNAPSHOT — tennis_clv.py still quota-blocked
+  (Odds API 0 remaining, 500/500 used; the /odds call returns a
+  quota-error string and the script dies with TypeError on
+  string-indices, same as Oct 19–20 — it does not fail loud).
+  Standing data: 205 rows / 15 snapshots, 67 underdog legs,
+  mean dev_c +1.12c, 63/67 positive — still opposite of the
+  hypothesis direction; the <2h bucket remains empty (needs the
+  evening-PT read the watch owner was flagged about 9 times).
+  Last new data Oct 18 (day 3) — not STALLED. Stays TESTING.
 - **Verdict:** pending.
 
 ### H-002 — Books and Kalshi diverge more in-play than pre-game
@@ -362,6 +371,8 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   festival's gala (Oct 26–Nov 4, verified today) — a natural phase-1b
   follow-up, but phase 1 printed flat at LFF so it stays a note, not a
   new hypothesis (learnings constraint). Stays TESTING.
+  2026-10-21: no change — next reads (c) wide release, (d) +14d. Last
+  substantive data Oct 18 (day 3); not STALLED. Stays TESTING.
 ### H-006 — Divisional underdog premium on Kalshi NFL moneylines
 - **Proposed:** 2026-10-03
 - **Status:** TESTING
@@ -534,6 +545,22 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   MIA@NYJ) + MNF Oct 26 KC@SEA close the window Oct 26; verdict
   after. Note: interim uses latest pre-kickoff reads; the final
   verdict uses ~24h-out reads per the Test. Stays TESTING.
+  2026-10-21 (interim, latest pre-kickoff read per leg from
+  clv_snapshots.jsonl; game-code split re-derived with the 7-char
+  date prefix — the 6-char parse silently put every game in
+  non-div): 14 divisional underdog legs — mean dev +0.17c, median
+  +0.59c; 41 non-divisional underdog legs — mean +0.07c, median
+  +0.14c. Gap (div − nondiv) = +0.11c mean — direction matches
+  the predicted divisional premium but remains far below the
+  predicted ≥+2c; div sample 14/15 (one short of the bar).
+  Divisional legs range −2.91c (CIN) to +0.98c (TEN). DATA FREEZE
+  WARNING: clv_snapshots.jsonl's last row is 2026-10-18T23:18Z —
+  the 2h watch's NFL snapshots are quota-blocked too (Odds API 0
+  remaining), so the Oct 25 slate and MNF Oct 26 reads only land
+  if the quota resets before Oct 24–25; otherwise the verdict uses
+  the frozen Oct 18 panel. Note: interim uses latest pre-kickoff
+  reads; the final verdict uses ~24h-out reads per the Test after
+  the window closes Oct 26. Stays TESTING.
 - **Verdict:** —
 
 ### H-004 — Daily weather ladders overprice warmth
@@ -563,6 +590,12 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   artifact); the NWS grid box must match the settlement station.
   S-002 now consumed by this hypothesis (21-day clock reset ~Nov 10).
   Stays TESTING.
+  2026-10-21 (day-2, via h4_weather_read.py, this cron): NYC bias
+  −0.75°F (AGAINST the predicted warm direction), CHI +0.97°F (in
+  the predicted direction, below the ~2°F bar); LAX failed the
+  completeness gate (3 two-sided, 3 zero-bid — honest error row, no
+  fabricated mean). Panel (n=3 city-days): mixed signs, too thin for
+  a verdict. Stays TESTING.
 - **Verdict:** —
 
 ### H-005 — September CPI ladder overprices the high tail
@@ -897,6 +930,12 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   two-sided), seventh thin day out of thirteen. Still 4 fit reads,
   mean −0.23c — against the predicted ≥+0.75c and far too thin for a
   verdict. Operational note stands. Stays TESTING.
+  2026-10-21 (day 14, via hypothesis_reads.py --h10): KXBTCD-26OCT2112
+  thin again near $84k — kink_fit_c not computable (needs ≥4
+  two-sided), eighth thin day out of fourteen. Still 4 fit reads,
+  mean −0.23c — against the predicted ≥+0.75c and far too thin for a
+  verdict. Operational note stands (flagged since 10-10). Stays
+  TESTING.
 - **Verdict:** —
 
 ### H-011 — Daily BTC ladder overprices at-the-money volatility
@@ -961,6 +1000,11 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   −0.634 / −0.497, mean ≈ −0.22 vol pts — against the predicted
   ≥+0.3 premium (n=5). This cron does not own collection. Stays
   TESTING.
+  2026-10-21: still 5 rows (Oct 12, 13, 14, 16, 17) — the watch's
+  14:12 PT runs Oct 18–20 wrote nothing new (self-skips on unlisted
+  ladders, normal per design). Diffs mean ≈ −0.22 vol pts — against
+  the predicted ≥+0.3 premium (n=5). This cron does not own
+  collection. Stays TESTING.
 - **Verdict:** —
 
 ---
@@ -1183,6 +1227,13 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   all EMPTY. 0/42 eliminated-leg-days with bid ≥2c — still against
   the hypothesis (REJECT bar ≤20%; predicts ≥50% stale). World
   Series: MIL vs TB, Game 1 Fri Oct 23 at MIL. Stays TESTING.
+  2026-10-21 (day 10, via hypothesis_reads.py --h14, this cron):
+  no new eliminations (WS starts Friday). Live legs: TB 36/37 (mid
+  36.5), MIL 63/64 (mid 63.5). Eliminated legs SD/NYY/ATL (Oct 7) +
+  CWS (Oct 10) + LAD (Oct 15) + CLE (Oct 19) all EMPTY order books.
+  0/49 eliminated-leg-days with bid ≥2c — still against the
+  hypothesis (REJECT bar ≤20%; predicts ≥50% stale). WS Game 1 Fri
+  Oct 23 at MIL. Stays TESTING.
 - **Verdict:** —
 
 ### H-015 — Pennant-winner momentum: Kalshi WS legs trade rich vs book outrights after the LCS clinch
@@ -1254,6 +1305,12 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   still informs the momentum-decay question. MIL day-3 decay read
   still pending quota as well. World Series: MIL vs TB, Game 1 Fri
   Oct 23 at MIL. Stays TESTING.
+  2026-10-21: STILL QUOTA-BLOCKED (Odds API 0 remaining, 500/500
+  used) — the TB AL day-1 momentum read and the MIL day-3 decay
+  read both wait on the monthly reset. Kalshi side: TB 36/37 (mid
+  36.5), MIL 63/64 (mid 63.5). The day-1/day-3 timings are blown;
+  the level reads still inform the momentum-decay question when
+  quota returns. Stays TESTING.
 - **Verdict:** —
 
 ---
@@ -1322,6 +1379,10 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   post-clinch elimination. Σ still inside the 98–102c reject band.
   World Series: MIL vs TB, Game 1 Fri Oct 23 at MIL (best record
   103-59 hosts). Stays TESTING.
+  day-8 (2026-10-21, via the --h14 reads, this cron): Σ = 100.0c
+  on the 2 live legs (MIL 63/64 → 63.5, TB 36/37 → 36.5); CLE's leg
+  still cleared to EMPTY. Σ still inside the 98–102c reject band.
+  World Series Game 1 Fri Oct 23 at MIL. Stays TESTING.
 - **Verdict:** —
 
 ---
@@ -1388,6 +1449,11 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   blocked — S-010's PMUS NBA-champion slug unresolvable today (the
   gateway's large-response endpoints flaked 100% across 20+
   attempts; only /bbo works and it needs the slug). Stays TESTING.
+  day-7 (2026-10-21, via hypothesis_reads.py --h17, this cron):
+  17/30 legs two-sided (13 not two-sided, excluded), Σ = 102.0c on
+  two-sided-leg mids — still inside the 98–102c reject band.
+  Opening night PLAYED last night (tripleheader done). Featured
+  teams' legs recorded for the narrative-drift note. Stays TESTING.
 - **Verdict:** —
 
 ---
@@ -1452,6 +1518,15 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   day-1 of the H-029 size-withdrawal baseline (Oct 20–22 vs
   Oct 26–27). Blackout window runs Oct 17–27; decision Oct 28
   2pm ET. Row in results/h18_fed_spreads.jsonl. Stays TESTING.
+  day-6 (2026-10-21, BLACKOUT DAY 5, via hypothesis_reads.py --h18,
+  this cron): H25 bid 12 ask 13 (1.0c), H0 bid 87 ask 88 (1.0c) —
+  spreads still 1.0c on both two-sided legs, matching the full
+  baseline (Oct 7–8 seeded + Oct 15–16, all 1.0c). No blackout
+  widening on day 5. H-029 baseline day-2: H25 YES-bid size 42,000
+  contracts, H0 134,542 (day-1: 2,702 / 167,674). Baseline window
+  Oct 20–22; decision-week Oct 26–27. Blackout window runs
+  Oct 17–27; decision Oct 28 2pm ET (confirmed today via web
+  search). Row in results/h18_fed_spreads.jsonl. Stays TESTING.
 - **Verdict:** —
 
 ---
@@ -1524,6 +1599,10 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   hypothesis — starts with WS Game 1 Fri Oct 23 (MIL hosts TB);
   the S-012 paid pull rides the quota reset. H-024's Game 1
   rest-vs-rust read fires the same morning. Stays TESTING.
+  2026-10-21: ALCS control sample stays CLOSED at 1 read (Game 4:
+  TB dev +1.58c). WS-game sample starts with Game 1 Fri Oct 23
+  (MIL hosts TB, 8pm ET); the S-012 paid pull rides the quota
+  reset (still 0 remaining today). Stays TESTING.
 - **Verdict:** —
 
 ---
@@ -1579,6 +1658,17 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   Metric: dev_Oct27 − dev_Oct17 ≤ −3c; REJECT if the dev is flat or
   rises into the decision. Blackout window runs Oct 17–27; decision
   Oct 28 2pm ET. Stays TESTING.
+  day-4 (2026-10-21, blackout day 5, via the --h18 read, this cron):
+  Kalshi H25 mid 12.5c (12/13); FedWatch Oct-28 hike prob 15.5%
+  (trade_date Oct 16 settle — NO NEW SETTLE: fedwatch_pull.py failed
+  twice today, FRED's api.stlouisfed.org is down for scheduled
+  maintenance, so the EFFR leg can't fetch; transient outage, not a
+  code bug) → dev = −3.0c vs the Oct 17 baseline dev of −2.0c.
+  Cumulative move −1.0c — in the predicted direction (drifts down)
+  but far from the ≤−3c bar with 6 days left. Metric:
+  dev_Oct27 − dev_Oct17 ≤ −3c; REJECT if the dev is flat or rises
+  into the decision. Blackout window runs Oct 17–27; decision Oct 28
+  2pm ET. Stays TESTING.
 - **Verdict:** —
 
 ---
@@ -1596,6 +1686,16 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   tec-nba-champ-2026-07-01-* slugs are in the Oct 13 cached
   enumeration but the 2026-27 season slug is unknown. Trial window to
   Oct 25; retry daily.
+- **2026-10-21 retry:** STILL BLOCKED. PMUS gateway
+  (gateway.polymarket.us) volume pages flake deterministically
+  (IncompleteRead ~260KB even at limit=100); /bbo probes on guessed
+  slugs (tec-nba-champ-2026-10-20-{ny,okc},
+  tec-nba-champ-2027-06-01-ny, last season's -2026-07-01-ny) all
+  miss. NOTE: the INTERNATIONAL gamma-api.polymarket.com search
+  WORKS today and resolves `nba-2027-champion` (36 open markets) —
+  but that is the wrong venue for this PMUS-specific test; retargeting
+  H-025 to Kalshi-vs-international would be a new design, not this
+  one. The Oct 20–22 window is nearly blown; trial window to Oct 25.
 - **Market(s):** KXNBA-27 (Kalshi) vs PMUS NBA champion futures
 - **Hypothesis:** Kalshi KXNBA-27 featured-team legs trade ≥2c rich vs
   Polymarket US NBA champion mids on Oct 20–22, while non-featured
@@ -1673,6 +1773,16 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   cheapness — the panel tests the persistence of the gap, not just
   its sign. Row in results/h26_tail_reads.jsonl. Panel runs daily
   through Nov 2. Stays TESTING.
+  day-3 (2026-10-21, via scanner/h26_tail_read.py, this cron):
+  B45 model 12.16c, Kalshi 9/10 mid 9.5c → premium −2.66c; A57 model
+  2.46c, Kalshi 1/2 mid 1.5c → premium −0.96c. Panel means (n=4):
+  B45 −3.23c, A57 −0.19c — B45 trades persistently below the model
+  while A57 sits near it; still against the predicted ≥+3c premium
+  on both tails. Caveat stands (Flash red-team): a negative
+  "premium" could be model tail overfatness (Gaussian copula) as
+  much as market cheapness — the panel tests the persistence of the
+  gap, not just its sign. Row in results/h26_tail_reads.jsonl.
+  Panel runs daily through Nov 2. Stays TESTING.
 - **Verdict:** —
 
 ---
@@ -1756,6 +1866,15 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   0.0c, inside the band, neutral on day 1 (day-0 was also 0.0c).
   Row in results/h27_control_reads.jsonl. Panel runs daily through
   Nov 2. Stays TESTING.
+  day-2 (2026-10-21, via h27_control_read.py, this cron): ladder
+  interval [22.0c, 32.5c] (E51 8.0 + E52 6.5 + E53 3.5 + E54 1.5 +
+  E55 1.0 + E56 0.5 + E57 0.5 + A57 1.5 = 22.0; E50 10.5 → hi 32.5);
+  CONTROLS-2026-R mid 34.5c (bid 0.34 / no-bid 0.65) → violation
+  +2.0c — the FIRST violation (days 0–1 were 0.0c): the control leg
+  now sits 2.0c ABOVE the ladder-implied interval. Mean |violation|
+  (n=3) = 0.67c — far below the persistent ≥2c bar so far, but the
+  first directional break. Row in results/h27_control_reads.jsonl.
+  Panel runs daily through Nov 2. Stays TESTING.
 - **Verdict:** —
 
 ---
@@ -1794,6 +1913,11 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   S-017 → TRIAL, window to Oct 27). Row in
   results/s17_control_compare.jsonl. Daily reads through Nov 2.
   Stays TESTING.
+  day-2 (2026-10-21, via s17_control_compare.py, this cron): Kalshi
+  vs PMUS devs — House D +0.85c, House R −0.85c, Senate R −1.5c,
+  Senate D −0.5c. Both venues still agree within ~1.5c; the lag
+  test's trigger (a ≥2c PMUS-move day) has not fired yet, so no
+  concordance observation. Daily reads through Nov 2. Stays TESTING.
 - **Verdict:** —
 
 ---
@@ -1806,6 +1930,7 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Mechanism:** H-018's spreads have sat at 1.0c through 5 blackout days (Oct 17–20) — if makers managed jump risk via spreads, they'd have widened by now; with spreads pinned at the 1c minimum increment, the remaining margin is depth. Flash triage 20/20: "flawless microstructural grounding." If size is flat into the decision, the withdrawal story dies — that flat result falsifies it. (Different cut from H-018's SPREADS and H-020's LEVEL drift: this is DEPTH.)
 - **Test:** anchor the Oct 27–28 FOMC meeting (decision Oct 28 2pm ET; blackout Oct 17–27 per S-011). Daily ~9am PT Oct 20–27 via the extended hypothesis_reads.py --h18 (book_depth records top-of-book YES-bid size; a complete YES-bid withdrawal records size 0, not missing — that IS the signal). Baseline window Oct 20–22 vs decision-week Oct 26–27. Metric: median top-of-book YES-bid size per window on H25/H0. Predicts ≥40% contraction. REJECT if contraction ≤10%. Free (Kalshi only).
 - **Result:** day-1 baseline (2026-10-20, via the extended --h18, this cron): H25 YES-bid size 2,702 contracts (bid 12/ask 13), H0 167,674 contracts (bid 87/ask 88). Baseline window Oct 20–22; decision-week Oct 26–27. Row in results/h18_fed_spreads.jsonl (bid_size field). Stays TESTING.
+  day-2 (2026-10-21, via the extended --h18, this cron): H25 YES-bid size 42,000 contracts (bid 12/ask 13), H0 134,542 (bid 87/ask 88) — H25 depth jumped 15x overnight (2,702 → 42,000) while H0 eased ~20% (167,674 → 134,542); no uniform withdrawal yet. Baseline window Oct 20–22; the decision-week read (Oct 26–27) tests the ≥40% contraction. Row in results/h18_fed_spreads.jsonl. Stays TESTING.
 - **Verdict:** —
 
 ---
@@ -1818,6 +1943,7 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Mechanism:** Kalshi's Fed book is retail-heavy (H-020's dovish-drift test); PMUS's rdc macro book draws a different crowd; the contracts aren't fungible so the gap persists unarbitraged. Flash triage 18/20: "completely unblocked, high-falsifiability cross-venue basis test." If |dev| ≤ 0.5c throughout, the segmentation story dies — that tight read falsifies it. (Different cut from H-018/H-020's Kalshi-INTERNAL reads and T-010's Kalshi-vs-professional-FedWatch: this is retail-venue parity.)
 - **Test:** anchor the Oct 28 2pm ET decision. Daily ~9am PT Oct 20–28 via scanner/h30_fed_xvenue.py (Kalshi H0 mid via order book + PMUS no-change BBO mid; stub/wide books rejected, zero-bid legs voided). Metric: mean |dev| over ~9 days, dev = Kalshi H0 mid − PMUS no-change mid. Predicts ≥ 1.5c. REJECT if ≤ 0.5c. Free (Kalshi + PMUS keyless gateway /bbo). Day-1 today.
 - **Result:** day-1 (2026-10-20, via the new h30_fed_xvenue.py, this cron; argon-reviewed): Kalshi H0 mid 87.5c (87/88) vs PMUS no-change 86.5c → dev +1.0c — between the 0.5c reject bar and the 1.5c predict bar, neutral on day 1. Row in results/h30_fed_xvenue.jsonl. Daily reads through Oct 28. Stays TESTING.
+  day-2 (2026-10-21, via h30_fed_xvenue.py, this cron): Kalshi H0 mid 87.5c (87/88) vs PMUS no-change 88.5c → dev −1.0c — flipped sign from day-1 (+1.0c); mean |dev| (n=2) = 1.0c, between the 0.5c reject bar and the 1.5c predict bar, neutral. Row in results/h30_fed_xvenue.jsonl. Daily reads through Oct 28. Stays TESTING.
 - **Verdict:** —
 
 ---
@@ -1829,6 +1955,98 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Correction record:** Candidate C was drafted venue-locked to Kalshi and Flash killed it 1/5 on demographics ("Kalshi US-only, no Chinese retail flow"). Vinny's objection 2026-10-20: the event is bettable on BOTH venues (verified live: 30 open Kalshi KXWTAMATCH Ningbo markets; Polymarket Gamma lists "Ningbo Open" match events incl. Guo Hanyu). The demographic point is valid for Kalshi's account base but argues for RETARGETING, not killing: Polymarket international's user base is global, so the home-nation mechanism is coherent there. The Odds-API-quota falsifiability objection also dissolves: the cross-venue read is free.
 - **Hypothesis:** during the Ningbo Open (Oct 20–25), Polymarket prices on Chinese-player legs sit systematically rich vs Kalshi's prices on the same legs, while non-Chinese legs show no such premium.
 - **Mechanism:** home-nation retail bias concentrated on the global venue; Kalshi's US account base doesn't share it, so the bias shows up as a nationality-split cross-venue gap rather than a level premium on either venue alone.
-- **Test:** daily Oct 20–25. Per match: dev = PM price − Kalshi mid for the same player leg; split legs by player nationality (Chinese vs not). Metric: mean dev on Chinese legs vs non-Chinese legs. Predicts Chinese mean dev ≥ +2c AND non-Chinese within ±1c. REJECT if Chinese mean dev ≤ +0.5c. INCONCLUSIVE if fewer than 4 Chinese-player legs are observable (sample risk is real: Guo Hanyu may be the only Chinese singles player, and early rounds are already played). Free (Kalshi + Polymarket Gamma public API).
+- **Test:** daily Oct 20–25. Per match: dev = PM price − Kalshi mid for the same player leg; split legs by player nationality (Chinese vs not). Classification is at MATCH level (Argon 2026-10-21: in a binary match dev_A + dev_B ≈ 0, so leg-level buckets contaminate each other — a CN leg's opponent mirrors it into the control, and CN-vs-CN matches cancel inside the treatment). Treatment: signed dev of the Chinese leg in exactly-one-Chinese matches. Control: one |dev| per zero-Chinese match. CN-vs-CN matches excluded. Predicts treatment mean dev ≥ +2c AND control mean |dev| ≤ 1c. REJECT if treatment mean dev ≤ +0.5c. INCONCLUSIVE if fewer than 4 Chinese-player matches are observable (sample risk is real: Guo Hanyu may be the only Chinese singles player, and early rounds are already played). Free (Kalshi + Polymarket Gamma public API).
+- **Result:** day-1 (2026-10-21, via the new scanner/h31_ningbo_read.py,
+  this cron; argon-reviewed over 4 rounds — all BLOCKERs fixed
+  pre-commit): 4 paired matches, all zero-Chinese-player —
+  Eala/Shnaider, Jovic/Paolini, Rybakina/Kudermetova, Kawa/Bencic;
+  control mean |dev| 0.69c (max |dev| 1.0c), inside the ≤1c band.
+  Chinese-player matches: n=0 (no Chinese singles players in the
+  paired set; Guo Hanyu is doubles-only on Gamma and Kalshi lists
+  no doubles legs) — the INCONCLUSIVE condition (<4 Chinese-player
+  matches) holds on day 1. MEASUREMENT LESSONS: the first run
+  paired RESOLVED/duplicate Gamma events (stale 0/100 prices, devs
+  up to +89.5c); the script now filters to upcoming matches only
+  (startTime > now) and the main match-winner market (question ==
+  event title) — the contaminated 50 rows were wiped before the
+  clean read. Argon v2/v3 (2026-10-21) caught deeper issues
+  pre-commit: (1) signed leg-level means cancel by construction in
+  binary matches — classification is now at match level (treatment
+  = Chinese leg of exactly-one-Chinese matches; control = one
+  |dev| per zero-Chinese match; CN-vs-CN excluded; ledger Test
+  corrected the same turn); (2) no PM-side spread gate —
+  outcomePrices falls back to last-trade on illiquid books, now
+  gated at 0 < bid ≤ ask < 1 with spread ≤ 5c like the Kalshi side;
+  (3) Kalshi occurrence_datetimes go stale on reschedules (three
+  Ningbo events still carried Oct 21 08:00Z vs Gamma's Oct 22
+  05:00–11:00Z) — pairing now checks event-date agreement within
+  2 days. Row set in results/h31_ningbo.jsonl. Tournament runs
+  through Oct 25; daily reads continue. Stays TESTING.
+- **Verdict:** —
+
+---
+
+### H-032 — WS series legs: Kalshi vs PMUS cross-venue gap on post-game mornings
+- **Proposed:** 2026-10-21
+- **Status:** PROPOSED (Flash-triage winner #1, 2026-10-21: 16/20 —
+  strongest structural mechanism of the batch: overnight maker
+  withdrawal + differential repricing speed; multi-event panel)
+- **Market(s):** Kalshi KXMLB-26 vs PMUS WS winner
+  (tec-mlb-champ-2026-09-27-{mil,tb}, resolved slugs from S-009)
+- **Hypothesis:** on the mornings after each World Series game
+  (Oct 24–Nov 1), |Kalshi series mid − PMUS series mid| ≥ 1.5c on
+  the MIL/TB legs — the two venues' futures books reprice at
+  different speeds overnight after games.
+- **Mechanism:** venue segmentation + differential repricing speed:
+  WS games end late (often post-11pm ET); Kalshi's overnight book
+  suffers maker withdrawal and un-canceled passive retail quotes
+  while PMUS flagship books (maker rebate, deeper) reprice; the
+  contracts aren't fungible so the morning gap persists
+  unarbitraged. If |dev| ≤ 0.5c on post-game mornings, the
+  segmentation story dies — that tight read falsifies it.
+  (Different cut from H-015's Kalshi-vs-books pennant momentum and
+  H-016's Kalshi-internal adding-up: this is cross-venue series
+  legs, overnight timing.)
+- **Test:** anchor WS Games 1–7 (Oct 23–31; MIL hosts G1–2, TB
+  hosts G3–5). Mornings Oct 24–Nov 1 after each played game (~9am
+  PT): dev = Kalshi KXMLB-26 YES mid − PMUS WS-winner BBO mid per
+  team (PMUS side via the S-009 /bbo path; Kalshi side via the
+  --h14 reads). Metric: mean |dev| over ~4–7 post-game mornings.
+  Predicts ≥ 1.5c. REJECT if ≤ 0.5c. Free (Kalshi + PMUS keyless
+  gateway). Collection starts Oct 24 (this cron).
+- **Result:** —
+- **Verdict:** —
+
+---
+
+### H-033 — December FOMC legs: overreaction to the October decision
+- **Proposed:** 2026-10-21
+- **Status:** PROPOSED (Flash-triage winner #2, 2026-10-21: 15/20 —
+  clean 3-read macro test of retail event extrapolation vs the
+  professional rates market)
+- **Market(s):** KXFEDDECISION-26DEC (December meeting) vs CME
+  FedWatch December hike probability (S-003)
+- **Hypothesis:** Kalshi's December FOMC decision legs overreact to
+  the October 28 decision — |Δ(Kalshi Dec-hike mid − FedWatch Dec
+  hike prob)| ≥ 3c between the Oct 27 baseline and Oct 29, as
+  retail extrapolates the realized October outcome while FedWatch
+  anchors to fed funds futures.
+- **Mechanism:** recency/over-extrapolation in Kalshi's retail-heavy
+  Fed book vs the professional rates market. If |Δdev| ≤ 1c, the
+  overreaction story dies — that tight read falsifies it.
+  (Different cut from H-018/H-020's October-meeting reads and
+  H-030's October cross-venue parity: this is inter-meeting
+  conditional-expectation elasticity.)
+- **Test:** anchor the Oct 28 2pm ET decision (verified 2026-10-21
+  via web search). Oct 27 9am PT baseline, Oct 28 3pm PT
+  (post-decision/presser), Oct 29 9am PT: dev = Kalshi Dec-hike
+  YES mid − CME FedWatch December hike probability (S-003
+  fedwatch_pull.py; note: FRED was down for maintenance Oct 21 —
+  retry if the package still fails). Metric: |dev_Oct29 −
+  dev_Oct27|. Predicts ≥ 3c. REJECT if ≤ 1c. Free (Kalshi +
+  S-003). Requires the December KXFEDDECISION event to be listed —
+  verify day-1 (Oct 27 run), fail cleanly if not. Collection starts
+  Oct 27 (this cron).
 - **Result:** —
 - **Verdict:** —
+

```


## Review

### BLOCKERs

1. **Match-level nationality bucket classification runs after the per-leg Kalshi spread filter, corrupting both treatment and control when only one leg of a match passes the 5c gate** (`scanner/h31_ningbo_read.py:215-243`):
```python
                if mid is not None and spread is not None and spread <= 5.0:
                    row["kalshi_mid"] = round(mid, 4)
                    row["kalshi_spread_c"] = round(spread, 2)
                    row["dev_c"] = round((pm_mid - mid) * 100, 2)
            rows.append(row)
...
    paired = [r for r in rows if r["dev_c"] is not None]
...
    by_match = {}
    for r in paired:
        by_match.setdefault(r["gamma_slug"], []).append(r)
    ch, nc = [], []
    for legs in by_match.values():
        n_cn = sum(1 for r in legs if r["is_chinese"])
        if n_cn == 1:
            ch.append(next(r["dev_c"] for r in legs if r["is_chinese"]))
        elif n_cn == 0:
            nc.append(sum(abs(r["dev_c"]) for r in legs) / len(legs))
```
Because the two Kalshi player markets in a match have independent orderbooks, one leg can pass `spread <= 5.0` while the other fails (`dev_c is None`):
- In a Chinese-vs-non-Chinese match where only the non-Chinese leg passes the Kalshi 5c spread gate, `by_match[slug]` has only `[non_cn_leg]`, so `n_cn == 0` and the opponent leg is put into the `nc` control bucket (the exact mirror contamination this match-level split was meant to prevent).
- In a Chinese-vs-Chinese match (meant to be excluded as `n_cn == 2`) where only one leg passes the 5c spread gate, `n_cn == 1` and the leg is put into the `ch` treatment bucket.

Compute `n_cn` across all legs of the match in `rows` before filtering to legs with `dev_c is not None`.

2. **Unhandled `KeyError` in `pm_quoted` when Gamma omits `bestBid` / `bestAsk`** (`scanner/h31_ningbo_read.py:152-156`):
```python
        def pm_quoted(m):
            try:
                bb, ba = float(m["bestBid"]), float(m["bestAsk"])
            except (TypeError, ValueError):
                return False
```
Gamma omits the `"bestBid"` and `"bestAsk"` keys entirely on markets without an active bid or ask on the book. `m["bestBid"]` raises `KeyError`, which is not caught by `except (TypeError, ValueError):`, crashing the run on any unquoted upcoming match. Use `m.get("bestBid")` and `m.get("bestAsk")`.

3. **`is_chinese` checks `toks[-1]` on alphabetically sorted tokens** (`scanner/h31_ningbo_read.py:21-35`):
```python
def norm(name):
    """Order-insensitive name key: 'Yuan Yue' and 'Yue Yuan' -> 'yue yuan'."""
    return " ".join(sorted(str(name).lower().split()))
...
def is_chinese(name):
    """Full-name match OR family-name match (robust to last-name-only
    venue listings)."""
    toks = norm(name).split()
    return norm(name) in CHINESE or (toks and toks[-1] in CHINESE_LAST)
```
`norm(name)` sorts tokens alphabetically, so `toks[-1]` is the alphabetically last token, not the family name. Any Chinese player not in `CHINESE_RAW` (or listed with an initial, e.g. `"H. Guo"`, `"X. Wang"`, `"Z. Bai"`, `"Y. Ma"`, or full name `"Wang Meiling"` where `'wang' > 'meiling'` vs `"Guo Meiqi"` where `'meiqi' > 'guo'`) is classified based on alphabetical token order. If the fallback is only for single-token last-name listings, check `len(toks) == 1 and toks[0] in CHINESE_LAST`; if it should match multi-token names, check `any(t in CHINESE_LAST for t in toks)` on non-initial tokens.

### MINORs

- **`pm_mids` assumes `len(outs) == 2`** (`scanner/h31_ningbo_read.py:171, 184`): `if not outs or not prices or len(outs) != len(prices):` does not enforce `len(outs) == 2`, though `pm_mids` is hardcoded to 2 elements. Guard with `len(outs) != 2`.

### Missing Context

- Cannot verify from the diff alone whether Gamma and Kalshi always format player names identically (both full names vs last-name-only) for `set(v["players"]) != gout` (`scanner/h31_ningbo_read.py:195`) to pair matches when Chinese players are present.

VERDICT: BLOCKER

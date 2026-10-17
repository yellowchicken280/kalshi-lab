# Code review — argon-switch (2026-10-14)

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
diff --git a/scanner/catalysts.md b/scanner/catalysts.md
index bc13183..c80d82c 100644
--- a/scanner/catalysts.md
+++ b/scanner/catalysts.md
@@ -8,20 +8,23 @@ via web search. Hypotheses in hypotheses.md must name a catalyst from here
 ## Sports (auto)
 
 Run `../.venv/bin/python catalysts.py` for the full list. Headliners
-(pulled 2026-10-13 — attempt 3 after 2× Odds API IncompleteRead /
-RemoteDisconnected flakiness):
-
-- NFL: TNF Oct 15 SEA@DEN 5:15pm PT; Oct 18 slate (JAX@HOU London
-  6:30am PT; CHI@ATL, BAL@CLE, TEN@IND, NYJ@NE, NO@NYG, PIT@TB,
-  PHI@CAR 10am PT; ARI@LAR, BUF@LV, LAC@KC 1:25pm PT; SNF DAL@GB
-  5:20pm PT); MNF Oct 19 WAS@SF 5:15pm PT. Divisionals: NYJ@NE,
-  TEN@IND, LAC@KC, ARI@LAR, BAL@CLE, HOU@JAX (Oct 18) — H-006 anchor
-  (Week 6 divisionals CHI@GB, HOU@TEN, NYG@WAS played Oct 11;
-  NYG@WAS and HOU@JAX have no rows in the CLV tracker)
-- ATP Shanghai Masters: quarterfinals Oct 14–15 (5 upcoming legs in
-  the feed; semifinalists TBD), singles final Sun Oct 18 — H-001
-  volume (tennis snapshot +14 legs today, 10 snapshots total)
-- WTA Wuhan Open: R1/R2 Oct 14 (14 upcoming legs in the feed),
+(pulled 2026-10-14):
+
+- NFL: TNF Oct 15 SEA@DEN 5:15pm PT (Oct 16 00:15Z); Oct 18 slate
+  (JAX@HOU London 6:30am PT; CHI@ATL, BAL@CLE, CAR@PHI, TEN@IND,
+  NYJ@NE, NO@NYG, PIT@TB 10am PT; ARI@LAR 1:05pm PT, BUF@LV,
+  LAC@KC 1:25pm PT; SNF DAL@GB 5:20pm PT); MNF Oct 19 WAS@SF
+  5:15pm PT; Week 7 TNF Oct 22 NE@CHI; Oct 25 slate. Divisionals:
+  NYJ@NE, TEN@IND, LAC@KC, ARI@LAR, BAL@CLE, HOU@JAX (Oct 18) —
+  H-006 anchor (Week 6 divisionals CHI@GB, HOU@TEN, NYG@WAS played
+  Oct 11; NYG@WAS and HOU@JAX have no rows in the CLV tracker)
+- ATP Shanghai Masters: quarterfinals Oct 14–15 (de Minaur vs
+  Zverev Oct 15, Davidovich Fokina vs Gea Oct 15, Ruud vs Jodar and
+  Paul vs Medvedev Oct 16), singles final Sun Oct 18 — H-001 volume
+  (tennis snapshot +12 legs today, 11 snapshots total)
+- WTA Wuhan Open: R1/R2 Oct 15 (7 upcoming legs in the feed:
+  Shnaider-Muchova, Sakkari-Pohankova, Chwalinska-Jovic,
+  Svitolina-Guo, Kartal-Paolini, Swiatek-Krueger, Tjen-Li),
   final ~Oct 19 — H-001 volume
 - MLB postseason: not in today's auto-pull (no baseball section —
   postseason games may live under a separate Odds API sport key;
@@ -29,9 +32,8 @@ RemoteDisconnected flakiness):
   Oct 12–20 Guardians vs Rays; both series underway, no clinch yet),
   World Series Oct 23–31 (Kalshi KXMLB-26 legs — H-014 dead-leg
   anchor, H-015 pennant-momentum anchor, H-016 adding-up anchor)
-- NBA 2026-27 opening night: Tue Oct 20 tripleheader (carried from
-  2026-10-11 pull; Kalshi KXNBA series currently lists only the
-  champion-futures event KXNBA-27)
+- NBA 2026-27 opening night: Tue Oct 20 tripleheader (Kalshi KXNBA
+  series currently lists only the champion-futures event KXNBA-27)
 
 ## Econ / Fed (curated, verified 2026-10-12)
 
diff --git a/scanner/hypothesis_reads.py b/scanner/hypothesis_reads.py
index 9e0187b..8165dda 100644
--- a/scanner/hypothesis_reads.py
+++ b/scanner/hypothesis_reads.py
@@ -38,6 +38,33 @@ WS26_ELIM = {"NYY": "2026-10-07", "ATL": "2026-10-07", "SD": "2026-10-07",
              "CWS": "2026-10-10"}
 
 
+def h17_nba(c):
+    """NBA champion futures adding-up read for H-017. Daily ~9am PT Oct 20-26.
+
+    Enumerates KXNBA-27 legs via the public markets endpoint and records YES
+    bid/ask on every leg. Rows -> results/h17_nba_sum.jsonl.
+    """
+    import urllib.request
+    url = ("https://api.elections.kalshi.com/trade-api/v2/markets"
+           "?series_ticker=KXNBA&limit=200&status=open")
+    req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab"})
+    mk = json.load(urllib.request.urlopen(req, timeout=20)).get("markets", [])
+    tickers = [m["ticker"] for m in mk if m["event_ticker"] == "KXNBA-27"]
+    if not tickers:
+        print("H-017: no legs found for event KXNBA-27")
+        return None
+    rows = read_event(c, tickers)
+    out = [{"ts": ts, "event": "KXNBA-27", "ticker": t,
+            "bid_c": b, "ask_c": a,
+            "mid_c": None if b is None or a is None else round((b + a) / 2, 2)}
+           for ts, t, b, a in rows]
+    append("results/h17_nba_sum.jsonl", out)
+    total = sum(r["mid_c"] for r in out if r["mid_c"] is not None)
+    n = sum(1 for r in out if r["mid_c"] is not None)
+    print(f"H-017: {n}/{len(out)} legs two-sided, sum of mids = {total:.1f}c")
+    return out
+
+
 def h14_dead(c):
     """WS winner dead-leg reads for H-014. Daily ~9am PT Oct 12-24.
 
@@ -355,6 +382,8 @@ def main():
                     help="KXCPIYOY-26SEP ladder -> h12_yoy_reads.jsonl")
     ap.add_argument("--h14", action="store_true",
                     help="KXMLB-26 WS winner legs -> h14_ws_dead.jsonl")
+    ap.add_argument("--h17", action="store_true",
+                    help="KXNBA-27 champion futures -> h17_nba_sum.jsonl")
     args = ap.parse_args()
     c = client()
 
@@ -432,6 +461,9 @@ def main():
     if args.h14:
         h14_dead(c)
 
+    if args.h17:
+        h17_nba(c)
+
 
 if __name__ == "__main__":
     main()
diff --git a/scanner/second_opinion.py b/scanner/second_opinion.py
index 78c711a..0cc2fb6 100644
--- a/scanner/second_opinion.py
+++ b/scanner/second_opinion.py
@@ -69,7 +69,7 @@ def save_transcript(label, model, thinking_level, prompt, response):
     return path
 
 
-def gemini(prompt, model="gemini-3.8-flash", thinking_level=None, label="adhoc"):
+def gemini(prompt, model="gemini-4-argon", thinking_level=None, label="adhoc"):
     cmd = [sys.executable, str(GEMINI_ASK), "--model", model]
     if thinking_level:
         cmd += ["--thinking-level", thinking_level]
@@ -154,7 +154,7 @@ def cmd_fair(a):
             "--ticker", a.ticker,
             "--event", (ev or {}).get("event", f"{a.thesis} (gemini second opinion)"),
             "--fair", str(fp), "--market", str(a.market),
-            "--fair-source", f"gemini-3.8-flash independent estimate: {data.get('reasoning', '')}"[:300],
+            "--fair-source", f"gemini-4-argon independent estimate: {data.get('reasoning', '')}"[:300],
         ]
         if ev and ev.get("event_date"):
             cmd += ["--event-date", ev["event_date"]]
diff --git a/scanner/theses.md b/scanner/theses.md
index 90362cc..4fdacea 100644
--- a/scanner/theses.md
+++ b/scanner/theses.md
@@ -1596,3 +1596,22 @@ exposed Oct-2026 key is rotated.
 - Watch 12:12 PT: nowcast 0.2693 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=58.0% vs CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.5c < 8c) vs Polymarket 63.5 (2c vs Kalshi, no note); 14/14 competitive on quotes - no fire. T-002 ladder (prod): 14/16 two-sided (E57 ask-only, excluded; spreads 1-3c <=8c), max |model-mid|=4.9c (E48: 0.1064 vs 15.5, sp1; R-seats mapping re-verified vs --dist rho=0.65 block) - no 10c flag; stays research. T-003 PMUS screen 5/6 ok (TX/ME/IA/MI/ctrl ok, edges all negative; AK SKIPPED - pmus bbo gateway error) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/16 (sp9, mid 11.5, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED a 103rd time (28-T1.5 mid 87.5 sp11 vs 29-T1.5 mid 69.0 sp2, gap 18.5c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live already +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c). T-008 CLV snapshot OK (26 legs, 1 Odds API credit) - 0 flags >=6c, 0 in band >=3c (max |dev| 2.42c NYJNE, pre-game); measurement only; settle+report after Week 6 slate completes (MNF tonight). T-009: NO (a) triggers (max gap 4.93c T0.7 < 8c); all 12 legs two-sided, spreads 1-3c <=5c; mids monotone - no (b) inversion; no new entries per standing decision. Exit rules not tripped (nowcast unchanged, core-leg spreads tight); all positions hold: live +5 T0.3 @ 24.0 (mid 34.0 -> +50c unrealized), -5 T0.4 @ ~21.4 (mid 16.5 -> in the money), +5 29FEB01-T1.5 @ ~68.6 (mid 69.0 -> +0.4c); demo -2 T0.2 @ -48, -5 T0.3 @ -53. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 28 rows upserted (T-001 0.580 vs 0.615, 14x T-002 incl exact tails, T-005 0.08 vs 0.115, 12x T-009); paper-Kelly 28 rows, 0 contracts actual (no trades this run); batch script scanner/watch_calib_kelly_1212_20261012.py. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors except 1 PMUS bbo gateway skip.
 
 - Watch 16:12 PT: nowcast 0.2693 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=58.2% vs CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.3c < 8c); Polymarket 63.5 (2c vs Kalshi, no note); 32/35 races on quotes, 14/14 competitive - no fire. T-002 ladder (prod): 14/15 two-sided (E57 ask-only, excluded; spreads 1-3c <=8c), max |model-mid|=5.33c (E48: 0.1067 vs 16.0, sp2); E45 mid moved 7.5->10.0 but model fair 6.26 (gap 3.74c) - no 10c flag; research. T-003 PMUS screen 5/6 ok (TX/ME/AK/MI/ctrl ok, edges all negative; IA SKIPPED - pmus bbo conn reset) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/16 (sp9, mid 11.5), bid 7c - no trigger (needs bid >=30c). T-007 pair FIRED a 104th time (28-T1.5 mid 87.0 sp12 vs 29-T1.5 mid 69.0 sp2, gap 18.0c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live already +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c). T-008 CLV snapshot OK (26 legs, 1 Odds API credit) - 0 flags >=6c, 0 in band >=3c (max |dev| 2.13c TENIND-TEN, pre-game); measurement only; settle+report after Week 6 slate completes (MNF tonight). T-009: NO (a) triggers (max gap 4.50c T0.1 < 8c); all 12 legs two-sided, spreads 1-3c <=5c; mids monotone - no (b) inversion; no new entries per standing decision. Exit rules not tripped (nowcast unchanged, core-leg spreads tight); all positions hold: live +5 T0.3 @ 24.0 (mid 34.5 -> +52.5c unrealized), -5 T0.4 @ ~21.4 (mid 15.5 -> in the money), +5 29FEB01-T1.5 @ ~68.6 (mid 69.0 -> +0.4c); demo -2 T0.2 @ -48, -5 T0.3 @ -53. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 28 rows upserted (T-001 0.582 vs 0.615, 14x T-002 incl exact full-dist tails, T-005 0.08 vs 0.115, 12x T-009); paper-Kelly 28 rows, 0 contracts actual (no trades this run); batch script scanner/watch_calib_kelly_1612_20261012.py; reads results/watch-reads-20261012-2313Z.json. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors except 1 PMUS bbo skip.
+- Watch 20:12 PT (2026-10-12): nowcast 0.2693 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=58.1% vs CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.4c < 8c) vs Polymarket 63.5% (PMUS gap 2c < 5c, no note); 33/35 races on market quotes (KY/NE priors), all 14 competitive - no fire. T-002 ladder (prod): 14/15 two-sided (E57 one-sided/empty, excluded; spreads 1-2c <=8c), max |model-mid|=5.30c (E48: 10.70 vs 16.0, sp2) - no 10c flag; stays research. T-003 PMUS screen 12/13 ok, all edges negative (TX -5/-5, ME -8/-3, AK -6/-5, IA -4/-6, MI -5/-4, ctrl -7/-4, FOMC-hike -4/-5, FOMC-nc -5/-5, GA -2/-3, MN -3/-3, NH -2/-4, CA-gov -3/-2) - no FLAG/NOTE; OH special SKIP on transient PMUS BBO connection error; read-only, no action. T-005 Henry 18356 leg 7/16 (sp9, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED a 75th time (28-T1.5 mid 87.0 sp12 vs 29-T1.5 mid 69.0 sp2, gap 18.0c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or pair-avg fair ~77.75 converges to entry). T-008 CLV snapshot OK (22 legs, 1 Odds API credit) - measurement only; settle+report after weekend slate. T-009 nowcast 0.2693 unchanged (sigma 0.19): NO (a) triggers (max gap 3.92c T0.0 < 8c); no (b) inversion. Exit rules not tripped (nowcast unchanged, core-leg spreads 1-3c tight); all positions hold. Live marks: T0.3 +5 @ 24.0 vs bid 30 -> +30c; T0.4 -5 @ ~21.4 vs bid 15 -> +32c; 29FEB01-T1.5 +5 @ ~68.6 vs mid 69 -> +0.4c. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo journal +$1.03; daily-loss kill not tripped). No new series. Calibration 28 rows upserted (T-001 0.581 vs 0.615, 14x T-002 incl full-dist tails, T-005 0.08 vs 0.115, 12x T-009); paper-Kelly 28 rows, 0 contracts actual (no trades this run); batch script scanner/watch_calib_kelly_2012_20261012.py; reads results/watch-reads-20261013-0313Z.json. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
+- Watch 04:12 PT (2026-10-13): nowcast 0.2693 unchanged (changed=false; CPI print ~5:30am PT Wed 10/14). T-001 implied P(Dem control, rho=0.65)=58.4% vs CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.1c < 8c); Polymarket 63.5 (2c vs Kalshi < 5c, no note); all 14 competitive on quotes - no fire. T-002 ladder (prod): 14/15 two-sided (E57 ask-only, excluded; spreads 1-2c), max |model-mid|=5.2c (E48: 10.77 vs 16.0) - no 10c flag; stays research. T-003 PMUS screen 13/13 pairs ok, all edges negative (closest OH special dir B -2c) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/16 (spread 9c, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED a 108th time (28-T1.5 mid 88.0 sp14 vs 29-T1.5 mid 68.5 sp3, gap 19.5c, both <=25c) - NO ADD, live +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or spreads >25c); unrealized vs 68.5 mid: -0.5c. T-008 CLV snapshot OK (24 legs, 1 Odds API credit): 0 flags >=6c, 0 in learning band >=3c (max dev -2.3c) - no 6c trigger; measurement only (Week 6 slate). T-009 trigger (a): NO legs fire (max gap 4.0c T0.1 < 8c; all 12 legs spreads <=3c; no (b) inversion) - nowcast unchanged -> HOLD; live +5 T0.3 @ ~24.0 (mid 31.5 -> +7.5c), -5 T0.4 @ ~21.4 (mid 15.5 -> +5.9c); exit per invalidation rules only. No live/demo orders, fills, or cancels; realized P&L unchanged; daily-loss kill not tripped. No new series. Calibration 28 rows upserted (T-001 0.584 vs 0.615, 14x T-002 incl tails B45 0.1006/A57 0.0191, T-005 0.08 vs 0.115, 12x T-009); paper-Kelly 28 new rows, 0 contracts actual (no trades this run); batch script scanner/watch_calib_kelly_0412_20261013.py; reads results/watch-reads-20261013-1114Z.json. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
+- Watch 00:12 PT (2026-10-13): nowcast 0.2693 unchanged (changed=false; sigma 0.19; CPI print ~5:30am PT Wed 10/14). T-001 implied P(Dem control, rho=0.65)=58.2% vs CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.3c < 8c); Polymarket 63.5 (2c vs Kalshi < 5c, no note); 32/35 races on quotes (ID/KY/NE priors), all 14 competitive - no fire. T-002 ladder (prod): 14/15 two-sided (E57 ask-only, excluded; spreads 1-2c), max |model-mid|=5.2c (E48: 10.76 vs 16.0) - no 10c flag; stays research. T-003 PMUS screen 13/13 pairs ok, all edges negative (closest OH special dir B -2c) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/16 (spread 9c, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED a 107th time (28-T1.5 mid 87.5 sp11 vs 29-T1.5 mid 68.5 sp3, gap 19.0c, both <=25c) - NO ADD, live +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or spreads >25c); unrealized vs 68.5 mid: -0.5c. T-008 CLV snapshot OK (24 legs, 1 Odds API credit): 0 flags >=6c, 0 in learning band >=3c (max dev -2.12c) - no 6c trigger; measurement only (Week 6: TNF + Sunday slate). T-009 trigger (a): NO legs fire (max gap 3.5c T0.1 < 8c; all 12 legs spreads <=3c; no (b) inversion) - nowcast unchanged -> HOLD; live +5 T0.3 @ 24.0 (mid 31.5 -> +7.5c), -5 T0.4 @ ~21.4 (mid 15.5 -> +5.9c); exit per invalidation rules only. Live marks: T0.3 +37.5c, T0.4 +29.5c unrealized; 29FEB01-T1.5 -0.5c; demo API view -2 T0.2 @ -48, -5 T0.3 @ -53 (journal book-of-record flat from Oct-8 convergence exits). No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 28 rows upserted; paper-Kelly 28 new rows, 0 contracts actual (no trades this run); batch script scanner/watch_calib_kelly_0012_20261013.py; reads results/watch-reads-20261013-0713Z.json. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
+- Watch 08:12 PT (2026-10-13): nowcast 0.2693 unchanged (changed=false; sigma 0.19; CPI print ~5:30am PT Wed 10/14 - T-009 legs settle tomorrow). T-001 implied P(Dem control, rho=0.65)=58.2% vs CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.3c < 8c); Polymarket 63.5 (2c vs Kalshi < 5c, no note); 32/35 races on quotes, all 14 competitive - no fire. T-002 ladder (prod): 14/15 two-sided (E57 ask-only, excluded; spreads 1-3c <=8c), max |model-mid|=5.2c (E48: 0.1077 vs 16.0, sp2) - no 10c flag; research. T-003 PMUS screen 12/13 ok, all edges negative (closest OH special dir B -2c); FOMC no-change SKIP on transient PMUS BBO IncompleteRead - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/16 (sp9, mid 11.5, bid 7c) - no trigger (needs bid>=30c). T-007 pair FIRED again (28-T1.5 81/95 mid 88.0 sp14 vs 29-T1.5 67/70 mid 68.5 sp3, gap 19.5c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live +5 @ ~68.6 at thesis max; HOLDS (exit only if gap <10c or spreads >25c); -0.5c unrealized. T-008 CLV snapshot OK (24 legs, 1 Odds API credit) - measurement only; settle+report after Week 6 slate completes (MNF tonight). T-009: NO (a) triggers (max gap 3.5c T0.1 < 8c; all 12 legs two-sided, spreads 1-3c <=5c; mids monotone, no inversion); nowcast unchanged -> HOLD per 2026-10-12 standing decision. Exit rules not tripped; all positions hold: live +5 T0.3 @ 24.0 (mid 30.5 -> +6.5c/ct), -5 T0.4 @ ~21.4 (mid 15.5 -> +5.9c/ct in the money), +5 29FEB01-T1.5 @ ~68.6 (mid 68.5 -> -0.5c); demo -2 T0.2 @ -48, -5 T0.3 @ -53. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 28 rows upserted (T-001 0.582 vs 0.615, 14x T-002 incl tails B45 0.1011/A57 0.0189, T-005 0.08 vs 0.115, 12x T-009); paper-Kelly 28 rows, 0 actual (no trades); batch script scanner/watch_batch_0812_20261013.py; reads results/watch-reads-20261013-1514Z.json. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
+
+- Watch 10:12 PT (2026-10-13): nowcast 0.2693 unchanged (changed=false; sigma 0.19; CPI print ~5:30am PT Wed 10/14 - T-009 legs settle tomorrow). T-001 implied P(Dem control, rho=0.65)=58.2% vs CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.3c < 8c); Polymarket 63.5 (2c vs Kalshi < 5c, no note); 32/35 races on quotes (ID/KY/NE priors), all 14 competitive - no fire. T-002 ladder (prod, watch-reads-20261013-1714Z.json): 14/15 two-sided (E57 ask-only, excluded; spreads 1-4c <=8c), max |model-mid|=5.22c (E48: 0.1078 vs 16.0, sp2) - no 10c flag; research (R-seats mapping verified vs --dist). T-003 PMUS screen 13/13 ok, all edges negative (TX -6/-4, ME -8/-3, AK -7/-4, IA -4/-6, MI -5/-5, ctrl -7/-4, FOMC-hike -5/-5, FOMC-nc -5/-5, OH -9/-2, GA -2/-3, MN -3/-3, NH -2/-4, CA -3/-2) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/16 (sp9, mid 11.5, bid 7c) - no trigger (needs bid>=30c). T-007 pair FIRED (28-T1.5 mid 88.5 sp13 vs 29-T1.5 mid 68.5 sp3, gap 20.0c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live already +5 @ ~68.6 at thesis max; HOLDS (exit only if gap <10c or spreads >25c); -0.5c unrealized. T-008 CLV snapshot OK (24 legs, 1 Odds API credit) - measurement only. WEEK-6 SETTLE+REPORT (run once, this run): >=6c strategy - 27 games, 18 snapshots, win rate 6/18, hypo P&L +29.0c, mean CLV +17.30c; >=3c learning band - 27 games, 61 snapshots, win rate 28/61, hypo P&L +71.0c, mean CLV +15.53c. Note: flagged snapshots still dominated by in-play-vs-stale-consensus artifacts; mean CLV >> realized (win rate 33%) - no trigger change (pre-game 6c+ flags never materialize). T-009: NO (a) triggers (max gap 3.39c T0.8 < 8c; all 12 legs two-sided, spreads 1-2c <=5c; mids monotone - no (b) inversion); nowcast unchanged -> HOLD per 2026-10-12 standing decision. Exit rules not tripped; all positions hold: live +5 T0.3 @ 24.0 (mid 30.5 -> +6.5c/ct), -5 T0.4 @ ~21.4 (mid 15.5 -> +5.9c/ct in the money), +5 29FEB01-T1.5 @ ~68.6 (mid 68.5 -> -0.5c); demo -2 T0.2 @ -48, -5 T0.3 @ -53. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 28 rows upserted (T-001 0.582 vs 0.615, 14x T-002 incl exact tails B45 0.0385/A57 0.0200, T-005 0.08 vs 0.115, 12x T-009); paper-Kelly 28 rows, 0 actual (no trades); batch script scanner/watch_batch_1012_20261013.py. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
+
+- Watch 12:12 PT (2026-10-13): nowcast 0.2693 unchanged (changed=false; sigma 0.19; CPI print ~5:30am PT Wed 10/14). T-001 implied P(Dem control, rho=0.65)=57.9% vs CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.6c < 8c); Polymarket 63.5 (2c vs Kalshi < 5c, no note); 32/35 races on quotes (ID/KY/NE priors), all 14 competitive - no fire. T-002 ladder (prod): 14/15 two-sided (E57 ask-only, excluded; spreads 1-2c <=8c), max |model-mid|=5.2c (E48: 0.1077 vs 16.0, sp2) - no 10c flag; research. TAIL-MAPPING FIX: the 10:12 run recorded B45 fair as the R=44 point mass (3.85%); correct fair per the AGENTS.md mapping is the tail sum P(R<=44)=9.98% (R<=43 carries 6.17%, verified against seat_distribution directly). A57 1.93% was already correct. Max |model-mid| still 5.2c (E48); conclusion unchanged - no trigger. T-003 PMUS screen 13/13 ok, all edges negative (closest OH special dir B -2c) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/15 (sp8, mid 11, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED (28-T1.5 mid 88.5 sp13 vs 29-T1.5 mid 68.5 sp3, gap 20.0c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live already +5 @ ~68.6 at thesis max; HOLDS (exit only if gap <10c or spreads >25c); -0.1c unrealized. T-008 CLV snapshot OK (24 legs, 1 Odds API credit) - measurement only; Week-6 settle+report already done at the 10:12 run (this run's snapshot is routine). T-009: NO (a) triggers (max gap 7.55c T0.3 < 8c; all 12 legs two-sided, spreads 1-2c <=5c; mids monotone - no (b) inversion); nowcast unchanged -> HOLD per 2026-10-12 standing decision. Exit rules not tripped; all positions hold: live +5 T0.3 @ 24.0 (mid 26.0 -> +2c/ct), -5 T0.4 @ ~21.4 (mid 15.5 -> +5.9c/ct in the money), +5 29FEB01-T1.5 @ ~68.6 (mid 68.5 -> -0.1c); demo -2 T0.2 @ -48, -5 T0.3 @ -53. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 27 rows upserted (T-001 0.579 vs 0.615, 14x T-002 incl corrected B45 tail, T-005 0.08 vs 0.11, 11x T-009); paper-Kelly 27 rows, 0 actual (no trades); batch script scanner/watch_batch_1212_20261013.py; reads results/watch-reads-20261013-1914Z.json. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
+- Watch 16:12 PT: T-001 implied P(Dem control, rho=0.65)=57.8% vs CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.7c < 8c); Polymarket 63.5 (2c vs Kalshi < 5c, no note); 32/35 races on quotes (ID/KY/NE priors), all 14 competitive - no fire. T-002 ladder (prod): 14/15 two-sided (E57 ask-only, excluded; spreads 1-2c <=8c), max |model-mid|=4.63c (E48: 0.1087 vs 15.5, sp1) - no 10c flag; research; tails programmatic B45 P(R<=44)=0.1002, A57 P(R>=58)=0.0193. T-003 PMUS screen 13/13 ok, all edges negative (closest OH special dir B -2c, GA -2/-3) - no FLAG/NOTE; read-only. T-005 Henry 18356 leg 7/16 (sp9, mid 11.5, bid 7c) - no trigger (needs bid>=30c). T-007 pair FIRED again (28-T1.5 mid 88.0 sp14 vs 29-T1.5 mid 68.5 sp3, gap 19.5c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live +5 @ ~68.6 at thesis max; HOLDS (exit only if gap <10c or spreads >25c). T-008 CLV snapshot OK (24 legs, 1 Odds API credit) - 0 flags >=6c, 0 band >=3c (max dev 2.01c); measurement only. T-009: books EXTREMELY jittery into the print - batch read T0.2 21/42 (sp21, spread-invalid), T0.3 21/58 (sp37, spread-invalid), T0.4 5/6 (sp1, mid 5.5 vs fair 17.08 -> (a) FIRES mechanically, gap 11.58c); 5-min re-read T0.3 21/28 (sp7), T0.4 5/11 (sp6). -8.0c T0.2/T0.3 mid-inversion but depth_ok=False (<50 ct) -> no (b) trigger. NO NEW ENTRY per 2026-10-12 standing decision + print ~13h away (default-deny). T0.3 long HELD: 21/58 -> 21/28 is a pulled book (both bids collapsed), not a repricing - exiting into it would be punting (thin-book precedent 10-03); nowcast unchanged = the invalidation that matters. Positions: live +5 T0.3 @ 24.0, -5 T0.4 @ ~21.4, +5 29FEB01-T1.5 @ ~68.6; demo -2 T0.2 @ -48, -5 T0.3 @ -53. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 24 rows upserted (T-001 0.578 vs 0.615, 14x T-002 incl programmatic tails, T-005 0.08 vs 0.115, 8x T-009; T0.1/T0.2/T0.3/T1.0 excluded); paper-Kelly 24 rows, 0 actual (no trades); batch scanner/watch_batch_1612_20261013.py; reads results/watch-reads-20261013-2316Z.json. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
+- Watch 02:12 PT: T-001 implied P(Dem control, rho=0.65)=57.6% vs Kalshi CONTROLS-2026-D 61.5% (61/62, sp1; gap 3.9c < 8c) vs Polymarket 63.5% (2c off Kalshi mid < 5c - no cross-check note); all 14 competitive on market quotes - no fire. T-002 ladder (prod): 14/15 two-sided (E57 ask-only, excluded; spreads 1-2c <=8c), max |model-mid|=5.3c (E48: 0.1074 vs 16.0, sp2) - no 10c flag; stays research; tails programmatic B45/A57. T-003 PMUS screen 13/13 ok, all edges negative (closest OH special dir B -2c, GA -3c) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/15 (sp8, mid 11.0, bid 7c) - no trigger (needs bid>=30c). T-007 pair FIRED 112th time (28-T1.5 mid 88.5 sp13 vs 29-T1.5 mid 68.5 sp3, gap 20.0c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live +5 @ ~68.6 at thesis max; HOLDS (exit only if mid gap <10c or spreads >25c). T-008 CLV snapshot OK (24 legs, 1 Odds API credit) - measurement only. T-009 nowcast 0.2693 (10/08, unchanged this run; sigma 0.19; CPI print ~5:30am PT Wed 10/14, ~3h out). Trigger (a) FIRED mechanically on T0.3 (22/27, sp5, mid 24.5 vs fair 33.55, gap 9.05c) - NO NEW ENTRY per 2026-10-12 standing decision + print ~3h away (default-deny); T0.3 already at thesis max (live +5 @ 24.0). T0.2 (27/46, sp19) spread-invalid; T0.4 (8/11, sp3, mid 9.5 vs fair 17.08, gap 7.58c) no fire; rest no fire; no (b) inversion (T0.5/T0.6 -9.0c mid inversion fails 50ct depth rule). Invalidation rules not tripped (nowcast unchanged, core-leg spreads 1-5c tight); all positions hold. Live marks: T0.3 +5 @ 24.0 vs mid 24.5 -> +2.5c; T0.4 -5 @ ~21.4 vs bid 8 -> +67c unrealized; 29FEB01-T1.5 +5 @ ~68.6 vs mid 68.5 -> ~-0.5c. Demo: -2 T0.2 @ -48 (vs ask 46, +2c), -5 T0.3 @ -53 (vs ask 27, +130c unrealized) - hold. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 24 rows upserted (T-001, 14x T-002, T-005, 8x T-009; T-0.1/T0.2/T0.6/T1.0 excluded); paper-Kelly 24 new rows, 0 contracts actual (no trades this run); batch scanner/watch_batch_0212_20261014.py; reads results/watch-reads-20261014-0913Z.json. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
+- 2026-10-14 06:12 PT: re-run: implied P(Dem control, rho=0.65) = 57.7% vs Kalshi CONTROLS-2026-D 61.5% (61/62, spread 1c; gap 3.8c < 8c) vs Polymarket 63.5% (2c off Kalshi mid < 5c -> no cross-check note); 31/35 races on market quotes, all 14 competitive (missing competitive: []). Still does not fire.
+- 2026-10-14 06:12 PT: ladder re-read on PROD (14/15 legs two-sided, E57 ask-only excluded; spreads 1c; mids B45 6.5 E45 8.5 E46 9.5 E47 12.5 E48 15.5 E49 12.5 E50 11.5 E51 9.5 E52 6.5 E53 4.5 E54 3.5 E55 1.5 E56 1.5 A57 2.5): max |model(rho=0.65)-mid| = 4.79c (E48: 0.1071 vs 15.5, sp1). No 10c flag; stays research.
+- 2026-10-14 06:12 PT: T-003 PMUS screen 13/13 ok, all edges negative (closest GA dir A -2c, OH special dir B -2c) - no FLAG/NOTE; read-only, no action. FOMC legs repricing post-print: hike-25bp K 48/49 vs P 46/49, no-change K 50/51 vs P 49/50.
+- 2026-10-14 06:12 PT: T-005 Henry 18356 leg 7/16 (sp9, mid 11.5, bid 7c) - no trigger (needs bid>=30c).
+- 2026-10-14 06:12 PT: T-007 pair FIRED 113th time on batch read (28-T1.5 mid 87.0 sp12 vs 29-T1.5 mid 68.5 sp3, gap 18.5c, both <=25c) - NO ADD, live +5 @ ~68.6 at thesis max; HOLDS (verification re-read: 28-T1.5 80/94 sp14, 29-T1.5 66/85 sp19, gap 11.5c; exit only if mid gap <10c or spreads >25c). Second pair (28-T4.0 vs 29-T4.0, gap 30c on batch read) did NOT survive verification (28-T4.0 39/68 sp29, 29-T4.0 8/39 sp31, both fail <=25c) -> transient, no entry; 10-12 HOLD decision covers it regardless. Live unrealized vs 75.5 mid: +44.5c (pair converging).
+- 2026-10-14 06:12 PT: T-008 CLV snapshot OK (24 legs, 1 Odds API credit) - measurement only.
+- 2026-10-14 06:12 PT: SEPTEMBER CPI PRINTED HOT at 5:30am PT (+0.6% m/m vs +0.4% Aug, +3.7% y/y vs 3.6% est; core +0.3% m/m vs 0.2% est) - ladder books flickering. Batch reads (13:15Z) showed T0.3 5/8 sp3 / T0.4 2/3 sp1 (fire_a=True on stale nowcast 0.2693), but verification re-read ~10 min later showed T0.3 YES 1c x1001 / NO 62c (implied 1/38, sp37) and T0.4 1/15 (sp14); T0.1 sp23, T0.2 sp41 - the tight batch quotes were transient. Nowcast still 0.2693 (changed=false; pre-print, stale - expect an upward revision when Cleveland Fed ingests the hot print). NO NEW ENTRIES per 2026-10-12 standing decision + default-deny on the flickering book. Invalidation not tripped (nowcast unchanged, no methodology change; wide spreads are book disruption 45 min post-print, not a quotable exit - selling the live long into a 1c stub bid would be the artifact, not the rule). All positions hold. Live marks (unreliable mids, book flickering): T0.3 +5 @ ~24 vs verified mid 19.5 -> -22.5c; T0.4 -5 @ ~21.4 vs mid 8 -> +67c. Demo: -2 T0.2 @ -48, -5 T0.3 @ -53 - hold.
+- 2026-10-14 06:12 PT: No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 16 rows upserted (T-001, 14x T-002, T-005; T-009 SKIPPED - flickering mids would overwrite the good 04:12 rows with noise, 04:12 rows stand); paper-Kelly 16 new rows, 0 contracts actual (no trades this run); batch scanner/watch_batch_0612_20261014.py; reads results/watch-reads-20261014-1315Z.json. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
+- 2026-10-14 08:12 PT: T-001 implied P(Dem control, rho=0.65)=57.7% vs Kalshi CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.8c < 8c) vs Polymarket 63.5% (2c off Kalshi < 5c, no cross-check note); 31/35 races on quotes, all 14 competitive (TX p_D=0.635) - no fire. T-002 ladder (prod): 14/15 two-sided (E57 one-sided/empty, excluded; spreads 1-2c <=8c), max |model-mid|=5.29c (E48: 0.1071 vs 16.0, sp2) - no 10c flag; stays research (B45 tail 0.0987, A57 0.0192 programmatic). T-003 PMUS screen 13/13 ok, all edges negative (closest GA dir A -2c, OH special dir B -2c, CA gov dir B -2c) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/16 (sp9, mid 11.5, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED again (28-T1.5 mid 87.5 sp11 vs 29-T1.5 mid 68.5 sp3, gap 19.0c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live already +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or spreads >25c). T-008 CLV snapshot OK (24 legs, 1 Odds API credit) - measurement only; Week 6 settle+report done (all 27 games settled): >=6c band 18 flagged snaps, 6/18 wins, hypo P&L +29.0c, mean CLV +17.30c; learning band 61 snaps, 28/61, +71.0c, mean CLV +15.53c - flagged snaps remain in-play artifacts per Week-5 analysis, no live edge. T-009 NOWCAST REVISED FRESH to 0.2785 (changed=true, +0.92bp on the hot Sep CPI print +0.6% m/m 5:30am PT; stale-nowcast no-add rule lifted per step 0). Books stable with real depth this run (06:12 flicker resolved). Trigger (a) FIRED CHEAP-SIDE on T0.2 (34/36, sp2, mid 35.0 vs fair 55.96, gap 20.96c), T0.3 (16/18, sp2, mid 17.0 vs fair 35.33, gap 18.33c), T0.4 (2/4, sp2, mid 3.0 vs fair 18.34, gap 15.34c); no (b) inversion. NO ADD anywhere: live 2/2 legs at thesis max (+5 T0.3 @ 25, -5 T0.4 @ ~21.4; T0.2 would be a 3rd leg), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). Invalidation NOT tripped (nowcast revised to widen gaps, not close; core-leg spreads 1-2c; no methodology change). REGIME FLIP noted: ladder moved from rich-vs-fair to cheap-vs-fair since the 10-08 entries; live +5 T0.3 long (-40c vs mid 17) now aligned with the cheap-side trigger, demo shorts (-2 T0.2 +26c, -5 T0.3 +180c in the money) sit against it. Written exit rules don't fire on a flip -> HOLD per default-deny; flagged in record, not auto-closed. Live marks: T0.3 +5 @ 25 vs mid 17 -> -40c; T0.4 -5 @ ~21.4 vs bid 2 -> +97c; 29FEB01-T1.5 +5 @ ~68.6 vs mid 68.5 -> -0.5c. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 28 rows upserted (T-001 0.577 vs 0.615, 14x T-002 incl full-dist tails, T-005 0.08 vs 0.115, 12x T-009 on the fresh nowcast); paper-Kelly 28 new rows, 0 contracts actual (no trades this run); batch scanner/watch_batch_0812_20261014.py; reads results/watch-reads-20261014-1516Z.json. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
diff --git a/scanner/thesis_watch_reads.py b/scanner/thesis_watch_reads.py
index e9a54f9..5ce4c1f 100644
--- a/scanner/thesis_watch_reads.py
+++ b/scanner/thesis_watch_reads.py
@@ -11,7 +11,15 @@ from pathlib import Path
 sys.path.insert(0, str(Path(__file__).resolve().parent))
 from live_trade import client as prod_client
 
-NOWCAST, SIGMA = 0.22, 0.19
+def _load_nowcast():
+    # Freshness-checked by the watch (step 0); state file is the book of record.
+    p = Path(__file__).resolve().parent / "results" / "nowcast_state.json"
+    try:
+        return float(json.loads(p.read_text())["cpi_mom"])
+    except Exception:
+        return 0.27  # last verified live read, 2026-10-08
+
+NOWCAST, SIGMA = _load_nowcast(), 0.19
 
 def norm_cdf(x):
     return 0.5 * (1 + math.erf(x / math.sqrt(2)))

```


## Review

### 1. BLOCKERs

* **Silent fallback to hardcoded stale nowcast in `scanner/thesis_watch_reads.py`:**
  ```python
  def _load_nowcast():
      # Freshness-checked by the watch (step 0); state file is the book of record.
      p = Path(__file__).resolve().parent / "results" / "nowcast_state.json"
      try:
          return float(json.loads(p.read_text())["cpi_mom"])
      except Exception:
          return 0.27  # last verified live read, 2026-10-08
  ```
  Swallowing `Exception` and silently returning `0.27` means any missing file, partial write, key rename, or `cpi_mom: null` in `nowcast_state.json` will silently price the CPI ladder and evaluate trade triggers against an outdated constant (`0.27` is already stale relative to `0.2785` logged in `theses.md`, and will be completely wrong on future CPI months). Fail loudly or log an explicit flag in the output when the state file cannot be read.

### 2. MINORs

* **Unpaginated series query can silently drop legs in `scanner/hypothesis_reads.py`:**
  ```python
  url = ("https://api.elections.kalshi.com/trade-api/v2/markets"
         "?series_ticker=KXNBA&limit=200&status=open")
  ...
  tickers = [m["ticker"] for m in mk if m["event_ticker"] == "KXNBA-27"]
  ```
  Querying by `series_ticker=KXNBA` without following `cursor` pagination will silently truncate results if additional events/markets are opened under `KXNBA` and total open markets exceed 200, producing a partial `total` sum. Query `?event_ticker=KXNBA-27&limit=200&status=open` directly (and/or assert `cursor` is empty).
* **Import-time state load in `scanner/thesis_watch_reads.py`:**
  `NOWCAST, SIGMA = _load_nowcast(), 0.19` runs at module import time. If this module is imported before `nowcast_state.json` is refreshed in step 0 (or reused across runs), `NOWCAST` will be stale.
* **Hardcoded model name in `cmd_fair` (`scanner/second_opinion.py`):**
  ```python
  "--fair-source", f"gemini-4-argon independent estimate: {data.get('reasoning', '')}"[:300],
  ```
  If `cmd_fair` supports overriding `--model` via CLI args, hardcoding `gemini-4-argon` in `--fair-source` will mislabel the estimate's provenance when a non-default model is used.
* **Out-of-order log entries in `scanner/theses.md`:**
  `Watch 04:12 PT (2026-10-13)` is inserted before `Watch 00:12 PT (2026-10-13)`.

### 3. Missing Context

* **`scanner/hypothesis_reads.py`**: Cannot see `read_event` or `append` definitions (e.g., whether `append` resolves relative path `"results/h17_nba_sum.jsonl"` against `Path(__file__).parent` or CWD, and how `read_event` handles one-sided books where bid=0 vs `None`).
* **`scanner/second_opinion.py`**: Cannot see `cmd_fair` or `GEMINI_ASK` to verify whether `gemini-4-argon` is a valid model identifier accepted by the underlying CLI/API and whether `a.model` is passed to `gemini()`.
* **`scanner/thesis_watch_reads.py`**: Cannot see how `NOWCAST` is consumed downstream or whether `nowcast_state.json` is guaranteed to be written atomically before this script is invoked.

VERDICT: BLOCKER

# Code review — tennis-clv-fail-loud (2026-10-30)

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
2b. PONYTAIL pass (simplicity audit — Vinny 2026-10-21: the laziest
   solution that works wins; less code is the feature):
   - Does every added function, class, parameter, or abstraction earn its
     existence? Flag speculative generality: options/config/wrappers built
     for a single use site, or for a future that has not arrived.
   - Is anything re-implemented that this codebase or the Python stdlib
     already provides? Name the existing helper to call instead.
   - Dead code, unused imports/params, unreachable branches, debug
     leftovers: flag for deletion, not improvement.
   - Could the same behavior be a smaller diff? Say how, concretely
     (which lines collapse into what).
   Report these as PONYTAIL items, each with the simpler alternative.
   They count as MINOR-class unless the excess complexity sits on the
   money path (order placement, sizing, P&L, kill switch) or hides a
   correctness risk — then say so explicitly and treat as a BLOCKER.
3. Anything you cannot judge from the diff alone (say what context is missing).

Be concrete and terse. Do not praise. If the diff is clean, say CLEAN and
stop. End with one line: VERDICT: CLEAN | MINOR | BLOCKER.

Diff:
```diff
diff --git a/AGENT_STATUS.md b/AGENT_STATUS.md
index 2a4846e..1dfc1c8 100644
--- a/AGENT_STATUS.md
+++ b/AGENT_STATUS.md
@@ -10,6 +10,8 @@ unblocks), FINISHED (what changed, what was verified), NOTE.
 Any agent working in this repo: read this before starting, append on
 every state change. Summaries must match the actual diff.
 
+- 2026-10-26 20:12 PT | Muse | FINISHED | 20:12 PT thesis-watch: no trades (T-009 3 mechanical fires blocked by EXIT standing; T-002 max gap 6.39c E48, no 10c flag; T-007 11 qualifying pairs, no add per EXIT standing); 21 calib + 21 Kelly rows; PMUS 13/13 ok; CLV skipped (Odds quota); H-011 skipped (20:xx); positions hold; day realized $0, kill not tripped; report gate silent.
+- 2026-10-26 20:12 PT | Muse | STARTED | 20:12 PT thesis-watch: nowcast unchanged 0.2535, absence false, no kill switch, egress OK; evaluating triggers, both books, calibration/Kelly rows.
 - 2026-10-25 18:12 PT | Muse | FINISHED | 18:12 PT thesis-watch: no trades (T-009 5 mechanical fires blocked by EXIT standing; T-002 max gap 5.27c (B45; E48 19.5->14.5), no 10c flag, SPR-002 dead); 23 calib + 23 Kelly rows; PMUS 13/13 ok; CLV skipped (Odds quota); H-011 skipped (18:xx); positions hold; day realized $0, kill not tripped; report gate silent.
 - 2026-10-25 18:12 PT | Muse | STARTED | 18:12 PT thesis-watch: nowcast unchanged 0.2535, absence false, no kill switch, egress OK; evaluating triggers, both books, calibration/Kelly rows.
 - 2026-10-21 16:41 PT | Muse (subagent) | FINISHED | Sizing-reset review fix committed (supersedes the 16:17 line). All 6 round-1 BLOCKERs + 4 round-2 BLOCKERs fixed and re-verified; Argon rounds 3 and 4 both BLOCKER-free (VERDICT MINOR; transcripts gemini_logs/2026-10-21_sizing-reset-fix2-* and *-final-*); the round-3/4 MINORs worth fixing were fixed (independent best-effort fills on exempt exits, SystemExit-safe bayes fallback, factor recorded on partial-info exits, desc prints effective max( journal, venue ) max-loss; dead balance_cents deleted). Remaining MINORs judgment-kept: bayes MC loss limit has no $5 floor (methodology §2b states 5% of portfolio, no floor), bayes size_gate counts fees in max loss while harnesses don't (arming gate stricter than execution gate = conservative), exempt-branch glue stays per-harness (the pure gate is shared in sizing.py). Verified: 20k-case algebra fuzz exact; synthetic tests for flip-capped, phantom-lot venue-measurement, bucket charged cap_ml, venue-flip not exempt, settlement frees bucket, balance-down exit proceeds / open refuses; real books unchanged (Kalshi CPI bucket 863c of 1329c cap, kill $26.58; PMUS 62c of 500c floor cap, kill $10). Dry-run only throughout, no live orders.
@@ -63,3 +65,15 @@ every state change. Summaries must match the actual diff.
 - 2026-10-25 04:12 PT | Muse | FINISHED | 04:12 PT thesis-watch: no trades (T-009 4 mechanical fires NO ADD per EXIT standing; T-002 E48 gap 8.98c, no 10c flag, SPR-002 dead; T-001 gap 1.7c<8c; T-007 11 qualifying pairs NO ADD; T-003 13/13 ok). Positions hold (live +5 T0.3/-5 T0.4/+5 29FEB01-T1.5; demo -2 T0.2/-5 T0.3); day realized $0, kill not tripped. 23 calib + 23 Kelly rows (Kelly convention now documented P(YES)/YES-price; pre-02:12 no-side rows stored complements - flagged for Nov analysis); argon MINOR (transcript-verified, no BLOCKERs); CLV skipped (Odds quota); H-011 skipped (04:xx). No errors. Report gate: silent.
 - 2026-10-25 20:12 PT | Muse | STARTED | 20:12 PT thesis-watch: nowcast unchanged (0.2535), not away, no kill switch, egress_ensure exit 0; evaluating triggers per theses.md, both books, calibration/Kelly rows.
 - 2026-10-25 20:12 PT | Muse | FINISHED | 20:12 PT thesis-watch: no trades (T-009 5 mechanical fires NO ADD per EXIT standing; T-002 max gap 5.53c E48, no 10c flag, SPR-002 dead; T-001 gap 1.8c<8c; T-007 11 qualifying pairs NO ADD; T-003 13/13 ok). Positions hold (live +5 T0.3/-5 T0.4/+5 29FEB01-T1.5; demo -2 T0.2/-5 T0.3); day realized $0, kill not tripped. 23 calib + 23 Kelly rows, 0 contracts actual; argon MINOR (transcript-verified, no BLOCKERs); CLV skipped (Odds quota, resets Nov 1); H-011 skipped (20:xx). No errors. Report gate: silent.
+- 2026-10-25 22:12 PT | Muse | FINISHED | 22:12 PT thesis-watch: no trades (T-009 5 mechanical fires NO ADD per EXIT standing; T-002 max gap 6.06c E48, no 10c flag, SPR-002 dead, E56 newly two-sided; T-001 gap 2.0c<8c; T-007 11 qualifying pairs NO ADD; T-003 13/13 ok). Positions hold (live +5 T0.3/-5 T0.4/+5 29FEB01-T1.5; demo -2 T0.2/-5 T0.3); day realized $0, kill not tripped. 24 calib + 24 Kelly rows, 0 contracts actual; numbers verified against watch-reads-20261026-0513Z.json; no commit this run so no Argon pre-commit review. CLV skipped (Odds quota, verified live, resets Nov 1); H-011 skipped (22:xx). No errors. Report gate: silent.
+- 2026-10-26 12:12 PT | Muse | FINISHED | 12:12 PT thesis-watch: no trades (T-009 3 mechanical fires NO ADD per EXIT standing; T-002 max gap 6.37c E48, no 10c flag, SPR-002 dead; T-001 gap 3.2c<8c; T-007 11 qualifying pairs NO ADD; T-003 13/13 ok). Positions hold (live +5 T0.3/-5 T0.4/+5 29FEB01-T1.5; demo -2 T0.2/-5 T0.3); day realized $0, kill not tripped. 21 calib + 21 Kelly rows, 0 contracts actual; argon MINOR (transcript-verified, no BLOCKERs); CLV snapshot skipped (Odds quota, resets Nov 1), weekend settle/report ran once (>=6c 12/28 win, +200.0c hypo, mean CLV 14.68c); H-011 skipped (12:xx). No errors. Report gate: silent except CLV settle summary.
+- 2026-10-27 08:12 PT | Muse | FINISHED | 08:12 PT thesis-watch: no trades (nowcast CHANGED 0.2535->0.2421; T-009 fires T0.1/T0.3/T0.4 NO ADD per EXIT standing; T-001 gap 3.6c<8c, 14/14 races on quotes; T-002 max gap 6.15c E48, no 10c flag; T-007 11 qualifying pairs NO ADD; T-003 13/13 ok). Positions hold (live +5 T0.3/-5 T0.4/+5 29FEB01-T1.5; demo -2 T0.2/-5 T0.3); day realized $0, kill not tripped. 21 calib + 21 Kelly rows, 0 contracts actual; CLV skipped (Odds quota, resets Nov 1); H-011 skipped (08:xx). Egress tunnel dropped mid-run, self-healed (restarted 15:17:30 UTC). SPR-003 Oct 27 baseline: Kalshi legs captured (Dec H25 73/75 mid 74.0) but FedWatch failed twice (CME HTTP/2 reset) — baseline dev incomplete, retry next run. Step 10 skipped (no new LIVE-ARMED thesis; T-013 still DRAFT). No commit this run. Report gate: silent.
+- 2026-10-27 12:12 PT | Muse | FINISHED | 12:12 PT thesis-watch: no trades (T-009 4 mechanical fires NO ADD per EXIT standing; T-002 max gap 6.14c E48, no 10c flag, SPR-002 dead; T-001 gap 3.2c<8c; T-007 11 qualifying pairs NO ADD; T-003 PMUS 13/13 ok). Positions hold (live +5 T0.3/-5 T0.4/+5 29FEB01-T1.5; demo -2 T0.2/-5 T0.3); day realized $0, kill not tripped. 22 calib + 22 Kelly rows, 0 contracts actual; nowcast unchanged 0.2421 (revision from 0.2535 captured 08:12 today); CLV skipped (Odds quota, resets Nov 1); H-011 skipped (12:xx). No errors. No commit (foreign untracked files in tree). Report gate: silent.
+- 2026-10-27 16:12 PT | Muse | FINISHED | 16:12 PT thesis-watch: no trades (T-009 4 mechanical fires NO ADD per EXIT standing; T-002 max gap 6.24c E48, no 10c flag, SPR-002 dead; T-001 gap 3.3c<8c; T-007 11 qualifying pairs NO ADD; T-003 PMUS 13/13 ok). Positions hold (live +5 T0.3/-5 T0.4/+5 29FEB01-T1.5; demo -2 T0.2/-5 T0.3); day realized $0, kill not tripped. 24 calib + 24 Kelly rows, 0 contracts actual (T-0.1 row added via addendum after initial batch excluded it); CLV skipped (Odds quota, resets Nov 1); H-011 skipped (16:xx). No errors. No commit (foreign untracked files in tree). Report gate: silent.
+- 2026-10-27 18:12 PT | Muse | STARTED | 18:12 PT thesis-watch: nowcast unchanged 0.2421, absence false, no kill switch, egress OK; evaluating triggers, both books, calibration/Kelly rows.
+- 2026-10-27 18:12 PT | Muse | FINISHED | 18:12 PT thesis-watch: no trades (T-009 3 mechanical fires blocked by EXIT standing; T-002 max gap 6.25c E48, no 10c flag; T-007 11 qualifying pairs, no add per EXIT standing); 23 calib + 23 Kelly rows; PMUS 13/13 ok; CLV skipped (Odds quota); H-011 skipped (18:xx); positions hold; day realized $0, kill not tripped; report gate silent.
+- 2026-10-28 00:12 PT | Muse | STARTED | 00:12 PT thesis-watch: nowcast unchanged 0.2421, absence false, no kill switch, egress OK; evaluating triggers, both books, calibration/Kelly rows.
+- 2026-10-28 00:12 PT | Muse | FINISHED | 00:12 PT thesis-watch: no trades (T-009 4 mechanical fires NO ADD per EXIT standing; T-002 max gap 6.14c E48, no 10c flag, SPR-002 dead; T-001 gap 2.4c<8c; T-007 11 qualifying pairs NO ADD; T-003 PMUS 13/13 ok); 24 calib + 24 Kelly rows, 0 contracts actual; positions hold (live +5 T0.3/-5 T0.4/+5 29FEB01-T1.5 plus Vinny personal +8.81 KXATPMATCH, not managed; demo -2 T0.2/-5 T0.3); day realized $0, kill not tripped; CLV skipped (Odds quota, resets Nov 1); H-011 skipped (00:xx); step 10 skipped (no new LIVE-ARMED, T-013 still DRAFT). No commit (foreign untracked files in tree). Report gate: silent.
+- 2026-10-30 08:00 PT | Muse | FINISHED | Daily scan: index complete (231,081 recs, both venues); snapshot 70 books/0 err/FedWatch ok (tunnel down at start, egress_ensure self-healed, retry clean); scan 120 mkts arb 0; linkcheck 0 flags; Senate gap 3.2c; PMUS pair -0.1c, 0 flagged; odds compare SKIPPED (Odds quota 0, resets Nov 1) — quota report trigger fired.
+- 2026-10-30 08:00 PT | Muse | STARTED | Daily scan: market_index refresh, shared_snapshot, scan, linkcheck, senate_model, odds_compare, polymarket_compare.
+- 2026-10-28 08:12 PT | Muse | FINISHED | 08:12 PT thesis-watch: no trades (T-009 4 mechanical fires NO ADD per EXIT standing; T-002 max gap 6.10c B45 tail / 5.28c E48, no 10c flag, SPR-002 dead; T-001 gap 1.6c<8c; T-007 11 qualifying pairs NO ADD; T-003 PMUS 13/13 ok); 24 calib + 24 Kelly rows; positions hold (live +5 T0.3/-5 T0.4/+5 29FEB01-T1.5 + personal ATPMATCH); day realized $0, kill not tripped; CLV skipped (Odds quota); H-011 skipped (08:xx).
diff --git a/scanner/catalysts.md b/scanner/catalysts.md
index d122663..c3c412d 100644
--- a/scanner/catalysts.md
+++ b/scanner/catalysts.md
@@ -7,34 +7,34 @@ via web search. Hypotheses in hypotheses.md must name a catalyst from here
 
 ## Sports (auto)
 
-`catalysts.py` FAILED again today (2026-10-29) — same urllib transport
+`catalysts.py` FAILED again today (2026-10-30) — same urllib transport
 flakiness (RemoteDisconnected on the /sports fetch). The section below
 was refreshed via curl against the same /events endpoint instead (free;
 /events still returns data despite the /odds quota showing 0 remaining /
 500 used). Lesson (standing): when catalysts.py's urllib fails, curl is
 the fallback, not a skipped refresh.
 
-- NFL: Week 8 done (TNF NE@CHI: CHI 30-24; Sun Oct 25: PIT 16-10 NO,
-  MIN 16-10 IND, CIN 35-13 BAL, CLE 27-24 TEN, TB 43-13 CAR, ATL 29-20
-  SF, NYG 27-21 HOU OT, DEN 30-16 ARI, LAR 35-21 LV, DET 20-17 GB,
-  SEA 20-3 KC in the Sunday-night game; MNF Oct 26: DAL 38-21 PHI).
-  TNF TONIGHT Oct 29: CAR@GB 5:15pm PT (Oct 30 00:15Z). Week 9 slate
-  Sun Nov 1 (ARI@DAL, ATL@TB, BAL@BUF, TEN@CIN, CLE@PIT, MIN@DET,
-  IND@JAX, LV@NYJ, LAC@LAR, KC@DEN, NE@MIA; PHI@WAS Nov 1 evening PT;
-  CHI@SEA Nov 2 evening PT) + TNF Nov 5 JAX@BAL.
+- NFL: Week 8 done (TNF Oct 29: GB 27-19 CAR, verified via press;
+  Sun Oct 25: PIT 16-10 NO, MIN 16-10 IND, CIN 35-13 BAL, CLE 27-24
+  TEN, TB 43-13 CAR, ATL 29-20 SF, NYG 27-21 HOU OT, DEN 30-16 ARI,
+  LAR 35-21 LV, DET 20-17 GB, SEA 20-3 KC in the Sunday-night game;
+  MNF Oct 26: DAL 38-21 PHI). Week 9 slate Sun Nov 1 (ARI@DAL,
+  ATL@TB, BAL@BUF, TEN@CIN, CLE@PIT, MIN@DET, IND@JAX, LV@NYJ,
+  LAC@LAR, KC@DEN, NE@MIA; PHI@WAS Nov 1 evening PT; CHI@SEA
+  Nov 2 evening PT) + TNF Nov 5 JAX@BAL. Week 10 slate Sun Nov 8
+  (CIN@ATL, CLE@NO, DAL@IND, DET@MIA, NYJ@KC, LAR@WAS, NYG@PHI,
+  HOU@LAC, LV@SF, ARI@SEA; TB@CHI Nov 9 evening PT).
   DATA FREEZE continues: the 2h watch's NFL snapshots stopped Oct 18
   23:18Z (quota 0 remaining; Nov 1 reset expected). H-006 VERDICT
   LANDED Oct 27 (REJECTED).
-- ATP Vienna Open: R2 today Oct 29 (Alcaraz vs Basilashvili, Musetti
-  vs Fery, Griekspoor vs Zverev, Berrettini vs Cobolli; Medvedev vs
-  Mannarino Oct 30). ATP Swiss Indoors Basel: R2 today Oct 29 (Fils
-  vs Michelsen, Lehecka vs Altmaier, Shapovalov vs Fritz, Struff vs
-  Djokovic, Kym vs Shelton). WTA Pan Pacific Open (Tokyo): R2 Oct 30
-  (Joint vs Rakhimova, Parks vs Pohankova, Fernandez vs Rybakina,
-  Shnaider vs Eala).
-  H-001 remains STALLED (last new data Oct 18, day 11) —
-  tennis_clv.py still crashes on the quota-error string; volume
-  exists but is uncapturable until the quota resets.
+- ATP Vienna Open: QFs today Oct 30 (Fery vs Zverev, de Minaur vs
+  Berrettini per /events). ATP Swiss Indoors Basel: QFs today Oct 30
+  (Lehecka vs Kym, Borges vs Struff per /events). WTA Pan Pacific
+  Open (Tokyo): R2/SFs Oct 31 (Rakhimova vs Fernandez, Pohankova vs
+  Shnaider per /events).
+  H-001 now BLOCKED (fix-or-kill: tennis_clv.py quota-crash fix due
+  Oct 30, quota resets Nov 1, kill Nov 4 if no new snapshot or <2h
+  bucket still empty; owner hypothesis job). Last new data Oct 18.
 - MLB postseason: SEASON OVER — Brewers beat Rays 4-1 in WS Game 5
   Oct 28, winning the first World Series title in franchise history
   (series 4-1; G6/G7 not played). H-014/H-015/H-019/H-032/H-038/H-043
@@ -79,6 +79,14 @@ the fallback, not a skipped refresh.
   but the overreaction metric needs the FedWatch side.
   H-041 gate: the 2h watch owner must confirm the Nov 18 minutes
   reads by Nov 17 or H-041 does not advance to TESTING.
+  CORRECTION 2026-10-30: fedwatch_status.json now shows
+  consecutive_failures 0, last_good_trade_date 2026-10-29 — the CME
+  pull RECOVERED on Oct 29 (after this cron's Oct 29 run): Dec 9
+  meeting P(3.75–4.00%) 20.1% / P(4.00–4.25%) 79.9%, i.e. a Dec
+  hike prob of 79.9% vs Kalshi Dec-H25 76.5c (dev −3.4c on Oct 29).
+  H-033's verdict stands INCONCLUSIVE (its metric needs the Oct 27
+  FedWatch leg, which never arrived); the recovered feed is live
+  for H-041's Nov 18 reads.
 - Nov 18: FOMC minutes for the Oct 27–28 meeting (Fed calendar
   trackers; H-009 revival window)
 - Nov 10: October CPI (BLS schedule, 8:30am ET — confirmed 2026-10-12)
@@ -114,10 +122,12 @@ the fallback, not a skipped refresh.
   Artificial the only mover (gained a 1c YES bid). The (a)→(b) buzz
   read is essentially flat — against phase 1. Next reads (c) wide
   release, (d) +14d.
-- Oct 26 – Nov 4: 39th Tokyo International Film Festival (runs
-  through Nov 4; gala includes Behemoth!, Fjord, Wild Horse Nine —
-  three of H-003's mapped LFF films; phase-1b note only, phase 1
-  printed flat — NOT a new hypothesis per the learnings constraint)
+- Oct 26 – Nov 4: 39th Tokyo International Film Festival (dates
+  re-verified 2026-10-30 via web search: Oct 26–Nov 4, official
+  TIFF site + Wikipedia; runs through Nov 4; gala includes
+  Behemoth!, Fjord, Wild Horse Nine — three of H-003's mapped LFF
+  films; phase-1b note only, phase 1 printed flat — NOT a new
+  hypothesis per the learnings constraint)
 
 ## How to add one
 
diff --git a/scanner/tennis_clv.py b/scanner/tennis_clv.py
index ae7e5bb..6be3899 100644
--- a/scanner/tennis_clv.py
+++ b/scanner/tennis_clv.py
@@ -49,6 +49,21 @@ WATCH_DEV_C = 3.0
 MAX_SPREAD_C = 4.0  # tennis books run a touch wider than NFL; measure first
 
 
+def _require_list(resp, what):
+    """Fail loud on a non-list API response instead of dying with a bare
+    TypeError downstream. The Odds API returns a quota-error STRING (or
+    error dict) once the monthly quota is exhausted; iterating it as a
+    list of events silently produces string-indices TypeErrors (seen
+    Oct 19-29, H-001 BLOCKED). A fail-loud exit spends 0 credits and
+    writes no snapshot rows."""
+    if isinstance(resp, list):
+        return resp
+    detail = resp if isinstance(resp, str) else json.dumps(resp)[:300]
+    raise SystemExit(
+        f"FAIL LOUD: {what} returned a non-list response (likely Odds API "
+        f"quota error): {detail}; no snapshot written, 0 credits spent")
+
+
 def norm(name):
     return set(name.lower().replace(".", "").split())
 
@@ -92,13 +107,16 @@ def odds_event_map(need_names):
     Discovery (/sports, /events) is free; only matched events get an odds pull.
     """
     key = _odds_key()
-    sports = get_json(f"{ODDS}/sports?apiKey={key}")
+    sports = _require_list(get_json(f"{ODDS}/sports?apiKey={key}"),
+                           "Odds API /sports")
     tour_keys = [s["key"] for s in sports
                  if s["key"].startswith("tennis_") and s.get("active")]
     events = []
     for tk in tour_keys:
         try:
-            evs = get_json(f"{ODDS}/sports/{tk}/events?apiKey={key}")
+            evs = _require_list(
+                get_json(f"{ODDS}/sports/{tk}/events?apiKey={key}"),
+                f"Odds API /events ({tk})")
         except Exception:
             continue
         for e in evs:
@@ -131,10 +149,10 @@ def cmd_snapshot():
         print("no odds events matched kalshi players; 0 credits spent")
         return
     ids = ",".join(matched)
-    odds = get_json(
+    odds = _require_list(get_json(
         f"{ODDS}/sports/upcoming/odds?apiKey={_odds_key()}"
         f"&regions=us&markets=h2h&oddsFormat=american&eventIds={ids}"
-    )
+    ), "Odds API /odds")
     ev_by_id = {e["id"]: e for e in odds}
     ts = datetime.now(timezone.utc).isoformat()
     n = 0

```


## Review

### 1. BLOCKERs
None.

### 2. MINORs
- **`scanner/tennis_clv.py` (`_require_list`)**:
  ```python
  detail = resp if isinstance(resp, str) else json.dumps(resp)[:300]
  ```
  If `resp` is a `str` (e.g., an HTML 502/Cloudflare error page), it is not truncated by `[:300]`.
- **`AGENT_STATUS.md`**:
  - Entries are appended out of chronological order (`2026-10-26 20:12 PT` is inserted at the top while later dates are appended at the bottom, and `2026-10-28 08:12 PT` is placed after `2026-10-30 08:00 PT`).
  - No status entry corresponds to the `scanner/tennis_clv.py` / `scanner/catalysts.md` changes in this diff, violating the file header (`Summaries must match the actual diff`).

### 2b. PONYTAIL pass
- **`scanner/tennis_clv.py:52-64`**: In `_require_list`, `detail = resp if isinstance(resp, str) else json.dumps(resp)[:300]` can be `str(resp)[:300]` (truncates strings as well and drops the `json.dumps` call). Also, if `get_json` is local to `tennis_clv.py` and all its callers expect a list, the check belongs inside `get_json(url)` rather than wrapping every call site.

### 3. Missing context
- Definition of `get_json` in `scanner/tennis_clv.py` (whether it is local to this module or imported, and whether `json` is imported in scope for `json.dumps`).

VERDICT: MINOR

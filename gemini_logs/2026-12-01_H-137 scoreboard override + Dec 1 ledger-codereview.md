# Code review — H-137 scoreboard override + Dec 1 ledger (2026-12-01)

- model: gemini-4-hydrogen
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
diff --git a/scanner/catalysts.md b/scanner/catalysts.md
index a413534..32de4ad 100644
--- a/scanner/catalysts.md
+++ b/scanner/catalysts.md
@@ -7,7 +7,8 @@ via web search. Hypotheses in hypotheses.md must name a catalyst from here
 
 ## Sports (auto)
 
-`catalysts.py` ran Nov 30 (sports section below from the Nov 30 pull — first run printed the NFL section; the curl pull confirms the same 22 events; the script still has no curl fallback).
+`catalysts.py` ran Dec 1 (curl pull — the script still fails on urllib IncompleteRead, no curl fallback): 14 upcoming NFL events — KC@LAR Fri Dec 4 01:15Z; Dec 6 slate (DET@ATL, JAX@CHI, CIN@CLE, MIA@DEN, GB@NO, LAC@TB, SF@NYG, WAS@TEN 18:00Z; PHI@ARI 21:05Z; BUF@NE, CAR@MIN 21:25Z); HOU@PIT Mon Dec 7 01:20Z; DAL@SEA Tue Dec 8 01:15Z. CAR@TB (Dec 1 01:15Z) kicked off and dropped as past. All three Nov 27 FLAG games (MIA@DEN, SF@NYG, HOU@PIT) confirmed present.
+  UPDATE 2026-12-01: ZQ benchmark FRESH again — fedwatch_fallback.py pulled the Nov 30 close (Dec hike 94.3% / hold 0.0% / >25bp 5.7%; Jan buckets 33.7/62.7/3.7; Mar hike 46.4%): the 5-day staleness (Nov 25 last good) is resolved; Nov 27 settle never published on Yahoo (no Nov 27 bar exists). Kalshi Dec H25 94/95 (mid 94.5) vs ZQ 94.3% — gap +0.2c, tracking; H0 mid 2.0c vs hold 0.0% (+2.0c); H26 mid 4.5c vs >25bp 5.7% (−1.2c). Payrolls Dec 4 (print-time protocol must run — T+2m/T+120m reads, owner: hypothesis job); FOMC Dec 8–9; Nov CPI Dec 10; PPI Dec 11.
 
 - NFL: Nov 29 slate (ATL@MIN, BAL@HOU, NO@CIN, NYG@IND, TEN@JAX, NYJ@MIA 18:00Z — kicked off 10:00 PT, in progress; NE@LAC 21:05Z; WAS@ARI, SEA@SF 21:25Z); LV@CLE Mon Nov 30 01:20Z; CAR@TB Tue Dec 1 01:15Z; KC@LAR Fri Dec 4 01:15Z (CORRECTION: the Nov 27 note said KC@LAC — the live feed says the Rams host, not the Chargers); Dec 6 slate (DET@ATL, JAX@CHI, CIN@CLE, GB@NO, LAC@TB, WAS@TEN 18:00Z; PHI@ARI 21:05Z; BUF@NE, CAR@MIN 21:25Z); DAL@SEA Tue Dec 8 01:15Z. FLAG: three games from the Nov 27 list are NOT in today's pull — MIA@DEN and SF@NYG (Dec 6), HOU@PIT (Dec 7 01:20Z) — possible flex/reschedule or an endpoint window; verify on the next pull, not asserted as cancelled. Past games dropped (DEN@PIT Nov 27, KC@BUF Nov 27, Thanksgiving slate Nov 26). FLAG RESOLVED Nov 30: MIA@DEN, SF@NYG and HOU@PIT are back in the feed.
   H-006 VERDICT LANDED Oct 27 (REJECTED). H-056 VERDICT LANDED Nov 10 (REJECTED — final panel injury n=24 mean |dev| 0.78c vs clean n=30 0.38c, gap 0.40c; both bars missed, sample bars met).
diff --git a/scanner/family_scoreboard.md b/scanner/family_scoreboard.md
index 3d42238..de7387e 100644
--- a/scanner/family_scoreboard.md
+++ b/scanner/family_scoreboard.md
@@ -8,19 +8,19 @@ Per-family notes are hand-written commentary in the script's NOTES dict, current
 
 ## Funnel
 
-Funnel: 129 entries → 124 TESTING → 95 closed → 10 CONFIRMED → 5 theses → 0 armed → 0 traded. Bottleneck: theses → armed.
+Funnel: 134 entries → 131 TESTING → 99 closed → 10 CONFIRMED → 5 theses → 0 armed → 0 traded. Bottleneck: theses → armed.
 
 Definitions, all from this same parse: TESTING = entries that entered TESTING (closed + TESTING + BLOCKED); closed = CONFIRMED + REJECTED + INCONCLUSIVE + STALE; theses = distinct theses graduated on an explicit 'Tracking hypothesis' / 'Graduation package' line; armed = graduated theses that reached LIVE-ARMED (a thesis with a live order row counts as ever-armed even if its Status line no longer says so); traded = graduated theses with live order rows in live_trades.jsonl (none). 8 theses overall ever reached LIVE-ARMED (including pre-pipeline theses); 4 distinct theses in live_trades.jsonl overall (T-007, T-009, T-012, T-016), of which the non-pipeline ones are T-007, T-009, T-012, T-016 — so the pipeline's own traded count is 0.
 
 | Rank | Family | n | Conf | Rej | Inc | Stale | Testing | Queued | Blocked | Theses | Confirm rate | Status |
 |-----:|--------|---:|-----:|----:|----:|------:|--------:|-------:|--------:|-------:|-------------:|--------|
 | 1 | sums | 10 | 3 | 5 | 1 | 0 | 1 | 0 | 0 | 1 | 33% | dead |
-| 2 | cross-venue | 17 | 3 | 5 | 7 | 1 | 1 | 0 | 0 | 1 | 20% | live |
-| 3 | btc-vol | 28 | 2 | 5 | 12 | 0 | 8 | 1 | 0 | 1 | 11% | live |
+| 2 | cross-venue | 18 | 3 | 5 | 7 | 1 | 2 | 0 | 0 | 1 | 20% | live |
+| 3 | btc-vol | 30 | 2 | 8 | 13 | 0 | 6 | 1 | 0 | 1 | 9% | live |
 | 4 | fed-term-structure | 9 | 0 | 1 | 3 | 0 | 5 | 0 | 0 | 1 | 0% | live |
-| 5 | cpi-ladder | 10 | 0 | 6 | 2 | 0 | 1 | 1 | 0 | 1 | 0% | live |
+| 5 | cpi-ladder | 11 | 0 | 6 | 2 | 0 | 3 | 0 | 0 | 1 | 0% | live |
 | 6 | weather | 18 | 2 | 3 | 1 | 0 | 11 | 1 | 0 | 0 | 33% | live |
-| 7 | print-response | 8 | 0 | 0 | 2 | 2 | 2 | 2 | 0 | 0 | 0% | live |
+| 7 | print-response | 8 | 0 | 0 | 2 | 2 | 4 | 0 | 0 | 0 | 0% | live |
 | 8 | component-to-aggregate | 4 | 0 | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 0% | live |
 | 9 | awards | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0% | live |
 | 10 | fundamentals | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0% | live |
@@ -29,7 +29,7 @@ Definitions, all from this same parse: TESTING = entries that entered TESTING (c
 | 13 | quoting | 2 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0% | live |
 | 14 | attention | 3 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0% | dead |
 | 15 | sports | 9 | 0 | 3 | 5 | 1 | 0 | 0 | 0 | 0 | 0% | live |
-| 16 | level-gap | 5 | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0% | live |
+| 16 | level-gap | 6 | 0 | 5 | 0 | 0 | 0 | 1 | 0 | 0 | 0% | live |
 
 ## Per-family notes
 
@@ -39,13 +39,13 @@ Closed by Vinny's direction (2026-10-25, 2026-11-05). Adding-up deviations are s
 
 Graduated theses: T-014.
 
-### cross-venue (17 entries; members: H-025, H-028, H-030, H-031, H-032, H-034, H-035, H-037, H-038, H-039, H-040, H-047, H-049, H-054, H-057, H-075, H-081)
+### cross-venue (18 entries; members: H-025, H-028, H-030, H-031, H-032, H-034, H-035, H-037, H-038, H-039, H-040, H-047, H-049, H-054, H-057, H-075, H-081, H-136)
 
 Liquid books agree to the cent (H-030/H-032/H-034: mean |dev| 0.25-0.44c; H-075 Dec decision legs 0.86c, agreeing exactly on 4 of 7 days including the print). Gaps need an illiquidity, timing, or settlement reason; devs between non-equivalent contracts are rules spreads (H-054), not mispricings. The drift-gap idea is closed (H-075 REJECTED Nov 14).
 
 Graduated theses: T-015.
 
-### btc-vol (28 entries; members: H-010, H-011, H-072, H-074, H-076, H-078, H-084, H-085, H-086, H-087, H-089, H-093, H-094, H-095, H-097, H-099, H-102, H-104, H-106, H-107, H-108, H-110, H-115, H-120, H-126, H-128, H-130, H-132)
+### btc-vol (30 entries; members: H-010, H-011, H-072, H-074, H-076, H-078, H-084, H-085, H-086, H-087, H-089, H-093, H-094, H-095, H-097, H-099, H-102, H-104, H-106, H-107, H-108, H-110, H-115, H-120, H-126, H-128, H-130, H-132, H-134, H-137)
 
 Mixed, live. H-072 CONFIRMED on the literal bar but sign-split (2 weekend compressions + 1 crash-day expansion); H-078 INCONCLUSIVE (weekday mean |dev| 10.42% vs weekend 37.6%, bar missed by 0.42pp); the ladder over-responds to IV moves (H-074, ~140%, INCONCLUSIVE); the 5-day gap was horizon-contaminated (H-076, INCONCLUSIVE) and H-087 is the corrected test. T-017 stays DRAFT on the Argon EXIT.
 
@@ -57,7 +57,7 @@ Jan over-moved on the print (H-071 beta 2.38, reject direction); the H0 tail leg
 
 Graduated theses: T-013.
 
-### cpi-ladder (10 entries; members: H-005, H-012, H-013, H-045, H-052, H-058, H-068, H-077, H-088, H-092)
+### cpi-ladder (11 entries; members: H-005, H-012, H-013, H-045, H-052, H-058, H-068, H-077, H-088, H-092, H-135)
 
 The ladder tracks the nowcast within noise (H-045/H-052: between bars, and the print beat both anchors); the Nov ladder's mu is anchored near -0.02% while the nowcast is volatile (H-068/H-077). No lottery premium on CPI tails (H-005). Early-month nowcasts are unanchored: never use a day-2 nowcast as ground truth.
 
@@ -103,7 +103,7 @@ Not an edge on liquid books (H-050: resting orders earn -0.39c/fill; H-051: no R
 
 Kalshi tracks the sportsbook consensus within ~1c on average (H-062: mean 1.02c, no leg >=3.5c in 90 legs; H-056: injury gap 0.40c). Headlines are already in the consensus by read time. A sports edge needs a trigger the books do not price (in-game injury) or a sample the consensus misses.
 
-### level-gap (5 entries; members: H-053, H-067, H-073, H-083, H-127)
+### level-gap (6 entries; members: H-053, H-067, H-073, H-083, H-127, H-133)
 
 Dead as a level trade. Gaps whipsaw (H-067: -16.2c to +10.1c to +0.2c) and the venues move in opposite directions (H-073 sign agreement 1/4); the futures moves were positioning unwinds (S-043 COT), not information. A gap needs a persistence bar AND a sign-agreement check, and must never be scored against a stale benchmark (H-053).
 
diff --git a/scanner/family_scoreboard.py b/scanner/family_scoreboard.py
index 525f803..3ec8dfd 100644
--- a/scanner/family_scoreboard.py
+++ b/scanner/family_scoreboard.py
@@ -98,6 +98,12 @@ OVERRIDES = {
                               # ladder; title has no "btc" keyword
     "H-100": "weather",       # NWS revision-lag test; title/hypothesis text
                               # has no "weather" keyword (KXHIGHNY temp ladder)
+    "H-134": "btc-vol",       # fixed-expiry 5-day IV-response validation;
+                              # title/hypothesis text has no "btc" keyword
+                              # (KXBTCD 5-day ladder, Deribit 11DEC26 IV)
+    "H-137": "btc-vol",       # weekend 8-hour shoulder strangle; title/
+                              # hypothesis text has no "btc" keyword
+                              # (KXBTCD daily ladder, S-082 fixed-expiry IV)
     "H-105": "weather",       # Overnight NWS whiplash sigma test; title has
                               # no "weather" keyword (KXHIGH* temp ladders)
     "H-108": "btc-vol",       # 5-day ladder basis-risk control (H-106's
diff --git a/scanner/hypotheses.md b/scanner/hypotheses.md
index 900c7d9..d82793a 100644
--- a/scanner/hypotheses.md
+++ b/scanner/hypotheses.md
@@ -3110,7 +3110,7 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 
 ## H-088 — Dec CPI ladder opening mu vs Dec nowcast (Flash winner #1, 2026-11-14; trade-track, QUEUED)
 - **Proposed:** 2026-11-14 (Flash triage winner #1, 2026-11-14, ranked 1st, 23/35)
-- **Status:** QUEUED (trade-track; window opens when the December nowcast goes live, expected Dec 1, 2026; confirmation deadline Dec 1, 2026; test window Dec 1–10, 2026, verdict Dec 11, 2026; owner hypothesis job)
+- **Status:** TESTING (trade-track; window Dec 1–10, 2026, verdict Dec 11, 2026; owner hypothesis job) — CONFIRMED live Dec 1, see Result.
 - **Market(s):** KXCPI-26DEC (Dec CPI ladder); Cleveland Fed nowcast (S-006)
 - **Hypothesis:** The Nov ladder opened 0.158pp below the nowcast and never converged (H-068/H-077) — if the opening dislocation repeats on the Dec ladder, it is a standing listing-day pattern, not a one-off.
 - **Mechanism:** When a new prediction-market ladder opens, makers seed it via crude templates or stale monthly models, failing to wire real-time nowcasts to the legs until active flow forces price discovery. A new ladder opens once, and its opening quote is set by makers' priors, not by live nowcast wiring.
@@ -3121,6 +3121,7 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Catalyst:** Nov CPI print Dec 10; Dec nowcast live ~Dec 1.
 - **Source:** S-006 (Cleveland Fed nowcast) for the Dec nowcast; Kalshi prod client for the ladder.
 - **Result:** 2026-11-14 (entry read, BASELINE — results/h88_dec_cpi_opening.jsonl): CORRECTION to the pitch — the Dec ladder is ALREADY listed (market_find.py "KXCPI-26DEC": 104 matches; event KXCPI-26DEC, ends 2027-04-14; 11 markets, all 11 two-sided on an orderbook-verified fit). The pitch's assumption (ladder lists after the Nov print Dec 10) was WRONG; listing date unknown, so today's mu is a baseline, not a verified opening read. Baseline: mu 0.11%, sigma 0.22, SSE 0.0174 (poor fit — the ladder is not normal-shaped; T0.8 mid 4.5c > T0.7 mid 3.5c, a 1c non-monotone inversion inside the 1c spreads, not tradeable). Mu sits 0.025pp below the Nov nowcast (0.1351%) — the WRONG-month reference; the Dec nowcast is not live until December. Window opens when the Dec nowcast goes live; confirmation deadline Dec 1 (confirm the Dec nowcast is live in nowcast_state.json; if not live by Dec 1, move to BLOCKED with kill date Dec 8). Window Dec 1–10, verdict Dec 11.
+  2026-12-01 (day-1, OPENING READ — results/h88_dec_cpi_opening.jsonl): CONFIRMED live — Dec nowcast is live at 0.4145% (nowcast_state.json, checked 15:12Z; core 0.2379%). Fresh orderbook-verified fit (one-off driver /tmp/h88_dec1.py, same construction as the Nov 14 baseline): 11/11 legs two-sided, mu 0.04%, sigma 0.14, SSE 0.0144 (poor fit, same as baseline 0.0174). Dev vs Dec nowcast −0.3745pp — the ladder sits BELOW the nowcast, the SAME direction as the Nov opening (−0.158pp) and 2.4x larger, so the opening dislocation repeats in direction and magnitude. Caveats: (1) the Dec nowcast is a day-1-of-month vintage — the Nov 2 lesson says an early-month nowcast is unanchored and will move as December data arrives, so the gap may narrow via the BENCHMARK moving (the H-077 trap — record which side moves on each read); (2) mu fell 0.07pp from the Nov 14 baseline (0.11% → 0.04%) while the anchor changed months, so the opening read is the Dec-1 fit, not the Nov baseline. Pre-arm bar: needs the Dec 2 read same direction ≥0.03pp → thesis draft Dec 2. Verdict Dec 11.
 - **Verdict:** —
 - **Note:** Flash triage winner #1, 2026-11-14, ranked 1st (23/35) — "clean structural inefficiency with institutional precedent". Red-team flags carried as falsification pressure: the Cleveland/Kalshi nowcast divergence may be a model-risk discount (the market prices private survey aggregates / Bloomberg median, not the Cleveland Fed nowcast, which has known bias around seasonal adjustments and energy swings); opening liquidity is thin, and crossing wide opening spreads can devour the edge unless maker limit orders are placed immediately post-listing.
 
@@ -3157,7 +3158,7 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 
 ## H-090 — Payrolls Dec 4 → Dec hike leg (Flash winner #1, 2026-11-15; trade-track)
 - **Proposed:** 2026-11-15 (Flash triage winner #1, 2026-11-15, ranked 1st, 24/35)
-- **Status:** QUEUED (trade-track; window opens Dec 1, 2026; confirmation deadline Dec 1, 2026 — confirm the payrolls date + the ZQ strip is live; test window Dec 1–5, 2026, verdict Dec 6, 2026; owner hypothesis job)
+- **Status:** TESTING (trade-track; test window Dec 1–5, 2026, verdict Dec 6, 2026; owner hypothesis job) — CONFIRMED live Dec 1, see Result.
 - **Market(s):** KXFEDDECISION-26DEC-H25 / H0 (Dec hike legs); CME FedWatch / ZQ strip (S-047); payrolls consensus (S-049)
 - **Hypothesis:** CPI moved the Dec hike leg 81% of the futures move (H-070) and PPI 67% on a small move (H-082, unscored). The Nov jobs report (Dec 4, 8:30 ET) is the last employment data before the Dec 8–9 FOMC — if the leg under-reacts to payrolls the way it marginally did to CPI, the print-response is a general mechanism with a third tradeable release; if it tracks ≥80%, the CPI read was print-specific.
 - **Mechanism:** M-01 untested slot "Jobs report / other data prints → Dec leg". The payrolls print and the Fed decision are priced by different books with different makers and update speeds; the Dec meeting is 4 days after the print, so the mapping from payrolls to hike probability is live and contested.
@@ -3168,6 +3169,7 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Catalyst:** Nov payrolls Dec 4, 8:30 ET; Dec FOMC Dec 8–9.
 - **Source:** S-047 (ZQ direct read) for the FedWatch benchmark; S-049 (consensus surprises) for the payrolls surprise; Kalshi prod client for the leg.
 - **Result:** 2026-11-15 (entry baseline — results/h90_payrolls_fed.jsonl): QUEUED — window opens Dec 1. Baseline: Dec H25 87.0c (bid 86/ask 88), H0 3.5c (08:03 PT snapshot); ZQ Dec hike 88.5% (Nov 13 close, stale). S-049 payrolls consensus due ~Dec 1 (part 3 of the S-049 trial bar is the Nov CPI consensus Dec 10; the payrolls consensus is a separate pull). Confirmation deadline Dec 1 (confirm the payrolls date + the ZQ strip is live). Window Dec 1–5, verdict Dec 6.
+  2026-12-01 (CONFIRMED — QUEUED→TESTING): payrolls date verified (BLS Employment Situation, Fri Dec 4, 8:30 AM ET) and ZQ strip live (fresh Nov 30 close, Dec hike 94.3%). Dec H25 94.5c in today's snapshot (94/95). S-049 payrolls consensus LANDED later in this run: +90K (FactSet 87.5K), unemployment 4.1%, AHE +0.3% m/m (results/s49_survey_consensus.json); contingent thesis draft due by Dec 3. Print-time protocol fix must run Dec 4 (T+2m/T+120m reads). Window Dec 1–5, verdict Dec 6.
 - **Verdict:** —
 - **Note:** Flash triage winner #1, 2026-11-15, ranked 1st (24/35) — "the only high-probability, high-beta catalyst in the cohort with an existing, functional data pipeline". Red-team flags carried as falsification pressure: Kalshi's book is tightly coupled to the same liquidity providers via automated hedging/API quoting, so a coarse minute-interval "lag" may be quote withdrawal at the print second, not exploitable delay; a taker fee of ~2c on an 87c contract leaves virtually zero buffer on a 3c dislocation unless the move is massive (>10pp).
 
@@ -3206,7 +3208,7 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Test:** Daily reads Nov 17–Dec 9: the ladder's fitted mu (same orderbook-verified fit as H-068) vs the live Nov nowcast (S-015), plus the T0.0/T0.1 mids. Metric: the print vs the two anchors. Verdict bar: CONFIRM if the Dec 10 print lands within 0.05pp of the Nov nowcast (0.1351%) while the ladder's final mu sits ≥0.10pp below the print (the nowcast was right and the ladder was wrong); REJECT if the print lands within 0.05pp of the ladder's mu (the ladder was right) or the ladder converges to the nowcast (mu within 0.02pp) before the print. Sample: 1 print + ~20 daily mu reads. Free (Kalshi + S-015 nowcast).
 - **Catalyst:** Nov CPI print Dec 10, 8:30 ET.
 - **Source:** Kalshi KXCPI-26NOV ladder (prod client via CA egress); S-015 (Cleveland Fed nowcast) as the anchor. S-061 (Truflation, PROPOSED today) is the triangulation source if its trial lands.
-- **Result:** 2026-11-30 (daily note — results/h092_cpi_ladder.jsonl): mu −0.14%, sigma 0.08; T0.1 mid 2.5c (was 1.5c), T0.0 mid 5.5c; corrected fairs T0.1 6.6c / T0.0 30.5c — gap persists. Nowcast −0.001% fresh (15:13Z). Next print: Nov CPI Dec 10. Verdict Dec 12.
+- **Result:** 2026-11-30 (daily note — results/h092_cpi_ladder.jsonl): mu −0.14%, sigma 0.08; T0.1 mid 2.5c (was 1.5c), T0.0 mid 5.5c; corrected fairs T0.1 6.6c / T0.0 30.5c — gap persists. Nowcast −0.001% fresh (15:13Z). Next print: Nov CPI Dec 10. Verdict Dec 10.
   2026-11-29 (day-13 — results/h92_nov_cpi_center.jsonl): ladder mu −0.14% (unchanged), sigma 0.09; T0.1 mid 1.5c vs corrected fair 6.6c (4.7c at σ0.09); T0.0 mid 5.5c vs corrected fair 30.5c (28.5c at σ0.09). Nowcast −0.001% (fresh). The gap persists. Verdict Dec 10.
   2026-11-28 (day-12 — results/h92_nov_cpi_center.jsonl): ladder mu −0.14% (unchanged), sigma 0.09; T0.1 mid 1.5c (was 2.0), T0.0 mid 5.5c (was 7.5); nowcast −0.001% unchanged (fresh, checked 15:12Z). Corrected fairs T0.1 6.6c / T0.0 30.5c — the gap persists. Verdict Dec 10.
   2026-11-27 (day-11 — results/h92_nov_cpi_center.jsonl): ladder mu −0.14% (unchanged), sigma 0.09; T0.1 mid 2.0c (was 1.5c) vs corrected fair 6.6c (4.7c at σ0.09); T0.0 mid 7.5c (unchanged) vs corrected fair 30.5c (28.6c at σ0.09). Nowcast unchanged −0.001%. The gap persists. Verdict Dec 10.
@@ -3270,7 +3272,7 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 
 ## H-095 — Crash-day expansion fade: sell the rich tail on the daily BTC ladder (Flash winner #2, 2026-11-17; trade-track)
 - **Proposed:** 2026-11-17 (Flash triage winner #2, 2026-11-17, ranked 2nd, 19/35)
-- **Status:** TESTING (trade-track, hard window: Nov 17–30, 2026, verdict Dec 1, 2026; owner hypothesis job)
+- **Status:** TESTING (trade-track, hard window: Nov 17–30, 2026, verdict Dec 1, 2026; owner hypothesis job) — VERDICTED INCONCLUSIVE 2026-12-01, see Verdict.
 - **Market(s):** KXBTCD daily ladder deep tail legs; Deribit ATM IV (S-041)
 - **Hypothesis:** On overnight-crash days (BTC index −3% overnight), the daily ladder's sigma runs WIDE vs Deribit (the Nov 13 read: +39.3%, max tail dev +6.93c) because makers reprice the whole ladder off the overnight crash and realized vol, overshooting IV — so the tail legs are overpriced and selling them (BUY NO) at the morning read captures the overpricing as the close lands inside.
 - **Mechanism:** H-078's third regime (crash-day expansion), named in its verdict. The mirror of H-085 (which BOUGHT tails on IV-crush days and was REJECTED Nov 17, −2.0c/leg and −3.0c/leg) — the opposite side of the same repricing, on a different trigger (index crash ≥3% overnight, not IV fall ≥5pp). The S-052 tape shows takers BUY the tails into crashes, so the seller has flow paying up.
@@ -3291,7 +3293,7 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   2026-11-19 (day-3, NULL — results/h95_crash_expansion_fade.jsonl): NO trigger day — the overnight index move is -0.04% ($62,395.31 → $62,369.83), far below the ≥3% crash threshold. Crash days scored: 0 of 3. The Nov 13 crash day (+39.3% sigma dev, +6.93c tail) stands as the design's motivating observation. Window Nov 17–30, verdict Dec 1.
   2026-11-18 (day-2, NULL — results/h95_crash_expansion_fade.jsonl): NO trigger day — the overnight index move is -1.84% ($63,565.12 → $62,395.31), below the ≥3% crash threshold. Crash days scored: 0 of 3. The Nov 13 crash day (+39.3% sigma dev, +6.93c tail) stands as the design's motivating observation. Window Nov 17–30, verdict Dec 1.
   2026-11-17 (day-1, NULL — results/h95_crash_expansion_fade.jsonl): NO trigger day — the overnight index move is −1.56% ($64,570.42 → $63,565.12), below the ≥3% crash threshold. Crash days scored: 0 of 3. The Nov 13 crash day (+39.3% sigma dev, +6.93c tail) stands as the design's motivating observation. Window Nov 17–30, verdict Dec 1.
-- **Verdict:** —
+- **Verdict:** INCONCLUSIVE (2026-12-01) — 1 of 3 crash days scored (Nov 24, NO-side −50.6c); the other two crash days in the window never arrived (Nov 20 fired the trigger but no leg was ≥5c rich, NULL; Nov 30 −1.97% not a crash day). Neither bar is reachable on n=1: the fade's one scored day lost 50.6c because the index kept falling into the close and the tail leg settled YES — the falling-knife risk the red-team flagged, realized. The crash-day trigger base rate (~1 per 14 days) cannot fill a 3-day sample inside a 14-day window. Lesson in learnings.md.
 - **Note:** Flash triage winner #2, 2026-11-17, ranked 2nd (19/35) — "highly dangerous short-vol jump risk, but conceptually targets an actual behavioral market-maker overreaction rather than a quoting tick floor". Red-team flags carried as falsification pressure: shorting tails into a crash is the falling-knife mirror of H-085 (if the index keeps crashing into the close, the tail leg settles 100 and the NO side loses ~93c/contract — the position must be small and the strike far enough out that the close-lands-inside case dominates); the +39.3% expansion is ONE read and the Nov 13 tail richness (+6.93c) may be a fit residual (H-084's ATM dev was +5.54c the same week as a fit residual, not a dislocation); and a crash day that gaps DOWN at the open can leave no rich tail to sell (the ladder reprices before the morning read).
 
 ---
@@ -3355,7 +3357,7 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 
 ## H-098 — Payrolls Dec 4 → Mar H25 (Flash winner #1, 2026-11-18; conditional trade-track, QUEUED)
 - **Proposed:** 2026-11-18 (Flash triage winner #1, 2026-11-18, ranked 1st, 21/35)
-- **Status:** QUEUED (conditional trade-track; window opens Dec 1, 2026; confirmation deadline Dec 1, 2026 — confirm the payrolls date + the ZQ Mar strip is live; test window Dec 1–5, 2026, verdict Dec 6, 2026; owner hypothesis job)
+- **Status:** TESTING (conditional trade-track; test window Dec 1–5, 2026, verdict Dec 6, 2026; owner hypothesis job) — CONFIRMED live Dec 1, see Result.
 - **Market(s):** KXFEDDECISION-27MAR-H25 / H0 (Mar hike legs); CME FedWatch / ZQ strip (S-047); payrolls consensus (S-049)
 - **Hypothesis:** H-071 measured the Mar leg's print beta at CPI (0.31 — severe under-move) and PPI (unscored); H-090 covers payrolls → Dec and H-096 covers payrolls → Jan. Payrolls Dec 4 (8:30 ET) is the last employment data before the Dec 8–9 FOMC and the biggest remaining surprise distribution — if the Mar leg under-responds to payrolls the way it did to CPI, the print-response lag steepens with tenor (Dec 0.81 → Mar 0.31), a tradeable term-structure pattern; if Mar tracks ≥80%, the CPI beta was print-specific.
 - **Mechanism:** M-01 "jobs report / other data prints → Dec leg" extended to the Mar leg, plus M-10's Mar-leg slot. The payrolls print and the Mar decision are priced by different books with different makers and update speeds; the Mar leg is thin and far-dated, so nobody wires the payrolls surprise into it in the print minute.
@@ -3366,6 +3368,7 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Catalyst:** Nov payrolls Dec 4, 8:30 ET; Dec FOMC Dec 8–9.
 - **Source:** S-047 (ZQ direct read) for the Mar-bucket benchmark; S-049 (consensus surprises) for the payrolls surprise; Kalshi prod client for the leg.
 - **Result:** 2026-11-18 (entry baseline): QUEUED — window opens Dec 1. Baseline: Mar H25 63.5c (Nov 17 morning read); the ZQ Mar bucket is to be confirmed Dec 1 (the fallback file carries settlements only through FEB 27 — the S-047 direct read must supply the Mar strip). Confirmation deadline Dec 1 (confirm the payrolls date + the ZQ Mar strip is live). Window Dec 1–5, verdict Dec 6.
+  2026-12-01 (CONFIRMED — QUEUED→TESTING): payrolls Dec 4, 8:30 AM ET verified (BLS) and ZQ Mar strip live (fresh Nov 30 close: Mar hike 46.4%; E-based Mar fair 66.4%). Mar H25 51.5c (Nov 30 read). No h98 results file existed — created with this confirmation row (results/h98_payrolls_mar.jsonl). S-049 payrolls consensus still missing; contingent thesis draft due by Dec 3. Window Dec 1–5, verdict Dec 6.
 - **Verdict:** —
 - **Note:** Flash triage winner #1, 2026-11-18, ranked 1st (21/35) — "Highest information yield on curve transmission with a catalyst volatile enough to clear taker hurdles, despite severe fee drag". Red-team flags carried as falsification pressure: the 0.31 Mar beta may be the mathematically correct structural discount for macro uncertainty and future policy optionality, not an exploitable lag; the 2c spread + 2c taker fee at 63.5c needs a ≥8pp ZQ-Mar move to extract real profit; the Dec/Jan legs (H-090/H-096) cover the same print — this entry's value is the tenor term-structure, not the payrolls trade itself.
 
@@ -3490,7 +3493,7 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 
 ## H-104 — Mar H25 crash-day beta: does the back leg's crash-day collapse mean-revert (spread artifact) or persist (repricing)? (Flash winner #2, 2026-11-20; validation-track)
 - **Proposed:** 2026-11-20 (Flash triage winner #2, ranked 2nd) — "Formally resolves whether wild risk-off back-month Fed moves are exploitable term-structure anomalies or untradeable midpoint noise on wide spreads". **Flash scores:** (a) 3, (b) 4, (c) 4, (d) 3, (e) 1, (f) 1, (g) 2.
-- **Status:** TESTING (validation-track, hard window: Nov 20–Dec 4, 2026, verdict Dec 5, 2026; owner hypothesis job; does not count toward trade-track WIP cap)
+- **Status:** TESTING (validation-track, hard window: Nov 20–Dec 4, 2026, verdict Dec 5, 2026; owner hypothesis job) — VERDICTED REJECTED 2026-12-01, see Verdict.
 - **Market(s):** KXFEDDECISION-27MAR-H25 / KXFEDDECISION-26DEC-H25 (Mar vs Dec hike legs)
 - **Hypothesis:** On risk-off days the Mar H25 leg moves far more than the Dec leg — today (BTC −5.15%, no Fed news) Mar fell −11.0c while Dec fell −1.0c and Jan −3.0c. Either the back months genuinely reprice 3–11x the front on risk-off days (a term-structure repricing the H-101 drift test excludes, because it scores quiet days only), or the Mar move is spread noise on a 6c-spread leg (bid 47/ask 53 — the mid is a 6c-spread midpoint, and a single 5-lot retail panic sell or maker quote pull can shift it). Score the move on the bid and the ask separately, and score whether it mean-reverts within 2 days.
 - **Mechanism:** M-05 (Fed term structure), crash-day regime. The H-101 carve-out (quiet days only) and H-098 (payrolls print only) leave the crash-day regime untested. **Counterparty:** none (validation-track). **Why-it-survives:** adjudicates whether the back months' crash-day moves are signal or spread artifact — the question H-101 cannot answer and H-098 cannot answer. **Economics:** n/a validation-track; a confirm (spread artifact) kills any crash-day Mar fade before capital; a reject (real repricing) justifies one.
@@ -3498,6 +3501,7 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Catalyst:** the next risk-off day within 14 days (today is crash day 1).
 - **Source:** Kalshi prod client for the Mar/Dec legs; results/h104_mar_crash_beta.jsonl.
 - **Result:** 2026-11-30 (daily note — results/h104_mar_h25_crash_beta.jsonl): no print, no crash. Mar H25 51.5 (0.0c) vs ZQ Mar fair 60.2% (STALE Nov 25). Next print: payrolls Dec 4. Verdict Dec 5.
+  2026-12-01 (VERDICT — REJECTED): crash days 2 of 3, both REJECT direction; REJECT bar arithmetically locked (see Verdict).
   2026-11-29 (day-9 — results/h104_mar_crash_beta.jsonl): not a crash day (+0.94%). Dec 93.5, Mar 51.5, both tight. Crash days scored 2 of 3, both REJECT direction. Verdict Dec 5.
   2026-11-28 (day-8, NULL — results/h104_mar_crash_beta.jsonl): not a crash day. Dec 93.5, Mar 51.5, both spreads 1c. Crash days stay 2 of 3. Verdict Dec 5.
   2026-11-27 (day-7, NULL — results/h104_mar_crash_beta.jsonl): not a crash day (BTC −0.57%). Dec 93.5, Mar 52.5, both 1c spreads. Crash days stay 2 of 3, both REJECT direction. Verdict Dec 5.
@@ -3506,7 +3510,7 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   2026-11-24 (day-5, CRASH DAY 2 of 3 — results/h104_mar_crash_beta.jsonl): BTC −4.25% overnight, no Fed news. Mar 52.0c (bid 50/ask 54, 4c spread) vs Dec 92.5c (92/93): Mar +2.5c while Dec −1.0c — the back leg moved OPPOSITE to the front on a risk-off day; the day-1 collapse pattern (Mar −11.0c vs Dec −1.0c) did NOT repeat. Reversion window for day 2 closes Nov 26. Crash days 2 of 3. Verdict Dec 5.
   2026-11-23 (day-4 — results/h104_mar_beta.jsonl): NULL, no crash day. Reversion window for crash day 1 closed Nov 22 at 0% reverted (REJECT direction); today's Mar +2.5c is drift, not a scored reversion. Crash days scored: 1 of 3. Verdict Dec 5.
   2026-11-20 (day-1, CRASH DAY 1 of 3 — results/h104_mar_crash_beta.jsonl): BTC −5.15% overnight, no Fed news. Mar H25 fell −11.0c (61.0 → 50.0) vs Dec −1.0c (91.5 → 90.5) and Jan −3.0c (61.5 → 58.5) — the back leg moved 11x the front on a risk-off day. Mar spread 6c (bid 47/ask 53), Dec spread 1c (bid 90/ask 91). CAVEAT: the Nov 19 Mar bid/ask was NOT captured (the h71 panel stores mids only), so crash day 1 scores on the mid move; the bid/ask split scores from the Nov 20 baseline (Mar bid 47/ask 53) forward. Reversion check: the Nov 21–22 reads decide whether the −11.0c persists or mean-reverts. Crash days scored: 1 of 3. Window Nov 20–Dec 4, verdict Dec 5.
-- **Verdict:** —
+- **Verdict:** REJECTED (2026-12-01) — 2 of 3 crash days, both REJECT direction: day-1 (Nov 20) Mar −11.0c persisted 0% reverted after 2 days (grew to −14.0c); day-2 (Nov 24) +2.5c move grew to +3.0c, no mean-reversion. The REJECT bar (persists ≥50% on ≥2 of 3) is arithmetically locked — a third crash day cannot undo it. The Mar collapse is a real repricing, not a spread artifact. Verdict given 4 days early per the H-093 precedent. Lesson in learnings.md.
 - **Note:** Flash red-team flags carried as falsification pressure: on a violent crash day Fed-fund market makers simply widen quotes on wide back-month markets — an 11c move on a 6c spread is likely a single retail panic sell or maker quote pull, not an institutional macro repricing; SOFR/ZQ barely moved, and the Mar leg has zero structural volume to support a trade. Even if the test confirms a real repricing, crossing a 6c spread eliminates any exploitable alpha — the test's value is diagnostic (sanitizing the back-month data), not a trade.
 
 ---
@@ -3523,6 +3527,7 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Catalyst:** late-November to mid-December autumn-winter jet-stream transition (Nov 21–Dec 17), when baroclinic cold fronts sweep the tracked cities every 3–5 days.
 - **Source:** S-064 (NWS forecasts) for F_NWS; Kalshi prod client for the KXHIGH* ladders; results/h105_whiplash_sigma.jsonl.
 - **Result:** 2026-11-30 (day-26 — results/h105_whiplash_sigma.jsonl): 0 qualifying (NWS ΔF NYC +1, CHI +2, LAX +1, MIA +1; mus NYC 59.09, CHI 42.44, LAX 68.78, MIA 84.67). Panel 33 of 80 city-days. Verdict Dec 18.
+  2026-12-01 (day-27, morning cron — results/h105_whiplash_sigma.jsonl): FIRST qualifying day — NYC ΔF +4°F (46→50), modal B48.5 YES bid 64 / NO ask 36 (spread 2c, gate met). CHI ΔF +2, LAX +1, MIA +1 — none qualifying. Qualifying 1 of 20; city-days 37 of 80. Settlement scores tonight. Verdict Dec 18.
   2026-11-29 (morning read — results/h105_whiplash_sigma.jsonl): 0 qualifying (NYC ΔF −1, CHI 0, LAX 0, MIA −1; 0/20 qualifying, 29/80 city-days). Modal brackets: NYC B55.5 (YES 55/45), CHI B48.5 (46/54, mu null), LAX B72.5 (56/44), MIA B79.5 (56/44).
   2026-11-27 (h105 morning cron — results/h105_whiplash_sigma.jsonl): 0 qualifying days (max |ΔF| = 2°F); 4 city-days scored (22 of 80). NYC ΔF −1 (58 vs 57), modal B57.5 YES 96 / NO ask 4; CHI ΔF +2 (47 vs 45), modal B45.5 45/55, mu 46.47; LAX ΔF +1 (82 vs 81), modal B83.5 40/60, mu 82.47; MIA ΔF −1 (73 vs 74), modal B74.5 66/34, mu 74.61. Qualifying stays 1 of 20. Verdict Dec 18.
   2026-11-26 (h105 morning cron — results/h105_whiplash_sigma.jsonl): 0 qualifying days (max |ΔF| = 1°F); NYC ΔF +1 (58 vs 57) but errored 'mode censored in tail (tail mid 87.5c ≥ modal 7.5c)'; CHI ΔF 0, modal B44.5 58/42, mu 45.27; LAX ΔF +1, modal B80.5 50/50, mu 81.03; MIA ΔF 0, modal B78.5 57/43, mu 78.95. 3 city-days scored (18 of 80); qualifying stays 1 of 20. Verdict Dec 18.
@@ -3729,7 +3734,7 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 
 ## H-115 — 5-day BTC level, full 5-read panel on the next ladder (Flash winner #1, 2026-11-24; trade-track, QUEUED)
 - **Proposed:** 2026-11-24 (Flash triage winner #1, 2026-11-24, ranked 1st, 22/35) — "High falsifiability, completes a concrete queued learning from H-087, and targets a defined mispricing where execution friction leaves a thin but positive net margin."
-- **Status:** TESTING (trade-track, hard window: Nov 28–Dec 4, 2026, verdict Dec 5, 2026; owner hypothesis job; panel ladder is KXBTCD-26DEC0417 — the expected Dec-2 ladder never listed)
+- **Status:** TESTING (trade-track, hard window: Nov 28–Dec 4, 2026, verdict Dec 5, 2026; owner hypothesis job) — VERDICTED REJECTED 2026-12-01, see Verdict.
 - **Market(s):** KXBTCD-26DEC0417 5-day ladder (listed Nov 28, closes Dec 4; the expected KXBTCD-26DEC0217 never listed); Deribit BTC options (S-041)
 - **Hypothesis:** The 5-day ladder's horizon-corrected sigma dev is a real level gap, not a listing artifact — a full 5-read panel starting at listing (H-087's INCONCLUSIVE panel had only 3 reads because the ladder listed late) decides whether the corrected dev tracks (±10%) or gaps (≥20%).
 - **Mechanism:** M-04/M-09 (5-day horizon-corrected level). H-087's corrected test tracked at +7.3%/+6.1%/+10.8% on 3 reads; the learnings explicitly call for a successor with a full 5-read panel starting at listing, separating crash days from clean days the way H-089 does for the daily ladder.
@@ -3741,13 +3746,14 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Source:** S-041 (Deribit) for the ATM IV; Kalshi prod client for the ladder.
 - **Pre-arm bar (SPR-004):** 2+ reads with |dev| ≥20% and ≥1 tail leg ≥5c → same-day thesis draft + bayes_arm + red-team.
 - **Result:** 2026-11-30 (daily note — results/h115_5day_level.jsonl): 5-day ladder KXBTCD-26DEC0417 (closes Dec 4) — sigma $3,475 (late read), dev +2.7% vs Deribit. Panel reads continue; verdict Dec 5.
+  2026-12-01 (VERDICT — REJECTED): 3 reads all inside ±10% (−2.9%, −5.2%, +2.7%); REJECT bar met, CONFIRM unreachable (see Verdict).
   2026-11-29 (day-2 — results/h115_5day_level.jsonl): sigma $3,650 (was $4,050), horizon-corrected dev −5.2% (inside ±10%); max tail dev +4.70c at T57499.99 — pre-arm bar unmet again. Verdict Dec 5.
   2026-11-28 (day-1 panel on the Dec-4 ladder — results/h115_5day_level.jsonl): BLOCKED→TESTING — KXBTCD-26DEC0217 never listed, but KXBTCD-26DEC0417 IS listed (51 index matches, 50 markets) and is the next 5-day ladder the Test names; panel window shifts to Nov 28–Dec 4 (5 scored reads Nov 28–Dec 2 + close Dec 4), verdict Dec 5. Day-1: sigma $4,050, dev −2.9%, max tail dev +2.24c — pre-arm bar unmet.
   2026-11-27 (day-1 listing check — results/h115_5day_level.jsonl): KXBTCD-26DEC0217 NOT listed (market_find.py NOT FOUND on fresh index 194,132 mkts; direct prod probe 0 open markets for KXBTCD-26DEC0217 and KXETHD-26DEC0217). Current ladder KXBTCD-26NOV2717 closes today 17:00 ET. Confirmation deadline Nov 27 PASSED → BLOCKED, kill Nov 30. Verdict Dec 3 if the ladder lists in time.
   2026-11-26 (listing check — market_find.py on the fresh index, data 2026-11-26T15:56:53Z): KXBTCD-26DEC0217 NOT FOUND (the Dec 2-close 5-day ladder is not listed yet; expected to list ~Nov 27). Confirmation deadline Nov 27: if not listed by then, the entry goes BLOCKED with kill date Nov 30. Verdict Dec 3.
   2026-11-25 (day-1, listing check — results/h115_5day_level.jsonl): KXBTCD-26DEC0217 NOT FOUND in the fresh index (2026-11-25T15:56:58Z, 186,410 Kalshi mkts, 1.3h old) — still QUEUED. Confirmation deadline Nov 27.
   2026-11-24 (day-0, listing check — results/h115_5day_level.jsonl): the next 5-day ladder is NOT yet listed — market_find.py "KXBTCD-26DEC0217" NOT FOUND in the fresh index (1.6h old, 173,387 Kalshi mkts). The current ladder (KXBTCD-26NOV2717) closes Nov 27. Confirmation deadline Nov 27.
-- **Verdict:** —
+- **Verdict:** REJECTED (2026-12-01) — 3 reads, all |sigma dev| ≤10% (−2.9%, −5.2%, +2.7%, horizon-corrected on the KXBTCD-26DEC0417 ladder). The REJECT bar (≤10% on ≥3 of 5) is met and CONFIRM (≥20% on ≥3 of 5) is unreachable with only 2 reads left. The 5-day ladder tracks Deribit through its life — no level gap to trade. Verdict given 4 days early per the H-093 precedent. Lesson in learnings.md.
 
 ---
 
@@ -3831,6 +3837,7 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Catalyst:** recurring H-117 cold-trigger days (2 on day-1, Nov 25).
 - **Source:** IEM ASOS METARs + NWS hourly grid (api.weather.gov, keyless) + Kalshi prod client; results/h119_modal_fade.jsonl.
 - **Result:** 2026-11-30 (day-2 — results/h119_modal_fade.jsonl): 09:00 PT T+10m read — CHI cold trigger fired, modal B40.5 NOT LISTED; nearest rung B39.5 YES bid 2c (the H-125 leg). Warm-side T+10m build due Dec 1. Verdict Dec 16.
+  2026-12-01 (BLOCKED — warm-side T+10m build UNLANDED on its Dec 1 deadline): h119_morning_read.py is cold-only (mtime Nov 27, zero "warm" matches) — the warm-side T+10m read was never built, so H-119/H-129/H-131 have no warm-side trigger scoring. Owner: hypothesis job; fix-or-kill deadline Dec 2 (build the warm arm or kill the warm-side scoring and re-scope H-119/H-129/H-131 to cold-only).
   2026-11-29 (09:00 PT T+10m read — results/h119_modal_fade.jsonl): no cold triggers (NYC r −1.0, CHI r +2.0 warm, MIA r −1.0). CHI's +2.0 is a warm boundary trigger — outside this script's cold-only scope (H-129's domain). Verdict Dec 16.
   2026-11-28 (first scored trigger day — results/h119_modal_fade.jsonl): CHI + MIA cold triggers, modals unlisted, nearest-rung context as in H-117. Verdict Dec 16.
   2026-11-27 (BUILD DONE — results/h119_modal_fade.jsonl): scanner/h119_morning_read.py written (~200 lines, shared IEM/NWS helpers) and run once, 16.5 min late vs the 09:00 PT target. CHI cold trigger fired (R −4.0°F) but modal B44.5 NOT LISTED (2F-spaced rungs: B43.5/45.5/47.5/49.5) — nearest rung B43.5 quoted 7/8 for context; NYC warm (not cold), MIA no trigger, so no other reads. DESIGN GAP: the entry's "modal bracket" (bracket containing the NWS 16:00Z temp) is frequently not a listed rung on 2F-spaced ladders — the script records listed:false + nearest-rung context instead of failing; the trade shape may need the nearest listed rung. Also fixed: KMIA hourly minute in the station table (51 → 53); correction rows appended for the day-2 H-121 MIA null and verified H-117/H-113 MIA values. CODE REVIEW (same day, Hydrogen): the staged review was MINOR (one retry/backoff fix, applied), but the second half of the file had been truncated from the review — a targeted review of lines 165+ found a BLOCKER: yes_bid_no_ask computed no_ask_c as 1 − best NO bid (= the YES ask), so the row's no_ask_c 8.0 was wrong; true NO ask = 100 − YES bid = 93.0c. Fixed same day (NO ask = 100 − YES bid, returns no_bid_c, crossed-book check, pacing sleep, 429 handler), unit-tested 5/5, re-reviewed CLEAN; a correction row is appended to h119_modal_fade.jsonl. The ledger's "B43.5 quoted 7/8" citations were already correct as YES bid/ask. Entry now TESTING (build done). Verdict Dec 16.
@@ -4002,7 +4009,7 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 
 ## H-128 — BTC daily ladder pure-vega IV-rise: delta-neutral ±1σ wing pair on clean no-move windows (Neon proposal 2, 2026-11-27, REVISED; trade-track)
 - **Proposed:** 2026-11-27 (gemini-4-neon, role-swap experiment, started 2026-11-17; Neon proposal 2 — arrived TRUNCATED mid-executability, finishReason MAX_TOKENS with 27,981 thinking tokens; completed on one REVISE round)
-- **Status:** TESTING (trade-track, hard window: Nov 27–Dec 15, 2026, verdict Dec 15, 2026; owner hypothesis job; Stage-1 backfill gate due Dec 1; Stage-2 live entries gated on the vega-book-pull build by Dec 2)
+- **Status:** TESTING (trade-track, hard window: Nov 27–Dec 15, 2026, verdict Dec 15, 2026; owner hypothesis job; Stage-1 backfill gate due Dec 1) — VERDICTED REJECTED 2026-12-01, see Verdict.
 - **Market(s):** KXBTCD daily ladder; Deribit BTC 1D–2D options (S-041)
 - **Hypothesis:** On clean no-move windows (|Δspot| < 0.5%) with a +5 vol pt jump in 1D Deribit IV, the Kalshi daily ladder's ±1σ wings under-react (pure vega): a symmetric +1σ YES + −1σ NO binary strangle, held to expiry, captures the IV-driven fair-value rise (delta-neutral, gamma-positive).
 - **Mechanism:** M-09 pure vega, delta-neutral strangle. Distinct from H-110 (|Δspot| < 2.5%, single-leg R_rise): this restricts to |Δspot| < 0.5% (≤0.24σ) and trades the symmetric pair, cancelling first-order delta. Guards: (1) smile- and horizon-matched benchmark (Deribit 1D–2D strike-matched IV / tight call-put digital spreads); (2) vega pass-through ratio β_IV = Δσ_Kalshi,±1σ / Δσ_Deribit,1D on clean windows (excluding Sun→Mon rolls); (3) strict post-shock level gate: trade only if combined post-shock Kalshi asks sit ≥5.0c below Deribit smile-adjusted combined fair.
@@ -4014,10 +4021,11 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Source:** H-110 archive (results/h110_iv_rise_lag.jsonl) + S-041 (Deribit); the vega-book-pull build (scripts/kxbtcd_vega_book_pull.py — does not exist yet; owner hypothesis job, build by Dec 2) for Stage-2 live entries; results/h128_pure_vega.jsonl.
 - **Pre-arm bar (SPR-004):** as in Test (Stage-1 backfill gate, due Dec 1).
 - **Result:** 2026-11-30 (day-7 — results/h128_pure_vega.jsonl): Nov 29→30 transition spot −1.97% fails the <0.5% gate; pre-arm N≥4 still 0. Stage-1 gate due Dec 1 — with N=0 no stratum arms for Stage 2. Verdict Dec 15.
+  2026-12-01 (VERDICT — REJECTED): Stage-1 gate FAILED — 0 qualifying windows in 17 transitions (see Verdict). Vega-book-pull build cancelled.
   2026-11-29 (day-3 — results/h128_pure_vega.jsonl): backfill exhausted — 17 computable transitions Nov 11–28, ZERO qualifying. Today's transition (Nov 28→29): spot +0.94% (fails the <0.5% gate), IV +9.41pp (passes, but expiry-rolled). Pre-arm bar N≥4 still at 0. Stage-1 gate due Dec 1. Verdict Dec 15.
   2026-11-28 (day-2, backfill extension COMPLETE — results/h128_pure_vega.jsonl): archive extended to Nov 11 (h72/h84/h86); Nov 6–10 unrecoverable from lab files (h72 rows lack the index). 17 computable transitions Nov 11–28: ZERO qualifying (|Δspot| <0.5% AND ΔIV ≥+5.0pp). Closest: Nov 11→12 (spot −3.28%, IV +7.24pp) and Nov 14→15 (spot −1.27%, IV +4.96pp, 0.04pp short). Pre-arm bar N≥4 still at 0, gate due Dec 1.
   2026-11-27 (day-1, first read — scoping): entered today (Neon proposal 2, PASS after one REVISE round — the original arrived TRUNCATED mid-executability, finishReason MAX_TOKENS with 27,981 thinking tokens; the revision completed the executability section, entry timing, and all four missing elements; the truncation is recorded in gemini_logs/2026-11-27_gemini-proposals.md). Day-1 scoping of the Stage-1 backfill: ZERO qualifying windows (|Δspot| < 0.5% AND ΔIV ≥ +5.0pp) in the Nov 14–27 archive (14 days) — closest: Nov 19 (spot −0.04%, IV +3.10pp — 1.9pp short) and Nov 27 (spot −0.57%, IV +2.31pp). The pre-arm bar needs N ≥ 4 historical windows, so the backfill must extend the IV history beyond Nov 14 before Dec 1 or the bar fails. Stage-1 backfill due Dec 1. Verdict Dec 15.
-- **Verdict:** —
+- **Verdict:** REJECTED (2026-12-01) — Stage-1 backfill gate FAILED on its Dec 1 deadline: 0 qualifying windows (|Δspot| <0.5% AND ΔIV_1D ≥+5.0pp) in 17 computable transitions Nov 11–28; backfill exhausted (Nov 6–10 unrecoverable — h72 rows lack the Deribit index); Nov 29→30 spot −1.97% also fails the gate. Pre-arm bar needs N≥4, so no stratum arms for Stage 2 and no live strangle can fire Dec 2–15; the verdict bar (REJECT if <3 executable live triggers by Dec 15) is structurally unreachable. The joint clean-no-move + big-IV-jump condition is too rare to test in-window; $0 risked. The vega-book-pull build (due Dec 2) is CANCELLED — no live entries to serve. (H-127 precedent.) Lesson in learnings.md.
 - **Note:** Worker red-team scores (on the revised proposal): (a)4 (b)4 (c)4 (d)3 (e)3 (f)2 (g)3 — PASS (hard gates: falsifiability 4, novelty 4, viability 3, no fatal flaw). Red-team flags carried as falsification pressure: the joint condition (|Δspot| < 0.5% AND ΔIV ≥ +5pp) is RARE — 0 of 14 days in the archive — so the N ≥ 5 live-trigger sample may not materialize by Dec 15 and the entry may close INCONCLUSIVE on sample, not on mechanism; the probationary-cap dollars are thin (+$0.19/trigger); and the vega-book-pull script does not exist yet — Stage-2 live entries are gated on that build (owner hypothesis job, by Dec 2), and the entry must not trade on BS-anchored illustration quotes.
 
 ---
@@ -4036,6 +4044,7 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Source:** H-119 build (h119_morning_read.py) for the trigger + quote; results/h129_warm_above_bracket.jsonl.
 - **Pre-arm bar (SPR-004):** 2 warm-trigger days with the above-bracket YES marking out ≥+5c by T+3h → same-day thesis draft + bayes_arm + red-team.
 - **Result:** 2026-11-30 (day-2 — results/h129_warm_trigger_yes.jsonl): NYC warm +3.0°F, above-bracket B60.5 NOT LISTED (404). Warm-side brackets unlisted 2 of 2 days. Verdict Dec 16.
+  2026-12-01 (BLOCKED — depends on the H-119 warm-side T+10m build, unlanded on its Dec 1 deadline; see H-119): no warm-side trigger scoring until the build lands; fix-or-kill deadline Dec 2.
   2026-11-29 (day-1, first warm triggers — results/h129_warm_above_bracket.jsonl): 2 warm triggers — CHI +2.0°F (boundary) and LAX +2.4°F. Both above-brackets LISTED but UNQUOTABLE at the late (~T+70m) read (null books) — no quote, no HIT scoring. BUILD GAP: h119_morning_read.py is cold-only; the warm-side T+10m read is not wired (fix task, owner hypothesis job, due Dec 1). Pre-arm bar 0 of 2. Verdict Dec 16.
   2026-11-28 (day-0, first read — results/h119_modal_fade.jsonl): entered today (Hydrogen winner #1). No warm triggers: NYC r −1.0°F, CHI r −4.0°F (cold), MIA r −3.0°F (cold), LAX r −7.0°F (cold, validation-only). First scored read awaits the next warm-trigger day. Verdict Dec 16.
 - **Verdict:** —
@@ -4134,3 +4143,57 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Result:** 2026-11-30 (day-1, first read — results/s82_fixed_expiry_iv.jsonl): Nov 28→29 transition on the fixed expiry — 11DEC26 IV 53.73% → 53.69% (−0.04pp), NO IV rise; a NO-SHOCK transition, same conclusion as H-097's Nov 29 row but now on the correct construction. Nov 29→30: 11DEC26 IV 53.69% → 53.03% (−0.66pp, pulled 10:45 PT, index $58,812.53) — no IV rise either; 5-day sigma $3,650 → $3,475. Fixed-expiry transitions scored: 0 of 2 with an IV rise. Verdict Dec 11.
 - **Verdict:** —
 - **Note:** Muse self-triage winner #2, 2026-11-30. The Nov 27 transition's fixed-expiry IVs are unrecoverable (no 11DEC26 IV stored for Nov 26/27) — the entry scores forward transitions only, and the fixed-expiry IV must be stored on every clean session the day it happens (learnings 2026-11-30).
+
+---
+
+## H-135 — Dec CPI center-leg fade: buy KXCPI-26DEC-T0.2 YES against the day-1 nowcast (Hydrogen triage winner #1, 2026-12-01; trade-track)
+- **Proposed:** 2026-12-01 (Hydrogen triage winner #1, 2026-12-01 — scored (a) 2, (b) 4, (c) 2, (d) 3, (e) 3, (f) 4, (g) 5; full transcript gemini_logs/2026-12-01_brainstorm-triage.md)
+- **Status:** TESTING (trade-track, hard window: Dec 1–10, 2026, verdict Dec 11, 2026; owner hypothesis job)
+- **Market(s):** KXCPI-26DEC-T0.2 (buy YES at 14c ask, 13/14, 1c spread, live prod read Dec 1 ~09:15 PT)
+- **Hypothesis:** The Dec headline ladder is wrong and the Dec nowcast is right: the ladder's fitted mu (0.04%) sits 0.3745pp below the Dec nowcast (0.4145%), so P(Dec CPI ≥0.2%) is ~94% on the nowcast (mu 0.4145, sigma 0.14) while the T0.2 leg trades at 13.5c mid.
+- **Mechanism:** M-06 (CPI mu anchoring). The Dec core ladder is fair (mu ~0.24% vs core nowcast 0.2379%: KXCPICORE-26DEC-T0.2 55/56), so the discount is headline-specific — the market prices zero energy/food contribution.
+- **Counterparty:** ladder makers anchoring on the Nov print (−0.001%) rather than the Dec nowcast. **Why-it-survives:** the nowcast updates daily while the ladder's mu is sticky (the Nov ladder's mu hasn't moved in 6 days); the Dec 2 read is the first test of whether the gap persists past day-1.
+- **Economics:** buy T0.2 YES at 14c ask; nowcast-implied fair ~94c → net edge ~+79c/contract after ~1c taker fee; probationary cap $2.50 max loss → ~17 contracts, ~$13.50 expected if the nowcast is right. (Caveat: the +79c is mostly the day-1 nowcast's unanchored vintage — Hydrogen's red-team; the edge is real only if the nowcast does not drift down toward the ladder.)
+- **Trade shape:** BUY YES KXCPI-26DEC-T0.2 at 14c ask (live quote Dec 1); size at probationary cap (max loss $2.50); route: live_trade.py prod, marketable-only. Pre-arm bar: H-088's Dec 2 read in the same direction ≥0.03pp — this entry rides H-088's read; if H-088's Dec 2 read fails, this entry dies with it. No thesis draft before the Dec 2 read.
+- **Test:** daily reads Dec 1–10: the ladder's fitted mu (same orderbook-verified fit as H-088) vs the live Dec nowcast, plus the T0.2 mid. Verdict bar: CONFIRM if the Dec 10 print lands within 0.05pp of the Dec nowcast while the ladder's final mu sits ≥0.10pp below the print; REJECT if the print lands within 0.05pp of the ladder's mu or the ladder converges to the nowcast before the print. Sample: 1 print + ~9 daily mu reads.
+- **Catalyst:** Dec 10 Nov CPI print (BLS, 8:30 AM ET).
+- **Source:** S-015 (Cleveland Fed nowcast); H-088 (the Dec ladder fit — this entry consumes its daily read).
+- **Result:** 2026-12-01 (day-1, first read — results/h88_dec_cpi_opening.jsonl + live prod read): Dec ladder mu 0.04%, sigma 0.14; nowcast 0.4145% (core 0.2379%) → dev −0.3745pp. T0.2 13/14 (mid 13.5c, spread 1c); T0.0 55/61 (mid 58.0, spread 6c); T0.4 = T0.5 = 5.5c mid (flat upper tail). The nowcast is a day-1-of-month vintage (unanchored — the Nov 2 lesson: the gap may narrow via the benchmark moving, not the ladder). Pre-arm bar: Dec 2 read same direction ≥0.03pp. Verdict Dec 11.
+- **Verdict:** —
+- **Note:** Hydrogen triage winner #1, 2026-12-01. Duplication risk recorded honestly: this is H-092's design on the Dec ladder, entered before H-092 adjudicates (Dec 10) — justified only by the 2.4x larger gap and the core-ladder fairness check (H-092 had no core cross-check). If H-092 REJECTS on Dec 10 (the ladder was right), this entry's mechanism dies with it.
+
+---
+
+## H-136 — Global-venue Fed market as the leading indicator for the decision-day lag (Hydrogen triage winner #2, 2026-12-01; validation-track, adjudicates H-123/H-133)
+- **Proposed:** 2026-12-01 (Hydrogen triage winner #2, 2026-12-01 — scored (a) 3, (b) 4, (c) 4, (d) 4, (e) 1, (f) 1, (g) 1; DEAD as a trade, KEPT strictly as a pre-Dec 9 validation gate for H-123/H-133; full transcript gemini_logs/2026-12-01_brainstorm-triage.md)
+- **Status:** TESTING (validation-track, hard window: Dec 4–9, 2026, verdict Dec 10, 2026; owner hypothesis job; adjudicates H-123/H-133; does not count toward trade-track WIP cap)
+- **Market(s):** polymarket.com (global) Fed rate market vs the ZQ strip (S-047) vs Kalshi KXFEDDECISION legs
+- **Hypothesis:** The polymarket.com Fed market moves first on decision days and the ZQ strip lags it by minutes, so H-123's "Jan-leg lag" is a benchmark artifact rather than a Kalshi lag — if the global book leads ZQ, the H-123/H-133 trade is not real.
+- **Mechanism:** M-05 (Fed term-structure) + cross-venue. The global book is a separate venue with its own flow and no reason to wait for ZQ; the ZQ strip is a computed benchmark that reprices on futures prints. (Hydrogen's counter-argument recorded: CME Fed Funds futures are the actual price-discovery venue, and the apparent lag may be an artifact of the Yahoo-fallback ZQ strip's sampling — the test adjudicates exactly this.)
+- **Counterparty:** n/a (validation-track — adjudicates H-123/H-133). **Why-it-survives:** n/a.
+- **Economics:** n/a — validation only, no trade, no fee; it protects book capital from arming H-123/H-133 on a measurement error. Cost is one S-084 trial construction (free public API) and three timed reads.
+- **Trade shape:** n/a (validation-track).
+- **Test:** timed reads at Dec 4 payrolls (dry run), Dec 9 FOMC decision, and one more scored event: record when the global book moves ≥2c vs when the ZQ strip moves. Verdict bar: CONFIRM (leading indicator real) if the global book moves ≥2c before the ZQ strip on ≥2 of 3 scored events; REJECT if it never leads. Sample: 3 events.
+- **Catalyst:** Dec 9 FOMC decision (Dec 4 payrolls as dry run).
+- **Source:** S-084 (polymarket.com global Fed strip — TRIAL, day-1 due Dec 4); S-047 (ZQ strip).
+- **Result:** 2026-12-01 (day-1, first read — discovery attempt): the Gamma API search endpoint does not filter — /events?search= and /markets?search= return popular markets regardless of query, and three direct slug guesses (fed-rate-cut-in-december, fed-rate-decision-in-december, federal-reserve-interest-rate-decision) returned 0 events. The S-084 trial day-1 (Dec 4) must resolve the market via the Polymarket website search or the CLOB API's condition-ID lookup. No price yet; the construction is unresolved, not failed.
+- **Verdict:** —
+- **Note:** Hydrogen triage winner #2, 2026-12-01 — ranked #2 as a validation gate, not a trade. If S-084's trial day-1 (Dec 4) cannot resolve the market, this entry goes BLOCKED with a fix-or-kill deadline of Dec 5 — it must adjudicate before the Dec 9 decision or it is worthless.
+
+---
+
+## H-137 — Weekend KXBTCD 8-hour shoulder strangle: buy the inside legs at 9:00 AM ET on Sat/Sun (Neon proposal #1, 2026-12-01, REVISED once; trade-track)
+- **Proposed:** 2026-12-01 (Proposed by: gemini-4-neon (role-swap experiment, started 2026-11-17); original proposal truncated-safe, red-teamed by Muse: (a) 3, (b) 4, (c) 3, (d) 3, (e) 2 FAIL, (f) 2, (g) 2 FAIL → REVISE with a 4-item repair list; revision re-scored (a) 3, (b) 4, (c) 3, (d) 3, (e) 3, (f) 2, (g) 3 → PASS; full transcript gemini_logs/2026-12-01_gemini-proposals.md)
+- **Status:** TESTING (trade-track, hard window: Dec 5, 2026–Feb 7, 2027, verdict Feb 8, 2027; owner hypothesis job; pre-arm audit Dec 5–6 gates all live sessions)
+- **Market(s):** KXBTCD daily ladder, 5:00 PM ET close; legs: buy NO on the strike K_U closest to +1.25% above 9:00 AM ET BTC spot, buy YES on the strike K_L closest to −1.25% below spot (taker at the audited asks)
+- **Hypothesis:** On Sat/Sun mornings the daily KXBTCD ladder's OTM shoulder asks imply materially higher 8-hour vol than Deribit prices for the same horizon (fixed-expiry, matched to the 5:00 PM ET close) — the weekend variance clock compresses realized vol while the ladder's shoulders stay priced on weekday vol, so buying both inside legs (NO up + YES down) at 9:00 AM ET and holding to settlement captures the weekend vol premium.
+- **Mechanism:** M-03 (BTC vol, other expiries/strikes slot). H-078 showed directionally supportive weekend compression magnitude (weekend 37.6% vs weekday 10.42% mean |dev|) but verdicts INCONCLUSIVE (0.42pp band miss) — the magnitude supports, the verdict does not confirm. Unlike the REJECTED 5-day weekend split (H-093/H-099), this isolates a single 8-hour intraday weekend session and benchmarks against the fixed-expiry Deribit IV (S-082 construction), eliminating the H-106 horizon basis risk.
+- **Counterparty:** Retail weekend directional buyers purchasing cheap OTM tail-lottery YES (upper) and NO (lower) tickets, plus thin weekend market makers shading shoulder quotes conservatively to protect against spot-gap inventory risk without hedging dynamically against Deribit. **Why-it-survives:** low weekend Kalshi notional (~$100–$1k top-of-book depth) makes automated cross-venue Kalshi–Deribit vol arbitrage uneconomical for institutional desks, while weekend retail flow remains price-insensitive on cheap OTM tails.
+- **Economics:** Entry is conditional on the pre-arm audited books (Dec 5–6 live 9:00 AM ET books, or archived Oct–Nov weekend 9:00 AM ET books): live asks P_U (NO on K_U) and P_L (YES on K_L) must satisfy sigma_K − sigma_D,fixed ≥ +8 annualized vol pts and net edge >0c/pair. Fee per leg = ceil(0.07*C*P*(1−P)) cents (P decimal) — for C≤4 that is 1c/leg. Inside range (K_L < S_T < K_U) pays $2.00; outside pays $1.00. Gross max loss/pair = P_U + P_L − $1.00. Dynamic sizing (probationary cap ≤$2.50): C = min(4, floor(($2.50 − $0.02)/(P_U + P_L − $1.00))), requiring C≥1. Illustrative sensitivity only (not observed): at P_U = P_L = 0.78, C = 4 → total max loss $2.26 ≤ $2.50, +6.8c/pair net edge.
+- **Trade shape:** At 9:00–9:05 AM ET each Sat/Sun, buy NO (C contracts, taker at ask P_U) on K_U (+1.25% above 9:00 AM ET spot) and buy YES (C contracts, taker at ask P_L) on K_L (−1.25% below spot); hold bot
```


## Review

CLEAN

VERDICT: CLEAN

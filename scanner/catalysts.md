# Catalyst feed — upcoming events hypotheses anchor to

4-week window. Sports auto-pull via `catalysts.py` (Odds API /events, free).
Curated entries (econ, awards, ...) refreshed by the daily hypothesis cron
via web search. Hypotheses in hypotheses.md must name a catalyst from here
(or add one with a verified date).

## Sports (auto)

`catalysts.py` ran Nov 9 (sports section below from the Nov 9 pull; /events is free). CORRECTION: the Nov 7 note's "TB@CHI Mon Nov 9 17:20 PT" is WRONG — TB@CHI is not in the live /events feed at all; tonight's game is BUF@MIN Mon Nov 9 17:15 PT (2026-11-10T01:15Z). The Nov 7 note also put BUF@MIN on Tue Nov 10 — also wrong, it is Monday night. H-056's final read (Nov 9) snapshots BUF@MIN, not TB@CHI. Note: catalysts.py only PRINTS the sports section — the operator pastes it into this file (it does not write catalysts.md itself). The urllib-vs-curl discrepancy persists (Odds API /odds 400s via urllib, 200 via curl) — drivers must use curl. catalysts.py itself flaked once today (RemoteDisconnected on /sports) and succeeded on retry via curl.

- NFL: MNF BUF@MIN Mon Nov 9 17:15 PT. TNF WAS@NYG Thu Nov 12 17:15 PT; Sun Nov 15 slate (NE@DET 06:30 PT; KC@ATL, BUF@NYJ, CAR@NO, HOU@CLE, MIN@GB, MIA@IND, JAX@TEN 10:00 PT; LAR@ARI, SEA@LV 13:05 PT; SF@DAL 13:25 PT; PIT@CIN Mon Nov 16 17:20 PT); LAC@BAL Tue Nov 17 17:15 PT. Week 10 Sunday slate (Nov 8) is past.
  H-006 VERDICT LANDED Oct 27 (REJECTED). H-056 (injury-news amplification) TESTING, window to Nov 9 — day-8 read Nov 8: injury 1.05c vs clean 0.24c (cumulative injury 0.81c n=22 vs clean 0.38c n=30, gap 0.43c — below bars); final read Nov 9 (BUF@MIN) then verdict Nov 10.
- ATP: Paris Masters is over (final Sun Nov 8). Next ATP event (ATP Finals, Turin, Nov 9–15) is NOT listed in the Odds API sports feed — only tennis_atp_paris_masters is active, 0 upcoming. H-001 VERDICT LANDED Nov 4: INCONCLUSIVE — the <2h bucket reached only n=7 of the ~30-leg bar at window close (mean dev_c +0.54c vs >4h +0.85c, direction matches but ~1.5 SE, noise); the 00:12 PT fix-task cycle never ran. tennis_clv.py SKIPPED again today (Nov 9): H-001 is closed, no successor test consumes the feed — spending 1 Odds credit/day on a closed hypothesis is waste, per the Nov 7 precedent.
- MLB postseason: SEASON OVER — Brewers beat Rays 4-1 in WS Game 5 Oct 28, winning the first World Series title in franchise history (series 4-1; G6/G7 not played). All WS windows closed — verdicts in the Oct 29 run (H-014 REJECTED; H-015/H-019/H-043 INCONCLUSIVE; H-032 REJECTED; H-038 REJECTED).
- NBA 2026-27: regular season underway. 9-game slate Sat Nov 7 per the free /events feed (feed lists near-term games only — no full 4-week slate available from it). H-017 VERDICT LANDED Oct 27 (CONFIRMED on the metric, structural observation only). H-062 (NBA moneylines trade wide vs book consensus) TESTING, window to Nov 9, verdict Nov 10 — day-6 read Nov 8: mean |dev| 1.21c, 0 at ≥3.5c. Panel 74 legs, weighted mean 0.99c, 0 at ≥3.5c — the legs condition has never fired; the mean sits just under the 1.0c confirm bar. Final read Nov 9, verdict Nov 10 turns on whether a full-slate read ever produces 3.5c legs. H-065 VERDICT LANDED Nov 5 (REJECTED — Vinny direction: definitional identity, not a component-to-aggregate edge; 2 reads, 0 violations, identity held with margin on all 5 teams).

## Econ / Fed (curated, verified 2026-10-23)

- Oct 27–28: FOMC meeting — DECIDED Oct 28: HOLD at 3.75–4.00%
  (Chairman Warsh press conference 2:30pm ET Oct 28; transcript
  pulled to S-024 — the presser Q&A carries a December-hike lean:
  "most of your colleagues seem to be on board with raising rates
  in December"). October Kalshi book SETTLED (empty books Oct 29
  morning — no post-decision quote exists on either venue for
  H-030). December legs across the decision: Kalshi Dec-H25
  73.5c (Oct 27 baseline) → 76.5c (Oct 29) — the hike leg repriced
  UP 3c on the hawkish hold; Dec-H0 flat 20.5c. FedWatch: STILL no
  fresh settle (last trade_date Oct 23 — hike 10.0%; fedwatch_pull.py
  failed again Oct 29 on CME HTTP/2 resets; the benchmark has now
  been broken 10 days). H-020 VERDICT LANDED Oct 29: INCONCLUSIVE
  (no fresh settle ever arrived; the Kalshi October book has now
  settled, so the dev metric is permanently uncomputable for this
  window). H-030 VERDICT LANDED Oct 29: REJECTED (panel n=9,
  mean |dev| 0.44c ≤ 0.5c reject bar; Oct 28 morning dev 0.0c was
  the last quotable read). H-037 VERDICT LANDED Oct 29:
  INCONCLUSIVE (panel n=7, mean |dev| 0.93c — between the bars at
  window close). H-047 VERDICT LANDED Oct 29: INCONCLUSIVE (the
  +4h read never landed — the watch wrote no afternoon row Oct 28;
  next-morning dev −1.0c sits within 1c of the −2.0c baseline, but
  the REJECT condition needs both reads). H-033: Kalshi Dec-H25
  76.5c today; FedWatch December leg STILL pending (CME fetch);
  the Oct 27 baseline dev remains uncomputable — the presser text
  (S-024) attributes the +3c Dec-hike move to the hawkish hold,
  but the overreaction metric needs the FedWatch side.
  H-041 gate: the 2h watch owner must confirm the Nov 18 minutes
  reads by Nov 17 or H-041 does not advance to TESTING.
  CORRECTION 2026-10-30: fedwatch_status.json now shows
  consecutive_failures 0, last_good_trade_date 2026-10-29 — the CME
  pull RECOVERED on Oct 29 (after this cron's Oct 29 run): Dec 9
  meeting P(3.75–4.00%) 20.1% / P(4.00–4.25%) 79.9%, i.e. a Dec
  hike prob of 79.9% vs Kalshi Dec-H25 76.5c (dev −3.4c on Oct 29).
  H-033's verdict stands INCONCLUSIVE (its metric needs the Oct 27
  FedWatch leg, which never arrived); the recovered feed is live
  for H-041's Nov 18 reads.
  UPDATE 2026-11-02: FedWatch last_good still Oct 30 (hike 70.7% / hold 29.3% — no fresh ZQ close available Monday morning); Kalshi Dec-H25 70.5c. H-053 VERDICT LANDED Nov 1: REJECTED — recomputed vs the fresh Oct 30 benchmark the panel mean |dev| is 1.0c (n=7); the ~10c panel was a stale-benchmark artifact. H-045 day-5: Oct CPI ladder mu 0.220% vs nowcast 0.2421% → dev −0.0221pp (panel −0.0211pp, just outside the reject band). H-052 day-3: core mu 0.19% vs core nowcast 0.2114% → dev −0.0214pp (panel −0.0281pp, between bars). Window to Nov 9, print Nov 10.
  UPDATE 2026-11-04: FedWatch last_good still Nov 2 (hike 74.4% — the CME pull failed again Nov 4 on HTTP/2 stream resets, consecutive_failures 1; skip the pull under the cached-failure rule, use last_good labeled stale). Kalshi Dec-H25 80.5c (bid 80 / ask 81) — up from 70.5c Nov 1, a +10c repricing; Kalshi now sits +6.1c ABOVE the last-good FedWatch, so H-053's REJECTED verdict benchmark is stale again (flagged, not re-litigated — H-063 measures flow, not the level). H-063 (Dec-hike taker flow predicts the next-day move) TESTING, window to Nov 10, verdict Nov 11 — day-1 baseline: Nov 3 flow 64.1% YES, Nov 4 so far 67.1% YES (both below the >=70% trade rule — no signal); first scored observation lands Nov 5. H-045 day-8: mu frozen at 0.220% for 8 days, dev −0.0221pp (panel −0.0215pp, just outside the reject band). H-052 day-6: core mu frozen at 0.19% for 4 days, dev −0.0214pp (panel −0.0247pp, between bars). H-058 day-3: wedge dev glued at −0.0007pp for the 3rd straight day; S-037 day-1 (TRIAL): retail gasoline fell −2.6% w/w ($4.405 → $4.29) and the wedge did NOT respond — first observation says the wedge is co-integrated to a frozen nowcast vintage, not stale to energy news. S-038 (ALFRED CPI vintages) + S-039 (Kalshi↔PMUS settlement-rules clauses) proposed today, disposition deadline Nov 11. Print Nov 10; minutes Nov 18.
  UPDATE 2026-11-05: FedWatch fallback row trade_date Nov 4 — Dec hike 82.7% / hold 17.3% (up from 74.4% Nov 2; Jan-27 12.9/66.2/20.9); the CME pull still fails (consecutive_failures 2, below the 3+ cached-failure skip threshold — fallback used, not fedwatch_pull.py). Kalshi Dec-H25 66.5c — DOWN 14c overnight, now 16.2c BELOW FedWatch, the opposite direction from Nov 4's +6.1c above: the strongest new pitch material today (P1). H-063 day-2: Nov 4 full-day flow 61.5% YES (193/314 takers) — below the >=70% rule, NO-SIGNAL day, still no scored observation in the panel. H-066 day-2: Dec legs sum ~100c (H25 66.5 + H0 32.5 + C25 ask-anchored ~1c), no over-round; buy-all-NO gross −1c. H-045 day-9: mu MOVED to 0.21% (first move in 9 days, was 0.22%), dev −0.0321pp (panel −0.0227pp). H-052 day-7: core mu MOVED to 0.18% (first move in 5 days, was 0.19%), dev −0.0314pp (panel −0.0257pp). H-058 day-4: wedge dev glued at −0.0007pp for the 4th straight day; S-037 day-2: Nov 4 WPSR landed (stocks week ending Oct 30: 208,958 MBBL vs 209,180, a 222 MBBL draw), retail gas unchanged $4.29 — wedge STILL did not respond. H-064 day-2: ladder monotone, density unimodal (mode [0.2,0.3)), T0.2 spread tightened 4c→1c. S-038 ALFRED promoted ACTIVE today (revision noise 0.0000pp on Aug/Sep prints; FRED CPIAUCSL m/m disagrees with BLS direct SA by 0.063–0.078pp — FRED must not be substituted as the settlement leg). Print Nov 10; minutes Nov 18.
  UPDATE 2026-11-09: FedWatch STILL broken — CME pull failed again in the 08:02 PT snapshot (curl 92 HTTP/2 stream reset, consecutive_failures 3, last failure Nov 9 16:02Z); the pull is SKIPPED today under the cached-failure rule, last_good stays Nov 6 (Dec hike 76.3% / hold 23.7%). S-047 (CME ZQ direct read) trial day-1 runs today to repair the benchmark for H-073. Kalshi Dec-H25 79.5c (bid 79/ask 80) — up +3.0c from 76.5, +13.0c vs the Nov 5 baseline (66.5c); Dec-H0 19.5c. CPI Nov 10 + PPI Nov 13 RE-VERIFIED today via the BLS November schedule (last modified Nov 3, 2026): CPI Tue Nov 10 08:30 ET, PPI Fri Nov 13 08:30 ET. H-072 graduated Nov 8 to thesis draft T-017 (2 above-bar days: sigma dev −39.5%, max tail +12.19c; bayes_arm gates PASS) but Argon red-team EXIT (transcript-verified truncation artifact + one substantive Deribit-expiry basis-risk point) → T-017 stays DRAFT, NOT armed; full-text re-run is Vinny's call. H-068 opening mu 0.03% (Nov 8) — 0.158pp below the Nov nowcast (0.1881%); H-077 T0.3 mid 6.5c vs nowcast-implied 13.1–26.7%. H-045 day-12: mu frozen 0.22%, dev −0.0221pp (panel n=12, mean −0.0225pp); H-052 day-10 NULL (3/11 two-sided); H-058 day-7 NULL (glued, trending REJECT). H-063 day-5: Nov 7 flow 58.0% YES — 0 scored observations in 5 days. H-069 day-4: B45 dev −0.56c, E45 −0.38c — tightest tracking yet; neither race called (MS D +2,574, AK D +637, counts frozen since Nov 6). Print Nov 10 (05:35 PT one-time read + 07:12 PT watch); PPI Nov 13; minutes Nov 18.
- Nov 18: FOMC minutes for the Oct 27–28 meeting (Fed calendar
  trackers; H-009 revival window)
- Nov 10: October CPI (BLS schedule, 8:30am ET — confirmed 2026-10-12, RE-VERIFIED 2026-11-07 and again 2026-11-09 via the BLS November schedule, last modified Nov 3, 2026: October 2026 → Nov 10, 2026, 08:30 AM). NOTE: the October 2025 CPI was never published (2025 lapse in appropriations), so the Oct 2026 print lacks a 12-month change for most series — the m/m legs are the settlement-relevant ones.
- Nov 13: October PPI (BLS schedule, 8:30am ET — added 2026-11-07; RE-VERIFIED 2026-11-09 via the BLS November schedule; the last pre-Dec-FOMC inflation print after CPI; feeds H-070/H-071 as a second print-response observation, S-045)
- Nov 17: Retail sales (October; BLS/Census schedule via the week-ahead calendars — feeds H-070/H-071 as a third print-response window if the CPI/PPI pattern holds)
- Nov 20: Options expiration (monthly opex; BTC vol window for H-072/H-074 if Deribit IV moves)
- Nov 25: PCE inflation + GDP (Q3 second estimate; the last macro print before the Dec 8–9 FOMC)
- Nov 26: Thanksgiving (markets closed)
- Dec 8–9: FOMC meeting (decision Dec 9 2pm ET; SEP + dot plot)
- Dec 10: November CPI (BLS schedule — the next CPI after the Oct print; H-068/H-077 window runs to Nov 24–25, so this is outside their windows)

## Politics (curated, verified 2026-10-23)

- Nov 3: US midterm elections — CALLED Nov 4: AP called the House for Democrats ~1:28am ET Nov 4 (222 called, 41 leading; 218th seat TX-35 Garcia) and the Senate for Democrats overnight. Control + race books settled/closed (Kalshi control legs null in the Nov 4 08:02 PT snapshot; PMUS control legs return no BBO; all five remaining competitive race series return zero open markets). The Nov 1 panel state lives in the ledger (hypotheses.md).
  H-059 (election-night cross-venue convergence) read #3 Nov 5 morning — FINAL read: Kalshi-implied P(R≥218) ~0c, PMUS NULL (thresholds settled/closed, no BBO — drops out of the panel), PredictIt ~0.05c vs the called outcome 0 — no venue ≥2c, no laggard on any of the 3 reads; verdict Nov 6. H-061 VERDICT LANDED Nov 5: INCONCLUSIVE — both reads NULL, Kalshi closes Senate race books on call, so no race-leg mid exists at the 20:12/08:46 cadence; lesson in learnings.md (verify halt/close-on-call behavior at proposal; a 6h cadence cannot observe a lag that resolves in seconds). H-050 VERDICT LANDED Nov 4: REJECTED — the design panel froze at 28 fills, mean net −0.39c; the books settled, so no further clean observations could land.

## Awards / film (curated, verified 2026-10-23)

- CLOSED Oct 18: 70th BFI London Film Festival — H-003 (b)
  festival-close read fired Oct 18: 12/14 mapped gala legs UNCHANGED;
  Artificial the only mover (gained a 1c YES bid). The (a)→(b) buzz
  read is essentially flat — against phase 1. H-003 VERDICT LANDED
  Oct 30: REJECTED (Vinny's call) — the Jan 8 (c)/(d) read schedule
  is dropped, not kept.
- Oct 26 – Nov 4: 39th Tokyo International Film Festival (dates
  re-verified 2026-10-30 via web search: Oct 26–Nov 4, official
  TIFF site + Wikipedia; ENDED Nov 4; gala includes
  Behemoth!, Fjord, Wild Horse Nine — three of H-003's mapped LFF
  films; phase-1b note only, phase 1 printed flat — NOT a new
  hypothesis per the learnings constraint)

## How to add one

Vinny: just say "add X on <date>" in chat. Or drop a link and I'll date it.
Daily cron: verify curated dates are still current; extend the window; drop
past events.

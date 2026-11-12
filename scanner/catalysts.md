# Catalyst feed — upcoming events hypotheses anchor to

4-week window. Sports auto-pull via `catalysts.py` (Odds API /events, free).
Curated entries (econ, awards, ...) refreshed by the daily hypothesis cron
via web search. Hypotheses in hypotheses.md must name a catalyst from here
(or add one with a verified date).

## Sports (auto)

`catalysts.py` ran Nov 12 (sports section below from the Nov 12 pull; /events is free). CORRECTION (carried): the Nov 7 note's "TB@CHI Mon Nov 9 17:20 PT" was WRONG — TB@CHI is not in the live /events feed at all; the game was BUF@MIN Mon Nov 9 17:15 PT. Note: catalysts.py only PRINTS the sports section — the operator pastes it into this file (it does not write catalysts.md itself). The urllib-vs-curl discrepancy persists (Odds API /odds 400s via urllib, 200 via curl) — drivers must use curl.

- NFL: WAS@NYG Thu Nov 12 17:15 PT (TONIGHT); Sun Nov 15 slate (NE@DET 14:30Z; KC@ATL, BUF@NYJ, CAR@NO, HOU@CLE, MIN@GB, MIA@IND, JAX@TEN 18:00Z; LAR@ARI, SEA@LV 21:05Z; SF@DAL 21:25Z; PIT@CIN Mon Nov 16 01:20Z); LAC@BAL Tue Nov 17 01:15Z; IND@HOU Fri Nov 20 01:15Z; Nov 22 slate (ARI@KC, BAL@CAR, MIA@BUF, NO@CHI, TEN@DAL, TB@DET, PIT@PHI 18:00Z; NYJ@LAC 21:05Z; LV@DEN, JAX@NYG 21:25Z). Week 10 slate (Nov 8–9) is past.
  H-006 VERDICT LANDED Oct 27 (REJECTED). H-056 VERDICT LANDED Nov 10 (REJECTED — final panel injury n=24 mean |dev| 0.78c vs clean n=30 0.38c, gap 0.40c; both bars missed, sample bars met).
- WTA Finals (Riyadh): Gauff/Kostyuk + Noskova/Pegula Thu Nov 12 (20:00Z / 21:30Z); Muchova/Andreeva + Svitolina/Sabalenka Fri Nov 13.
- ATP: Paris Masters is over (final Sun Nov 8). Next ATP event (ATP Finals, Turin, Nov 9–15) is NOT listed in the Odds API sports feed — only tennis_atp_paris_masters is active, 0 upcoming. H-001 VERDICT LANDED Nov 4: INCONCLUSIVE — the <2h bucket reached only n=7 of the ~30-leg bar at window close (mean dev_c +0.54c vs >4h +0.85c, direction matches but ~1.5 SE, noise); the 00:12 PT fix-task cycle never ran. tennis_clv.py ran today (Nov 12): 4 legs, 2 events (WTA Finals) — H-001 is closed and no successor consumes the feed, but the run is the standing once-a-day feed for any future tennis test; 1 credit.
- MLB postseason: SEASON OVER — Brewers beat Rays 4-1 in WS Game 5 Oct 28, winning the first World Series title in franchise history (series 4-1; G6/G7 not played). All WS windows closed — verdicts in the Oct 29 run (H-014 REJECTED; H-015/H-019/H-043 INCONCLUSIVE; H-032 REJECTED; H-038 REJECTED).
- NBA 2026-27: regular season underway. 9-game slate Sat Nov 7 per the free /events feed (feed lists near-term games only — no full 4-week slate available from it). H-017 VERDICT LANDED Oct 27 (CONFIRMED on the metric, structural observation only). H-062 VERDICT LANDED Nov 10 (INCONCLUSIVE — final panel 90 legs, weighted mean |dev| 1.02c, 0 legs at ≥3.5c; the mean clears the ≥1.0c leg but the ≥3-legs-at-≥3.5c leg never fired in 90 legs, so no trade). H-065 VERDICT LANDED Nov 5 (REJECTED — Vinny direction: definitional identity, not a component-to-aggregate edge; 2 reads, 0 violations, identity held with margin on all 5 teams).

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
  UPDATE 2026-11-10: OCT CPI PRINTED HOT — headline +0.4% m/m (forecast 0.3%, Reuters), core +0.3% (forecast 0.2%); BLS Nov 10 08:30 ET, no 12-month rate (Oct 2025 never collected). Surprise +0.1pp on both legs (S-049 trial part 1: consensus recorded, surprise computed). The 05:35 PT one-time read LANDED (h70/h71 rows 13:36Z): Dec H25 79.5c -> 86.0c (+6.5c) on the print, H0 19.5 -> 4.5c; Jan H25 20.0 -> 35.5c, Mar 36.0 -> 38.0c; 07:59 PT snapshot Dec H25 85.5c, H0 3.5c. FedWatch fallback row trade_date Nov 9 landed (hike 84.0%, hold 16.0%) — the Nov 10 close lands Nov 11, when H-070's print-response ratio scores. PMUS tracked the print to the cent (H-075 day-4: gaps 0.0c both legs; hike25 77.5 -> 85.5, nochng 22.5 -> 3.5). H-045/H-052/H-058/H-056/H-062 verdicts land today (see hypotheses.md): H-045 INCONCLUSIVE (panel -0.0233pp between bars; print 0.4% vs ladder mu 0.21% / nowcast 0.2421% — nowcast closer), H-052 INCONCLUSIVE (panel -0.0264pp; print core 0.3% vs ladder mu 0.18-0.19% / nowcast 0.2114% — nowcast closer), H-058 REJECTED (wedge glued, all 7 reads <=0.02pp), H-056 REJECTED (injury 0.78c vs clean 0.38c), H-062 INCONCLUSIVE (90 legs, mean 1.02c, 0 at >=3.5c). H-063 FIRST SCORED observation: Nov 9 flow 77.9% YES (127/163, 104,388 contracts) -> next-morning +6.0c, follow=TRUE — but print-confounded (the window contains the 05:30 PT CPI print); verdict Nov 11. H-069 day-6: B45 dev -1.03c, E45 +0.55c; race legs MS R 1.0 / AK R 2.0 (D more likely in both); neither race called (MS D +2,536, AK D +637); AK Nov 10 batch pending, MS affidavit deadline 5pm today. BTC: index fell ~$2,045 overnight (74,979 -> 72,860); Deribit 11NOV26 ATM IV 42.67% (was 36.09%); H-072 day-4 sigma dev +8.6% (neither bar), H-074 FIRST IV-move day (+6.58pp IV, ratios 142.3% / 149.7% T-corrected — ladder over-responded). PPI Nov 13; minutes Nov 18.
  UPDATE 2026-11-12: MS CALLED — AP called the Mississippi Senate race for Scott Colom (D) Wed Nov 11 5:58pm ET (+4,669, 49.2% vs 48.7%); Hyde-Smith conceded; Kalshi finalized SENATEMS-26-R/D Nov 11 23:04Z (R=no, D=yes). AK STILL UNCALLED — Division of Elections Nov 12 report: Peltola 121,487 (48.73%) vs Sullivan 117,512 (47.13%), lead 3,975; RCV tabulation Nov 18, certification Nov 25. H-069 VERDICT LANDED: INCONCLUSIVE (no vol window ever fired in 8 days; final read NULL — MS book closed on the call). FedWatch Nov 11 close LANDED (S-047): Dec hike 87.3% / 12.7% in the 4.25–4.50% bucket (was 92.0% / 8.0%). Kalshi Dec H25 89.5c, H0 4.5c, H26 7.5c (fell from 11.5c while the ZQ >25bp bucket ROSE 8.0→12.7% — H-083 gap flipped +3.5c → −5.2c); Jan H25 58.0c (was 35.5c post-print), Mar 57.5c. PMUS tracked to the cent again (H-075 day-6: gaps 0.0c both legs; panel mean |gap| 0.83c / 1.0c, trending REJECT). BTC CRASHED: index $74,121 → $71,691 (−$2,430); Deribit 13NOV26 ATM IV 41.62% (was 37.67%); H-072 day-6 sigma dev −1.6% (tracking band); H-074 ratio 92.8% (tracking band — NOT an IV-move day, +3.95pp < 5pp); H-076 day-4 sigma dev −51.3% (SECOND read in the ≥20% confirm band; the +11c tail richness is GONE, max tail dev −2.23c); H-078 weekday panel 4/4, mean |dev| 3.2% (split holds). S-051 day-1: the 72000-strike put IV (39.45%) vs ATM (41.62%) moves the tail prob only 0.2pp — the smile does NOT explain the Nov 9–11 richness. S-052 day-1: Nov 11 tail-leg tape shows no taker-YES imbalance by count (T71999.99 50.0% YES by count, 4.5% by contracts — one large NO block) — the richness was not protection buying. Nov nowcast UNCHANGED 0.1351%; H-068 day-5 mu −0.04% (dev −0.175pp); H-077 day-5 T0.3 1.5c (both REJECT-direction conditions hold a second day). H-079 day-4 NULL (all cities thin). PPI TOMORROW Nov 13 (H-082 + S-045/S-049 part 2 fire); minutes Nov 18.
  UPDATE 2026-11-11: Nov 10 ZQ close LANDED (fedwatch_fallback.py, S-047 day-3 pull; S-047 promotes to ACTIVE): Dec 9 meeting hold 0.0% / hike 92.0% (4.00–4.25%), 8.0% in 4.25–4.50%; Jan-27 35.0/60.1/5.0. H-070 SCORED: ΔFedWatch +8.0pp vs ΔKalshi +6.5c (05:36 read) / +6.0c (07:59) = 81% / 75% of the futures move vs the ≥80% bar — marginal, no verdict forced on a 1pp margin; second release = minutes Nov 18. H-080 REJECTED at the gate (hold 0.0% < 8%; H0 3.5c fairly priced — the test worked as designed). H-046 VERDICT LANDED: REJECTED (inverts — ladder MAE 0.89F vs NWS 1.94F, n=16, wins 13/16). H-063 VERDICT LANDED: INCONCLUSIVE (trigger base rate 1/7 — Nov 10 flow 66.6% YES by count, no-signal; the 4-of-5 bar was unreachable by design). H-069 day-7: B45 dev −4.91c (0.09c inside the 5c bar — closest yet); race legs MS R 0.65 / AK R 0.95; AK Peltola lead 637 → 2,517 → 4,250; MS Colom +2,851; neither race called; MS certifies Nov 13, AK ranked-choice Nov 18. Nov nowcast FELL 0.1881 → 0.1351% (H-068 day-4: ladder mu −0.03%, dev −0.165pp; H-077 day-4: T0.3 mid 1.5c, Flash flag live — the nowcast is falling toward the ladder). BTC: index bounced to $74,121 (+$1,262); Deribit 12NOV26 IV 34.38% (was 42.67%); H-072 day-5 sigma dev −0.5% (closest yet); H-074 second IV-move day (ratio 138.2% T-corrected — ladder over-responds to IV crushes; both bars now unreachable); H-076 day-3 sigma dev −32.7% (first read in the ≥20% confirm band; REJECT bar dead). H-075 day-5: gaps 0.0c / −1.0c, panel mean |gap| 1.0c / 1.2c (trending REJECT). H-079 day-3 NULL (all cities thin). S-039 REJECTED (TRIAL, no T-003 FLAG in 7 days). S-050 BLOCKED: the ecmwf_ifs param variant returns the deterministic value only (no member keys); fix-or-kill Nov 14 (S3 route last path). PPI Nov 13; minutes Nov 18.
- Nov 18: FOMC minutes for the Oct 27–28 meeting (Fed calendar
  trackers; H-009 revival window)
- Nov 10: October CPI (BLS schedule, 8:30am ET — confirmed 2026-10-12, RE-VERIFIED 2026-11-07 and again 2026-11-09 via the BLS November schedule, last modified Nov 3, 2026: October 2026 → Nov 10, 2026, 08:30 AM). PRINTED Nov 10 (see UPDATE 2026-11-10): headline +0.4% / core +0.3% (hot, +0.1pp surprise both legs). NOTE: the October 2025 CPI was never published (2025 lapse in appropriations), so the Oct 2026 print lacks a 12-month change for most series — the m/m legs are the settlement-relevant ones.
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

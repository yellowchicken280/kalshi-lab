# Catalyst feed — upcoming events hypotheses anchor to

4-week window. Sports auto-pull via `catalysts.py` (Odds API /events, free).
Curated entries (econ, awards, ...) refreshed by the daily hypothesis cron
via web search. Hypotheses in hypotheses.md must name a catalyst from here
(or add one with a verified date).

## Sports (auto)

`catalysts.py` ran clean today (2026-11-02, 08:46 PT run). Note: catalysts.py only PRINTS the sports section — the operator pastes it into this file (it does not write catalysts.md itself). Odds API quota reset Nov 1 (tennis_clv.py spent 1 credit Nov 1 and 1 today, snapshots landed).

- NFL: Week 9 slate played Sun Nov 1 (results not re-verified in this run). MNF tonight Nov 2: CHI@SEA 17:20 PT (01:20Z Nov 3). TNF Nov 5: JAX@BAL 17:15 PT (01:15Z Nov 6). Week 10 slate Sun Nov 8 (CIN@ATL 06:30 PT; DEN@CAR, CLE@NO, DAL@IND, DET@MIA, NYJ@KC, LAR@WAS, NYG@PHI 10:00 PT; HOU@LAC + LV@SF 13:05 PT; ARI@SEA + GB@NE 13:25 PT; TB@CHI Mon Nov 9 evening PT). Week 11: BUF@MIN Mon Nov 9 17:15 PT (01:15Z Nov 10).
  H-006 VERDICT LANDED Oct 27 (REJECTED). H-056 (injury-news amplification) TESTING, window to Nov 9 — day-1 (Nov 1): injury games mean |dev| 0.42c vs clean 0.51c, against the hypothesis on day 1.
- ATP Paris Masters: R1 today Nov 2 (Droguet/Molcan 17:00Z, Khachanov/Shapovalov 18:00Z, van de Zandschulp/Humbert 19:30Z) + R1 continuing Nov 3 (Djokovic, Rublev, Rune, Fritz, Shelton, Ruud among the 18 upcoming) and R2 Nov 4 (Musetti/Zverev, Medvedev/Buse). H-001: <2h bucket FILLING — today's 08:47 PT snapshot caught 2 pre-match <2h underdog legs (Droguet 0.22h out, dev -0.3c; Shapovalov 1.22h out, dev +0.82c); bucket now 3 rows (mean dev_c +1.00c) vs >4h +0.85c — against the shortening prediction on tiny n; kill Nov 4 if the bucket stalls.
- MLB postseason: SEASON OVER — Brewers beat Rays 4-1 in WS Game 5 Oct 28, winning the first World Series title in franchise history (series 4-1; G6/G7 not played). All WS windows closed — verdicts in the Oct 29 run (H-014 REJECTED; H-015/H-019/H-043 INCONCLUSIVE; H-032 REJECTED; H-038 REJECTED).
- NBA 2026-27: regular season underway. H-017 VERDICT LANDED Oct 27 (CONFIRMED on the metric, structural observation only). H-025 anchor (window blown; redesigned NBA cross-venue read is a future candidate, not a revival).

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
- Nov 18: FOMC minutes for the Oct 27–28 meeting (Fed calendar
  trackers; H-009 revival window)
- Nov 10: October CPI (BLS schedule, 8:30am ET — confirmed 2026-10-12)
- Dec 8–9: FOMC meeting (decision Dec 9 2pm ET; SEP + dot plot)

## Politics (curated, verified 2026-10-23)

- Nov 3: US midterm elections, TOMORROW (Senate/House control;
  T-001/T-002 anchor; Nov 2 cluster verdicts land in today's run.
  Nov 1 panel state: H-026 day-14: B45 premium −1.82c (panel
  −3.46c), A57 −1.13c (panel −0.64c) — against the lottery story;
  H-027 day-13: violation 0.0c (panel mean |violation| 0.29c) —
  inside the band; H-028 day-13: 1/1 trigger days concordant, no
  new ≥2c trigger (PMUS House D flat 94.0); H-035 day-10: mean
  |dev| 1.43c (morning panel 1.05c — between the bars, verdict
  Nov 2); H-036 day-9: Kalshi seats ladder Σ = 103.5c
  (trajectory 105.5 / 104.0 / 102.5 / 100.5 / 104.5 / 105.5 /
  109.0 / 104.5 / 105.5 / 103.5); H-039 day-8: mean |dev| 9.68c
  (morning panel 2.92c — above the ≥2c bar; T-015 DRAFT, gates
  FAIL, Argon EXIT — closes not armed Nov 2); H-040 day-7:
  Kalshi Σ 103.5c vs PMUS Σ 111.5c → gap 8.0c, panel 5.93c,
  above the bar, still PMUS-side over-round; H-042 day-6:
  control D 93.45c vs bucket-implied 86.65c → dev +6.80c
  (morning panel 3.72c — above the bar, invalidation line not
  fired; T-014 DRAFT, Argon EXIT); H-048 day-4: 7th rho fit
  0.56, mean |gap| 0.88c (panel 0.93c — at/below the ≤1c
  reject bar); H-055 day-2: MN P(DEM) UNCHANGED 91.0c, final
  convergence read Nov 2, verdict Nov 3)

## Awards / film (curated, verified 2026-10-23)

- CLOSED Oct 18: 70th BFI London Film Festival — H-003 (b)
  festival-close read fired Oct 18: 12/14 mapped gala legs UNCHANGED;
  Artificial the only mover (gained a 1c YES bid). The (a)→(b) buzz
  read is essentially flat — against phase 1. H-003 VERDICT LANDED
  Oct 30: REJECTED (Vinny's call) — the Jan 8 (c)/(d) read schedule
  is dropped, not kept.
- Oct 26 – Nov 4: 39th Tokyo International Film Festival (dates
  re-verified 2026-10-30 via web search: Oct 26–Nov 4, official
  TIFF site + Wikipedia; runs through Nov 4; gala includes
  Behemoth!, Fjord, Wild Horse Nine — three of H-003's mapped LFF
  films; phase-1b note only, phase 1 printed flat — NOT a new
  hypothesis per the learnings constraint)

## How to add one

Vinny: just say "add X on <date>" in chat. Or drop a link and I'll date it.
Daily cron: verify curated dates are still current; extend the window; drop
past events.

# Catalyst feed — upcoming events hypotheses anchor to

4-week window. Sports auto-pull via `catalysts.py` (Odds API /events, free).
Curated entries (econ, awards, ...) refreshed by the daily hypothesis cron
via web search. Hypotheses in hypotheses.md must name a catalyst from here
(or add one with a verified date).

## Sports (auto)

`catalysts.py` FAILED today (2026-10-28) — same urllib transport flakiness
(IncompleteRead on the /sports fetch). The section below was refreshed
via curl against the same /events endpoint instead (free; /events still
returns data despite the /odds quota showing 0 remaining / 500 used).
Lesson (standing): when catalysts.py's urllib fails, curl is the fallback,
not a skipped refresh.

- NFL: Week 8 done (TNF NE@CHI: CHI 30-24; Sun Oct 25: PIT 16-10 NO,
  MIN 16-10 IND, CIN 35-13 BAL, CLE 27-24 TEN, TB 43-13 CAR, ATL 29-20
  SF, NYG 27-21 HOU OT, DEN 30-16 ARI, LAR 35-21 LV, DET 20-17 GB,
  SEA 20-3 KC in the Sunday-night game; MNF Oct 26: DAL 38-21 PHI).
  TNF Oct 29: CAR@GB 5:15pm PT (Oct 30 00:15Z). Week 9 slate Sun Nov 1
  (ARI@DAL, ATL@TB, BAL@BUF, TEN@CIN, CLE@PIT, MIN@DET, IND@JAX,
  LV@NYJ, LAC@LAR, KC@DEN, NE@MIA; PHI@WAS Nov 1 evening PT;
  CHI@SEA Nov 2 evening PT) + TNF Nov 5 JAX@BAL.
  DATA FREEZE: the 2h watch's NFL snapshots stopped Oct 18 23:18Z
  (quota). H-006 VERDICT LANDED Oct 27 (REJECTED).
- ATP Vienna Open: R2 today Oct 28 (Tiafoe vs Musetti, Mannarino vs
  Mensik, de Minaur vs Tien; Medvedev vs Norrie, Berrettini vs
  Cobolli, Darderi vs Paul Oct 29). ATP Swiss Indoors Basel: R2
  Oct 28–29 (Humbert vs Djokovic, Hijikata vs Fritz, Rune vs
  Hurkacz; Fils vs Michelsen, Kym vs Shelton, Lehecka vs Altmaier,
  Jodar vs Vacherot Oct 29). WTA Pan Pacific Open (Tokyo): R1
  Oct 29 (Birrell vs Parks, Mertens vs Fernandez, Pohankova vs
  Osaka, Putintseva vs Rybakina; Shnaider vs Eala, Joint vs
  Rakhimova Oct 30).
  H-001 FLAGGED STALLED TODAY (last new data Oct 18, day 10) —
  tennis_clv.py still crashes on the quota-error string; volume
  exists but is uncapturable until the quota resets.
- MLB postseason: WORLD SERIES, MIL leads 3-1 (G1: MIL 3-2, Oct 23;
  G2: MIL 5-4, Oct 24; G3: MIL 10-1, Oct 26; G4: TB 4-3 in 12 innings,
  Oct 27 — verified via ESPN scoreboard, NOT a clincher).
  G5* TONIGHT Oct 28 at TB (potential clincher); G6* Fri Oct 30 at
  MIL; G7* Sat Oct 31 at MIL. First-time champion guaranteed.
  H-014 anchor (0/90 stale-bid leg-days; G5 clinch gives the third
  post-clinch dead-leg read tomorrow), H-015 anchor (STALLED, flagged
  Oct 27 — TB/MIL momentum reads quota-blocked, timings blown),
  H-016 VERDICT LANDED TODAY (REJECTED — Σ stayed 98–102c on all 15
  reads), H-019 anchor (STALLED — WS-game sample still 0 reads;
  G5 tonight is the next sample game, Gamma fallback still the free
  design), H-032 anchor (post-G4 morning: MIL 91.0/91.0, TB 8.5/10.0,
  mean |dev| 0.75c — first non-trivial morning gap, all on TB),
  H-038 anchor (G4 move: Kalshi excess −1.0c — PMUS moved MORE on
  the TB leg; panel mean excess −0.5c), H-043 anchor (day-2 NO READ
  — no KXMLBGAME markets listed at the morning read; first
  computable read post-G5 morning Oct 29).
- NBA 2026-27: opening week done — H-017 VERDICT LANDED Oct 27
  (CONFIRMED on the metric, structural observation only).
  H-025 anchor (window blown; redesigned NBA cross-venue read is a
  future candidate, not a revival).

## Econ / Fed (curated, verified 2026-10-23)

- Oct 27–28: FOMC meeting, decision TODAY Oct 28 2pm ET (11am PT)
  + press conference 2:30pm ET (CONFIRMED 2026-10-21 via web search;
  no SEP/dot plot at this meeting). Funds rate 3.75–4.00% since
  Sep 16, 2026. This cron runs pre-decision (8:46am PT): the
  post-decision reads for H-020 / H-030 / H-037 / H-033 / H-047
  ride the 2h thesis-watch afternoon cycle (flagged handoff) and
  tomorrow's run — verdicts fire on post-decision data, not on
  this morning's pre-decision reads.
  Fed blackout ENDS TODAY Oct 27 (Oct 17–27 — VERIFIED 2026-10-15,
  S-011 results/fomc_calendar.json). Blackout day-11 (last) read:
  H25 6/7 (mid 6.5c), H0 93/94 (spreads still 1.0c — H-018 VERDICT
  LANDED TODAY: REJECTED, zero widening all 11 days); H-029
  decision-week close: H25 YES-bid size 129,370 (from 18,715),
  H0 254,618 (from 80,817) — VERDICT LANDED TODAY: REJECTED
  (depth EXPANDED +134%/+25%, not contracted ≥40%).
  FedWatch: NO new settle (still trade_date Oct 23 — hike 10.0%;
  fedwatch_pull.py failed twice today on CME HTTP/2 resets);
  H-020 day-10 dev = −3.5c PROVISIONAL on the stale settle
  (Kalshi 6.5c vs FedWatch 10.0%), cumulative −1.5c vs the Oct 17
  baseline −2.0c (in the predicted dovish direction, short of the
  ≤−3c bar; verdict fires on the first fresh settle, decision-day
  Oct 28).
  H-030 day-8: Kalshi H0 93.5c vs PMUS no-change 93.5c → dev 0.0c
  (panel mean |dev| 0.50c — exactly AT the ≤0.5c reject bar;
  verdict on tomorrow's decision-day read).
  H-033 anchor: December-leg overreaction test, baseline TODAY
  (Kalshi Dec-H25 73.5c; FedWatch December prob PENDING on the
  CME fetch — partial baseline, completes on the first
  successful pull).
  H-037 day-4: Kalshi Dec-H0 24.5c vs PMUS Dec no-change 23.5c →
  dev +1.0c (panel mean |dev| 0.70c, trending toward the reject
  band). H-030/H-037 windows through Oct 28 (verdicts tomorrow).
  H-041 gate: the 2h watch owner must confirm the Nov 18 minutes
  reads by Nov 17 or H-041 does not advance to TESTING.
- Nov 18: FOMC minutes for the Oct 27–28 meeting (Fed calendar
  trackers; H-009 revival window)
- Nov 10: October CPI (BLS schedule, 8:30am ET — confirmed 2026-10-12)
- Dec 8–9: FOMC meeting (decision Dec 9 2pm ET; SEP + dot plot)

## Politics (curated, verified 2026-10-23)

- Nov 3: US midterm elections, 6 days out (Senate/House control;
  T-001/T-002 anchor; H-026 day-10: panel means B45 −4.12c, A57
  −0.69c, against the lottery story; H-027 day-9: violation 0.0c
  (panel mean |violation| 0.50c) — inside the band; H-028 day-9:
  PMUS House D UNPINNED (90.0 → 91.0) but the +1.0c move is below
  the ≥2c trigger — still no House concordance observation;
  H-035 day-6: mean |dev| 0.57c (panel 0.96c — below the ≤1c reject
  bar for the first time, verdict held to window close);
  H-036 day-5: Kalshi seats ladder Σ = 105.5c — back to the day-0
  level (panel 105.5 / 104.0 / 102.5 / 100.5 / 104.5 / 105.5 —
  oscillates, not decaying); H-039 day-4: House buckets vs PMUS
  thresholds mean |dev| 2.36c (panel 2.15c — above the ≥2c bar);
  H-040 day-3: Kalshi Σ 105.5c vs PMUS Σ 111.5c → gap 6.0c, ABOVE
  the ≥2c bar — but the gap is PMUS-side over-round, not a Kalshi
  violation, and settlement-rules equivalence is UNVERIFIED;
  H-042 day-2: control D 91.05c vs bucket-implied 87.35c →
  dev +3.70c, ABOVE the ≥2c bar, with the Feb-1-vs-
  election settlement-date divergence carried as a caveat)

## Awards / film (curated, verified 2026-10-23)

- CLOSED Oct 18: 70th BFI London Film Festival — H-003 (b)
  festival-close read fired Oct 18: 12/14 mapped gala legs UNCHANGED;
  Artificial the only mover (gained a 1c YES bid). The (a)→(b) buzz
  read is essentially flat — against phase 1. Next reads (c) wide
  release, (d) +14d.
- Oct 26 – Nov 4: 39th Tokyo International Film Festival (runs
  through Nov 4; gala includes Behemoth!, Fjord, Wild Horse Nine —
  three of H-003's mapped LFF films; phase-1b note only, phase 1
  printed flat — NOT a new hypothesis per the learnings constraint)

## How to add one

Vinny: just say "add X on <date>" in chat. Or drop a link and I'll date it.
Daily cron: verify curated dates are still current; extend the window; drop
past events.

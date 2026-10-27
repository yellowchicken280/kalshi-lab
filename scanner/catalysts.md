# Catalyst feed — upcoming events hypotheses anchor to

4-week window. Sports auto-pull via `catalysts.py` (Odds API /events, free).
Curated entries (econ, awards, ...) refreshed by the daily hypothesis cron
via web search. Hypotheses in hypotheses.md must name a catalyst from here
(or add one with a verified date).

## Sports (auto)

`catalysts.py` FAILED today (2026-10-27) — urllib transport flakiness
(RemoteDisconnected / IncompleteRead, 3 attempts). The section below was
refreshed via curl against the same /events endpoint instead (free,
quota still 0 remaining / 500 used for /odds, verified via usage
headers today). Lesson: when catalysts.py's urllib fails, curl is the
fallback, not a skipped refresh.

- NFL: Week 7 slate played Oct 22–26 (TNF NE@CHI: CHI 30-24; Sun Oct 25:
  PIT 16-10 NO, MIN 16-10 IND, CIN 35-13 BAL, CLE 27-24 TEN, TB 43-13
  CAR, ATL 29-20 SF, NYG 27-21 HOU OT, DEN 30-16 ARI, LAR 35-21 LV,
  DET 20-17 GB, SEA 20-3 KC in the Sunday-night game; MNF Oct 26:
  DAL 38-21 PHI). TNF Oct 29: CAR@GB 5:15pm PT (Oct 30 00:15Z).
  Week 9 slate Sun Nov 1 in today's pull (ARI@DAL, ATL@TB, BAL@BUF,
  TEN@CIN, CLE@PIT, MIN@DET, IND@JAX, LV@NYJ, LAC@LAR, KC@DEN,
  NE@MIA; PHI@WAS Nov 1 evening PT; CHI@SEA Nov 2 evening PT).
  DATA FREEZE: the 2h watch's NFL snapshots stopped Oct 18 23:18Z
  (quota). H-006 VERDICT LANDED TODAY (REJECTED — gap +0.03c vs
  predicted ≥+2c; file dev_c sign convention corrected in the
  verdict note).
- ATP Vienna Open: R1 played Oct 27 (Alcaraz vs Khachanov, Zverev,
  Medvedev, Tiafoe in the draw); R2 Oct 28 (Nakashima vs Griekspoor,
  Medvedev vs Merida Aguilar, Tiafoe vs Musetti, de Minaur vs Tien).
  ATP Swiss Indoors Basel: R1 Oct 26–27 (Ruud, Djokovic, Shelton;
  only 3 events in today's pull — thin listing). WTA Pan Pacific
  Open (Tokyo): R1 Oct 28–29 (Alexandrova vs Rakhimova, Joint vs
  Bucsa, Shnaider vs Sasnovich, Eala vs Gibson, Birrell vs Parks,
  Putintseva vs Rybakina, Mertens vs Fernandez, Pohánková vs Osaka).
  H-001 volume exists but is uncapturable until the Odds quota
  resets (tennis_clv.py still crashes on the quota-error string
  today); H-001 flags STALLED Oct 28 if no snapshot lands.
- MLB postseason: WORLD SERIES, MIL leads 3-0 (G1: MIL 3-2, Oct 23;
  G2: MIL 5-4, Oct 24; G3: MIL 10-1, Oct 26 — Chourio 4 hits, Gasser
  6 IP 1 H); G4 TONIGHT Oct 27 at TB (potential clincher); G5*
  Wed Oct 28 at TB; G6* Fri Oct 30 at MIL; G7* Sat Oct 31 at MIL.
  First-time champion guaranteed. H-014 anchor (0/84 stale-bid
  leg-days; G4 clinch gives the third post-clinch dead-leg read
  tomorrow), H-015 anchor (STALLED — TB/MIL momentum reads
  quota-blocked, timings blown), H-016 anchor (Σ = 100.5c Oct 27),
  H-019 anchor (STALLED — WS-game sample still 0 reads; G4 tonight
  is the next sample game, Gamma fallback drafted today as
  Candidate B), H-032 anchor (post-G3 morning: MIL 96.0/96.0,
  TB 4.5/4.0, mean |dev| 0.25c), H-038 anchor (G3 move Kalshi-only:
  MIL +12.5 / TB −12.0; PMUS baseline missing — partial),
  H-043 anchor (day-1 NO READ — no KXMLBGAME markets listed at
  the morning read; first computable read post-G4 morning Oct 28).
- NBA 2026-27: opening week done — H-017 VERDICT LANDED TODAY
  (CONFIRMED on the metric: opening-week mean Σ deviation 3.36c;
  caveat: shared PMUS artifact + 13/30 legs unquotable, so a
  structural observation, not a tradeable edge).
  H-025 anchor (window blown; redesigned NBA cross-venue read is a
  future candidate, not a revival).

## Econ / Fed (curated, verified 2026-10-23)

- Oct 27–28: FOMC meeting, decision TOMORROW Oct 28 2pm ET + press
  conference 2:30pm ET (CONFIRMED 2026-10-21 via web search; no SEP/dot
  plot at this meeting). Funds rate 3.75–4.00% since Sep 16, 2026.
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

- Nov 3: US midterm elections, 7 days out (Senate/House control;
  T-001/T-002 anchor; H-026 day-9: panel means B45 −3.92c, A57 −0.68c,
  against the lottery story; H-027 day-8: violation 0.0c (panel
  mean |violation| 0.56c) — inside the band; H-028 day-8:
  PMUS House D pinned at 90.0 (90/90 locked book) 3 straight days
  — no House trigger yet, and the trigger may not fire before
  Nov 3; H-035 day-5: mean |dev| 0.57c (panel 1.04c), neutral;
  H-036 day-4: Kalshi seats ladder Σ = 104.5c — back OUTSIDE the
  band (panel 105.5 / 104.0 / 102.5 / 100.5 / 104.5 — oscillates,
  not decaying); H-039 day-3: House buckets vs PMUS thresholds
  mean |dev| 1.37c — BELOW the ≥2c bar on the day (panel 2.07c,
  still just above); H-040 day-2: Kalshi Σ 104.5c vs PMUS Σ
  110.5c → gap 6.0c, ABOVE the ≥2c bar — but the gap is
  PMUS-side over-round, not a Kalshi violation, and
  settlement-rules equivalence is UNVERIFIED; H-042 day-1
  (PROMOTED TODAY): control D 90.75c vs bucket-implied 86.6c →
  dev +4.15c, ABOVE the ≥2c bar on day 1, with the Feb-1-vs-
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

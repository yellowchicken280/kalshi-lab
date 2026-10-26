# Catalyst feed — upcoming events hypotheses anchor to

4-week window. Sports auto-pull via `catalysts.py` (Odds API /events, free).
Curated entries (econ, awards, ...) refreshed by the daily hypothesis cron
via web search. Hypotheses in hypotheses.md must name a catalyst from here
(or add one with a verified date).

## Sports (auto)

`catalysts.py` ran fine today (2026-10-26) — the /events endpoint is free,
only /odds is quota-blocked (500/500 used, 0 remaining as of Oct 26;
verified via the API usage headers today).

- NFL: Week 7 slate played Sun Oct 25 (results: PIT 16-10 NO, MIN 16-10
  IND, CIN 35-13 BAL, CLE 27-24 TEN, TB 43-13 CAR, ATL 29-20 SF,
  NYG 27-21 HOU OT, DEN 30-16 ARI, LAR 35-21 LV, DET 20-17 GB,
  SEA 20-3 KC in the Sunday-night game). CORRECTION to prior days'
  notes: KC@SEA was the SUNDAY-night game Oct 25 (SEA won 20-3), NOT
  MNF Oct 26 — the "MNF KC@SEA" anchor in H-034/H-006 notes was wrong
  (Gamma slug nfl-kc-sea-2026-10-26 resolves to the already-played
  game, prices 0/1; Gamma slug dates are UTC kickoff dates). Tonight
  MNF Oct 26 DAL@PHI 5:15pm PT (divisional, NFC East — Kalshi
  KXNFLGAME-26OCT26DALPHI; Gamma slug nfl-dal-phi-2026-10-27).
  Week 9 slate Sun Nov 1 in today's pull (ARI@DAL, ATL@TB, BAL@BUF,
  TEN@CIN, CLE@PIT, MIN@DET, IND@JAX, LV@NYJ, LAC@LAR, KC@DEN,
  NE@MIA; PHI@WAS Nov 1 evening PT; CHI@SEA Nov 2 evening PT).
  H-034 anchor (day-2 read today on DAL@PHI; see ledger).
  DATA FREEZE: the 2h watch's NFL snapshots stopped Oct 18 23:18Z
  (quota) — H-006's verdict uses the frozen Oct 18 panel.
  H-006 window closes Oct 26; verdict tomorrow.
- WTA Pan Pacific Open (Tokyo): R1 starts Oct 27 (Paolini vs Osaka,
  Fernandez, Alexandrova in the draw per today's /events pull).
  ATP Vienna Open: R1 Oct 26–27 (Alcaraz, Zverev, Medvedev, Tiafoe).
  ATP Swiss Indoors Basel: R1 Oct 26–27 (Ruud, Djokovic, Shelton).
  H-001 volume resumes with these tournaments once the Odds quota
  resets; until then no tennis reads land (tennis_clv.py still
  crashes on the quota-error string today).
- MLB postseason: WORLD SERIES, MIL leads 2-0 (G1: MIL 3-2, Oct 23;
  G2: MIL 5-4, Oct 24); G3 TONIGHT Oct 26 at TB; G4 Tue Oct 27 at TB;
  G5* Wed Oct 28 at TB; G6* Fri Oct 30 at MIL; G7* Sat Oct 31 at MIL.
  First-time champion guaranteed. H-014 anchor (0/78 stale-bid
  leg-days), H-015 anchor (TB/MIL momentum reads quota-blocked),
  H-016 anchor (Σ = 100.0c Oct 26), H-019 anchor (WS G3 pre-game read
  quota-blocked; G4+ ride the reset), H-032 anchor (no read today —
  no game last night; next post-game morning Oct 27 after G3),
  H-038 anchor (next move observation after G3, Oct 27 morning),
  H-034 note (Gamma slug-date lesson above).
- NBA 2026-27: opening week continues — H-017 anchor (day-12 Σ =
  102.5c Oct 26, window through Oct 26, verdict tomorrow),
  H-025 anchor (window blown; redesigned NBA cross-venue read is a
  future candidate, not a revival).

## Econ / Fed (curated, verified 2026-10-23)

- Oct 27–28: FOMC meeting, decision Oct 28 2pm ET + press conference
  2:30pm ET (CONFIRMED 2026-10-21 via web search; no SEP/dot plot at this
  meeting). Funds rate 3.75–4.00% since Sep 16, 2026. Fed blackout
  DAY 10 (Oct 17–27 — VERIFIED 2026-10-15, S-011
  results/fomc_calendar.json). Blackout day-10 read: H25 6/7 (mid 6.5c),
  H0 93/94 (spreads still 1.0c — H-018); H-029 day-7: H25 YES-bid size
  18,715 (from 40,497), H0 80,817 (from 144,539) — both down ~44–54%
  vs yesterday's rebound, decision-week read continues Oct 27.
  FedWatch: NO new settle (still trade_date Oct 23 — hike 10.0%);
  H-020 day-9 dev = −3.5c PROVISIONAL on the stale settle (Kalshi
  6.5c vs FedWatch 10.0%), cumulative −1.5c vs the Oct 17 baseline
  −2.0c (in the predicted dovish direction, short of the ≤−3c bar;
  1 day left).
  H-030 day-7: Kalshi H0 93.5c vs PMUS no-change 93.5c → dev 0.0c
  (panel mean |dev| 0.57c, trending toward the reject band).
  H-033 anchor: December-leg overreaction test, baseline Oct 27.
  H-037 day-3: Kalshi Dec-H0 23.5c vs PMUS Dec no-change 23.5c →
  dev 0.0c (panel mean |dev| 0.63c, trending toward the reject band).
  H-030/H-037 windows through Oct 28. H-041 gate: the 2h watch owner
  must confirm the Nov 18 minutes reads by Nov 17 or H-041 does not
  advance to TESTING.
- Nov 18: FOMC minutes for the Oct 27–28 meeting (Fed calendar
  trackers; H-009 revival window)
- Nov 10: October CPI (BLS schedule, 8:30am ET — confirmed 2026-10-12)
- Dec 8–9: FOMC meeting (decision Dec 9 2pm ET; SEP + dot plot)

## Politics (curated, verified 2026-10-23)

- Nov 3: US midterm elections, 8 days out (Senate/House control;
  T-001/T-002 anchor; H-026 day-8: panel means B45 −3.68c, A57 −0.63c,
  against the lottery story; H-027 day-8: violation +1.0c (panel
  mean |violation| 0.45c) — inside the band; H-028 day-7:
  House/Senate devs ≤0.5c, no House trigger yet; H-035 day-4:
  mean |dev| 1.0c (panel 1.16c), neutral; H-036 day-3: Kalshi
  seats ladder Σ = 100.5c — INSIDE the 98–102c band (panel
  105.5 / 104.0 / 102.5 / 100.5, violation decayed away); H-039
  day-2: House buckets vs PMUS thresholds mean |dev| 2.62c —
  ABOVE the ≥2c predict bar again (panel 2.43c); H-040 day-1:
  Kalshi Σ 100.5c vs PMUS Σ 109.5c → gap 9.0c, ABOVE the ≥2c bar
  on day 1 — but the gap is PMUS-side over-round, not a Kalshi
  violation, and settlement-rules equivalence is UNVERIFIED)

## Awards / film (curated, verified 2026-10-23)

- CLOSED Oct 18: 70th BFI London Film Festival — H-003 (b)
  festival-close read fired Oct 18: 12/14 mapped gala legs UNCHANGED;
  Artificial the only mover (gained a 1c YES bid). The (a)→(b) buzz
  read is essentially flat — against phase 1. Next reads (c) wide
  release, (d) +14d.
- Oct 26 – Nov 4: 39th Tokyo International Film Festival (starts
  TODAY Oct 26; gala includes Behemoth!, Fjord, Wild Horse Nine —
  three of H-003's mapped LFF films; phase-1b note only, phase 1
  printed flat — NOT a new hypothesis per the learnings constraint)

## How to add one

Vinny: just say "add X on <date>" in chat. Or drop a link and I'll date it.
Daily cron: verify curated dates are still current; extend the window; drop
past events.

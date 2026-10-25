# Catalyst feed — upcoming events hypotheses anchor to

4-week window. Sports auto-pull via `catalysts.py` (Odds API /events, free).
Curated entries (econ, awards, ...) refreshed by the daily hypothesis cron
via web search. Hypotheses in hypotheses.md must name a catalyst from here
(or add one with a verified date).

## Sports (auto)

`catalysts.py` ran fine today (2026-10-25) — the /events endpoint is free,
only /odds is quota-blocked (500/500 used, 0 remaining as of Oct 24).

- NFL: Week 8 slate Sun Oct 25 (13 games): PIT@NO 6:30am PT, SF@ATL,
  CIN@BAL, TB@CAR, CLE@TEN, NYG@HOU, IND@MIN, MIA@NYJ 10am PT,
  DEN@ARI, GB@DET, LAR@LV 1:25pm PT; MNF Oct 26 KC@SEA 5:20pm PT;
  Oct 27 DAL@PHI 5:15pm PT; Week 9 slate Sun Nov 1 also in today's
  pull. Divisionals in window: CIN@BAL, TB@CAR, GB@DET, MIA@NYJ
  (Oct 25 — H-006 anchor; Oct 21 interim gap +0.11c mean, far below
  the ≥+2c bar; div sample 14/15). DATA FREEZE: the 2h watch's
  NFL snapshots stopped Oct 18 23:18Z (quota) — the Oct 25 slate and
  MNF reads will NOT land without a reset; the verdict uses the
  frozen Oct 18 panel. Window closes Oct 26; verdict after.
  H-034 anchor (pre-kickoff Gamma reads fire on the Oct 25/26 runs;
  13/13 Gamma per-game slugs resolve).
- WTA Ningbo Open: FINAL played Sun Oct 25 — Fernandez vs Rybakina 09:00Z
  (tournament over; Kalshi lists 0 Ningbo markets today). H-031 anchor
  (VERDICT Oct 25: INCONCLUSIVE — Chinese-player matches n=0 across all
  5 days, below the <4 trigger; no paired reads in the final days).
  H-001 volume ends with Ningbo; the test still needs quota + an
  evening-PT read.
- MLB postseason: WORLD SERIES, MIL leads 2-0 (G1: MIL 3-2, Oct 23;
  G2: MIL 5-4, Oct 24, verified via press — Brewers came back from 4-0
  down in the 1st); G3 Mon Oct 26 at TB; G4 Tue Oct 27 at TB; G5* Wed
  Oct 28 at TB; G6* Fri Oct 30 at MIL; G7* Sat Oct 31 at MIL.
  First-time champion guaranteed. H-014 anchor (0/72 stale-bid
  leg-days; both post-clinch eliminations delisted clean), H-015
  anchor (TB day-1 + MIL day-3 momentum reads quota-blocked; Kalshi
  TB 16/16, MIL 84/84 after G2), H-016 anchor (Σ = 100.0c Oct 25),
  H-019 anchor (ALCS control sample CLOSED at 1 read, Game 4 +1.58c;
  WS G1/G2 pre-game reads MISSED on quota; G3+ ride the reset),
  H-024 STALE, H-032 day-2 (post-G2 morning dev 0.0c both legs —
  venues repriced identically again), H-038 day-1 (G2 excess move
  0.0c — Kalshi and PMUS moved identically, against the overreaction
  story).
- NBA 2026-27: opening week continues — H-017 anchor (day-11 Σ =
  105.5c Oct 25, FOURTH day outside the 98–102c band; window through
  Oct 26, verdict after), H-025 anchor (window blown; S-010 RESOLVED
  Oct 25 — PMUS slug nba-champ-2027-06-18-w, 30 markets; first
  dataset: featured mean dev +0.17c, non-featured +0.10c — a
  redesigned cross-venue NBA read can now be drafted, not revived).

## Econ / Fed (curated, verified 2026-10-23)

- Oct 27–28: FOMC meeting, decision Oct 28 2pm ET + press conference
  2:30pm ET (CONFIRMED 2026-10-21 via web search; no SEP/dot plot at this
  meeting). Funds rate 3.75–4.00% since Sep 16, 2026. Fed blackout
  DAY 9 (Oct 17–27 — VERIFIED 2026-10-15, S-011
  results/fomc_calendar.json). Blackout day-9 read: H25 5/6 (mid 5.5c),
  H0 93/94 (spreads still 1.0c — H-018); H-029 day-6: H25 YES-bid size
  40,497 (from 19,130), H0 144,539 (from 67,500) — sizes rebounded,
  quote churn, not uniform withdrawal. FedWatch: fresh settle
  trade_date Oct 23 — Oct-28 hike prob 10.0% (up from 5.5%);
  H-020 day-8 dev = −4.5c (Kalshi 5.5c vs FedWatch 10.0%), cumulative
  −2.5c vs the Oct 17 baseline −2.0c (in the predicted dovish
  direction, short of the ≤−3c bar; 2 days left).
  H-030 day-6: Kalshi H0 93.5c vs PMUS no-change 93.5c → dev 0.0c
  (mean |dev| 0.67c, trending toward the reject band).
  H-033 anchor: December-leg overreaction test, baseline Oct 27.
  H-037 day-2: Kalshi Dec-H0 23.5c vs PMUS Dec no-change 23.5c →
  dev 0.0c (mean |dev| 0.83c, neutral).
- Nov 18: FOMC minutes for the Oct 27–28 meeting (Fed calendar
  trackers; H-009 revival window)
- Nov 10: October CPI (BLS schedule, 8:30am ET — confirmed 2026-10-12)
- Dec 8–9: FOMC meeting (decision Dec 9 2pm ET; SEP + dot plot)

## Politics (curated, verified 2026-10-23)

- Nov 3: US midterm elections, 9 days out (Senate/House control;
  T-001/T-002 anchor; H-026 day-7: panel means B45 −3.40c, A57 −0.57c,
  against the lottery story; H-027 day-6: violation +1.5c (mean
  |violation| 0.57c) — a touch above the band, not a break; H-028
  day-6: House/Senate devs ≤0.55c, no House trigger yet; H-035 day-3:
  mean |dev| 1.21c, panel mean 1.21c, neutral; H-036 day-2: Kalshi
  seats ladder Σ = 102.5c — INSIDE the 98–102c reject band (panel
  105.5 / 104.0 / 102.5, shrinking toward the band); H-039 day-1:
  House buckets vs PMUS thresholds mean |dev| 2.23c — ABOVE the ≥2c
  predict bar on day 1)

## Awards / film (curated, verified 2026-10-23)

- CLOSED Oct 18: 70th BFI London Film Festival — H-003 (b)
  festival-close read fired Oct 18: 12/14 mapped gala legs UNCHANGED;
  Artificial the only mover (gained a 1c YES bid). The (a)→(b) buzz
  read is essentially flat — against phase 1. Next reads (c) wide
  release, (d) +14d.
- Oct 26 – Nov 4: 39th Tokyo International Film Festival (starts
  TOMORROW Oct 26; gala includes Behemoth!, Fjord, Wild Horse Nine —
  three of H-003's mapped LFF films; phase-1b note only, phase 1
  printed flat — NOT a new hypothesis per the learnings constraint)

## How to add one

Vinny: just say "add X on <date>" in chat. Or drop a link and I'll date it.
Daily cron: verify curated dates are still current; extend the window; drop
past events.

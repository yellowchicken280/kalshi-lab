# Catalyst feed — upcoming events hypotheses anchor to

4-week window. Sports auto-pull via `catalysts.py` (Odds API /events, free).
Curated entries (econ, awards, ...) refreshed by the daily hypothesis cron
via web search. Hypotheses in hypotheses.md must name a catalyst from here
(or add one with a verified date).

## Sports (auto)

`catalysts.py` ran fine today (2026-10-24) — the /events endpoint is free,
only /odds is quota-blocked (500/500 used, 0 remaining).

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
- WTA Ningbo Open: FINAL Sun Oct 25 — Fernandez @ Rybakina 09:00Z
  (today's /events pull). H-031 anchor (day-4: Chinese-player
  matches n=0, INCONCLUSIVE trajectory; fully-paired matches n=0
  today — Kalshi lists only 2 Ningbo markets, neither paired; the
  final is the last chance for a paired read). H-001 volume ends
  with Ningbo; the test still needs quota + an evening-PT read.
- MLB postseason: WORLD SERIES, MIL leads 1-0 (G1: MIL 3-2, Oct 23,
  verified via press); G2 TONIGHT Sat Oct 24 8pm ET at MIL
  (Rasmussen vs Henderson per press); G3 Mon Oct 26 at TB; G4 Tue
  Oct 27 at TB; G5* Wed Oct 28 at TB; G6* Fri Oct 30 at MIL; G7* Sat
  Oct 31 at MIL. First-time champion guaranteed. H-014 anchor
  (0/66 stale-bid leg-days; both post-clinch eliminations delisted
  clean), H-015 anchor (TB day-1 + MIL day-3 momentum reads
  quota-blocked; Kalshi TB 27/28, MIL 72/73 after G1), H-016 anchor
  (Σ = 100.0c Oct 24), H-019 anchor (ALCS control sample CLOSED at 1
  read, Game 4 +1.58c; WS G1 pre-game read MISSED on quota; G2 also
  quota-blocked; S-012 REJECTED today), H-024 STALE, H-032 day-1
  (post-G1 morning dev 0.0c both legs — venues repriced identically),
  H-038 anchor (today's reads are the clean pre-G2 baseline for both
  venues: Kalshi 72.5/27.5, PMUS 72.5/27.5).
- NBA 2026-27: opening week continues — H-017 anchor (day-10 Σ =
  105.5c Oct 24, THIRD day outside the 98–102c band; window through
  Oct 26), H-025 anchor (Kalshi-vs-PMUS cross-venue premium; S-010's
  PMUS NBA-champion slug STILL unresolvable — /v1/events flakes too;
  trial window LAST DAY Oct 25).

## Econ / Fed (curated, verified 2026-10-23)

- Oct 27–28: FOMC meeting, decision Oct 28 2pm ET + press conference
  2:30pm ET (CONFIRMED 2026-10-21 via web search; no SEP/dot plot at this
  meeting). Funds rate 3.75–4.00% since Sep 16, 2026. Fed blackout
  DAY 8 (Oct 17–27 — VERIFIED 2026-10-15, S-011
  results/fomc_calendar.json). Blackout day-8 read: H25 6/7 (mid 6.5c),
  H0 92/93 (spreads still 1.0c — H-018); H-029 day-5: H25 YES-bid size
  19,130 (rebounded from 26), H0 67,500 (from 22,288) — quote churn,
  not uniform withdrawal. NOTE 2026-10-24: fedwatch_pull.py failed
  TWICE today (CME HTTP/2 resets) — no new settle; H-020 day-7 dev =
  +1.0c PROVISIONAL on the stale Oct 22 settle (hike 5.5%), cumulative
  +3.0c vs the Oct 17 baseline −2.0c (still OPPOSITE the predicted
  dovish drift). Flagged for the thesis-watch owner (T-010 territory).
  H-030 day-5: Kalshi H0 92.5c vs PMUS no-change 92.5c → dev 0.0c
  (mean |dev| 0.8c, trending toward the reject band).
  H-033 anchor: December-leg overreaction test, baseline Oct 27.
  H-037 day-1: Kalshi Dec-H0 22.5c vs PMUS Dec no-change 23.5c →
  dev −1.0c (mean |dev| 1.25c, neutral).
- Nov 18: FOMC minutes for the Oct 27–28 meeting (Fed calendar
  trackers; H-009 revival window)
- Nov 10: October CPI (BLS schedule, 8:30am ET — confirmed 2026-10-12)
- Dec 8–9: FOMC meeting (decision Dec 9 2pm ET; SEP + dot plot)

## Politics (curated, verified 2026-10-23)

- Nov 3: US midterm elections, 10 days out (Senate/House control;
  T-001/T-002 anchor; H-026 day-6: B45 premium −4.74c (worst print
  yet), A57 −0.96c — panel means B45 −3.21c, A57 −0.51c, against the
  lottery story; H-027 day-5: violation +0.5c (mean |violation|
  0.42c) — a half-cent touch, not a break; H-028 day-5: House PMUS
  flat (no House trigger yet), Senate PMUS +3.0c move noted as
  context; H-035 day-2: Kalshi vs PMUS seats legs mean |dev| 1.14c,
  panel mean 1.21c, neutral; H-036 day-1: Kalshi seats ladder
  Σ = 104.0c — 4.0c above 100, second day outside the reject band;
  H-039 anchor (new): House seats buckets vs thresholds, panel
  starts Oct 25)

## Awards / film (curated, verified 2026-10-23)

- CLOSED Oct 18: 70th BFI London Film Festival — H-003 (b)
  festival-close read fired Oct 18: 12/14 mapped gala legs UNCHANGED;
  Artificial the only mover (gained a 1c YES bid). The (a)→(b) buzz
  read is essentially flat — against phase 1. Next reads (c) wide
  release, (d) +14d.
- Oct 26 – Nov 4: 39th Tokyo International Film Festival (2 days out;
  gala includes Behemoth!, Fjord, Wild Horse Nine — three of H-003's
  mapped LFF films; phase-1b note only, phase 1 printed flat —
  NOT a new hypothesis per the learnings constraint)

## How to add one

Vinny: just say "add X on <date>" in chat. Or drop a link and I'll date it.
Daily cron: verify curated dates are still current; extend the window; drop
past events.

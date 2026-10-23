# Catalyst feed — upcoming events hypotheses anchor to

4-week window. Sports auto-pull via `catalysts.py` (Odds API /events, free).
Curated entries (econ, awards, ...) refreshed by the daily hypothesis cron
via web search. Hypotheses in hypotheses.md must name a catalyst from here
(or add one with a verified date).

## Sports (auto)

`catalysts.py` ran fine today (2026-10-23) — the /events endpoint is free,
only /odds is quota-blocked (500/500 used, 0 remaining).

- NFL: Week 8 slate Sun Oct 25 (13 games): PIT@NO 6:30am PT, SF@ATL,
  CIN@BAL, TB@CAR, CLE@TEN, NYG@HOU, IND@MIN, MIA@NYJ 10am PT,
  DEN@ARI, GB@DET, LAR@LV 1:25pm PT; MNF Oct 26 KC@SEA 5:20pm PT;
  Oct 27 DAL@PHI 5:15pm PT. TNF Oct 22 NE@CHI played last night.
  Divisionals in window: CIN@BAL, TB@CAR, GB@DET, MIA@NYJ (Oct 25 —
  H-006 anchor; Oct 21 interim gap +0.11c mean / +0.47c median, far
  below the ≥+2c bar; div sample 14/15). DATA FREEZE: the 2h watch's
  NFL snapshots stopped Oct 18 23:18Z (quota) — the Oct 25 slate and
  MNF reads only land if quota resets before Oct 24–25; otherwise the
  verdict uses the frozen Oct 18 panel. Window closes Oct 26; verdict
  after. H-034 anchor (re-anchored today: TNF dropped, Week 8 slate
  is the sample; 13/13 Gamma per-game slugs resolve).
- WTA Ningbo Open: through Oct 25. 2 upcoming matches in today's /events
  pull (QFs): Bouzkova @ Fernandez 07:00Z, Shnaider @ Rybakina 09:30Z
  (both Oct 24). H-031 anchor (day-3: Chinese-player matches n=0,
  INCONCLUSIVE trajectory; control mean |dev| 1.25c on today's
  Fernandez/Bouzkova QF — venues agree within noise).
  H-001 volume continues via Ningbo once quota returns. ATP Almaty
  also in the window.
- MLB postseason: WORLD SERIES: MIL vs TB, Game 1 TONIGHT Fri Oct 23
  8pm ET at MIL (Brewers host; best record 103-59); G2 Sat Oct 24 at
  MIL; G3 Mon Oct 26 at TB; G4 Tue Oct 27 at TB; G5* Wed Oct 28 at TB;
  G6* Fri Oct 30 at MIL; G7* Sat Oct 31 at MIL. First-time champion
  guaranteed. H-014 anchor (0/60 stale-bid leg-days; both post-clinch
  eliminations delisted clean), H-015 anchor (TB day-1 + MIL day-3
  momentum reads quota-blocked; Kalshi TB 36/36, MIL 64/65), H-016
  anchor (Σ = 100.5c Oct 23), H-019 anchor (ALCS control sample CLOSED
  at 1 read, Game 4 +1.58c; WS-game sample starts G1 tonight —
  S-012 paid pull quota-blocked), H-024 STALE (Game 1 pre-game read
  quota-blocked), H-032 anchor (Kalshi-vs-PMUS post-game-morning gaps,
  starts Oct 24).
- NBA 2026-27: opening week continues — H-017 anchor (day-9 Σ =
  103.5c Oct 23, second day outside the 98–102c band), H-025 anchor
  (Kalshi-vs-PMUS cross-venue premium; S-010's PMUS NBA-champion slug
  STILL unresolvable — trial window to Oct 25).

## Econ / Fed (curated, verified 2026-10-23)

- Oct 27–28: FOMC meeting, decision Oct 28 2pm ET + press conference
  2:30pm ET (CONFIRMED 2026-10-21 via web search; no SEP/dot plot at this
  meeting). Funds rate 3.75–4.00% since Sep 16, 2026. Fed blackout
  DAY 7 (Oct 17–27 — VERIFIED 2026-10-15, S-011
  results/fomc_calendar.json). Blackout day-7 read: H25 7/8 (mid 7.5c),
  H0 91/92 (spreads still 1.0c — H-018); H-029 day-4: H25 YES-bid size
  collapsed to 26 contracts (from 31,624), H0 to 22,288 (from 84,257).
  NOTE 2026-10-23: FedWatch FINALLY repriced — trade_date Oct 22:
  hike 5.5% (was 15.5%), hold 94.5% — H-020 day-6 dev = +2.0c vs the
  Oct 17 baseline −2.0c (cumulative +4.0c, OPPOSITE the predicted
  dovish drift; Kalshi now prices the hike ABOVE FedWatch). Flagged
  for the thesis-watch owner (T-010 territory).
  H-030 day-4: Kalshi H0 91.5c vs PMUS no-change 92.5c → −1.0c
  (mean |dev| 1.0c, neutral).
  H-033 anchor: December-leg overreaction test, baseline Oct 27.
  H-037 anchor (new): Kalshi Dec-H0 (24.0c) vs PMUS Dec no-change
  (25.5c) — day-0 dev −1.5c, panel starts Oct 24.
- Nov 18: FOMC minutes for the Oct 27–28 meeting (Fed calendar
  trackers; H-009 revival window)
- Nov 10: October CPI (BLS schedule, 8:30am ET — confirmed 2026-10-12)
- Dec 8–9: FOMC meeting (decision Dec 9 2pm ET; SEP + dot plot)

## Politics (curated, verified 2026-10-23)

- Nov 3: US midterm elections, 11 days out (Senate/House control;
  T-001/T-002 anchor; H-026 day-5: B45 premium −2.96c, A57 −0.43c —
  against the lottery story; H-027 day-4: violation 0.0c (mean
  |violation| 0.4c) — the Oct 21 +2.0c print reverted; H-028 day-4:
  Kalshi vs PMUS within ~1.5c, no ≥2c PMUS-move day yet; H-035 day-1:
  Kalshi vs PMUS seats legs mean |dev| 1.29c, neutral; H-036 day-0:
  Kalshi seats ladder Σ = 105.5c — 5.5c above 100, outside the
  reject band)

## Awards / film (curated, verified 2026-10-23)

- CLOSED Oct 18: 70th BFI London Film Festival — H-003 (b)
  festival-close read fired Oct 18: 12/14 mapped gala legs UNCHANGED;
  Artificial the only mover (gained a 1c YES bid). The (a)→(b) buzz
  read is essentially flat — against phase 1. Next reads (c) wide
  release, (d) +14d.
- Oct 26 – Nov 4: 39th Tokyo International Film Festival (3 days out;
  gala includes Behemoth!, Fjord, Wild Horse Nine — three of H-003's
  mapped LFF films; phase-1b note only, phase 1 printed flat)

## How to add one

Vinny: just say "add X on <date>" in chat. Or drop a link and I'll date it.
Daily cron: verify curated dates are still current; extend the window; drop
past events.

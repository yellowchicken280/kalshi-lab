# Catalyst feed — upcoming events hypotheses anchor to

4-week window. Sports auto-pull via `catalysts.py` (Odds API /events, free).
Curated entries (econ, awards, ...) refreshed by the daily hypothesis cron
via web search. Hypotheses in hypotheses.md must name a catalyst from here
(or add one with a verified date).

## Sports (auto)

`catalysts.py` ran fine today (2026-10-22) — the /events endpoint is free,
only /odds is quota-blocked (500/500 used, 0 remaining).

- NFL: TNF Oct 22 NE@CHI 5:15pm PT (NOT divisional — AFC East vs NFC North);
  Oct 25 slate: PIT@NO 9:30am PT, SF@ATL, CIN@BAL, TB@CAR, CLE@TEN,
  NYG@HOU, IND@MIN 10am PT, MIA@NYJ 1:05pm PT, DEN@ARI, GB@DET, LAR@LV
  1:25pm PT; MNF Oct 26 KC@SEA 5:20pm PT; Oct 27 DAL@PHI 5:15pm PT.
  Divisionals in window: CIN@BAL, TB@CAR, GB@DET, MIA@NYJ (Oct 25 —
  H-006 anchor; Oct 21 interim gap +0.11c mean / +0.47c median, far
  below the ≥+2c bar; div sample 14/15). DATA FREEZE: the 2h watch's
  NFL snapshots stopped Oct 18 23:18Z (quota) — the Oct 25 slate and
  MNF reads only land if quota resets before Oct 24–25; otherwise the
  verdict uses the frozen Oct 18 panel. Window closes Oct 26; verdict
  after.
- WTA Ningbo Open: through Oct 25. 4 upcoming matches in today's /events
  pull (all Oct 23): Bouzkova @ Bejlek 05:00Z, Alexandrova @ Fernandez
  06:30Z, Shnaider @ Jovic 08:00Z, Kawa @ Rybakina 11:00Z.
  H-031 anchor (day-2: Chinese-player matches n=0, INCONCLUSIVE
  trajectory; control mean |dev| 0.88c — venues agree).
  H-001 volume continues via Ningbo once quota returns. ATP Almaty
  also in the window.
- MLB postseason (verified 2026-10-20 via press): WORLD SERIES: MIL vs
  TB, Game 1 Fri Oct 23 8pm ET at MIL (Brewers host; best record
  103-59); G2 Sat Oct 24 at MIL; G3 Mon Oct 26 at TB; G4 Tue Oct 27
  at TB; G5* Wed Oct 28 at TB; G6* Fri Oct 30 at MIL; G7* Sat Oct 31
  at MIL. First-time champion guaranteed. H-014 anchor (0/49
  stale-bid leg-days; both post-clinch eliminations delisted clean),
  H-015 anchor (TB day-1 + MIL day-3 momentum reads quota-blocked;
  Kalshi TB 36/37, MIL 63/64), H-016 anchor (Σ = 100.0c Oct 21),
  H-019 anchor (ALCS control sample CLOSED at 1 read, Game 4 +1.58c;
  WS-game sample starts G1 Oct 23 — S-012 paid pull rides the quota
  reset), H-024 anchor (WS Game 1 rest-vs-rust read fires Oct 23
  morning), H-032 anchor (Kalshi-vs-PMUS post-game-morning gaps,
  starts Oct 24).
- NBA 2026-27: opening night PLAYED Oct 20 (tripleheader done) —
  H-017 anchor (day-7 Σ = 102.0c Oct 21), H-025 anchor (Kalshi-vs-PMUS
  cross-venue premium; S-010's PMUS NBA-champion slug STILL
  unresolvable — PMUS gateway enumeration flaking; the international
  gamma slug nba-2027-champion resolves but is the wrong venue for
  the PMUS-specific test).

## Econ / Fed (curated, verified 2026-10-21)

- Oct 27–28: FOMC meeting, decision Oct 28 2pm ET + press conference
  2:30pm ET (CONFIRMED today via web search; no SEP/dot plot at this
  meeting). Funds rate 3.75–4.00% since Sep 16, 2026. Fed blackout
  DAY 5 (Oct 17–27 — VERIFIED 2026-10-15, S-011
  results/fomc_calendar.json). Blackout day-6 read: H25 7/8 (mid 7.5c),
  H0 92/93 (spreads still 1.0c — H-018); H-029 size baseline day-3:
  H25 31,624 / H0 84,257 contracts top-of-book YES-bid. NOTE 2026-10-22:
  H25 collapsed 12.5c → 7.5c overnight (H0 87.5 → 92.5) — a ~5c
  repricing of October hike odds; FedWatch side stale (trade_date Oct 16
  settle; fedwatch_pull.py hit CME HTTP/2 flakiness today, FRED was down
  Oct 21). H-020 day-5 dev ≈ −8.0c vs the Oct 17 baseline −2.0c
  (provisional on the stale FedWatch). Flagged for the thesis-watch
  owner (T-010 territory).
  H-030 day-2: Kalshi H0 87.5c vs PMUS no-change 88.5c → −1.0c.
  H-033 anchor: December-leg overreaction test, baseline Oct 27.
- Nov 18: FOMC minutes for the Oct 27–28 meeting (Fed calendar
  trackers; H-009 revival window)
- Nov 10: October CPI (BLS schedule, 8:30am ET — confirmed 2026-10-12)
- Dec 8–9: FOMC meeting (decision Dec 9 2pm ET; SEP + dot plot)

## Politics (curated)

- Nov 3: US midterm elections, 13 days out (Senate/House control;
  T-001/T-002 anchor; H-026 day-3: B45 premium −3.23c, A57 −0.19c —
  against the lottery story; H-027 day-2: FIRST violation +2.0c,
  control 34.5c above the ladder interval [22.0, 32.5]; H-028 day-2:
  Kalshi vs PMUS within ~1.5c, no ≥2c PMUS-move day yet)

## Awards / film (curated, verified 2026-10-18)

- CLOSED Oct 18: 70th BFI London Film Festival — H-003 (b)
  festival-close read fired Oct 18: 12/14 mapped gala legs UNCHANGED;
  Artificial the only mover (gained a 1c YES bid). The (a)→(b) buzz
  read is essentially flat — against phase 1. Next reads (c) wide
  release, (d) +14d.
- Oct 26 – Nov 4: 39th Tokyo International Film Festival (10 days;
  gala includes Behemoth!, Fjord, Wild Horse Nine — three of H-003's
  mapped LFF films; phase-1b note only, phase 1 printed flat)

## How to add one

Vinny: just say "add X on <date>" in chat. Or drop a link and I'll date it.
Daily cron: verify curated dates are still current; extend the window; drop
past events.

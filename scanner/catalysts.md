# Catalyst feed — upcoming events hypotheses anchor to

4-week window. Sports auto-pull via `catalysts.py` (Odds API /events, free).
Curated entries (econ, awards, ...) refreshed by the daily hypothesis cron
via web search. Hypotheses in hypotheses.md must name a catalyst from here
(or add one with a verified date).

## Sports (auto)

Run `../.venv/bin/python catalysts.py` for the full list. Headliners
(pulled 2026-10-17):

- NFL: Oct 18 slate (HOU@JAX London 6:30am PT; CHI@ATL, BAL@CLE,
  CAR@PHI, TEN@IND, NYJ@NE, NO@NYG, PIT@TB 10am PT; ARI@LAR 1:05pm
  PT; BUF@LV, LAC@KC 1:25pm PT; SNF DAL@GB 5:20pm PT); MNF Oct 19
  WAS@SF 5:15pm PT; Week 7 TNF Oct 22 NE@CHI; Oct 25 slate.
  Divisionals: NYJ@NE, TEN@IND, LAC@KC, ARI@LAR, BAL@CLE, HOU@JAX
  (Oct 18) — H-006 anchor (Oct 18 divisionals kick tomorrow; interim
  gap +0.60c mean, below the ≥+2c bar).
  TNF Oct 15 SEA@DEN is played — dropped.
- ATP Shanghai Masters: singles final Sun Oct 18 (winners of today's
  SFs: Zverev vs Davidovich Fokina 08:30Z, Medvedev vs Jodar 11:00Z)
  — H-001 volume (tennis snapshot +4 legs today, 14 snapshots total;
  tour-level volume dries up after the finals)
- WTA Wuhan Open: semifinals today Oct 17 — Ostapenko vs Kartal
  09:00Z, Chwalinska vs Swiatek 10:30Z; final ~Oct 19 — H-001 volume
- MLB postseason (verified 2026-10-17 via press): ALCS Game 4 (Oct 16)
  RAINED OUT — rescheduled Sat Oct 17 8pm ET, Game 5 Sun Oct 18 5pm ET
  (both at CLE); G6 Mon Oct 19 / G7 Tue Oct 20 at TB if needed. CLE
  leads TB 2-1. Brewers swept the Dodgers Oct 15 — first pennant since
  1982, WS berth (idle 8 days by Game 1). World Series Game 1 Fri Oct 23
  (Brewers host; best record 103-59), Game 7 Sat Oct 31 if needed —
  H-014 anchor (no new eliminations; 0/26 stale-bid leg-days), H-015
  anchor (MIL day-1 dev +3.65c; day-3 decay read due Oct 19; AL clinch
  watch continues), H-016 anchor (Σ = 100.5c Oct 17), H-019 anchor
  (day-1 ALCS Game 4 read: TB dev +1.58c vs books — control game),
  H-024 anchor (new: WS Game 1 rest-vs-rust on the MIL leg)
- NBA 2026-27 opening night: Tue Oct 20 tripleheader — Celtics @
  Pistons 3pm ET, 76ers @ Knicks 7pm ET, Thunder @ Spurs 9:30pm ET
  (NBC/Peacock) — H-017 anchor (day-3 Σ = 98.5c on Oct 17); all three
  games' KXNBAGAME legs verified listed 2026-10-17

## Econ / Fed (curated, verified 2026-10-17)

- RESOLVED Oct 14 — September CPI: 0.59% m/m, 3.7% y/y (BLS API
  CUUR0000SA0, via S-006). H-005/H-008/H-012/H-013 all reached
  verdicts Oct 14 (all REJECTED).
- Oct 27–28: FOMC meeting, decision Oct 28 2pm ET + press conference
  (KXFEDDECISION-26OCT legs: H26/H25/H0/C25/C26, verified 2026-10-07;
  FedWatch via S-003). Fed blackout STARTED TODAY Oct 17, runs through
  Oct 27 — VERIFIED 2026-10-15 (S-011 results/fomc_calendar.json).
  Blackout day-1 read: H25 13/14, H0 86/87 (spreads still 1.0c —
  H-018); FedWatch Oct-28 hike prob 15.5% (trade_date Oct 16 settle),
  Kalshi H25 mid 13.5c → dev −2.0c (H-020 baseline). Funds rate
  3.75–4.00% since Sep 16, 2026 (Chair: Kevin Warsh).
- Nov 18: FOMC minutes for the Oct 27–28 meeting (Fed calendar
  trackers; H-009 revival window)
- Nov 10: October CPI (BLS schedule, 8:30am ET — confirmed 2026-10-12)
- Dec 8–9: FOMC meeting (decision Dec 9 2pm ET; SEP + dot plot)

## Politics (curated)

- Nov 3: US midterm elections (Senate/House control; T-001/T-002 anchor)

## Awards / film (curated, verified 2026-10-09)

- Oct 7–18: 70th BFI London Film Festival (day 11 of 12, closes
  tomorrow Oct 18; H-003 anchor — baseline captured Oct 6, (b)
  festival-close read fires Oct 18)
- Oct 26 – Nov 4: 39th Tokyo International Film Festival (CONFIRMED)

## How to add one

Vinny: just say "add X on <date>" in chat. Or drop a link and I'll date it.
Daily cron: verify curated dates are still current; extend the window; drop
past events.

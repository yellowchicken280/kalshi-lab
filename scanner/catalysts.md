# Catalyst feed — upcoming events hypotheses anchor to

4-week window. Sports auto-pull via `catalysts.py` (Odds API /events, free).
Curated entries (econ, awards, ...) refreshed by the daily hypothesis cron
via web search. Hypotheses in hypotheses.md must name a catalyst from here
(or add one with a verified date).

## Sports (auto)

Run `../.venv/bin/python catalysts.py` for the full list. Headliners
(pulled 2026-10-16; the Odds API was flaky this morning — /sports took
4 tries, NFL /events needed a retry loop):

- NFL: Oct 18 slate (HOU@JAX London 6:30am PT; CHI@ATL, BAL@CLE,
  CAR@PHI, TEN@IND, NYJ@NE, NO@NYG, PIT@TB 10am PT; ARI@LAR 1:05pm
  PT; BUF@LV, LAC@KC 1:25pm PT; SNF DAL@GB 5:20pm PT); MNF Oct 19
  WAS@SF 5:15pm PT; Week 7 TNF Oct 22 NE@CHI; Oct 25 slate.
  Divisionals: NYJ@NE, TEN@IND, LAC@KC, ARI@LAR, BAL@CLE, HOU@JAX
  (Oct 18) — H-006 anchor (Week 6 divisionals CHI@GB, HOU@TEN played
  Oct 11; NYG@WAS and HOU@JAX have no rows in the CLV tracker).
  TNF Oct 15 SEA@DEN is played — dropped.
- ATP Shanghai Masters: semifinals Sat Oct 17 — Zverev vs
  Davidovich Fokina 08:30Z, Medvedev vs Jodar 11:00Z; singles final
  Sun Oct 18 — H-001 volume (tennis snapshot +8 legs today,
  13 snapshots total)
- WTA Wuhan Open: semifinals Oct 17 — Ostapenko vs Kartal 09:00Z,
  Chwalinska vs Swiatek 10:30Z; final ~Oct 19 — H-001 volume
- MLB postseason (verified 2026-10-16 via press): Brewers SWEPT the
  Dodgers 6-4 in NLCS Game 4 Oct 15 — first pennant since 1982, WS
  berth; ALCS CLE leads TB 2-1 (Game 3: CLE 3-2 Oct 15, moved up for
  weather). ALCS Game 4 tonight 6pm ET at CLE, Game 5 Sat Oct 17
  8pm ET, G6 Mon Oct 19 / G7 Tue Oct 20 if needed. World Series Game 1
  Fri Oct 23 (Brewers host; best record 103-59), Game 7 Sat Oct 31 if
  needed — H-014 anchor (LAD eliminated Oct 15: first post-clinch
  dead-leg read = empty book), H-015 anchor (MIL clinch → day-1 read
  fired today: dev +3.65c vs books), H-016 anchor (Σ = 100.0c Oct 16),
  H-019 anchor (new: WS game moneylines vs books)
- NBA 2026-27 opening night: Tue Oct 20 tripleheader — Celtics @
  Pistons 3pm ET, 76ers @ Knicks 7pm ET (Knicks championship ring
  night), Thunder @ Spurs 9:30pm ET (NBC/Peacock) — H-017 anchor
  (day-2 Σ = 97.5c on Oct 16)

## Econ / Fed (curated, verified 2026-10-16)

- RESOLVED Oct 14 — September CPI: 0.59% m/m, 3.7% y/y (BLS API
  CUUR0000SA0, via S-006). H-005/H-008/H-012/H-013 all reached
  verdicts Oct 14 (all REJECTED). NOTE 2026-10-16: KXFEDDECISION-26OCT
  H25 mid collapsed 27.5c → 12.5c overnight (H0 71.5 → 87.5) — ~15c
  repricing of October hike odds; flagged for the thesis-watch owner
  (T-010 territory).
- Oct 27–28: FOMC meeting, decision Oct 28 2pm ET + press conference
  (KXFEDDECISION-26OCT legs: H26/H25/H0/C25/C26, verified 2026-10-07;
  FedWatch via S-003). Fed blackout Oct 17–27 — VERIFIED 2026-10-15
  (blackout starts midnight Oct 17; S-011 results/fomc_calendar.json).
  Funds rate 3.75–4.00% since Sep 16, 2026 (Chair: Kevin Warsh).
- Nov 18: FOMC minutes for the Oct 27–28 meeting (Fed calendar
  trackers; H-009 revival window)
- Nov 10: October CPI (BLS schedule, 8:30am ET — confirmed 2026-10-12)
- Dec 8–9: FOMC meeting (decision Dec 9 2pm ET; SEP + dot plot)

## Politics (curated)

- Nov 3: US midterm elections (Senate/House control; T-001/T-002 anchor)

## Awards / film (curated, verified 2026-10-09)

- Oct 7–18: 70th BFI London Film Festival (day 9; H-003 anchor —
  baseline captured Oct 6, next read Oct 18)
- Oct 26 – Nov 4: 39th Tokyo International Film Festival (CONFIRMED)

## How to add one

Vinny: just say "add X on <date>" in chat. Or drop a link and I'll date it.
Daily cron: verify curated dates are still current; extend the window; drop
past events.

# Catalyst feed — upcoming events hypotheses anchor to

4-week window. Sports auto-pull via `catalysts.py` (Odds API /events, free).
Curated entries (econ, awards, ...) refreshed by the daily hypothesis cron
via web search. Hypotheses in hypotheses.md must name a catalyst from here
(or add one with a verified date).

## Sports (auto)

Run `../.venv/bin/python catalysts.py` for the full list. Headliners
(pulled 2026-10-18):

- NFL: Oct 18 slate TODAY (HOU@JAX London 6:30am PT kicked this
  morning; CHI@ATL, BAL@CLE, CAR@PHI, TEN@IND, NYJ@NE, NO@NYG,
  PIT@TB 10am PT; ARI@LAR 1:05pm PT; BUF@LV, LAC@KC 1:25pm PT;
  SNF DAL@GB 5:20pm PT); MNF Oct 19 WAS@SF 5:15pm PT; Week 7 TNF
  Oct 22 NE@CHI; Oct 25 slate.
  Divisionals: NYJ@NE, TEN@IND, LAC@KC, ARI@LAR, BAL@CLE (Oct 18 —
  H-006 anchor; interim gap +0.41c mean, below the ≥+2c bar;
  CORRECTION: NE@CHI is NOT divisional); HOU@JAX (London, kicked
  6:30am PT today) + NYG@WAS (Oct 11) have no tracker rows.
- ATP Shanghai Masters: singles final TODAY Sun Oct 18 — H-001 volume
  (today's snapshot +16 legs, 15 snapshots total; underdog mids still
  ~1.1c BELOW consensus, opposite of the hypothesis; <2h bucket
  still empty)
- WTA Wuhan Open: semifinals today Oct 17 — Ostapenko vs Kartal,
  Chwalinska vs Swiatek; final ~Oct 19 — H-001 volume
- WTA Ningbo Open: R1 starts Oct 19 (12 matches in today's Odds API
  /events pull) — H-001 volume continues after Shanghai/Wuhan
- MLB postseason (verified 2026-10-18 via press): ALCS TIED 2-2 — Rays
  won Game 4 7-3 last night (Aranda 3 hits, Caminero go-ahead double,
  Diaz 2-run 9th). Game 5 TODAY 5pm ET (Rasmussen vs Messick; both
  at CLE); G6 Mon Oct 19 / G7* Tue Oct 20 at TB. Brewers swept the
  Dodgers Oct 15 — first pennant since 1982 (idle 8 days by Game 1).
  World Series Game 1 Fri Oct 23 (Brewers host; best record 103-59),
  Game 7 Sat Oct 31 if needed — H-014 anchor (no new eliminations;
  0/31 stale-bid leg-days; TB 22/22, CLE 13/13 repriced on Game 4),
  H-015 anchor (no AL clinch; MIL day-3 decay read due Oct 19),
  H-016 anchor (Σ = 99.5c Oct 18), H-019 anchor (ALCS Game 5 Kalshi
  event UNLISTED at 8:48am PT — morning read pending, flagged for
  the 2h watch), H-024 anchor (WS Game 1 rest-vs-rust on MIL),
  H-026 anchor (RSENATESEATS-27 tail panel; day-0 baseline today)
- NBA 2026-27 opening night: Tue Oct 20 tripleheader — Celtics @
  Pistons 3pm ET, 76ers @ Knicks 7pm ET, Thunder @ Spurs 9:30pm ET
  (NBC/Peacock) — H-017 anchor (day-4 Σ = 97.5c Oct 18), H-025 anchor
  (new: Kalshi-vs-PMUS cross-venue premium; collection starts Oct 20;
  S-010 gateway integration blocked by gateway flakiness today,
  retrying)

## Econ / Fed (curated, verified 2026-10-18)

- RESOLVED Oct 14 — September CPI: 0.59% m/m, 3.7% y/y (BLS API
  CUUR0000SA0, via S-006). H-005/H-008/H-012/H-013 all reached
  verdicts Oct 14 (all REJECTED).
- Oct 27–28: FOMC meeting, decision Oct 28 2pm ET + press conference
  (KXFEDDECISION-26OCT legs: H26/H25/H0/C25/C26, verified 2026-10-07;
  FedWatch via S-003). Fed blackout DAY 2 (Oct 17–27 — VERIFIED
  2026-10-15, S-011 results/fomc_calendar.json). Blackout day-2 read:
  H25 12/13, H0 86/87 (spreads still 1.0c — H-018); FedWatch Oct-28
  hike prob 15.5% (trade_date Oct 16 settle, no weekend settle),
  Kalshi H25 mid 12.5c → dev −3.0c vs the Oct 17 baseline −2.0c
  (H-020 day-1, in the predicted direction). Funds rate 3.75–4.00%
  since Sep 16, 2026 (Chair: Kevin Warsh).
- Nov 18: FOMC minutes for the Oct 27–28 meeting (Fed calendar
  trackers; H-009 revival window)
- Nov 10: October CPI (BLS schedule, 8:30am ET — confirmed 2026-10-12)
- Dec 8–9: FOMC meeting (decision Dec 9 2pm ET; SEP + dot plot)

## Politics (curated)

- Nov 3: US midterm elections (Senate/House control; T-001/T-002 anchor;
  H-026 anchor — Senate tail-lottery panel starts Oct 19)

## Awards / film (curated, verified 2026-10-18)

- CLOSED TODAY Oct 18: 70th BFI London Film Festival — H-003 (b)
  festival-close read FIRED today (STALLED flag cleared): 12/14
  mapped gala legs UNCHANGED (no YES bid, 1c ask wall intact);
  Artificial the only mover (gained a 1c YES bid); Debut faded
  slightly. The (a)→(b) buzz read is essentially flat — against
  phase 1 of the hypothesis. NOTE: the first version of the read
  script had an orderbook-indexing bug that faked a uniform +9c ask
  repricing; caught by the Argon code review and corrected before
  commit. Next reads (c) wide release, (d) +14d
- Oct 26 – Nov 4: 39th Tokyo International Film Festival (CONFIRMED)

## How to add one

Vinny: just say "add X on <date>" in chat. Or drop a link and I'll date it.
Daily cron: verify curated dates are still current; extend the window; drop
past events.

# Catalyst feed — upcoming events hypotheses anchor to

4-week window. Sports auto-pull via `catalysts.py` (Odds API /events, free).
Curated entries (econ, awards, ...) refreshed by the daily hypothesis cron
via web search. Hypotheses in hypotheses.md must name a catalyst from here
(or add one with a verified date).

## Sports (auto)

Run `../.venv/bin/python catalysts.py` for the full list. Headliners
(pulled 2026-10-15):

- NFL: TNF tonight Oct 15 SEA@DEN 5:15pm PT (Oct 16 00:15Z); Oct 18
  slate (JAX@HOU London 6:30am PT; CHI@ATL, BAL@CLE, CAR@PHI, TEN@IND,
  NYJ@NE, NO@NYG, PIT@TB 10am PT; ARI@LAR 1:05pm PT; BUF@LV,
  LAC@KC 1:25pm PT; SNF DAL@GB 5:20pm PT); MNF Oct 19 WAS@SF
  5:15pm PT; Week 7 TNF Oct 22 NE@CHI; Oct 25 slate. Divisionals:
  NYJ@NE, TEN@IND, LAC@KC, ARI@LAR, BAL@CLE, HOU@JAX (Oct 18) —
  H-006 anchor (Week 6 divisionals CHI@GB, HOU@TEN played Oct 11;
  NYG@WAS and HOU@JAX have no rows in the CLV tracker)
- ATP Shanghai Masters: Zverev beat de Minaur 6-4 6-4 (QF, Oct 15);
  Davidovich Fokina d. Gea 4-1 RET (QF, Oct 15); semifinals
  Zverev vs Davidovich Fokina; Friday QFs Jódar vs Ruud,
  Medvedev vs Paul (Oct 16); singles final Sun Oct 18 — H-001 volume
  (tennis snapshot +10 legs today, 12 snapshots total)
- WTA Wuhan Open: R2 Oct 15–16 (Oct 16: Ostapenko vs Shnaider,
  Kartal vs Svitolina, Sakkari vs Chwalinska), final ~Oct 19 —
  H-001 volume
- MLB postseason (verified 2026-10-15 via press): NLCS MIL leads 3-0
  (6-2 Game 3 win Oct 14; Game 4 tonight at LAD, 8pm ET); ALCS 1-1
  (Game 3 today at CLE, 1pm ET, moved up for weather). World Series
  Game 1 Fri Oct 23, Game 7 Sat Oct 31 if needed — H-014 dead-leg
  anchor (0/16 stale bids so far), H-015 pennant-momentum anchor
  (day-after-clinch read fires the morning after a clinch — possibly
  Oct 16 if the Brewers win tonight), H-016 adding-up anchor
  (Σ = 100.5c on Oct 15)
- NBA 2026-27 opening night: Tue Oct 20 tripleheader, VERIFIED
  2026-10-15 — Celtics @ Pistons 3pm ET, 76ers @ Knicks 7pm ET
  (Knicks championship ring night), Thunder @ Spurs 9:30pm ET
  (NBC/Peacock) — H-017 anchor (day-1 Σ = 98.5c on Oct 15)

## Econ / Fed (curated, verified 2026-10-15)

- RELEASED Oct 14 — September CPI: 0.59% m/m, 3.7% y/y (BLS API
  CUUR0000SA0, pulled via S-006; core 0.3% m/m, 2.6% y/y per press
  reports). Hot vs consensus: the Oct 28 hike prob jumped to 33.2%
  (FedWatch trade_date 2026-10-14, via S-003). H-005/H-008/H-012/H-013
  all reached verdicts Oct 14 (all REJECTED).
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

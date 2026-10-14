# Catalyst feed — upcoming events hypotheses anchor to

4-week window. Sports auto-pull via `catalysts.py` (Odds API /events, free).
Curated entries (econ, awards, ...) refreshed by the daily hypothesis cron
via web search. Hypotheses in hypotheses.md must name a catalyst from here
(or add one with a verified date).

## Sports (auto)

Run `../.venv/bin/python catalysts.py` for the full list. Headliners
(pulled 2026-10-14):

- NFL: TNF Oct 15 SEA@DEN 5:15pm PT (Oct 16 00:15Z); Oct 18 slate
  (JAX@HOU London 6:30am PT; CHI@ATL, BAL@CLE, CAR@PHI, TEN@IND,
  NYJ@NE, NO@NYG, PIT@TB 10am PT; ARI@LAR 1:05pm PT, BUF@LV,
  LAC@KC 1:25pm PT; SNF DAL@GB 5:20pm PT); MNF Oct 19 WAS@SF
  5:15pm PT; Week 7 TNF Oct 22 NE@CHI; Oct 25 slate. Divisionals:
  NYJ@NE, TEN@IND, LAC@KC, ARI@LAR, BAL@CLE, HOU@JAX (Oct 18) —
  H-006 anchor (Week 6 divisionals CHI@GB, HOU@TEN, NYG@WAS played
  Oct 11; NYG@WAS and HOU@JAX have no rows in the CLV tracker)
- ATP Shanghai Masters: quarterfinals Oct 14–15 (de Minaur vs
  Zverev Oct 15, Davidovich Fokina vs Gea Oct 15, Ruud vs Jodar and
  Paul vs Medvedev Oct 16), singles final Sun Oct 18 — H-001 volume
  (tennis snapshot +12 legs today, 11 snapshots total)
- WTA Wuhan Open: R1/R2 Oct 15 (7 upcoming legs in the feed:
  Shnaider-Muchova, Sakkari-Pohankova, Chwalinska-Jovic,
  Svitolina-Guo, Kartal-Paolini, Swiatek-Krueger, Tjen-Li),
  final ~Oct 19 — H-001 volume
- MLB postseason: not in today's auto-pull (no baseball section —
  postseason games may live under a separate Odds API sport key;
  verified separately: NLCS Oct 11–19 Dodgers vs Brewers, ALCS
  Oct 12–20 Guardians vs Rays; both series underway, no clinch yet),
  World Series Oct 23–31 (Kalshi KXMLB-26 legs — H-014 dead-leg
  anchor, H-015 pennant-momentum anchor, H-016 adding-up anchor)
- NBA 2026-27 opening night: Tue Oct 20 tripleheader (Kalshi KXNBA
  series currently lists only the champion-futures event KXNBA-27)

## Econ / Fed (curated, verified 2026-10-14)

- RELEASED TODAY — September CPI: 0.59% m/m, 3.7% y/y (BLS API
  CUUR0000SA0, pulled via S-006; core 0.3% m/m, 2.6% y/y per press
  reports). Hot vs consensus: rate-hike bets at the Oct 28 meeting
  jumped after the print (futures ~49% hold vs 19% before, per Reuters).
  H-005/H-008/H-012/H-013 all reached verdicts today (all REJECTED).
- Oct 27–28: FOMC meeting, decision Oct 28 2pm ET + press conference
  (KXFEDDECISION-26OCT legs: H26/H25/H0/C25/C26, verified 2026-10-07;
  FedWatch via S-003). Fed blackout starts ~Oct 17. Funds rate
  3.75–4.00% since Sep 16, 2026 (Chair: Kevin Warsh).
- Nov 18: FOMC minutes for the Oct 27–28 meeting (CONFIRMED — Fed calendar
  trackers; H-009 revival window)
- Nov 10: October CPI (BLS schedule, 8:30am ET — confirmed 2026-10-12)
- Dec 8–9: FOMC meeting (decision Dec 9 2pm ET; SEP + dot plot)

## Politics (curated)

- Nov 3: US midterm elections (Senate/House control; T-001/T-002 anchor)

## Awards / film (curated, verified 2026-10-09)

- Oct 7–18: 70th BFI London Film Festival (day 7; H-003 anchor —
  baseline captured Oct 6, next read Oct 18)
- Oct 26 – Nov 4: 39th Tokyo International Film Festival (CONFIRMED)

## How to add one

Vinny: just say "add X on <date>" in chat. Or drop a link and I'll date it.
Daily cron: verify curated dates are still current; extend the window; drop
past events.

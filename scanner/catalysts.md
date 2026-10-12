# Catalyst feed — upcoming events hypotheses anchor to

4-week window. Sports auto-pull via `catalysts.py` (Odds API /events, free).
Curated entries (econ, awards, ...) refreshed by the daily hypothesis cron
via web search. Hypotheses in hypotheses.md must name a catalyst from here
(or add one with a verified date).

## Sports (auto)

Run `../.venv/bin/python catalysts.py` for the full list. Headliners
(pulled 2026-10-12 — curl direct; catalysts.py hit 4× Odds API
IncompleteRead flakiness today):

- NFL: MNF tonight Oct 12 BUF@LAR 5:15pm PT; TNF Oct 15 SEA@DEN 5:15pm
  PT; Oct 18 slate (JAX@HOU London 6:30am PT; CHI@ATL, BAL@CLE,
  TEN@IND, NYJ@NE, NO@NYG, PIT@TB, PHI@CAR 10am PT; ARI@LAR,
  BUF@LV, LAC@KC 1:25pm PT; SNF DAL@GB 5:20pm PT); MNF Oct 19 WAS@SF
  5:15pm PT. Divisionals: NYJ@NE, TEN@IND, LAC@KC, ARI@LAR, BAL@CLE,
  HOU@JAX (Oct 18) — H-006 anchor (Week 6 divisionals CHI@GB, HOU@TEN,
  NYG@WAS played Oct 11; NYG@WAS has no Kalshi market in the tracker)
- ATP Shanghai Masters: R4 Oct 12, singles final Sun Oct 18 —
  H-001 volume (tennis snapshot +14 legs today, 9 snapshots total)
- WTA Wuhan Open: R1 Oct 12–13, final ~Oct 19 — H-001 volume
- MLB postseason: NLCS Oct 11–19 (Dodgers vs Brewers), ALCS Oct 12–20
  (Guardians vs Rays; ALDS: Rays swept NYY Oct 7, Guardians took CWS
  in Game 5 Oct 10; NLDS: Dodgers took ATL Oct 7, Brewers took SD Oct 7 —
  verified 2026-10-12), World Series Oct 23–31 (Kalshi KXMLB-26 legs —
  H-014 dead-leg anchor, H-015 pennant-momentum anchor)
- NBA 2026-27 opening night: Tue Oct 20 tripleheader (carried from
  2026-10-11 pull; Kalshi KXNBA series currently lists only the
  champion-futures event KXNBA-27)

## Econ / Fed (curated, verified 2026-10-12)

- Oct 14: September CPI (RE-CONFIRMED 2026-10-12 — BLS schedule trackers,
  8:30am ET; Nowflation consensus ~3.7% YoY; KXCPI-26SEP threshold legs;
  H-005 + H-008 + H-012 anchor)
- Oct 27–28: FOMC meeting, decision Oct 28 2pm ET + press conference
  (KXFEDDECISION-26OCT legs: H26/H25/H0/C25/C26, verified 2026-10-07;
  FedWatch via S-003)
- Nov 18: FOMC minutes for the Oct 27–28 meeting (CONFIRMED — Fed calendar
  trackers; H-009 revival window)
- Nov 10: October CPI (BLS schedule, 8:30am ET — confirmed 2026-10-12)
- Dec 8–9: FOMC meeting (decision Dec 9 2pm ET; SEP + dot plot)

## Politics (curated)

- Nov 3: US midterm elections (Senate/House control; T-001/T-002 anchor)

## Awards / film (curated, verified 2026-10-09)

- Oct 7–18: 70th BFI London Film Festival (day 5; H-003 anchor —
  baseline captured Oct 6, next read Oct 18)
- Oct 26 – Nov 4: 39th Tokyo International Film Festival (CONFIRMED)

## How to add one

Vinny: just say "add X on <date>" in chat. Or drop a link and I'll date it.
Daily cron: verify curated dates are still current; extend the window; drop
past events.

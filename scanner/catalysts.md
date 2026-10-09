# Catalyst feed — upcoming events hypotheses anchor to

4-week window. Sports auto-pull via `catalysts.py` (Odds API /events, free).
Curated entries (econ, awards, ...) refreshed by the daily hypothesis cron
via web search. Hypotheses in hypotheses.md must name a catalyst from here
(or add one with a verified date).

## Sports (auto)

Run `../.venv/bin/python catalysts.py` for the full list. Headliners
(pulled 2026-10-09):

- NFL Week 6: Sun Oct 11 — PHI@JAX 6:30am PT, then 10am-PT slate (CHI@GB,
  CIN@MIA, CLE@NYJ, HOU@TEN, IND@PIT, LV@NE, MIN@NO, NYG@WAS); 1pm slate
  (DEN@LAC, DET@ARI, SF@SEA); SNF Oct 11 BAL@ATL 5:20pm PT; MNF Oct 12
  BUF@LAR 5:15pm PT. Week 7: SEA@DEN Oct 16; Oct 18 slate incl. HOU@JAX,
  BAL@CLE, CAR@PHI, TEN@IND, NYJ@NE, NO@NYG, PIT@TB, ARI@LAR.
  TNF TB@DAL played Oct 8 (TB won). Divisionals: CHI@GB, HOU@TEN,
  NYG@WAS (Oct 11) — H-006 anchor
- ATP Shanghai Masters: R2 Oct 10 (Alcaraz, Medvedev, Zverev, Shelton,
  Tiafoe, FAA, Ruud, Fritz, Tsitsipas in action), R3 Oct 11 (Tiafoe–
  Davidovich Fokina, de Minaur, Bublik, Zverev, Shelton, Hurkacz),
  singles final Sun Oct 18 — H-001 volume
- WTA China Open: semifinals Oct 10 (Bartunkova–Andreeva, Mertens–Zheng)
- MLB postseason: NLCS Oct 11–19, ALCS Oct 12–20, World Series Oct 23–31
  (Kalshi KXMLB-26 legs; WS baseline snapshot in
  results/h10_ws_baseline.jsonl — unassigned to any hypothesis)
- NBA 2026-27 opening night: Tue Oct 20 tripleheader — Celtics@Pistons
  3pm ET, 76ers@Knicks 7pm ET (Knicks ring night), Thunder@Spurs 9:30pm
  ET; Kalshi KXNBA series currently lists only the champion-futures
  event (KXNBA-27)

## Econ / Fed (curated, verified 2026-10-09)

- Oct 14: September CPI (CONFIRMED — BLS calendar, 8:30am ET; KXCPI-26SEP
  threshold legs; H-005 + H-008 + H-012 anchor)
- Oct 27–28: FOMC meeting, decision Oct 28 2pm ET + press conference
  (KXFEDDECISION-26OCT legs: H26/H25/H0/C25/C26, verified 2026-10-07;
  FedWatch via S-003)
- Nov 18: FOMC minutes for the Oct 27–28 meeting (CONFIRMED — Fed calendar
  trackers; H-009 revival window)
- Nov 10: October CPI (BLS, 8:30am ET)
- Dec 8–9: FOMC meeting (decision Dec 9 2pm ET; SEP + dot plot)

## Politics (curated)

- Nov 3: US midterm elections (Senate/House control; T-001/T-002 anchor)

## Awards / film (curated, verified 2026-10-09)

- Oct 7–18: 70th BFI London Film Festival (day 3; H-003 anchor —
  baseline captured Oct 6, next read Oct 18)
- Oct 26 – Nov 4: 39th Tokyo International Film Festival (CONFIRMED)

## How to add one

Vinny: just say "add X on <date>" in chat. Or drop a link and I'll date it.
Daily cron: verify curated dates are still current; extend the window; drop
past events.

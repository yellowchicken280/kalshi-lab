# Catalyst feed — upcoming events hypotheses anchor to

4-week window. Sports auto-pull via `catalysts.py` (Odds API /events, free).
Curated entries (econ, awards, ...) refreshed by the daily hypothesis cron
via web search. Hypotheses in hypotheses.md must name a catalyst from here
(or add one with a verified date).

## Sports (auto)

Run `../.venv/bin/python catalysts.py` for the full list. Headliners
(pulled 2026-10-11):

- NFL Week 6: Sun Oct 11 — 10am-PT slate (CHI@GB, CIN@MIA, CLE@NYJ,
  HOU@TEN, IND@PIT, LV@NE, MIN@NO, NYG@WAS); 1pm slate (DEN@LAC,
  DET@ARI, SF@SEA); SNF BAL@ATL 5:20pm PT; MNF Oct 12 BUF@LAR 5:15pm
  PT. Week 7: TNF SEA@DEN Oct 16 5:15pm PT; Oct 18 slate (CHI@ATL,
  BAL@CLE, TEN@IND, NYJ@NE, NO@NYG 10am PT; ARI@LAR, BUF@LV, LAC@KC
  1pm PT); Oct 20 WAS@SF MNF. Divisionals: CHI@GB, HOU@TEN, NYG@WAS
  (Oct 11); HOU@JAX, NYJ@NE, TEN@IND, LAC@KC, ARI@LAR, BAL@CLE
  (Oct 16–18) — H-006 anchor
- ATP Shanghai Masters: R4 Oct 12 (Ruud, FAA, Lehecka, Fritz–Tsitsipas,
  Medvedev, Fils, Alcaraz, Paul, de Minaur, Bublik–Zverev, Mensik),
  singles final Sun Oct 18 — H-001 volume
- WTA Wuhan Open: R1 Oct 12–13 (Zheng, Paolini, Bencic, Shnaider in
  action); final ~Oct 19 — H-001 volume
- MLB postseason: NLCS Oct 11–19 (Dodgers vs Brewers, Game 1 today
  5pm PT), ALCS Oct 12–20 (Guardians vs Rays), World Series Oct 23–31
  (Kalshi KXMLB-26 legs; WS baseline snapshot in
  results/h10_ws_baseline.jsonl — H-014 dead-leg anchor)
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

- Oct 7–18: 70th BFI London Film Festival (day 5; H-003 anchor —
  baseline captured Oct 6, next read Oct 18)
- Oct 26 – Nov 4: 39th Tokyo International Film Festival (CONFIRMED)

## How to add one

Vinny: just say "add X on <date>" in chat. Or drop a link and I'll date it.
Daily cron: verify curated dates are still current; extend the window; drop
past events.

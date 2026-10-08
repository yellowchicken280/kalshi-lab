# Catalyst feed — upcoming events hypotheses anchor to

4-week window. Sports auto-pull via `catalysts.py` (Odds API /events, free).
Curated entries (econ, awards, ...) refreshed by the daily hypothesis cron
via web search. Hypotheses in hypotheses.md must name a catalyst from here
(or add one with a verified date).

## Sports (auto)

Run `../.venv/bin/python catalysts.py` for the full list. Headliners
(pulled 2026-10-08):

- NFL Week 6: TNF TONIGHT TB@DAL 5:15pm PT (divisional); Sun Oct 11 —
  PHI@JAX 6:30am PT, then 10am-PT slate (CHI@GB, CIN@MIA, CLE@NYJ,
  HOU@TEN, IND@PIT, LV@NE, MIN@NO, NYG@WAS); 1pm slate (DEN@LAC,
  DET@ARI, SF@SEA); SNF Oct 11 BAL@ATL 5:20pm PT; MNF Oct 12 BUF@LAR
  5:15pm PT. Week 7: SEA@DEN Oct 16; Oct 18 slate incl. HOU@JAX,
  BAL@CLE, CAR@PHI, TEN@IND, NYJ@NE, NO@NYG, PIT@TB, ARI@LAR.
  Divisionals: TB@DAL (Oct 8), CHI@GB, HOU@TEN, NYG@WAS (Oct 11) —
  H-006 anchor
- ATP Shanghai Masters: R1/R2 Oct 8–10 (32 upcoming: Djokovic–Hurkacz,
  Zverev, Alcaraz, Medvedev, Shelton, Tiafoe, FAA, Ruud, Musetti,
  Auger-Aliassime in action), singles final Sun Oct 18 — H-001 volume
- WTA China Open: late rounds Oct 9–10 (Svitolina–Zheng, Swiatek–Mertens,
  Andreeva–Bartunkova)
- MLB postseason: NLCS Oct 11–19, ALCS Oct 12–20, World Series Oct 23–31
  (8 teams left; Kalshi KXMLB-26 legs; WS baseline snapshot in
  results/h10_ws_baseline.jsonl — unassigned to any hypothesis)
- NBA 2026-27 opening night: Tue Oct 20 tripleheader (Celtics@Pistons,
  76ers@Knicks, Thunder@Spurs)

## Econ / Fed (curated, verified 2026-10-08)

- Oct 14: September CPI (CONFIRMED — BLS calendar, 8:30am ET; KXCPI-26SEP
  threshold legs; H-005 + H-008 anchor)
- Oct 27–28: FOMC meeting, decision Oct 28 2pm ET + press conference
  (KXFEDDECISION-26OCT legs: H26/H25/H0/C25/C26, verified 2026-10-07;
  FedWatch via S-003)
- ~Nov 18: FOMC minutes for the Oct 27–28 meeting (ESTIMATED — typically
  3 weeks after; H-009 revival window)
- Nov 10: October CPI (BLS, 8:30am ET)
- Dec 9: FOMC meeting (per Fed schedule trackers)

## Politics (curated)

- Nov 3: US midterm elections (Senate/House control; T-001/T-002 anchor)

## Awards / film (curated, verified 2026-10-07)

- Oct 7–18: 70th BFI London Film Festival (OPENS TODAY; H-003 anchor —
  baseline captured Oct 6, next read Oct 18)
- Oct 26 – Nov 4: Tokyo International Film Festival

## How to add one

Vinny: just say "add X on <date>" in chat. Or drop a link and I'll date it.
Daily cron: verify curated dates are still current; extend the window; drop
past events.

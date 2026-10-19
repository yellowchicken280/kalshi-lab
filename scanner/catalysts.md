# Catalyst feed — upcoming events hypotheses anchor to

4-week window. Sports auto-pull via `catalysts.py` (Odds API /events, free).
Curated entries (econ, awards, ...) refreshed by the daily hypothesis cron
via web search. Hypotheses in hypotheses.md must name a catalyst from here
(or add one with a verified date).

## Sports (auto)

Run `../.venv/bin/python catalysts.py` for the full list. Headliners
(pulled 2026-10-19; the pull needed 4 attempts — Odds API flakiness
this morning):

- NFL (15 upcoming in the pull): MNF TONIGHT Oct 19 WAS@SF 5:15pm PT
  (non-divisional); TNF Oct 22 NE@CHI 5:15pm PT (NOT divisional —
  AFC East vs NFC North); Oct 25 slate: PIT@NO 9:30am PT, SF@ATL,
  CIN@BAL, TB@CAR, CLE@TEN, NYG@HOU, IND@MIN 10am PT, MIA@NYJ
  1:05pm PT, DEN@ARI, GB@DET, LAR@LV 1:25pm PT; MNF Oct 26 KC@SEA
  5:20pm PT; Oct 27 DAL@PHI 5:15pm PT. Divisionals in window:
  CIN@BAL, TB@CAR, GB@DET, MIA@NYJ (Oct 25 — H-006 anchor; interim
  gap +0.03c mean, far below the ≥+2c bar; div sample 14/15).
  CORRECTION applied today: CLE@TEN and NYG@HOU are NOT divisional
  (cross-division) — removed from the divisional set.
- ATP Shanghai Masters: DONE — Davidovich Fokina d. Jodar 1-6, 7-6(5),
  6-4 in the Oct 18 final (first Masters 1000 title). H-001's Shanghai
  volume ends here.
- WTA Wuhan Open: DONE — Chwalinska d. Kartal 2-6, 6-4, 6-2 in the
  Oct 18 final (first WTA title). H-001's Wuhan volume ends here.
- WTA Ningbo Open: R1 starts Oct 20 (10 matches in today's Odds API
  /events pull: Wang/Bejlek, Parks/Bejlek, Shnaider/Putintseva,
  Kalinina/Paolini, Kudermetova/Bucsa, Bencic/Ostapenko,
  Snigur/Kawa, Alexandrova/Guo, Sasnovich/Fernandez,
  Swiatek/Bouzkova) — H-001 volume continues (Swiatek's Wuhan SF
  thigh injury puts her participation in doubt — watch withdrawals).
- MLB postseason (verified 2026-10-19 via press): ALCS — Rays lead
  Guardians 3-2 (Game 5: TB 3-1 Oct 18, Rasmussen 7 IP 1 ER, Messick
  chased after 2 IP). Game 6 TONIGHT 8pm ET at TB (Tropicana Field);
  G7* Tue Oct 20 if needed. A TB win tonight clinches the pennant.
  Brewers await (swept LAD Oct 15, idle 8 days by Game 1). World
  Series Game 1 Fri Oct 23 (Brewers host; best record 103-59),
  Game 7 Sat Oct 31 if needed — H-014 anchor (0/36 stale-bid
  leg-days; TB 31/32, CLE 6/7, MIL 63/63), H-015 anchor (MIL day-3
  decay read MISSED today — quota 0; AL-clinch day-1 read fires
  tomorrow IF TB clinches tonight), H-016 anchor (Σ = 101.5c Oct 19),
  H-019 anchor (Game 6 event KXMLBGAME-26OCT192008CLETB now listed;
  pre-game dev read needs the S-012 paid pull — quota-blocked,
  flagged for the 2h watch), H-024 anchor (WS Game 1 rest-vs-rust).
- NBA 2026-27 opening night: TOMORROW Tue Oct 20 tripleheader —
  Celtics @ Pistons 3pm ET, 76ers @ Knicks 7pm ET, Thunder @ Spurs
  9:30pm ET (NBC/Peacock) — H-017 anchor (day-5 Σ = 100.0c Oct 19),
  H-025 anchor (Kalshi-vs-PMUS cross-venue premium; collection
  starts Oct 20; S-010 gateway integration still the blocker).

## Econ / Fed (curated, verified 2026-10-18)

- RESOLVED Oct 14 — September CPI: 0.59% m/m, 3.7% y/y (BLS API
  CUUR0000SA0, via S-006). H-005/H-008/H-012/H-013 all reached
  verdicts Oct 14 (all REJECTED).
- Oct 27–28: FOMC meeting, decision Oct 28 2pm ET + press conference
  (KXFEDDECISION-26OCT legs: H26/H25/H0/C25/C26, verified 2026-10-07;
  FedWatch via S-003). Fed blackout DAY 3 (Oct 17–27 — VERIFIED
  2026-10-15, S-011 results/fomc_calendar.json). Blackout day-3 read:
  H25 13/14, H0 85/86 (spreads still 1.0c — H-018); FedWatch Oct-28
  hike prob 15.5% (trade_date Oct 16 settle, no weekend settle),
  Kalshi H25 mid 13.5c → dev −2.0c vs the Oct 17 baseline −2.0c
  (H-020 day-2, flat; day-1 was −3.0c). Funds rate 3.75–4.00%
  since Sep 16, 2026 (Chair: Kevin Warsh).
- Nov 18: FOMC minutes for the Oct 27–28 meeting (Fed calendar
  trackers; H-009 revival window)
- Nov 10: October CPI (BLS schedule, 8:30am ET — confirmed 2026-10-12)
- Dec 8–9: FOMC meeting (decision Dec 9 2pm ET; SEP + dot plot)

## Politics (curated)

- Nov 3: US midterm elections, 15 days out (Senate/House control;
  T-001/T-002 anchor; H-026 anchor — Senate tail-lottery panel day-1
  today: B45 premium −5.02c, A57 +0.08c — against the lottery story)

## Awards / film (curated, verified 2026-10-18)

- CLOSED Oct 18: 70th BFI London Film Festival — H-003 (b)
  festival-close read fired Oct 18 (STALLED flag cleared): 12/14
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

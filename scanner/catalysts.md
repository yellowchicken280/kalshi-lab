# Catalyst feed — upcoming events hypotheses anchor to

4-week window. Sports auto-pull via `catalysts.py` (Odds API /events, free).
Curated entries (econ, awards, ...) refreshed by the daily hypothesis cron
via web search. Hypotheses in hypotheses.md must name a catalyst from here
(or add one with a verified date).

## Sports (auto)

Run `../.venv/bin/python catalysts.py` for the full list. Headliners
hand-curated 2026-10-20 — the Odds API /events pull is QUOTA-BLOCKED
(500/500 used), so the auto-refresh can't run until the monthly
reset; curated entries verified via web search today.

- NFL: MNF Oct 19 WAS@SF PLAYED (drop). TNF Oct 22 NE@CHI 5:15pm PT
  (NOT divisional — AFC East vs NFC North); Oct 25 slate: PIT@NO
  9:30am PT, SF@ATL, CIN@BAL, TB@CAR, CLE@TEN, NYG@HOU, IND@MIN
  10am PT, MIA@NYJ 1:05pm PT, DEN@ARI, GB@DET, LAR@LV 1:25pm PT;
  MNF Oct 26 KC@SEA 5:20pm PT; Oct 27 DAL@PHI 5:15pm PT.
  Divisionals in window: CIN@BAL, TB@CAR, GB@DET, MIA@NYJ (Oct 25 —
  H-006 anchor; Oct 20 interim gap +0.38c mean / +0.47c median, far
  below the ≥+2c bar; div sample 11/15). Window closes Oct 26;
  verdict after.
- ATP Shanghai Masters: DONE (Oct 18 final). WTA Wuhan Open: DONE
  (Oct 18 final). H-001's Shanghai/Wuhan volume ends here.
- WTA Ningbo Open: R1 started Oct 20 — H-001 volume continues via
  Ningbo (quota-blocked collection; Swiatek's Wuhan SF thigh injury
  puts her participation in doubt — watch withdrawals). ATP Almaty
  also in the window once quota returns.
- MLB postseason (verified 2026-10-20 via press): RAYS CLINCHED THE
  AL PENNANT LAST NIGHT — TB d. CLE 7-3 in ALCS Game 6 Oct 19
  (series 4-2; Freddy Peralta ALCS MVP). WORLD SERIES: MIL vs TB,
  Game 1 Fri Oct 23 8pm ET at MIL (Brewers host; best record
  103-59); G2 Sat Oct 24 at MIL; G3 Mon Oct 26 at TB; G4 Tue Oct 27
  at TB; G5* Wed Oct 28 at TB; G6* Fri Oct 30 at MIL; G7* Sat Oct 31
  at MIL. First-time champion guaranteed. H-014 anchor (0/42
  stale-bid leg-days; CLE's leg already delisted post-clinch —
  second confirmation of the delisting pattern), H-015 anchor (TB
  clinched → AL day-1 momentum read fires TODAY but quota-blocked;
  Kalshi TB 36/37 this morning; MIL day-3 decay read also pending
  quota), H-016 anchor (Σ = 99.0c Oct 20 on MIL 62.5 + TB 36.5),
  H-019 anchor (ALCS control sample CLOSED at 1 read, Game 4
  +1.58c; WS-game sample starts G1 Oct 23 — S-012 paid pull rides
  the quota reset), H-024 anchor (WS Game 1 rest-vs-rust read fires
  Oct 23 morning).
- NBA 2026-27 opening night: TONIGHT Tue Oct 20 tripleheader —
  Celtics @ Pistons 3pm ET, 76ers @ Knicks 7pm ET (ring night),
  Thunder @ Spurs 9:30pm ET (NBC/Peacock) — H-017 anchor (day-6 Σ =
  101.0c Oct 20), H-025 anchor (Kalshi-vs-PMUS cross-venue premium;
  S-010's PMUS NBA-champion slug STILL unresolvable — gateway
  large-response endpoints flaked 100% today).

## Econ / Fed (curated, verified 2026-10-18)

- RESOLVED Oct 14 — September CPI: 0.59% m/m, 3.7% y/y (BLS API
  CUUR0000SA0, via S-006). H-005/H-008/H-012/H-013 all reached
  verdicts Oct 14 (all REJECTED).
- Oct 27–28: FOMC meeting, decision Oct 28 2pm ET + press conference
  (KXFEDDECISION-26OCT legs: H26/H25/H0/C25/C26, verified 2026-10-07;
  FedWatch via S-003). Fed blackout DAY 4 (Oct 17–27 — VERIFIED
  2026-10-15, S-011 results/fomc_calendar.json). Blackout day-4 read:
  H25 12/13, H0 87/88 (spreads still 1.0c — H-018); H-029 size
  baseline day-1: H25 2,702 / H0 167,674 contracts top-of-book
  YES-bid. FedWatch Oct-28 hike prob 15.5% (trade_date Oct 16
  settle, no weekend settle), Kalshi H25 mid 12.5c → dev −3.0c vs
  the Oct 17 baseline −2.0c (H-020 day-3, cumulative −1.0c drift).
  H-030 day-1: Kalshi H0 87.5c vs PMUS no-change 86.5c → +1.0c.
  Funds rate 3.75–4.00% since Sep 16, 2026 (Chair: Kevin Warsh).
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
- Oct 26 – Nov 4: 39th Tokyo International Film Festival (CONFIRMED
  2026-10-20 via web search: 10 days, opening film Sukiyaki, closing
  film Colony; gala includes Behemoth!, Fjord, Wild Horse Nine —
  three of H-003's mapped LFF films)

## How to add one

Vinny: just say "add X on <date>" in chat. Or drop a link and I'll date it.
Daily cron: verify curated dates are still current; extend the window; drop
past events.

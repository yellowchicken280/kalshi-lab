# Catalyst feed — upcoming events hypotheses anchor to

4-week window. Sports auto-pull via `catalysts.py` (Odds API /events, free).
Curated entries (econ, awards, ...) refreshed by the daily hypothesis cron
via web search. Hypotheses in hypotheses.md must name a catalyst from here
(or add one with a verified date).

## Sports (auto)

`catalysts.py` FAILED again today (2026-10-29) — same urllib transport
flakiness (RemoteDisconnected on the /sports fetch). The section below
was refreshed via curl against the same /events endpoint instead (free;
/events still returns data despite the /odds quota showing 0 remaining /
500 used). Lesson (standing): when catalysts.py's urllib fails, curl is
the fallback, not a skipped refresh.

- NFL: Week 8 done (TNF NE@CHI: CHI 30-24; Sun Oct 25: PIT 16-10 NO,
  MIN 16-10 IND, CIN 35-13 BAL, CLE 27-24 TEN, TB 43-13 CAR, ATL 29-20
  SF, NYG 27-21 HOU OT, DEN 30-16 ARI, LAR 35-21 LV, DET 20-17 GB,
  SEA 20-3 KC in the Sunday-night game; MNF Oct 26: DAL 38-21 PHI).
  TNF TONIGHT Oct 29: CAR@GB 5:15pm PT (Oct 30 00:15Z). Week 9 slate
  Sun Nov 1 (ARI@DAL, ATL@TB, BAL@BUF, TEN@CIN, CLE@PIT, MIN@DET,
  IND@JAX, LV@NYJ, LAC@LAR, KC@DEN, NE@MIA; PHI@WAS Nov 1 evening PT;
  CHI@SEA Nov 2 evening PT) + TNF Nov 5 JAX@BAL.
  DATA FREEZE continues: the 2h watch's NFL snapshots stopped Oct 18
  23:18Z (quota 0 remaining; Nov 1 reset expected). H-006 VERDICT
  LANDED Oct 27 (REJECTED).
- ATP Vienna Open: R2 today Oct 29 (Alcaraz vs Basilashvili, Musetti
  vs Fery, Griekspoor vs Zverev, Berrettini vs Cobolli; Medvedev vs
  Mannarino Oct 30). ATP Swiss Indoors Basel: R2 today Oct 29 (Fils
  vs Michelsen, Lehecka vs Altmaier, Shapovalov vs Fritz, Struff vs
  Djokovic, Kym vs Shelton). WTA Pan Pacific Open (Tokyo): R2 Oct 30
  (Joint vs Rakhimova, Parks vs Pohankova, Fernandez vs Rybakina,
  Shnaider vs Eala).
  H-001 remains STALLED (last new data Oct 18, day 11) —
  tennis_clv.py still crashes on the quota-error string; volume
  exists but is uncapturable until the quota resets.
- MLB postseason: SEASON OVER — Brewers beat Rays 4-1 in WS Game 5
  Oct 28, winning the first World Series title in franchise history
  (series 4-1; G6/G7 not played). H-014/H-015/H-019/H-032/H-038/H-043
  windows closed with the series — verdicts in the Oct 29 run
  (H-014 REJECTED on 0/97 stale-bid leg-days; H-015/H-019/H-043
  INCONCLUSIVE on empty/uncollectable samples; H-032 REJECTED on
  4 post-game mornings, mean |dev| 0.25c; H-038 REJECTED per its
  pre-registered bar on 2 computable games, mean excess −0.5c).
- NBA 2026-27: regular season underway (Oct 30 slate: CLE@ATL,
  SAC@NOP, MEM@POR; Oct 30–31 more). H-017 VERDICT LANDED Oct 27
  (CONFIRMED on the metric, structural observation only).
  H-025 anchor (window blown; redesigned NBA cross-venue read is a
  future candidate, not a revival).

## Econ / Fed (curated, verified 2026-10-23)

- Oct 27–28: FOMC meeting — DECIDED Oct 28: HOLD at 3.75–4.00%
  (Chairman Warsh press conference 2:30pm ET Oct 28; transcript
  pulled to S-024 — the presser Q&A carries a December-hike lean:
  "most of your colleagues seem to be on board with raising rates
  in December"). October Kalshi book SETTLED (empty books Oct 29
  morning — no post-decision quote exists on either venue for
  H-030). December legs across the decision: Kalshi Dec-H25
  73.5c (Oct 27 baseline) → 76.5c (Oct 29) — the hike leg repriced
  UP 3c on the hawkish hold; Dec-H0 flat 20.5c. FedWatch: STILL no
  fresh settle (last trade_date Oct 23 — hike 10.0%; fedwatch_pull.py
  failed again Oct 29 on CME HTTP/2 resets; the benchmark has now
  been broken 10 days). H-020 VERDICT LANDED Oct 29: INCONCLUSIVE
  (no fresh settle ever arrived; the Kalshi October book has now
  settled, so the dev metric is permanently uncomputable for this
  window). H-030 VERDICT LANDED Oct 29: REJECTED (panel n=9,
  mean |dev| 0.44c ≤ 0.5c reject bar; Oct 28 morning dev 0.0c was
  the last quotable read). H-037 VERDICT LANDED Oct 29:
  INCONCLUSIVE (panel n=7, mean |dev| 0.93c — between the bars at
  window close). H-047 VERDICT LANDED Oct 29: INCONCLUSIVE (the
  +4h read never landed — the watch wrote no afternoon row Oct 28;
  next-morning dev −1.0c sits within 1c of the −2.0c baseline, but
  the REJECT condition needs both reads). H-033: Kalshi Dec-H25
  76.5c today; FedWatch December leg STILL pending (CME fetch);
  the Oct 27 baseline dev remains uncomputable — the presser text
  (S-024) attributes the +3c Dec-hike move to the hawkish hold,
  but the overreaction metric needs the FedWatch side.
  H-041 gate: the 2h watch owner must confirm the Nov 18 minutes
  reads by Nov 17 or H-041 does not advance to TESTING.
- Nov 18: FOMC minutes for the Oct 27–28 meeting (Fed calendar
  trackers; H-009 revival window)
- Nov 10: October CPI (BLS schedule, 8:30am ET — confirmed 2026-10-12)
- Dec 8–9: FOMC meeting (decision Dec 9 2pm ET; SEP + dot plot)

## Politics (curated, verified 2026-10-23)

- Nov 3: US midterm elections, 5 days out (Senate/House control;
  T-001/T-002 anchor; H-026 day-11: B45 premium −4.09c (panel
  −4.12c), A57 −0.40c (panel −0.67c) — against the lottery story;
  H-027 day-10: violation 0.0c (panel mean |violation| 0.45c) —
  inside the band; H-028 day-10: devs House D +0.25c, House R
  +0.95c, Senate ±0.5c — PMUS House D flat at 91.0, still no ≥2c
  trigger, no House concordance observation; H-035 day-7: mean
  |dev| 1.14c (panel 0.99c — below the ≤1c reject bar, verdict
  held to Nov 2); H-036 day-6: Kalshi seats ladder Σ = 109.0c —
  jumped on B45 +3.0c / E46 +2.0c overnight (panel 105.5 / 104.0
  / 102.5 / 100.5 / 104.5 / 105.5 / 109.0); H-039 day-5: mean
  |dev| 2.36c ex-void-X205 (panel 2.19c — above the ≥2c bar;
  X=205 PMUS book collapsed to a 27/95 stub, voided); H-040
  day-4: Kalshi Σ 109.0c vs PMUS Σ 112.0c (12 legs — gte57
  unquotable today) → gap 3.0c, above the bar, still PMUS-side
  over-round with settlement-rules equivalence UNVERIFIED;
  H-042 day-3: control D 91.25c vs bucket-implied 89.1c →
  dev +2.15c (panel +4.15 / +3.70 / +2.15, mean 3.33c — graduation
  package: thesis draft + bayes_arm plan + Argon red-team,
  delegated in the Oct 29 run, overdue since Oct 28)

## Awards / film (curated, verified 2026-10-23)

- CLOSED Oct 18: 70th BFI London Film Festival — H-003 (b)
  festival-close read fired Oct 18: 12/14 mapped gala legs UNCHANGED;
  Artificial the only mover (gained a 1c YES bid). The (a)→(b) buzz
  read is essentially flat — against phase 1. Next reads (c) wide
  release, (d) +14d.
- Oct 26 – Nov 4: 39th Tokyo International Film Festival (runs
  through Nov 4; gala includes Behemoth!, Fjord, Wild Horse Nine —
  three of H-003's mapped LFF films; phase-1b note only, phase 1
  printed flat — NOT a new hypothesis per the learnings constraint)

## How to add one

Vinny: just say "add X on <date>" in chat. Or drop a link and I'll date it.
Daily cron: verify curated dates are still current; extend the window; drop
past events.

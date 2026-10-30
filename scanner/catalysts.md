# Catalyst feed — upcoming events hypotheses anchor to

4-week window. Sports auto-pull via `catalysts.py` (Odds API /events, free).
Curated entries (econ, awards, ...) refreshed by the daily hypothesis cron
via web search. Hypotheses in hypotheses.md must name a catalyst from here
(or add one with a verified date).

## Sports (auto)

`catalysts.py` FAILED again today (2026-10-30) — same urllib transport
flakiness (RemoteDisconnected on the /sports fetch). The section below
was refreshed via curl against the same /events endpoint instead (free;
/events still returns data despite the /odds quota showing 0 remaining /
500 used). Lesson (standing): when catalysts.py's urllib fails, curl is
the fallback, not a skipped refresh.

- NFL: Week 8 done (TNF Oct 29: GB 27-19 CAR, verified via press;
  Sun Oct 25: PIT 16-10 NO, MIN 16-10 IND, CIN 35-13 BAL, CLE 27-24
  TEN, TB 43-13 CAR, ATL 29-20 SF, NYG 27-21 HOU OT, DEN 30-16 ARI,
  LAR 35-21 LV, DET 20-17 GB, SEA 20-3 KC in the Sunday-night game;
  MNF Oct 26: DAL 38-21 PHI). Week 9 slate Sun Nov 1 (ARI@DAL,
  ATL@TB, BAL@BUF, TEN@CIN, CLE@PIT, MIN@DET, IND@JAX, LV@NYJ,
  LAC@LAR, KC@DEN, NE@MIA; PHI@WAS Nov 1 evening PT; CHI@SEA
  Nov 2 evening PT) + TNF Nov 5 JAX@BAL. Week 10 slate Sun Nov 8
  (CIN@ATL, CLE@NO, DAL@IND, DET@MIA, NYJ@KC, LAR@WAS, NYG@PHI,
  HOU@LAC, LV@SF, ARI@SEA; TB@CHI Nov 9 evening PT).
  DATA FREEZE continues: the 2h watch's NFL snapshots stopped Oct 18
  23:18Z (quota 0 remaining; Nov 1 reset expected). H-006 VERDICT
  LANDED Oct 27 (REJECTED).
- ATP Vienna Open: QFs today Oct 30 (Fery vs Zverev, de Minaur vs
  Berrettini per /events). ATP Swiss Indoors Basel: QFs today Oct 30
  (Lehecka vs Kym, Borges vs Struff per /events). WTA Pan Pacific
  Open (Tokyo): R2/SFs Oct 31 (Rakhimova vs Fernandez, Pohankova vs
  Shnaider per /events).
  H-001 now BLOCKED (fix-or-kill: tennis_clv.py quota-crash fix due
  Oct 30, quota resets Nov 1, kill Nov 4 if no new snapshot or <2h
  bucket still empty; owner hypothesis job). Last new data Oct 18.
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
  CORRECTION 2026-10-30: fedwatch_status.json now shows
  consecutive_failures 0, last_good_trade_date 2026-10-29 — the CME
  pull RECOVERED on Oct 29 (after this cron's Oct 29 run): Dec 9
  meeting P(3.75–4.00%) 20.1% / P(4.00–4.25%) 79.9%, i.e. a Dec
  hike prob of 79.9% vs Kalshi Dec-H25 76.5c (dev −3.4c on Oct 29).
  H-033's verdict stands INCONCLUSIVE (its metric needs the Oct 27
  FedWatch leg, which never arrived); the recovered feed is live
  for H-041's Nov 18 reads.
  UPDATE 2026-10-30: Dec-H25 fell to 71.5c (bid 71/ask 72, spread
  1.0c) while FedWatch (trade_date Oct 29, fresh pull today) still
  says hike 79.9% → dev −8.4c, wider than Oct 29's −3.4c. H-053
  entered TESTING today (Flash winner #2): Dec-H25 vs FedWatch,
  window to Nov 20, bar mean dev >= 5c over >= 10 reads;
  fedwatch_pull.py rolled to the December meeting (Argon CLEAN).
  H-045 day-3: Oct CPI ladder mu 0.220% vs Cleveland Fed nowcast
  0.2421% → dev −0.0221pp (panel mean −0.0204pp, just outside the
  reject band). H-052 entered TESTING today (Flash winner #1): core
  CPI ladder mu vs core nowcast — day-1 mu 0.180% vs core nowcast
  0.2114% → dev −0.0314pp, neutral zone; window to Nov 9.
- Nov 18: FOMC minutes for the Oct 27–28 meeting (Fed calendar
  trackers; H-009 revival window)
- Nov 10: October CPI (BLS schedule, 8:30am ET — confirmed 2026-10-12)
- Dec 8–9: FOMC meeting (decision Dec 9 2pm ET; SEP + dot plot)

## Politics (curated, verified 2026-10-23)

- Nov 3: US midterm elections, 4 days out (Senate/House control;
  T-001/T-002 anchor; H-026 day-12: B45 premium −0.22c (panel
  −3.81c), A57 −0.19c (panel −0.63c) — against the lottery story;
  B45 Kalshi mid jumped 10.5→14.5c overnight; H-027 day-11:
  violation 0.0c (panel mean |violation| 0.42c) — inside the band;
  H-028 day-11: devs House D −0.45c, House R +0.45c, Senate ±0.5c
  — TRIGGER FIRED: PMUS House D 91.0→93.0 (+2.0c day-over-day);
  Kalshi House D also +1.3c same-day; the concordance observation
  lands Oct 31; H-035 day-8: mean |dev| 1.29c (panel 1.03c — just
  above the ≤1c reject bar, verdict held to Nov 2); H-036 day-7:
  Kalshi seats ladder Σ = 104.5c (panel 105.5 / 104.0 / 102.5 /
  100.5 / 104.5 / 105.5 / 109.0 / 104.5); H-039 day-6: mean |dev|
  1.10c (panel 2.01c — barely above the ≥2c bar, declining;
  GRADUATED Oct 30: T-015 DRAFT, bayes gates FAIL, Argon EXIT —
  stays DRAFT, closes not armed Nov 2); H-040 day-5: Kalshi Σ
  104.5c vs PMUS Σ 108.0c (12 legs — gte57 unquotable today) →
  gap 3.5c, above the bar, still PMUS-side over-round with
  settlement-rules equivalence UNVERIFIED; H-042 day-4: control D
  92.45c vs bucket-implied 90.9c → dev +1.55c (panel +4.15 / +3.70
  / +2.15 / +1.55, mean 2.89c — decaying toward the 1c
  invalidation bar); H-048 day-2: first real rho fit 0.45, mean
  |gap| 1.30c (between the bars, no graduation); H-049 day-2:
  X=215 dev spans zero under the low-split bound again)

## Awards / film (curated, verified 2026-10-23)

- CLOSED Oct 18: 70th BFI London Film Festival — H-003 (b)
  festival-close read fired Oct 18: 12/14 mapped gala legs UNCHANGED;
  Artificial the only mover (gained a 1c YES bid). The (a)→(b) buzz
  read is essentially flat — against phase 1. Next reads (c) wide
  release, (d) +14d.
- Oct 26 – Nov 4: 39th Tokyo International Film Festival (dates
  re-verified 2026-10-30 via web search: Oct 26–Nov 4, official
  TIFF site + Wikipedia; runs through Nov 4; gala includes
  Behemoth!, Fjord, Wild Horse Nine — three of H-003's mapped LFF
  films; phase-1b note only, phase 1 printed flat — NOT a new
  hypothesis per the learnings constraint)

## How to add one

Vinny: just say "add X on <date>" in chat. Or drop a link and I'll date it.
Daily cron: verify curated dates are still current; extend the window; drop
past events.

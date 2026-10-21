# Code review — h31-ningbo (2026-10-21)

- model: gemini-4-argon
- thinking: high

## Prompt (diff reviewed)

You are reviewing a code diff for a small quantitative-trading lab
(Kalshi/Polymarket US prediction markets, Python). Real money is on the line,
so correctness matters more than style.

For the diff below, report:
1. BLOCKERs: bugs, logic errors, wrong formulas, off-by-one / sign errors,
   race conditions, unhandled exceptions on plausible inputs, security issues
   (key handling, injection), or anything that would silently produce wrong
   numbers in a trading context. Quote the offending lines.
2. MINORs: edge cases worth handling, misleading comments/naming, dead code.
3. Anything you cannot judge from the diff alone (say what context is missing).

Be concrete and terse. Do not praise. If the diff is clean, say CLEAN and
stop. End with one line: VERDICT: CLEAN | MINOR | BLOCKER.

Diff:
```diff
diff --git a/gemini_logs/2026-10-21_brainstorm-triage.md b/gemini_logs/2026-10-21_brainstorm-triage.md
new file mode 100644
index 0000000..061f155
--- /dev/null
+++ b/gemini_logs/2026-10-21_brainstorm-triage.md
@@ -0,0 +1,99 @@
+# Flash triage — daily hypothesis brainstorm, 2026-10-21
+
+Model: gemini-3.8-flash, thinking-level low.
+Prompt + full response saved per the record-everything rule.
+
+## Prompt
+
+Red-team these five candidate prediction-market hypotheses for a Kalshi prediction-market lab. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort. Rank them best-first with one-line reasons and name the TWO strongest.
+
+Context on the lab: Kalshi is a US-persons-only CFTC prediction market with a retail-heavy book; all designs are free (Kalshi API + keyless public feeds, zero paid API credits). The existing ledger already covers: CPI tail lottery premium (REJECTED), CPI spread attention (REJECTED 0-2 on attention mechanisms), Senate tail lottery (testing, currently against), Senate control-vs-ladder parity (testing), Fed blackout spreads/level/depth (testing), Fed Kalshi-vs-PMUS hold-leg parity (testing), WS dead-leg staleness (testing, currently against), WS pennant momentum vs books (testing), WS futures adding-up (testing), NBA futures adding-up (testing), NBA cross-venue opening-night (PROPOSED, blocked), Ningbo Open cross-venue home-nation (testing, currently against/INCONCLUSIVE trajectory), tennis underdog timing (testing), BTC round-number kink (testing), BTC ATM vol premium (testing), daily weather warmth bias (testing), NFL divisional underdog premium (testing, currently below bar), WS Game 1 rest-vs-rust vs books (PROPOSED, single-shot Oct 23).
+
+CANDIDATE A — October CPI ladder vs the frozen Cleveland Fed nowcast (hot-print extrapolation).
+Hypothesis: after the hot September print (0.59% m/m vs ~0.52% expected), the October CPI ladder's interior-implied mu sits persistently above the Cleveland Fed nowcast's mechanical October read (frozen at 0.2785 m/m since Oct 14), because retail extrapolates the hot print while the nowcast is a fixed rule (gasoline component + 12-month trailing core).
+Mechanism: recency/extrapolation bias in Kalshi's retail-heavy CPI book; the nowcast is mechanical and retail doesn't track it. Wrong side: retail buyers of high monthly prints.
+Test: daily ~9am PT Oct 21–Nov 9 (~15 reads): normal-CDF fit to two-sided KXCPI-26OCT legs → implied mu; metric = mean(implied mu − nowcast m/m). Predicts mean ≥ +0.15. REJECT if |mean| ≤ 0.05. Free (Kalshi + keyless nowcast feed). Anchor: October CPI print Nov 10 8:30am ET.
+
+CANDIDATE B — WS Game 1: Kalshi vs Polymarket US game moneyline (free cross-venue version).
+Hypothesis: on the morning of World Series Game 1 (Oct 23, Brewers host Rays), |Kalshi MIL Game-1 YES mid − PMUS game-1 MIL mid| ≥ 1.5c — the two venues' game books are quoted by different maker sets and the highest-attention game of the year is where segmentation shows.
+Mechanism: venue segmentation (same family as the lab's Fed hold-leg cross-venue test); Kalshi's retail-heavy game book vs PMUS's deeper sports book; contracts not fungible so the gap persists. Wrong side: whichever venue's retail flow is heavier that morning.
+Test: single-shot morning Oct 23: dev = Kalshi MIL Game 1 YES mid − PMUS game-1 MIL mid (PMUS WS game market must be verified to exist that morning — the design fails cleanly at this check). Predicts |dev| ≥ 1.5c. REJECT if |dev| ≤ 0.5c. Free (Kalshi + PMUS keyless gateway /bbo). Note: the lab's Kalshi-vs-books version of this read (H-024) is quota-blocked; this is the free cross-venue variant.
+
+CANDIDATE C — Senate exact-50 leg focal-point premium vs the copula model.
+Hypothesis: the RSENATESEATS-27 E50 (exactly 50 R seats) YES leg trades ≥2c rich vs the Gaussian-copula model's P(R=50), daily Oct 21–Nov 2, because the 50-50 tie scenario (VP tiebreak narratives) is a focal point that draws disproportionate retail attention.
+Mechanism: salience/focal-point bias — retail overpays the exact-tie outcome the way it overpays round numbers; modelers trade the ladder but don't lean on the single E50 leg. Wrong side: retail buyers of the tie scenario. (Different cut from the lab's Senate tail-lottery test (tails, currently against) and the control-vs-ladder parity test: this is the interior focal point.)
+Test: daily ~9am PT Oct 21–Nov 2 (~12 reads): E50 YES mid − model P(R=50) from senate_model.py true sim totals. Predicts mean ≥ +2c. REJECT if mean ≤ 0. Free (Kalshi + existing model). Anchor: Nov 3 midterms. Caveat (from the lab's own red-team): a negative "premium" could be model miscalibration as much as market cheapness.
+
+CANDIDATE D — WS series legs: Kalshi vs PMUS cross-venue gap on post-game mornings.
+Hypothesis: on the mornings after each World Series game (Oct 24–Nov 1), |Kalshi KXMLB-26 MIL/TB mid − PMUS WS-winner mid| ≥ 1.5c — the clinch-game nights are the highest-attention repricing moments and the two venues' futures books reprice at different speeds.
+Mechanism: venue segmentation + differential repricing speed after games; Kalshi's retail-heavy futures book vs PMUS flagship books (maker rebate, deeper). Wrong side: the slower venue's stale quotes. (Different cut from the lab's Kalshi-vs-books pennant momentum test and the Kalshi-internal adding-up test: this is cross-venue series legs.)
+Test: mornings Oct 24–Nov 1 after each WS game (~4–7 reads): dev = Kalshi series mid − PMUS series mid per team. Predicts |mean dev| ≥ 1.5c. REJECT if |mean dev| ≤ 0.5c. Free (Kalshi + PMUS keyless gateway /bbo; the PMUS WS slugs are already resolved from the lab's earlier work). Anchor: WS games Oct 23–31.
+
+CANDIDATE E — December FOMC legs: overreaction to the October decision.
+Hypothesis: Kalshi's December FOMC decision legs overreact to the October 28 decision — |Δ(Kalshi Dec-hike mid − FedWatch Dec hike prob)| ≥ 3c between the Oct 27 baseline and Oct 29, as retail extrapolates the realized October outcome while FedWatch anchors to fed funds futures.
+Mechanism: recency/over-extrapolation in Kalshi's retail-heavy Fed book vs the professional rates market. Wrong side: retail repricers on Kalshi.
+Test: Oct 27 9am PT baseline, Oct 28 3pm PT (post-decision/presser), Oct 29 9am PT: dev = Kalshi Dec-hike YES mid − CME FedWatch December hike probability. Metric: |dev_Oct29 − dev_Oct27|. Predicts ≥ 3c. REJECT if ≤ 1c. Free (Kalshi + keyless cme-fedwatch package). Anchor: Oct 28 2pm ET decision. Requires the December KXFEDDECISION event to be listed — verify day-1, fail cleanly if not.
+
+Score each 1-5 on (a) mechanism plausibility, (b) falsifiability, (c) novelty, (d) edge per collection effort. Rank best-first with one-line reasons. Name the TWO strongest.
+
+## Response
+
+Here is the red-team evaluation across the four scoring criteria (1–5 scale).
+
+---
+
+### Candidate Evaluations & Scores
+
+#### **CANDIDATE A — October CPI ladder vs Frozen Cleveland Fed Nowcast**
+* **(a) Mechanism Plausibility: 2/5** — Flawed baseline. The Cleveland Fed nowcast is notoriously noisy and strictly mechanical; retail isn't necessarily "wrong" to deviate from a frozen nowcast when core trend components, private trackers (e.g., Truflation, shadow consensus), and dealer previews (Goldman/Barclays) price an intermediate range. Kalshi's institutional makers price CPI tightly to dealer surveys, not naive retail extrapolation.
+* **(b) Falsifiability: 4/5** — Clean, parametric normal-CDF fit compared against a quantitative metric with an explicit rejection threshold ($|\text{mean}| \le 0.05$).
+* **(c) Novelty: 4/5** — Moves away from the failed tail-lottery/attention designs into interior mean-bias/nowcast discrepancy.
+* **(d) Edge per Effort: 3/5** — 15 daily reads, but an implied deviation between market consensus and the Cleveland nowcast doesn't yield actionable trade edge—it mostly measures the market's disagreement with the nowcast's structural formula.
+
+#### **CANDIDATE B — WS Game 1: Kalshi vs PMUS Game Moneyline (Free Cross-Venue)**
+* **(a) Mechanism Plausibility: 3/5** — Venue segmentation is real, but cross-venue friction on a high-profile, highly liquid event (WS Game 1) creates high incentive for cross-venue arbs. A sustained $\ge 1.5¢$ spread at morning BBO without execution risk is generous.
+* **(b) Falsifiability: 2/5** — **High operational fragility.** Relies on a single point ($N=1$). If the PMUS market isn't listed, has wide spreads (e.g., $3¢$ wide b/a), or liquidity evaporates, the test collapses before it begins.
+* **(c) Novelty: 3/5** — Unblocked free substitute for H-024, but relies on a standard cross-venue structure already tested across Fed and Ningbo markets.
+* **(d) Edge per Effort: 2/5** — Zero API cost, but single-shot tests have terrible statistical power and almost zero post-game analytical longevity.
+
+#### **CANDIDATE C — Senate Exact-50 Leg Focal-Point Premium vs Copula Model**
+* **(a) Mechanism Plausibility: 4/5** — Salience around the exact 50–50 split is psychologically real in US political discourse (the "Harris/Vance tiebreaker" focal point). Retail frequently over-allocates to recognizable, media-saturated parity conditions over continuous probability distributions.
+* **(b) Falsifiability: 2/5** — **Severely compromised.** You cannot easily isolate whether deviation is a genuine retail focal-point premium or an artifact of misspecification in your own Gaussian copula (e.g., misestimated state correlations or fat tails in swing states). The test tests the model's calibration as much as the market.
+* **(c) Novelty: 3/5** — Sits close to existing Senate tail-lottery and parity ledger tests, though isolates an interior focal point.
+* **(d) Edge per Effort: 3/5** — Daily reads using an existing script, but resolving model error vs. alpha requires significant post-hoc wrangling.
+
+#### **CANDIDATE D — WS Series Legs: Kalshi vs PMUS Cross-Venue Gap on Post-Game Mornings**
+* **(a) Mechanism Plausibility: 4/5** — Strongest structural mechanism. World Series games end late (often post-11pm ET); PMUS and Kalshi experience radically different retail-to-market-maker ratios overnight. Kalshi's overnight book frequently suffers from maker withdrawal and un-canceled passive retail bids/asks, creating genuine, harvestable post-game morning lag.
+* **(b) Falsifiability: 4/5** — Distinct, multi-event panel ($N = 4\text{ to }7$ games). Objective BBO check at a fixed morning interval with sharp cutoffs ($\ge 1.5¢$ vs. $\le 0.5¢$).
+* **(c) Novelty: 4/5** — Distinct from internal parity or pre-match books: directly measures overnight multi-game series contract cross-venue repricing latency.
+* **(d) Edge per Effort: 4/5** — High. Reuses verified PMUS slugs and Kalshi tickers. Requires only ~5 post-game morning checks to either establish a viable arb edge or definitively reject cross-venue latency.
+*Reason (ranked #1):* Offers a verified execution path across multiple post-game observations ($N=4\text{–}7$) targeting a well-known behavioral vulnerability (overnight maker withdrawal and latency).
+
+#### **CANDIDATE E — December FOMC Legs: Overreaction to the October Decision**
+* **(a) Mechanism Plausibility: 4/5** — Sound behavioral grounding. Retail market participants regularly over-extrapolate the immediate FOMC statement/presser tone into subsequent meetings ("higher for longer" or "pause incoming"), while FedWatch immediately and mechanically prices the effective fed funds futures curve.
+* **(d) Edge per Effort: 4/5** — Exactly 3 collection reads, uses a free keyless package, and addresses high-volume, institutional-retail nexus markets.
+*Reason (ranked #2):* Clean, highly efficient 3-read macro test that measures retail event extrapolation directly against institutional futures-implied probabilities.
+
+---
+
+### Scoring Summary Table
+
+| Candidate | (a) Mechanism | (b) Falsifiability | (c) Novelty | (d) Edge / Effort | Total |
+| :--- | :---: | :---: | :---: | :---: | :---: |
+| **D (WS Series Cross-Venue)** | **4** | **4** | **4** | **4** | **16** |
+| **E (FOMC Dec Overreaction)** | **4** | **3** | **4** | **4** | **15** |
+| **A (CPI vs Nowcast)** | 2 | 4 | 4 | 3 | 13 |
+| **C (Senate E50 vs Copula)** | 4 | 2 | 3 | 3 | 12 |
+| **B (WS Game 1 Single-Shot)** | 3 | 2 | 3 | 2 | 10 |
+
+### The Two Strongest Hypotheses
+
+* **CANDIDATE D (WS Series Cross-Venue Repricing)**
+* **CANDIDATE E (December FOMC Overreaction to October Decision)**
+
+## Lab notes (2026-10-21)
+
+- Triaged-out A: flawed baseline — the nowcast is mechanical and frozen (S-004's own rejection); deviation from it isn't retail error. Killed, not recycled.
+- Triaged-out C: model-vs-market identification is unresolvable with our copula; the E50 read can't separate a retail premium from copula misspecification. Killed, not recycled.
+- Triaged-out B: N=1 single-shot with listing risk — matches the 2026-10-20 triage lesson (quota-blocked/N=1 tests are dead on arrival). Killed, not recycled.
+- D and E appended to the ledger as H-032 and H-033 (PROPOSED; D's collection starts Oct 24, E's baseline Oct 27).
diff --git a/scanner/catalysts.md b/scanner/catalysts.md
index ad66cab..9ee5d81 100644
--- a/scanner/catalysts.md
+++ b/scanner/catalysts.md
@@ -7,65 +7,61 @@ via web search. Hypotheses in hypotheses.md must name a catalyst from here
 
 ## Sports (auto)
 
-Run `../.venv/bin/python catalysts.py` for the full list. Headliners
-hand-curated 2026-10-20 — the Odds API /events pull is QUOTA-BLOCKED
-(500/500 used), so the auto-refresh can't run until the monthly
-reset; curated entries verified via web search today.
+`catalysts.py` ran fine today (2026-10-21) — the /events endpoint is free,
+only /odds is quota-blocked (500/500 used, 0 remaining).
 
-- NFL: MNF Oct 19 WAS@SF PLAYED (drop). TNF Oct 22 NE@CHI 5:15pm PT
-  (NOT divisional — AFC East vs NFC North); Oct 25 slate: PIT@NO
-  9:30am PT, SF@ATL, CIN@BAL, TB@CAR, CLE@TEN, NYG@HOU, IND@MIN
-  10am PT, MIA@NYJ 1:05pm PT, DEN@ARI, GB@DET, LAR@LV 1:25pm PT;
-  MNF Oct 26 KC@SEA 5:20pm PT; Oct 27 DAL@PHI 5:15pm PT.
+- NFL: TNF Oct 22 NE@CHI 5:15pm PT (NOT divisional — AFC East vs NFC North);
+  Oct 25 slate: PIT@NO 9:30am PT, SF@ATL, CIN@BAL, TB@CAR, CLE@TEN,
+  NYG@HOU, IND@MIN 10am PT, MIA@NYJ 1:05pm PT, DEN@ARI, GB@DET, LAR@LV
+  1:25pm PT; MNF Oct 26 KC@SEA 5:20pm PT; Oct 27 DAL@PHI 5:15pm PT.
   Divisionals in window: CIN@BAL, TB@CAR, GB@DET, MIA@NYJ (Oct 25 —
-  H-006 anchor; Oct 20 interim gap +0.38c mean / +0.47c median, far
-  below the ≥+2c bar; div sample 11/15). Window closes Oct 26;
-  verdict after.
-- ATP Shanghai Masters: DONE (Oct 18 final). WTA Wuhan Open: DONE
-  (Oct 18 final). H-001's Shanghai/Wuhan volume ends here.
-- WTA Ningbo Open: R1 started Oct 20 — H-001 volume continues via
-  Ningbo (quota-blocked collection; Swiatek's Wuhan SF thigh injury
-  puts her participation in doubt — watch withdrawals). ATP Almaty
-  also in the window once quota returns.
-- MLB postseason (verified 2026-10-20 via press): RAYS CLINCHED THE
-  AL PENNANT LAST NIGHT — TB d. CLE 7-3 in ALCS Game 6 Oct 19
-  (series 4-2; Freddy Peralta ALCS MVP). WORLD SERIES: MIL vs TB,
-  Game 1 Fri Oct 23 8pm ET at MIL (Brewers host; best record
+  H-006 anchor; Oct 21 interim gap +0.11c mean / +0.47c median, far
+  below the ≥+2c bar; div sample 14/15). DATA FREEZE: the 2h watch's
+  NFL snapshots stopped Oct 18 23:18Z (quota) — the Oct 25 slate and
+  MNF reads only land if quota resets before Oct 24–25; otherwise the
+  verdict uses the frozen Oct 18 panel. Window closes Oct 26; verdict
+  after.
+- WTA Ningbo Open: through Oct 25. 6 upcoming matches in today's /events
+  pull (Oct 22–23): Paolini–Jovic, Bencic–Kawa, Shnaider–Eala,
+  Kudermetova–Rybakina, Alexandrova–Fernandez, Bouzkova–Bejlek.
+  H-031 anchor (day-1: 8 paired non-Chinese legs, mean dev 0.00c —
+  venues agree to the cent; Chinese legs n=0, INCONCLUSIVE trajectory).
+  H-001 volume continues via Ningbo once quota returns. ATP Almaty
+  also in the window.
+- MLB postseason (verified 2026-10-20 via press): WORLD SERIES: MIL vs
+  TB, Game 1 Fri Oct 23 8pm ET at MIL (Brewers host; best record
   103-59); G2 Sat Oct 24 at MIL; G3 Mon Oct 26 at TB; G4 Tue Oct 27
   at TB; G5* Wed Oct 28 at TB; G6* Fri Oct 30 at MIL; G7* Sat Oct 31
-  at MIL. First-time champion guaranteed. H-014 anchor (0/42
-  stale-bid leg-days; CLE's leg already delisted post-clinch —
-  second confirmation of the delisting pattern), H-015 anchor (TB
-  clinched → AL day-1 momentum read fires TODAY but quota-blocked;
-  Kalshi TB 36/37 this morning; MIL day-3 decay read also pending
-  quota), H-016 anchor (Σ = 99.0c Oct 20 on MIL 62.5 + TB 36.5),
-  H-019 anchor (ALCS control sample CLOSED at 1 read, Game 4
-  +1.58c; WS-game sample starts G1 Oct 23 — S-012 paid pull rides
-  the quota reset), H-024 anchor (WS Game 1 rest-vs-rust read fires
-  Oct 23 morning).
-- NBA 2026-27 opening night: TONIGHT Tue Oct 20 tripleheader —
-  Celtics @ Pistons 3pm ET, 76ers @ Knicks 7pm ET (ring night),
-  Thunder @ Spurs 9:30pm ET (NBC/Peacock) — H-017 anchor (day-6 Σ =
-  101.0c Oct 20), H-025 anchor (Kalshi-vs-PMUS cross-venue premium;
-  S-010's PMUS NBA-champion slug STILL unresolvable — gateway
-  large-response endpoints flaked 100% today).
+  at MIL. First-time champion guaranteed. H-014 anchor (0/49
+  stale-bid leg-days; both post-clinch eliminations delisted clean),
+  H-015 anchor (TB day-1 + MIL day-3 momentum reads quota-blocked;
+  Kalshi TB 36/37, MIL 63/64), H-016 anchor (Σ = 100.0c Oct 21),
+  H-019 anchor (ALCS control sample CLOSED at 1 read, Game 4 +1.58c;
+  WS-game sample starts G1 Oct 23 — S-012 paid pull rides the quota
+  reset), H-024 anchor (WS Game 1 rest-vs-rust read fires Oct 23
+  morning), H-032 anchor (Kalshi-vs-PMUS post-game-morning gaps,
+  starts Oct 24).
+- NBA 2026-27: opening night PLAYED Oct 20 (tripleheader done) —
+  H-017 anchor (day-7 Σ = 102.0c Oct 21), H-025 anchor (Kalshi-vs-PMUS
+  cross-venue premium; S-010's PMUS NBA-champion slug STILL
+  unresolvable — PMUS gateway enumeration flaking; the international
+  gamma slug nba-2027-champion resolves but is the wrong venue for
+  the PMUS-specific test).
 
-## Econ / Fed (curated, verified 2026-10-18)
+## Econ / Fed (curated, verified 2026-10-21)
 
-- RESOLVED Oct 14 — September CPI: 0.59% m/m, 3.7% y/y (BLS API
-  CUUR0000SA0, via S-006). H-005/H-008/H-012/H-013 all reached
-  verdicts Oct 14 (all REJECTED).
 - Oct 27–28: FOMC meeting, decision Oct 28 2pm ET + press conference
-  (KXFEDDECISION-26OCT legs: H26/H25/H0/C25/C26, verified 2026-10-07;
-  FedWatch via S-003). Fed blackout DAY 4 (Oct 17–27 — VERIFIED
-  2026-10-15, S-011 results/fomc_calendar.json). Blackout day-4 read:
-  H25 12/13, H0 87/88 (spreads still 1.0c — H-018); H-029 size
-  baseline day-1: H25 2,702 / H0 167,674 contracts top-of-book
-  YES-bid. FedWatch Oct-28 hike prob 15.5% (trade_date Oct 16
-  settle, no weekend settle), Kalshi H25 mid 12.5c → dev −3.0c vs
-  the Oct 17 baseline −2.0c (H-020 day-3, cumulative −1.0c drift).
-  H-030 day-1: Kalshi H0 87.5c vs PMUS no-change 86.5c → +1.0c.
-  Funds rate 3.75–4.00% since Sep 16, 2026 (Chair: Kevin Warsh).
+  2:30pm ET (CONFIRMED today via web search; no SEP/dot plot at this
+  meeting). Funds rate 3.75–4.00% since Sep 16, 2026. Fed blackout
+  DAY 5 (Oct 17–27 — VERIFIED 2026-10-15, S-011
+  results/fomc_calendar.json). Blackout day-5 read: H25 12/13, H0
+  87/88 (spreads still 1.0c — H-018); H-029 size baseline day-2:
+  H25 42,000 / H0 134,542 contracts top-of-book YES-bid. FedWatch
+  Oct-28 hike prob 15.5% (trade_date Oct 16 settle — no new settle
+  Oct 21, FRED down for maintenance); Kalshi H25 mid 12.5c → dev
+  −3.0c vs the Oct 17 baseline −2.0c (H-020 day-4, cumulative −1.0c).
+  H-030 day-2: Kalshi H0 87.5c vs PMUS no-change 88.5c → −1.0c.
+  H-033 anchor: December-leg overreaction test, baseline Oct 27.
 - Nov 18: FOMC minutes for the Oct 27–28 meeting (Fed calendar
   trackers; H-009 revival window)
 - Nov 10: October CPI (BLS schedule, 8:30am ET — confirmed 2026-10-12)
@@ -73,25 +69,22 @@ reset; curated entries verified via web search today.
 
 ## Politics (curated)
 
-- Nov 3: US midterm elections, 15 days out (Senate/House control;
-  T-001/T-002 anchor; H-026 anchor — Senate tail-lottery panel day-1
-  today: B45 premium −5.02c, A57 +0.08c — against the lottery story)
+- Nov 3: US midterm elections, 13 days out (Senate/House control;
+  T-001/T-002 anchor; H-026 day-3: B45 premium −3.23c, A57 −0.19c —
+  against the lottery story; H-027 day-2: FIRST violation +2.0c,
+  control 34.5c above the ladder interval [22.0, 32.5]; H-028 day-2:
+  Kalshi vs PMUS within ~1.5c, no ≥2c PMUS-move day yet)
 
 ## Awards / film (curated, verified 2026-10-18)
 
 - CLOSED Oct 18: 70th BFI London Film Festival — H-003 (b)
-  festival-close read fired Oct 18 (STALLED flag cleared): 12/14
-  mapped gala legs UNCHANGED (no YES bid, 1c ask wall intact);
-  Artificial the only mover (gained a 1c YES bid); Debut faded
-  slightly. The (a)→(b) buzz read is essentially flat — against
-  phase 1 of the hypothesis. NOTE: the first version of the read
-  script had an orderbook-indexing bug that faked a uniform +9c ask
-  repricing; caught by the Argon code review and corrected before
-  commit. Next reads (c) wide release, (d) +14d
-- Oct 26 – Nov 4: 39th Tokyo International Film Festival (CONFIRMED
-  2026-10-20 via web search: 10 days, opening film Sukiyaki, closing
-  film Colony; gala includes Behemoth!, Fjord, Wild Horse Nine —
-  three of H-003's mapped LFF films)
+  festival-close read fired Oct 18: 12/14 mapped gala legs UNCHANGED;
+  Artificial the only mover (gained a 1c YES bid). The (a)→(b) buzz
+  read is essentially flat — against phase 1. Next reads (c) wide
+  release, (d) +14d.
+- Oct 26 – Nov 4: 39th Tokyo International Film Festival (10 days;
+  gala includes Behemoth!, Fjord, Wild Horse Nine — three of H-003's
+  mapped LFF films; phase-1b note only, phase 1 printed flat)
 
 ## How to add one
 
diff --git a/scanner/h31_ningbo_read.py b/scanner/h31_ningbo_read.py
new file mode 100644
index 0000000..cecffb6
--- /dev/null
+++ b/scanner/h31_ningbo_read.py
@@ -0,0 +1,167 @@
+#!/usr/bin/env python3
+"""H-031 day-N read: Ningbo Open home-nation premium, Polymarket vs Kalshi.
+
+dev = PM outcome price - Kalshi YES mid, per player leg.
+Splits legs by player nationality (Chinese vs non-Chinese).
+Free: Kalshi API + Polymarket Gamma public API.
+Appends to results/h31_ningbo.jsonl. Fail-loud on fetch errors.
+"""
+import datetime
+import json
+import sys
+import urllib.parse
+import urllib.request
+
+CHINESE = {"Guo Hanyu", "Yuan Yue", "Wang Xinyu", "Xinyu Wang", "Wang Yafan",
+           "Bai Zhuoxuan", "Xiyu Wang", "Ma Yexin", "Zhu Lin", "Zhang Shuai",
+           "Zheng Qinwen", "Wei Sijia"}
+
+UA = {"User-Agent": "kalshi-lab/1.0"}
+KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
+
+
+def get(url, timeout=30):
+    req = urllib.request.Request(url, headers=UA)
+    return json.load(urllib.request.urlopen(req, timeout=timeout))
+
+
+def gamma_ningbo():
+    seen = {}
+    for page in range(1, 6):
+        data = get("https://gamma-api.polymarket.com/public-search?q=Ningbo"
+                   + (f"&page={page}" if page > 1 else ""))
+        evs = data if isinstance(data, list) else data.get("events", [])
+        if not evs:
+            break
+        for e in evs:
+            if "Ningbo" in (e.get("title") or "") and e.get("slug"):
+                seen[e["slug"]] = e
+    return seen
+
+
+def kalshi_ningbo():
+    out, cursor = [], None
+    while True:
+        url = (f"{KALSHI}/markets?series_ticker=KXWTAMATCH&limit=200"
+               f"&status=open" + (f"&cursor={cursor}" if cursor else ""))
+        d = get(url)
+        for m in d.get("markets", []):
+            if "ningbo" in (m.get("rules_primary") or "").lower():
+                out.append(m)
+        cursor = d.get("cursor")
+        if not cursor:
+            break
+    return out
+
+
+def kalshi_mid(c, ticker):
+    """Canonical orderbook_fp parse: YES/NO lists are BIDS ascending;
+    best bid = last element; YES ask = 1 - best NO bid. (AGENTS.md)"""
+    ob = c.get_orderbook(ticker, depth=10).get("orderbook_fp", {}) or {}
+
+    def best_bid(key):
+        lvls = [(float(p), float(q)) for p, q in (ob.get(key) or [])
+                if p is not None and float(q or 0) > 0]
+        return max((p for p, _ in lvls), default=None)
+
+    yb, nb = best_bid("yes_dollars"), best_bid("no_dollars")
+    if yb is None or nb is None:
+        return None
+    return (yb + (1.0 - nb)) / 2.0
+
+
+def main():
+    sys.path.insert(0, ".")
+    from live_trade import client  # prod-only client
+    c = client()
+
+    gamma = gamma_ningbo()
+    kalshi = kalshi_ningbo()
+    print(f"gamma Ningbo events: {len(gamma)}; kalshi Ningbo markets: {len(kalshi)}",
+          file=sys.stderr)
+
+    # index kalshi legs by player name
+    by_player = {}
+    for m in kalshi:
+        p = (m.get("yes_sub_title") or "").strip()
+        if p:
+            by_player.setdefault(p.lower(), []).append(m)
+
+    day = datetime.date.today().isoformat()
+    now = datetime.datetime.now(datetime.timezone.utc)
+    rows = []
+    for slug, e in gamma.items():
+        # liveness: only upcoming matches (startTime in the future)
+        try:
+            st = datetime.datetime.fromisoformat(
+                (e.get("startTime") or "").replace("Z", "+00:00"))
+        except Exception:
+            st = None
+        if st is not None and st <= now:
+            continue
+        mkts = e.get("markets") or []
+        if not mkts:
+            ev = get("https://gamma-api.polymarket.com/events?slug="
+                     + urllib.parse.quote(slug))
+            ev = ev[0] if isinstance(ev, list) and ev else {}
+            mkts = ev.get("markets") or []
+        # main match-winner market only: question == event title
+        title = (e.get("title") or "").strip()
+        mk = next((m for m in mkts
+                   if (m.get("question") or "").strip() == title), None)
+        if mk is None:
+            continue
+        outs = mk.get("outcomes") or []
+        prices = mk.get("outcomePrices") or []
+        if isinstance(outs, str):  # Gamma sometimes returns repr-strings
+            import ast
+            try:
+                outs = ast.literal_eval(outs)
+            except Exception:
+                outs = []
+        if isinstance(prices, str):
+            import ast
+            try:
+                prices = ast.literal_eval(prices)
+            except Exception:
+                prices = []
+        if not outs or not prices:
+            continue
+        for out, pr in zip(outs, prices):
+            out = str(out).strip()
+            row = {"day": day, "gamma_slug": slug,
+                   "gamma_title": e.get("title"), "player": out,
+                   "pm_price": float(pr), "is_chinese": out in CHINESE,
+                   "kalshi_ticker": None, "kalshi_mid": None, "dev_c": None}
+            cand = by_player.get(out.lower())
+            if cand:
+                m = cand[0]
+                row["kalshi_ticker"] = m["ticker"]
+                mid = kalshi_mid(c, m["ticker"])
+                row["kalshi_mid"] = mid
+                if mid is not None:
+                    row["dev_c"] = round((float(pr) - mid) * 100, 2)
+            rows.append(row)
+
+    with open("results/h31_ningbo.jsonl", "a") as f:
+        for r in rows:
+            f.write(json.dumps(r) + "\n")
+
+    paired = [r for r in rows if r["dev_c"] is not None]
+    ch = [r["dev_c"] for r in paired if r["is_chinese"]]
+    nc = [r["dev_c"] for r in paired if not r["is_chinese"]]
+
+    def mean(x):
+        return sum(x) / len(x) if x else float("nan")
+    print(f"legs: {len(rows)} total, {len(paired)} paired")
+    print(f"Chinese legs: n={len(ch)} mean dev {mean(ch):+.2f}c  (predicts >=+2c)")
+    print(f"non-Chinese legs: n={len(nc)} mean dev {mean(nc):+.2f}c  (predicts within +-1c)")
+    for r in paired:
+        tag = "CN" if r["is_chinese"] else "  "
+        km = f"{r['kalshi_mid'] * 100:5.1f}" if r["kalshi_mid"] is not None else "  ---"
+        print(f"  {tag} {r['player'][:22]:24s} PM {r['pm_price'] * 100:5.1f} "
+              f"Kalshi {km} dev {r['dev_c']:+.2f}c")
+
+
+if __name__ == "__main__":
+    main()
diff --git a/scanner/hypotheses.md b/scanner/hypotheses.md
index 5c5d4f9..f960d46 100644
--- a/scanner/hypotheses.md
+++ b/scanner/hypotheses.md
@@ -194,6 +194,15 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   hypothesis direction; the <2h bucket remains empty (needs the
   evening-PT read the watch owner was flagged about 9 times).
   Last new data Oct 18 (day 2) — not STALLED. Stays TESTING.
+  2026-10-21: NO NEW SNAPSHOT — tennis_clv.py still quota-blocked
+  (Odds API 0 remaining, 500/500 used; the /odds call returns a
+  quota-error string and the script dies with TypeError on
+  string-indices, same as Oct 19–20 — it does not fail loud).
+  Standing data: 205 rows / 15 snapshots, 67 underdog legs,
+  mean dev_c +1.12c, 63/67 positive — still opposite of the
+  hypothesis direction; the <2h bucket remains empty (needs the
+  evening-PT read the watch owner was flagged about 9 times).
+  Last new data Oct 18 (day 3) — not STALLED. Stays TESTING.
 - **Verdict:** pending.
 
 ### H-002 — Books and Kalshi diverge more in-play than pre-game
@@ -362,6 +371,8 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   festival's gala (Oct 26–Nov 4, verified today) — a natural phase-1b
   follow-up, but phase 1 printed flat at LFF so it stays a note, not a
   new hypothesis (learnings constraint). Stays TESTING.
+  2026-10-21: no change — next reads (c) wide release, (d) +14d. Last
+  substantive data Oct 18 (day 3); not STALLED. Stays TESTING.
 ### H-006 — Divisional underdog premium on Kalshi NFL moneylines
 - **Proposed:** 2026-10-03
 - **Status:** TESTING
@@ -534,6 +545,22 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   MIA@NYJ) + MNF Oct 26 KC@SEA close the window Oct 26; verdict
   after. Note: interim uses latest pre-kickoff reads; the final
   verdict uses ~24h-out reads per the Test. Stays TESTING.
+  2026-10-21 (interim, latest pre-kickoff read per leg from
+  clv_snapshots.jsonl; game-code split re-derived with the 7-char
+  date prefix — the 6-char parse silently put every game in
+  non-div): 14 divisional underdog legs — mean dev +0.17c, median
+  +0.59c; 41 non-divisional underdog legs — mean +0.07c, median
+  +0.14c. Gap (div − nondiv) = +0.11c mean — direction matches
+  the predicted divisional premium but remains far below the
+  predicted ≥+2c; div sample 14/15 (one short of the bar).
+  Divisional legs range −2.91c (CIN) to +0.98c (TEN). DATA FREEZE
+  WARNING: clv_snapshots.jsonl's last row is 2026-10-18T23:18Z —
+  the 2h watch's NFL snapshots are quota-blocked too (Odds API 0
+  remaining), so the Oct 25 slate and MNF Oct 26 reads only land
+  if the quota resets before Oct 24–25; otherwise the verdict uses
+  the frozen Oct 18 panel. Note: interim uses latest pre-kickoff
+  reads; the final verdict uses ~24h-out reads per the Test after
+  the window closes Oct 26. Stays TESTING.
 - **Verdict:** —
 
 ### H-004 — Daily weather ladders overprice warmth
@@ -563,6 +590,12 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   artifact); the NWS grid box must match the settlement station.
   S-002 now consumed by this hypothesis (21-day clock reset ~Nov 10).
   Stays TESTING.
+  2026-10-21 (day-2, via h4_weather_read.py, this cron): NYC bias
+  −0.75°F (AGAINST the predicted warm direction), CHI +0.97°F (in
+  the predicted direction, below the ~2°F bar); LAX failed the
+  completeness gate (3 two-sided, 3 zero-bid — honest error row, no
+  fabricated mean). Panel (n=3 city-days): mixed signs, too thin for
+  a verdict. Stays TESTING.
 - **Verdict:** —
 
 ### H-005 — September CPI ladder overprices the high tail
@@ -897,6 +930,12 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   two-sided), seventh thin day out of thirteen. Still 4 fit reads,
   mean −0.23c — against the predicted ≥+0.75c and far too thin for a
   verdict. Operational note stands. Stays TESTING.
+  2026-10-21 (day 14, via hypothesis_reads.py --h10): KXBTCD-26OCT2112
+  thin again near $84k — kink_fit_c not computable (needs ≥4
+  two-sided), eighth thin day out of fourteen. Still 4 fit reads,
+  mean −0.23c — against the predicted ≥+0.75c and far too thin for a
+  verdict. Operational note stands (flagged since 10-10). Stays
+  TESTING.
 - **Verdict:** —
 
 ### H-011 — Daily BTC ladder overprices at-the-money volatility
@@ -961,6 +1000,11 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   −0.634 / −0.497, mean ≈ −0.22 vol pts — against the predicted
   ≥+0.3 premium (n=5). This cron does not own collection. Stays
   TESTING.
+  2026-10-21: still 5 rows (Oct 12, 13, 14, 16, 17) — the watch's
+  14:12 PT runs Oct 18–20 wrote nothing new (self-skips on unlisted
+  ladders, normal per design). Diffs mean ≈ −0.22 vol pts — against
+  the predicted ≥+0.3 premium (n=5). This cron does not own
+  collection. Stays TESTING.
 - **Verdict:** —
 
 ---
@@ -1183,6 +1227,13 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   all EMPTY. 0/42 eliminated-leg-days with bid ≥2c — still against
   the hypothesis (REJECT bar ≤20%; predicts ≥50% stale). World
   Series: MIL vs TB, Game 1 Fri Oct 23 at MIL. Stays TESTING.
+  2026-10-21 (day 10, via hypothesis_reads.py --h14, this cron):
+  no new eliminations (WS starts Friday). Live legs: TB 36/37 (mid
+  36.5), MIL 63/64 (mid 63.5). Eliminated legs SD/NYY/ATL (Oct 7) +
+  CWS (Oct 10) + LAD (Oct 15) + CLE (Oct 19) all EMPTY order books.
+  0/49 eliminated-leg-days with bid ≥2c — still against the
+  hypothesis (REJECT bar ≤20%; predicts ≥50% stale). WS Game 1 Fri
+  Oct 23 at MIL. Stays TESTING.
 - **Verdict:** —
 
 ### H-015 — Pennant-winner momentum: Kalshi WS legs trade rich vs book outrights after the LCS clinch
@@ -1254,6 +1305,12 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   still informs the momentum-decay question. MIL day-3 decay read
   still pending quota as well. World Series: MIL vs TB, Game 1 Fri
   Oct 23 at MIL. Stays TESTING.
+  2026-10-21: STILL QUOTA-BLOCKED (Odds API 0 remaining, 500/500
+  used) — the TB AL day-1 momentum read and the MIL day-3 decay
+  read both wait on the monthly reset. Kalshi side: TB 36/37 (mid
+  36.5), MIL 63/64 (mid 63.5). The day-1/day-3 timings are blown;
+  the level reads still inform the momentum-decay question when
+  quota returns. Stays TESTING.
 - **Verdict:** —
 
 ---
@@ -1322,6 +1379,10 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   post-clinch elimination. Σ still inside the 98–102c reject band.
   World Series: MIL vs TB, Game 1 Fri Oct 23 at MIL (best record
   103-59 hosts). Stays TESTING.
+  day-8 (2026-10-21, via the --h14 reads, this cron): Σ = 100.0c
+  on the 2 live legs (MIL 63/64 → 63.5, TB 36/37 → 36.5); CLE's leg
+  still cleared to EMPTY. Σ still inside the 98–102c reject band.
+  World Series Game 1 Fri Oct 23 at MIL. Stays TESTING.
 - **Verdict:** —
 
 ---
@@ -1388,6 +1449,11 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   blocked — S-010's PMUS NBA-champion slug unresolvable today (the
   gateway's large-response endpoints flaked 100% across 20+
   attempts; only /bbo works and it needs the slug). Stays TESTING.
+  day-7 (2026-10-21, via hypothesis_reads.py --h17, this cron):
+  17/30 legs two-sided (13 not two-sided, excluded), Σ = 102.0c on
+  two-sided-leg mids — still inside the 98–102c reject band.
+  Opening night PLAYED last night (tripleheader done). Featured
+  teams' legs recorded for the narrative-drift note. Stays TESTING.
 - **Verdict:** —
 
 ---
@@ -1452,6 +1518,15 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   day-1 of the H-029 size-withdrawal baseline (Oct 20–22 vs
   Oct 26–27). Blackout window runs Oct 17–27; decision Oct 28
   2pm ET. Row in results/h18_fed_spreads.jsonl. Stays TESTING.
+  day-6 (2026-10-21, BLACKOUT DAY 5, via hypothesis_reads.py --h18,
+  this cron): H25 bid 12 ask 13 (1.0c), H0 bid 87 ask 88 (1.0c) —
+  spreads still 1.0c on both two-sided legs, matching the full
+  baseline (Oct 7–8 seeded + Oct 15–16, all 1.0c). No blackout
+  widening on day 5. H-029 baseline day-2: H25 YES-bid size 42,000
+  contracts, H0 134,542 (day-1: 2,702 / 167,674). Baseline window
+  Oct 20–22; decision-week Oct 26–27. Blackout window runs
+  Oct 17–27; decision Oct 28 2pm ET (confirmed today via web
+  search). Row in results/h18_fed_spreads.jsonl. Stays TESTING.
 - **Verdict:** —
 
 ---
@@ -1524,6 +1599,10 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   hypothesis — starts with WS Game 1 Fri Oct 23 (MIL hosts TB);
   the S-012 paid pull rides the quota reset. H-024's Game 1
   rest-vs-rust read fires the same morning. Stays TESTING.
+  2026-10-21: ALCS control sample stays CLOSED at 1 read (Game 4:
+  TB dev +1.58c). WS-game sample starts with Game 1 Fri Oct 23
+  (MIL hosts TB, 8pm ET); the S-012 paid pull rides the quota
+  reset (still 0 remaining today). Stays TESTING.
 - **Verdict:** —
 
 ---
@@ -1579,6 +1658,17 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   Metric: dev_Oct27 − dev_Oct17 ≤ −3c; REJECT if the dev is flat or
   rises into the decision. Blackout window runs Oct 17–27; decision
   Oct 28 2pm ET. Stays TESTING.
+  day-4 (2026-10-21, blackout day 5, via the --h18 read, this cron):
+  Kalshi H25 mid 12.5c (12/13); FedWatch Oct-28 hike prob 15.5%
+  (trade_date Oct 16 settle — NO NEW SETTLE: fedwatch_pull.py failed
+  twice today, FRED's api.stlouisfed.org is down for scheduled
+  maintenance, so the EFFR leg can't fetch; transient outage, not a
+  code bug) → dev = −3.0c vs the Oct 17 baseline dev of −2.0c.
+  Cumulative move −1.0c — in the predicted direction (drifts down)
+  but far from the ≤−3c bar with 6 days left. Metric:
+  dev_Oct27 − dev_Oct17 ≤ −3c; REJECT if the dev is flat or rises
+  into the decision. Blackout window runs Oct 17–27; decision Oct 28
+  2pm ET. Stays TESTING.
 - **Verdict:** —
 
 ---
@@ -1596,6 +1686,16 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   tec-nba-champ-2026-07-01-* slugs are in the Oct 13 cached
   enumeration but the 2026-27 season slug is unknown. Trial window to
   Oct 25; retry daily.
+- **2026-10-21 retry:** STILL BLOCKED. PMUS gateway
+  (gateway.polymarket.us) volume pages flake deterministically
+  (IncompleteRead ~260KB even at limit=100); /bbo probes on guessed
+  slugs (tec-nba-champ-2026-10-20-{ny,okc},
+  tec-nba-champ-2027-06-01-ny, last season's -2026-07-01-ny) all
+  miss. NOTE: the INTERNATIONAL gamma-api.polymarket.com search
+  WORKS today and resolves `nba-2027-champion` (36 open markets) —
+  but that is the wrong venue for this PMUS-specific test; retargeting
+  H-025 to Kalshi-vs-international would be a new design, not this
+  one. The Oct 20–22 window is nearly blown; trial window to Oct 25.
 - **Market(s):** KXNBA-27 (Kalshi) vs PMUS NBA champion futures
 - **Hypothesis:** Kalshi KXNBA-27 featured-team legs trade ≥2c rich vs
   Polymarket US NBA champion mids on Oct 20–22, while non-featured
@@ -1673,6 +1773,16 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   cheapness — the panel tests the persistence of the gap, not just
   its sign. Row in results/h26_tail_reads.jsonl. Panel runs daily
   through Nov 2. Stays TESTING.
+  day-3 (2026-10-21, via scanner/h26_tail_read.py, this cron):
+  B45 model 12.16c, Kalshi 9/10 mid 9.5c → premium −2.66c; A57 model
+  2.46c, Kalshi 1/2 mid 1.5c → premium −0.96c. Panel means (n=4):
+  B45 −3.23c, A57 −0.19c — B45 trades persistently below the model
+  while A57 sits near it; still against the predicted ≥+3c premium
+  on both tails. Caveat stands (Flash red-team): a negative
+  "premium" could be model tail overfatness (Gaussian copula) as
+  much as market cheapness — the panel tests the persistence of the
+  gap, not just its sign. Row in results/h26_tail_reads.jsonl.
+  Panel runs daily through Nov 2. Stays TESTING.
 - **Verdict:** —
 
 ---
@@ -1756,6 +1866,15 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   0.0c, inside the band, neutral on day 1 (day-0 was also 0.0c).
   Row in results/h27_control_reads.jsonl. Panel runs daily through
   Nov 2. Stays TESTING.
+  day-2 (2026-10-21, via h27_control_read.py, this cron): ladder
+  interval [22.0c, 32.5c] (E51 8.0 + E52 6.5 + E53 3.5 + E54 1.5 +
+  E55 1.0 + E56 0.5 + E57 0.5 + A57 1.5 = 22.0; E50 10.5 → hi 32.5);
+  CONTROLS-2026-R mid 34.5c (bid 0.34 / no-bid 0.65) → violation
+  +2.0c — the FIRST violation (days 0–1 were 0.0c): the control leg
+  now sits 2.0c ABOVE the ladder-implied interval. Mean |violation|
+  (n=3) = 0.67c — far below the persistent ≥2c bar so far, but the
+  first directional break. Row in results/h27_control_reads.jsonl.
+  Panel runs daily through Nov 2. Stays TESTING.
 - **Verdict:** —
 
 ---
@@ -1794,6 +1913,11 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
   S-017 → TRIAL, window to Oct 27). Row in
   results/s17_control_compare.jsonl. Daily reads through Nov 2.
   Stays TESTING.
+  day-2 (2026-10-21, via s17_control_compare.py, this cron): Kalshi
+  vs PMUS devs — House D +0.85c, House R −0.85c, Senate R −1.5c,
+  Senate D −0.5c. Both venues still agree within ~1.5c; the lag
+  test's trigger (a ≥2c PMUS-move day) has not fired yet, so no
+  concordance observation. Daily reads through Nov 2. Stays TESTING.
 - **Verdict:** —
 
 ---
@@ -1806,6 +1930,7 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Mechanism:** H-018's spreads have sat at 1.0c through 5 blackout days (Oct 17–20) — if makers managed jump risk via spreads, they'd have widened by now; with spreads pinned at the 1c minimum increment, the remaining margin is depth. Flash triage 20/20: "flawless microstructural grounding." If size is flat into the decision, the withdrawal story dies — that flat result falsifies it. (Different cut from H-018's SPREADS and H-020's LEVEL drift: this is DEPTH.)
 - **Test:** anchor the Oct 27–28 FOMC meeting (decision Oct 28 2pm ET; blackout Oct 17–27 per S-011). Daily ~9am PT Oct 20–27 via the extended hypothesis_reads.py --h18 (book_depth records top-of-book YES-bid size; a complete YES-bid withdrawal records size 0, not missing — that IS the signal). Baseline window Oct 20–22 vs decision-week Oct 26–27. Metric: median top-of-book YES-bid size per window on H25/H0. Predicts ≥40% contraction. REJECT if contraction ≤10%. Free (Kalshi only).
 - **Result:** day-1 baseline (2026-10-20, via the extended --h18, this cron): H25 YES-bid size 2,702 contracts (bid 12/ask 13), H0 167,674 contracts (bid 87/ask 88). Baseline window Oct 20–22; decision-week Oct 26–27. Row in results/h18_fed_spreads.jsonl (bid_size field). Stays TESTING.
+  day-2 (2026-10-21, via the extended --h18, this cron): H25 YES-bid size 42,000 contracts (bid 12/ask 13), H0 134,542 (bid 87/ask 88) — H25 depth jumped 15x overnight (2,702 → 42,000) while H0 eased ~20% (167,674 → 134,542); no uniform withdrawal yet. Baseline window Oct 20–22; the decision-week read (Oct 26–27) tests the ≥40% contraction. Row in results/h18_fed_spreads.jsonl. Stays TESTING.
 - **Verdict:** —
 
 ---
@@ -1818,6 +1943,7 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Mechanism:** Kalshi's Fed book is retail-heavy (H-020's dovish-drift test); PMUS's rdc macro book draws a different crowd; the contracts aren't fungible so the gap persists unarbitraged. Flash triage 18/20: "completely unblocked, high-falsifiability cross-venue basis test." If |dev| ≤ 0.5c throughout, the segmentation story dies — that tight read falsifies it. (Different cut from H-018/H-020's Kalshi-INTERNAL reads and T-010's Kalshi-vs-professional-FedWatch: this is retail-venue parity.)
 - **Test:** anchor the Oct 28 2pm ET decision. Daily ~9am PT Oct 20–28 via scanner/h30_fed_xvenue.py (Kalshi H0 mid via order book + PMUS no-change BBO mid; stub/wide books rejected, zero-bid legs voided). Metric: mean |dev| over ~9 days, dev = Kalshi H0 mid − PMUS no-change mid. Predicts ≥ 1.5c. REJECT if ≤ 0.5c. Free (Kalshi + PMUS keyless gateway /bbo). Day-1 today.
 - **Result:** day-1 (2026-10-20, via the new h30_fed_xvenue.py, this cron; argon-reviewed): Kalshi H0 mid 87.5c (87/88) vs PMUS no-change 86.5c → dev +1.0c — between the 0.5c reject bar and the 1.5c predict bar, neutral on day 1. Row in results/h30_fed_xvenue.jsonl. Daily reads through Oct 28. Stays TESTING.
+  day-2 (2026-10-21, via h30_fed_xvenue.py, this cron): Kalshi H0 mid 87.5c (87/88) vs PMUS no-change 88.5c → dev −1.0c — flipped sign from day-1 (+1.0c); mean |dev| (n=2) = 1.0c, between the 0.5c reject bar and the 1.5c predict bar, neutral. Row in results/h30_fed_xvenue.jsonl. Daily reads through Oct 28. Stays TESTING.
 - **Verdict:** —
 
 ---
@@ -1832,3 +1958,86 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Test:** daily Oct 20–25. Per match: dev = PM price − Kalshi mid for the same player leg; split legs by player nationality (Chinese vs not). Metric: mean dev on Chinese legs vs non-Chinese legs. Predicts Chinese mean dev ≥ +2c AND non-Chinese within ±1c. REJECT if Chinese mean dev ≤ +0.5c. INCONCLUSIVE if fewer than 4 Chinese-player legs are observable (sample risk is real: Guo Hanyu may be the only Chinese singles player, and early rounds are already played). Free (Kalshi + Polymarket Gamma public API).
 - **Result:** —
 - **Verdict:** —
+  day-1 (2026-10-21, via the new scanner/h31_ningbo_read.py, this
+  cron; argon review pending before commit): 8 paired legs (all
+  non-Chinese — Eala, Shnaider, Jovic, Paolini, Rybakina,
+  Kudermetova, Kawa, Bencic), mean dev +0.00c — the two venues
+  agree to the cent on every leg, dead flat inside the ±1c
+  non-Chinese band. Chinese legs: n=0 (no Chinese singles players
+  in the paired set; Guo Hanyu is doubles-only on Gamma and Kalshi
+  lists no doubles legs) — the INCONCLUSIVE condition (<4
+  Chinese-player legs) holds on day 1. MEASUREMENT LESSON: the
+  first run paired RESOLVED/duplicate Gamma events (stale 0/100
+  prices, devs up to +89.5c); the script now filters to upcoming
+  matches only (startTime > now) and the main match-winner market
+  (question == event title) — the contaminated 50 rows were wiped
+  before the clean read. Row set in results/h31_ningbo.jsonl.
+  Tournament runs through Oct 25; daily reads continue. Stays
+  TESTING.
+
+---
+
+### H-032 — WS series legs: Kalshi vs PMUS cross-venue gap on post-game mornings
+- **Proposed:** 2026-10-21
+- **Status:** PROPOSED (Flash-triage winner #1, 2026-10-21: 16/20 —
+  strongest structural mechanism of the batch: overnight maker
+  withdrawal + differential repricing speed; multi-event panel)
+- **Market(s):** Kalshi KXMLB-26 vs PMUS WS winner
+  (tec-mlb-champ-2026-09-27-{mil,tb}, resolved slugs from S-009)
+- **Hypothesis:** on the mornings after each World Series game
+  (Oct 24–Nov 1), |Kalshi series mid − PMUS series mid| ≥ 1.5c on
+  the MIL/TB legs — the two venues' futures books reprice at
+  different speeds overnight after games.
+- **Mechanism:** venue segmentation + differential repricing speed:
+  WS games end late (often post-11pm ET); Kalshi's overnight book
+  suffers maker withdrawal and un-canceled passive retail quotes
+  while PMUS flagship books (maker rebate, deeper) reprice; the
+  contracts aren't fungible so the morning gap persists
+  unarbitraged. If |dev| ≤ 0.5c on post-game mornings, the
+  segmentation story dies — that tight read falsifies it.
+  (Different cut from H-015's Kalshi-vs-books pennant momentum and
+  H-016's Kalshi-internal adding-up: this is cross-venue series
+  legs, overnight timing.)
+- **Test:** anchor WS Games 1–7 (Oct 23–31; MIL hosts G1–2, TB
+  hosts G3–5). Mornings Oct 24–Nov 1 after each played game (~9am
+  PT): dev = Kalshi KXMLB-26 YES mid − PMUS WS-winner BBO mid per
+  team (PMUS side via the S-009 /bbo path; Kalshi side via the
+  --h14 reads). Metric: mean |dev| over ~4–7 post-game mornings.
+  Predicts ≥ 1.5c. REJECT if ≤ 0.5c. Free (Kalshi + PMUS keyless
+  gateway). Collection starts Oct 24 (this cron).
+- **Result:** —
+- **Verdict:** —
+
+---
+
+### H-033 — December FOMC legs: overreaction to the October decision
+- **Proposed:** 2026-10-21
+- **Status:** PROPOSED (Flash-triage winner #2, 2026-10-21: 15/20 —
+  clean 3-read macro test of retail event extrapolation vs the
+  professional rates market)
+- **Market(s):** KXFEDDECISION-26DEC (December meeting) vs CME
+  FedWatch December hike probability (S-003)
+- **Hypothesis:** Kalshi's December FOMC decision legs overreact to
+  the October 28 decision — |Δ(Kalshi Dec-hike mid − FedWatch Dec
+  hike prob)| ≥ 3c between the Oct 27 baseline and Oct 29, as
+  retail extrapolates the realized October outcome while FedWatch
+  anchors to fed funds futures.
+- **Mechanism:** recency/over-extrapolation in Kalshi's retail-heavy
+  Fed book vs the professional rates market. If |Δdev| ≤ 1c, the
+  overreaction story dies — that tight read falsifies it.
+  (Different cut from H-018/H-020's October-meeting reads and
+  H-030's October cross-venue parity: this is inter-meeting
+  conditional-expectation elasticity.)
+- **Test:** anchor the Oct 28 2pm ET decision (verified 2026-10-21
+  via web search). Oct 27 9am PT baseline, Oct 28 3pm PT
+  (post-decision/presser), Oct 29 9am PT: dev = Kalshi Dec-hike
+  YES mid − CME FedWatch December hike probability (S-003
+  fedwatch_pull.py; note: FRED was down for maintenance Oct 21 —
+  retry if the package still fails). Metric: |dev_Oct29 −
+  dev_Oct27|. Predicts ≥ 3c. REJECT if ≤ 1c. Free (Kalshi +
+  S-003). Requires the December KXFEDDECISION event to be listed —
+  verify day-1 (Oct 27 run), fail cleanly if not. Collection starts
+  Oct 27 (this cron).
+- **Result:** —
+- **Verdict:** —
+
diff --git a/scanner/learnings.md b/scanner/learnings.md
index 42bec8a..e213e21 100644
--- a/scanner/learnings.md
+++ b/scanner/learnings.md
@@ -48,6 +48,14 @@ before drafting new candidates — it is the "don't repeat this" list.
 
 ## Method
 
+- **Gamma duplicate-event trap (2026-10-21).** Polymarket's international
+  search returns resolved/duplicate events alongside live ones — pairing
+  their stale 0/100 outcome prices against Kalshi mids faked devs up to
+  +89.5c on H-031's first run. Filter to upcoming matches only
+  (event startTime > now) AND the main match-winner market (market
+  question == event title); outcomePrices sometimes arrive as
+  repr-strings needing ast.literal_eval. The contaminated 50 rows were
+  wiped before the clean read.
 - **Worst-bid indexing bug (2026-10-18).** A new close-read script indexed
   worst bids wrong and faked a uniform +9c repricing across 14 legs.
   Caught by Argon before commit. Lesson: any "everything moved together"
diff --git a/scanner/sources.md b/scanner/sources.md
index 985f009..c8c282d 100644
--- a/scanner/sources.md
+++ b/scanner/sources.md
@@ -415,6 +415,14 @@ proposal is "same API, different endpoint," it's lazy — skip it.
   endpoint works and it needs the slug. The 2026-27 NBA champion
   slug remains unresolvable. H-025 stays PROPOSED. Trial window to
   Oct 25; retry daily.
+  2026-10-21 — STILL BLOCKED: volume pages flake deterministically
+  (IncompleteRead ~260KB even at limit=100); /bbo probes on guessed
+  slugs (tec-nba-champ-2026-10-20-{ny,okc},
+  tec-nba-champ-2027-06-01-ny, last season's -2026-07-01-ny) all
+  miss. NOTE: the INTERNATIONAL gamma-api.polymarket.com search
+  works fine and resolves `nba-2027-champion` (36 open markets) —
+  wrong venue for H-025 (PMUS-specific); retargeting would be a new
+  design. Trial window to Oct 25; retry daily.
 
 
 ### S-011 — Official FOMC calendar feed (meetings, decisions, minutes, blackouts)
@@ -475,6 +483,10 @@ proposal is "same API, different endpoint," it's lazy — skip it.
   (500/500 used, 0 remaining) — the Game 5 pre-game read never fired
   and the Game 6 read (tonight 8pm ET) can't fire today. Both ride
   the first day quota returns. Trial window to Oct 24 stands.
+  2026-10-21 — STILL QUOTA-BLOCKED (0 remaining): the WS-game sample
+  (the actual H-019 hypothesis) starts with Game 1 Fri Oct 23; the
+  S-012 paid pull fires on the first day quota returns. Trial
+  window to Oct 24 stands.
 
 ---
 
@@ -605,3 +617,23 @@ proposal is "same API, different endpoint," it's lazy — skip it.
 - **Cost:** free.
 - **Feeds:** T-001 / T-002 / H-026 / H-027 / H-028 — the entire Senate/House control cluster gets an independent fundamental: candidate fundraising differentials as a win-probability input alongside the copula model and PMUS cross-checks. Genuinely novel provider (nobody in the lab taps campaign finance).
 - **Trial bar:** within 7 days, pull Q3 fundraising totals for the 14 competitive Senate races, build results/s20_fec_first.json, and show it consumed by ≥1 thesis evaluation (T-002 model input or T-001 cross-check).
+
+---
+
+### S-021 — Polymarket international Gamma API (global-venue cross-venue book)
+- **Proposed:** 2026-10-21
+- **Status:** PROPOSED
+- **Integration:** SELF — keyless REST (gamma-api.polymarket.com/public-search + /events?slug=; verified working 2026-10-21: Ningbo search returns 25 events, outcomePrices sometimes arrive as repr-strings needing ast.literal_eval, paginated shape is {'events': [...]}, filter to startTime > now + main match-winner market (question == title) to avoid resolved/duplicate events). No signup, no key.
+- **Cost:** free, no API credits.
+- **Feeds:** H-031 (the Ningbo home-nation test is DEFINED on this venue — its global user base is where the home-nation mechanism can operate; day-1 read live in results/h31_ningbo.jsonl); any future Kalshi-vs-international cross-venue test. Genuinely novel provider: the lab's cross-venue work has been PMUS-US only; this is the international exchange with a different (global) account base — directly addresses the 2026-10-20 venue-demographics learning.
+- **Trial bar:** within 7 days, build the first Kalshi-vs-Gamma comparison dataset into results/ (H-031's day-1: 8 paired legs, mean dev 0.00c — already exists) and show it consumed by ≥1 hypothesis evaluation (H-031's daily reads).
+
+---
+
+### S-022 — Philly Fed Survey of Professional Forecasters (professional CPI consensus)
+- **Proposed:** 2026-10-21
+- **Status:** PROPOSED
+- **Integration:** SELF — keyless download (philadelphiafed.org SPF data files, CSV/Excel; no signup, no key). Quarterly release; Q4 2026 survey is out.
+- **Cost:** free; ~1 request/quarter.
+- **Feeds:** T-009 (the nowcast-error thesis's fair-value stool is nowcast + BLS + model — the SPF adds the professional-forecaster consensus leg, the benchmark Flash's 2026-10-21 triage said retail isn't wrong to track); any future CPI hypothesis. Genuinely novel provider (nobody in the lab taps forecaster surveys).
+- **Trial bar:** within 7 days, pull the Q4 SPF CPI median forecasts (headline + core, current-quarter and year-ahead) into results/s22_spf_first.json and show it consumed by ≥1 thesis or hypothesis evaluation (T-009 input or a CPI-cluster comparison).
diff --git a/scanner/watch_batch_0812_20261021.py b/scanner/watch_batch_0812_20261021.py
new file mode 100644
index 0000000..88720c5
--- /dev/null
+++ b/scanner/watch_batch_0812_20261021.py
@@ -0,0 +1,181 @@
+#!/usr/bin/env python3
+"""Batch calibration + paper-Kelly rows for the 08:12 PT 2026-10-21 watch run.
+
+Fairs computed fresh this run:
+- T-001: senate_model.py live (rho=0.65) -> 61.3% vs CONTROLS-2026-D 65/66
+  (sp1, mid 65.5; gap 4.2c < 8c); Polymarket 65.5 (0c vs Kalshi < 5c ->
+  no cross-check note). 14/14 competitive races on market quotes. No fire.
+- T-002: senate_model.py --dist (rho=0.65) printout; TRUE sim tails via raw
+  simulate() totals (AGENTS.md lesson 2026-10-14): computed below from
+  assemble_probs live quotes (n=40000, seed=7, draw-consistent with bins).
+  Mids from this run's reads (1515Z), spreads 1c all <=8c; E56/E57 ask-only
+  -> excluded (13 legs). E48 SIXTH consecutive 10c screen hit (mid 21.5 sp1
+  vs fair 0.1098, gap 10.52c; YES bid 21 -> 10.02c executable pre-fee,
+  book 39.74 @ 21) -- HOLD per methodology s6 (entry trigger TBD; the 10c
+  level is a screen flag, not a live trigger; model rho=0.65 could be the
+  error). All other legs max gap 1.70c (E45).
+- T-005: comp-based upper bound 0.08 (standing) vs mid 11.5 (7/16, sp9,
+  two-sided). No trigger (needs bid >= 30c).
+- T-009: **NOWCAST CHANGED this run**: 0.2688 -> 0.2535 (delta -1.53bp;
+  first change since 2026-10-02; state file updated by step 0). All fairs
+  use the FRESH nowcast (sigma 0.19) per step 0; stale-nowcast no-add rule
+  lifted, but the 2026-10-12 EXIT standing decision (NO NEW ENTRIES) still
+  binds -> no adds anywhere.
+  Trigger (a) FIRED mechanically on T0.0 (95/97, sp2, mid 96.0 vs fair
+  85.79, gap 10.21c, rich), T0.1 (81/82, sp1, mid 81.5 vs fair 70.70,
+  gap 10.80c, rich), T0.3 (19/20, sp1, mid 19.5 vs fair 30.58, gap
+  11.08c, cheap), T0.4 (2/3, sp1, mid 2.5 vs fair 15.05, gap 12.55c,
+  cheap) -- NO ADD: EXIT standing; live +5 T0.3 / -5 T0.4 at thesis max
+  (2-leg limit), demo -2 T0.2 / -5 T0.3. T-0.1 (gap 4.01c), T0.2
+  (gap 6.77c), T0.5 (gap 4.43c) < 8c no fire; T0.9 gap 1.49c no fire;
+  T0.6-T0.8 bidless; T1.0 fair 0.0 -> excluded (log-loss unsafe).
+  Vinny's standing close-trigger on +5 T0.3 (executable YES bid >= fair
+  33.46 as written): bid is 19 - not met, HOLDS (fresh-fair equivalent
+  30.58 also not met). Mids monotone -- no (b) inversion. Invalidation:
+  nowcast DID revise (-1.53bp) but does NOT close the 10-13c gaps
+  (fairs move ~3c) -> not tripped; all positions hold.
+- T-007 pair: 80-leg screen, ZERO qualifying pairs this run (2nd straight).
+  Live +5 29FEB01-T1.5 @ ~68.6 HOLDS per 2026-10-12 EXIT standing
+  (mark: YES bid 21 / implied ask 70, sp49 wide, mid 45.5 -> -23.1c/ct
+  mid-mark; book keeps thinning).
+- T-003 PMUS screen: 13/13 pairs read OK, all tagged ok (edges -1..-7c,
+  books aligned) -- no FLAG/NOTE; read-only.
+- T-008 CLV snapshot SKIPPED: Odds API quota still exhausted (verified
+  x-requests-remaining 0, used 500/500; resets Nov 1) -- measurement only.
+- Step 6b H-011: not 14:xx local, skipped per schedule.
+- Positions: live +10 KXNBAGAME-26OCT21MINMIA-MIA still shows with no lab
+  journal record (Vinny's personal trade per 10-21 00:12 precedent) -- not
+  managed by the watch. Lab positions unchanged.
+Quotes: prod top-of-book this run (thesis_watch_reads.py save
+results/watch-reads-20261021-1515Z.json).
+No trades, no fills, no cancels this run. Realized P&L $0 today on both
+books (live +$1.02 / demo +$4.92 cumulative) -- $10/day kill not tripped.
+No new LIVE-ARMED theses, no new sprints -> step 10 skip.
+"""
+import math
+import subprocess
+import sys
+from pathlib import Path
+
+sys.path.insert(0, str(Path(__file__).resolve().parent))
+import senate_model
+
+V = str(Path(__file__).resolve().parent / ".." / ".venv" / "bin" / "python")
+CAL = "calibr
```


## Review

### 1. BLOCKERs

1. **Algebraic cancellation in `mean(nc)` / `mean(ch)` and double-counting of matches (`scanner/h31_ningbo_read.py`)**
   ```python
           for out, pr in zip(outs, prices):
               out = str(out).strip()
               row = {"day": day, "gamma_slug": slug,
                      "gamma_title": e.get("title"), "player": out,
                      "pm_price": float(pr), "is_chinese": out in CHINESE,
                      "kalshi_ticker": None, "kalshi_mid": None, "dev_c": None}
   ...
       paired = [r for r in rows if r["dev_c"] is not None]
       ch = [r["dev_c"] for r in paired if r["is_chinese"]]
       nc = [r["dev_c"] for r in paired if not r["is_chinese"]]
   ```
   - In any match between two non-Chinese players $A$ and $B$, both legs are appended to `nc`. Because Polymarket outcome prices sum to $1$ ($p_A + p_B = 1$) and Kalshi mids sum to $\approx 1$ ($\text{mid}_A + \text{mid}_B \approx 1$), $\text{dev}_A + \text{dev}_B = (p_A - \text{mid}_A) + (p_B - \text{mid}_B) \approx 0$ by algebraic identity. Even if the venues disagree by $20\text{c}$ on every match ($+20\text{c}$ on player $A$, $-20\text{c}$ on player $B$), `mean(nc)` will still print `0.00c` (measuring only half the sum-to-one overround difference, not cross-venue agreement).
   - For the same reason, any Chinese-vs-Chinese match cancels to $\approx 0$ in `ch`, and any Chinese-vs-non-Chinese match mechanically injects $-\text{dev}_{\text{CN}}$ into `nc`. Including both legs of a binary match also doubles the apparent sample size $n$.

2. **Chinese player name-order mismatch causes silent nationality misclassification and dropped pairs (`scanner/h31_ningbo_read.py`)**
   ```python
   CHINESE = {"Guo Hanyu", "Yuan Yue", "Wang Xinyu", "Xinyu Wang", "Wang Yafan",
              "Bai Zhuoxuan", "Xiyu Wang", "Ma Yexin", "Zhu Lin", "Zhang Shuai",
              "Zheng Qinwen", "Wei Sijia"}
   ...
               "is_chinese": out in CHINESE,
   ...
               cand = by_player.get(out.lower())
   ```
   - `CHINESE` has both orders only for `"Wang Xinyu"` / `"Xinyu Wang"`, only `Given Family` for `"Xiyu Wang"` (missing `"Wang Xiyu"`), and only `Family Given` for the remaining 9 players (missing `"Hanyu Guo"`, `"Yue Yuan"`, `"Yafan Wang"`, `"Zhuoxuan Bai"`, `"Yexin Ma"`, `"Lin Zhu"`, `"Shuai Zhang"`, `"Qinwen Zheng"`, `"Sijia Wei"`).
   - If both venues list a player in WTA standard `Given Family` order (e.g., `"Yue Yuan"` or `"Qinwen Zheng"`), the leg pairs cleanly but `out in CHINESE` is `False`, silently contaminating the non-Chinese control bucket with Chinese players.
   - If one venue uses `"Yuan Yue"` and the other uses `"Yue Yuan"`, `by_player.get(out.lower())` misses and drops the leg. Normalize names (e.g., sorted lowercased name tokens) for both `CHINESE` lookup and `by_player` indexing.

3. **Unverified opponent / match pairing (`cand[0]`) can pair different rounds or in-play markets (`scanner/h31_ningbo_read.py`)**
   ```python
       for m in kalshi:
           p = (m.get("yes_sub_title") or "").strip()
           if p:
               by_player.setdefault(p.lower(), []).append(m)
   ...
               cand = by_player.get(out.lower())
               if cand:
                   m = cand[0]
   ```
   - `kalshi_ningbo()` queries `status=open`, which on Kalshi includes in-play and finished-but-unsettled markets. `cand[0]` selects the first Kalshi market matching the player's name without verifying that both `outs[0]` and `outs[1]` belong to the same Kalshi `event_ticker` or that the Kalshi market is pre-match. If a player's R1 Kalshi market is still `open` (in-play or awaiting settlement) while Gamma has posted R2 (`startTime > now`), this pairs Gamma R2 prices against Kalshi R1 prices.

4. **Truncated Python file / diff in `scanner/watch_batch_0812_20261021.py`**
   ```python
   V = str(Path(__file__).resolve().parent / ".." / ".venv" / "bin" / "python")
   CAL = "calibr
   ```
   - The file ends mid-line at line 64 with an unterminated string literal (`SyntaxError` if written to disk this way; see Section 3 if the diff itself was truncated).

---

### 2. MINORs

1. **No spread / stub-book gating on either venue (`scanner/h31_ningbo_read.py`, lines 57–70, 127–142)**
   - `kalshi_mid` accepts any two-sided book including a $0.01 / 0.99$ stub book (returning `0.50` on a $98\text{c}$ spread). On the Gamma side, `outcomePrices` is taken directly without checking `mk.get("bestBid")` / `mk.get("bestAsk")` spread or book emptiness.
2. **Liveness check allows events with missing/unparseable `startTime` (`scanner/h31_ningbo_read.py`, lines 95–101)**
   - `if st is not None and st <= now: continue` lets events through when `st is None`, and does not check `e.get("closed")` or `mk.get("closed")`. Use `if st is None or st <= now or e.get("closed") or mk.get("closed"): continue`.
3. **Use `json.loads` instead of `ast.literal_eval` on Gamma strings (`scanner/h31_ningbo_read.py`, lines 116–127)**
   - Gamma stringified `outcomes` / `outcomePrices` are JSON arrays; parse them with `json.loads`.

---

### 3. Cannot Judge from Diff Alone

- `scanner/watch_batch_0812_20261021.py` has hunk header `@@ -0,0 +1,181 @@` but the diff cuts off at line 64 (`CAL = "calibr`). Lines 65–181 (the calibration and paper-Kelly calculations) are missing from the prompt and cannot be reviewed.

VERDICT: BLOCKER

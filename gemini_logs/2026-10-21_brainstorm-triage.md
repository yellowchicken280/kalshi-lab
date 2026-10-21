# Flash triage — daily hypothesis brainstorm, 2026-10-21

Model: gemini-3.8-flash, thinking-level low.
Prompt + full response saved per the record-everything rule.

## Prompt

Red-team these five candidate prediction-market hypotheses for a Kalshi prediction-market lab. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort. Rank them best-first with one-line reasons and name the TWO strongest.

Context on the lab: Kalshi is a US-persons-only CFTC prediction market with a retail-heavy book; all designs are free (Kalshi API + keyless public feeds, zero paid API credits). The existing ledger already covers: CPI tail lottery premium (REJECTED), CPI spread attention (REJECTED 0-2 on attention mechanisms), Senate tail lottery (testing, currently against), Senate control-vs-ladder parity (testing), Fed blackout spreads/level/depth (testing), Fed Kalshi-vs-PMUS hold-leg parity (testing), WS dead-leg staleness (testing, currently against), WS pennant momentum vs books (testing), WS futures adding-up (testing), NBA futures adding-up (testing), NBA cross-venue opening-night (PROPOSED, blocked), Ningbo Open cross-venue home-nation (testing, currently against/INCONCLUSIVE trajectory), tennis underdog timing (testing), BTC round-number kink (testing), BTC ATM vol premium (testing), daily weather warmth bias (testing), NFL divisional underdog premium (testing, currently below bar), WS Game 1 rest-vs-rust vs books (PROPOSED, single-shot Oct 23).

CANDIDATE A — October CPI ladder vs the frozen Cleveland Fed nowcast (hot-print extrapolation).
Hypothesis: after the hot September print (0.59% m/m vs ~0.52% expected), the October CPI ladder's interior-implied mu sits persistently above the Cleveland Fed nowcast's mechanical October read (frozen at 0.2785 m/m since Oct 14), because retail extrapolates the hot print while the nowcast is a fixed rule (gasoline component + 12-month trailing core).
Mechanism: recency/extrapolation bias in Kalshi's retail-heavy CPI book; the nowcast is mechanical and retail doesn't track it. Wrong side: retail buyers of high monthly prints.
Test: daily ~9am PT Oct 21–Nov 9 (~15 reads): normal-CDF fit to two-sided KXCPI-26OCT legs → implied mu; metric = mean(implied mu − nowcast m/m). Predicts mean ≥ +0.15. REJECT if |mean| ≤ 0.05. Free (Kalshi + keyless nowcast feed). Anchor: October CPI print Nov 10 8:30am ET.

CANDIDATE B — WS Game 1: Kalshi vs Polymarket US game moneyline (free cross-venue version).
Hypothesis: on the morning of World Series Game 1 (Oct 23, Brewers host Rays), |Kalshi MIL Game-1 YES mid − PMUS game-1 MIL mid| ≥ 1.5c — the two venues' game books are quoted by different maker sets and the highest-attention game of the year is where segmentation shows.
Mechanism: venue segmentation (same family as the lab's Fed hold-leg cross-venue test); Kalshi's retail-heavy game book vs PMUS's deeper sports book; contracts not fungible so the gap persists. Wrong side: whichever venue's retail flow is heavier that morning.
Test: single-shot morning Oct 23: dev = Kalshi MIL Game 1 YES mid − PMUS game-1 MIL mid (PMUS WS game market must be verified to exist that morning — the design fails cleanly at this check). Predicts |dev| ≥ 1.5c. REJECT if |dev| ≤ 0.5c. Free (Kalshi + PMUS keyless gateway /bbo). Note: the lab's Kalshi-vs-books version of this read (H-024) is quota-blocked; this is the free cross-venue variant.

CANDIDATE C — Senate exact-50 leg focal-point premium vs the copula model.
Hypothesis: the RSENATESEATS-27 E50 (exactly 50 R seats) YES leg trades ≥2c rich vs the Gaussian-copula model's P(R=50), daily Oct 21–Nov 2, because the 50-50 tie scenario (VP tiebreak narratives) is a focal point that draws disproportionate retail attention.
Mechanism: salience/focal-point bias — retail overpays the exact-tie outcome the way it overpays round numbers; modelers trade the ladder but don't lean on the single E50 leg. Wrong side: retail buyers of the tie scenario. (Different cut from the lab's Senate tail-lottery test (tails, currently against) and the control-vs-ladder parity test: this is the interior focal point.)
Test: daily ~9am PT Oct 21–Nov 2 (~12 reads): E50 YES mid − model P(R=50) from senate_model.py true sim totals. Predicts mean ≥ +2c. REJECT if mean ≤ 0. Free (Kalshi + existing model). Anchor: Nov 3 midterms. Caveat (from the lab's own red-team): a negative "premium" could be model miscalibration as much as market cheapness.

CANDIDATE D — WS series legs: Kalshi vs PMUS cross-venue gap on post-game mornings.
Hypothesis: on the mornings after each World Series game (Oct 24–Nov 1), |Kalshi KXMLB-26 MIL/TB mid − PMUS WS-winner mid| ≥ 1.5c — the clinch-game nights are the highest-attention repricing moments and the two venues' futures books reprice at different speeds.
Mechanism: venue segmentation + differential repricing speed after games; Kalshi's retail-heavy futures book vs PMUS flagship books (maker rebate, deeper). Wrong side: the slower venue's stale quotes. (Different cut from the lab's Kalshi-vs-books pennant momentum test and the Kalshi-internal adding-up test: this is cross-venue series legs.)
Test: mornings Oct 24–Nov 1 after each WS game (~4–7 reads): dev = Kalshi series mid − PMUS series mid per team. Predicts |mean dev| ≥ 1.5c. REJECT if |mean dev| ≤ 0.5c. Free (Kalshi + PMUS keyless gateway /bbo; the PMUS WS slugs are already resolved from the lab's earlier work). Anchor: WS games Oct 23–31.

CANDIDATE E — December FOMC legs: overreaction to the October decision.
Hypothesis: Kalshi's December FOMC decision legs overreact to the October 28 decision — |Δ(Kalshi Dec-hike mid − FedWatch Dec hike prob)| ≥ 3c between the Oct 27 baseline and Oct 29, as retail extrapolates the realized October outcome while FedWatch anchors to fed funds futures.
Mechanism: recency/over-extrapolation in Kalshi's retail-heavy Fed book vs the professional rates market. Wrong side: retail repricers on Kalshi.
Test: Oct 27 9am PT baseline, Oct 28 3pm PT (post-decision/presser), Oct 29 9am PT: dev = Kalshi Dec-hike YES mid − CME FedWatch December hike probability. Metric: |dev_Oct29 − dev_Oct27|. Predicts ≥ 3c. REJECT if ≤ 1c. Free (Kalshi + keyless cme-fedwatch package). Anchor: Oct 28 2pm ET decision. Requires the December KXFEDDECISION event to be listed — verify day-1, fail cleanly if not.

Score each 1-5 on (a) mechanism plausibility, (b) falsifiability, (c) novelty, (d) edge per collection effort. Rank best-first with one-line reasons. Name the TWO strongest.

## Response

Here is the red-team evaluation across the four scoring criteria (1–5 scale).

---

### Candidate Evaluations & Scores

#### **CANDIDATE A — October CPI ladder vs Frozen Cleveland Fed Nowcast**
* **(a) Mechanism Plausibility: 2/5** — Flawed baseline. The Cleveland Fed nowcast is notoriously noisy and strictly mechanical; retail isn't necessarily "wrong" to deviate from a frozen nowcast when core trend components, private trackers (e.g., Truflation, shadow consensus), and dealer previews (Goldman/Barclays) price an intermediate range. Kalshi's institutional makers price CPI tightly to dealer surveys, not naive retail extrapolation.
* **(b) Falsifiability: 4/5** — Clean, parametric normal-CDF fit compared against a quantitative metric with an explicit rejection threshold ($|\text{mean}| \le 0.05$).
* **(c) Novelty: 4/5** — Moves away from the failed tail-lottery/attention designs into interior mean-bias/nowcast discrepancy.
* **(d) Edge per Effort: 3/5** — 15 daily reads, but an implied deviation between market consensus and the Cleveland nowcast doesn't yield actionable trade edge—it mostly measures the market's disagreement with the nowcast's structural formula.

#### **CANDIDATE B — WS Game 1: Kalshi vs PMUS Game Moneyline (Free Cross-Venue)**
* **(a) Mechanism Plausibility: 3/5** — Venue segmentation is real, but cross-venue friction on a high-profile, highly liquid event (WS Game 1) creates high incentive for cross-venue arbs. A sustained $\ge 1.5¢$ spread at morning BBO without execution risk is generous.
* **(b) Falsifiability: 2/5** — **High operational fragility.** Relies on a single point ($N=1$). If the PMUS market isn't listed, has wide spreads (e.g., $3¢$ wide b/a), or liquidity evaporates, the test collapses before it begins.
* **(c) Novelty: 3/5** — Unblocked free substitute for H-024, but relies on a standard cross-venue structure already tested across Fed and Ningbo markets.
* **(d) Edge per Effort: 2/5** — Zero API cost, but single-shot tests have terrible statistical power and almost zero post-game analytical longevity.

#### **CANDIDATE C — Senate Exact-50 Leg Focal-Point Premium vs Copula Model**
* **(a) Mechanism Plausibility: 4/5** — Salience around the exact 50–50 split is psychologically real in US political discourse (the "Harris/Vance tiebreaker" focal point). Retail frequently over-allocates to recognizable, media-saturated parity conditions over continuous probability distributions.
* **(b) Falsifiability: 2/5** — **Severely compromised.** You cannot easily isolate whether deviation is a genuine retail focal-point premium or an artifact of misspecification in your own Gaussian copula (e.g., misestimated state correlations or fat tails in swing states). The test tests the model's calibration as much as the market.
* **(c) Novelty: 3/5** — Sits close to existing Senate tail-lottery and parity ledger tests, though isolates an interior focal point.
* **(d) Edge per Effort: 3/5** — Daily reads using an existing script, but resolving model error vs. alpha requires significant post-hoc wrangling.

#### **CANDIDATE D — WS Series Legs: Kalshi vs PMUS Cross-Venue Gap on Post-Game Mornings**
* **(a) Mechanism Plausibility: 4/5** — Strongest structural mechanism. World Series games end late (often post-11pm ET); PMUS and Kalshi experience radically different retail-to-market-maker ratios overnight. Kalshi's overnight book frequently suffers from maker withdrawal and un-canceled passive retail bids/asks, creating genuine, harvestable post-game morning lag.
* **(b) Falsifiability: 4/5** — Distinct, multi-event panel ($N = 4\text{ to }7$ games). Objective BBO check at a fixed morning interval with sharp cutoffs ($\ge 1.5¢$ vs. $\le 0.5¢$).
* **(c) Novelty: 4/5** — Distinct from internal parity or pre-match books: directly measures overnight multi-game series contract cross-venue repricing latency.
* **(d) Edge per Effort: 4/5** — High. Reuses verified PMUS slugs and Kalshi tickers. Requires only ~5 post-game morning checks to either establish a viable arb edge or definitively reject cross-venue latency.
*Reason (ranked #1):* Offers a verified execution path across multiple post-game observations ($N=4\text{–}7$) targeting a well-known behavioral vulnerability (overnight maker withdrawal and latency).

#### **CANDIDATE E — December FOMC Legs: Overreaction to the October Decision**
* **(a) Mechanism Plausibility: 4/5** — Sound behavioral grounding. Retail market participants regularly over-extrapolate the immediate FOMC statement/presser tone into subsequent meetings ("higher for longer" or "pause incoming"), while FedWatch immediately and mechanically prices the effective fed funds futures curve.
* **(d) Edge per Effort: 4/5** — Exactly 3 collection reads, uses a free keyless package, and addresses high-volume, institutional-retail nexus markets.
*Reason (ranked #2):* Clean, highly efficient 3-read macro test that measures retail event extrapolation directly against institutional futures-implied probabilities.

---

### Scoring Summary Table

| Candidate | (a) Mechanism | (b) Falsifiability | (c) Novelty | (d) Edge / Effort | Total |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **D (WS Series Cross-Venue)** | **4** | **4** | **4** | **4** | **16** |
| **E (FOMC Dec Overreaction)** | **4** | **3** | **4** | **4** | **15** |
| **A (CPI vs Nowcast)** | 2 | 4 | 4 | 3 | 13 |
| **C (Senate E50 vs Copula)** | 4 | 2 | 3 | 3 | 12 |
| **B (WS Game 1 Single-Shot)** | 3 | 2 | 3 | 2 | 10 |

### The Two Strongest Hypotheses

* **CANDIDATE D (WS Series Cross-Venue Repricing)**
* **CANDIDATE E (December FOMC Overreaction to October Decision)**

## Lab notes (2026-10-21)

- Triaged-out A: flawed baseline — the nowcast is mechanical and frozen (S-004's own rejection); deviation from it isn't retail error. Killed, not recycled.
- Triaged-out C: model-vs-market identification is unresolvable with our copula; the E50 read can't separate a retail premium from copula misspecification. Killed, not recycled.
- Triaged-out B: N=1 single-shot with listing risk — matches the 2026-10-20 triage lesson (quota-blocked/N=1 tests are dead on arrival). Killed, not recycled.
- D and E appended to the ledger as H-032 and H-033 (PROPOSED; D's collection starts Oct 24, E's baseline Oct 27).

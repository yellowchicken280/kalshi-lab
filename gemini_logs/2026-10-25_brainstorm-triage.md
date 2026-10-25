# Flash triage transcript — 2026-10-25 brainstorm candidates
Model: gemini-3.8-flash, thinking-level low.
Prompt: see /tmp/flash_prompt_20261025.txt (five candidates A–E as drafted this run).
Note: the response below is captured from the Candidate A section onward (the
display tail); all five candidates' scores, the full ranking, and the two-strongest
verdict are complete in what follows.

#### CANDIDATE A — WS Games: Kalshi vs Gamma Moneylines
* **Efficient Market / Model-Error Counterargument:** The moneyline pricing model is likely misinterpreting timing and market maker mechanics. In sports with high informational velocity, market makers cross-hedge using traditional liquid sportsbooks (e.g., Pinnacle, Circa). If a 1.5¢ gap exists, it is likely an artifact of non-synchronous book reads (stale prints) or bid-ask crossing costs. As observed in H-034's NFL test (Gamma tracking Kalshi to 0.3¢), professional makers align these books tightly; treating MLB championship markets as an un-arbitraged backwater ignores that major-market liquidity providers quote both venues.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **2** (Makers bridge this; US vs. offshore retail drift is muted in high-profile sports)
  * (b) Falsifiability: **5** (Clean reject threshold at ≤ 0.5¢)
  * (c) Novelty: **2** (Minor retarget of H-034 from NFL to MLB)
  * (d) Expected Edge / Effort: **2** (Low collection effort, but edge likely collapses below fees)
  * (e) Viability: **2** (Taker fees and crossing wide spreads eliminate a 1.5¢ theoretical gap)
  * (f) Meatiness: **1** (~$2 total capacity across G3–G7)

#### CANDIDATE B — FOMC Decision-Day Move Size: Kalshi Oct Hold Leg vs PMUS No-Change
* **Efficient Market / Model-Error Counterargument:** Market efficiency dictates that on a scheduled release with high algorithmic attention, price discovery across venues incorporates identical public information instantaneously. A divergence in move size between Kalshi and PMUS over a multi-day span (Oct 27 morning to Oct 29 morning) is almost certainly model error: the comparison conflates differing contract tick structures, fee schedules, or settlement expectations with "retail overreaction." More fundamentally, testing on n=1 yields zero statistical power; any move gap is indistinguishable from venue-specific idiosyncratic noise or micro-structure drift.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **1** (Macro algos quote both books; retail flow cannot withstand post-FOMC maker repricing)
  * (b) Falsifiability: **1** (n=1 event provides zero empirical power to validate a distribution claim)
  * (c) Novelty: **3** (Measures volatility/move delta rather than nominal basis)
  * (d) Expected Edge / Effort: **1** (Zero actionable edge; holding expensive 93¢ legs exposes you to massive tail risk)
  * (e) Viability: **1** (Unviable: $0.21 theoretical payoff consumed entirely by round-trip slippage)
  * (f) Meatiness: **1** (Virtually zero dollar capacity)

#### CANDIDATE C — FOMC Minutes Repricing Lag (Kalshi vs CME FedWatch)
* **Efficient Market / Model-Error Counterargument:** This is an explicit model misspecification: CME FedWatch is an interpolated probability derived from 30-Day Federal Funds futures (ZQ), which update tick-by-tick within milliseconds of the release via institutional algos. Kalshi market makers on Fed contracts index directly to Fed Funds and SOFR futures, not manual retail readers. A lag of +2 to +4 hours is completely implausible; any measured delta of ≥ 3¢ is an artifact of the proposer's model misaligning the FedWatch probability translation against Kalshi's exact contract resolution terms (e.g., target range midpoint vs upper bound).
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **2** (HFT/makers peg Kalshi legs to ZQ/SOFR; minutes lag does not survive +2 hours)
  * (b) Falsifiability: **4** (Measurable timestamps and explicit threshold)
  * (c) Novelty: **3** (Revival of H-009 with fixed read execution)
  * (d) Expected Edge / Effort: **3** (High payoff relative to cap if true, but high probability of measuring phantom edge)
  * (e) Viability: **3** (Actionable if the lag existed, but resting orders will likely get picked off by faster latency-arb bots)
  * (f) Meatiness: **2** (~$1.75 per event capacity)

#### CANDIDATE D — Senate Ladder Sum-to-100: Cross-Venue Kalshi Σ vs PMUS Σ
* **Efficient Market / Model-Error Counterargument:** Under efficiency, this apparent dislocation is not an arb, but a textbook settlement and boundary condition divergence. The proposer notes that settlement rules are unverified: Kalshi settles on seated senators on Feb 1, 2027 (incorporating post-election deaths, party switches, or legal challenges), while PMUS resolves on election-night network attribution. Furthermore, mapping Kalshi's 15 legs (with multiple boundary/tail aggregations) to PMUS's 13 legs introduces synthetic model-construction error: summing midpoints across 13–15 illiquid legs simply aggregates the bid-ask half-spreads. The ≥ 2¢ gap is an aggregation of structural basis, not free alpha.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **3** (Cross-venue partition mapping is loose, but ladder quoting inefficiencies are real)
  * (b) Falsifiability: **5** (Clear rejection rule ≤ 1¢, daily reads Oct 26–Nov 2)
  * (c) Novelty: **4** (Cross-venue aggregate Σ-vs-Σ distinct from leg-level H-035)
  * (d) Expected Edge / Effort: **4** (Daily multi-day panel using existing gateway tools)
  * (e) Viability: **3** (Execution across 13–15 separate legs will bleed edge on crossing spreads unless done purely on primary mispriced buckets)
  * (f) Meatiness: **4** (High capacity with imminent Nov 3 catalyst and liquid front legs)

#### CANDIDATE E — Polling-Implied Control vs Kalshi Control (S-026 Feed)
* **Efficient Market / Model-Error Counterargument:** A divergence between a bespoke polling model and market prices is almost certainly an error in the proposer's polling model, not the market. Public polling averages (like RCP) are backward-looking, slow to update, and suffer from systemic bias that prediction markets price in (turnout dynamics, non-response bias, cash-on-hand, historical polling errors). Expecting Kalshi to track an arbitrary "generic-ballot + race-rating" translation within 3¢ treats a noisy statistical toy model as ground truth. Furthermore, claiming PMUS tracks the polling model while Kalshi does not is statistically dubious given cross-venue political arb between PMUS and Kalshi.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **2** (Assumes market is dumber than an unweighted, slow-moving polling aggregate)
  * (b) Falsifiability: **2** (Prone to degrees-of-freedom hacking; "pre-registered aggregation" rarely accounts for zero-day poll shocks)
  * (c) Novelty: **4** (Brings external fundamental polling data into the loop)
  * (d) Expected Edge / Effort: **2** (High effort to build and maintain the model vs high risk of model misspecification)
  * (e) Viability: **2** (Trading against market consensus using public polling leads to adverse selection)
  * (f) Meatiness: **4** (Good capacity on flagship control contracts right before the election)

### Ranked Hypotheses (Best to Worst)
1. **CANDIDATE D — Senate Ladder Sum-to-100 (Kalshi Σ vs PMUS Σ)** — High testability and actionable volume on an aggregate mispricing that single-leg market makers frequently miss due to capital lockup across partitions.
2. **CANDIDATE C — FOMC Minutes Repricing Lag (Kalshi vs CME FedWatch)** — Highly falsifiable, repeatable macro event with low trade acquisition costs, despite aggressive efficiency counter-pressures.
3. **CANDIDATE A — WS Games (Kalshi vs Gamma Moneylines)** — Clean test harness, but edge will almost certainly be crushed by maker cross-hedging against real sportsbooks.
4. **CANDIDATE E — Polling-Implied Control vs Kalshi Control** — Highly likely to confuse the proposer's naive polling aggregation model for true market mispricing.
5. **CANDIDATE B — FOMC Decision-Day Move Size (Kalshi vs PMUS)** — Unfalsifiable n=1 design with negligible dollar edge and extreme tail risk on expensive hold legs.

### The TWO Strongest Candidates
* **CANDIDATE D (Senate Ladder Cross-Venue Σ):** The strongest structural thesis. Ladder partitions are notoriously labor-intensive to maintain for fragmented market makers across differing venue ecosystems. Even if part of the gap is settlement-rule divergence, the multi-day panel and explicit partition mapping provide immediate, actionable diagnostic value with heavy capacity into the Nov 3 election.
* **CANDIDATE C (FOMC Minutes Repricing Lag):** The strongest operational candidate. By fixing the read-owner flaw from H-009, this provides a cleanly falsifiable test against a definitive institutional benchmark (FedWatch futures). If retail lag exists anywhere, it is on deep-text minutes releases rather than binary rate decisions.

Triage outcome: D and C appended to the ledger as PROPOSED (H-040, H-041). Losers noted in the daily report, not recycled: A (WS vs Gamma — maker cross-hedging crushes the edge), E (polling model is the likely error, not the market), B (n=1, negligible dollars).

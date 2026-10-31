# Brainstorm triage — 2026-10-31 (kalshi-hypothesis-daily, 08:46 PT run)

## Prompt
Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only.
Rank them best-first with one-line reasons and name the TWO strongest.

Context: Kalshi lab, demo world, paper only. Portfolio ~$260/venue. Probationary cap = max(2.5% of venue portfolio, $2.50) max loss per position. Taker fee = ceil(0.07*C*P*(1-P)) per contract, floors at 1c. Election Nov 3 (3 days out). October CPI print Nov 10. FOMC Dec 9. Odds API quota is 0 until Nov 1 reset — designs must be free (Kalshi + PMUS keyless gateway + keyless public feeds) or wait for the reset. Learnings that kill: no new sum/adding-up candidates; no attention mechanisms (0-3 record); no in-play sports; cross-venue agreement is the default on liquid books (Kalshi vs PMUS hold legs 0.44c, WS series legs 0.25c, NFL moneylines vs Gamma 0.32c); dead legs are delisted not stale; a quota-blocked test on a fixed date is dead on arrival.

PITCH 1 — FEC fundraising residuals vs Kalshi Senate race prices.
Mechanism: fundraising is a slow-moving fundamental; Kalshi's per-race Senate books price off polls and headlines. A >=20pp divergence between a race's DEM fundraising share and Kalshi's P(DEM win) persisting into the final 72 hours is a fundamentals-vs-market gap: the money race and the betting race disagree, and one of them is wrong.
Counterparty: retail race bettors pricing the headline race, not the money race.
Why-it-survives: FEC filings are public but nobody wires them into a daily race screen; the nominee-mapping friction (top-fundraiser heuristic misfires: ME picked Bellows $381k vs actual nominee Mills; NC picked retired Tillis $7.4M; AK has no DEM fundraiser filed) is the moat, and the market has 3 days to close the gap.
Economics: race legs ~30-70c, 1c spreads, 1-2c fees; a 20pp divergence closing halfway = ~10c x ~15 contracts at the probationary cap = ~$1.50/trade. Screen covers 14 competitive races (S-020 dataset built Oct 30, DEM-share vs model P(DEM) r=0.76). Raw residuals today: AK -0.69, ME -0.67, IA -0.41, NH -0.32, TX -0.28, NC -0.25, MI +0.23 — but the top three are documented mapping artifacts, so the day-1 read is the nominee-aware fixed screen; if the fix collapses all residuals below 20pp the hypothesis REJECTS on day 1.
Catalyst: Nov 3 election. Hard window: Oct 31-Nov 2, verdict Nov 3. Sample: 14 races, screen + convergence reads Nov 1-2. Verdict bar: >=1 post-fix residual >=20pp AND the Kalshi race price moves >=5pp toward fundraising-implied by Nov 2 -> CONFIRM direction; fix collapses all residuals <20pp -> REJECT day-1; residuals persist but prices don't move -> REJECT.
Trade shape: leg = the Kalshi Senate race market for the largest post-fix residual race (ticker from senate_model race quotes at the first read), side toward fundraising-implied, spread 1c, fee 1-2c, size at probationary cap, route marketable via CA egress (Economics category).

PITCH 2 — GDELT low-news-day mean reversion on the Senate ladder.
Mechanism: ladder moves on low-news days are noise (retail flow, no information) and mean-revert the next morning; high-news-day moves are permanent (information). The lab has never measured news volume against ladder moves, so it cannot separate the two — it currently treats every 2c move as signal.
Counterparty: retail ladder flow that moves prices without news.
Why-it-survives: the GDELT news-volume feed is new (S-025, keyless) and the fade is a next-morning trade, not an intraday arb bots would eat; the signal is the NEWS VOLUME itself, public but unmonitored against this book.
Economics: Senate legs 1c spreads, 1c fees; a >=2c noise move fading halfway = 1c net x ~48 contracts at probationary cap on a 13.5c leg = ~$0.48/trade, up to 15 legs x 3 days. Catalyst Nov 3. Hard window Oct 31-Nov 2, verdict Nov 3. Sample: 15 legs x 3 days. Verdict bar: low-news-day >=2c moves revert >=50% next morning on >=60% of observations -> CONFIRM; if they persist -> REJECT.
Trade shape: leg = largest low-news mover (E-leg, e.g. E48 at 13.5c mid, bid 13/ask 14), side = fade (sell YES if it rose / buy YES if it fell), spread 1c, fee 1c, size at probationary cap, route marketable via CA egress.

PITCH 3 — Senate seats E52 leg: persistent cross-venue discount (concentrated subset of H-035).
Mechanism: H-035's ladder-mean panel sits at 1.01c (between bars), but the leg-level panel shows E51/E52 persistently discounted on Kalshi vs PMUS (E52: -2.0c Oct 30 morning, -2.0c midday, -2.0c evening, -3.0c Oct 31) while E46-E48 sit at 0.0c. The 52-seat outcome is where PMUS's deeper book prices a fatter mass and Kalshi's thin leg gets less maker attention — a leg-specific mispricing, not a ladder-wide gap.
Counterparty: PMUS's deeper seats book vs Kalshi's thin E52 leg.
Why-it-survives: H-035 measures the ladder mean and misses leg-level persistence; nobody has tested whether one leg's discount persists while its neighbors agree. Settlement-rules equivalence is UNVERIFIED (standing rule) — the day-1 gate reads both contracts' rules before any panel point counts; if the rules differ materially the test is INCONCLUSIVE, not confirmed.
Economics: E52 Kalshi 5.5c mid (bid 5/ask 6), fee 1c; PMUS 8.5c mid; gross gap 3.0c, net 2.0c after the Kalshi taker fee. Probationary cap $6.50 max loss at 6c/contract = ~108 contracts -> ~$2.16 expected if the gap is real and converges by Nov 2. Catalyst Nov 3. Hard window Oct 31-Nov 2, verdict Nov 3. Sample: 4 morning reads. Verdict bar: mean E52 dev <= -2c over Nov 1-2 -> CONFIRM; closes to >= -1c -> REJECT.
Trade shape: leg RSENATESEATS-27-E52, side BUY YES at 6c ask, spread 1c, fee 1c, size ~108 contracts, route marketable via CA egress. (Paired execution via T-003 harness only if settlement equivalence clears AND the FLAG reaches 5c net; at 2-3c gross this is a Kalshi-side convergence bet, not a pair.)

PITCH 4 — December FOMC hold leg vs PMUS, post-decision window (H-037 revival, validation-track).
Mechanism: H-037 closed INCONCLUSIVE Oct 29 (panel 0.93c, between bars) on the PRE-decision window. The Oct 28 decision + Warsh December-hike-lean presser repriced the December book (Kalshi Dec-H25 +3c, Dec-H0 24.5->20.5c) — a new regime. The question left open by H-037's verdict is whether the post-decision December cross-venue gap settles or persists. Today: Kalshi Dec-H0 29.5c vs PMUS no-change 28.5c, dev +1.0c.
Counterparty: Kalshi December retail flow and thin back-month makers vs PMUS's macro book.
Why-it-survives: the hold leg is where the presser news landed least, so its post-decision gap is unmeasured; the two venues' books are not fungible.
Economics: THIN and stated honestly — Dec-H0 ~29.5c, 1c spread, 2c taker fee; a 1.5c mean dev is fee-marginal as a taker pair (~3c round-trip fees) and only executable via the maker route or on a wider dev. This is a validation-track measurement that decides whether the December cross-venue question settles, not a trade-shaped entry. Catalyst Dec 9. Hard window Oct 31-Nov 9, verdict Nov 10. Sample: ~8 daily reads. Verdict bar: mean |dev| >=1.5c -> CONFIRM (gap persists); <=0.5c -> REJECT (settles).
Trade shape: none (validation-track); measurement only, legs KXFEDDECISION-26DEC-H0 vs PMUS rdc-usfed-fomc-2026-12-09-nochng.

PITCH 5 — SPF professional consensus vs the October CPI ladder (H-045's confound separator).
Mechanism: H-045's dev (-0.02pp vs the Cleveland Fed nowcast) may be nowcast error, not market error — its own Flash flag says the nowcast is biased vs private consensus. The Philly Fed SPF Q4 survey gives the professional-forecaster consensus for CPI. If the ladder tracks SPF but not the nowcast, the nowcast is the error and H-045's edge is a mirage; if the ladder deviates from BOTH in the same direction, the market is genuinely off-consensus.
Counterparty: CPI-ladder makers quoting off a stale nowcast vintage.
Why-it-survives: nobody has wired SPF into a ladder screen; the survey is quarterly and public but unmonitored as a ladder fair, and it is the exact benchmark H-045's design says would separate the two error sources.
Economics: same leg as H-045 (KXCPI-26OCT ATM legs, 1c spreads); a 0.05pp dev vs SPF moves ATM legs several cents; ~$0.50-1.00/trade at probationary cap (~13 contracts on a ~50c leg, 2c fee). Catalyst Nov 10 print. Hard window Oct 31-Nov 9, verdict Nov 10. Sample: ~8 daily reads. Verdict bar: |mean(ladder mu - SPF median)| >=0.05pp with consistent sign -> CONFIRM; <=0.02pp -> REJECT.
Trade shape: leg KXCPI-26OCT-T0.2 (ATM), side per the dev sign (YES if fitted mu sits below SPF by >=0.05pp, NO if above), spread 1c, fee 2c at ~50c, size ~13 contracts, route marketable via CA egress (Economics category). Needs S-022 trial (SPF pull, supporting source for the live CPI cluster).

## Response (gemini-3.8-flash, thinking low)
### Pitch-by-Pitch Red-Team & Scoring

---

### PITCH 1: FEC Fundraising Residuals vs. Kalshi Senate Race Prices

#### Red-Team: Market-Efficiency / Proposer-Model Error
*Fundraising does not equal win probability.* The market is not mispricing the money; the proposer is committing the classic omitted-variable error. 
1. **Diminishing Marginal Returns:** Beyond a baseline, incumbent or high-profile challenger cash correlates weakly with marginal vote share (e.g., Amy McGrath raised $90M+ to lose by 16 points; Jaime Harrison raised $130M+ to lose by 10 points).
2. **Partisan Gravity & Inelasticity:** Red/Blue baseline lean dominates campaign spend 72 hours out. A Democrat outraising an incumbent in deep-red territory (e.g., Texas or Iowa) reflects national small-dollar out-of-state donor sentiment (an ideological consumption good), not in-state voter conversion.
3. **Stale/Lumpy Fundamental:** FEC Q3 filings ended September 30; pre-general reports cover up to mid-October. Real-time shifts over the last 14 days (ground games, late momentum, ground-level polling) are fully absent from FEC totals. 
4. **Conclusion:** Kalshi pricing off high-frequency state polling and district fundamentals is *correct*. A 20pp delta is not a 20pp edge; it is the structural premium of partisan lean over unspent/ineffective cash.

#### Scores
* **(a) Mechanism Plausibility: 1/5** — Donor behavior is expressive, not predictive. Retail donors systematically over-fund hopeless high-profile races.
* **(b) Falsifiability: 4/5** — Clear numeric kill-switch: if the nominee fix drops residuals below 20pp, it dies on Day 1.
* **(c) Novelty: 4/5** — Clean, distinct external fundamental dataset not previously run in the lab.
* **(d) Expected Edge / Effort: 1/5** — High mapping friction for an underlying signal that political science literature has repeatedly shown decays to near-zero predictive power conditional on polling.
* **(e) Viability: 1/5** — Negative edge. The counterparty is likely a sophisticated macro/politics desk trading real poll aggregations, laughing at an FEC-driven taker.
* **(f) Meatiness: 2/5** — 14 competitive races, but at probationary size ($2.50 to $6.50 risk) and 72h window, expected dollars are strictly negligible after 1–2c fees on ~50c contracts.
* **(g) Executability: 4/5** — Liquid binary race markets, 1c spreads, simple single-leg taker order.

---

### PITCH 2: GDELT Low-News-Day Mean Reversion on Senate Ladder

#### Red-Team: Market-Efficiency / Proposer-Model Error
*Low news volume does not mean zero information.* 
1. **Poll Drops are Not "News Volume":** A critical high-quality gold-standard state poll (e.g., Ann Selzer in Iowa) drops as a single data release. It generates negligible global GDELT raw event volume in the first 2 hours, but immediately and permanently reprices the Senate ladder. Fading a 2c move simply because "global/national GDELT mentions were low" is stepping directly in front of informed fundamental re-pricings.
2. **Context-Blind Keyword Scraping:** GDELT is notorious for false positives/negatives, tone noise, and syndication lag. 
3. **Violates Established Lab Rules:** The lab explicitly holds that *attention mechanisms have a 0–3 track record*. GDELT news-volume filtering is an attention mechanism in disguise.
4. **Fee Drag Annihilation:** Ladder legs sit around 13.5c. A 2c move fading halfway is 1c gross. With a 1c taker fee (minimum floor) on entry and another potential fee on exit/settlement, net margin is $\le 0$.

#### Scores
* **(a) Mechanism Plausibility: 1/5** — Disguised attention mechanism (0–3 prior). Mistaking low aggregate text mentions for absence of institutional signal.
* **(b) Falsifiability: 3/5** — 15 legs $\times$ 3 days gives 45 candidate points, but defining "low-news" post-hoc is prone to sample dredging.
* **(c) Novelty: 2/5** — Direct descendant of failed attention designs; merely swaps raw scrape for GDELT API.
* **(d) Expected Edge / Effort: 1/5** — Terrible. GDELT querying is messy, rate limits apply, and edge is negative after fee floor.
* **(e) Viability: 1/5** — Fails completely on fees: 1c floor fee on a 1c gross expected move guarantees negative EV.
* **(f) Meatiness: 2/5** — Low contract prices permit volume under the cap, but expected value is negative.
* **(g) Executability: 3/5** — Trades are executable at 13/14c spreads, but crossing the spread eats the entire signal instantly.

---

### PITCH 3: Senate Seats E52 Leg: Persistent Cross-Venue Discount

#### Red-Team: Market-Efficiency / Proposer-Model Error
*The spread is an unverified contract specification difference or tail-risk illiquidity illusion.*
1. **Settlement Rules Non-Equivalence (The Default Killer):** PMUS and Kalshi frequently handle non-standard outcomes differently (e.g., how independents who caucus with Democrats are treated, how ties/vacancies/runoffs are handled, or exact date of seating). A persistent 2–3c discount on an extreme tail (52 seats) that doesn't exist at the median (46–48) screams *contractual definition disparity*, not free money.
2. **Not a True Pair (Execution Trap):** The pitch concedes this is not an executable hedge due to 1c fees and 5c flag thresholds. It is an *unhedged directional bet on Kalshi convergence*. If Kalshi is at 5.5c and PMUS is at 8.5c, Kalshi isn't necessarily underpricing; PMUS may have an unfillable, stale retail bid, or Kalshi is pricing the true probability while PMUS suffers from longshot bias.
3. **Cross-Venue Agreement Default:** The lab’s own empirical baseline proves cross-venue agreement is default ($0.25\text{c} - 0.44\text{c}$). When a persistent 3c gap shows up on one isolated tail leg, it is almost certainly a structural/rules discrepancy, not a persistent behavioral arb.

#### Scores
* **(a) Mechanism Plausibility: 3/5** — Plausible structural neglect on thin tail legs, but heavily clouded by likely settlement/caucusing definition nuances.
* **(b) Falsifiability: 5/5** — Settlement rule audit kills it instantly on Day 1; 4 morning panel reads provide an unequivocal go/no-go.
* **(c) Novelty: 3/5** — Leg-level slice of existing H-035 ledger entry.
* **(d) Expected Edge / Effort: 4/5** — High efficiency: uses keyless public Kalshi/PMUS endpoints already built; takes 15 minutes of rules parsing.
* **(e) Viability: 3/5** — If settlement rules are identical, a net 2c edge on a 6c contract is substantial, though directional convergence before Nov 3 is far from guaranteed.
* **(f) Meatiness: 4/5** — At 6c/contract, the probationary cap absorbs ~108 contracts. A 2c convergence yields ~$2.16 (a massive percentage return on a $6.50 allocation). Hard catalyst in 72 hours.
* **(g) Executability: 4/5** — Executable on Kalshi side at 6c ask. 1c fee leaves positive theoretical edge.

---

### PITCH 4: December FOMC Hold Leg vs. PMUS (H-037 Revival)

#### Red-Team: Market-Efficiency / Proposer-Model Error
*The proposer admits the trade is unexecutable.*
1. **Dead on Taker Economics:** Kalshi Dec-H0 at 29.5c with 1c spread and 2c taker fee. PMUS hold leg has its own taker fee. A 1.0c cross-venue divergence against ~3c+ in round-trip crossing costs is purely fictitious capital.
2. **Back-Month Microstructure Drag:** With FOMC on Dec 9 and October CPI intervening on Nov 10, back-month pricing incorporates CPI variance. A 1c difference between PMUS and Kalshi is well within the bid-ask bounce of two low-volume books pricing an event 40 days out.
3. **Validation-Track Zombie:** Stated explicitly as "measurement only, no trade-shaped entry." With limited lab cycles 72 hours before the presidential election, spending collection effort on a non-tradable, fee-dominated macro hold leg violates lab prioritization rules.

#### Scores
* **(a) Mechanism Plausibility: 3/5** — Macro repricing divergence is real across venue maker bases, but 1c is within normal maker friction.
* **(b) Falsifiability: 4/5** — Precise quantitative bars ($\ge 1.5\text{c}$ confirm, $\le 0.5\text{c}$ reject).
* **(c) Novelty: 1/5** — Direct re-hash of H-037 which already closed inconclusive.
* **(d) Expected Edge / Effort: 1/5** — Edge is negative after taker fees. Low return on tracking effort.
* **(e) Viability: 1/5** — Cannot survive fees. "Maker-only" execution on back-month Fed legs faces severe adverse selection from fast macro feeds.
* **(f) Meatiness: 1/5** — Zero tradable capacity right now; catalyst is 40 days away (Dec 9), rendering it useless for near-term book building.
* **(g) Executability: 1/5** — A structural observation only; not actionable under current constraints.

---

### PITCH 5: SPF Professional Consensus vs. October CPI Ladder

#### Red-Team: Market-Efficiency / Proposer-Model Error
*The Survey of Professional Forecasters is completely stale for October CPI.*
1. **Vintage/Timing Mismatch (Fatal Flaw):** The Philly Fed SPF Q4 survey was sent out in late October and releases in mid-November (or if using Q3, it is months old). Meanwhile, high-frequency October CPI components (used cars, gasoline, shelter inputs via BLS methodology) are updated daily/weekly by sell-side desks. 
2. **Nowcast Superiority over Quarterly Surveys:** The Cleveland Fed Nowcast updates daily based on high-frequency energy and price indices. Market makers do *not* quote off a static, weeks-old quarterly survey when pricing monthly CPI prints; they quote off real-time sell-side consensus (e.g., Bloomberg/Reuters survey of ~60 economists released 3–4 days before the print) and nowcasts.
3. **The "Dislocation" is Fresh Data Beating Stale Data:** If the Kalshi CPI ladder deviates from the SPF median by 0.05pp, it is virtually certain that the *market is correct* and the SPF is simply obsolete. Trading against the ladder using SPF is trading an archival dataset against live market intelligence.

#### Scores
* **(a) Mechanism Plausibility: 2/5** — The premise that Kalshi makers are pricing off stale models while the trader beats them with a quarterly macro survey is backwards.
* **(b) Falsifiability: 4/5** — Well-defined quantitative hurdle ($\ge 0.05\text{pp}$ deviation with consistent sign).
* **(c) Novelty: 3/5** — Addresses an explicit confound in H-045; novel integration of S-022.
* **(d) Expected Edge / Effort: 2/5** — Low. Gathering and aligning SPF against monthly prints requires normalization, yet the underlying signal is stale by design.
* **(e) Viability: 2/5** — You are taking the other side of informed economic desks using stale survey data. Negative selection risk is high.
* **(f) Meatiness: 3/5** — ATM leg has 50c pricing, 13 contracts capacity, near catalyst (Nov 10).
* **(g) Executability: 4/5** — Clean, single-leg ATM execution on Kalshi via CA egress; fee is 2c on a 50c contract.

---

### Summary Scorecard

| Pitch | (a) Mech | (b) Fals | (c) Nov | (d) Edge/Eff | (e) Viab | (f) Meat | (g) Exec | Total (/35) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **P3: Senate Seats E52 Leg** | 3 | 5 | 3 | 4 | 3 | 4 | 4 | **26** |
| **P5: SPF vs. CPI Ladder** | 2 | 4 | 3 | 2 | 2 | 3 | 4 | **20** |
| **P1: FEC vs. Senate Races** | 1 | 4 | 4 | 1 | 1 | 2 | 4 | **17** |
| **P4: Dec FOMC Hold Leg** | 3 | 4 | 1 | 1 | 1 | 1 | 1 | **12** |
| **P2: GDELT Mean Reversion** | 1 | 3 | 2 | 1 | 1 | 2 | 3 | **13** |

---

### Ranked Hypotheses

1. **PITCH 3 — Senate seats E52 leg: persistent cross-venue discount**  
   *Reason:* Immediate 72-hour catalyst with high capital efficiency on a cheap tail leg, killed or confirmed instantly via Day-1 settlement rules audit.
2. **PITCH 5 — SPF professional consensus vs. the October CPI ladder**  
   *Reason:* Cleanly executable single-leg design with an upcoming catalyst (Nov 10) that resolves an open confound on H-045, despite significant survey-staleness risk.
3. **PITCH 1 — FEC fundraising residuals vs. Kalshi Senate race prices**  
   *Reason:* Highly falsifiable on Day 1, but fundamentally flawed because campaign cash fails as a win-probability proxy against polling in the final 72 hours.
4. **PITCH 2 — GDELT low-news-day mean reversion on the Senate ladder**  
   *Reason:* A re-skinned attention mechanism (0–3 prior) that gets mathematically wiped out by 1c taker fee floors on narrow ladder moves.
5. **PITCH 4 — December FOMC hold leg vs. PMUS (H-037 revival)**  
   *Reason:* An unexecutable structural observation that cannot clear taker fees, tied to a distant catalyst with zero immediate utility.

---

### The TWO Strongest Pitches

* **PITCH 3 (Senate Seats E52 Leg):** It is the only trade-shaped setup offering positive post-fee margin ($2.0\text{c}$ net on a $6\text{c}$ contract) under the probationary cap, powered by a fast 72-hour election catalyst and a decisive Day-1 contract-rules gate.
* **PITCH 5 (SPF vs. CPI Ladder):** Despite severe red-team vulnerability regarding survey staleness, it provides a rigorous, keyless empirical test that directly answers whether the active H-045 CPI cluster is mispriced or merely tracking consensus.

## Operator decision (deviation from Flash's #2, recorded)
Flash ranked P3 (E52) #1 and P5 (SPF) #2, P1 (FEC) #3. The run entered P3 and P1 as TESTING, NOT P5.
Reason: Flash's own P5 red-team names a FATAL flaw — the Philly Fed SPF Q4 survey releases mid-November, AFTER the Nov 10 CPI print, and SPF forecasts quarterly CPI, not the October monthly print. P5's CONFIRM bar (ladder deviates from SPF by >=0.05pp -> market is off-consensus) cannot separate market error from SPF staleness: a deviation would almost certainly mean SPF is stale, not that the market is wrong. Entering it with that bar would violate the ledger's falsifiability rule (presume the market is right until the design separates the two error sources). P1, ranked #3, has a sound test design (day-1 nominee-aware fixed screen; residuals collapse -> REJECT day-1) and closes S-020's named next trial step before the Nov 3 election. P5's underlying question (is the nowcast the right benchmark?) is already answered by the nowcast's daily update cadence vs SPF's quarterly cadence; no S-022 trial started this run.

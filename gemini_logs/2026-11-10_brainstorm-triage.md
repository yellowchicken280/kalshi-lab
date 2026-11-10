# Flash triage — 2026-11-10 daily hypothesis run

## Prompt

Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only.
Rank them best-first with one-line reasons and name the TWO strongest.

Context (today, Tue 2026-11-10): Oct CPI printed HOT — headline +0.4% m/m (forecast 0.3%), core +0.3% (forecast 0.2%). Dec hike leg repriced 79.5c -> 85.5c; Jan H25 20.0 -> 48.0c; Mar 36.0 -> 53.0c. The Nov CPI ladder (KXCPI-26NOV) has mu stuck at -0.02% for 3 days vs the Cleveland Fed nowcast +0.1881%. Kalshi Dec-H0 (no hike) collapsed 19.5c -> 3.5c on the print. FedWatch hold 16.0% (Nov 9 row, pre-print); offshore Polymarket no-change 11.5% (Tue morning). Portfolio ~$260 per venue; probationary cap max(2.5% of venue portfolio, $2.50) = ~$6.50 max loss per position. Taker fee = ceil(0.07 * C * P * (1-P)) per contract, ~1-1.75c. Already tested and closed today: H-045/H-052 INCONCLUSIVE (Oct CPI ladder vs nowcast — the nowcast was closer than the ladder, both far below the print); H-058 REJECTED (headline-core wedge glued); H-056 REJECTED (injury headlines don't move NFL moneylines); H-062 INCONCLUSIVE (NBA moneylines ~1c wide, 0 legs >=3.5c in 90 legs); H-073 REJECTED (Kalshi Dec leg doesn't track FedWatch moves same-day, 1/4 sign agreement). Live tests already running (do NOT duplicate): H-068 (Nov CPI ladder mu vs nowcast), H-077 (Nov CPI T0.3 leg vs nowcast-implied prob), H-070 (CPI print -> Dec hike leg response), H-071 (Fed term-structure beta on prints), H-072 (BTC daily ladder vs Deribit IV), H-074 (BTC ladder IV-sensitivity), H-075 (Kalshi vs PMUS Dec Fed pair), H-076 (BTC 5-day ladder vs Deribit), H-078 (BTC weekday vs weekend compression), H-079 (weather ladder width vs model average), H-069 (Senate race legs vs seats ladder), H-063 (Dec-hike taker flow). No sum-of-legs or definitional-identity candidates.

P1 — Nov CPI T0.2 YES (trade-track). Mechanism: the Nov CPI ladder's mu is stuck at -0.02% (3 straight days, 9/9 legs two-sided, sigma 0.14) while the Cleveland Fed nowcast says +0.1881% — and the Oct print just proved the ladder's frozen mu is the wrong anchor (Oct ladder mu 0.21% vs print 0.4%; the nowcast 0.2421% was closer). The T0.2 YES leg (print >= 0.2%) sits at 5/7c (mid 6c) while the nowcast-implied P(>=0.2%) is ~45-48% (sigma 0.10-0.18). The ladder's own mu implies only ~6% — the entire disagreement is the mu. Counterparty: the ladder's thin maker set, anchoring on the Oct print's frozen vintage (the opening mu anchored on October's frozen ~0.21% and hasn't moved since). Why-it-survives: the Nov ladder is a thin book (9 legs, wide tail spreads) priced by makers who haven't updated from the Oct vintage; the nowcast is a live model that updates daily; the Oct print showed the ladder's mu can sit 0.2pp below the print for 9 days without repricing. Economics: entry ~6c (ask 7c), taker fee ~1c, spread 2c. If the mu converges halfway to the nowcast by Nov 24, T0.2 reprices to ~20-25c (+14-19c). Probationary size: max loss $6.50 / 0.07 = ~92 contracts; a 15c move = $13.80; a 5c convergence = $4.60. Catalyst: Nov CPI print Dec 10 (convergence window Nov 11-24). Exact leg: KXCPI-26NOV-T0.2 YES, buy at <=7c. Hard window: Nov 24, verdict Nov 25. Verdict bar: CONFIRM if T0.2 mid >=15c by Nov 24 (mu converged >=0.10%); REJECT if mid <=8c (mu still <=0.02%); else INCONCLUSIVE. Sample: 14 daily reads. Trade shape: marketable buy at the ask (7c), ~90 contracts probationary ($6.30 max loss), prod client via CA egress. Note: T-0.1 NO at ~26c is the same bet (both bet the mu is higher than -0.02%) — T0.2 YES is the cheaper, more levered leg.

P2 — Dec H0 YES, conditional on the Nov 11 ZQ close (trade-track). Mechanism: the hot Oct CPI print repriced the Dec legs asymmetrically — H25 rose only +6.5c (79.5 -> 86.0) while H0 collapsed -16c (19.5 -> 3.5). The H0 leg now prices "no Dec hike" at 3.5c, but two independent benchmarks price it far higher: FedWatch hold 16.0% (Nov 9 row, pre-print) and offshore Polymarket no-change 11.5% (Tue morning). The print should have moved the hold DOWN, but not to 3.5% — the H0 leg over-fell. Counterparty: the H0 leg's thin maker set + momentum flow selling the tail after the print. Why-it-survives: the tail leg is the least-traded Dec leg; the print's repricing was one-sided (H25 +6.5c vs H0 -16c) and the H25+H0 sum fell from 99c to 89c — the missing 10c is the over-reaction. Economics: entry 3.5-5c (ask ~4c), taker fee ~1c, spread ~1c. If the Nov 10 ZQ close confirms hold >=8%, the leg should reprice to >=8c (+4c); if hold >=12%, to >=12c (+8c). Probationary size: max loss $6.50 / 0.05 = ~130 contracts; a 5c move = $6.50. Catalyst: the Nov 10 ZQ close lands Nov 11 (tomorrow). Exact leg: KXFEDDECISION-26DEC-H0 YES, buy at <=5c ONLY if the Nov 11 ZQ close shows hold >=8%; if hold <8%, the candidate dies (the leg is fairly priced). Hard window: Nov 13, verdict Nov 14. Verdict bar: CONFIRM if H0 mid >=8c by Nov 13 (with the ZQ hold >=8%); REJECT if H0 mid <=5c or the ZQ hold <8%; else INCONCLUSIVE. Sample: the Nov 11 ZQ close + 3 daily H0 reads. Trade shape: marketable buy at the ask (<=5c), ~130 contracts probationary, prod via CA egress.

P3 — NBA spread legs vs consensus (trade-track). Mechanism: H-062 found the NBA moneyline book trades ~1c wide on average (90 legs, mean 1.02c) but never >=3.5c in 90 legs — the moneyline book is thin but not fadeable. The SPREAD book is a different leg type with different liquidity (the spread is the main NBA betting market; Kalshi's spread legs may be thinner than its moneylines because the moneyline is the headline leg). If the spread legs trade wider than the moneylines, the fade is tradeable. Counterparty: the same thin maker set as H-062, now on a leg type with less maker attention. Why-it-survives: the spread book is a separate market from the moneyline book with its own makers; the H-062 finding (no tail legs on moneylines) doesn't constrain spreads. Economics (honest, weak): spread legs sit near ~50c, so the probationary cap allows only ~14 contracts (max loss ~45c each); at a 5c dev the net edge after the ~1.7c fee + ~2c spread is ~1.3c x 14 = ~$0.18 — NOT meaty unless the dev is much larger. The test is worth running only because the spread book might be far wider than the moneyline book. Catalyst: nightly NBA slates. Exact legs: KXNBAGAME spread legs vs the devigged Odds API spread consensus (1 credit/day). Hard window: Nov 16, verdict Nov 17. Verdict bar: CONFIRM if mean |dev| >=1.5c AND >=3 legs at |dev| >=5c (stricter than H-062, because mid-priced legs bite harder on fees); REJECT if mean <=0.5c; else INCONCLUSIVE. Sample: 5 days x ~18 legs = ~90 legs. Trade shape: marketable fade of the widest legs only, ~14 contracts probationary, prod via CA egress.

P4 — BTC ladder over-responds to realized vol on crash days (validation-track, no trade). Mechanism: H-074's first IV-move day (Nov 10): Deribit ATM IV moved +6.58pp but the Kalshi sigma over-responded (ratios 142.3% literal / 149.7% T-corrected) — the ladder repriced on the index crash (BTC -$2,045) and realized vol, not just IV. Test: on days when the BTC index moves >$1,500 (crash days), does the ladder's sigma over-respond (ratio >120%) vs the Deribit-implied move? Counterparty: retail flow buying tail protection after a crash (the ladder's makers widen the range after a big move). Why-it-survives: the ladder's sigma is set by a thin maker set that extrapolates realized vol; Deribit's IV is the deep-venue benchmark. Economics: validation-track only — fading an overpriced tail means buying NO at ~97c, max loss 97c/contract caps the position at ~6 contracts; the dollars don't work at the probationary cap, so this is a structural observation, not a trade. Catalyst: the next BTC crash days (BTC moves >$1,500 on ~2 days/week). Hard window: Nov 24, verdict Nov 25. Verdict bar: CONFIRM if >=3 of 5 crash days show ratio >120%; REJECT if <=1 of 5; else INCONCLUSIVE. Sample: 5 crash days. First read: today's Nov 10 row (ratio 142.3%/149.7% — crash day 1, over-response).

P5 — Kalshi vs PMUS Nov CPI ladder pair (trade-track, contingent on the PMUS market existing). Mechanism: Polymarket lists US CPI monthly markets (the October "October Inflation US - Monthly" market exists — 0.3% at 44% — and the Core CPI MoM market exists), so a November CPI monthly market very likely exists on PMUS. Kalshi's Nov ladder prices mu -0.02% (T0.2 at 6c); if PMUS's Nov CPI market prices the modal outcome near the nowcast (~0.2%), the cross-venue gap on the T0.2-equivalent leg is ~15-40c — a pair trade (buy Kalshi T0.2 YES, take the PMUS equivalent the other way). Counterparty: the two venues' different flows (Kalshi's thin CPI makers vs PMUS's crypto-native CPI traders) pricing the same print. Why-it-survives: nobody wires a Kalshi CPI ladder against a PMUS CPI market (the T-003 registry is Senate/Fed only); the two venues' CPI books are priced by different flows that never enforce joint consistency — the T-016 component-to-aggregate mechanism on a new market family. Economics: if the PMUS-equivalent leg prices >=20c vs Kalshi's 6c, the pair edge is ~14c gross; the Kalshi leg at 6c allows ~90 contracts probationary; a 10c convergence = $9.00. Catalyst: Nov CPI print Dec 10 (convergence window Nov 11-24). Exact leg: Kalshi KXCPI-26NOV-T0.2 YES at <=7c vs the PMUS Nov CPI monthly market's >=0.2% outcome (first read: market_find.py + the PMUS gateway to locate the market and its slug). Hard window: Nov 24, verdict Nov 25. Verdict bar: CONFIRM if the cross-venue gap on the T0.2-equivalent leg is >=10c on >=3 of 5 reads; REJECT if the gap is <=3c on all reads OR the PMUS market doesn't exist; else INCONCLUSIVE. Sample: 5 reads. Trade shape: marketable buy Kalshi T0.2 at the ask (<=7c) + the PMUS leg via the paired harness (T-003 rules: settlement-equivalence screen first — the CPI settlement (BLS m/m) is the same on both venues, but the rules text must be verified pair-by-pair per S-039). Contingency: if the PMUS Nov CPI market doesn't exist, the candidate dies at the first read.

## Response (gemini-3.8-flash, thinking-level low)

Here is the red-team analysis, scoring, and ranking of the candidate hypotheses.

---

### Candidate Red-Teams & Scores

#### P1 — Nov CPI T0.2 YES (trade-track)
* **Efficient Market / Proposer Error Argument:** The Cleveland Fed nowcast is not a forecast of record; it is notoriously noisy, historical revisions are large, and it heavily weights volatile sub-components (gasoline/used cars) early in the month. Kalshi makers are not "frozen"; they are deliberately refusing to reprice on a single high-variance nowcast print a full month before settlement. Furthermore, H-045/H-052 proved that the nowcast was drastically off from the actual print (+0.24% nowcast vs +0.40% print). Kalshi makers are pricing in structural mean-reversion following a red-hot October print. If you buy at 7c, you are paying a massive percentage taker fee (~14% of notional) into an illiquid book where makers know the underlying high-frequency retail gas data is tracking negative for November.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **4** (Ladder mu at -0.02% is severely disconnected from any macro baseline)
  * (b) Falsifiability: **4** (Clean mid-price bar by Nov 24)
  * (c) Novelty: **2** (H-068 and H-077 are *already live* on the Nov CPI ladder mu/T0.3 leg; this is virtually the same risk/thesis)
  * (d) Expected Edge / Effort: **3** (High payoff if true, but paying 7c ask on 2c wide spread)
  * (e) Viability: **2** (If makers don't reprice until Dec 10, capital is dead; edge survives only if market actually converges pre-expiry)
  * (f) Meatiness: **4** (92 contracts at 7c fits cleanly in probationary cap; high convexity)
  * (g) Executability: **4** (Book exists, 7c ask is quoted)

---

#### P2 — Dec H0 YES, conditional on the Nov 11 ZQ close (trade-track)
* **Efficient Market / Proposer Error Argument:** You are comparing apples to stale oranges. FedWatch (16.0%) was **pre-print** (Nov 9). The hot CPI print (+0.4% headline / +0.3% core) completely shattered the pause/hold thesis for December. Offshore Polymarket (11.5%) was Tuesday morning (partial digest). Kalshi's collapse to 3.5c is the only market that has *fully priced* the hot print real-time. When the Nov 10 ZQ close prints tomorrow, FedWatch and SOFR/Fed Funds futures will collapse toward 3–4% as well. You are attempting to front-run an arbitrage using stale benchmark data that is about to reprice down to Kalshi, not the other way around. The missing 10c sum (H25 + H0 = 89c) is not an "over-reaction"; it is capital moving into H50 (+50bps hike) or ladder wings!
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **2** (Highly probable you are misinterpreting lag in FedWatch/Polymarket as Kalshi overreaction)
  * (b) Falsifiability: **5** (Conditioned strictly on the Nov 11 ZQ close; dies immediately if ZQ < 8%)
  * (c) Novelty: **3** (Borderline overlaps H-070/H-075, but specific to the H0 tail mispricing)
  * (d) Expected Edge / Effort: **3** (Low effort conditional check; edge only exists if ZQ holds)
  * (e) Viability: **3** (Conditional gate protects capital; if hold >=8%, 3.5c entry has genuine edge)
  * (f) Meatiness: **4** (130 contracts at ~4c allows pure $6.50 utilization with 2x+ upside)
  * (g) Executability: **4** (Marketable ask at <=5c is accessible)

---

#### P3 — NBA spread legs vs consensus (trade-track)
* **Efficient Market / Proposer Error Argument:** H-062 already showed NBA lines are efficient (mean 1.02c wide, 0 tails >=3.5c). Assuming spread legs are "neglected" ignores that sports market makers run multi-market automated engines (Pinnacle/Circa API scrapers). They do not manually quote spreads; both moneyline and spread feeds update off the exact same automated liquidity engine. Furthermore, at ~50c, the Kalshi taker fee is at its theoretical maximum (`ceil(0.07 * 1 * 0.50 * 0.50) = 1.75c`). Even if you find a 3c dislocation, the 1.75c fee plus the 2c bid-ask spread leaves negative edge. The proposal itself admits expected profit is ~$0.18.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **2** (Makers automate spreads and moneylines synchronously)
  * (b) Falsifiability: **4** (Clear devigged API benchmark over 5 days)
  * (c) Novelty: **3** (Differs from H-062 on leg type, but same structural thesis)
  * (d) Expected Edge / Effort: **1** (Terrible edge-to-effort; burns 1 Odds API credit/day for pennies)
  * (e) Viability: **1** (Negative after fees/spread unless dislocation is >4c, which almost never happens)
  * (f) Meatiness: **1** (Caps at 14 contracts; total profit potential ~$0.18)
  * (g) Executability: **3** (Mid-market legs face high fill friction and fee drag)

---

#### P4 — BTC ladder over-responds to realized vol on crash days (validation-track)
* **Efficient Market / Proposer Error Argument:** Deribit ATM IV reflects an annualized, lognormal forward distribution for European options. Kalshi daily BTC ladders settle on a specific spot bracket window where jump-diffusion and local skew dominate. When BTC drops $2,000, short-term realized jump-risk spikes Kalshi's localized sigma. Deribit's broad 30-day/7-day ATM IV *should* move less than a 24-hour Kalshi wing. The proposer is confusing term-structure/tenor mismatch and jump skew with maker irrationality. Furthermore, as an un-tradeable validation track, this yields zero actionable PnL.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **3** (Local volatility jump response is real, but likely mathematically justified rather than maker error)
  * (b) Falsifiability: **4** (Strict numerical ratio threshold >120% across 5 crash days)
  * (c) Novelty: **2** (H-072, H-074, H-076 already saturate BTC ladder vs Deribit IV)
  * (d) Expected Edge / Effort: **2** (Zero direct edge; pure observation track)
  * (e) Viability: **1** (Explicitly untradeable at probationary limits due to 97c tail pricing)
  * (f) Meatiness: **1** (No PnL capacity)
  * (g) Executability: **1** (Validation-track only)

---

#### P5 — Kalshi vs PMUS Nov CPI ladder pair (trade-track)
* **Efficient Market / Proposer Error Argument:** First, Polymarket US (PMUS) monthly CPI contracts often settle on unrounded BLS figures, core indices, or specific bracket definitions that differ slightly from Kalshi’s strict `m/m rounded headline` rules. Second, PMUS liquidity in non-current-month CPI ladders is notoriously non-existent; you will see wide 10c/30c books where the "mid-price" implies a huge dislocation, but crossing the spread on *both* venues to lock in the arbitrage immediately destroys all theoretical edge (`taker fee on Kalshi + spread on PMUS`). Third, you are already assuming the PMUS market exists without having queried the slug.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **4** (Cross-venue structural segmentation between retail crypto and CFTC retail is real)
  * (b) Falsifiability: **5** (Binary: slug exists and spread >=10c, or killed immediately)
  * (c) Novelty: **4** (Extends cross-venue basis arbitrage to CPI; distinct from Fed/Senate)
  * (d) Expected Edge / Effort: **4** (High payoff if true; programmatic cross-venue harness exists)
  * (e) Viability: **3** (Contingent on PMUS order book depth and settlement identity alignment)
  * (f) Meatiness: **4** (~$9.00 expected value on convergence, strong size fit under probationary cap)
  * (g) Executability: **3** (Requires two-legged execution; taker fees on both sides can erode edge quickly)

---

### Candidate Rankings

1. **P2 (Dec H0 YES, conditional on Nov 11 ZQ close):** *Best design because the conditional gate strictly eliminates proposer error (stale benchmark risk) before committing capital.*
2. **P5 (Kalshi vs PMUS Nov CPI pair):** *Genuine cross-venue structural basis with high convexity, though gating on PMUS market existence is required.*
3. **P1 (Nov CPI T0.2 YES):** *Strong nominal pricing edge, but suffers from severe overlap with live tests H-068/H-077 and maker freeze risk.*
4. **P4 (BTC ladder over-responds to realized vol):** *Clean measurement framework, but duplicates the active BTC suite and provides zero actionable PnL.*
5. **P3 (NBA spread legs vs consensus):** *Dead on arrival due to peak 50c taker fees, tight automated maker lines, and negligible dollar return ($0.18).*

---

### The TWO Strongest Candidates

1. **P2 — Dec H0 YES (Conditional):** It has an ironclad falsification trigger. If the ZQ close confirms the hold probability collapsed with the print, the trade never executes (saving the portfolio). If ZQ remains $\ge 8\%$, the 3.5c Kalshi ask represents an over-reaction on an illiquid tail that can be traded with ~130 contracts.
2. **P5 — Kalshi vs PMUS Nov CPI Pair:** Real structural segmentation edge (CFTC vs offshore/crypto flow) that circumvents trying to predict the BLS print outright, offering true market-neutral cross-venue convergence if the PMUS instrument exists.

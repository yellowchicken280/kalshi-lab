# 2026-11-06 brainstorm triage (Flash, gemini-3.8-flash, thinking-level low)

## Prompt

Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only.
Rank them best-first with one-line reasons and name the TWO strongest.

Context: the lab's standing direction (Nov 5) is that the edge model is a component outcome causally determining part of an aggregate, priced by a different flow, with the joint consistency unenforced — e.g. a specific Senate race feeding the seats total, a data print feeding the policy leg it drives, a front-month leg feeding the back-month leg. Definitional identities (nested thresholds, complementary probabilities, title-vs-conference bounds) and sums are NOT the model. New hypotheses must name the component, the aggregate, the causal link, and the volatility window where the repricing lag is tested — passive daily reads on a fixed clock are not enough. Existing TESTING hypotheses already covering nearby ground: H-045/H-052 (Oct CPI ladder mu vs frozen nowcast, verdict Nov 10 on the print), H-058 (headline-core CPI wedge vs energy news, glued at -0.0007pp for 4 days then +0.0093pp Nov 6), H-060 (weather ladder width vs GFS/ICON ensembles — metric is algebraically |ICON-GFS|, the ladder cancels; panel 2 computable city-days), H-062 (NBA moneylines vs book consensus — 46 legs, mean |dev| 0.84c, zero legs >=3.5c), H-063 (Dec hike-leg taker flow — 0 scored observations in 3 days, flow 64.1%/61.5%/49.4% YES), H-067 (Dec-H25 vs FedWatch gap — flipped sign in one day, -16.2c to +10.1c, a H25<->H0 rotation), H-069 (Senate race legs -> seats ladder — devs within 5c bar, no vol-window trigger yet), H-070 (Oct CPI print -> Dec hike leg, first read Nov 10 05:35 PT), H-071 (Jan hike leg lags Dec on releases). Do not propose anything that duplicates these. A candidate killed at the viability screen today (not in the five below, for reference): Kalshi NBA title vs sportsbook title consensus — no executable leg exists (KXNBA-27, KXNBACHAMP, KXNBA-26 all return 0 open markets).

PITCH 1 — BTC daily close ladder vs Deribit options-implied distribution (trade-track)
Mechanism: Deribit's BTC options IV (45.57% ATM, 6NOV26 expiry, put-skewed; S-041 first dataset Nov 5, BTC index $75,762) implies a daily move distribution (sigma_daily ~2.39%, ~$1,808 at $75,762). Kalshi's BTC daily price ladder (KXBTCD, 14:00 ET close) is a separate book priced by retail binary flow; its implied distribution (normal fit to the ladder legs) should match the Deribit IV-implied distribution if the two venues agree on vol. If the Kalshi-implied sigma is >=20% tighter or wider than the Deribit-implied sigma, the tail legs are mispriced.
Component: Deribit options-implied BTC distribution. Aggregate: Kalshi BTC daily close ladder. Causal link: the options vol surface determines the distribution of the daily close; the ladder's legs are binaries on that close. Vol window: each day's 14:00 ET close (the ladder reprices intraday as BTC moves).
Counterparty: Kalshi BTC daily retail flow + a thin maker set on the daily ladder; the other side is the Deribit institutional vol market. Why-it-survives: the Deribit IV surface is professional vol pricing that nobody wires into a Kalshi daily binary; the two venues price the same underlying from different data (options vol vs retail binary flow). Economics: a 5c dev on a tail leg at ~20c, spread 1c, taker fee ~1c at 20c; at the probationary cap (~32 contracts, $6.50 max loss) a clean 5c move nets ~$0.96 after fees and spread. Trade shape: anchor leg KXBTCD-26NOV0614-T75799.99 (bid 47/ask 48, spread 1c, verified Nov 6); trade the tail leg whose implied probability deviates >=5c from its Deribit-implied probability (e.g. the +/-$2,000 legs), side per the dev direction, route marketable via the CA-egress prod client. Hard window: Nov 7-13, verdict by Nov 14. Verdict bar: CONFIRM if the Kalshi-implied sigma deviates from the Deribit-implied sigma by >=20% on >=3 of 7 days AND >=1 tail leg sits >=5c from its Deribit-implied probability on those days; REJECT if the sigmas agree within 10% on >=5 of 7 days. Sample: 7 daily closes. Free (Kalshi + S-041 Deribit, already in TRIAL — this is its consumption). Catalyst: daily 14:00 ET BTC close; Deribit IV updates intraday.

PITCH 2 — College football moneylines vs book consensus (trade-track)
Mechanism: same design as H-062 (Kalshi moneyline mids vs devigged multi-book consensus) on the college football book, which is thinner and lower-priority than the NFL/NBA books. The books' CFB consensus is noisier (fewer books quote CFB, wider lines), so the Kalshi-vs-books gap should be wider than the NBA's 0.84c panel mean (46 legs, zero >=3.5c).
Component: book CFB consensus. Aggregate: Kalshi KXNCAAFGAME moneyline. Causal link: the books' consensus is the fair price; the Kalshi book is a thin retail book that should track it. Vol window: the Saturday slates (Nov 7, Nov 14).
Counterparty: Kalshi CFB retail flow + a thin maker set; the books' CFB consensus. Why-it-survives: CFB is lower-priority than the NFL for the same makers, and the books' CFB lines are wider and less covered, so the Kalshi book has more room to sit away from consensus. Economics: a 5c dev on ~26 contracts at 50c = $1.30 gross, minus fees (~$0.44) minus spread (~$0.52) = ~$0.34 net — thin; the bar is a signal-existence bar and a tradeable version needs >=7c devs. Trade shape: largest-|dev| leg each read, fade the Kalshi-rich side, spread <=2c, taker fee ~1.7c at 50c, size ~26 contracts at 50c, route marketable via the CA-egress prod client (Sports category, restricted — tunnel required). Hard window: Nov 7-14, verdict by Nov 15. Verdict bar: CONFIRM if panel mean |dev| >=1.5c AND >=3 legs at |dev| >=5c; REJECT if mean <=0.5c. Sample: ~20 legs per Saturday slate, 2 slates. Cost: 1 Odds API credit per slate (americanfootball_ncaaf /odds), 2 credits total. Catalyst: Saturday CFB slates Nov 7 and Nov 14.

PITCH 3 — Weather ladder width vs the model-AVERAGE sigma (validation-track; fixes H-060)
Mechanism: H-060's metric is algebraically |ICON - GFS| — the ladder cancels (gfs_diff - icon_diff = ICON - GFS) — so as written it measures model disagreement, not ladder-vs-model sensitivity. The correct width test compares the ladder's sigma to the MODEL-AVERAGE sigma (ICON+GFS)/2. If the ladder is priced off a model blend, its sigma tracks the average; if it is priced off ICON alone, it tracks ICON and sits away from the average when the models disagree (Nov 6 LAX: ICON 1.42, GFS 0.25, average 0.84; ladder 1.26).
Component: the model-average ensemble sigma. Aggregate: the ladder's implied sigma. Causal link: the ladder's makers use a model blend (or a single model) to set the width; the average is the blend benchmark. Vol window: daily forecast vintage (Nov 7-12).
Counterparty: n/a (validation-track). Why-it-survives: it fixes a design flaw in H-060 that nobody has corrected; the width question (H-044's REJECT) is still open on the model-robustness axis. Economics: n/a (validation-track). Test: daily Nov 7-12, ladder sigma (H-044 construction) vs (ICON+GFS)/2 sigma, per city-day. Hard window: Nov 7-12, verdict by Nov 13. Verdict bar: CONFIRM if |ladder - avg| <=0.3F on >=4 of 6 city-days (width is priced vs the blend); REJECT if |ladder - avg| >=1.0F on >=2 city-days (width is model-specific). Sample: 6 city-days. Free (Open-Meteo keyless + the h4 read). Catalyst: daily forecast vintages Nov 7-12.

PITCH 4 — CPI headline ladder T0.3 tail leg vs EIA gasoline releases (trade-track)
Mechanism: H-058 shows the headline-core wedge (the mu, a center-of-distribution statistic) does not move on energy news — glued through the Nov 2 gasoline retail drop and the Nov 4 WPSR draw. But the mu is not the tail. The T0.3 leg (the upside tail, P(CPI >=0.3%)) is a different cut: gasoline moves headline CPI's right tail, and the tail leg is thin (bid 16/ask 18, spread 2c, verified Nov 6) with makers quoting off a static distribution template. On EIA gasoline-release days the T0.3 leg should move in the gasoline direction; if it does not, the tail is stale.
Component: EIA gasoline price (weekly retail + WPSR stocks). Aggregate: the CPI headline ladder's T0.3 leg. Causal link: gasoline is the largest volatile component of headline CPI; a gasoline move shifts the right tail of the monthly print distribution. Vol window: EIA release days (Mon retail price Nov 9, WPSR Nov 11, WPSR Nov 18).
Counterparty: the CPI-ladder makers quoting tail legs off a static distribution template. Why-it-survives: the tail legs are thin and the makers do not reprice them on energy news in real time (H-058 shows the center does not move; the tail is the untested cut). Economics: a 3c move on ~38 contracts at 17c = $1.14 gross, minus fee (~$0.38) minus spread (~$0.38) = ~$0.38 net — small; the value is the leg-level test of the H-058 mechanism. Trade shape: KXCPI-26OCT-T0.3, BUY YES if gasoline rises (headline tail probability up) / SELL YES if gasoline falls, at the executable ask/bid, spread 2c (16/18), fee ~1c at 17c, size ~38 contracts at the probationary cap ($6.50 max loss / $0.17), route marketable via the CA-egress prod client (Economics category). Hard window: Nov 9-18, verdict by Nov 19. Verdict bar: CONFIRM if the T0.3 leg moves >=3c in the gasoline direction on >=2 of 3 release days; REJECT if it moves <1c on all 3. Sample: 3 release days. Free (Kalshi + S-037 EIA, already in TRIAL). Catalyst: EIA releases Nov 9, Nov 11, Nov 18.

PITCH 5 — FedWatch move correlation: does Kalshi's Dec leg track futures moves at all (validation-track)
Mechanism: H-067 measures the LEVEL gap (Kalshi vs FedWatch). The level gap cannot distinguish a lag (Kalshi follows futures with a delay) from independent flow (Kalshi moves on its own information). The move-correlation test compares the DAILY MOVES: on days when FedWatch's Dec hike moves >=5pp, does Kalshi's Dec-H25 move the same direction the same day? The first two observations are already in hand and both run opposite (Nov 4->5: FedWatch +8.3pp, Kalshi -14c; Nov 5->6: FedWatch -15.8pp, Kalshi +10.5c).
Component: FedWatch daily settle move. Aggregate: Kalshi Dec-H25 daily move. Causal link: futures repricing is the information; Kalshi should absorb it. Vol window: any day FedWatch moves >=5pp.
Counterparty: n/a (validation-track). Why-it-survives: it adjudicates the H-067 gap's nature (lag vs independent flow) — the level gap alone cannot, and the two in-hand observations already point to independent flow. Economics: n/a (validation-track). Test: daily, delta-FedWatch (hike pp) vs delta-Kalshi (H25 mid, cents), sign agreement. Hard window: Nov 6-13, verdict by Nov 14. Verdict bar: CONFIRM if the signs agree on >=4 of 5 FedWatch-move days (Kalshi tracks futures moves same-day); REJECT if they agree on <=2 of 5 (Kalshi moves independently of futures). Sample: 5 FedWatch-move days. Free (uses the H-067 panel + fedwatch_status). Catalyst: any FedWatch move >=5pp (FOMC minutes Nov 18 is inside the window).

## Response

### Red-Team Analysis of Candidate Hypotheses

---

### PITCH 1: BTC Daily Close Ladder vs Deribit Options-Implied Distribution

#### Red-Team / Efficient Market Argument (Proposer Error)
The apparent dislocation is an apples-to-oranges distribution mapping error. 
1. **Timing mismatch**: Deribit DVOL/daily IV settles to a continuous lognormal terminal price, whereas Kalshi's `KXBTCD` settles specifically on a discrete single-point read (or CF Benchmarks BRTI 14:00 ET print). 
2. **Jump/Pin Risk**: Deribit’s ATM IV cannot simply be plugged into a Gaussian or standard Black-Scholes binary formula. Jump risk, fat tails, and microstructure noise on a 1-day horizon mean an out-of-the-money binary call/put is dominated by local jump diffusion, not diffusion implied by 45% IV. 
3. **Arbitrage Inefficiency**: Deribit trades are USD/USDC/crypto-margined with 24/7 cross-collateralization; Kalshi requires pre-funded USD locked with a wide spread. Market makers on Kalshi are not pricing off retail vibes; they widen quotes to protect against informed latency arbitrageurs picking them off on rapid intraday BTC spot moves. The proposer’s model calculates an theoretical edge that evaporates when accounting for spot delta drift during order transit and jump kurtosis.

#### Attribute Scores (1–5)
- **(a) Mechanism Plausibility**: **4/5** — Real venues with divergent capital access; Deribit vol surface is clearly the institutional benchmark, while Kalshi is heavily retail/isolated maker flow.
- **(b) Falsifiability**: **4/5** — Cleanly tested against 7 daily prints using explicit quantitative threshold differences ($\ge 20\%$ sigma, $\ge 5$¢ tails).
- **(c) Novelty vs Ledger**: **5/5** — Distinct asset class (crypto vol) and component/aggregate setup absent from existing H-045–H-071 ledger.
- **(d) Expected Edge per Unit Effort**: **4/5** — Deribit data (S-041) and Kalshi crypto books update systematically; calculation is programmatic and high-frequency.
- **(e) Viability**: **3/5** — Real edge exists, but taker fees (~1¢ at 20¢ is a 5% drag) and 1¢–2¢ bid-ask spreads leave little room on a 5¢ tail deviation, especially if spot moves against the order while crossing.
- **(f) Meatiness**: **3/5** — Low contract caps at probationary sizing (~$0.96 net per fill), though scalable if caps lift. Closes occur daily at 14:00 ET (rapid catalyst cycle).
- **(g) Executability**: **4/5** — Fully executable on verified liquid strikes (`KXBTCD-26NOV0614-T75799.99` verified 1¢ wide).

---

### PITCH 2: College Football Moneylines vs Book Consensus

#### Red-Team / Efficient Market Argument (Proposer Error)
1. **Fee & Spread Squeeze**: At 50¢, Kalshi’s taker fee is ~1.7¢ each way (or 1.7¢ flattaker + loss of the half-spread of 1¢–2¢). A gross divergence of 3¢–4¢ is completely eaten by frictional transaction costs.
2. **Duplicate Failure Mode of H-062**: The proposer admits H-062 (NBA) saw 46 legs with mean deviation of just 0.84¢ and zero legs $\ge 3.5$¢. The argument that "CFB is lower priority, so gaps will be wider" is wishful thinking: sports market makers run multi-asset automated feeds (e.g., pulling directly from Pinnacle or circulating sharp books). Kalshi makers adjust dynamically using automated webhooks. 
3. **Execution Drag**: Restricted category requiring CA-egress tunnel routing adds latency risk on fast-moving injury or steam moves.

#### Attribute Scores (1–5)
- **(a) Mechanism Plausibility**: **2/5** — Automated market makers do not leave money sitting on retail sports screens; they devig Pinnacle/Circa feeds just as fast for CFB as for NBA.
- **(b) Falsifiability**: **4/5** — Very falsifiable (20 legs across 2 slates with hard 1.5¢ / 0.5¢ thresholds).
- **(c) Novelty vs Ledger**: **1/5** — Near-carbon copy of H-062 applied to a sister sport.
- **(d) Expected Edge per Unit Effort**: **1/5** — Burns Odds API credits to run into the exact same dead end documented on H-062.
- **(e) Viability**: **1/5** — Negative after realistic friction. Even a 5¢ dev leaves ~$0.34 net per trade, which drops to negative EV with minimal slippage.
- **(f) Meatiness**: **2/5** — Only 2 Saturday slates, heavily constrained by probationary position limits.
- **(g) Executability**: **3/5** — Executable, but requires tunneling/CA-egress and suffers from maker fades when line steam occurs.

---

### PITCH 3: Weather Ladder Width vs Model-Average Sigma (Fixes H-060)

#### Red-Team / Efficient Market Argument (Proposer Error)
1. **Unenforced Identity Fallacy**: The lab's standing rule states: *"New hypotheses must name the component, the aggregate, the causal link, and the volatility window... passive daily reads on a fixed clock are not enough."* This pitch is essentially an empirical curve-fitting validation on synthetic indices.
2. **Makers Use Private/Higher-Resolution Ensembles**: Proposer assumes makers price off simple arithmetic averages of legacy GFS and ICON. Professional weather market makers (e.g., Citadel-backed or proprietary prop shops like Speedwell) use ECMWF IFS 51-member ensembles, HRRR, or proprietary high-resolution downscaling, not a simple `(ICON+GFS)/2` blend. The "mispricing" is simply omitted-variable bias on the proposer's model.

#### Attribute Scores (1–5)
- **(a) Mechanism Plausibility**: **3/5** — Correctly diagnoses H-060's algebraic cancellation bug, but naive arithmetic averaging does not reflect sharp weather desk pricing.
- **(b) Falsifiability**: **4/5** — Hard bounds ($\le 0.3^\circ$F vs $\ge 1.0^\circ$F) cleanly resolve whether the ladder tracks the naive blend.
- **(c) Novelty vs Ledger**: **2/5** — Remedial fix for H-060 rather than an intrinsically new concept.
- **(d) Expected Edge per Unit Effort**: **3/5** — Uses free Open-Meteo APIs, clean code reuse.
- **(e) Viability**: **1/5** — Non-executable validation track. Generates $0 PnL directly.
- **(f) Meatiness**: **1/5** — $0 dollar capacity; purely structural/informational.
- **(g) Executability**: **1/5** — Pure validation test; no executable legs or trade triggers proposed.

---

### PITCH 4: CPI Headline Ladder T0.3 Tail Leg vs EIA Gasoline Releases

#### Red-Team / Efficient Market Argument (Proposer Error)
1. **Timing & Accounting Blind Spot**: Gasoline prices during a current weekly EIA release often apply to the *next* or *current* ongoing month, whereas the Oct CPI print is already backward-looking (tracking October gas prices, which are fully known and locked in by AAA and OPIS daily price feeds by month-end). An EIA WPSR release in mid-November has **zero** causal connection to the Oct CPI T0.3 tail leg!
2. **Scale Mismatch**: Retail gasoline is roughly 3.5%–4.0% of the CPI basket. A typical 1% weekly retail gas price fluctuation shifts headline MoM CPI by roughly $0.035 \times 0.01 \approx 0.00035$ (0.035 pp). This does not shift a discrete 0.1% rounded strike bucket probability by $\ge 3$¢ on an intraday basis unless energy experiences a massive structural shock. The proposer mistake is ignoring that Oct energy prices were finalized before November EIA releases.

#### Attribute Scores (1–5)
- **(a) Mechanism Plausibility**: **1/5** — Fatal causal timeline error: November EIA releases (Nov 9, 11, 18) do not retroactively move October CPI prints.
- **(b) Falsifiability**: **4/5** — Highly falsifiable on the 3 release dates.
- **(c) Novelty vs Ledger**: **3/5** — Isolates tail strikes vs H-058/H-070, but shares the underlying CPI family.
- **(d) Expected Edge per Unit Effort**: **1/5** — Tracking an irrelevant catalyst creates negative edge.
- **(e) Viability**: **1/5** — Dead on arrival due to monthly accrual mechanics; taker fees eat any minor noise.
- **(f) Meatiness**: **2/5** — Small capital deployment (~$6.50 risk cap), yielding ~$0.38 gross/net on false premises.
- **(g) Executability**: **3/5** — Executable leg (`KXCPI-26OCT-T0.3`), but the spread (16/18, 2¢ wide) is punitive relative to the microscopic fundamental impact.

---

### PITCH 5: FedWatch Move Correlation: Does Kalshi’s Dec Leg Track Futures?

#### Red-Team / Efficient Market Argument (Proposer Error)
1. **Synthetic Lag Fallacy**: FedWatch is derived from CME 30-Day Fed Funds futures (`ZQ`), which price continuous effective federal funds rate (EFFR) averages across the month. Kalshi's contract settles on the discrete rate outcome of the Dec FOMC meeting. 
2. **Noise vs Signal in Small Sample**: The proposer notes Nov 4–5 and Nov 5–6 moved opposite to FedWatch. This is often an artifact of:
   - FedWatch fixing at 16:00 ET (CME pit close) vs Kalshi's illiquid book drifting after hours on distinct political/macro headline flow.
   - Distinct strike definitions: CME FedWatch embeds meeting probability models based on EFFR holding steady prior to meeting date, whereas Kalshi trades a simple binary.
3. **Validation Trapped**: Demonstrating zero or negative correlation simply proves Kalshi’s book is thinly quoted by stale local retail or that the FedWatch calculation convention differs from the binary contract payoff. It does not provide a direct execution exploit without a paired trading leg.

#### Attribute Scores (1–5)
- **(a) Mechanism Plausibility**: **4/5** — Dissects an acute empirical phenomenon observed in H-067 (directional divergence between FedWatch and Kalshi).
- **(b) Falsifiability**: **5/5** — Directional sign test over 5 observations ($\ge 4$ confirm, $\le 2$ reject) cleanly proves or disproves lead-lag vs independence.
- **(c) Novelty vs Ledger**: **3/5** — Directly extends H-067 from static level-gap testing to dynamic delta/sign-consistency testing.
- **(d) Expected Edge per Unit Effort**: **4/5** — Zero marginal data cost; resolves whether a macro trading strategy against FedWatch is viable.
- **(e) Viability**: **2/5** — Non-executable validation track, but answers whether Kalshi's macro desk can be systematically picked off on futures leads.
- **(f) Meatiness**: **2/5** — Zero immediate trade sizing, but high informational value for subsequent sizing.
- **(g) Executability**: **2/5** — Formulated as a pure validation test; execution requires adding a paired trade trigger.

---

### Ranked Hypotheses (Best-First)

1. **PITCH 1 — BTC Daily Close Ladder vs Deribit Options-Implied Distribution**  
   *Reason*: The only proposed hypothesis with a genuine causal link, institutional pricing anchor (Deribit vol), high-frequency daily resolution, and an executable, tradeable mispricing engine.
2. **PITCH 5 — FedWatch Move Correlation: Kalshi Dec Leg vs Futures Delta**  
   *Reason*: Clean, low-friction validation test that decisively resolves whether the massive dislocation in H-067 is an actionable lag or unbridgeable basis noise.
3. **PITCH 3 — Weather Ladder Width vs Model-Average Sigma**  
   *Reason*: Necessary mathematical patch for the algebraic nullity in H-060, though hindered by pure validation scope and naive blending assumptions.
4. **PITCH 2 — College Football Moneylines vs Book Consensus**  
   *Reason*: Redundant rehash of H-062 with identical microstructure drags, negative EV after taker fees/spreads, and weak plausibility.
5. **PITCH 4 — CPI Headline Ladder T0.3 Tail Leg vs EIA Gasoline Releases**  
   *Reason*: Conceptually broken because November EIA energy releases have zero physical or causal impact on the finalized October CPI print distribution.

---

### The TWO Strongest Hypotheses

1. **PITCH 1 (BTC Daily Close Ladder vs Deribit Options-Implied Distribution)**
2. **PITCH 5 (FedWatch Move Correlation: Does Kalshi Dec Leg Track Futures Moves)**

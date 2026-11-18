# Flash triage — 2026-11-18 (kalshi-hypothesis-daily)

Model: gemini-3.8-flash, thinking-level low. Run 2026-11-18 ~09:30 PT.

## Prompt

Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only.
Rank them best-first with one-line reasons and name the TWO strongest.

Context (do not re-propose these; they are live, queued, or dead):
- LIVE TESTING: H-068 Nov CPI ladder mu vs nowcast; H-070 Oct CPI print -> Dec hike leg (ratio 0.81); H-071 Fed term structure Jan/Mar lags Dec (CPI betas Jan 2.38 / Mar 0.31); H-082 PPI print-response (ratio 0.67 unscored); H-083 Dec H26 vs ZQ >25bp bucket (validation, trending reject); H-087 5-day BTC ladder IV-response; H-089 clean-day IV-response (validation, 1 clean day scored, ratio +12.6%); H-091 AK RCV tabulation -> B45 (verdict Nov 19); H-092 Nov CPI center-leg fade; H-094 ETH daily ladder weekend split; H-095 crash-day expansion fade; H-096 Jan H25 print-response (prints: Core PCE Nov 25, Payrolls Dec 4, CPI Dec 10, PPI Dec 11); H-097 5-day IV-response + event-crush maker fade.
- QUEUED: H-088 Dec CPI ladder mu (opens Dec 1); H-090 Payrolls Dec 4 -> Dec hike leg (opens Dec 1); H-093 5-day BTC ladder weekend split (opens ~Nov 20).
- DEAD (do not generalize): sums/adding-up, definitional identities, attention 0-3, level gaps as level trades, lottery tails/longshot bias, sportsbook-consensus level gaps, flow triggers, quoting/liquidity pools, CPI headline-core wedge, fundamentals/fundraising, weather warmth bias as trade, cross-venue gaps without settlement screen. T-003 cross-venue screen today: max net edge -1c, no FLAG. Kalshi Dec H25 92.5c vs ZQ Dec hike 95.5% is a 3pp level gap that does NOT converge (H-083 pattern) — do not pitch level-gap trades on it.
- Last 3 days' triage losers (do not recycle): retail sales -> Dec leg (clone of H-070/H-082); 5-day tail fade (short-gamma, 95c risk for 5c); Jan beta forward-only (H-071 already failed on CPI); 5-day ATM leg vs Deribit smile (validation, day-1 dev inside reject bar); Dec H0 vs ZQ hold-bucket (tick-floor artifact); Kalshi H26 vs PMUS hike50 (cross-venue, screen says -1c).

PITCH 1 — Core PCE Nov 25 -> Dec H25 print-response (M-01 "other prints -> Dec leg"; validation panel + conditional trade).
Mechanism: M-01. CPI moved the Dec hike leg at 81% of the FedWatch move (H-070); PPI 67% unscored (H-082). Core PCE (Nov 25, 8:30 ET) is the Fed's preferred gauge and the last inflation print before the Dec 8-9 FOMC. If the Dec leg under-responds to PCE the way it marginally did to CPI, the print-response lag is a general mechanism with a third tradeable release; if it tracks >=80%, the CPI read was print-specific. Counterparty: the Fed-book makers who price the hike leg off the futures consensus, not the live PCE print — same flow as H-070/H-082. Why-it-survives: the PCE print and the Fed decision are priced by different books with different makers and update speeds; nobody wires the PCE surprise into the Dec leg in the print minute. Economics (honest): at H-070's 81% pass-through, a 5pp FedWatch move leaves ~1c of lag, inside the 2c round trip (1c spread + 1c fee at 92.5c), so the trade fires ONLY on a big surprise (|dFedWatch| >=8pp AND lag >=3c); the value is the mechanism test, and a confirm justifies a standing release-day screen across prints. Catalyst: Core PCE Nov 25, 8:30 ET; Dec FOMC Dec 8-9. Leg/side: BUY YES KXFEDDECISION-26DEC-H25 if hot PCE and the leg lags; BUY YES H0 if cool PCE and H0 lags. Dec H25 92.5c mid (bid 92/ask 93, spread 1c, taker fee 1c at 92.5c); size ~7 contracts at the probationary cap (~$6.50 max loss); route marketable via CA egress. Hard window: Nov 18-26, verdict Nov 27. Verdict bar: CONFIRM if |dKalshi| <50% of |dFedWatch| while |dFedWatch| >=5pp; REJECT if |dKalshi| >=80% of |dFedWatch|; INCONCLUSIVE if |dFedWatch| <5pp. Sample: 1 release. Free (Kalshi + S-047 ZQ + consensus).

PITCH 2 — ETH IV-spike-day sigma response (M-09 -> ETH; validation-track).
Mechanism: M-09 untested slot, generalized to ETH. H-089 showed BTC's daily ladder under-responds on clean IV-move days (ratio +12.6% on the one scored day). ETH's IV (65-70%) runs far hotter than BTC's and its ladder is thinner (6 two-sided legs vs 20). If the ETH ladder also under-responds to Deribit ETH IV moves on clean days, the IV-response gap is a cross-crypto mechanism, not a BTC quirk; if it tracks, H-089's under-response is BTC-specific. Counterparty: n/a (validation-track). Why-it-survives: adjudicates whether the IV-response gap generalizes — the question H-089 cannot answer on BTC alone; reuses the H-094/S-055 pipeline already wired (Deribit ETH chain trial day 2 today). Economics: n/a validation-track; a confirm would justify a trade-track follow-up on the next spike day. Catalyst: next clean ETH IV-spike day (dIV >=5pp, index move <1%) within 14 days. Leg: KXETHD daily ladder sigma vs Deribit ETH ATM IV (S-055); same T-corrected ratio construction as H-089. Hard window: Nov 18-Dec 11, verdict Dec 12. Verdict bar: CONFIRM (under-responds) if ratio <50% on >=2 spike days; REJECT if 80-120% on >=2; INCONCLUSIVE if 0 spike days fire. Sample: 2+ spike days. Free.

PITCH 3 — ETH 5-day ladder weekend split (M-03 -> ETH weekly; QUEUED trade-track).
Mechanism: M-03 untested slot "other crypto ladders" at the 5-day horizon. H-093 queues the BTC 5-day weekend split for the Nov 20 listing; the ETH 5-day ladder (KXETHD-26NOV2017 closes Nov 20; next lists ~Nov 20, closes ~Nov 25) spans the same Nov 21-22 weekend. Deribit ETH IV has its own weekend theta crush; the ETH 5-day ladder's makers reprice off the ETH index/realized vol, not the Deribit ETH surface, so the ladder's sigma should compress relative to the time-scaled Deribit benchmark over the weekend. Distinct from H-094 (daily ETH) and H-093 (5-day BTC). Counterparty: the ETH 5-day ladder's makers, who reprice off the index, not the Deribit ETH surface. Why-it-survives: nobody wires a weekend-aware Deribit ETH IV into a 5-day Kalshi ETH screen — the lab's own ETH smile wiring only landed Nov 17 (S-055 day-1). Economics: tail legs 2-5c, spread 1-2c, taker fee ~0.3c; a 5c weekend dev at ~80 contracts nets ~$2.00 on a clean move (same as H-093/H-094). Trade shape: the tail leg >=5c from its horizon-corrected Deribit-implied probability on the weekend read, side per the dev, spread <=2c, size ~80 contracts, route marketable via CA egress (verify crypto category). Catalyst: Nov 21-22 weekend inside the Nov 20-25 ETH 5-day ladder. Hard window: opens ~Nov 20 (confirm listing + weekend inside; confirmation deadline Nov 20), test Nov 20-25, verdict Nov 26. Verdict bar: CONFIRM if weekend sigma dev is >=20pp more compressed than adjacent weekday devs; REJECT if within 10pp. Sample: 1 weekend + 2 weekday reads. Free (Kalshi + S-055).

PITCH 4 — Jan H26 tail vs ZQ Jan >25bp bucket (M-10 slot; validation-track).
Mechanism: M-10 untested slot "Jan/Mar tail legs vs ZQ buckets". H-083 tests Dec H26 vs the ZQ Dec >25bp bucket (4.5%) and is trending reject (panel +3.5/-5.2/-9.0/-2.0/-2.0/-3.0/+1.0, confirm bar unreachable). The Jan leg is the unpinned one: ZQ Jan hike prob 74.7% vs Kalshi Jan H25 61.0c (13.7pp gap, H-096 archive). If the Jan TAIL (H26, the >25bp leg) tracks its ZQ bucket (3.3%, Nov 16) while the H25 leg gaps, the mispricing is leg-specific, which matters for any Jan trade; if the tail gaps the same way, the whole Jan curve is dislocated from ZQ. Counterparty: n/a (validation-track). Why-it-survives: adjudicates whether the Jan dislocation is a level-leg artifact or a curve-wide gap — the question H-096's archive observation cannot answer; reuses H-083's pipeline one tenor out. Economics: n/a validation-track; a confirm (persistent >=5c gap) would mark the Jan tail as dislocated and a reject (tracks within 2c) would kill Jan-tail trades and focus any Jan edge on the H25 leg. Catalyst: none needed — daily panel; FOMC minutes today Nov 18 is the first vol window. Leg: KXFEDDECISION-27JAN-H26 vs ZQ Jan 4.50-4.75% bucket (3.3%, Nov 16 close); baseline (Jan H26 mid + spread) established on first read. Hard window: Nov 18-Dec 11, verdict Dec 12. Verdict bar: CONFIRM if |gap| >=5c on >=4 of 6 reads; REJECT if |gap| <=2c on >=4 of 6; INCONCLUSIVE if the leg is one-sided/illiquid on >=3 reads. Sample: 6 daily reads. Free.

PITCH 5 — Payrolls Dec 4 -> Mar H25 (M-01; QUEUED conditional trade-track).
Mechanism: M-01 "jobs report/other prints -> Dec leg" extended to the Mar leg, plus M-10's Mar-leg slot. H-071 measured the Mar leg's print beta at CPI (0.31 — severe under-move) and PPI (unscored); H-090 covers payrolls->Dec and H-096 covers payrolls->Jan. Payrolls Dec 4 (8:30 ET) is the last employment data before the Dec 8-9 FOMC and the biggest remaining surprise distribution. If the Mar leg under-responds to payrolls the way it did to CPI, the print-response lag steepens with tenor (Dec 0.81 -> Mar 0.31), a tradeable term-structure pattern; if Mar tracks >=80%, the CPI beta was print-specific. Counterparty: the Mar-leg makers who price off the futures consensus, not the live payrolls print — same flow as H-070/H-071. Why-it-survives: the payrolls print and the Mar decision are priced by different books with different makers and update speeds; the Mar leg is thin and far-dated, so nobody wires the payrolls surprise into it in the print minute. Economics (honest): Mar H25 mid 63.5c (Nov 17; spread TBD at first read, assume ~2c; taker fee ~2c at 63.5c). At H-071's 0.31 beta, a 5pp ZQ-Mar-bucket move leaves a ~3.5c lag — net ~0c after fees at the assumed spread; the trade fires ONLY on a big surprise (|dZQ Mar| >=8pp AND lag >=5c). The value is the third tenor in the term-structure pattern, and a confirm justifies a standing release-day screen on the Mar leg. Size ~10 contracts at the probationary cap (~$6.35 max loss). Trade shape: BUY YES KXFEDDECISION-27MAR-H25 if hot payrolls and the leg lags the ZQ Mar bucket; BUY YES H0 if cool; at the executable ask, spread <=2c, route marketable via CA egress. Catalyst: Nov payrolls Dec 4, 8:30 ET; Dec FOMC Dec 8-9. Hard window: opens Dec 1 (confirmation deadline Dec 1 — confirm payrolls date + ZQ Mar strip live), test Dec 1-5, verdict Dec 6. Verdict bar: CONFIRM if |dKalshi Mar H25| <50% of |dZQ Mar hike%| while |dZQ Mar| >=5pp; REJECT if >=80%; INCONCLUSIVE if |dZQ Mar| <5pp. Sample: 1 release. Free.

## Response

### Red-Team Analysis of Candidate Hypotheses

---

### PITCH 1: Core PCE Nov 25 $\rightarrow$ Dec H25 Print-Response (Conditional Trade / Validation)

#### Efficient Market / Proposer Model Error
The Dec meeting is weeks away, and the market is already pricing a 92.5c probability (~95.5% on FedWatch/ZQ). Core PCE rarely creates massive surprise standard deviations relative to CPI because CPI and PPI components are already published and used by street economists to formulate near-deterministic PCE "nowcasts." 
Therefore, the true surprise distribution on Core PCE is tiny. The proposer mistakes an apparent "under-response" for market makers correctly incorporating the already-known CPI/PPI subcomponent pass-throughs into the Fed curve well before 8:30 AM on Nov 25. Furthermore, at a 92.5c base, the contract suffers from acute convexity compression and a strict 2c round-trip hurdle (1c spread + 1c taker fee). Even with a 5pp FedWatch move, 81% pass-through leaves ~1c gross edge, resulting in guaranteed negative expectancy after execution friction.

#### Scores (1–5)
- **(a) Mechanism Plausibility: 3/5** — Print-lag exists, but PCE surprise variance is low post-CPI/PPI.
- **(b) Falsifiability: 4/5** — Clean pass/fail bar based on relative beta vs FedWatch.
- **(c) Novelty: 2/5** — Near clone of H-070/H-082 applied to a third data release.
- **(d) Expected Edge / Effort: 2/5** — Very low; requires high macro vol to clear a 2c fee barrier on a 92.5c leg.
- **(e) Viability: 2/5** — Unlikely to clear taker fees unless $|d\text{FedWatch}| \ge 8\text{pp}$, which rarely occurs on PCE.
- **(f) Meatiness: 2/5** — Prob cap (\$6.50 max risk) and low event-surprise variance yield negligible expected PnL.
- **(g) Executability: 3/5** — Highly bounded by the 1c tick grid and wide taker fees at the 90c+ boundary.

---

### PITCH 2: ETH IV-Spike-Day Sigma Response (Validation-Track)

#### Efficient Market / Proposer Model Error
ETH daily options on Deribit and Kalshi daily ladders trade on completely different settlement mechanics and clientele. Kalshi ETH daily ladders settle on a specific CF Benchmarks/BRR index window, while Deribit trades continuous variance. The apparent under-response on spike days is not maker sloth; it is the structural presence of high retail noise and stale resting limit orders on a 6-leg illiquid Kalshi book. 
Moreover, requiring a "clean day" ($d\text{IV} \ge 5\text{pp}$ while index move $<1\%$) is an extreme filter: implied vol spikes without an underlying spot move in ETH are rare regime artifacts (e.g., weekend liquidity vacuums or localized synthetic funding squeezes). The proposer will likely sit through the entire 14-day window with zero triggers (an `INCONCLUSIVE` graveyard).

#### Scores (1–5)
- **(a) Mechanism Plausibility: 3/5** — Under-response on thin alt-crypto books is plausible, but conditioned on a rare clean-day filter.
- **(b) Falsifiability: 3/5** — High risk of failing to sample: clean spike days ($d\text{IV} \ge 5\text{pp}$, $|\Delta S| < 1\%$) are scarce.
- **(c) Novelty: 3/5** — Cross-asset extension of H-089 to ETH.
- **(d) Expected Edge / Effort: 3/5** — Pure validation pipeline; zero immediate monetization.
- **(e) Viability: 2/5** — Non-tradable validation track; spreads on Kalshi ETH dailies (often 3–5c wide) make downstream trades uneconomic.
- **(f) Meatiness: 1/5** — Zero capacity (validation).
- **(g) Executability: 4/5** — Data capture is straightforward via S-055 and Kalshi API.

---

### PITCH 3: ETH 5-Day Ladder Weekend Split (Trade-Track)

#### Efficient Market / Proposer Model Error
The proposer assumes Kalshi makers reprice off spot/realized vol and miss the Deribit theta crush over the weekend. In reality, Kalshi crypto market makers run multi-asset delta-neutral quoting engines that price directly off real-time Black-Scholes/Merton surfaces anchored to Deribit feeds. 
What looks like an implied sigma compression deviation is an artifact of the thin, disjointed quotes: Kalshi ETH 5-day contracts have massive wide spreads (often 3c to 8c wide on tails) and a virtually non-existent order book. A 5c model deviation is entirely swallowed by the bid-ask bounce. To execute 80 contracts marketable via CA egress, the trade will cross wide spreads, incur substantial price impact, pay ~0.3c–0.5c taker fees, and end up holding a decaying lottery tail with negative real expectancy.

#### Scores (1–5)
- **(a) Mechanism Plausibility: 3/5** — Weekend theta mismatch exists, but makers on 5-day expiries already flatten implied vol for weekend calendar time.
- **(b) Falsifiability: 4/5** — Quantitative comparison against adjacent weekdays is well-defined.
- **(c) Novelty: 3/5** — Generalizes H-093 (BTC 5-day) and H-094 (ETH daily) into ETH 5-day.
- **(d) Expected Edge / Effort: 2/5** — High modeling effort for tail legs that suffer from extreme illiquidity.
- **(e) Viability: 2/5** — Kalshi ETH 5-day order books are too shallow to absorb 80 contracts at $<2\text{c}$ spread without crossing into negative expectancy.
- **(f) Meatiness: 3/5** — Fast catalyst (Nov 21–22 weekend) with quantifiable capacity (~80 contracts).
- **(g) Executability: 2/5** — High slippage risk; 2-sided tail markets on ETH 5-day are rarely $\le 2\text{c}$ wide.

---

### PITCH 4: Jan H26 Tail vs ZQ Jan >25bp Bucket (Validation-Track)

#### Efficient Market / Proposer Model Error
The prompt explicitly notes that "level gaps as level trades" and "cross-venue gaps without settlement screen" are dead. Furthermore, H-083 (Dec H26 vs ZQ $>25\text{bp}$ bucket) is already trending toward a hard reject. The proposer is attempting to rescue a failing hypothesis by rolling it one month forward to Jan.
The proposer claims the Jan H26 leg ($>25\text{bp}$ hike) vs ZQ bucket (3.3%) tracks differently than the H25 leg. In reality, deep tail contracts on Kalshi trade at a persistent 1c–3c structural retail floor (longshot/tick bias) or reflect differences in SOFR-Fed Funds basis, calendar settlement definitions, and collateral lockup costs. Testing a 3.3% tail on a contract with a 1c minimum tick guarantees that noise, tick quantization, and wide maker spreads will swamp any theoretical signal.

#### Scores (1–5)
- **(a) Mechanism Plausibility: 2/5** — Rolling a dying hypothesis (H-083) to a deferred month does not fix the structural settlement/tick-floor wedge.
- **(b) Falsifiability: 4/5** — Simple 6-read gap panel with clear numeric criteria.
- **(c) Novelty: 2/5** — Near-identical re-hash of H-083 and H-096 archive observations.
- **(d) Expected Edge / Effort: 1/5** — Validation on a tail leg that cannot be harvested due to tick size constraints.
- **(e) Viability: 1/5** — Pure level gap screening on tails without settlement convergence; violates dead-hypothesis constraints.
- **(f) Meatiness: 1/5** — Zero capacity (validation-only, unharvestable tail).
- **(g) Executability: 3/5** — Passive observation is easy, but the contract is chronically illiquid and one-sided.

---

### PITCH 5: Payrolls Dec 4 $\rightarrow$ Mar H25 (Conditional Trade-Track)

#### Efficient Market / Proposer Model Error
The proposer mistakes low trading interest for a systematic, tradeable pricing inefficiency. The Mar 2026/2027 FOMC leg is three months away; market participants do not adjust Mar H25 immediately on Non-Farm Payrolls (NFP) because the transmission mechanism from a single payroll print to a meeting two cycles out is mediated by two intervening CPI prints, another NFP, and the immediate Dec/Jan FOMC dots and guidance.
The low beta (0.31) observed in H-071 on CPI is not "under-response lag" by lazy market makers—it is the mathematically correct structural discount factor for macro uncertainty and future policy optionality. Furthermore, the Mar contract trades at a ~2c spread with a 2c taker fee at 63.5c. The proposer's own honest economics acknowledge that even with a $3.5\text{c}$ gross move on an $8\text{pp}$ surprise, net edge is $\le 0\text{c}$ after crossing a 2c spread and paying a 2c fee.

#### Scores (1–5)
- **(a) Mechanism Plausibility: 3/5** — Print-response transmission weakens naturally across the curve; low beta is structural, not an exploitable lag.
- **(b) Falsifiability: 4/5** — Concrete beta thresholds ($<50\%$ vs $\ge 80\%$) on an $8\text{pp}$ trigger.
- **(c) Novelty: 4/5** — Extends print-response term structure to the March contract (M-10/M-01 gap).
- **(d) Expected Edge / Effort: 3/5** — High informational value on term-structure decay; clean event trade setup.
- **(e) Viability: 2/5** — Fee hurdle ($2\text{c}$ taker fee at $63.5\text{c} + 2\text{c}$ spread = $4\text{c}$ friction) requires a catastrophic macro outlier ($|d\text{ZQ}| \ge 12\text{pp}$) to extract real profit.
- **(f) Meatiness: 3/5** — NFP has the required macro variance to generate real moves; capacity is decent if makers quote size.
- **(g) Executability: 2/5** — Severe friction drag: crossing a 2c spread with 2c fees on a 63c leg eats the entire theoretical mispricing.

---

### Comparative Scorecard

| Pitch | (a) Mech | (b) Fals | (c) Nov | (d) Edge/Eff | (e) Viab | (f) Meat | (g) Exec | Total |
|---|---|---|---|---|---|---|---|---|
| **P1: Core PCE $\rightarrow$ Dec H25** | 3 | 4 | 2 | 2 | 2 | 2 | 3 | **18** |
| **P2: ETH IV Spike Day** | 3 | 3 | 3 | 3 | 2 | 1 | 4 | **19** |
| **P3: ETH 5-Day Weekend** | 3 | 4 | 3 | 2 | 2 | 3 | 2 | **19** |
| **P4: Jan H26 vs ZQ Tail** | 2 | 4 | 2 | 1 | 1 | 1 | 3 | **14** |
| **P5: Payrolls $\rightarrow$ Mar H25** | 3 | 4 | 4 | 3 | 2 | 3 | 2 | **21** |

---

### Ranked Hypotheses

1. **PITCH 5 — Payrolls Dec 4 $\rightarrow$ Mar H25**  
   *Reason:* Highest information yield on curve transmission with a catalyst volatile enough to clear taker hurdles, despite severe fee drag.
2. **PITCH 3 — ETH 5-Day Ladder Weekend Split**  
   *Reason:* Actionable trade setup with imminent weekend catalyst, though execution will fight extreme tail illiquidity.
3. **PITCH 2 — ETH IV-Spike-Day Sigma Response**  
   *Reason:* Clean validation test for cross-crypto mechanism generalization, but severely bottlenecked by rare "clean spike" trigger conditions.
4. **PITCH 1 — Core PCE Nov 25 $\rightarrow$ Dec H25**  
   *Reason:* Highly redundant with H-070/H-082, while PCE component pre-computation suppresses the surprise variance needed to overcome fee drag.
5. **PITCH 4 — Jan H26 Tail vs ZQ Jan >25bp Bucket**  
   *Reason:* Flawed level-gap validation on an unharvestable 3% tail leg that simply rolls a dying H-083 hypothesis forward.

---

### The TWO Strongest Candidates

1. **PITCH 5 (Payrolls Dec 4 $\rightarrow$ Mar H25):** The strongest macro candidate because Payrolls produces genuine surprise variance, allowing the lab to map the term-structure decay of print-response betas across Dec, Jan, and Mar tenors.
2. **PITCH 3 (ETH 5-Day Ladder Weekend Split):** The strongest crypto candidate because it tests a structural theta mismatch on an immediate timeline (Nov 21–22) with a clearly defined executable trade shape, avoiding the rare-event trigger trap of Pitch 2.

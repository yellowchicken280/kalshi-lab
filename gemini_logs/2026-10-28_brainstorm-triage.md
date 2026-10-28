Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade.
Rank them best-first with one-line reasons and name the TWO strongest.

Context: Kalshi lab, portfolio ~$260, per-position max loss max(5% of venue portfolio, $5), taker fee ceil(0.07*C*P*(1-P)) (~1.75c max). Existing ledger already covers: Fed blackout spreads/levels/depth (H-018/H-020/H-029, all resolved), Fed cross-venue October (H-030) and December levels (H-037), December overreaction vs FedWatch (H-033), Senate tails vs copula model at rho=0.65 (H-026), Senate control-vs-ladder (H-027), House control lag vs PMUS (H-028), Senate seats cross-venue legs (H-035), Senate internal sum (H-036), House seats buckets vs PMUS (H-039), House control vs seats (H-042), WS series cross-venue (H-032/H-038/H-043), weather warmth bias (H-004), weather width vs ensemble (H-044, testing from today), October CPI mu vs nowcast (H-045, testing from today), NFL Gamma segmentation REJECTED (H-034, 0.32c), tennis underdog timing (H-001, STALLED). No new sum/adding-up candidates (deprioritized 2026-10-25). No attention mechanisms without a sharper mechanism than "eyeballs" (0-3 record). Odds API quota is EXHAUSTED (0/500) until the monthly reset, so any design needing paid pulls is dead unless it uses free feeds (Kalshi, PMUS gateway, Gamma, NWS, Open-Meteo, Cleveland Fed nowcast).

CANDIDATE A — Decision-day December-leg cross-venue speed gap (Fed).
Hypothesis: In the hours after the Oct 28 2pm ET FOMC decision, PMUS's December no-change leg reprices first and Kalshi's Dec-H0 leg lags by >=1.5c for at least one afternoon read.
Mechanism: PMUS's macro book is rebate-backed and deeper; Kalshi's December back-month book has fewer makers quoting it, so retail flow moves it with a lag. Different cut from H-037 (December LEVEL gap, daily mornings) and H-033 (Kalshi Dec vs FedWatch overreaction): this is intraday SPEED, cross-venue.
Test: Baseline this morning Oct 28 (Kalshi Dec-H0 20.5c vs PMUS Dec no-change 22.5c, dev -2.0c, already read). Post-decision reads via the 2h thesis-watch cycles: ~3pm PT (+4h after decision/presser) and next morning Oct 29 9am PT (this cron). Metric: dev = Kalshi Dec-H0 mid minus PMUS Dec no-change mid at each read; predicts |dev| widens to >=3.5c (from -2.0c baseline) in the same direction at the +4h read and converges by next morning. REJECT if |dev| stays within 1c of baseline at both reads. Read owner named upfront: 2h thesis-watch afternoon cycles (H-009 lesson: no owner = STALE; if the watch misses the +4h read, the test is INCONCLUSIVE, not confirmed).
Counterparty: Kalshi December retail flow and slow back-month makers. Why-it-survives: back-month books get less quoting attention; the decision-afternoon repricing window is hours, and the two venues' books are not fungible. Economics: Dec-H0 ~20c, 1.5-2c lag edge, ~65 contracts at the $13.29 cap = ~$1.00-1.30/trade, and the design repeats for the Dec 9 meeting and Nov 18 minutes. Free (Kalshi + PMUS gateway).

CANDIDATE B — Senate interior legs vs recalibrated-rho copula model.
Hypothesis: With the copula correlation recalibrated to the market-implied rho of 0.15-0.25 (not the imported polling-error rho=0.65 used in H-026), at least two interior Senate-seat legs (E47-E52) deviate >=2c from model fair persistently, daily Oct 28-Nov 2.
Mechanism: the ladder's interior legs are priced leg-by-leg off retail flow and stale correlation assumptions; our model with market-implied rho reprices the whole ladder consistently, so legs whose prices embed the wrong correlation are systematically off. Different cut from H-026 (tails only, rho=0.65) and T-002 (live ladder thesis): this is interior legs vs a recalibrated model, paper only.
Test: Daily ~9am PT Oct 28-Nov 2: model marginals from senate_model.py with rho=0.20 (sensitivity at rho=0.15/0.25 reported) vs Kalshi E47-E52 YES mids. Metric: mean signed dev per leg over ~6 days. Predicts >=2 legs with |mean dev| >=2c and consistent sign. REJECT if all interior legs sit within 1c of model at every rho in the band. Free (Kalshi + existing model).
Counterparty: ladder makers quoting off stale correlation / retail flow on interior legs. Why-it-survives: this is a model edge, not "nobody noticed" — the ladder is quoted leg-by-leg, and a consistent joint-distribution model is a different object from 15 independent books; the T-002 lesson (market-implied rho 0.15-0.25 vs polling rho 0.65) is the new evidence the regime changed. Economics: E48 trades 15/16 with 1c spreads; 2c devs on 2-3 legs = ~$0.50-1.00/trade at the cap, resolution Nov 3 (6 days, no lockup). Circularity risk stated: rho is estimated from the same market, so the test must show legs off-model at ALL rho in 0.15-0.25, not just one fitted value.

CANDIDATE C — ATP favorite legs rich vs Gamma (tennis cross-venue).
Hypothesis: In Vienna/Basel/Tokyo matches Oct 29-Nov 1, Kalshi favorite legs (consensus >=0.60) sit >=1.5c above Gamma match-winner prices on average, while underdog legs show no such premium.
Mechanism: Kalshi's retail-heavy tennis book overbacks favorites (the mirror image of H-001's finding that Kalshi underdog mids sit ~1.2c BELOW book consensus); Gamma's global book prices off sharper consensus. If favorites and underdogs deviate symmetrically, it's a venue-level shift, not a favorite bias — that split falsifies it. Different cut from H-034 (NFL moneylines, REJECTED at 0.32c — tennis books are far thinner than NFL, which is the liquidity reason this sample differs) and H-031 (WTA venue agreement, control datum only).
Test: Daily Oct 29-Nov 1: pair Kalshi KXATPMATCH/KXWTAMATCH legs to Gamma main-market prices (upcoming-only + main-market filter, H-031 discipline; CLOB depth caveat from S-029 carried, not hidden). Metric: mean dev (Kalshi minus Gamma) on favorite legs vs underdog legs, ~10-15 matches. Predicts favorite mean dev >=+1.5c AND underdog mean dev <=+0.5c. REJECT if favorite mean dev <=0. Free (Kalshi + Gamma keyless).
Counterparty: Kalshi tennis retail flow. Why-it-survives: tour tennis is a thin retail niche on Kalshi; nobody wires Kalshi-vs-Gamma tennis pairs daily; Gamma's global book is a different population. Economics: favorite legs 60-80c, 1.5c dev = ~$0.25-0.35/trade at the cap (fewer contracts on high-priced legs); modest capacity, daily matches through Nov 1, no lockup. Honest limit: thin-book noise may swamp 1.5c; the favorite/underdog split is what separates signal from venue shift.

CANDIDATE D — Virginia Senate vote-count ladder vs PMUS turnout (relational conversion).
Hypothesis: Kalshi's Virginia Senate vote-count threshold ladder (KXMIDTERMVOTETURN-VASEN, e.g. above-2,400,000) implies a turnout rate >=2pp away from PMUS's Virginia Senate turnout market, persistently, daily Oct 28-Nov 2.
Mechanism: Kalshi lists vote COUNT thresholds and PMUS lists turnout RATES for the same race; converting counts to rates needs the registered-voter denominator (public VA data), a step nobody wires together — so the two books can disagree about the same latent quantity (turnout) without either side noticing. Different cut from H-039/H-035 (seat levels): this is a latent-quantity conversion, not a level comparison.
Test: DAY-1 GATE (before the first read counts): resolve the PMUS VA Senate turnout slug and read both contracts' settlement rules — if the denominators/definitions differ materially (e.g. total votes cast vs ballots counted, different voter-roll vintages), the test is INCONCLUSIVE, not confirmed (T-012 settlement-equivalence rule). Then daily ~9am PT Oct 28-Nov 2: Kalshi-implied turnout = threshold-mid-implied expected count / VA registered voters vs PMUS turnout mid. Metric: mean |dev| in pp over ~6 days. Predicts >=2pp. REJECT if <=0.5pp. Free (Kalshi + PMUS gateway + public voter-roll data).
Counterparty: the other venue's turnout makers. Why-it-survives: format mismatch (counts vs rates) deters wiring the comparison; turnout is a thin, neglected market vs control/seats. Economics: vote-count legs are threshold ladders with 1c spreads; a 2pp turnout gap moves the at-the-money threshold leg by several cents = ~$0.50-1.00/trade at the cap, resolution Nov 3. Honest limit: the denominator (registered voters) is itself uncertain, so the bar (2pp) must clear denominator error; the day-1 gate exists to kill it cleanly if the definitions don't line up.

CANDIDATE E — Weather ladder as forecaster: ladder-implied distribution vs NWS point forecast (skill, not bias).
Hypothesis: Over Oct 28-Nov 10, the Kalshi ladder's probability-weighted mean is a WORSE predictor of the ASOS station actual high than the NWS point forecast (higher MAE by >=0.5F on the panel).
Mechanism: retail point-betting distorts the ladder's mean (H-004's warmth bias, panel mean +1.55F through Oct 28) while the NWS forecast is a professional model; if the ladder's mean beats the forecast, the "retail distorts weather prices" story inverts — that result falsifies the bias-as-edge reading of H-004. Different cut from H-004 (bias vs forecast) and H-044 (width vs ensemble): this is forecast SKILL against actuals, closing the settlement loop S-030 proposes.
Test: Daily Oct 28-Nov 10: NWS forecast high (S-002), Kalshi ladder mean (h4 read), ASOS actual high (S-030 IEM feed, SELF keyless) for NYC/CHI/LAX. Metric: MAE(ladder mean) minus MAE(NWS forecast) over ~30 city-days. Predicts >=+0.5F (ladder worse). REJECT (inverts) if ladder MAE <= forecast MAE. Free (Kalshi + NWS + IEM keyless). Depends on S-030 integration (SELF, ~1 request/day/station).
Counterparty: weather-ladder point bettors (the flow that would have to be wrong for the ladder to lose to the forecast). Why-it-survives: nobody scores the weather ladder as a forecaster — it is traded as a betting book, not evaluated as a model, and settlement actuals are public but unwired into the lab's reads. Economics: thin as a standalone trade (~$0.20-0.40/trade per city-day) — its value is as the model-validation leg for H-004: if the ladder loses to the forecast by >=0.5F, the warmth bias is a real edge input; if it wins, H-004's bias is forecast error, not market error, and the lab stops trading it. Daily settlement, no lockup.

---

## Response (gemini-3.8-flash, thinking-level low, 2026-10-28)
### Efficient-Market / Model-Error Counterarguments

*   **A (Decision-day Fed cross-venue speed gap):** What looks like a "lag" is an illiquid CLOB wide-spread artifact, stale quotes that cannot be hit at the recorded mid, or PMUS pricing in a subtle settlement/cut-off difference. If PMUS moves first, algorithmic cross-market arb bots (who pay near-zero maker fees and have direct WebSocket connections) pick off any real mispricing within seconds, not +4 hours. If it remains 4 hours later, the bid-ask spread is likely wider than the gap, or Kalshi is pricing a structural basis you haven't modeled.
*   **B (Senate interior legs vs copula model):** You calibrated rho (0.15-0.25) to the *same* market you are evaluating. Any residual deviation across legs is not "stale quoting"—it is structural misspecification of the copula (e.g., assuming Gaussian/t-copula symmetry when multi-seat joint distributions have fat, asymmetric tail dependence across swing states, or house effects in polling). The market is pricing non-linear cross-seat conditioning that a single scalar rho cannot capture.
*   **C (ATP favorite legs rich vs Gamma):** High-probability contracts (>0.60) naturally trade at slight nominal premiums on retail-heavy books due to longshot bias in reverse (retail buying favorites as "safe yield"), but Gamma and Kalshi have entirely different settlement rules on tennis retirements/walkovers (e.g., 1-set completed vs match completed). A 1.5c gap on a 70c contract is 2.1%, completely consumed by Kalshi taker fees (~1.47c at 70c) and Gamma CLOB slippage.
*   **D (VA Senate vote-count vs PMUS turnout):** The denominator problem is lethal. "Registered voters" in Virginia is not a fixed denominator; voter rolls are cleaned continuously, active vs. inactive registration classifications differ, and third-party turnout markets settle against state-certified turnout formulas (sometimes ballots cast / active registered voters; sometimes total voting-age population [VAP] or voting-eligible population [VEP]). The 2pp deviation reflects denominator definition divergence, not a market mispricing.
*   **E (Weather ladder as forecaster vs NWS):** The Kalshi weather contract does not settle on NWS continuous daytime high; it settles on the ASOS maximum calendar-day temperature reported in the daily local climate report (CLI/DSM). NWS point forecasts predict meteorological daytime peak, missing midnight temperature spikes or pre-frontal surges. The ladder "warmth bias" reflects this asymmetric right-tail settlement risk, not retail incompetence.

### Candidate Scoring (1-5 Scale)

| Metric | A (Fed Speed) | B (Senate Copula) | C (Tennis Favs) | D (VA Turnout) | E (Weather Skill) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **(a) Mechanism Plausibility** | 3 | 3 | 2 | 2 | 4 |
| **(b) Falsifiability** | 4 | 4 | 4 | 3 | 5 |
| **(c) Novelty vs Ledger** | 4 | 2 | 3 | 4 | 3 |
| **(d) Expected Edge / Effort** | 4 | 3 | 1 | 2 | 4 |
| **(e) Viability (Post-Fee Edge)** | 3 | 2 | 1 | 1 | 4 |
| **(f) Meatiness (Capacity/Dollars)**| 3 | 3 | 2 | 2 | 2 |
| **Total Score** | **21** | **17** | **13** | **14** | **22** |

### Detailed Evaluations

#### CANDIDATE A — Decision-day December-leg cross-venue speed gap (Fed)
*   **(a) Mechanism (3/5):** Retail delay on back-months exists, but a 4-hour window on an FOMC decision afternoon in an active Fed year is generous; market makers will adjust pegs long before retail exhausts the book.
*   **(b) Falsifiability (4/5):** Clean test: baseline established, clear +4h post-announcement gate, precise quantitative metric (|dev| >= 3.5c widening then reverting).
*   **(c) Novelty (4/5):** Distinct from H-030 (October) and H-037 (daily morning level gaps). Tests latency/execution rather than static level bias.
*   **(d) Edge / Effort (4/5):** Uses already-built PMUS and Kalshi listeners via 2h thesis cycles. Minimal dev effort.
*   **(e) Viability (3/5):** Taker fee on a 20c contract is ceil(0.07 x 1 x 0.20 x 0.80) = 2c. A 1.5-2.0c lag leaves little to no net edge if trading as a taker. Survives only if executed via passive limit orders (maker).
*   **(f) Meatiness (3/5):** At $13.29 allocation (65 contracts at 20c), a 2c capture yields ~$1.30. Catalysts are immediate (Oct 28/29, Dec 9).

#### CANDIDATE B — Senate interior legs vs recalibrated-rho copula model
*   **(a) Mechanism (3/5):** Plausible that interior legs are quoted independently, but fitting rho in [0.15, 0.25] on the same book introduces circular curve-fitting.
*   **(b) Falsifiability (4/5):** Requiring mispricing across *all* rho in [0.15, 0.25] prevents cherry-picking. Clear sign consistency requirement across 6 days.
*   **(c) Novelty (2/5):** Heavy overlap with H-026, H-035, and T-002. Merely a parameter tweak on an existing architecture.
*   **(d) Edge / Effort (3/5):** Low collection effort (pipeline exists), but high analytical effort to eliminate copula functional-form error.
*   **(e) Viability (2/5):** Interior legs near 15c/85c have wide bid-ask spreads (often 2c wide). A 2c model deviation inside a 2c spread yields 0c executable edge after fees.
*   **(f) Meatiness (3/5):** Fast resolution (Nov 3), allows multileg setups, but tiny net margins.

#### CANDIDATE C — ATP favorite legs rich vs Gamma (tennis cross-venue)
*   **(a) Mechanism (2/5):** Gamma and Kalshi have diverging retirement settlement rules. Retail favorite bias exists in sportsbooks, but cross-venue prediction market dislocation is usually rule-driven.
*   **(b) Falsifiability (4/5):** Sharp favorite vs. underdog divergence test prevents confusing venue base-rate divergence with favorite bias.
*   **(c) Novelty (3/5):** Sports cut distinct from rejected NFL (H-034), but tennis order books on Kalshi are notoriously hollow.
*   **(d) Edge / Effort (1/5):** Terrible. Daily manual pairing of fast-moving tennis matches for pennies of theoretical edge.
*   **(e) Viability (1/5):** Kalshi taker fees on 60-80c contracts are ~1.4-1.7c. A 1.5c gross gap gives a **negative net edge**. CLOB depth on Gamma is paper-thin.
*   **(f) Meatiness (2/5):** High contract cost (70c) severely restricts position sizing under the $13.29 cap (only ~18 contracts). Max profit is cents.

#### CANDIDATE D — Virginia Senate vote-count ladder vs PMUS turnout
*   **(a) Mechanism (2/5):** Format transformation is a classic place for edge, but conversion between vote count and turnout rate requires knowing the exact denominator used by the settling source. Markets rarely trade purely on latent conversions without differing denominator assumptions.
*   **(b) Falsifiability (3/5):** Day-1 definition gate protects against false positives, but "clearing denominator error" is ambiguous in practice.
*   **(c) Novelty (4/5):** Novel relational conversion methodology not represented in the ledger.
*   **(d) Edge / Effort (2/5):** High effort to pull, normalize, and match Virginia voter file data for a single state race.
*   **(e) Viability (1/5):** Turnout books on both venues have wide spreads (3-5c) and near-zero passive liquidity. Post-fee edge is nonexistent.
*   **(f) Meatiness (2/5):** Single-event resolution (Nov 3), highly constrained by lack of depth.

#### CANDIDATE E — Weather ladder as forecaster vs NWS point forecast
*   **(a) Mechanism (4/5):** Solid epistemic test. Distinguishes whether H-004's warmth premium is a structural model bias or unpriced ASOS tail risk.
*   **(b) Falsifiability (5/5):** Pure out-of-sample forecast competition against ground-truth station observations (IEM/ASOS). Cannot be curve-fit.
*   **(c) Novelty (3/5):** Closely related to H-004/H-044, but flips the perspective from relative spread arbitrage to absolute settlement skill (closes S-030).
*   **(d) Edge / Effort (4/5):** Free APIs (NWS, IEM), automated 1 pull/day, directly informs live capital allocation in H-004.
*   **(e) Viability (4/5):** High diagnostic viability. Even if not traded as an outright directional instrument, it prevents capital destruction in H-004 by proving/disproving the pricing thesis.
*   **(f) Meatiness (2/5):** Standalone dollar PnL is small (~$0.30/day), but protects the entire weather portfolio allocation (~$26).

### Final Ranking & Top Recommendations

1. **CANDIDATE E (Weather Skill vs ASOS Actuals)** — *Decisive epistemic gate that closes the settlement loop on H-004 using zero-cost public feeds.*
2. **CANDIDATE A (Decision-Day Fed December Speed Gap)** — *Actionable, time-boxed intraday catalyst testing mechanical execution latency between PMUS and Kalshi.*
3. **CANDIDATE B (Senate Copula Recalibration)** — *Mathematically sound but suffers from model misspecification risk and fee erosion on interior legs.*
4. **CANDIDATE D (VA Senate Turnout Conversion)** — *Good structural intuition ruined by denominator ambiguity and unexecutable book depth.*
5. **CANDIDATE C (ATP Tennis Favorites vs Gamma)** — *Structurally dead on arrival due to high taker fees on favorites (>60c) and incompatible retirement settlement rules.*

### The TWO Strongest
*   **CANDIDATE E:** Outstanding falsifiability. It solves the existential question of whether the lab's weather edge is real alpha or a model artifact before real capital is lost.
*   **CANDIDATE A:** The only trade-ready candidate with an immediate catalyst (Oct 28 FOMC), clear timing gates (+4h), and measurable cross-venue dislocation potential.

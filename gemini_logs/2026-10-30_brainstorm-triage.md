# Gemini brainstorm triage — 2026-10-30 (kalshi-hypothesis-daily)

## Prompt

Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only.
Rank them best-first with one-line reasons and name the TWO strongest.

Lab context: Kalshi account ~$260 (probationary cap $6.50 max loss, full-size cap ~$13). Taker fee = ceil(0.07*C*P*(1-P)). Odds API quota is 0/500 until the Nov 1 reset — no Odds API designs. WIP: trade-track TESTING is 13 vs the cap of 10; the Nov 2 cluster (10 entries) closes in 3 days. Existing ledger (do not duplicate): H-045 tests headline Oct CPI ladder mu vs Cleveland Fed headline nowcast (panel mean dev -0.0204pp, just outside the reject band); H-033 tested Dec FOMC legs vs FedWatch on October legs and went INCONCLUSIVE on a missing FedWatch leg, not a failed dev; H-028 tests House control Kalshi-vs-PMUS lag; H-050/H-051 are the quoting-direction validation tracks (PMUS maker rebate, Kalshi liquidity pools); H-039/H-042 are House-seats cross-venue tests (H-039 graduated to T-015 DRAFT, Argon EXIT — the 7-leg pair pays ~7c fees vs a 5.10c max dev); S-034 Kalshi trade tape is ACTIVE (H0+H25 Oct legs, Oct 20-28); S-020 FEC fundraising is TRIAL (first dataset + first consumption: DEM fundraising share vs P(DEM win) r=0.76, n=14, with known heuristic misses).

### Pitch 1 — December FOMC hike leg vs FedWatch (revival, trade-track)
Mechanism: Kalshi's December hike leg lags CME FedWatch after the October decision; the December back-month book gets less maker attention than the front month. FedWatch Dec 9 meeting (Oct 29 pull, raw table: P(3.75-4.00%) 20.1% / P(4.00-4.25%) 79.9%, current target 3.75-4.00%, EFFR 3.88): hike prob 79.9%. Kalshi Dec-H25 mid 71.5c (Oct 30 08:12 PT snapshot, bid 71/ask 72, spread 1.0c) — dev +8.4c, widened from +3.4c on Oct 29 (Kalshi 76.5c then). H-033 tested this mechanism on October legs and went INCONCLUSIVE because the Oct 27 FedWatch leg never arrived — not because the dev failed. Difference now: FedWatch has recovered (consecutive_failures 0, last good Oct 29) with the failure cache in place, and the test runs on December legs to the Dec 9 decision.
Counterparty: December-leg retail flow and the thin back-month maker set.
Why-it-survives: the December legs are a different book from October's; makers quote the front month tight and leave the back month to drift; FedWatch is a futures-implied consensus nobody wires into Kalshi's back month daily.
Economics: BUY YES KXFEDDECISION-26DEC-H25 at ask 72c, taker fee 2c (ceil(0.07*0.72*0.28)); executable gross edge 79.9-72 = 7.9c, net 5.9c. Probationary cap $6.50 → 8 contracts x 74c = $5.92 max loss; expected +$0.47 at the 5.9c net edge if the gap is real. Catalyst Dec 9 (test window is the dev persistence, Nov 1-20).
Trade shape: leg KXFEDDECISION-26DEC-H25, side BUY YES, spread 1.0c, fee 2c, size 8 contracts, route marketable via the CA-egress prod client (Economics category).
Hard window end: Nov 20, 2026. Verdict bar: mean dev (FedWatch hike prob minus Kalshi mid) >= 5c over >= 10 daily reads → CONFIRM; <= 2c → REJECT. Sample size: 15 daily reads. Cost: free (Kalshi + FedWatch).

### Pitch 2 — Decision-leg taker-flow imbalance predicts next-day drift (trade-track)
Mechanism: the S-034 trade tape (ACTIVE Oct 30) shows taker flow on Fed decision legs explodes into the decision — Oct 28: 878 trades, 936,648 contracts, taker YES 680 vs NO 198 (77% YES) on H25, buying the hike leg into the decision. If the daily taker YES share predicts the next morning's mid move on the same leg (flow momentum), the tape is a daily signal. Forward test on the December legs (Dec-H25/H0), which are live through Dec 9.
Counterparty: the takers themselves — flow-chasing flow that moves the mid after it prints.
Why-it-survives: nobody wires the Kalshi trade tape into a daily signal; the tape endpoint is public but the lab only started collecting it Oct 30; the signal is next-day drift, not an intraday arb.
Economics: paper-test first (free, Kalshi trades endpoint, no Odds API). If validated, trade shape: leg KXFEDDECISION-26DEC-H25 (BUY YES on positive flow signal) or Dec-H0, spread 1.0c, fee 2c at ~72c, size 8 contracts at the probationary cap ($5.92 max loss), route marketable via the CA-egress prod client. Expected dollars stated at graduation from the measured drift, not now.
Trade shape (conditional): leg Dec-H25/H0, side by signal sign, spread 1.0c, fee 2c, size 8 contracts, route marketable via prod client.
Hard window end: Nov 21, 2026. Verdict bar: correlation(daily taker YES share, next-day mid change) >= 0.4 over >= 15 days with mean |next-day move| >= 1c in the signal direction → CONFIRM; |r| < 0.2 → REJECT. Sample size: 15 daily observations.

### Pitch 3 — Quote the Kalshi Senate-control book at BBO (trade-track, quoting direction)
Mechanism: CONTROLS-2026-D carries a 1.0c spread (bid 69/ask 70 in the Oct 30 snapshot; mid 69.5) with enormous resting depth (yes-bid size 85,224 / yes-ask 16,445), while the PMUS Senate-D leg sits at 70/70 (locked, 0c spread) — an independent fair-value anchor. Rest BUY at the Kalshi bid and SELL at the ask, cancel if the PMUS mid moves >= 1c against the rest or the BBO moves through. Paper quoting Nov 1-3 (settles Nov 3).
Counterparty: control-book takers who cross the spread (retail election flow).
Why-it-survives: quoting is a service, not a mispricing claim — the edge is the spread itself, and the lab has never paper-quoted a Kalshi book; the PMUS mid is an independent fair-value anchor nobody wires into Kalshi quoting.
Economics: 1.0c spread per round trip, maker fee 0c on Kalshi (maker free on most series) → ~1c per filled round trip before adverse selection. Paper rest 10 contracts/side; at ~20 round trips over 3 days and half the fills adverse, net ~$1.00. Small dollars — the value is validating the quoting harness before the Nov 3 settlement, not the dollars. Catalyst Nov 3.
Trade shape: REST (not marketable) BUY YES CONTROLS-2026-D at bid 69c / SELL YES at ask 70c, spread 1.0c, maker fee 0c, size 10 contracts/side (paper), route quoting plan via the prod client (paper rests recorded, not live orders — live orders only if a quoting thesis arms). Fair-value source: PMUS Senate-D mid 70.0c.
Hard window end: Nov 3, 2026. Verdict bar: filled paper rests show mean mark-to-market vs PMUS mid at fill+1h >= +0.3c over >= 10 fills → CONFIRM; <= 0c → REJECT. Sample size: >= 10 fills over 3 days.

### Pitch 4 — Core CPI ladder mu vs Cleveland Fed core nowcast (trade-track, H-045 sibling)
Mechanism: same relational design as H-045 (headline Oct CPI ladder mu vs headline nowcast, panel mean dev -0.0204pp) but on the CORE ladder KXCPICORE-26OCT vs the core nowcast 0.2114%. Headline and core nowcasts differ (0.2421% vs 0.2114%); if the core ladder's mu tracks the core nowcast differently than the headline leg tracks headline, the pair of devs identifies whether the market misprices core or headline — a non-1-1 relation, not a sum. Core ladder verified quotable Oct 30 (public orderbook): T0.2 bid 44/ask 45 (spread 1c), T0.1 81/83, T0.3 8/10.
Counterparty: CPI-ladder makers who quote headline and core off the same stale nowcast vintage.
Why-it-survives: nobody cross-checks the core ladder against the core nowcast — the lab's own H-045 covers headline only; the core nowcast is a separate Cleveland Fed series.
Economics: central leg KXCPICORE-26OCT-T0.2 at 45c ask, fee 2c (ceil(0.07*0.45*0.55)); a 0.05pp mu dev moves the T0.2 leg by ~25c (normal-CDF slope at sigma ~0.08pp), so at the 0.05pp bar the 13-contract probationary position (13 x 47c = $6.11 max loss) expects ~$3.25. Catalyst: Oct CPI print Nov 10.
Trade shape: leg KXCPICORE-26OCT-T0.2, side YES if fitted mu sits below the core nowcast by >= 0.05pp (NO if above), spread 1c, fee 2c, size 13 contracts, route marketable via the CA-egress prod client (Economics category).
Hard window end: Nov 9, 2026. Verdict bar: mean |core dev| >= 0.05pp over ~10 daily reads → CONFIRM (mirrors H-045); <= 0.02pp → REJECT. Sample size: 10 daily reads. Cost: free (Kalshi + Cleveland Fed nowcast).

### Pitch 5 — FEC nominee-aware mapping + fundraising-residual screen (validation-track)
Mechanism: S-020's first dataset (TRIAL Oct 30) correlates DEM fundraising share with P(DEM win) at r=0.76 (n=14), but the top-fundraiser-per-party heuristic has two known misses: ME picked Bellows ($381k) while the actual nominee Mills was cut by the 6-candidate-per-state cap, and NC picked Tillis ($7.4M), who retired — a committee artifact, not the nominee. Fix the mapping to the actual Nov 3 ballot nominees, then screen for races where the market's P(DEM) deviates from the fundraising-implied P by >= 20pp. Feeds T-002's race inputs (senate model inputs are autonomous — no Vinny permission needed).
Counterparty: n/a (validation). Why-it-survives: n/a — this is a data-quality fix that unlocks a whole class of model inputs for the Nov 3 settlement.
Economics: no trade; the value is a cleaner T-002 input set for the Nov 3 settlement (4 days out). Cost: free (FEC API demo key).
Trade shape: n/a (validation-track, no trade).
Hard window end: Nov 3, 2026. Verdict bar: nominee mapping covers all 14 competitive races with the actual ballot nominees and the residual screen names >= 2 races with |residual| >= 20pp (or reports none honestly) → CONFIRM as a source (TRIAL to ACTIVE if consumed by a thesis evaluation); mapping still missing nominees → REJECT. Sample size: 14 races.

## Response

### Red-Team Analysis

#### Pitch 1 — December FOMC Hike Leg vs FedWatch (Revival)
* **Efficient Market / Proposer Model Error:** FedWatch derives probabilities directly from 30-day Fed Funds futures contracts, which settle against the arithmetic average of the daily effective federal funds rate (EFFR) across the entire calendar month. Kalshi's contract settles on the target range announced at the specific meeting. Translating monthly average futures to specific meeting outcomes requires unmodeled path, timing, and balance sheet assumptions. Furthermore, 79.9% vs 71.5c isn't an unexploited 8.4c arb; it represents real execution drag, meeting-date discounting, and the liquidity premium of an illiquid back-month Kalshi book where moving size quickly costs multiple cents.
* **Mechanism Plausibility:** **4/5** — The back-month retail drift is genuine; FedWatch is a liquid institutional baseline Kalshi retail often lags.
* **Falsifiability:** **5/5** — Quantitative dev threshold (>=5c vs <=2c over 10 reads) is unambiguous.
* **Novelty:** **3/5** — Revival of H-033 on December legs.
* **Edge per Effort:** **5/5** — Pipeline code exists; just updating the ticker and reading FedWatch daily.
* **Viability:** **4/5** — 5.9c net edge comfortably clears Kalshi’s 2c taker fee.
* **Meatiness:** **4/5** — 8 contracts gives +$0.47 on ~$6 risk (~8% return on capital risked).
* **Executability:** **4/5** — Liquid enough at ask 72c, 1c spread.
* **Score: 29/35**

---

#### Pitch 2 — Taker-Flow Imbalance Predicts Next-Day Drift
* **Efficient Market / Proposer Model Error:** Microstructure 101 dictates that informed or aggressive taker flow creates adverse selection for makers, but in low-information retail prediction markets, taker surges frequently represent uninformed retail chasing headline momentum. By the time daily taker share is calculated, the information is already embedded in the close; the next-day move is just as likely to mean-revert due to maker re-quoting or inventory rebalancing. A 15-day sample is also far too small to establish statistically sound momentum without heavy overfitting.
* **Mechanism Plausibility:** **2/5** — Flow-chasing retail rarely leads to predictable multi-day drift after paying 2c taker fees.
* **Falsifiability:** **4/5** — Explicit correlation and move-size cutoffs.
* **Novelty:** **4/5** — Novel use of the S-034 tape.
* **Edge per Effort:** **2/5** — High effort to parse, clean, and run paper regressions for an effect likely eaten by taker fees (2c fee vs 1c hurdle).
* **Viability:** **1/5** — 1c hurdle move fails against a 2c taker fee. Marketable takers cannot harvest 1c drift.
* **Meatiness:** **2/5** — Unclear payoff, conditional on finding edge.
* **Executability:** **2/5** — Trading next-day mid drift via marketable taker orders is an arithmetic mismatch against the fee.
* **Score: 17/35**

---

#### Pitch 3 — Quote Kalshi Senate-Control Book at BBO
* **Efficient Market / Proposer Model Error:** Resting size in CONTROLS-2026-D is massive (85k bid / 16k ask). You will sit at the back of a 16,000-contract queue. In prediction market orderbooks with price-time priority, if your order at the ask gets filled, it is almost certainly because toxic informed flow swept the book on breaking news, leaving you immediately underwater. PMUS at 70/70 locked is not an infallible real-time arb anchor—divergences persist because cross-venue capital transfer friction prevents instant convergence.
* **Mechanism Plausibility:** **2/5** — Queue priority prevents fills except during adverse selection events; PMUS anchor is sticky, not dynamic.
* **Falsifiability:** **4/5** — Mark-to-market at fill+1h vs PMUS gives a clear kill/confirm condition.
* **Novelty:** **4/5** — First Kalshi quoting harness test.
* **Edge per Effort:** **2/5** — Substantial engineering and monitoring effort for ~$1.00 paper payoff over 3 days before Nov 3 settlement.
* **Viability:** **2/5** — High risk of picking up pennies in front of the election steamroller via adverse selection.
* **Meatiness:** **1/5** — Negligible dollar edge, high operational overhead, only 3-day window.
* **Executability:** **3/5** — Paper-only quoting, but executing real maker fills at that queue depth is largely fictitious.
* **Score: 18/35**

---

#### Pitch 4 — Core CPI Ladder Mu vs Cleveland Fed Core Nowcast
* **Efficient Market / Proposer Model Error:** Nowcast models (Cleveland Fed) have historically wide root-mean-square errors (RMSE ~0.08–0.10pp) relative to CPI prints, which the options/ladder market appropriately prices in by fattening the wings and shifting the implied mode away from point estimates. A deviation between ladder mu and nowcast is typically the market pricing in alternative private nowcasts (e.g., Bloomberg consensus, Truflation, dealer desk previews) rather than an error. Furthermore, core CPI components (like OER/Owners' Equivalent Rent) are known to have structural lags that the Cleveland Fed nowcast often mis-estimates relative to specialized buyside CPI models.
* **Mechanism Plausibility:** **4/5** — Independent core nowcast vs core ladder tests genuine cross-asset relative pricing.
* **Falsifiability:** **5/5** — 0.05pp deviation bar across 10 reads directly tests the premise.
* **Novelty:** **3/5** — Sibling to H-045, but distinct underlying economic series.
* **Edge per Effort:** **4/5** — Straightforward extension of H-045 infrastructure.
* **Viability:** **4/5** — Large structural shift on central leg (25c delta) easily clears 2c taker fees if 0.05pp edge holds.
* **Meatiness:** **5/5** — Expected +$3.25 on a $6.11 risk (over 50% return on risk) with Nov 10 catalyst.
* **Executability:** **4/5** — Verified quotable, 1c spread, liquid strike.
* **Score: 29/35**

---

#### Pitch 5 — FEC Nominee-Aware Mapping + Residual Screen
* **Efficient Market / Proposer Model Error:** Fundraising totals are notoriously weak predictors of general election outcomes in competitive Senate races—fundraising is largely endogenous to perceived competitiveness (donors pile into close races) and national party polarization, rather than causal of vote share. Discrepancies between fundraising shares and market prices are not "residuals to be arbed"; they reflect incumbency advantage, candidate quality, state-level partisan lean, and polling data that prediction markets price far better than raw dollars.
* **Mechanism Plausibility:** **4/5** — Necessary data engineering clean-up; fixes concrete, identifiable bugs (Mills cut off, Tillis retirement).
* **Falsifiability:** **4/5** — Clean pass/fail criteria on mapping completion and residual reporting.
* **Novelty:** **3/5** — Patch/iteration on S-020.
* **Edge per Effort:** **3/5** — Good pipeline utility, but yields zero immediate PnL directly.
* **Viability:** **3/5** — High as a valid model input; zero as a standalone trading strategy.
* **Meatiness:** **1/5** — Non-tradable validation track.
* **Executability:** **5/5** — Purely internal data ingestion; fully executable today.
* **Score: 23/35**

---

### Ranked Hypotheses

1. **Pitch 4 — Core CPI Ladder Mu vs Cleveland Fed Core Nowcast (Score: 29/35)**
   * *Reason:* Massive executable asymmetric payout (~$3.25 on $6.11 max loss) if the 0.05pp dislocation holds, leveraging proven H-045 infrastructure.
2. **Pitch 1 — December FOMC Hike Leg vs FedWatch Revival (Score: 29/35)**
   * *Reason:* Clear retail back-month lag with a stable FedWatch benchmark and a clean, fee-clearing 5.9c net executable edge.
3. **Pitch 5 — FEC Nominee-Aware Mapping (Score: 23/35)**
   * *Reason:* Crucial bug fix for data hygiene that unblocks autonomous senate models, but carries no direct PnL.
4. **Pitch 3 — Quote Kalshi Senate-Control Book at BBO (Score: 18/35)**
   * *Reason:* Tiny paper edge (~$1) crushed by severe queue-priority and adverse-selection risk right before Nov 3 settlement.
5. **Pitch 2 — Decision-Leg Taker-Flow Drift (Score: 17/35)**
   * *Reason:* Taker fees (2c) mathematically destroy the tiny expected post-flow drift (~1c), creating negative expectancy.

---

### The Two Strongest Hypotheses
* **Pitch 4 (Core CPI Ladder Mu vs Cleveland Fed Nowcast)**
* **Pitch 1 (December FOMC Hike Leg vs FedWatch)**

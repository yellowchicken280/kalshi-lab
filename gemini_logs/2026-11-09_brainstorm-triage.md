Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only.
Rank them best-first with one-line reasons and name the TWO strongest.

CONTEXT (lab state, Nov 9 2026): Kalshi demo/paper lab. Hard rules: NO sum-of-legs or definitional-identity tests (Vinny Nov 5 — H-064/H-065/H-066 were rejected as definitional, not component-to-aggregate); the T-016 mechanism is a component outcome causally determining part of an aggregate, priced by a different flow, with joint consistency unenforced, tested in a volatility window when the component moves — not passive daily reads. No in-play hypotheses without regime-change evidence. No tail-premium/longshot-bias candidates (dead venue-wide, H-005/H-026). Early-month nowcasts are unanchored — never use a day-2-of-month nowcast as ground truth. The Oct CPI print lands TOMORROW Nov 10 08:30 ET (05:35 PT one-time read); Oct PPI Fri Nov 13; FOMC minutes Wed Nov 18. Dec hike leg (KXFEDDECISION-26DEC-H25) is at 79.5c today, up 13c from its Nov 5 baseline; FedWatch benchmark is BROKEN (CME scrape failed 3 straight days; last good Nov 6 hike 76.3%, stale). H-070/H-071 already test the CPI-print → Dec-leg response and the Jan/Mar term-structure response. H-069 (race → seats ladder) closes Nov 12/13 with the ladder tracking the race-implied joint within ~2c; the AK batch lands Tue Nov 10 and MS certifies Fri Nov 13. H-072 (BTC daily ladder vs Deribit) graduated to thesis draft T-017 on 2 above-bar days (sigma dev -35.6%, -39.5%) but day 3 tracked Deribit (+2.1%) and its Argon red-team EXITED (not armed). H-046 (weather ladder vs NWS skill) closes Nov 10/11 with the ladder BEATING NWS by ~1.1°F MAE — the warmth-bias-as-edge story inverts. H-044 (weather width vs ICON) REJECTED but H-060 CONFIRMED the reject is model-sensitive (ICON vs GFS differ up to 0.98°F).

PITCH 1 — PPI print → Dec hike leg (H-070 sibling, trade-track).
Mechanism: the Dec hike leg reprices on scheduled inflation prints; H-070 tests the CPI print (Nov 10). PPI (Nov 13) is the second, independent print before the Dec meeting — same component→aggregate link (producer-price surprise → policy leg), different data (PPI final-demand m/m vs CPI m/m), priced by the same Kalshi Fed book vs the same futures benchmark. If Kalshi under-reacts to CPI it likely under-reacts to PPI too; if it responds fully to PPI but not CPI, the lag is CPI-specific (the CPI ladder's own repricing crowds out the Fed leg). Counterparty: Kalshi Fed-leg retail flow + makers who quote the hike leg off the last print, not the live futures move. Why-it-survives: the print and the leg live on different systems; nobody wires a PPI surprise into a Kalshi hike-leg screen (the lab's own H-070 is the first CPI wiring); the lag window is minutes after 05:30 PT. Economics: H25 at 79.5c (79/80, 1c spread), taker fee 2c at 80c; probationary cap max loss $6.50 → 8 contracts at 80c; if Kalshi closes half a ≥5c futures gap (~3c), ~$0.24/trade; the value is the second print window, not the size — it doubles the H-070 family's tradeable releases. Catalyst: Oct PPI, Fri Nov 13, 08:30 ET. Trade: BUY YES KXFEDDECISION-26DEC-H25 at the ask if the ZQ/FedWatch-implied hike prob moves ≥5c on the print and Kalshi moved <50% of it within 2h (side flips to NO if the print is soft and Kalshi over-holds); route marketable via CA-egress prod client. Hard window: Nov 13–14, 2026; verdict Nov 15. Verdict bar: CONFIRM if |ΔKalshi| < 50% of |ΔFedWatch| while |ΔFedWatch| ≥5c; REJECT if |ΔKalshi| ≥ 80% of |ΔFedWatch|. Sample: 1 print (+ the Nov 10 CPI print as the family prior, 2 prints total). Free (Kalshi + ZQ/FedWatch benchmark).

PITCH 2 — Nov 10 AK batch + MS affidavit deadline → seats ladder lag (H-069 successor, trade-track).
Mechanism: the AK batch (Tue Nov 10, biggest remaining batch: almost all remaining early vote + large absentee batch) and the MS affidavit/mail deadline (Tue Nov 10 5pm) are the two count events inside H-069's window that can move the race legs ≥5c; the seats ladder reprices on the race legs with a lag (H-069's mechanism), so the ladder-vs-race-implied dev should widen in the hours after the batch lands and then close. Component (count update) → aggregate (seats ladder), different flows (race-leg traders vs ladder makers), joint consistency unenforced. Counterparty: ladder makers who quote B45/E45 off the last race-leg print, not the live count. Why-it-survives: the count and the ladder live on different systems; the batch lands at a known time but the ladder's makers don't wire the count feed; the lag window is hours, and the Nov 10 batch is the largest single remaining information event for both races (AK ~51k early+absentee + 10.5k sent-not-returned; MS 12–20k affidavit ballots, breaking ~70–80% for Colom where reported). Economics: B45 93/94 (mid 93.5, 1c spread), fee 1c at 93c; probationary cap $6.50 → 6 contracts SELL YES if the batch flips AK toward R and the race-implied P(R≤44) falls ≥5c while the ladder hasn't moved (~$0.30 on a 5c close). E45 4/5 (mid 4.5, fee 1c, deep ask) is the long leg if P(R=45) jumps: probationary cap → ~130 contracts at 5c, ~$6.50 on a 5c move. Catalyst: AK batch Tue Nov 10 + MS affidavit/mail deadline Tue Nov 10 5pm; MS certification Fri Nov 13. Trade: event-triggered — after the batch, if the race-implied joint moves ≥5c and the ladder hasn't moved within 2h, trade the ladder leg whose implied moved (B45 or E45) toward the implied; route marketable via CA-egress prod client. Hard window: Nov 10–13, 2026; verdict Nov 14. Verdict bar: CONFIRM if |ladder − race-implied| ≥5c persists across 2 reads in a vol window (same as H-069); REJECT if the ladder tracks within 2c on every post-batch read. Sample: 2 count events (Nov 10 batch/deadline, Nov 13 certification). Free (Kalshi + S-042/S-046/S-048 count feeds).

PITCH 3 — BTC daily ladder weekend-vs-weekday compression split (H-072 refinement, validation-track).
Mechanism: H-072's panel splits cleanly by close day — weekend closes (Sat Nov 7, Sun Nov 8) compressed −35.6%/−39.5% vs Deribit, while the Monday close (Nov 9) tracked at +2.1%. The weekend short-dated IV crushed to 19.43% (Nov 7) vs 34–36% on weekdays — Deribit's short-dated IV collapses into the weekend while Kalshi's ladder keeps pricing weekend vol, or vice versa. If the split holds, T-017's edge is a weekend artifact, not a general ladder mispricing. Counterparty: n/a (validation-track — adjudicates T-017, no trade). Why-it-survives: nobody splits the H-072 panel by close day; the Deribit weekend IV term structure is a known microstructure feature that a daily ladder test averages away. Economics: n/a (validation-track); its value is killing or saving T-017 (a $6.72-max-loss thesis draft, currently DRAFT on an Argon EXIT). Catalyst: weekday closes Nov 10–13 (4 reads). Hard window: Nov 10–13, 2026; verdict Nov 14 (same as H-072). Verdict bar: CONFIRM (weekend artifact) if weekday closes' mean |sigma dev| ≤10% AND weekend closes' mean |sigma dev| ≥20%; REJECT (compression is general) if weekday closes also compress ≥20% on ≥2 of 4 days. Sample: 4 weekday reads + the 2 weekend reads on file. Free (piggybacks H-072 reads + S-041 Deribit).

PITCH 4 — Retail sales Nov 17 → Dec hike leg (H-070 family, third print, trade-track).
Mechanism: same as H-070/Pitch 1 — a scheduled macro print (Oct retail sales, Tue Nov 17, 08:30 ET) feeds the Dec hike leg; the third inflation-adjacent release before the Dec meeting (CPI Nov 10, PPI Nov 13, retail sales Nov 17). Retail sales is a weaker Fed input than CPI/PPI, so the test also measures whether the leg's print-response scales with the print's Fed-relevance: a full response to retail sales says the leg reprices on any macro print (a general mechanism); no response says the response is print-specific. Counterparty: same as Pitch 1. Why-it-survives: same as Pitch 1; the novelty is the dose-response across prints (CPI > PPI > retail sales in Fed-relevance), which no screen measures. Economics: same leg/pricing as Pitch 1 (re-read Nov 17; H25 ~79.5c today, fee 2c); probationary size ~8 contracts; ~$0.24 on a 3c close. The value is the family dose-response, not the single print. Catalyst: Oct retail sales, Tue Nov 17, 08:30 ET. Trade: same trigger as Pitch 1 (BUY YES H25 at the ask if the futures-implied hike prob moves ≥5c and Kalshi moved <50% of it within 2h); route marketable. Hard window: Nov 17–18, 2026; verdict Nov 19. Verdict bar: same as H-070 (|ΔKalshi| < 50% of |ΔFedWatch| while |ΔFedWatch| ≥5c → CONFIRM; ≥80% → REJECT). Sample: 1 print (+ CPI + PPI as family priors, 3 prints total). Free.

PITCH 5 — Weather ladder width vs model-average sigma (H-044/H-060 successor, validation-track).
Mechanism: H-044 REJECTED (ladder width tracks ICON within 0.22°F) but H-060 CONFIRMED the reject is model-sensitive (ICON vs GFS differ by up to 0.98°F; the Nov 6 LAX metric hit 1.17°F). H-060's metric collapsed to |ICON−GFS| — the ladder cancelled out. This test keeps the ladder in the metric: ladder sigma vs the AVERAGE of the ICON and GFS ensemble sigmas (two independent NWP models, same stations, same Open-Meteo ensemble API via S-028). If the ladder tracks the model average, H-044's reject is model-robust; if it sits ≥1°F from the average, the width gap is real but model-dependent. Counterparty: n/a (validation-track). Why-it-survives: nobody averages two ensemble models against the ladder; the model-average is the honest benchmark when two models disagree by ~1°F, and the ladder's width is invisible to point bettors. Economics: n/a (validation-track); value is adjudicating whether H-044's reject stands (and whether any weather-width trade exists). Catalyst: daily ladders Nov 10–13. Hard window: Nov 10–13, 2026; verdict Nov 14. Verdict bar: CONFIRM (real width gap) if mean |ladder sigma − model-average sigma| ≥1.0°F; REJECT (tracks the average) if ≤0.3°F. Sample: up to 12 city-days (3 cities × 4 days). Free (Kalshi + Open-Meteo keyless, S-028).
--- RESPONSE ---
## Baseline Market-Efficiency Assumption

Markets adjust to public data at the speed of their most capitalized participant. Prediction market mispricings almost never stem from market makers failing to watch public government data releases. Instead, they reflect:

1. Stale or non-binding limits (bids/asks posted by retail that get wiped out immediately).
2. Proposer benchmark errors (e.g., pulling a broken, stale, or poorly calibrated external index like FedWatch or raw NWP output rather than live interest rate swaps or bespoke market maker priors).
3. Wide bid-ask spreads and taker fees (2c taker fee on an 80c contract requires a >2.5% pure edge just to break even, eliminating paper dislocations).
4. Asymmetric liquidity and inventory risk, not lag.

---

## Pitch Evaluations

### Pitch 1: PPI Print → Dec Hike Leg (H-070 sibling, trade-track)

#### Proposer Model Error (Red-Team First)
The CME FedWatch scraper is explicitly documented as **broken for 3 straight days** (last good read was Nov 6). Proposing a high-speed repricing test against a broken external benchmark is a critical flaw. 

Even if fixed, FedWatch is calculated from CME 30-Day Fed Funds futures (ZQ) via end-of-day or delayed tick interpolations, whereas Kalshi market makers price directly from live, tick-by-tick SOFR/Fed Funds futures interdealer books. Any perceived 2-hour "lag" is likely an illusion caused by the proposer's stale or improperly interpolated benchmark, or maker books widening to a 3–5c spread during the volatility window.

Moreover, PPI rarely delivers the macro variance needed to shift FOMC hike probabilities by $\ge 5\text{c}$ in a single print. If FedWatch doesn't move $\ge 5\text{c}$, the trade never triggers, rendering the test inert.

#### Scores (1–5)
* **(a) Mechanism Plausibility:** **2/5**. Kalshi rates makers are algorithmic; they do not manually re-key numbers off BLS press releases 2 hours late.
* **(b) Falsifiability:** **2/5**. Heavily reliant on an arbitrary $\ge 5\text{c}$ jump condition that PPI rarely hits, compounded by a currently broken CME benchmark tool.
* **(c) Novelty:** **1/5**. Clear duplicate/clone of H-070 with an inferior, lower-beta macro catalyst.
* **(d) Expected Edge per Unit Effort:** **2/5**. Low probability of triggering; high infrastructure cost to repair scraping pipelines.
* **(e) Viability:** **1/5**. At an 80c strike price, Kalshi charges a 2c taker fee. Crossing a 1c bid-ask spread costs another 1c. A 3c convergence yields zero net profit:
  $$\text{Expected Edge} = 3\text{c} - 2\text{c (fee)} - 1\text{c (half-spread)} = 0\text{c}$$
* **(f) Meatiness:** **1/5**. Max loss cap of $6.50 yields $\sim \$0.24$ theoretical upside on a single binary print.
* **(g) Executability:** **2/5**. During high-volatility prints, top-of-book depth is thin. Trying to sweep 8 contracts at the 80c ask via API after a gap move will suffer adverse selection or stale fill rejects.

---

### Pitch 2: Nov 10 AK Batch + MS Deadline → Seats Ladder Lag (H-069 successor, trade-track)

#### Proposer Model Error (Red-Team First)
The proposer assumes the seats ladder ($B45$, $E45$) should track the scalar product of individual race legs ($P(\text{AK}) \times P(\text{MS})$). This ignores correlation structures, counting dynamics, and liquidity stratification:

1. Race legs trade on high-information speculative flows.
2. The aggregate seats ladder suffers from thin order books where quotes reflect structural market-maker inventory risk, not delayed information processing.

If individual race legs move 5c, the seats ladder spread will simply widen (e.g., from 93/94 to 91/96). You cannot cross the spread profitably if the fair value shift is smaller than the cost to cross. 

Furthermore, H-069 already showed the ladder tracked the race-implied joint within $\sim 2\text{c}$, indicating the market is efficient and leaves no margin after accounting for the 1c taker fee.

#### Scores (1–5)
* **(a) Mechanism Plausibility:** **3/5**. Information flow across related markets often exhibits brief structural frictions, though it typically manifests as spread-widening rather than actionable mispricing.
* **(b) Falsifiability:** **4/5**. Concrete, time-boxed resolution windows with definitive count releases.
* **(c) Novelty:** **2/5**. Direct extension of H-069; essentially testing the tail end of an already active hypothesis.
* **(d) Expected Edge per Unit Effort:** **2/5**. H-069 baseline already disproved large dislocations (tracking within $\sim 2\text{c}$).
* **(e) Viability:** **2/5**. The edge is crushed by the taker fee (1c) and spread crossing (1c) on an underlying price dislocation that rarely exceeds 2–3c.
* **(f) Meatiness:** **3/5**. Multiple contracts ($B45$, $E45$) provide decent relative capacity, and the catalyst is immediate (Nov 10–13).
* **(g) Executability:** **3/5**. Highly sensitive to slippage. While $B45$ at 93c is executable, $E45$ at 4/5c has an asymmetric fee-to-risk ratio.

---

### Pitch 3: BTC Daily Ladder Weekend vs. Weekday Compression Split (H-072 refinement, validation-track)

#### Proposer Model Error (Red-Team First)
The proposer diagnoses a "weekend vs. weekday" structural inefficiency based on **$N=2$ weekend days and $N=1$ weekday**. 

Deribit BTC options trade 24/7/365. Implied volatility (IV) drops on weekends across traditional and crypto derivatives due to weekend theta decay and historically lower realized volatility ("weekend effect"). 

The observed Kalshi deviation on Nov 7–8 was almost certainly a strike-interpolation or smile-fitting error by the proposer. Deribit's short-dated options smile exhibits extreme kurtosis and low liquidity on weekends near the strike. 

Assuming Kalshi retail pricing is inefficient because it did not match a noisy, interpolated Deribit short-dated smile is textbook proposer model error.

#### Scores (1–5)
* **(a) Mechanism Plausibility:** **4/5**. Deribit weekend vol crush is a documented empirical phenomenon. Finding that Kalshi retail ladders fail to replicate complex short-dated crypto option term-structure crushes is plausible.
* **(b) Falsifiability:** **5/5**. Extremely clean. 4 weekday reads against 2 weekend reads with explicit quantitative thresholds ($|\sigma_{\text{dev}}| \le 10\%$ vs. $\ge 20\%$).
* **(c) Novelty:** **4/5**. Properly isolates a structural bug in T-017 / H-072 rather than duplicating a directional bet.
* **(d) Expected Edge per Unit Effort:** **4/5**. Zero trade execution risk, keyless Deribit data, immediate verdict within 4 days. Prevents capital allocation to a broken thesis.
* **(e) Viability:** **4/5**. High diagnostic utility. It adjudicates whether T-017 represents an actual statistical arbitrage or an unadjusted calendar artifact.
* **(f) Meatiness:** **3/5**. Non-traded validation track, but directly gates a thesis draft ($T\text{-}017$) with larger capital allocation.
* **(g) Executability:** **5/5**. Pure validation tracking; zero fill, taker-fee, or spread-slippage risks.

---

### Pitch 4: Retail Sales Nov 17 → Dec Hike Leg (H-070 family, third print, trade-track)

#### Proposer Model Error (Red-Team First)
Retail Sales is not an inflation metric; it is an indicator of nominal consumer demand. 

In the current regime (post-Nov 2026 inflation focus), the Fed reaction function is dominated by headline/core PCE and CPI prints. Retail Sales almost never causes an isolated $\ge 5\text{c}$ shift in short-dated Fed Funds futures pricing unless accompanied by an unexpected systemic collapse. 

Proposing an execution trigger conditioned on a $\ge 5\text{c}$ futures gap from retail sales is essentially a non-actionable setup. Kalshi makers will wide-quote or track ZQ futures instantly via automated liquidity bridges, leaving the lab holding stale limit orders or executing into adverse selection.

#### Scores (1–5)
* **(a) Mechanism Plausibility:** **2/5**. The "dose-response" framing is an interesting modeling concept, but in practice, macro market makers adjust curves algorithmically to any shift in front-month rates within seconds.
* **(b) Falsifiability:** **3/5**. High likelihood of non-trigger (futures shift $< 5\text{c}$), leading to an inconclusive test rather than an informative failure.
* **(c) Novelty:** **2/5**. Third iteration of the H-070 macro-lag concept.
* **(d) Expected Edge per Unit Effort:** **1/5**. Low expected information value; high chance the trigger condition is never met.
* **(e) Viability:** **1/5**. Consumed by 2c taker fees and spread frictions.
* **(f) Meatiness:** **1/5**. Tiny edge ($\sim \$0.24$ return on probationary capital), distant catalyst (Nov 17).
* **(g) Executability:** **2/5**. Faces identical thin-book and fee drag issues as Pitch 1.

---

### Pitch 5: Weather Ladder Width vs. Model-Average Sigma (H-044/H-060 successor, validation-track)

#### Proposer Model Error (Red-Team First)
Averaging the standard deviations of two fundamentally distinct Numerical Weather Prediction (NWP) model ensembles (ICON and GFS) does not yield an optimal ground-truth benchmark. 

NWP ensembles suffer from well-documented systemic under-dispersion (ensemble spread is smaller than true forecast error). A simple linear average:
$$\frac{\sigma_{\text{ICON}} + \sigma_{\text{GFS}}}{2}$$
is an uncalibrated heuristic, not physical ground truth. 

H-046 already proved that the Kalshi weather ladder **beats NWS forecasts by $\sim 1.1^\circ\text{F}$ MAE**. The market is actively aggregating local meteorological reality better than raw model runs. 

Believing Kalshi's pricing distribution is "dislocated" because it deviates by $\ge 1.0^\circ\text{F}$ from a simple two-model average reflects an issue with the reference benchmark, not Kalshi's market efficiency.

#### Scores (1–5)
* **(a) Mechanism Plausibility:** **3/5**. Kalshi weather market widths may reflect retail risk aversion rather than meteorological ensemble dispersion, but market makers have proven more accurate than raw forecasts.
* **(b) Falsifiability:** **4/5**. Clear mathematical threshold (mean deviation $\ge 1.0^\circ\text{F}$ vs. $\le 0.3^\circ\text{F}$).
* **(c) Novelty:** **3/5**. Directly addresses the model-sensitivity flaw surfaced in H-060 without duplicating the collapsed metric.
* **(d) Expected Edge per Unit Effort:** **3/5**. Uses an existing API (S-028), zero trading cost, and yields 12 city-day observations across 4 days.
* **(e) Viability:** **3/5**. As an empirical reality check on whether weather market-making is tradeable, it provides clear diagnostic utility.
* **(f) Meatiness:** **2/5**. Pure research validation; cannot be monetized directly without building a calibrated post-processing pipeline (e.g., EMOS).
* **(g) Executability:** **5/5**. No execution required; pure data collection and metric validation.

---

## Final Rankings and Summary

| Rank | Pitch | Mechanism (a) | Falsif. (b) | Novelty (c) | Edge/Effort (d) | Viability (e) | Meatiness (f) | Exec. (g) | **Total** |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | **Pitch 3 (BTC Weekend Vol)** | 4 | 5 | 4 | 4 | 4 | 3 | 5 | **29** |
| **2** | **Pitch 5 (Weather Width vs Ens)** | 3 | 4 | 3 | 3 | 3 | 2 | 5 | **23** |
| **3** | **Pitch 2 (AK/MS Batch Seats)** | 3 | 4 | 2 | 2 | 2 | 3 | 3 | **19** |
| **4** | **Pitch 1 (PPI Dec Hike Leg)** | 2 | 2 | 1 | 2 | 1 | 1 | 2 | **11** |
| **5** | **Pitch 4 (Retail Sales Dec Hike)** | 2 | 3 | 2 | 1 | 1 | 1 | 2 | **12** |

---

### Ranked Justifications

1. **Pitch 3 (BTC Daily Ladder Weekend Compression):** Directly isolates a potential calendar artifact in thesis draft T-017 with high falsifiability, zero financial risk, and zero fee drag.
2. **Pitch 5 (Weather Width vs. Model-Average Sigma):** Fixes H-060's metric collapse by testing whether the ladder's implied distribution deviates from a multi-model consensus, offering clean diagnostic value with 12 city-days of data.
3. **Pitch 2 (AK Batch / MS Affidavit → Seats Ladder):** The best of the trade pitches, but bounded by H-069's finding that the ladder tracks within $\sim 2\text{c}$, leaving little to no margin after crossing spreads and paying taker fees.
4. **Pitch 1 (PPI Print → Dec Hike Leg):** Flawed by relying on a broken FedWatch benchmark, a low-beta macro catalyst, and taker fee drag that wipes out any convergence edge.
5. **Pitch 4 (Retail Sales → Dec Hike Leg):** A weak macro catalyst that is unlikely to trigger the $\ge 5\text{c}$ futures gap, creating an uninformative and fee-dragged test.

---

### The TWO Strongest Pitches

* **Pitch 3 (BTC Daily Ladder Weekend Split):** **Strongest overall.** It provides a definitive falsification test for an active thesis (T-017) using an established crypto market microstructure feature (weekend vol crush). It carries zero trade execution drag and delivers an actionable verdict by Nov 14.
* **Pitch 5 (Weather Ladder Width vs. Model Average):** **Second strongest.** It resolves the methodological issues identified in H-044 and H-060. By testing Kalshi's implied distribution against a multi-model ensemble average, it provides an objective read on whether Kalshi's weather width is structurally biased.

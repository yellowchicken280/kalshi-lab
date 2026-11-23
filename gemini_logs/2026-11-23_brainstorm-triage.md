# Flash triage — 2026-11-23

## Prompt

Red-team these five candidate prediction-market hypotheses for a Kalshi demo-account lab (play money, $100 book; a trade-track entry needs net edge >= 5c at execution after taker fees + spread; probationary position cap is max(5% of venue book, $5) max loss). Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only.
Rank them best-first with one-line reasons and name the TWO strongest.

Context: top LIVE families by confirm rate — weather 40%, cross-venue 20%, btc-vol 10%, fed-term-structure, cpi-ladder, print-response. DEAD families (never pitch): sums, attention. Do-not-generalize: sums/definitional identities, attention, level gaps as a level trade, lottery tails, sportsbook-consensus level gaps, flow triggers, quoting/liquidity pools, CPI headline-core wedge, fundamentals, weather warmth bias as a trade, cross-venue gaps without a settlement screen, weather width vs model-average, cross-venue drift gaps. Recent entries to avoid duplicating: H-092 (Nov CPI center-leg fade, buy T0.1 — its thesis T-018 was red-team KILLED Nov 18: nowcasts are cumulative state, the edge was superseded), H-096 (Jan H25 gap vs ZQ), H-100 (NWS revision lag), H-105 (overnight NWS whiplash), H-106 (BTC daily-ladder basis risk), H-108 (5-day ladder control), H-109 (Dec-leg print response), H-110 (vol-beta lag). Recent triage losers (do not recycle): retail-sales→Dec leg, 5-day tail fade, Jan beta forward-only, Dec H0 directional PCE bet (EV ~+2c, below the 5c floor), Jan H25 fade on the stale-ZQ gap (gap closes by ZQ drift per H-053), BTC ATM-leg buy on the +9.3% sigma dev (~2c edge), PMUS/Kalshi T0.2 pair (~1c edge + settlement mismatch), BTC tail fade (no rich tail leg today, max tail dev -3.79c).

PITCH 1 — "PCE print moves the Nov CPI nowcast?" (validation-track; adjudicates H-092 + H-068). Mechanism: the Cleveland Fed Nov CPI nowcast (0.0653%) and the KXCPI-26NOV ladder mu (-0.15%) have both been frozen 6+ days. The Nov 25 Core PCE print is the next macro data that could move either. If the print moves the nowcast >=0.05pp and the ladder mu follows within 24h, the ladder is nowcast-responsive (H-092's fade premise — convergence — is alive). If the nowcast moves and the ladder doesn't, the ladder is nowcast-deaf and H-092's apparent 18-49c gaps are a level trade on a deaf book that never converges. Counterparty: n/a (validation). Why-it-survives: it separates two mechanisms with one print — responsiveness vs deafness — and the answer decides whether H-092's gaps are tradeable or structural. Economics: $0 direct (validation); adjudicates H-092's T0.1 gap (1.5c vs fair 19.8c) and T0.0 gap (7.0c vs fair 56.1c). Catalyst: Oct Core PCE, Nov 25, 8:30 ET. Legs (watch only): KXCPI-26NOV T0.0/T0.1. Hard window: Nov 25-26, verdict Nov 26. Verdict bar: nowcast moves >=0.05pp on the print AND ladder mu moves >=0.05pp same direction within 24h -> responsive (H-092 premise alive); nowcast moves >=0.05pp and ladder mu moves <0.02pp -> deaf (H-092's fade is a level trade; the ladder never converges). Sample: 1 print (thin — a mechanism observation, not a trade signal). Pre-arm bar: n/a (validation).

PITCH 2 — "Large-revision NWS beta" (validation-track; adjudicates H-105). Mechanism: H-100's panel beta mean is 1.08 but the Nov 23 NYC event (ΔF=+2, minimum size) printed beta +3.09 — small revisions are noise-dominated (day-to-day warming +5°F swamps a +2°F revision). Restricting events to |ΔF| >= 3°F tests whether the ladder tracks large revisions. Counterparty: n/a (validation). Why-it-survives: if large-revision beta < 0.75, the under-response is real and H-105's whiplash trade premise strengthens; if beta ~ 1, H-105's edge is a small-ΔF artifact. Economics: $0 direct; adjudicates H-105 (the lab's best live path, SPR-004 p=0.16 for a live trade by Feb 27, 2027). Catalyst: daily NWS revisions through Dec 17. Legs (watch only): KXHIGH* temp ladders. Hard window: Nov 23-Dec 17 (same as H-100), verdict Dec 17. Verdict bar: panel mean beta on |ΔF| >= 3°F events, n>=3: <0.75 -> under-response confirmed; 0.75-1.25 -> tracks; >1.25 -> over-response. Sample: the remaining H-100 events. Pre-arm bar: n/a (validation).

PITCH 3 — "Dec H0/H26 tail legs vs ZQ buckets" (trade-track contingent; M-10 mechanism slot; adjudicates H-096/H-109). Mechanism: the Dec tail legs disagree with the ZQ terminal buckets by large margins (H0 3.5c vs ZQ hold 11.4% = -7.9c; H26 3.5c vs ZQ +50bp ~0% = +3.5c) while the center leg (H25 93.5c vs 88.6% = +4.9c) disagrees the other way. The test: do the tails converge to the ZQ buckets when the fresh ZQ close lands (Nov 23 tonight), or do they stay wide (a tail-leg mispricing, not a stale-benchmark artifact)? Counterparty: traders pricing the Dec legs as a near-certainty (H25 93.5c) who treat the hold/tail outcomes as lottery tickets; the ZQ-anchored flow prices the hold at 11.4%. Why-it-survives: the tail legs are thinly traded (H0 bid 3/ask 4, H26 bid 3/ask 4) and nobody screens the tail legs against the ZQ buckets — H-083 tested the center leg only. If the gap survives the fresh benchmark, it is a separate mispricing from the center-leg gap. Economics: if the fresh ZQ confirms hold >=10%, buy H0 YES at the 4c ask: fair ~11c, gross edge ~+7c, fee 1c -> net ~+6c (above the 5c floor). Size at the probationary cap: $5 max loss -> ~125 contracts at 4c; a move to 11c = +$8.75. If the fresh ZQ closes the gap, no trade. Catalyst: fresh ZQ closes Nov 23-25 + Core PCE Nov 25. Legs: KXFEDDECISION-26DEC-H0 (bid 3/ask 4, mid 3.5c), -H26 (bid 3/ask 4, mid 3.5c), -C25/-C26 (ask 1c, no bid). Hard window: Nov 23-Nov 27, verdict Nov 27. Verdict bar: on 2 consecutive fresh-ZQ reads, if |H0 - ZQ hold| >= 5c AND |H26 - ZQ +50bp| >= 3c -> tail mispricing CONFIRMED (trade-track follow-up); if the gaps close to <=2c on the fresh benchmark -> stale-benchmark artifact (REJECTED). Sample: 3 fresh-ZQ reads (Nov 23, 24, 25 closes). Pre-arm bar: a confirmed >=5c H0 gap on the fresh ZQ with the H0 ask <=5c triggers a same-day thesis draft (buy H0 YES). Trade shape: leg KXFEDDECISION-26DEC-H0, side YES, ask 4c, spread 1c, fee 1c, size ~125 contracts (probationary cap $5), net edge ~+6c at execution, route marketable (take the 4c ask; ask size 169,909 contracts — deep).

PITCH 4 — "Jan vs Mar H25 relative value" (validation-track; adjudicates H-096). Mechanism: Jan H25 (55.0c) sits ~4c BELOW its ZQ-implied fair (~59% via E[Jan]-E[Dec]=14.8bp) while Mar H25 (49.5c) sits ~4.5c ABOVE its fair (~45% via E[Mar]-E[Jan]=11.3bp) — the two legs bracket the benchmark in opposite directions. The test: does the pair converge (Jan up, Mar down) or does the ZQ drift to meet them? Counterparty: n/a (validation). Why-it-survives: a relative-value pair (long Jan, short Mar) is benchmark-neutral — it profits from term-structure convergence regardless of the level. H-096's panel says the gap closes by ZQ drift, not market convergence; this test adjudicates that directly on the pair spread. Economics: $0 direct; at current prices the pair's gross edge is ~+8.5c for the round trip (Jan +4c, Mar +4.5c), fees ~3.4c, net ~+5.1c IF both legs converge fully to the ZQ-implied fairs — but H-096's evidence says the ZQ does the converging, so the expected value is lower; this stays validation-track until the spread widens. Catalyst: fresh ZQ closes Nov 23-25 + PCE Nov 25 + payrolls Dec 4. Legs: KXFEDDECISION-27JAN-H25 (bid 54/ask 56), KXFEDDECISION-27MAR-H25 (bid 48/ask 51). Hard window: Nov 23-Dec 4, verdict Dec 4. Verdict bar: if the Jan-Mar spread (currently +5.5c) moves toward the ZQ-implied spread (+14c) by >=5c -> convergence CONFIRMED; if the spread widens or the ZQ drifts to meet the legs -> REJECTED. Sample: daily reads Nov 23-Dec 4. Pre-arm bar: a >=8c pair edge on fresh-ZQ fairs triggers a trade-track follow-up.

PITCH 5 — "Thanksgiving thin-book widening of the BTC daily-ladder gap" (validation-track; adjudicates H-106). Mechanism: the BTC daily ladder's sigma gap vs Deribit is 46.0pp (mean 41.0pp over 3 closes) on normal days. Thanksgiving (Nov 26, markets closed) + the Nov 27-28 holiday window thins the book; if the gap widens further on thin days, part of H-106's gap is a thin-book artifact, not a real basis. Counterparty: n/a (validation). Why-it-survives: it separates the H-106 gap into a structural component (present on normal days) and a liquidity component (holiday-only) — the verdict decides whether the T-017 trade can be entered on any day or only on liquid days. Economics: $0 direct; adjudicates H-106 (T-017's basis-risk test). Catalyst: Thanksgiving Nov 26 + holiday window Nov 27-28. Legs (watch only): KXBTCD daily ladder. Hard window: Nov 23-28, verdict Nov 28. Verdict bar: if the mean gap on Nov 26-28 exceeds the Nov 23-25 mean by >=10pp -> thin-book widening CONFIRMED; if within ±10pp -> no holiday effect. Sample: 3 holiday reads vs 3 normal reads. Pre-arm bar: n/a (validation).

## Response (gemini-3.8-flash, thinking-level low)

### Efficiency & Model-Error Baseline (Argued First)

Under market efficiency, all five candidate dislocations are proposer model errors:
1. **PCE/CPI (Pitch 1):** Cleveland Fed nowcasts run on a static econometric formula, while market ladder distributions incorporate dynamic, unmodeled forward data and risk premia. Ladder deafness is not an inefficiency; the model is simply obsolete state compared to institutional Bayesian priors.
2. **NWS Beta (Pitch 2):** Treating NWS point revisions linearly across magnitudes ignores non-linear physical meteorology: large shifts frequently reflect regime changes with high uncertainty, widening tails rather than creating a directional lag in the ladder center.
3. **Dec H0/H26 Tails (Pitch 3):** Converting CME FedWatch/ZQ directly into Kalshi terminal buckets assumes zero basis risk, ignoring differing settlement mechanics, liquidity cost-of-carry, and skew/kurtosis premia pricing tail event convexity (e.g., inter-meeting emergency cuts or sudden inflation shocks). 
4. **Jan/Mar RV Pair (Pitch 4):** Jan vs. Mar Kalshi legs embed path dependency, compounding jump risk, and liquidity discounts that standard linear ZQ forward spreads omit. Kalshi is not mispricing the spread; the synthetic ZQ benchmark projection fails to incorporate term-structure basis.
5. **BTC Holiday Vol (Pitch 5):** Comparing Kalshi implied sigma to Deribit DVOL assumes continuous hedging. Over holidays, retail flow and illiquidity impose genuine jump-risk inventory holding costs on market makers, naturally driving wider Kalshi spreads; this is an equilibrium liquidity premium, not an actionable basis dislocation.

---

### Red-Team Evaluations & Scorecard (1–5)

#### PITCH 1 — PCE Print Moves the Nov CPI Nowcast? (Validation)
- **Mechanic Red-Team:** Adjudicating H-092 (which was killed on Nov 18) via a single print event ($N=1$) cannot statistically separate true deafness from model misspecification or endogenous positioning.
- **Scores:**
  - (a) Mechanism Plausibility: **2** (Single-event read on an already-killed thesis family)
  - (b) Falsifiability: **2** (No clean control for print surprises vs. baseline expectations)
  - (c) Novelty: **2** (Directly recycles H-092 / T-018 mechanics)
  - (d) Edge / Collection Effort: **2** (High monitoring overhead for zero immediate economic payout)
  - (e) Viability: **1** (Structural observation; dead family)
  - (f) Meatiness: **1** ($0 direct capacity; $N=1$)
  - (g) Executability: **2** (Validation only; watch legs are illiquid)

#### PITCH 2 — Large-Revision NWS Beta (Validation)
- **Mechanic Red-Team:** Condition-stacking on $|ΔF| \ge 3°F$ filters for high-volatility weather regimes where sample size dries up ($N \le 3$). It risks curve-fitting H-100 to save H-105 without isolating physical weather variance.
- **Scores:**
  - (a) Mechanism Plausibility: **4** (Captures genuine human under-reaction to large physical shocks)
  - (b) Falsifiability: **4** (Clean, pre-defined numerical thresholds: $<0.75$ vs $0.75\text{--}1.25$)
  - (c) Novelty: **3** (Extension of H-100/H-105 panel methodology)
  - (d) Edge / Collection Effort: **4** (Directly validates H-105, which has the lab's highest active conversion rate)
  - (e) Viability: **4** (Feeds directly into a high-win-rate family: weather 40%)
  - (f) Meatiness: **3** (Validation only now, but supports high-frequency trades)
  - (g) Executability: **4** (Liquid KXHIGH contracts with distinct daily settlements)

#### PITCH 3 — Dec H0/H26 Tail Legs vs. ZQ Buckets (Trade-Track Contingent)
- **Mechanic Red-Team:** Proposes buying H0 YES at 4c. This directly violates the hard rule: **Do-not-generalize: lottery tails / level gaps as a level trade**. The 3c/4c quote is retail noise and tail convexity, not an actionable gap to ZQ. Taking the 4c ask eats a 25% taker fee/spread penalty immediately. If ZQ hold drifts 100 bps, 4c options bleed to 0c on theta.
- **Scores:**
  - (a) Mechanism Plausibility: **1** (Violates tail/level-gap policy; mistreats tail premia as edge)
  - (b) Falsifiability: **4** (Clear binary resolution upon fresh ZQ closes)
  - (c) Novelty: **1** (Duplicative of rejected triage losers: "Dec H0 directional bet", "BTC tail fade")
  - (d) Edge / Collection Effort: **2** (Apparent +6c edge is an illusion of naive model translation)
  - (e) Viability: **1** (Unviable: retail tail bleed and adverse selection on 169k ask wall)
  - (f) Meatiness: **2** (Caps at $5 max loss; expected return is negative after drift)
  - (g) Executability: **3** (High size exists at ask, but you are buying a toxic tail leg)

#### PITCH 4 — Jan vs. Mar H25 Relative Value (Validation)
- **Mechanic Red-Team:** Pair trading across monthly contracts without dynamic delta hedging locks up margin while exposing the lab to term-structure basis risk. H-096 already established that ZQ drifts to the market, not vice versa.
- **Scores:**
  - (a) Mechanism Plausibility: **3** (Relative value avoids directional beta, but leg basis remains unaddressed)
  - (b) Falsifiability: **4** (Spread test vs. ZQ-implied progression has strict numeric cutoffs)
  - (c) Novelty: **3** (Shifts H-096 from directional outright into synthetic box spread)
  - (d) Edge / Collection Effort: **3** (Decent validation for macro book; tests cross-contract consistency)
  - (e) Viability: **2** (Fee drag of ~3.4c on an ~8.5c gross spread destroys profitability)
  - (f) Meatiness: **2** (Validation track; low capital efficiency across multi-month contracts)
  - (g) Executability: **2** (Requires simultaneously executing two wide-spread legs: 54/56 and 48/51)

#### PITCH 5 — Thanksgiving Thin-Book Widening of BTC Daily Ladder (Validation)
- **Mechanic Red-Team:** A 3-day holiday sample during a weekend regime transition is statistically underpowered ($N=3$). Widened holiday spreads are a standard market maker inventory response, not an exploitable trading edge.
- **Scores:**
  - (a) Mechanism Plausibility: **3** (Illiquidity premia during holidays are real, but well-understood)
  - (b) Falsifiability: **3** (High noise floor in crypto options can easily produce false $\pm 10\text{pp}$ readings)
  - (c) Novelty: **3** (Adds holiday seasonality dimension to H-106)
  - (d) Edge / Collection Effort: **3** (Simple tracking via Deribit/Kalshi API scripts)
  - (e) Viability: **2** (Structural observation; cannot trade holiday thinness without crossing prohibitive spreads)
  - (f) Meatiness: **2** (Validation track; limited post-holiday lifespan)
  - (g) Executability: **3** (Watch-only ladder pricing)

---

### Comparative Ranking

1. **PITCH 2 (Score: 26/35) — Large-revision NWS beta**
   *Why #1:* Backs the lab's highest-confirm family (Weather, 40%) with clean quantitative criteria to save or kill H-105.
2. **PITCH 4 (Score: 19/35) — Jan vs. Mar H25 RV**
   *Why #2:* Robust relative-value setup that strips directional macro drift, even though fee drag caps its trade readiness.
3. **PITCH 5 (Score: 19/35) — BTC Thanksgiving Thin-Book Widening**
   *Why #3:* Decent empirical inquiry for vol basis, but severely bottlenecked by a 3-day sample and unhedged jump risks.
4. **PITCH 3 (Score: 14/35) — Dec H0/H26 tail legs vs ZQ**
   *Why #4:* Disguised lottery tail trade violating mandate boundaries; naive model-to-market translation that bleeding positions will punish.
5. **PITCH 1 (Score: 12/35) — PCE print moves Nov CPI nowcast**
   *Why #5:* Unfalsifiable $N=1$ test attempting to resurrect an already-killed thesis family (H-092/T-018).

---

### The TWO Strongest Pitches

* **PITCH 2 (Large-revision NWS beta):** The only pitch operating inside a confirmed high-conviction mechanism (weather latency). It directly isolates regime-dependent beta adjustments, testing whether human forecasters lag on large revisions, and explicitly conditions the lab's most viable forward trade path (H-105).
* **PITCH 4 (Jan vs. Mar H25 RV):** The best macro pitch presented. By framing the dislocation as a relative-value calendar spread rather than an outright directional level bet, it mitigates systemic ZQ drift risk and rigorously assesses whether cross-contract Kalshi spreads reflect term-structure realities.

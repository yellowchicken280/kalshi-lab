# Flash triage — 2026-11-19 (kalshi-hypothesis-daily)

Model: gemini-3.8-flash, thinking-level low. Run: 2026-11-19T17:29:41Z

## Prompt

```
Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only.
Rank them best-first with one-line reasons and name the TWO strongest.

Context (do not re-propose these; they are live or dead already):
- LIVE families by confirm rate: weather 40% (highest), btc-vol, print-response, fed-term-structure, component-to-aggregate. DEAD families (no pitch slots): sums, attention.
- Already TESTING (do not duplicate): H-068/H-092 Nov CPI ladder mu/center (verdicts Nov 25/Dec 10); H-070/H-071/H-082 Fed print-response + term structure (verdict Nov 20 — the Nov 18 FOMC-minutes window scored: Kalshi Dec H25 -1.0c in 13 min, -2.0c by +2h; ZQ -2.0pp over the 2-day window; ratio unscored on window mismatch; Jan/Mar minutes beta unscorable, no read exists); H-083 Dec H26 vs ZQ bucket (gap 0.0c vs fresh Nov 18 ZQ, verdict Nov 20); H-087 5-day BTC sigma (dev +10.8%, verdict Nov 20); H-089 clean-day IV response (1 of 2 clean days, verdict Nov 29); H-094 ETH daily weekend split (dev +11.2%, verdict Nov 25); H-095 crash-day expansion fade (0 of 3 crash days, verdict Dec 1); H-096 Jan H25 vs ZQ gap (13.7pp fresh, verdict Dec 12); H-097 5-day IV response (Nov 18 minutes = null transition, IV -0.33pp, verdict Dec 11); H-100 NWS revision lag (0 scored revision events, verdict Dec 17). QUEUED: H-093 5-day weekend split (confirm Nov 20), H-099 ETH 5-day weekend split (confirm Nov 20), H-098 payrolls->Mar H25 (confirm Dec 1), H-081 Dec CPI ladder mu (confirm Nov 25).
- Dead (learnings.md): sums/definitional identities; level gaps as level trades (H-067 whipsaw, H-073 sign 1/4); lottery tails; cross-venue drift gaps (H-075: Kalshi vs PMUS agree to the cent); IV-crush fade (H-085 REJECTED Nov 17); weather warmth bias as a trade (H-046: ladder beats NWS vs actuals); CPI headline-core wedge; quoting/liquidity pools. Do not recycle the last 3 days' triage losers: retail-sales->Dec hike (clone of H-070/H-082), 5-day tail fade (short-gamma, risks 95c to win 3-5c), Jan beta forward-only (zombie), H26-vs-PMUS tail pair, 5-day ATM vs Deribit smile, Dec H0 vs ZQ hold (tick-floor artifact), ETH IV-spike-day sigma response, Core PCE->Dec H25 (redundant with H-070/H-082), Jan H26 tail vs ZQ bucket (dying H-083 roll-forward). T-018 Nov CPI T0.1 fade was KILLED Nov 18 on a second Carbon EXIT — do not re-propose the T0.1/T0.0 fade.
- The Kalshi demo book is ~$260. Probationary cap = max(2.5% of venue book, $2.50) max loss; full-size cap = max(5%, $5). Taker fee = ceil(0.07*C*P*(1-P)) per contract, minimum 1c.

The five pitches:

P1 (trade-track, fed-term-structure) — BUY YES Jan-27 H25 on the ZQ gap.
Mechanism: Kalshi's Jan-27 H25 leg lags the ZQ futures strip. H-096's daily panel: gap 13.7pp fresh (61.5c vs ZQ-implied Jan hike prob 75.2% from the Nov 18 close), narrowing 29.6 -> 13.7pp over 9 days (~1.8pp/day). The leg is priced by thin event flow while ZQ is the institutional benchmark; repricing propagates slowly.
Counterparty: sellers of Jan H25 YES at 62c — retail/event-flow traders pricing the Jan meeting off the Dec leg and stale FedWatch, not the ZQ strip; they persist because the Jan leg trades ~1c wide with small size and nobody wires the ZQ strip to it.
Why-it-survives: the gap has persisted 9 days and is closing gradually, not instantly — the propagation is slow, and the archive gate (pass-through 0.27 on the Nov 10 CPI print) already scored the lag as real rather than a contract artifact.
Economics: BUY YES KXFEDDECISION-27JAN-H25 at the 62c ask (bid 61/ask 62, spread 1c; NO-bid depth 1,984 contracts — deep). ZQ-implied fair 75.2c; gross edge 13.2c; taker fee ceil(0.07*100*0.62*0.38) = 2c; net ~10c after fee+spread. Probationary cap: max loss $6.50 -> 10 contracts at 62c (max loss $6.20); expected ~$1.07 if the gap closes fully. At full 5% ($13): ~21 contracts, ~$2.25. Execution: marketable buy at the 62c ask.
Catalyst: Oct Core PCE Nov 25; Dec FOMC Dec 9. Hard window: Nov 19 - Dec 9, 2026, verdict Dec 9. Verdict bar: gap <=5pp by Dec 9 (or Jan H25 >=70c) = CONFIRMED; gap >=10pp on Dec 9 = REJECTED (it is a level difference, not a lag). Sample size: daily gap reads, n>=10.

P2 (validation-track, fed-term-structure) — Back-month drift independence.
Mechanism: H-071's drift reads show Jan/Mar moving opposite Dec on quiet days (Nov 18: Dec +3.0c, Jan -0.5c, Mar -2.5c; Nov 19: Dec -1.0c, Jan +1.0c, Mar 0.0c). If the back months drift independently of Dec on non-release days, the term structure is flow noise, not a lag — which reframes M-05 (the Jan-beta test) entirely.
Counterparty: none (validation-track; determines whether H-071's beta is meaningful).
Why-it-survives: n/a — structural test, not a trade. It uses the daily H-071 panel already collected.
Economics: validation-track, no trade, free (daily panel reads already run).
Catalyst: daily quiet-day reads. Hard window: Nov 19 - Dec 3, 2026, verdict Dec 3. Verdict bar: sign agreement of Jan-vs-Dec daily moves <50% over 10 quiet days = CONFIRMED (flow noise); >=70% = REJECTED (term structure co-moves). Sample size: 10 quiet days (exclude release days: Core PCE Nov 25, payrolls Dec 4).

P3 (validation-track, btc-vol) — Fear & Greed predicts next-day Kalshi sigma dev.
Mechanism: H-074 showed the BTC daily ladder over-responds ~1.4x to IV moves because it reprices on realized vol/sentiment, not IV. The Crypto Fear & Greed Index (S-062, pulled daily) may predict the next day's sigma dev: high greed -> ladder sigma rich vs Deribit. Gives S-062 a consumer (H-089) after H-085's rejection removed its other consumer.
Counterparty: none (validation-track).
Why-it-survives: sentiment is not in the Deribit IV benchmark; if the ladder's sigma loads on retail sentiment, the dev is predictable from F&G the morning before.
Economics: validation-track, no trade, free (S-062 daily pull + H-089 panel already run).
Catalyst: daily. Hard window: Nov 19 - Dec 3, 2026, verdict Dec 3. Verdict bar: |corr(F&G, next-day sigma dev)| >= 0.5 over 10 days = CONFIRMED; <0.3 = REJECTED. Sample size: 10 days.

P4 (validation-track, btc-vol) — ETH weekend IV crush (H-086 analog for ETH).
Mechanism: H-086 tested BTC weekend IV (INCONCLUSIVE: weekend-1 crush Sat-only -16.66pp vs Mon; Nov 14-15 weekend ran the other way). ETH's Deribit IV may crush on weekends independently — an untested M-03 slot (Deribit weekend IV vs weekday, ETH version). The Kalshi ETH ladder weekend split (H-099) tests the ladder side; this tests the benchmark side.
Counterparty: none (validation-track).
Why-it-survives: a weekend IV crush is a calendar/liquidity effect in the options market, not priced into the ETH ladder's weekend split.
Economics: validation-track, no trade, free (Deribit ETH chain, S-055, already pulled daily).
Catalyst: weekends Nov 21-22 and Nov 28-29. Hard window: Nov 20 - Nov 30, 2026, verdict Nov 30. Verdict bar: Sat ETH ATM IV >=10pp below the Fri baseline on >=1 of 2 weekends = CONFIRMED (crush exists); <5pp below both weekends = REJECTED. Sample size: 2 weekends (Fri baseline + Sat + Sun + Mon each on the same expiry — the H-086 lesson: capture the Friday baseline or the test is unscorable).

P5 (validation-track, sports) — ATP Finals CLV successor to H-001.
Mechanism: H-001 closed INCONCLUSIVE Nov 4. The ATP Finals (Nov 19-22) are the last big tennis event of the season; tennis_clv.py runs daily (1 Odds API credit). Test: does the Kalshi match leg's closing line beat the Odds API consensus (CLV), or does it hold a persistent dev? Today's read: Zverev 72.5c vs consensus 70.8% (dev -1.7c), Fils 27.5c vs 29.2% (+1.7c) — 1c spreads, devs inside noise.
Counterparty: none (validation-track).
Why-it-survives: tennis is a thin Kalshi market (6 legs today); the consensus is 6 books. A persistent CLV edge would mean Kalshi's tennis flow is informed.
Economics: validation-track, no trade, 1 Odds API credit/day.
Catalyst: ATP Finals matches Nov 19-22 (Fils/Zverev tonight, Cobolli/Alcaraz + Tiafoe/Medvedev Fri, semis + final Nov 21-22). Hard window: Nov 19 - Nov 23, 2026, verdict Nov 23. Verdict bar: on >=3 of 5 matches, |dev| shrinks from open to close = CONFIRMED (book converges to consensus); |dev| stays >=2c or grows on >=3 of 5 = REJECTED (persistent dev, note as a possible edge). Sample size: <=5 matches — underpowered by design; the verdict must state that.
```

## Response

```
### Critical Market-Efficiency Red-Team Analysis

#### P1: BUY YES Jan-27 H25 on ZQ Gap
* **Efficient Market View (The Proposer's Error):** You are confusing a **structural term/convexity/timing wedge** with an unhedged directional lag. ZQ futures settle on the effective federal funds rate (EFFR) averaged over the month. Kalshi's `KXFEDDECISION-27JAN-H25` settles on a specific meeting outcome target band. Furthermore, ZQ strip calculations embed rate-cut timing weights across consecutive meetings (Dec vs. Jan conditional path probabilities) and reserve repo / year-end turn pricing distortions. A 13.7pp discrepancy is not "stale event flow"; it is model-basis mismatch and the cost of capital tied up for 2 months to win a maximum of ~$1.07 on a micro-book.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **3** (Plausible lag, but heavily conflated with settlement basis and conditional path risks).
  * (b) Falsifiability: **4** (Clean quantitative cutoff: gap $\le 5$pp vs. $\ge 10$pp by Dec 9).
  * (c) Novelty: **1** (Direct duplicate/clone of live testing hypothesis H-096, which already tests Jan H25 vs ZQ gap).
  * (d) Expected Edge / Effort: **2** (Net ~10c edge, but capital is locked through Dec 9; tiny nominal return).
  * (e) Viability: **2** (Kalshi vs. CME funding basis will eat real margin; fails if gap is purely model error).
  * (f) Meatiness: **1** (Position cap of $6.50 nets ~$1.07 max upside; extreme micro-scale).
  * (g) Executability: **4** (Marketable ask at 62c, deep NO-bid depth).

#### P2: Back-Month Drift Independence
* **Efficient Market View (The Proposer's Error):** On quiet days, front-month contracts (Dec) absorb short-dated liquidity rebalancing, whereas back-month contracts (Jan/Mar) have wider natural market-maker bid-ask bounce. Comparing 1c discrete ticks across different liquidity regimes will mechanically register pseudo-negative correlation or drift independence (bid-ask bounce noise, tick discretization) without revealing anything about macro lag propagation.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **4** (Identifies whether term structure moves are signal vs. microstructural noise).
  * (b) Falsifiability: **4** (Sign agreement $<50\%$ vs. $\ge 70\%$ across 10 clean days is unambiguous).
  * (c) Novelty: **4** (Directly evaluates and potentially invalidates the core assumption behind M-05/H-071).
  * (d) Expected Edge / Effort: **4** (Zero marginal cost; utilizes already-ingested H-071 daily panel).
  * (e) Viability: **3** (Diagnostic validation; prevents allocating capital to dead term-structure beta models).
  * (f) Meatiness: **2** (Validation track; zero immediate PnL capacity, but saves thesis budget).
  * (g) Executability: **5** (Zero trading execution required; passive panel read).

#### P3: Fear & Greed Predicts Next-Day Kalshi Sigma Dev
* **Efficient Market View (The Proposer's Error):** The Crypto Fear & Greed Index is a retail, lagging lagging-indicator mashup (composed of 30-day realized volatility, volume momentum, social media, and Google Trends). Deribit options market makers incorporate institutional order flow and forward-looking variance swaps in real time. Assuming a coarse 24-hour retail sentiment index carries 1-day predictive alpha over Kalshi's implied parameterization ($\ge 0.5$ correlation) is classic backfit data-mining on $N=10$ observations.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **1** (F&G is deeply lagging; real MM pricing does not trade off yesterday's web sentiment).
  * (b) Falsifiability: **3** ($N=10$ days is statistically worthless for confirming a genuine $\rho \ge 0.5$ correlation).
  * (c) Novelty: **3** (Repurposes orphaned S-062, but edges into attention/sentiment territory—a dead family).
  * (d) Expected Edge / Effort: **2** (High probability of finding spurious correlation on 10 observations).
  * (e) Viability: **1** (Non-tradeable; retail sentiment indicators decay instantly to zero forward alpha).
  * (f) Meatiness: **1** (Zero PnL capacity).
  * (g) Executability: **5** (Data pull only).

#### P4: ETH Weekend IV Crush (Deribit Benchmark Side)
* **Efficient Market View (The Proposer's Error):** In 24/7 crypto markets, weekend implied volatility drops reflect lower realized weekend volume (the theta burn effect during illiquid market regimes), which is already priced across term-structure decay models. H-086 failed because weekend vol dynamics are regime-dependent (e.g., weekend crypto breaks occur frequently). Measuring 2 weekends ($N=2$) is statistically ungrounded and will yield noise.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **3** (Weekend theta bleed is a standard options dynamic, but highly regime-contingent).
  * (b) Falsifiability: **2** ($N=2$ weekends is an anecdotal check, not an empirical test; prone to false inconclusive verdicts).
  * (c) Novelty: **4** (Fills the untracked M-03 benchmark baseline for ETH options).
  * (d) Expected Edge / Effort: **3** (Free; Deribit S-055 script is already active).
  * (e) Viability: **2** (Even if confirmed, extracting edge requires short-gamma positions on weekend Kalshi contracts).
  * (f) Meatiness: **2** (Validation track; structural groundwork).
  * (g) Executability: **5** (Data pull only).

#### P5: ATP Finals CLV Successor to H-001
* **Efficient Market View (The Proposer's Error):** Tennis bookmaker odds on Pinnacle/Betfair contain an embedded overround margin (juice) and track in-play court conditions/surface idiosyncrasies. Kalshi sports markets have tiny liquidity pools where spreads match the dev (1c–2c). Any deviation from the consensus line is swallowed whole by the taker fee formula ($\text{ceil}(0.07 \times 100 \times P \times (1-P)) \ge 1\text{c}-2\text{c}$) and bid-ask spread. Testing $N \le 5$ matches is statistically irrelevant.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **2** (Kalshi sports flow is retail recreational, not an informed pricing engine).
  * (b) Falsifiability: **1** ($N \le 5$ matches cannot statistically reject or confirm CLV efficiency).
  * (c) Novelty: **3** (Revives closed H-001 with active tournament catalog).
  * (d) Expected Edge / Effort: **1** (Consumes API quotas on an underpowered validation track with unexecutable margins).
  * (e) Viability: **1** (Taker fee and 1c-2c tick structure erase any theoretical sub-2c mispricing).
  * (f) Meatiness: **1** (Zero capacity; recreational volume limits size).
  * (g) Executability: **3** (Wide proportional fees relative to small edge).

---

### Ranked Hypotheses

1. **P2 (Back-Month Drift Independence)** — High diagnostic utility that immediately stress-tests M-05/H-071 assumptions on non-event days at zero capital and zero API cost.
2. **P4 (ETH Weekend IV Crush)** — Low-effort benchmark baseline test that directly pairs with live candidate H-099 to determine if ETH ladder weekend pricing is a Deribit pass-through artifact.
3. **P1 (BUY YES Jan-27 H25 on ZQ Gap)** — Clean trade execution and high depth, but degraded severely by duplicate status (H-096 is already running this thesis) and high basis risk.
4. **P3 (Fear & Greed Predicts Kalshi Sigma Dev)** — Statistically frail sentiment metric from a dead thesis family attempting to fit retail noise to derivative pricing.
5. **P5 (ATP Finals CLV Successor)** — Severely underpowered ($N \le 5$) validation test where taker fees dwarf any detectable mispricing.

---

### The TWO Strongest Pitches

* **P2 (Back-Month Drift Independence):** The best proposal because it operates as a falsification gate for the entire `fed-term-structure` family. If Jan/Mar contracts display negative or random daily drift on non-release days relative to Dec, it proves the back months are moving on independent retail microstructural flow rather than a synchronized institutional lag, saving capital from flawed forward beta trades.
* **P4 (ETH Weekend IV Crush):** The strongest available volatility check; it directly supplies the missing benchmark counterweight (M-03) for the ETH ladder weekend split (H-099) without burning additional portfolio balance or risk budget.
```

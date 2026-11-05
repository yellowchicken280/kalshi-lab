# 2026-11-05 brainstorm triage — Flash (gemini-3.8-flash, thinking low)

## Prompt

Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only.
Rank them best-first with one-line reasons and name the TWO strongest.
The five pitches follow (full text in /tmp/pitches_2026-11-05.md; P1 Dec-H25 jump gap vs FedWatch, P2 NBA dev decay into tip, P3 NFL lookahead spots, P4 Nov CPI ladder opening mu vs Nov nowcast QUEUED, P5 Best Picture vs GoldDerby).

## Response

### Efficiency-First Red Team & Pitch Triage

---

### Pitch 1: Dec-H25 Jump Gap vs Fresh FedWatch (Trade-Track)

#### Efficient-Market Red Team
Assuming the market is efficient, CME futures traders and Kalshi market makers are not blindly leaving a free 14–16¢ arb on a Tier-1 macro contract. 
1. **Implied Fed Funds Mechanics:** CME 30-day Fed Funds futures (`ZQ`) price the *average effective Fed funds rate across the entire calendar month*, not a pure binary probability. The December meeting occurs mid-month (Dec 8–9, 2026). A contract pricing the Dec average reflects both pre-meeting days at the old rate and post-meeting days at the new rate, along with year-end turn balance-sheet premia. Deriving a clean binary strike from FedWatch without adjusting for meeting-timing weighting creates a massive synthetic model error.
2. **Contract Payoff Definition:** Kalshi contract terms often define "hike" by measuring against a specific target range ceiling or the prior rate. If the market prices an asymmetric distribution (e.g., probability of a 50 bps hike or an inter-meeting move), the expected value deviates mechanically from a simple binary strike. Kalshi pricing is capturing event risk that the linear ZQ-to-FedWatch heuristic misinterprets.

#### Scorecard (1–5)
* **(a) Mechanism Plausibility: 3/5** — Real flow exists, but institutional makers arbitrage Fed rates quickly; a 16¢ level gap is far more likely a mapping/convention error between FedWatch calculations and Kalshi contract specs.
* **(b) Falsifiability: 5/5** — Explicit confirmation/rejection criteria over a tight multi-day read window.
* **(c) Novelty: 4/5** — Fresh benchmark prevents the H-053 stale-data failure, targeting a discrete jump.
* **(d) Expected Edge / Effort: 4/5** — High; pure automated scrape and delta tracking on a high-liquidity series.
* **(e) Viability: 3/5** — Marginal after fees if the apparent edge is merely an artifact of calendar-weighting in the FedWatch model. If real, it faces sharp institutional competition.
* **(f) Meatiness: 4/5** — Deepest liquidity on Kalshi ($50k bid). At a standard 5% portfolio allocation, this leg can easily clear institutional sizing with catalysts (CPI, minutes, FOMC) right around the corner.
* **(g) Executability: 5/5** — 1¢ wide book, 50k bid depth, standard CA egress routing.

---

### Pitch 2: NBA Dev Decay into Tip (Trade-Track)

#### Efficient-Market Red Team
The market is not "lagging" consensus; it is discounting toxicity. Sportsbooks take high-vig, non-marketable action with low limits and shave odds to balance liabilities, not to reflect fair-value probabilities. Furthermore, morning moneyline quotes reflect low overnight liquidity and hold higher spreads to protect against private injury and resting news (e.g., morning shootaround reports). 
The proposer sees "decay toward tip" and presumes stale retail flow, but closing line value (CLV) moves as sharp injury information enters the market. If you fade morning Kalshi quotes indiscriminately, you are essentially providing free liquidity to informed bettors trading on early team news, taking the toxic side right before adverse breaks.

#### Scorecard (1–5)
* **(a) Mechanism Plausibility: 2/5** — Mistaking maker risk-aversion and injury uncertainty for stale retail quotes.
* **(b) Falsifiability: 4/5** — Quantifiable decay threshold, but sample risk is very high (only 1 qualifying leg found across two prior days).
* **(c) Novelty: 3/5** — Standard stale-quote sports convergence play.
* **(d) Expected Edge / Effort: 1/5** — Terribly poor. Expected decay of 2¢ vs round-trip fees and friction of ~2.7¢ means negative expected edge after costs.
* **(e) Viability: 1/5** — Negative edge net of fees. A structural fee-trap for retail-sized books.
* **(f) Meatiness: 1/5** — Negligible dollar capture at 5% portfolio size; book is too thin, limits are small, and expected net profit is pennies.
* **(g) Executability: 3/5** — High taker fees relative to the spread destroy execution; requires active leg-fading minutes before tip.

---

### Pitch 3: NFL Lookahead Spots (Trade-Track)

#### Efficient-Market Red Team
The lookahead spot is an antiquated 1990s sports-betting narrative that has been thoroughly modeled and priced out of liquid markets for decades. Syndicates, originators, and modern power-rating algorithms (e.g., Massey-Peabody, PFF) already price situational schedule spots directly into the market consensus mid-week.
If Kalshi's retail book prices an NFL favorite 2¢ higher than consensus, it is not because of a "lookahead spot"; it is standard retail favorite-bias (public money blindly riding marquee names). The bookmaker-side "lookahead discount" does not exist as an uncaptured anomaly on commercial sportsbooks—the proposer is confusing simple retail favorite-longshot bias with a schedule-fatigue narrative.

#### Scorecard (1–5)
* **(a) Mechanism Plausibility: 2/5** — The lookahead effect is largely mythical in modern NFL markets; any observed dev is plain favorite-bias.
* **(b) Falsifiability: 2/5** — Extremely prone to retrospective cherry-picking. Defining what constitutes a "distracting" lookahead game is subjective unless governed by rigid, pre-registered criteria.
* **(c) Novelty: 2/5** — Standard public-bias/sports-fading thesis.
* **(d) Expected Edge / Effort: 2/5** — Net 0–1¢ margin squeezed between 1¢ spreads and 1.7¢ taker fees across tiny samples (max 1–2 games a week).
* **(e) Viability: 2/5** — Overcome by execution drag and non-persistent schedule occurrences.
* **(f) Meatiness: 2/5** — Low sample size (only 4–5 viable spots across a whole month of football), tiny portfolio impact.
* **(g) Executability: 4/5** — Liquid Sunday books allow clean fills, though taker fees consume the thin nominal edge.

---

### Pitch 4: November CPI Ladder Opening Mu vs November Nowcast (Queued Nov 10–24)

#### Efficient-Market Red Team
The hypothesis assumes makers are naive enough to price a November distribution off an October Cleveland Fed nowcast simply because they "anchor" to the previous month's frozen levels. 
In reality, the Cleveland Fed nowcast is heavily dependent on incomplete early-month oil, gas, and commodity inputs, frequently showing wild volatility at the beginning of a month (evidenced by the proposer's note: 0.54% down to 0.18% in three days). Professional market makers do not hard-wire the Cleveland Fed nowcast; they use multi-model inflation ensembles (TIPS breakevens, swap markets, proprietary high-frequency tracking). If the ladder opens away from the Cleveland Fed nowcast, the nowcast is wrong, not the market. You are trading into superior institutional forecasts under the assumption that they are blind.

#### Scorecard (1–5)
* **(a) Mechanism Plausibility: 4/5** — Kalshi market makers have repeatedly shown manual initialization quirks and delayed model updates when new ladder maturities list.
* **(b) Falsifiability: 4/5** — Direct parametric test: evaluate opening $\mu$ against prevailing nowcast within a rigid 3-day post-listing window.
* **(c) Novelty: 5/5** — Exploits specific structural ladder-opening mechanics; cleanly differentiates between legacy vintage anchoring and live runs.
* **(d) Expected Edge / Effort: 4/5** — High operational leverage: single execution window right after market listing; multi-tick gap potential across the ladder.
* **(e) Viability: 4/5** — Highly repeatable edge if market makers continue to use manual/static pricing templates on launch days.
* **(f) Meatiness: 3/5** — Moderate. The market opens thin and fees bite, but trading multi-leg spreads/wings scales capacity nicely at a 5% allocation. Catalyst is crisp (Nov 10 ladder debut).
* **(g) Executability: 3/5** — Markets are not yet listed. Requires immediate execution on listing print before competitive arbitrageurs step in.

---

### Pitch 5: Best Picture Favorites vs GoldDerby Expert Consensus (Trade-Track)

#### Efficient-Market Red Team
GoldDerby's published "expert odds" are heavily lagging, unstandardized, and non-tradable editorial rankings. Pundits rarely update their ballots on a real-time basis, meaning aggregate percentages often reflect stale projections from two weeks prior.
Furthermore, awards distribution is non-linear and suffers from extreme favorite-longshot bias, strategic voting (ranked-choice ballots for Best Picture), and opaque studio campaign spends. Kalshi books in entertainment are desolate ghost towns for a reason: the wide bid/ask spreads reflect adverse selection against studio insiders and Oscar voting-body leaks. Selling into a thin book based on an editorial blog consensus exposes you to catastrophic private information risk.

#### Scorecard (1–5)
* **(a) Mechanism Plausibility: 3/5** — Retail awards markets are genuinely unsophisticated, but GoldDerby odds are a sloppy, lagging proxy of fair value.
* **(b) Falsifiability: 4/5** — Objective divergence metrics can be measured over daily sweeps.
* **(c) Novelty: 4/5** — Reconfigures deprecated S-031 by pairing it with an explicit programmatic consumer.
* **(d) Expected Edge / Effort: 2/5** — Low. Manual monitoring of illiquid, wide-spread legs yields tiny absolute dollar returns for significant research effort.
* **(e) Viability: 2/5** — Illiquidity trap. Taker fees and multi-cent spreads eat the ~2¢ theoretical margin. You cannot exit positions cleanly before the Globes/Oscars.
* **(f) Meatiness: 1/5** — Horrible capacity. 12 of 14 legs have zero bids. Sizing a 5% portfolio position into this market would move the line 20¢ against yourself.
* **(g) Executability: 1/5** — Completely non-executable at scale. Zero two-sided liquidity on most legs; trades are structural observations only.

---

### Hypothesis Ranking

1. **P4 — November CPI Ladder Opening Mu vs November Nowcast**  
   *Reason:* Clean structural listing inefficiency where market makers repeatedly show anchoring friction; strong risk/reward once listed.
2. **P1 — Dec-H25 Jump Gap vs Fresh FedWatch**  
   *Reason:* Unrivaled liquidity ($50k bid depth) and immediate executability, provided the spread isn't merely an unadjusted FedWatch calendar-weight artifact.
3. **P3 — NFL Lookahead Spots**  
   *Reason:* Executable on deep Sunday books, but the edge is marginal after fees and the narrative leans on an outdated handicapping trope.
4. **P2 — NBA Dev Decay into Tip**  
   *Reason:* Structural fee-trap where the round-trip transaction costs (~2.7¢) completely swallow the expected price decay (~2.0¢).
5. **P5 — Best Picture vs GoldDerby Consensus**  
   *Reason:* Structurally dead market with ghost books, non-existent bids, and zero capacity to deploy capital.

---

### The Two Strongest Hypotheses

* **P4 (November CPI Ladder Opening Mu):** The most viable edge mechanism. Market makers frequently use simplified, static distribution templates when spinning up new contract ladders post-print, creating exploitable misalignments against dynamic inflation models.
* **P1 (Dec-H25 Jump Gap):** The only pitch with deep, institutional-grade capacity and instant liquidity. If rigorous checks confirm the gap is a retail flow overshoot rather than a rate-averaging modeling discrepancy, it offers an immediate, low-friction trade.
## Outcome

Flash ranking: 1. P4 (Nov CPI ladder opening mu), 2. P1 (Dec-H25 jump gap), 3. P3 (NFL lookahead), 4. P2 (NBA dev decay — fee trap), 5. P5 (Best Picture — dead market).
Winners entered in the ledger: P1 → H-067 (TESTING, first read Nov 5), P4 → H-068 (QUEUED Nov 10–24, owner kalshi-hypothesis-daily, confirm by Nov 9).
Losers: P3 (marginal after fees, lookahead narrative priced out), P2 (expected decay ~2c < round-trip ~2.7c), P5 (ghost books, zero capacity).
Flash red-team flag carried into H-067: ZQ calendar-weighting / contract-definition mapping error as the alternative explanation for the 16.2c gap. Response recorded in the H-067 entry: the fallback uses cme_fedwatch.calc.calculate — CME's own meeting-weighted math, validated 2026-11-01 to reproduce the Oct 29 FedWatch row exactly — so the naive-averaging objection does not apply to this benchmark; the residual alternative is a Kalshi contract-definition difference, which the test's persistence bar adjudicates.

# Flash triage — 2026-10-18 brainstorm candidates

## Prompt

Red-team these candidate prediction-market hypotheses for a Kalshi prediction-market research lab (demo/paper only, never real money). For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (existing entries: tennis underdog late-shortening, NFL in-play divergence, LFF festival-to-release awards drift, daily weather-ladder warmth bias, Sept CPI tail premium, NFL divisional underdog premium, primetime attention, CPI-week spreads, FOMC minutes lag, BTC round-thousand kink, BTC ATM vol premium, YoY CPI staleness, expiring-CPI spreads, WS dead-leg staleness, pennant-winner momentum vs books, WS futures adding-up, NBA futures adding-up, Fed-blackout spreads, WS-game favorite premium vs books, Fed-blackout dovish drift, WS Game 1 rest-vs-rust — no dupes of these); (d) expected edge per unit of collection effort. Rank them best-first with one-line reasons and name the TWO strongest.

CANDIDATE 1 — NBA champion cross-venue opening-night premium: Kalshi KXNBA-27 featured-team legs trade ≥2c rich vs Polymarket US NBA champion mids on Oct 20–22, while non-featured legs stay ≤0.5c apart. Mechanism: opening-night narrative money (ring night, tripleheader) hits Kalshi's retail futures book; PMUS flagship books are deeper and hold the line. Test: dev = Kalshi mid − PMUS mid per leg, ~10 featured-team leg-days; falsified if featured-leg mean dev ≤ +0.5c. Free (keyless PMUS gateway + Kalshi).

CANDIDATE 2 — World Series Game 1 winner's series price overshoots: the morning after WS Game 1 (Oct 24), the winner's KXMLB-26 series YES leg trades ≥2c rich vs devigged book WS outrights, decaying by Game 3. Mechanism: recency/momentum money overpays the Game 1 winner on Kalshi's thin futures book while books reprice the series off pitching matchups. Falsified if day-after dev ≤ 0. ~1 Odds API credit.

CANDIDATE 3 — Fed decision-week convergence: |Kalshi H25 mid − FedWatch Oct-28 hike prob| is < 1.5c by the Oct 27 close regardless of direction. Mechanism: retail-vs-rates-market arbitrage tightens as the decision nears and blackout information drought ends. Falsified if |dev| ≥ 3c on Oct 27. Free (Kalshi + existing FedWatch series). Note: sibling entry tests directional dovish drift during the blackout; this one tests convergence only.

CANDIDATE 4 — Senate tail-lottery premium vs the copula model: Kalshi's RSENATESEATS-27 extreme-tail legs (B45 = R≤44 seats, A57 = R≥58) trade ≥3c rich vs the Gaussian-copula model's true sim-tail probabilities, daily Oct 19–Nov 2. Mechanism: retail overpays lottery tail legs; makers shade tails to harvest. Falsified if mean(Kalshi − model) ≤ 0 on both tails. Free (Kalshi + existing senate_model.py).

CANDIDATE 5 — Primetime favorite game-day premium: favorite legs (consensus ≥ 0.5) on SNF DAL@GB (Oct 18) and MNF WAS@SF (Oct 19) sit ≥1.5c above devigged book consensus at ~2h pre-kickoff vs ≤0.5c on Sunday-slate favorites the same day. Mechanism: standalone-window recreational money piles onto the favorite in Kalshi's retail game book; books hold the line. Falsified if primetime favorite dev ≤ slate favorite dev. Free — piggybacks the running 2h CLV snapshots. Note: a sibling entry testing primetime-vs-slate attention on ALL legs was REJECTED (0.05c gap); this one is favorite-leg-specific.

## Response (gemini-3.8-flash, thinking low)
Here is the red-team evaluation across the four dimensions (1–5 scale, 5 being best/highest).

---

### Candidate Analysis

#### CANDIDATE 1: NBA Champion Cross-Venue Opening-Night Premium
* **(a) Mechanism Plausibility: 3/5** — Retail attention spike is plausible, but opening-night retail typically hits game-level point-spreads/totals, not illiquid long-dated outright futures. Makers on Kalshi will widen quotes rather than absorb retail flow unhedged, making this appear in bid-ask spreads rather than a cleanly shifted mid.
* **(b) Falsifiability: 4/5** — Direct cross-venue spread test: `Kalshi mid − PMUS mid`. Sharp, measurable criteria with clear cutoffs (falsified if mean dev $\le +0.5¢$).
* **(c) Novelty: 4/5** — Cross-venue cross-jurisdiction divergence (Kalshi vs Polymarket) is novel relative to ledger entries (which lean Kalshi vs Odds API or Kalshi internal term structures). Distinct from internal NBA futures adding-up.
* **(d) Edge / Effort: 4/5** — Minimal collection lift via keyless gateways; 10 leg-days over a strict 3-day window provides a quick zero-dollar kill.

#### CANDIDATE 2: World Series Game 1 Winner's Series Price Overshoots
* **(b) Mechanism Plausibility: 4/5** — Classic behavioral recency bias (post-G1 overreaction) colliding with illiquid futures books while sportsbooks price dynamic pitcher-advantage trees for G2–G4. 
* **(b) Falsifiability: 2/5** — **Fatal $N=1$ problem.** The sample size is a single match outcome across two days. If Kalshi doesn't reprice due to simple book-maker inertia/staleness (a common failure mode), you cannot disentangle structural overshoot from standard wide maker spreads on single-event noise.
* **(c) Novelty: 2/5** — Low. Ledger is already heavily saturated with World Series micro-effects (*WS dead-leg staleness, pennant-winner momentum, WS-game favorite premium, Game 1 rest-vs-rust*).
* **(d) Edge / Effort: 2/5** — Cheap collection (~1 API credit), but expected learning edge is near zero due to lack of statistical power ($N=1$).

#### CANDIDATE 3: Fed Decision-Week Convergence
* **(a) Mechanism Plausibility: 3/5** — Spread convergence into expiration is largely an accounting identity for low-variance outcomes, but CME FedWatch futures incorporate sovereign yield models while Kalshi H25 pricing can remain pinned to 1¢/99¢ tick structures.
* **(b) Falsifiability: 2/5** — As formulated, it tests an *absence* of divergence rather than a harvestable trading edge ("is $< 1.5¢$ by Oct 27"). A test that merely checks if an expiring market converges to a consensus benchmark proves venue efficiency, not mispricing.
* **(c) Novelty: 1/5** — Redundant. Ledger already holds *FOMC minutes lag*, *Fed-blackout spreads*, and *Fed-blackout dovish drift*. Slicing "directional dovish drift" away from "decision-week convergence" on the exact same instrument is ledger bloat.
* **(d) Edge / Effort: 2/5** — Free data, but edge is zero since you are merely validating whether price converges to intrinsic near-certainty.

#### CANDIDATE 4: Senate Tail-Lottery Premium vs. Copula Model
* **(a) Mechanism Plausibility: 5/5** — Bulletproof behavioral mechanism: longshot bias / lottery demand by retail on deep multi-outcome tails, compounded by automated market makers adding static half-spread buffers that elevate sub-1¢ true probability events to 2¢–4¢ asks.
* **(b) Falsifiability: 4/5** — Highly falsifiable over a 14-day daily panel across two extreme legs ($B45, A57$). Clean kill switch: if `mean(Kalshi − model) ≤ 0`, it’s dead.
* **(c) Novelty: 4/5** — Distinct from ledger. Ledger contains *CPI tail premium*, but no political multi-seat density or copula model benchmark tests.
* **(d) Edge / Effort: 5/5** — Zero marginal cost (piggybacks `senate_model.py` and public Kalshi order book), clean high-frequency panel, and immediately actionable for maker tail-harvesting strategies.

#### CANDIDATE 5: Primetime Favorite Game-Day Premium
* **(a) Mechanism Plausibility: 3/5** — Retail bias toward favorites in standalone windows is well documented in traditional sportsbooks, but makers on Kalshi are often net short retail order flow and anchor pricing to external book consensus feeds (Pinnacle/Circa) via automated liquidity bots.
* **(b) Falsifiability: 3/5** — Clean differential metric (`primetime favorite dev − slate favorite dev`), but fragile sample size: exactly two primetime games (DAL@GB, WAS@SF) with high vulnerability to single-event injury or lineup-shift artifacts.
* **(c) Novelty: 3/5** — Mediocre. The ledger already explicitly rejected primetime attention; narrowing the scope to the favorite leg is dangerously close to a post-hoc p-hacking iteration of the rejected sibling entry.
* **(d) Edge / Effort: 3/5** — Cheap/free running pipeline, but low statistical utility across just two games.

---

### Score Summary & Ranking

| Rank | Candidate | (a) Plausibility | (b) Falsifiability | (c) Novelty | (d) Edge/Effort | Total | One-Line Reason |
|:---:|:---|:---:|:---:|:---:|:---:|:---:|:---|
| **1** | **CANDIDATE 4** (Senate Tail Copula) | 5 | 4 | 4 | 5 | **18** | Mechanistically robust lottery bias on multi-outcome tails using an existing copula pipeline with daily sample density. |
| **2** | **CANDIDATE 1** (NBA Opening Night) | 3 | 4 | 4 | 4 | **15** | Best remaining test: clean cross-venue design (Kalshi vs PMUS) with high novelty against an over-indexed ledger. |
| **3** | **CANDIDATE 5** (Primetime Favorites) | 3 | 3 | 3 | 3 | **12** | Logically reasonable but borders on p-hacking an already-rejected sibling test on an $N=2$ game sample. |
| **4** | **CANDIDATE 2** (WS Game 1 Overshoot) | 4 | 2 | 2 | 2 | **10** | Strong theoretical behavioral mechanism completely ruined by an unworkable $N=1$ event sample on an exhausted ledger topic. |
| **5** | **CANDIDATE 3** (Fed Convergence) | 3 | 2 | 1 | 2 | **8** | Severe ledger duplication that tests terminal market efficiency rather than an exploitable pricing edge. |

---

### The Two Strongest Candidates
1. **CANDIDATE 4 (Senate Tail-Lottery Premium vs Copula Model)** — Best in class. Combines an established structural bias (tail longshot pricing / minimum tick floored spreads) with a high-powered panel test using existing tooling.
2. **CANDIDATE 1 (NBA Opening-Night Cross-Venue Premium)** — Strongest of the remaining pack because it introduces cross-venue relative-value arbitrage (Kalshi vs. PMUS) rather than re-treading MLB/Fed ledger themes, with a clean 3-day kill condition.

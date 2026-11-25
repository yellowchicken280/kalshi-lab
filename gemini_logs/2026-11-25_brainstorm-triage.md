# Flash triage — 2026-11-25 hypothesis job

Model: gemini-3.8-flash, thinking-level low. Call exit 0, ~29s.

## Prompt

# Flash triage prompt — 2026-11-25 hypothesis job (run 08:46 PT)

Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only.

Rank them best-first with one-line reasons and name the TWO strongest.

Context: Kalshi prediction-market lab. Live families by confirm rate: weather 40%, cross-venue 20%, btc-vol 7%, fed-term-structure 0%, cpi-ladder 0%, print-response 0%. Dead (do not revive without new evidence): sums/adding-up, definitional identities, attention, level gaps as a level trade, lottery tails/longshot bias, sportsbook-consensus level gaps, flow triggers, quoting/liquidity pools, CPI headline-core wedge, fundamentals (fundraising), weather warmth bias, cross-venue gaps without a settlement screen, weather ladder width vs model-average, cross-venue drift gaps. Live tests that already cover nearby ground (do not duplicate): H-089 clean-day BTC IV-response (1 clean day in 12), H-092 Nov CPI center-leg fade (T0.1 1.5c vs fair 6.6c, T0.0 7.5c vs fair 30.5c), H-096 Jan print-response (Jan over-moved −3.0c vs Dec −1.0c on today's Core PCE print), H-114 Dec→Jan/Mar transmission lag, H-117 ASOS-vs-NWS residual lead (day-1: 2 cold triggers, brackets unquotable), H-105 NWS whiplash (1 qualifying day in 20), H-112 Jan vs Mar relative value (spread 0.0c vs ZQ-implied 6.1c). Taker fee = ceil(0.07*C*P*(1-P)) per contract; probationary cap = max loss max(2.5% of venue book, $2.50).

## P1 — Clean-weekend daily BTC compression successor (H-078 refinement, T-017 construction) — trade-track, QUEUED to Nov 28
Mechanism (M-03): the daily BTC ladder compresses on weekend closes (H-072: −35.6%/−39.5% sigma dev; H-078: weekend 37.6% vs weekday 10.42%) but H-078 closed INCONCLUSIVE because a Friday crash-day expansion broke the weekday band. Refinement: score ONLY clean weekends (exclude crash days — index move <2.5% gate, the H-089 construction), Nov 28–29 weekend closes. Counterparty: weekend makers quoting a thin weekend book off stale Friday IV. Why-it-survives: the weekend book is set before the weekend and makers don't reprice intraday on Sat/Sun; Deribit reprices continuously, so the gap is a calendar microstructure, not a view. Economics: if the Sat/Sun close compresses ≥20%, the T-017 construction (BUY NO on the upper near-strike leg, ~13c per the Nov 8 trade; leg fair ~20c+ on the Deribit-implied distribution) nets ~+5c after ~1c taker fee + 1c spread; at the probationary cap (~19 contracts, ~$2.47 max loss) ≈ +$0.95 expected per weekend. Catalyst: Nov 28–29 weekend closes. Hard window Nov 28–29, verdict Nov 30. Sample: 2 closes. Verdict bar: CONFIRM if both closes compress ≥20% with a tail leg ≥5c rich; REJECT if both track within ±10%. Pre-arm bar: Sat close compresses ≥20% → draft the thesis same day (carrying H-106's basis-risk note: the thesis must validate the horizon assumption in writing, since H-106 CONFIRMED today that the benchmark choice dominates the measurement). Trade shape: leg KXBTCD-26NOV2817/26NOV2917 upper near-strike NO leg (ticker at the Sat read; Nov 8 precedent T75249.99 NO @ 13c, 1c spread); side BUY NO; spread ~1c; fee ~1c at 13c; size ~19 contracts; net edge ~+5c; route marketable via CA egress. QUEUED (window opens Nov 28; confirmation deadline Nov 28; owner hypothesis job).

## P2 — Modal-bracket fade on H-117 cold-trigger days — trade-track, QUEUED behind a 09:00 PT read build
Mechanism: the temp ladder doesn't reprice to the live ASOS residual within the hour. On H-117 cold-trigger days (ASOS residual ≤ −2°F vs the NWS hourly grid), the modal bracket stays quoted at its forecast-anchored level while the "below" brackets don't even list (H-117 day-1, Nov 25: NYC B45.5/B46.5 no book, MIA B74.5 no book; MIA modal B75.5 mid 48.0 while the residual says −4.4°F cold). Counterparty: temp-ladder makers quoting off the NWS forecast grid, not the live ASOS obs. Why-it-survives: the ASOS METAR and the NWS hourly grid are different feeds; the ladder's makers key off the forecast, and the residual is only visible by comparing the two — H-117's own day-1 finding is that the triggered brackets don't quote at all, so the mispricing sits in the modal. Economics: MIA modal B75.5 mid 48.0 (bid 45/ask 51, 6c spread); the −4.4°F residual implies the modal's true prob is ~30–35%; fading the modal means BUY NO at 55c (NO ask = 100 − YES bid 45c) when the true P(below 75.5°F) is ~65–70% → gross edge ~10–15c, net ~+2–7c after ~2c taker fee + 6c spread; at the probationary cap (~4 contracts, ~$2.20 max loss) ≈ +$0.08–0.28 per trigger day, with ~2 trigger days in the window so far. Catalyst: recurring H-117 cold-trigger days (2 on day-1). Hard window Nov 25–Dec 16 (H-117's window), verdict Dec 16. Sample: ≥3 trigger days. Verdict bar: CONFIRM if the modal NO leg's markout at T+3h is ≥+5c on ≥2 of 3 trigger days; REJECT if ≤0c mean. Pre-arm bar: H-117's f_priced <0.75 AND ≥2 trigger days with the modal NO ask ≤60c while the residual implies ≥65% → draft thesis same day. Trade shape: BUY NO on the modal bracket (ticker = the day's modal, e.g. KXHIGHMIA-26NOV25-B75.5); side BUY NO; live NO ask 55c; spread 6c; fee ~2c; size ~4 contracts; net edge ~+2–7c; route marketable via CA egress. Infrastructure: QUEUED behind a 09:00 PT read build — the 16:51Z METARs exist only after 08:51 PT and the morning job lands before them; the trade needs a T+10m capture (09:00 PT read, owner hypothesis job, build by Nov 27).

## P3 — NFL Thanksgiving in-game injury → Kalshi moneyline repricing lag — trade-track, QUEUED behind a live-game monitor
Mechanism: the sportsbook consensus reprices instantly on an in-game QB injury; Kalshi's NFL moneyline book follows the consensus with a lag (its makers key off the consensus feed). The learnings prescribe this exact trigger: H-056 REJECTED the pre-game headline version (injury gap 0.40c — headlines are already in the consensus) and states the test needs a stronger trigger (in-game injury, QB out mid-game). Counterparty: consensus-following makers on the Kalshi NFL book + flow bettors who move the consensus first. Why-it-survives: the injury news hits the consensus (Odds API) first; Kalshi's book is a derived market whose makers reprice off the consensus with a delay measured in minutes — the lag is a feed-ordering artifact, not a view. Economics: an in-game QB injury moves a moneyline 10–30c; a 2–5 min lag capturing 3–5c of the move, net of ~1.7c taker fee + ~1c spread ≈ +0.3–2.3c; at 5 contracts ≈ +$0.02–0.12 per event. Honest: thin — the edge exists only if the lag is ≥3c, and the trigger fires maybe 1 in 5 games. Catalyst: Thanksgiving games Nov 26–27 (GB@LAR, CHI@DET, PHI@DAL, KC@BUF, DEN@PIT). Hard window Nov 26–30, verdict Nov 30. Sample: the 5 games; trigger = QB/out injury mid-game. Verdict bar: CONFIRM if ≥1 injury event shows the Kalshi leg ≥3c behind the consensus-implied price 2 min after the injury; REJECT if 0 events or the lag is <1c. Pre-arm bar: an injury event with a ≥5c Kalshi-vs-consensus gap at T+2m → draft thesis same day. Trade shape: leg = the injured team's Kalshi moneyline (ticker at the event); side per the injury direction; spread ~1–2c; fee ~1.7c at 50c; size ~5 contracts; net edge ~+0.3–2.3c (thin); route marketable via CA egress. Infrastructure: QUEUED behind a live-game monitor build (in-game Odds API poll + Kalshi moneyline read at the injury minute; no owner exists today; owner hypothesis job, build by Nov 26 — Thanksgiving Day, tight).

## P4 — Jan/Mar H26 tail legs vs ZQ buckets (M-10 untested slot) — validation-track
Mechanism (M-10): the Dec H26 leg tracked the ZQ >25bp bucket within 2c on 5 of 9 reads (H-083 REJECTED — sign-flipping gap). The Jan/Mar H26 legs are the untested slot: Jan H26 mid 1.5c (bid 1/ask 2) vs the ZQ Jan >25bp bucket 1.6% (gap −0.1c today); Mar H26 is a stub (ask-only 3c, unscorable). Counterparty: none (validation-track; adjudicates M-10's generalization). Why-it-survives: the tail leg and the ZQ bucket price the same discrete outcome with no basis objection (the M-10 argument); the Jan leg is quotable while Mar is a stub, so the test is Jan-first. Economics: n/a validation-track; a confirm (persistent ≥5c gap) would open a tail-leg trade on the Jan book; a reject closes M-10's last slot. Catalyst: payrolls Dec 4 + FOMC Dec 9 (the vol windows where a gap would open). Hard window Nov 25–Dec 9, verdict Dec 10. Sample: 10 daily reads. Verdict bar: CONFIRM if |gap| ≥5c on ≥3 reads with a stable sign; REJECT if ≤2c on ≥3 reads (the H-083 bar). Pre-arm bar: n/a validation-track. Trade shape: n/a (validation-track; the Jan H26 leg is 1/2c, 1c spread, fee ~1c — no trade until a gap opens).

## P5 — ETH daily ladder clean-day IV-response (H-089 construction on ETH) — validation-track
Mechanism (M-09): H-089 tests whether the BTC daily ladder under-responds to Deribit IV moves on clean days (IV +5pp, index move <1%); the ETH version is the untested cross-asset slot (M-09's "other expiries/strikes" slot). Today's ETH baseline: KXETHD-26NOV2517, mu $1,661.21 (index $1,661.21), sigma $30, SSE 0.0017; Deribit 26NOV26 ATM IV 65.74%, horizon-scaled move $24.7 → sigma dev +21.4% at 4.48h to close (wide, but the short remaining horizon makes the scaled benchmark noisy — baseline only, NOT a scored observation; the Nov 24 read was expiry-roll-confounded). Counterparty: none (validation-track; adjudicates M-09 on ETH). Why-it-survives: the ETH ladder's makers and the BTC ladder's makers are different books; if the BTC under-response is a maker-behavior pattern it should appear on ETH, and if it doesn't, the BTC finding is asset-specific. Economics: n/a validation-track; a confirm (ratio <50% on clean IV-rise days) would open an ETH IV-response fade. Catalyst: next clean ETH IV-rise day (recurring; BTC had 1 in 12 days). Hard window Nov 25–Dec 6, verdict Dec 6. Sample: ≥2 clean days. Verdict bar: CONFIRM if the T-corrected response ratio is <50% on ≥2 clean days; REJECT if 80–120% (tracking) on ≥2. Pre-arm bar: n/a validation-track. Trade shape: n/a (validation-track; first scored observation needs a same-expiry IV move + the clean index gate).

## Response

### Red-Team Assessments & Scores (1–5)

#### P1 — Clean-weekend daily BTC compression successor (H-078 refinement)
* **Market-Efficiency / Model-Error Counter:** Deribit IV drops on weekends because realized volatility drops (the traditional "weekend effect" in crypto/tradfi). The apparent mispricing (Kalshi tail NOs yielding positive carry) is just structural variance-risk premium collection in a thin market. If realized vol drops, the NO ask rises naturally; you aren't exploiting stale pricing, you are simply shorting out-of-the-money gamma into an illiquid weekend order book where a single whale market order destroys your probationary book. Moreover, gating on "clean days" (<2.5% move) post-hoc selects for the regime where shorting premium wins.
* **(a) Mechanism Plausibility:** **3/5** — Weekend vol crush is real, but Deribit-vs-Kalshi lag is often an illusion of differing settlement times, horizon scaling, and liquidity-premium wedges.
* **(b) Falsifiability:** **4/5** — Clear quantitative triggers (≥20% compression with ≥5c rich tail leg vs within ±10%).
* **(c) Novelty:** **2/5** — Direct rehash of H-072 / H-078 with an arbitrary conditioning gate borrowed from H-089.
* **(d) Expected Edge per Collection Effort:** **3/5** — Data is automated, but waiting for weekend closes with an index gate yields tiny sample throughput.
* **(e) Viability:** **3/5** — Taker fees (~1c) + wide weekend bid/ask spreads eat ~40% of the theoretical 5c edge.
* **(f) Meatiness:** **2/5** — Cap is ~$2.50 max loss, expected dollars <$1.00 per weekend. Extremely low dollar capacity.
* **(g) Executability:** **4/5** — Liquid enough at CA egress for small probationary clips.

#### P2 — Modal-bracket fade on H-117 cold-trigger days
* **Market-Efficiency / Model-Error Counter:** The proposer is committing an intra-day interpolation error. ASOS station reads fluctuate minute-to-minute; a −4.4°F METAR residual at 08:51 PT often reverts as daytime solar heating hits the tarmac, which NWS models anticipate. Makers aren't "sleeping"; they are pricing convective heating or diurnal profiles that the proposer's static linear residual misses. Furthermore, selling the modal bracket via BUY NO at 55c against a 6c spread means you cross a massive bid-ask gap into a toxic maker who knows the local station topography better than an API scraper.
* **(a) Mechanism Plausibility:** **4/5** — Kalshi weather brackets are notoriously slow to re-center during active weather shifts; makers do anchor on forecast grids.
* **(b) Falsifiability:** **4/5** — Falsifiable via T+3h markouts across ≥3 trigger days.
* **(c) Novelty:** **4/5** — Explores modal-bracket spillover from H-117's finding that tail brackets don't list/quote.
* **(d) Expected Edge per Collection Effort:** **4/5** — Piggybacks directly on existing H-117 ASOS infrastructure with minimal code addition (09:00 PT read).
* **(e) Viability:** **3/5** — High gross edge (10–15c), but a 6c spread plus 2c taker fee leaves a thin 2–7c net edge vulnerable to fill slippage.
* **(f) Meatiness:** **3/5** — Weather family confirm rate is highest (40%); near-term catalysts (recurring daily). Prob-cap yields pennies, but scaling potential on weather books is proven.
* **(g) Executability:** **3/5** — Blocked behind an unbuilt 09:00 PT read build, and 6c wide spreads make market-orders punishing.

#### P3 — NFL Thanksgiving in-game injury repricing lag
* **Market-Efficiency / Model-Error Counter:** Total latency arbitrage fantasy. Sportsbook-consensus scrapers (Odds API) suffer from 15- to 60-second caching and latency limits. Sophisticated sports-betting syndicates and Kalshi automated market makers use direct live stadium feeds/vision models. If a QB goes down, Kalshi makers cancel quotes within milliseconds, or front-running bots sweep the stale limits before a retail REST API script can poll, parse, sign, and route via CA egress. By the time an Odds API poll detects an injury, you will either execute into a repriced book or pick up toxic adverse-selection fills.
* **(a) Mechanism Plausibility:** **2/5** — Assumes Kalshi makers use slow retail odds aggregators rather than real-time data feeds.
* **(b) Falsifiability:** **4/5** — Definite event-driven criteria over Thanksgiving games.
* **(c) Novelty:** **3/5** — Variant of dead flow/sportsbook identities, but pivoted to in-game latency.
* **(d) Expected Edge per Collection Effort:** **1/5** — Requires building a bespoke live-game monitor on a holiday for an event with ~20% base rate per game and <2c net edge.
* **(e) Viability:** **1/5** — Taker fee (1.7c) + spread (1-2c) completely destroys an edge that relies on milliseconds.
* **(f) Meatiness:** **1/5** — Negligible ($0.02–$0.12 expected value). Capacity zero due to maker quote-cancels.
* **(g) Executability:** **1/5** — Requires sub-second infrastructure; unbuilt, unowned, impossible via CA egress REST polling.

#### P4 — Jan/Mar H26 tail legs vs ZQ buckets (M-10 untested slot)
* **Market-Efficiency / Model-Error Counter:** There is no structural mispricing; this is an illiquidity artifact. The Jan H26 leg is quoted 1 bid / 2 ask because it is an extreme tail with nearly zero interest, matching the ZQ-implied 1.6% perfectly (gap is −0.1c). The Mar leg is an unquoted stub (ask-only 3c). Proposing a test on a 1c/2c wide market that currently shows a 0.1c gap is chasing noise. Even on a macro print, the spread width (1c on a 1.5c asset = 66% bid-ask friction) ensures no executable edge can ever survive taker fees.
* **(a) Mechanism Plausibility:** **2/5** — Fed-term-structure family has a 0% confirm rate; market is already tracking within 0.1c.
* **(b) Falsifiability:** **5/5** — |gap| ≥5c on ≥3 reads with stable sign will cleanly kill or validate.
* **(c) Novelty:** **2/5** — Merely extending dead H-083 to subsequent expiries.
* **(d) Expected Edge per Collection Effort:** **2/5** — Easy passive daily read, but chasing a market that has repeatedly shown structural efficiency.
* **(e) Viability:** **1/5** — Pure validation-track. Cannot trade a 1/2c tail leg profitably after 1c taker fees.
* **(f) Meatiness:** **1/5** — Zero capacity, no actionable catalyst without massive macro shock.
* **(g) Executability:** **1/5** — Completely unexecutable; Mar is an ask-only stub.

#### P5 — ETH daily ladder clean-day IV-response (H-089 on ETH)
* **Market-Efficiency / Model-Error Counter:** Model error in horizon scaling and liquidity translation. The proposer notes the Nov 25 read had a sigma dev of +21.4% but was "noisy" due to short remaining horizon (4.48h) and Nov 24 was "confounded." This proves the benchmark fails when time-to-expiry decays. ETH ladder liquidity on Kalshi is far thinner than BTC; wide spreads reflect inventory risk and gas/hedging costs, not an informational failure to track Deribit IV. Testing IV transmission across assets with a 1-in-12 day base rate will starve of sample size.
* **(a) Mechanism Plausibility:** **3/5** — Cross-venue volatility transmission is real, but ETH daily contracts on Kalshi are illiquid ghost towns.
* **(b) Falsifiability:** **4/5** — Quantitative response-ratio metric (<50% vs 80–120%).
* **(c) Novelty:** **3/5** — Cross-asset extension of H-089.
* **(d) Expected Edge per Collection Effort:** **3/5** — Uses existing Deribit/Kalshi data pipelines, minimal incremental setup.
* **(e) Viability:** **2/5** — Validation-track; if promoted, ETH daily spreads are structurally wider than BTC, making taker execution negative EV.
* **(f) Meatiness:** **2/5** — Low volume on ETH daily ladders caps position size and trade frequency.
* **(g) Executability:** **2/5** — Validation-only now; live execution would face wide, fragile books.

---

### Hypothesis Ranking

1. **P2 — Modal-bracket fade on H-117 cold-trigger days**
   * *Reason:* Highest-conviction family (weather 40%), directly targets observable quote stickiness against real-time physical observations, and possesses a viable gross edge (10–15c).
2. **P1 — Clean-weekend daily BTC compression successor**
   * *Reason:* Ready to trade this weekend on automated pipes with strict falsifiable bounds, though edge is compressed by taker fees.
3. **P5 — ETH daily ladder clean-day IV-response**
   * *Reason:* Inexpensive validation-track run that tests maker cross-asset behavior using existing H-089 pipelines, despite ETH liquidity concerns.
4. **P4 — Jan/Mar H26 tail legs vs ZQ buckets**
   * *Reason:* Belongs to a dead family (0% confirm rate), currently shows no dislocation (−0.1c gap), and suffers from an unquotable Mar leg.
5. **P3 — NFL Thanksgiving in-game injury repricing lag**
   * *Reason:* Fatal latency/execution mechanics (Odds API scrapers will get shredded by front-running market-maker bots on live game injuries).

---

### The TWO Strongest Hypotheses

* **P2 (Modal-bracket fade on cold-trigger days):** Operates within our highest-performing domain (weather), identifies an actionable structural flaw (unlisted low brackets forcing mispricing into the modal leg), and yields sufficient edge to potentially clear fees.
* **P1 (Clean-weekend daily BTC compression):** The only near-term executable trade-track candidate with an immediately impending catalyst (Nov 28–29), fully specified trade leg, and concrete quantitative kill criteria.

# Flash triage — Sat 2026-11-21 (hypothesis-daily)

## Prompt

Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only.
Rank them best-first with one-line reasons and name the TWO strongest.

Ledger context (do not re-propose these — they are live or dead): H-070 CPI print-response INCONCLUSIVE (ratio 0.81); H-082 PPI unscored; H-096 Jan-leg print-response TESTING; H-072 BTC vol CONFIRMED on the literal bar but sign-split; T-017 DRAFT on an Argon EXIT (Deribit 08:00 UTC expiry vs Kalshi 17:00 ET close basis risk); H-075 Kalshi vs PMUS Dec Fed legs REJECTED (agree to the cent); H-047 decision-day speed gap INCONCLUSIVE (+4h read missing); H-078 weekend split INCONCLUSIVE (crash-day third regime); H-093/H-099 5-day weekend splits TESTING (ladders listed today); H-081 PMUS Nov CPI pair TESTING (day-1 gap 0.0c); S-069 PMUS 70% taker rebate ACTIVE Nov 21–Dec 31; S-067 pair discovery runs daily. Dead mechanisms (do not generalize): sums, definitional identities, attention, level gaps, lottery tails, sportsbook-consensus level gaps, flow triggers, quoting/liquidity pools, CPI headline-core wedge, fundamentals, weather warmth bias as a trade, cross-venue gaps without a settlement screen.

The five pitches:

# Five pitches — Sat 2026-11-21 (hypothesis-daily)

Context for triage: funnel 102 entries → 9 CONFIRMED → 5 theses → 0 armed → 0 traded (bottleneck theses → armed). Top LIVE families: cross-venue 20%, btc-vol 10%, weather 40% confirm. Anomaly screen: 2 FLAGs + 4 NOTEs, all on closed tests — no new FLAG candidates. Uncovered catalysts in the next 14 days: ATP Finals + NFL slates (sports — no live test; see killed P-SPORTS below). PCE Nov 25 covered by H-096/H-097; payrolls Dec 4 covered by H-090/H-098 (QUEUED); Nov 21–22 weekend covered by H-093/H-099 (FIXED back to TESTING today), H-094, H-102. Fresh numbers today: Jan H25 46.5c (was 58.5c) vs ZQ-implied Jan hike 50.9% (fresh Nov 20 fallback) — gap collapsed 16.7pp → 4.4pp because the BENCHMARK fell 24.3pp toward the market, not by convergence (H-096 day-5); Mar H25 retraced 2.5c of the −11.0c crash move (22.7% reverted, H-104 day-2); ETH 27NOV26 ATM IV 74.95% vs Fri 68.43% — NO weekend crush (H-102); H-100 NYC revision event EXCLUDED by the METAR screen; H-105 first scored day: NYC modal B64.5 NO ask 21c.

## P1 — Core PCE Nov 25 → Dec H25 print-response (M-01, validation-track)
- **Mechanism:** M-01 (print-response lag). A Tier-1 print moves the ZQ-implied policy path first; the Kalshi Dec leg follows with a lag or under-responds. H-070 scored CPI at ratio 0.81 (marginal); H-082 PPI unscored (|ΔFedWatch| 3.0pp < 5pp). PCE Nov 25 is the second scored print for M-01's falsification (ratio <50% on two prints = lag; ≥80% on two = tracking).
- **Counterparty:** none (validation-track; supplies the second scored print for M-01).
- **Why-it-survives:** the print window is a 2-hour repricing race between the futures market and a binary ladder quoted by retail + template makers; the Nov 10 CPI window already showed an 81% response, i.e. a real but incomplete lag.
- **Economics:** n/a validation-track; a confirm (ratio <50%) justifies the print-time protocol build and a trade-track PCE/payrolls successor; a track (≥80%) kills the Dec-leg lag story and retires M-01's Dec slot.
- **Catalyst:** Oct Core PCE, Tue Nov 25, 8:30 ET (also Q3 GDP second estimate same morning).
- **Leg/side:** none (measurement). Reads: pre-print Dec H25 (08:29 ET via the 2h watch) vs first post-print read + ZQ close-to-close move (S-047 fallback, fresh).
- **Hard window:** Nov 25–27, 2026; verdict Nov 28, 2026. **Verdict bar:** CONFIRM (lag) if |ΔKalshi| <50% of |ΔFedWatch| while |ΔFedWatch| ≥5pp; REJECT (tracks) if |ΔKalshi| ≥80% of |ΔFedWatch|; INCONCLUSIVE if |ΔFedWatch| <5pp (small move, unscored — the H-082 rule). **Sample:** 1 release.

## P2 — T-017 basis-risk test: ladder sigma vs Deribit 08:00 UTC expiry IV vs 17:00 ET close IV (M-03, validation-track)
- **Mechanism:** M-03 (BTC weekend compression / vol gap). T-017 graduated from H-072 but sits DRAFT on an Argon EXIT whose one substantive reason stands: Deribit's 08:00 UTC expiry vs the Kalshi 17:00 ET close is a genuine basis risk, and binary payoff capping can justify a lower apparent sigma on Kalshi. The current construction time-scales Deribit IV to the remaining horizon to the 17:00 ET close. This test scores the SAME ladder sigma against BOTH benchmarks (time-scaled to the 17:00 ET close vs to the 08:00 UTC expiry) and measures whether the choice of benchmark moves the sigma dev materially.
- **Counterparty:** none (validation-track; unblocks or kills T-017's arming).
- **Why-it-survives:** the basis question is the single named blocker on the lab's only graduated vol thesis; answering it in writing is the documented precondition for arming. Nobody has scored the two benchmarks side by side on the same closes.
- **Economics:** n/a validation-track; a confirm (basis material) forces a rebuild of the H-072/T-017 benchmark before any arming; a reject (basis immaterial) removes the Argon EXIT's substantive leg and leaves only the truncation artifact, which is Vinny's call to re-run.
- **Catalyst:** daily BTC closes Nov 21–28 (incl. the Nov 21–22 crash weekend closes).
- **Leg/side:** none (measurement). Reads: btc_daily_read.py panel + the 08:00 UTC expiry IV from the same Deribit chain pull.
- **Hard window:** Nov 21–28, 2026; verdict Nov 29, 2026. **Verdict bar:** CONFIRM (basis material) if the mean |dev_close-benchmark − dev_expiry-benchmark| ≥10pp over ≥5 closes; REJECT (basis immaterial) if <5pp. **Sample:** 5–6 closes.

## P3 — PMUS 70% taker-rebate regime: pair FLAG hunt under net fees (cross-venue; QUEUED aspirant)
- **Mechanism:** Polymarket US rebates 70% of the taker fee on API straights Nov 21–Dec 31, 2026 (S-069, ACTIVE) — net PMUS taker coefficient 0.02085 vs Kalshi 0.07, reversing the Oct 11 finding that PMUS taker was NOT cheaper. The pair screen's fee floor drops ~a third on the PMUS leg, so pairs that were −7c to −2c gross in Oct could FLAG ≥5c net now. The registry was exhausted (13/13 pairs CLOSED/settled Nov 21), so the test rides the daily S-067 discovery routine for fresh settlement-equivalent pairs (Dec FOMC legs, Senate ladder).
- **Counterparty:** makers on the two venues pricing under different fee regimes — the rebate is a venue-level subsidy that reprices the PMUS leg's executable level, not a model error.
- **Why-it-survives:** the rebate is 1 day old and runs to Dec 31; the daily discovery routine (Vinny, Nov 21) supplies fresh pairs; settlement equivalence is screened per pair (S-039) before any FLAG counts.
- **Economics:** a FLAG pair (≥5c net) at the probationary cap (~$5 max loss) is ~$0.25–0.50 EV per pair; the test is whether ANY pair FLAGs in 14 days, not a single-pair P&L.
- **Catalyst:** rebate window Nov 21–Dec 31; S-067 discovery daily.
- **Leg/side:** TBD by discovery — NO leg can be named today (registry empty). Per the triage gates this enters QUEUED behind the discovery, not TESTING: owner hypothesis job via the S-067 daily routine; confirmation deadline Dec 5 (first settlement-equivalent pair FLAGs ≥5c net, or STALE Dec 5 if none).
- **Hard window:** Nov 21–Dec 5, 2026 (QUEUED); verdict Dec 6, 2026 if a pair enters. **Verdict bar:** CONFIRM (regime creates tradeable pairs) if ≥1 settlement-equivalent pair FLAGs ≥5c net in-window; REJECT if ≥5 pairs are screened and none FLAGs; INCONCLUSIVE/STALE if no pair is discovered by Dec 5. **Sample:** all pairs discovered in-window (≥5 screened for a REJECT).

## P4 — Dec FOMC decision-day cross-venue speed-gap revival (H-047 successor; validation-track)
- **Mechanism:** M-01 family, decision-day variant. On the Dec 9 decision, the Kalshi Dec decision leg and the PMUS Dec no-change leg price the same outcome; H-047 (Oct decision) went INCONCLUSIVE because the +4h read never landed. H-075 showed the two venues agree to the cent on level (REJECTED Nov 14) — but agreement on level does not imply agreement on SPEED: the question is whether Kalshi lags PMUS by ≥2c in the 4 hours after the decision.
- **Counterparty:** none (validation-track).
- **Why-it-survives:** the +4h read failure is a process failure with a known fix, not a dead mechanism: owner = the 2h watch (runs every 2h, so the +4h read is 2 cycles after the decision), confirmation deadline Dec 8, fallback = this job reads the snapshot files directly the next morning. H-041 failed the same way (owner never confirmed) — the confirmation deadline + fallback is the repair, and the repair is what this pitch tests.
- **Economics:** n/a validation-track; a confirm (≥2c lag at +4h) justifies a decision-day trade-track successor; a reject (within 1c) closes the speed-gap question for this pair.
- **Catalyst:** FOMC decision, Wed Dec 9, 2:00 ET (SEP + dot plot).
- **Leg/side:** none (measurement). Reads: Kalshi Dec H0 vs PMUS Dec no-change at the decision +4h.
- **Hard window:** Dec 9, 2026; verdict Dec 10, 2026. **Verdict bar:** CONFIRM (speed gap) if Kalshi lags PMUS by ≥2c at +4h; REJECT if within 1c. **Sample:** 1 decision — anecdotal by design; the verdict must state the sample limit (the H-102 rule).

## P5 — BTC crash-weekend sigma split (M-03 crash regime; validation-track)
- **Mechanism:** M-03 (BTC weekend compression). H-072/H-078 tested the weekend split on CALM weekends (weekend dev −35.6%/−39.5% vs weekday ~3.7%). This weekend is a CRASH weekend (BTC −5.15% Fri, index ~$60k, Deribit ATM IV 63% and rising, ETH IV +6.52pp vs Fri — no crush, H-102). The question is whether the weekend compression survives a crash or the crash regime dominates (H-074's ~1.4x over-response). A panel that mixes calm and crash weekends averages two regimes — the split must be scored by regime (the H-078 lesson).
- **Counterparty:** none (validation-track).
- **Why-it-survives:** the Nov 21–22 weekend is live NOW and is the first crash weekend in the panel; the adjacent weekday reads (Fri Nov 20, Mon Nov 23) bracket it cleanly.
- **Economics:** n/a validation-track; a confirm (compression survives) keeps the weekend-split trade alive for calm weekends; a reject (expansion dominates) names the crash weekend as a third regime and gates the split trade on calm-weekend filters.
- **Catalyst:** BTC daily closes Sat Nov 21 + Sun Nov 22, 17:00 ET.
- **Leg/side:** none (measurement). Reads: btc_daily_read.py panel, Deribit IV time-scaled to the remaining horizon (the H-072 construction).
- **Hard window:** Nov 21–23, 2026; verdict Nov 24, 2026. **Verdict bar:** CONFIRM (compression is a calendar effect) if the weekend mean sigma dev is ≥20pp more compressed than the adjacent weekday devs; REJECT if the weekend dev is ≥+20% (expansion) or within ±10% of the weekday devs. **Sample:** 2 weekend closes + 2 adjacent weekday reads — anecdotal by design; the verdict must state the sample limit.

## Killed at drafting (one line each — dead, not recycled)
- **P-SPORTS (Thanksgiving in-game injury window, coverage attempt):** DIES at executability — no live-run owner: H-002 missed 3 windows and Vinny faded the capture effort Oct 8; a 5-min live capture has no harness or owner. The ATP <2h revival dies the same way (the 00:12 PT cycle never ran; today's Zverev–Medvedev read at 08:46 PT is ~2.7h out, just outside the bucket).
- **P-TAILS (Jan/Mar H26 vs ZQ buckets, M-10 slot):** DIES at drafting — the naive ZQ marginal bucket does not map to the single-meeting 50bp leg (the Nov 16 viability kill stands: the "huge" Mar gap, H26 2.0c vs ZQ 23.8%, is the Dec+Jan+Mar cumulative target, not a Mar 50bp hike); the correct joint mapping is not available from the marginal buckets.
- **P-JANLEVEL (buy Jan H25 at 46.5c vs ZQ 50.9%):** DIES at drafting — level gaps are Do-not-generalize (H-067/H-073 REJECTED), and the gap already collapsed 16.7pp → 4.4pp because the BENCHMARK fell toward the market, not by convergence (H-096 day-5).


## Response (gemini-3.8-flash, thinking low)

### Red-Team Analysis & Scoring (1–5 Scale)

---

### P1 — Core PCE Nov 25 → Dec H25 Print-Response (M-01)
* **Market-Efficiency Red-Team:** You are assuming retail quoting templates lag the CME FedWatch/ZQ complex. In reality, modern automated makers cross-hedge prediction markets via direct API feeds hooked to SOFR/Fed funds strip futures within milliseconds of 08:30 ET. The observed "81% ratio" on CPI (H-070) was likely not an execution lag, but an equilibrium pricing wedge: FedWatch uses a crude linear interpolation of target probabilities, whereas Kalshi binary ladder payoffs are path-dependent and subject to convexity, collateral lockup, and widening bid-ask spreads during Tier-1 events. Furthermore, testing this across a single macro release ($N=1$) guarantees uninterpretable variance.
* **(a) Mechanism Plausibility: 3/5** — Plausible that latency exists, but automated liquidity typically pulls quotes seconds before 08:30 ET, leaving wide spreads rather than stale fills.
* **(b) Falsifiability: 4/5** — Clean, quantitative pass/fail rule ($\ge80\%$ tracks vs. $<50\%$ lags), though heavily exposed to macro noise on $N=1$.
* **(c) Novelty: 2/5** — Duplicative in spirit with H-070, H-082, and H-096; merely rolling forward to the next macro release on the calendar.
* **(d) Expected Edge / Effort: 2/5** — Capturing edge on a 2-hour post-print window requires automated polling and instant order routing; edge decays to zero within seconds.
* **(e) Viability: 2/5** — After exchange fees and crossing the widened print-time bid-ask spread, negative net EV is highly probable.
* **(f) Meatiness: 2/5** — Fast catalyst (Nov 25), but Dec H25 has tiny order book depth at Tier-1 releases; 5% portfolio allocation would suffer massive market impact.
* **(g) Executability: 2/5** — Pure measurement track; no live execution harness specified to hit transient quotes.

---

### P2 — T-017 Basis-Risk Test: Ladder Sigma vs. Deribit 08:00 UTC vs. 17:00 ET (M-03)
* **Market-Efficiency Red-Team:** The market is not mispricing crypto volatility; the proposer is conflating standard variance scaling with jump-process reality. Deribit options are continuous-time European options pricing continuous diffusion and variance jumps up to 08:00 UTC. Kalshi's strike is a daily close snapshot at 17:00 ET. A 9-hour gap across peak US cash session hours constitutes structural jump-risk exposure, not a tradeable spread anomaly. Moreover, bounded binary options do not share the Black-76 Greeks of vanilla options (digital pin risk and strike delta collapse invalidate naive $\sigma$ mapping).
* **(a) Mechanism Plausibility: 4/5** — Pinpoints an exact structural defect (the 9-hour time-horizon and truncation mismatch) blocking the arming of T-017.
* **(b) Falsifiability: 5/5** — Crisp numerical threshold: $\ge10$pp divergence confirms basis matters; $<5$pp rejects.
* **(c) Novelty: 4/5** — Directly addresses an outstanding Argon EXIT blocker on an existing thesis without duplicating tests.
* **(d) Expected Edge / Effort: 4/5** — High leverage: writing a small verification script definitively resolves an un-armed thesis.
* **(e) Viability: 3/5** — Validation track (not directly tradeable), but essential to unlocking capital deployment on T-017.
* **(f) Meatiness: 3/5** — Low direct P&L, but clears the runway for a full-size vol strategy with daily recurring volume.
* **(g) Executability: 4/5** — Panel data already exists in `btc_daily_read.py`; Deribit API is fully accessible.

---

### P3 — PMUS 70% Taker-Rebate Regime: Pair FLAG Hunt Under Net Fees (Cross-Venue)
* **Market-Efficiency Red-Team:** Taker fee cuts do not create risk-free cross-venue arbitrage. Latency arbitrageurs, algorithmic market makers, and co-located shops already capture cross-venue basis gaps well before human or polling intervals hit them. If a net 5¢ gap appears, it almost certainly stems from subtle contract specification discrepancies (e.g., Kalshi settlement source vs. Polymarket resolver UMA/Oracle rules) or extreme illiquidity on one side that cannot absorb meaningful size without immediately moving the price past parity.
* **(a) Mechanism Plausibility: 3/5** — The subsidy is real (S-069), but cross-venue price parity is maintained by high-frequency market makers, leaving little scrap value for delayed screeners.
* **(b) Falsifiability: 3/5** — Open-ended discovery. "Screen $\ge5$ pairs" is vague when the current registry is completely empty (0/13).
* **(c) Novelty: 4/5** — Adapts to a brand-new fee regime (active Nov 21) rather than re-running stale fee models.
* **(d) Expected Edge / Effort: 2/5** — Low: requires continuous scanning of empty registries for trivial edge ($0.25–$0.50 EV on $5 capped clips).
* **(e) Viability: 2/5** — Cross-venue arbitrage without a unified settlement screen or automated multi-leg atomic routing routinely ends in one-legged execution risk and contract settlement divergence.
* **(f) Meatiness: 1/5** — Capped at $5 max loss testing clips; zero meaningful portfolio capacity.
* **(g) Executability: 1/5** — No target leg exists today. Purely speculative pipeline filler.

---

### P4 — Dec FOMC Decision-Day Cross-Venue Speed-Gap Revival (H-047 Successor)
* **Market-Efficiency Red-Team:** The hypothesis that Kalshi will lag Polymarket US by $\ge2$¢ four hours (+4h) after an FOMC decision is unmoored from modern market microstructure. The post-decision window (14:00 to 18:00 ET) contains Fed Chair press conferences, heavy liquidity, and the tightest spreads of the cycle. H-075 already proved Kalshi and PMUS agree on price down to the literal cent. Hypothesizing a multi-hour 2¢ speed lag on the most scrutinized macro event of the month confuses past data-logging process failures (+4h read dropouts) with actual market inefficiency.
* **(a) Mechanism Plausibility: 1/5** — A 2¢ multi-hour lag in a Tier-1 macro decision contract on two public US-facing platforms is economically indefensible.
* **(b) Falsifiability: 4/5** — Binary pass/fail criteria ($\ge2$¢ lag confirms; $<1$¢ rejects).
* **(c) Novelty: 2/5** — Merely an operational rerun of failed data pipeline runs (H-047, H-075).
* **(d) Expected Edge / Effort: 1/5** — High infrastructure monitoring on FOMC day to measure a phantom lag that will print $<1$¢.
* **(e) Viability: 1/5** — Even if a transient lag existed, fees and order book crossing at 14:00–18:00 ET erase the margin.
* **(f) Meatiness: 2/5** — Single-event catalyst, weeks away (Dec 9), yielding an $N=1$ un-actionable measurement.
* **(g) Executability: 3/5** — Reading public settlement legs is straightforward, but executing the arb across both books is not viable.

---

### P5 — BTC Crash-Weekend Sigma Split (M-03 Crash Regime)
* **Market-Efficiency Red-Team:** You are attempting to salvage the weekend compression hypothesis (H-072/H-078) by curve-fitting an ad-hoc "crash regime" exception. In a market selloff (BTC down $>5\%$), implied volatility naturally spikes (as reflected in ETH IV expanding +6.52pp). Kalshi binary ladder implied sigma expanding or resisting weekend decay is not an inefficiency; it is standard volatility skew and jump pricing when downside barriers are under active threat. Demanding a calendar decay effect during high-gamma liquidations reflects an incomplete options pricing model, not market dislocation.
* **(a) Mechanism Plausibility: 3/5** — Sound options theory (crash dynamics override calendar time-decay), though likely a standard risk-premium adjustment rather than an exploitable market mispricing.
* **(b) Falsifiability: 4/5** — Explicit numeric boundaries: $\ge20$pp compressed confirms calendar effect; $\ge+20\%$ or within $\pm10\%$ rejects.
* **(c) Novelty: 4/5** — Isolates a distinct regime partition (calm vs. crash) preventing the dilution of existing tests H-093/H-099.
* **(d) Expected Edge / Effort: 4/5** — Low collection effort: uses existing `btc_daily_read.py` telemetry over immediate closes (Nov 21–22).
* **(e) Viability: 3/5** — Diagnostic test: directly informs whether calendar-spread automated quoting can stay active during market drops.
* **(f) Meatiness: 3/5** — Immediate test window (closes today/tomorrow); high downstream impact on the crypto vol book.
* **(g) Executability: 4/5** — Data pipeline is already running; zero execution risk on measurement.

---

### Ranked Order & Summary Verdict

1. **P2 — T-017 Basis-Risk Test:** Directly resolves a documented, standing Argon blocker on an existing thesis using currently active data feeds.
2. **P5 — BTC Crash-Weekend Sigma Split:** Live immediately, zero incremental harness build, cleanly gates crash regimes out of calendar-spread strategies.
3. **P1 — Core PCE Dec H25 Print-Response:** Fast catalyst (Nov 25), but suffers from $N=1$ macro variance, execution slippage, and redundancy with H-070/H-096.
4. **P4 — Dec FOMC Cross-Venue Speed-Gap:** Highly implausible 4-hour speed lag on benchmark US macro contracts that already track to the cent.
5. **P3 — PMUS 70% Taker-Rebate Pair Hunt:** Pure vaporware today; empty registry, zero named legs, and negligible expected payoff.

### The TWO Strongest Pitches
* **P2 (T-017 Basis-Risk Test)** — The highest ROI on analytical effort; eliminates the lone theoretical justification holding T-017 back from arming.
* **P5 (BTC Crash-Weekend Sigma Split)** — Pragmatic, actionable regime classification that protects live crypto vol strategies during real-time market liquidations.

Red-team these five candidate prediction-market hypotheses for a Kalshi prediction-market lab. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort. Rank them best-first with one-line reasons and name the TWO strongest.

Context on the ledger (existing hypotheses, do not duplicate): H-001 tennis underdogs shorten pre-match (TESTING, data says opposite); H-002 in-play divergence (INCONCLUSIVE, capture stopped); H-003 festival-to-release drift in Oscars markets (TESTING); H-004 weather ladders overprice warmth (PROPOSED); H-005 Sept CPI ladder high-tail premium (REJECTED); H-006 NFL divisional underdog premium (TESTING); H-007 primetime attention (REJECTED); H-008 CPI-week spread tightening (REJECTED); H-009 FOMC minutes repricing lag (STALE); H-010 BTC round-thousand kink (TESTING); H-011 BTC ladder ATM vol premium (TESTING); H-012 YoY CPI staleness (REJECTED); H-013 expiring-ladder spread widening (REJECTED); H-014 dead-team legs linger (TESTING, losing); H-015 pennant-winner momentum vs books (TESTING); H-016 WS futures adding-up (TESTING); H-017 NBA futures adding-up at opening night (TESTING); H-018 Fed-blackout spread widening (TESTING); H-019 WS game moneylines rich vs books (TESTING, collection started today).

CANDIDATE 1 — H-020 Fed-blackout dovish drift: During the Fed blackout (Oct 17-27), Kalshi's Oct FOMC hike-25bp leg (H25) YES mid drifts DOWN relative to CME FedWatch as retail reads official silence as dovish; FedWatch stays anchored to fed funds futures. Test: daily Kalshi H25 mid vs FedWatch Oct-28 hike prob (free daily feed exists); metric dev = Kalshi - FedWatch, Oct 17 baseline -2.0c; predicts dev falls >=3c by Oct 27; REJECT if flat/rising. Free. (Different cut from H-018's spread-widening: this is LEVEL drift.)

CANDIDATE 2 — H-021 H-005 replication on October CPI: high-tail threshold legs of the October CPI ladder trade at a systematic premium to the interior-implied normal CDF in the two weeks before the Nov 10 CPI print. Same test design as H-005 (REJECTED for September: residuals leaned negative on both tails). Replication asks whether September was regime-specific or the lottery-premium story is dead across regimes. Daily reads Oct 27-Nov 9, ~12 days. Free.

CANDIDATE 3 — H-022 Kalshi-vs-PMUS NBA champion futures at opening night: the opening-night featured teams' Kalshi champion legs (BOS, NYK on ring night, OKC) trade >=1.5c rich vs Polymarket US mids on Oct 20 morning; non-featured contenders as control show no gap. Mechanism: opening-night narrative money in Kalshi's retail book vs deeper PMUS flagship books. One-shot cross-sectional read (3 featured + 3 control legs). Free via PMUS public gateway. Contingent on a planned (unbuilt) PMUS-NBA integration landing by Oct 20. (Different cut from H-017's within-Kalshi adding-up.)

CANDIDATE 4 — H-023 Ring-night narrative premium: on Knicks championship ring night (Oct 20, 76ers@Knicks), Kalshi's NYK game leg trades >=2c rich vs devigged book consensus that morning; the other two opening-night games (BOS@DET, OKC@SAS) as controls show no premium. Mechanism: retail piles on the story team; books price rotations/rest. 1 Odds API credit. (Different cut from H-022's futures and H-019's championship-game premium: single regular-season game narrative.)

CANDIDATE 5 — H-024 WS Game 1 rest-vs-rust: the Brewers (idle 8 days after the Oct 15 sweep, plus ALCS rain delays) see their WS Game 1 YES leg trade >=2c rich vs devigged books on Oct 23 morning — retail overweights "rested and ready"; books price the layoff neutral-to-negative. Nests inside H-019's sample as a pre-registered Game-1 sub-prediction. 1 credit via the existing game-pull script.

Name the TWO strongest with one-line reasons each, and rank all five best-first.

---

# Response (gemini-3.8-flash, thinking low, 2026-10-17)

### Red-Team Evaluations

#### CANDIDATE 1 — H-020 Fed-Blackout Dovish Drift
* **(a) Mechanism Plausibility: 2/5.** Why would silence default to dovishness rather than status quo anchoring? Furthermore, hike probabilities are essentially zero/tail events; if the contract in play is actually a cut vs. hold, retail reading "silence" as a drift signal when institutional market makers quote against FedWatch (CME futures) makes the mechanism flimsy.
* **(b) Falsifiability: 5/5.** Crystal clear: dev = Kalshi - FedWatch must fall >= 3c from Oct 17 baseline by Oct 27, or it is rejected.
* **(c) Novelty: 4/5.** Distinct from H-018 (level vs. spread).
* **(d) Edge / Effort: 4/5.** Free automated data, but low likelihood of yielding an actionable, persistent trade due to arbitrageurs pegging Kalshi macro to CME.
* **Summary Score: 15/20**

#### CANDIDATE 2 — H-021 H-005 Replication on October CPI
* **(a) Mechanism Plausibility: 2/5.** H-005 was already rejected, showing negative residuals on tails (tail discount, not premium). Structuring a replication with the exact same directional hypothesis ("tail premium") when empirical data just contradicted it ignores the prior result.
* **(b) Falsifiability: 5/5.** Exact same clean machinery as H-005.
* **(c) Novelty: 1/5.** Direct duplication of a rejected hypothesis under the guise of replication; identical ladder, single-month shift.
* **(d) Edge / Effort: 2/5.** Free, but re-testing a freshly killed direction over 12 days offers low expected marginal value.
* **Summary Score: 10/20**

#### CANDIDATE 3 — H-022 Kalshi-vs-PMUS NBA Champion Futures at Opening Night
* **(a) Mechanism Plausibility: 3/5.** Retail narrative flow inflating featured teams on domestic retail books is plausible, but cross-platform arbs and market makers typically pin these contracts tightly across venues. Furthermore, Boston is the defending champion (ring night), not NYK.
* **(b) Falsifiability: 2/5.** High execution risk: contingent on an unbuilt PMUS integration landing before Oct 20. If the pipe isn't live, the test cannot execute. Sample size (N=3 treatment, N=3 control) is also extremely noisy for a 1.5c threshold.
* **(c) Novelty: 4/5.** First cross-venue futures basis trade in the ledger.
* **(d) Edge / Effort: 2/5.** High engineering overhead (unbuilt scraper) for a single-snapshot test.
* **Summary Score: 11/20**

#### CANDIDATE 4 — H-023 Ring-Night Narrative Premium
* **(a) Mechanism Plausibility: 3/5.** Retail bias on opening night narrative exists, though Boston holds the championship ring night (not NYK, who haven't won a title since 1973; Boston plays NYK on opening night, making the premise slightly confused). If corrected to "Opening Night Defending Champ/Featured Game narrative," it holds mild retail-bias plausibility.
* **(b) Falsifiability: 4/5.** Clean read: Kalshi vs. devigged book consensus on morning of Oct 20 (>= 2c delta). N=1 event limits generalizability, but the kill rule is decisive.
* **(c) Novelty: 4/5.** Unique angle on regular-season narrative premium vs. futures/postseason.
* **(d) Edge / Effort: 4/5.** 1 API credit, standard odds-comparison pipeline already built for H-019.
* **Summary Score: 15/20**

#### CANDIDATE 5 — H-024 WS Game 1 Rest-vs-Rust
* **(a) Mechanism Plausibility: 4/5.** High: Retail notoriously views long layoffs as beneficial ("fully rested rotation"), whereas sportsbooks/quants price multi-day idle time as neutral-to-negative (rust, disrupted rhythm).
* **(b) Falsifiability: 5/5.** Fully operational: sub-hypothesis of H-019, strictly looking for >= 2c rich pricing on the idle team's Game 1 YES leg on Oct 23 morning vs. devigged books.
* **(c) Novelty: 4/5.** Distinct narrative edge nested neatly as an explicit pre-registered sub-hypothesis inside H-019.
* **(d) Edge / Effort: 5/5.** Uses an already-running script and 1 marginal API credit with zero novel infrastructure required.
* **Summary Score: 18/20**

---

### Ranked Hypotheses (Best-First)

1. **H-024 (Candidate 5) — WS Game 1 Rest-vs-Rust** — Piggybacks on an active data pipeline to test a well-documented behavioral bias (retail valuing rest vs. sharp books pricing rust).
2. **H-020 (Candidate 1) — Fed-Blackout Dovish Drift** — Zero-cost daily macro test with hard, quantitative drop-dead criteria, despite questionable behavioral mechanics.
3. **H-023 (Candidate 4) — Ring-Night Narrative Premium** — Cheap and immediately testable via existing game-pull code, but dinged by flawed underlying premise details (Boston, not NYK, is raising a banner).
4. **H-022 (Candidate 3) — Kalshi-vs-PMUS NBA Champion Futures** — Sound cross-venue premise crippled by dependencies on unbuilt infrastructure for a single, low-sample snapshot.
5. **H-021 (Candidate 2) — H-005 Replication on October CPI** — Near-duplicate of a freshly rejected hypothesis, re-testing the identical disproven direction with low informational edge.

---

### The TWO Strongest

* **H-024 (WS Game 1 Rest-vs-Rust):** Highly plausible behavioral bias with an operational zero-marginal-lift test nested directly into the active H-019 infrastructure.
* **H-020 (Fed-Blackout Dovish Drift):** Cleanest test design and zero marginal collection cost, offering a direct, quantifiable kill switch against CME institutional benchmarks.

---
Triage note (cron): H-023's ring-night premise had a factual wobble (Flash: Boston is the defending champion raising the banner, not NYK — catalysts.md listed "Knicks championship ring night"; verify before recycling). H-021 killed as a near-dupe of freshly-rejected H-005. H-022 lost on unbuilt S-010 dependency + N=3 noise.

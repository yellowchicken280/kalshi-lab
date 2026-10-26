# Flash triage — 2026-10-26

## Prompt

Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade.
Rank them best-first with one-line reasons and name the TWO strongest.

Context: Kalshi portfolio ~$265 (5% cap ~$13.29 max loss per position); Kalshi taker fee = ceil(0.07*C*P*(1-P)) cents per contract. Existing ledger already covers: Senate control vs seats ladder (H-027), House control vs PMUS (H-028), House buckets vs PMUS thresholds (H-039), Senate seats ladder internal sum (H-036), Senate cross-venue sum (H-040), WS series cross-venue level (H-032) and move size (H-038), WS game moneylines vs books (H-019, quota-blocked), NFL moneylines Kalshi vs Gamma (H-034, REJECTED 2026-10-26 at 0.32c mean dev), weather ladder mean bias (H-004), festival drift in awards (H-003, flat at LFF), December FOMC overreaction (H-033, PROPOSED). Do not duplicate these.

CANDIDATE A — House control vs House seats implied majority (Kalshi-internal).
Hypothesis: |P_D(control) − P(R seats ≤217 from KXRHOUSESEATS-27 buckets)| ≥ 2c persistently, daily Oct 27–Nov 2 (election Nov 3).
Mechanism: the control market and the seats buckets are quoted by different maker sets on the same venue; nobody enforces the distribution→binary consistency (P(D majority) is exactly P(R≤217)); retail control flow moves the binary while bucket makers quote the distribution.
Test: daily ~9am PT Oct 27–Nov 2: implied = sum of bucket mids entirely ≤217 (Below 193 through 213-217); dev = CONTROLH-2026-D mid − implied. Metric mean |dev|. Predicts ≥2c. REJECT if ≤1c. Free (Kalshi only).
Counterparty: the control book's retail flow / bucket makers. Why-it-survives: same-venue cross-book consistency is unmeasured; the two books have different maker sets and no arbitrage link forces convergence except by trading both sides. Economics: day-0 spot check today: control D ~90.0–90.35 vs implied 84.0 → gap ~6.0–6.35c (conventions to reconcile at collection — the control mid convention needs verification before the first read counts). At the $13.29 cap on a ~90c leg (~14 contracts), a 2c gap ≈ $0.28/trade, a 6c gap ≈ $0.89/trade; rapid resolution Nov 3.
Falsification: if the gap is a convention artifact (mid definitions differ between the books), the first read kills it — the test must reconcile conventions on day 1.

CANDIDATE B — WS series legs vs game-implied series probability (Kalshi-internal).
Hypothesis: |series leg mid − game-implied series win prob| ≥ 2c systematically across game-days Oct 27–31 (WS G3–G7, MIL leads 2-0).
Mechanism: series legs reprice on game outcomes via retail flow; game markets reprice continuously on matchup info; the series leg lags the game-implied probability because series makers quote the leg, not the model.
Test: each morning Oct 27–31 (after each game): compute series win prob from that day's remaining-game moneylines (game win probs from KXMLBGAME mids, independence across remaining games, series state from final scores) vs the KXMLB-26 series leg mid. Metric mean |dev| over ~5 game-days × 2 teams. Predicts ≥2c. REJECT if ≤1c. Free (Kalshi only).
Counterparty: series-leg retail flow. Why-it-survives: computing series prob from game legs requires wiring two Kalshi books together; series makers quote on flow, not on the game-implied model. Economics: series legs 1c spreads; a 2c gap ≈ $0.28/trade on an 84c leg (~14 contracts) to ~$1.66/trade on a 16c leg (~83 contracts) at the $13.29 cap.

CANDIDATE C — Weather ladder width vs Open-Meteo ensemble (feeds proposed source S-028).
Hypothesis: Kalshi KXHIGH* ladder-implied sigma differs systematically from the Open-Meteo ensemble sigma by ≥1°F, daily Oct 27–Nov 9.
Mechanism: retail weather money bets point outcomes ("will it hit 70?"), not distribution width; ladder makers quote the mean well but misprice the tails/width; the ensemble (50+ members) prices width correctly.
Test: daily ~9am PT Oct 27–Nov 9: ladder-implied sigma from two-sided legs (probability-weighted std) vs ensemble sigma for NYC/CHI/LAX settlement stations. Metric mean (ladder σ − ensemble σ). Predicts |mean| ≥1°F. REJECT if |mean| ≤0.5°F. Free (Kalshi + Open-Meteo keyless).
Counterparty: weather retail. Why-it-survives: width is unmeasured (the existing H-004 tests the ladder MEAN only); ensemble data is public but unwired into any trading screen. Economics: honest weakness — ATM weather legs trade 1–2c spreads and books are thin (the H-004 completeness gate fails ~1/3 of city-days), so a 1°F width gap moves ATM-adjacent legs only ~1–2c, marginal vs fees; needs ≥2c leg-level gaps to clear fees; capacity ~$0.20–0.50/trade if it clears. Measurement-first candidate.

CANDIDATE D — Oscars Best Picture: Kalshi vs Gamma, top legs only.
Hypothesis: mean |Kalshi mid − Gamma mid| ≥ 2c on top-5 Best Picture legs, daily Oct 27–Nov 4 (Tokyo festival window).
Mechanism: awards books are thin/retail on both venues with different maker sets; favorites get professional attention on Gamma (global) vs retail on Kalshi; nobody enforces cross-venue awards parity (not fungible).
Test: daily ~9am PT Oct 27–Nov 4: top-5 Kalshi KXOSCARPIC-27 legs (by mid) vs matched Gamma legs (Gamma Oscars event slug to verify on day 1, fail cleanly if unresolvable — the H-031 discipline). Metric mean |dev|. Predicts ≥2c. REJECT if ≤1c. Free (Kalshi + Gamma keyless). GoldDerby consensus (proposed source S-031) breaks ties when the venues disagree.
Counterparty: the other venue's awards makers. Why-it-survives: awards markets are too small for cross-venue arbitrage; the existing H-003 showed Kalshi longshots unquoted (1c ask walls, no bids) — hence the top-5-only restriction to quoted legs. Economics: favorite legs 15–30c, 1–2c spreads; a 2c gap ≈ $0.50–1.06/trade at the $13.29 cap (e.g., 25c leg: ~53 contracts × 2c).

CANDIDATE E — WS games: Kalshi vs Gamma game moneylines (free).
Hypothesis: mean |Kalshi mid − Gamma mid| ≥ 1.5c on World Series game moneylines, pre-game reads G3–G7 (Oct 26–31).
Mechanism: WS game markets are thinner than NFL (the H-034 NFL sample rejected segmentation at 0.32c, but that was the most liquid sample); game-day flow differs across venues; contracts are not fungible.
Test: pre-game reads for G3–G7: dev per leg (Kalshi KXMLBGAME mid − Gamma per-game main-market mid; Gamma slug pattern nfl-style, mlb-{away}-{home}-{date}, verified per game). Metric mean |dev| over ~5 games × 2 legs. Predicts ≥1.5c. REJECT if ≤0.5c. Free (Kalshi + Gamma keyless).
Counterparty: the other venue's game book. Why-it-survives: championship-game markets are marquee but thinner than NFL weeklies, and the H-034 null does not extend to them without testing. Economics: game legs liquid at 1c spreads during the WS; a 1.5c gap ≈ $0.50–1.50/trade at the $13.29 cap.
Caveat: Gamma prices are last-trade, not BBOs (the S-029 CLOB depth check is unresolved — CLOB rejects Gamma token IDs); if gaps appear, depth verification is the follow-up, not the claim. Timing caveat: the morning run lands ~8–9h before evening first pitches, not ~3h — same deviation as H-034 day-2, disclosed upfront.

## Response (gemini-3.8-flash, thinking low; second run, full capture — first run's tail matched: A 22/30, B 18/30, winners A + B)

### 1. Adversarial Red-Team Critique (Model-Error View)

*   **Candidate A (House Control vs. Seats Majority):** The market is not mispricing; you are comparing fundamentally non-equivalent payout structures. The seats market resolves strictly on the count of formal Republican seats ($\le 217$), whereas House "Control" incorporates conditional edge-case rules regarding vacancies, independent caucus affiliations, Speaker-vote coalitions, and house rules definitions at convening. Furthermore, a 6¢ delta in non-fungible multi-bucket sums is almost certainly an aggregation of wide bid-ask crossing costs: summing 5–6 bucket mids aggregates half-spread rounding artifacts and maker inventory skew.
*   **Candidate B (WS Series Legs vs. Game Moneylines):** The game-implied tree calculation assumes game-by-game independence ($p_{G_{i+1}} \perp p_{G_i}$), which is mathematically false in playoff baseball. Momentum, bullpen depletion/leverage, rotation order adjustments, and weather dynamics mean game probabilities are non-stationary and serially dependent. Series makers are pricing an integrated path dependency; your naive Bernoulli tree is the broken model.
*   **Candidate C (Weather Ladder Width vs. Open-Meteo Ensemble):** Numerical Weather Prediction (NWP) raw ensemble spreads are well-documented to suffer from under-dispersion or structural variance miscalibration relative to single-station ASOS ground thermometers (which Kalshi uses for settlement). The weather makers likely use calibrated post-processed MOS (Model Output Statistics) or empirical distributions. A divergence in $\sigma$ reflects raw-NWP bias, not maker mispricing.
*   **Candidate D (Oscars: Kalshi vs. Gamma):** Comparing Gamma last-traded price against Kalshi BBO mid in illiquid, 6-month-dated awards markets is a phantom signal. A Gamma "last trade" might have printed 72 hours prior on zero depth. If you attempt to cross, the real order book either does not exist or carries a 5–10¢ spread.
*   **Candidate E (WS Games: Kalshi vs. Gamma):** The NFL test (H-034) already established that sports moneylines converge tightly ($0.32¢$ mean dev). World Series games are nationally televised marquee events heavily bound to real-time global sportsbook feeds (Pinnacle/Circa). Moreover, pulling reads 8–9 hours before pitch guarantees that you are comparing stale morning quotes on one venue against early flow on another, not structural segmentation.

---

### 2. Candidate Evaluation Scores (1 to 5 Scale)

| Metric | Cand A (House Internal) | Cand B (WS Series Model) | Cand C (Weather Sigma) | Cand D (Oscars Cross-Venue) | Cand E (WS Game Moneylines) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **(a) Mechanism Plausibility** | 4 | 3 | 3 | 2 | 2 |
| **(b) Falsifiability** | 5 | 4 | 4 | 3 | 5 |
| **(c) Novelty vs. Ledger** | 4 | 4 | 4 | 4 | 2 |
| **(d) Expected Edge / Effort**| 4 | 3 | 2 | 2 | 1 |
| **(e) Viability (Net of Fees)** | 4 | 2 | 1 | 1 | 1 |
| **(f) Meatiness ($13.29 Cap)** | 4 | 3 | 1 | 2 | 2 |
| **Total Score** | **25** | **19** | **15** | **14** | **13** |

---

### 3. Detailed Scores & Operational Breakdown

#### Candidate A: House Control vs. Seats Implied (Kalshi-Internal)
*   **(a) Mechanism (4):** Plausible. Kalshi does not offer native basket-execution tools. Retail herds into the binary "Control" contract, while market makers warehouse risk across individual seats buckets. Structural divergence between single-outcome retail flow and fragmented distribution books is standard.
*   **(b) Falsifiability (5):** Definitive. If the gap is pure convention mismatch or vanishes when crossing actual executable bid-asks (rather than synthetic mids), it dies on Day 1.
*   **(c) Novelty (4):** Distinct from H-028 (cross-venue vs. PMUS) and H-039 (buckets vs. thresholds); this is a pure single-venue internal static-arbitrage test.
*   **(d) Edge / Effort (4):** High. Free Kalshi API reads on a single screen; immediate 6¢ observed discrepancy to test against fee hurdles.
*   **(e) Viability (4):** Net positive edge. A 6¢ mid gap allows crossing a 1–2¢ spread on the binary control and surviving taker fees ($\approx 0.63¢$ at 90¢ leg: $\lceil 0.07 \times 1 \times 0.90 \times 0.10 \rceil = 1¢$). 
*   **(f) Meatiness (4):** At the $13.29 cap on an 85–90¢ contract, absolute returns are modest ($\approx \$0.50-\$0.90$), but resolution is imminent (Nov 3).

#### Candidate B: WS Series Legs vs. Game-Implied (Kalshi-Internal)
*   **(a) Mechanism (3):** Plausible retail lag, but undermined by path-dependent pitching/bullpen dynamics not captured in static game moneylines.
*   **(b) Falsifiability (4):** Clean daily verification, though small sample space (maximum 5 games remaining, series could end in 2).
*   **(c) Novelty (4):** New relative to H-032 (cross-venue level) and H-038 (move size); tests intra-venue derivative pricing.
*   **(d) Edge / Effort (3):** Moderate setup complexity (conditional series-tree scripting) for a series that might only last 48–72 more hours.
*   **(e) Viability (2):** Taker fees on both sides plus crossing bid-ask spreads on multi-game legs chew up most of a 2¢ modeled deviation.
*   **(f) Meatiness (3):** Fast-resolving catalyst (Oct 31 max), clean 1¢ spreads on series markets.

#### Candidate C: Weather Ladder Width vs. Open-Meteo Ensemble
*   **(a) Mechanism (3):** Plausible that retail ignores second-moment distribution risks, but model risk is high (raw ensembles are systematically uncalibrated vs. ASOS ground sensors).
*   **(b) Falsifiability (4):** Mathematically clear test, but settlement relies on synthetic variance calculation rather than direct executable quotes.
*   **(c) Novelty (4):** Expands H-004 from first-moment (mean) to second-moment (sigma).
*   **(d) Edge / Effort (2):** Requires pulling large ensemble JSON payloads to find edge in illiquid, 1–2¢-wide order books.
*   **(e) Viability (1):** Poor. Converting a 1°F distribution variance into an actionable, fee-beating mispricing across thin ladder rungs rarely yields net taker edge after fees.
*   **(f) Meatiness (1):** Sub-dollar returns per trade; execution capacity constrained by the chronic thinness identified in H-004.

#### Candidate D: Oscars Best Picture (Kalshi vs. Gamma)
*   **(a) Mechanism (2):** Flawed. Stale last-traded Gamma prices do not indicate exploitable retail vs. professional divergence.
*   **(b) Falsifiability (3):** Fragile. Dependent on Gamma order book depth resolution (S-029 is still unresolved).
*   **(c) Novelty (4):** Differentiates from H-003 by testing cross-venue pricing rather than festival drift.
*   **(d) Edge / Effort (2):** Requires custom scrapers for a low-confidence, illiquid pair.
*   **(e) Viability (1):** Non-fungible assets with multi-cent bid-ask spreads and unverified liquidity render theoretical 2¢ mid-market gaps unexecutable.
*   **(f) Meatiness (2):** Far-dated resolution (March 2027), locking up capital for negligible nominal yield at the $13.29 cap.

#### Candidate E: WS Games (Kalshi vs. Gamma Moneylines)
*   **(a) Mechanism (2):** Unlikely. H-034 proved that sports moneylines are tightly tied to global sportsbooks ($0.32¢$ dev). World Series games have massive global pricing anchors; structural cross-venue dislocation is improbable.
*   **(b) Falsifiability (5):** Immediate and binary; test will easily confirm or reject within 3 days.
*   **(c) Novelty (2):** Weak. Retread of H-034 on baseball instead of football.
*   **(d) Edge / Effort (1):** Poor return on time; checking prices 8 hours early introduces noise rather than edge.
*   **(e) Viability (1):** Dead on arrival. If the delta is $\le 0.5¢$ (as H-034 suggests), it cannot clear Kalshi's taker fee structure plus Gamma execution friction.
*   **(f) Meatiness (2):** High liquidity, but near-zero expected alpha.

---

### 4. Ranked Hypotheses & The Two Strongest

1.  **CANDIDATE A (House Control vs. Seats Majority):** Immediate, high-probability internal structural dislocation with an actionable 6¢ spread, imminent election resolution, and no cross-venue execution friction.
2.  **CANDIDATE B (WS Series Legs vs. Game-Implied Probability):** Tight internal execution mechanics and imminent catalyst, though path-dependent baseball dynamics create model risk.
3.  **CANDIDATE C (Weather Ladder Width vs. Ensemble):** Scientifically sound concept, but severely hampered by illiquid bucket execution and raw ensemble calibration errors.
4.  **CANDIDATE D (Oscars Top Legs Kalshi vs. Gamma):** Illiquid books, stale Gamma last-trade prints, and distant settlement make this untradable capital lockup.
5.  **CANDIDATE E (WS Games Kalshi vs. Gamma):** Essentially a duplicate of the rejected H-034 hypothesis; marquee game moneylines are globally arbitraged to sportsbooks.

### The TWO Strongest Hypotheses
*   **Candidate A** (Highest structural edge, actionable gap $> 2¢$, resolves in days).
*   **Candidate B** (Actionable within-venue pricing dislocation with an active, high-volume near-term catalyst).

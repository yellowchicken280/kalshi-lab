# Flash triage — 2026-11-13 daily hypothesis run

Model: gemini-3.8-flash, thinking-level low. One call, five pitches (P1–P5).

## Prompt

```
Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only. Rank them best-first with one-line reasons and name the TWO strongest. The five pitches follow:

# Five pitches — 2026-11-13 daily hypothesis run

## P1 — ETH daily ladder vs Deribit ETH IV (M-03 generalization: other crypto ladders)
Mechanism: the BTC daily ladder disagreed with Deribit by 20–40% on weekend closes (H-072/H-078); ETH's daily ladder (KXETHD, $5-step legs, verified listed today via market_find.py) is priced by the same retail flow, and nobody wires Deribit's ETH options IV into a Kalshi ETH screen. If ETH shows the same weekend compression, the calendar artifact generalizes across coins; if ETH tracks Deribit, the BTC split is BTC-specific. Counterparty: ETH ladder retail flow + thin maker set; the other side is the Deribit ETH institutional vol market. Why-it-survives: the Deribit ETH options surface is professional vol pricing that nobody wires into a Kalshi ETH daily binary; the two venues price the same underlying from different data. Economics: ETH ~$1,265 (Nov 13); tail legs ~2–5c at ~$20–50 from spot; spread 1–2c, taker fee ~0.3c; a 5c dev at probationary size (~80 contracts, $2.40 max loss) nets ~$2.00 on a clean move. Catalyst: daily ETH closes. Hard window: Nov 14–20 (7 daily reads), verdict Nov 21. Verdict bar: same as H-072 (|sigma dev| >=20% on >=3 of 7 + >=1 tail leg >=5c from its Deribit-implied probability); REJECT if |sigma dev| <=10% on >=5 of 7. Sample: 7 daily closes. Trade shape: the tail leg >=5c from its Deribit-implied probability, side per the dev, marketable via CA egress (verify crypto category). First read: verify the ETH event close_time from the market object + pull the Deribit ETH ATM IV (S-041 extension, same endpoint, currency ETH). Free (Kalshi + Deribit keyless).

## P2 — Jan Fed cross-venue drift pair (M-08 generalization: other same-outcome pairs)
Mechanism: the Dec Kalshi↔PMUS pair tracks to the cent (H-075, panel mean |gap| 0.86c, verdict REJECT Nov 14) — but the Jan pair is thinner on both venues and has never been screened. If the Jan gap is >=5c on drift days, the cross-venue edge lives on the back month; if Jan also tracks, Fed cross-venue is efficient and M-08 closes. Counterparty: Kalshi Jan retail flow vs PMUS rebate-backed makers. Why-it-survives: nobody wires a PMUS Jan decision price into a daily Kalshi level check; the two venues' Jan books have different maker sets and the Jan book is thinner than Dec. Economics: Kalshi Jan H25 58.5c (spread 1–2c, taker fee ~1.7c); a 5c gap nets ~+2c after spread+fee; probationary ~9 contracts → ~$0.18–0.27 if the gap closes. Settlement screen first (S-039 rules, pair-by-pair). Catalyst: daily drift reads Nov 14–20; Jan meeting Jan 27. Hard window: Nov 14–20, verdict Nov 21. Verdict bar: CONFIRM if mean |gap| >=5c over 5+ reads; REJECT if <=2c (same as H-075). Sample: 7 daily reads. Trade shape: BUY YES Jan H25 if Kalshi sits >=5c below PMUS's Jan hike-implied price (or H0 if above), paired execution via the T-003 harness only. CONFIRMATION STEP: the PMUS Jan event was NOT found by a "January FOMC" index query today (market_find.py, pmus=25,837 mkts) — the entry is QUEUED until the event is confirmed via slug variants + gateway enumeration, deadline Nov 14; if unconfirmed, INCONCLUSIVE (untestable — re-propose at listing), same as H-081. Free.

## P3 — Retail sales print-response (M-01 generalization: jobs/other prints → Dec leg)
Mechanism: CPI moved the Dec leg 81% of the futures move (H-070, marginal); PPI moved it +2.0c on a cooler print (H-082, ratio pending). Retail sales (Tue Nov 17) is the third scheduled data print before the Dec FOMC — if the leg under-responds to a third print, the print-response lag generalizes beyond inflation; if it tracks, the lag is inflation-specific. Counterparty: Fed-book makers pricing off the futures consensus, not the live print. Why-it-survives: same as M-01 — different books, different update speeds; the print and the leg live on different systems. Economics: a lag of 5c+ on Dec H25 (spread 1c, taker fee ~2c at 91c) nets ~2–3c; probationary ~9 contracts → ~$0.20–0.30. Honest weakness: retail sales rarely moves the hike leg >=5pp — the futures-move bar (<5pp = unscored) may leave this a NULL test; the design accepts that (like H-069's trigger). Catalyst: retail sales Tue Nov 17, 08:30 ET; second window FOMC minutes Nov 18. Hard window: Nov 17–19, verdict Nov 20. Verdict bar: same as H-070 (CONFIRM if |ΔKalshi| <50% of |ΔFedWatch| while |ΔFedWatch| >=5pp; REJECT if >=80%). Sample: 2 releases (retail sales + minutes). Trade shape: BUY YES H25 (if sales are hot and the leg hasn't moved) or H0 (if cool), at the ask, spread <=2c, ~9 contracts, marketable via CA egress. Score against the surprise (retail sales consensus vs actual — S-049's method extends to retail sales). Free.

## P4 — 5-day ladder IV-response with a time-scaled benchmark (M-09 generalization; fixes H-076's design flaw)
Mechanism: H-076's literal confirm (−73.7% on day 5) is horizon-contaminated — the benchmark is the full 5-day move while the ladder closes in 4.9h; horizon-corrected the dev is +30.0% (wide, not compressed). The real question is whether the 5-day ladder's sigma responds to Deribit IV moves when the benchmark is time-scaled to the REMAINING horizon. The next 5-day ladder (lists ~Nov 14, closes ~Nov 19) is the clean test. Counterparty: the 5-day ladder's makers, who reprice off the index/realized vol, not the IV surface. Why-it-survives: nobody wires a time-scaled Deribit IV into a 5-day Kalshi ladder screen; H-076's flaw was the benchmark, not the venue pair. Economics: 5-day tail legs ~2–5c, spread 1–2c, taker fee ~0.3c; a 5c dev at probationary size (~80 contracts) nets ~$2.00. Catalyst: the Nov 19 close + daily IV moves. Hard window: Nov 14–19 (5 daily reads), verdict Nov 20. Verdict bar: |sigma dev| >=20% (horizon-corrected) on >=3 of 5 reads AND >=1 tail leg >=5c from its Deribit-implied probability; REJECT if <=10% on >=3 of 5. Sample: 5 daily reads. Trade shape: the tail leg >=5c from its Deribit-implied probability (horizon-corrected), side per the dev, marketable via CA egress. First read: verify the new 5-day event's close_time + list the $500-step legs. Free.

## P5 — Deribit weekend IV benchmark-side test (M-03 generalization: benchmark side)
Mechanism: H-072's weekend devs (−35.6%, −39.5%) assume Deribit's ATM IV is the right benchmark on weekends. But Deribit's own short-dated IV crushed into the weekend (19.43% Nov 7 vs 34–42% weekdays) — if the Deribit IV term structure itself has a weekend calendar effect (theta/realized-vol), the ladder's weekend "compression" is benchmark error, not ladder mispricing. This test measures the benchmark's own weekend behavior and adjudicates T-017's basis risk in writing. Counterparty: n/a (validation-track). Why-it-survives: adjudicates the one substantive Argon EXIT reason on T-017; nobody has measured the Deribit-side weekend IV pattern. Economics: n/a (validation-track); its value is the T-017 basis-risk answer. Catalyst: the Nov 14–15 weekend + the Nov 7–8 weekend on file. Hard window: Nov 14–16 (retrospective panel + 1 live weekend), verdict Nov 17. Verdict bar: CONFIRM (benchmark-side artifact) if Deribit's weekend ATM IV is >=10pp below the adjacent weekday IV on >=2 of 3 weekends AND the ladder's weekend dev tracks the IV crush 1:1; REJECT if Deribit IV shows no weekend pattern (the ladder's compression is real). Sample: 3 weekends. Design: pull Deribit ATM IV for the expiry after each close (Fri/Sat/Sun/Mon) for 3 weekends; compare the weekend IV drop to the ladder's sigma dev. Free (S-041 Deribit, retrospective + 1 live pull).

```

## Response

Here is the red-team evaluation, assumption-of-efficiency analysis, structured scoring, and final ranking for the five candidate pitches.

---

### Red-Team Analysis & Model-Error Challenge (Market Efficiency First)

*   **P1 (ETH daily ladder vs Deribit ETH IV):** The apparent deviation is almost certainly a mapping error. Deribit IV prices continuous geometric Brownian motion with jump-diffusion on a 24/7 continuous order book, while Kalshi's ETH daily ladder closes at a discrete timestamp subject to exchange settlement mechanics (CF Benchmarks index weighting). Furthermore, $5-step tail legs trading at 2–5c carry massive bid-ask frictional drag (1–2c on a 3c contract is 33–66% friction). The retail flow isn't "dumb"; market makers widen quotes on the tails because tail gamma risk near expiration is unhedgeable on a thin binary book.
*   **P2 (Jan Fed cross-venue drift pair):** If H-075 already rejected the Dec gap at 0.86c, the back-month "edge" is pure phantom liquidity. The Jan PMUS contract has not even been located in the query space (`pmus=25,837 mkts` yielded no index hits). The observed price gap on back months simply reflects stale quotes in non-clearing books with wide spreads (Kalshi Jan 58.5c with 1–2c spread + 1.7c taker fee eats 3.7c of any nominal 5c gap). Arbitrageurs aren't wiring the pair because capital locks up for 2+ months to capture sub-fee margins.
*   **P3 (Retail sales print-response):** Retail sales has an order-of-magnitude lower beta to FOMC policy rates than CPI or NFP. The proposer's model error is assuming FedWatch futures under-reaction represents a tradable Kalshi lag. Fed funds futures reprice in milliseconds via algorithmic market makers; Kalshi Fed contracts have 1–2c spreads and ~2c taker fees at high-probability legs (91c). By the time retail sales posts, any moves under 5pp are within noise. Attempting to lift the ask leaves the trader immediately adverse-selected by faster latency pipes.
*   **P4 (5-day ladder IV-response with time-scaling):** The proposer admits H-076 was a methodology failure (horizon contamination). The "fix" still suffers from structural model error: a 5-day discrete binary ladder does not scale with standard $\sqrt{t}$ Black-Scholes diffusion due to weekend/overnight liquidity dynamics and the term structure of volatility. Repricing off realized drift instead of Deribit ATM IV is often the *rational* maker strategy during low-volatility regimes.
*   **P5 (Deribit weekend IV benchmark-side test):** This is a meta-test addressing the proposer's own confirmation bias. The "mispricing" found in H-072 was simply failure to account for the weekend theta crush and low weekend realized vol in crypto spot markets. Deribit options market makers routinely mark down 24–48h weekend IV because realized intraday volatility drops precipitously. The proposer mistook standard market maker calendar term-structure handling for a Kalshi market dislocation.

---

### Structured Rubric Scoring (1 to 5 scale)

| Pitch | (a) Mechanism Plausibility | (b) Falsifiability | (c) Novelty | (d) Expected Edge / Effort | (e) Viability (Post-Fee) | (f) Meatiness (Capacity & Catalyst) | (g) Executability | **Total Score** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **P1** | 3 | 4 | 3 | 3 | 2 | 2 | 3 | **20** |
| **P2** | 2 | 2 | 3 | 1 | 1 | 2 | 1 | **12** |
| **P3** | 3 | 3 | 3 | 2 | 2 | 3 | 3 | **19** |
| **P4** | 3 | 4 | 3 | 3 | 2 | 2 | 3 | **20** |
| **P5** | 5 | 5 | 4 | 5 | N/A* (4) | 3 | 5 | **31** |

*\*P5 scored 4 on viability as an analytical diagnostic/risk-mitigation asset directly protecting trading capital on T-017.*

---

### Ranked Evaluation & Critical Summaries

1.  **P5 — Deribit weekend IV benchmark-side test (Score: 31/35)**
    *   *One-line reason:* Essential calibration hygiene that diagnoses whether prior "alpha" was an artifact of baseline calendar crush, settling basis risk on active strategies before deploying capital.
2.  **P4 — 5-day ladder IV-response with a time-scaled benchmark (Score: 20/35)**
    *   *One-line reason:* Clean, falsifiable bug-fix to H-076 that tests multi-day binary implied vol against time-decayed Deribit surfaces, though fee drag on tail legs remains brutal.
3.  **P1 — ETH daily ladder vs Deribit ETH IV (Score: 20/35)**
    *   *One-line reason:* Straightforward cross-asset check of H-072 on ETH, but severely bottlenecked by wide percentage spreads and low-dollar probationary capacity on tail strikes.
4.  **P3 — Retail sales print-response (Score: 19/35)**
    *   *One-line reason:* The macro signal rarely crosses the 5pp FedWatch hurdle to trigger meaningful re-pricing, making it an unrewarding null test plagued by heavy 91c taker fees.
5.  **P2 — Jan Fed cross-venue drift pair (Score: 12/35)**
    *   *One-line reason:* Unexecutable phantom arb: the PMUS contract is unlisted/unfound, capital locks up for two months, and fees instantly swallow the theoretical gap.

---

### The TWO Strongest Pitches

1.  **P5 (Deribit weekend IV benchmark-side test):** The highest-value proposal because it red-teams the internal stack itself. Proving that short-dated Deribit IV systematically collapses over weekends eliminates false-positive mispricing signals across all crypto ladder strategies (M-03).
2.  **P4 (5-day ladder IV-response with time-scaled benchmark):** The strongest live trade proposal. It corrects a mathematically invalid test (H-076), establishes a clean horizon-scaled continuous benchmark, and has an immediate, well-defined hard testing window (Nov 14–19).


## Outcome

- Winners: P5 (31/35) → H-086; P4 (20/35) → H-087. P1 tied P4 at 20/35 (ranked 3rd on the one-line reason — tail-leg fee drag).
- Losers: P1 ETH daily ladder vs Deribit ETH IV (20/35, 3rd); P3 retail sales print-response (19/35, 4th); P2 Jan Fed cross-venue pair (12/35, 5th — PMUS Jan event unlocated).

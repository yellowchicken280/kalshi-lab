# 2027-01-01 brainstorm triage (Hydrogen)

## Prompt
Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility, (b) falsifiability, (c) novelty vs existing ledger, (d) expected edge per unit collection effort, (e) viability after fees with persistent counterparty, (f) meatiness/capacity/dollars at 5% position + near catalyst, (g) executability at named leg/spread/fee. Rank best-first, one-line reasons, name TWO strongest. Context: PMUS 70% API rebate ended Dec 31 2026; fees now unrebated ~0.07*p*(1-p). Ledger already has many Fed mirror-leg (Jun/Mar/Apr nochng), sports news panels (NHL/EPL/NBA/bowls through Jan 2), CPI T-024 thesis. Dead: sums, attention families.

P1 Dec CPI (Jan 13 print) PMUS gt-0.1% YES 50/51 (cpic-uscpi-dec-mom-2027-01-13-gtneg0pt1pct), gt0.0 9/10, gt0.1 1/2. Cleveland Fed nowcast headline MoM +0.0048%, core +0.2407% (unchanged Dec 30-31). Ladder-implied mu ~-0.10% (anomaly screen b_cpi_mu -0.149pp vs nowcast). Mechanism M-06 mu anchoring: ladder marks off stale consensus template, nowcast moved. Counterparty: PMUS/Kalshi CPI MM template + retail anchoring on last print. Why survives: nobody wires nowcast to ladder mu daily. Economics: BUY YES ask 51c spread1 fee1.75c; if fair 60c net +7.25c, size 4 probationary ~+$0.29, capacity deep (16k ask). Catalyst Jan 13 CPI, hard window Jan1-13 verdict Jan14, sample daily reads + print. Pre-arm: dev >=5c net persisting Jan 6 with nowcast unchanged. Red-team self: nowcast headline near 0 with core 0.24 implies huge energy drag that may reverse in final data; market may price seasonal/rounding the nowcast misses.

P2 Mar FOMC nochng vs ZQ bucket: PMUS rdc-usfed-fomc-2027-03-17-nochng 22/23, hike25 73/74 (Jan1 read). ZQ strip Dec31 close: Mar27 buckets 4.00-4.25 2.0 / 4.25-4.50 25.7 / 4.50-4.75 72.3. Nochng fair proxy 25.7 vs ask23. Mechanism M-10 leg-vs-bucket: nochng mirror marked off hike template, bucket mass in hold-then-hold path underpriced. Counterparty: PMUS Mar MM. Why survives: ZQ bucket decomposition nobody wires to mirror leg. Economics BUY YES ask23 spread1 fee1.24c net +1.46c vs bucket fair, size 10 probationary ~+$0.15. Catalysts JOLTS Jan5/payrolls Jan8/CPI Jan13, window Jan1-13 verdict Jan14. Pre-arm dev>=2c net on fresh ZQ close Jan5. Self red-team: bucket != nochng exactly (Jan cut + Mar hike lands in same bucket, ~2pp mass), gap may be definitional.

P3 Jan FOMC nochng vs ZQ hold: PMUS Jan nochng 8/9, hike25 90/91; ZQ Jan27 hold 10.4 / hike25 89.6 (Dec31 close). BUY nochng ask9 fee0.57c net +0.83c vs ZQ. Mechanism M-10 Jan tenor untested slot. Counterparty PMUS Jan MM rounding tail mass into hike leg. Economics size 27 probationary ~+$0.22 if fair. Catalyst Jan13 CPI, window Jan1-14 verdict Jan15 (FOMC Jan27 final). Pre-arm dev>=1.5c net fresh strip. Self: ZQ strip 1 day stale, hike50/cut tails eat the gap (mids sum 99).

P4 Claims Jan 7 -> Mar nochng mirror lag: PMUS Mar nochng 22/23 baseline Jan1; Jan7 jobless claims uncovered catalyst (JOLTS Jan5 H-227 Jun, payrolls Jan8 H-230 Jun). Hypothesis claims surprise moves Mar hike25 >=2c, nochng pass-through <60% close, converge Jan9. Mechanism M-05 mirror lag Tier-2 print Mar tenor. Counterparty PMUS MM refreshes flow leg first. Economics trigger dev>=2.5c gross ask spread<=2 fee~1.2c net>0 size10. Window Jan7-9 verdict Jan10. Self: Tier-2 claims rarely moves Mar 2c, INCONCLUSIVE modal; mirror family crowded.

P5 BTC 5-day vol compression fade: anomaly screen FLAG c_btc_5day -73.7% vs bar, NOTE tail richness 27.04c (H-076). Hypothesis PMUS/Kalshi BTC weekly wing tails price rich vs Deribit IV after holiday vol crush; fade wing YES via NO when Jan2 weekly lists, dev>=3c gross. Mechanism M-04 tail richness holiday slot. Counterparty retail lottery tail buyers. Economics fee at 10c ~0.63c, size 20, ~+$0.40 at 2c net. Window Jan2-9 verdict Jan10, sample daily wing reads vs Deribit. Self: exact wing leg not yet read live, executability unproven, BTC family confirm rate only 6% (36 closed).

## Response
### Red-Team & Scoring (1–5)

**P1: Dec CPI (`gt-0.1%` YES 50/51 vs Cleveland Fed nowcast)**
* **Efficient-market / model-error argument:** Cleveland Fed's daily nowcast is a mechanical, gasoline-heavy tracker that frequently misses BLS seasonal-adjustment quirks, end-of-month energy reversals, and rounding. With core at +0.24% and headline at ~0.00%, the nowcast implies a massive ~-0.24pp energy/food drag; the market ladder (mu ~ -0.10%) is likely pricing consensus/seasonal adjustments that the naive nowcast misses.
* **Scores:** (a) 4 | (b) 5 | (c) 3 | (d) 4 | (e) 4 | (f) 5 | (g) 5

**P2: Mar FOMC `nochng` (22/23) vs ZQ 4.25–4.50 bucket (25.7%)**
* **Efficient-market / model-error argument:** A ZQ bucket is not identical to a "no change" event (e.g., Jan cut + Mar hike lands in 4.25–4.50, ~2pp mass), and ZQ futures embed term/risk premia and convexity adjustments. A +1.46c net gap after the 1.24c unrebated fee sits well within definitional basis and ZQ-to-PMUS noise.
* **Scores:** (a) 3 | (b) 4 | (c) 2 | (d) 2 | (e) 2 | (f) 3 | (g) 4

**P5: BTC 5-day vol compression fade (unlisted Jan 2 weekly wing)**
* **Efficient-market / model-error argument:** No live leg is listed or read yet. Deribit IV underprices binary settlement-index basis and weekend event risk, and the BTC family's 6% confirm rate (36 closed) strongly indicates that apparent wing richness is almost always model error or unexecutable.
* **Scores:** (a) 2 | (b) 3 | (c) 4 | (d) 2 | (e) 3 | (f) 3 | (g) 1

**P3: Jan FOMC `nochng` (8/9) vs ZQ hold (10.4%)**
* **Efficient-market / model-error argument:** ZQ strip is 1 day stale (Dec 31 close vs Jan 1 read) and its 2-state hold/hike25 decomposition ignores cut/hike50 tails. The +0.83c net edge is smaller than the 1c bid-ask spread and disappears under basis/staleness noise.
* **Scores:** (a) 2 | (b) 4 | (c) 2 | (d) 1 | (e) 2 | (f) 2 | (g) 4

**P4: Claims Jan 7 -> Mar `nochng` mirror lag**
* **Efficient-market / model-error argument:** Initial jobless claims is a Tier-2 weekly print that rarely moves a 2.5-month-out FOMC contract by >=2c; if it does, <60% pass-through on `nochng` can reflect legitimate tail-mass repricing rather than MM lag, making INCONCLUSIVE the modal outcome in an already crowded Fed mirror-leg family.
* **Scores:** (a) 2 | (b) 3 | (c) 1 | (d) 1 | (e) 2 | (f) 2 | (g) 3

---

### Ranking (Best-First)
1. **P1** — Only candidate with a fat net edge (+7.25c) that comfortably clears unrebated fees on a deep (16k ask), named leg with a hard Jan 13 catalyst.
2. **P2** — Executable with near-term macro catalysts, though the +1.46c net edge is thin and partially explained by ZQ bucket-vs-event basis.
3. **P5** — Novelty and low fee at 10c, but fatally handicapped by an unlisted leg and a 6% historical BTC family confirm rate.
4. **P3** — +0.83c net edge is inside the 1c spread and ZQ staleness/tail-rounding noise.
5. **P4** — Crowded Fed mirror-leg family with a Tier-2 catalyst unlikely to fire the >=2c trigger.

**Two Strongest:** **P1** and **P2**.

# Evening brainstorm triage 2026-12-21 (Hydrogen)

## Prompt
Red-team these candidate prediction-market hypotheses (evening run Dec 21, 2026; PMUS 70% API taker rebate through Dec 31, net fee coeff 0.02085 vs Kalshi 0.07). Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. Score each 1-5 on: (a) mechanism plausibility, (b) falsifiability, (c) novelty vs existing ledger, (d) expected edge per unit effort, (e) viability after fees, (f) meatiness (capacity/dollars at probationary cap, catalyst closeness), (g) executability at named leg/spread/fee. Rank best-first, one-line reasons, name the strongest ONE (we need 1 more today to reach 4; morning entered H-183 core CPI T0.3 tail, H-184 PMUS Mar Monday lag, H-185 Mar H26 tail QUEUED).

Context books evening Dec 21: Kalshi Jan H25 84/85, Mar 62/63, Apr 23/24, Jan H0 15/16, Mar H0 34/35, Apr H0 64/65. PMUS Jan hike25 83/84, Mar 60/61, Apr 25/26, Jan nochng 14/15 (depth 31k/32k), Mar nochng 35/36, Apr nochng 63/64. ZQ Dec 18 close: Jan hike 85.0/hold 15.0, Mar direct 71.9, Apr bucket 19.6. Catalysts: consumer confidence Dec 22, quadruple print Dec 23 8:30 ET (PCE+GDP3rd+durables+claims) + home sales 10:00, FOMC minutes Dec 30, claims Dec 31. Already covered: Dec23->PMUS Jan/Mar/Apr hike25 (H-181/174/176), minutes->PMUS Apr hike25 (H-178) + Kalshi Jan/Mar (H-168/164), claims Dec31->PMUS Apr (H-180), PMUS Apr rich fade (H-173/T-025 gate-blocked). Morning triage losers (do not recycle): confidence Dec22->PMUS Apr, home sales->PMUS Mar, quadruple claims attribution validation.

P1. PMUS Jan nochng mirror-leg lag on Dec 23 quadruple print (contingent, PMUS). Mechanism M-01 print-response, untested nochng-mirror slot: PMUS MM updates flagship hike25 off ZQ/Kalshi but nochng book (14/15) is quoted off a static template; if hike25 mid moves >=3c on the print and nochng mid moves <50% of the mirror move, sum hike25+nochng deviates >=2c from ~98-99 baseline. Counterparty: PMUS nochng MM / yield buyers. Why-survives: nobody wires the mirror sum intraday; depth 31k. Economics: trigger-only; e.g. hawkish +4c hike25, nochng stale: BUY NO ask 86c (100-14 bid), fair ~89c, net +2.75c after 0.25c rebated fee, size 3 probationary (~$2.58) = +$0.08; dovish mirror BUY YES ask 15c. Factor fed-jan-2027 shared with H-181, bucket cap binds, trade only on sum deviation. Hard window Dec 23-26, verdict Dec 27. Pre-arm: trigger + >=50% catch-up by Dec 24 close.
P2. PMUS Apr nochng level cheap: ask 64c vs Kalshi Apr H0 64/65 mid 64.5, catalysts Dec 23 + minutes Dec 30. Counterparty PMUS Apr MM. Economics: edge +0.5c vs Kalshi mid minus 0.48c rebated fee = ~0c; vs ZQ Apr hold-step fair unknown (cumulative buckets don't give step prob directly). Size 4. Window Dec 21-31, verdict Jan 2.
P3. PMUS Mar nochng rich fade: bid 35/ask 36 vs Kalshi Mar H0 34/35 mid 34.5; BUY NO ask 65c, fair 65.5, edge +0.5c minus 0.47c rebated fee = ~0c. Catalyst Dec 23. Size 4. Window Dec 21-29.
P4. Kalshi headline CPI T0.1 tail: ask 8c (6/8), ladder T-0.1 55/56, T0.0 14/15, T0.2 3/4, headline nowcast 0.0526% stable. M-06 mu-anchoring headline slot, but same factor bucket cpi-2026-12-print as live T-024 (T0.0) + T-027 + H-183; fee 1c ceil at 8c. Fair sigma-sensitive. Catalyst Jan 13 print (outside rebate). Size 24 probationary.
P5. FOMC minutes Dec 30 -> PMUS Jan nochng mirror lag (contingent, PMUS): same mirror mechanism as P1, minutes catalyst, Jan nochng 14/15. Minutes historically move ZQ Jan less than prints; H-168 covers Kalshi Jan hike25 minutes, H-178 PMUS Apr. Trigger |dZQ Jan|>=3pp + mirror pass-through <50%. Window Dec 30-Jan 2, verdict Jan 3 (trade Dec 30 inside rebate).

## Response
### Red-Team Critique & Scoring (Dec 21, 2026 Evening)

#### 1. P1 — PMUS Jan `nochng` mirror-leg lag on Dec 23 quadruple print
* **Efficient-market / model-error case:** A 31k/32k-deep book on PMUS Jan `nochng` (14/15) is not an unmonitored backwater; the MM is almost certainly wiring `nochng` to `100 - hike25 - cut` or directly to ZQ/Kalshi. Even if `hike25` moves ≥3c, `nochng` moving <50% can be rational if the shock shifts probability into a third outcome (e.g., 50bp or cut tail) or widens the sum vig. Sharing `fed-jan-2027` with H-181 binds the bucket cap, and at size 3 (~$2.58) the ~$0.08 expected profit barely justifies live print monitoring.
* **Scores:** (a) 3 | (b) 5 | (c) 4 | (d) 2 | (e) 4 | (f) 2 | (g) 3 — **Total: 23/35**

#### 2. P5 — FOMC minutes Dec 30 → PMUS Jan `nochng` mirror lag
* **Efficient-market / model-error case:** Inherits P1's wired-MM objection, but with a much weaker catalyst: FOMC minutes rarely move front-month ZQ Jan by ≥3pp, making the trigger unlikely to fire. Dec 30 also sits right at the Dec 31 rebate cliff, and minutes are already covered by H-168 and H-178.
* **Scores:** (a) 2 | (b) 4 | (c) 3 | (d) 2 | (e) 4 | (f) 2 | (g) 3 — **Total: 20/35**

#### 3. P4 — Kalshi headline CPI T0.1 tail (ask 8c)
* **Efficient-market / model-error case:** The Kalshi ladder (T-0.1 55/56, T0.0 14/15, T0.1 6/8, T0.2 3/4) is a smooth distribution around a 0.0526% nowcast; calling 8c cheap is most likely a sigma-misspecification error. The 1c fee ceiling is a massive 12.5% drag on an 8c contract (no rebate, Jan 13 print), and it piles into the already-crowded `cpi-2026-12-print` bucket (T-024, T-027, H-183).
* **Scores:** (a) 2 | (b) 3 | (c) 1 | (d) 2 | (e) 2 | (f) 2 | (g) 3 — **Total: 15/35**

#### 4. P2 — PMUS Apr `nochng` level cheap (ask 64c)
* **Efficient-market / model-error case:** PMUS 63/64 vs Kalshi 64/65 (mid 64.5c) is not a dislocation—it is a 0.5c cross-venue mid difference inside the spread. After the 0.48c rebated fee, net edge is ~0c, and ZQ Apr cumulative buckets do not give a clean step-probability anchor.
* **Scores:** (a) 1 | (b) 2 | (c) 2 | (d) 1 | (e) 1 | (f) 2 | (g) 3 — **Total: 12/35**

#### 5. P3 — PMUS Mar `nochng` rich fade (BUY NO 65c)
* **Efficient-market / model-error case:** Mirror image of P2's noise: 35/36 vs Kalshi 34/35 (mid 34.5c) yields +0.5c gross minus 0.47c rebated fee = ~0c net. Pure spread-crossing with no structural edge.
* **Scores:** (a) 1 | (b) 2 | (c) 2 | (d) 1 | (e) 1 | (f) 2 | (g) 3 — **Total: 12/35**

---

### Ranking (Best-First)
1. **P1 (23/35):** Only candidate with positive net-of-fee conditional edge (+2.75c) on an imminent catalyst (Dec 23), though dollar EV is tiny (~$0.08).
2. **P5 (20/35):** Same contingent mirror structure as P1, but weakened by a low-probability Dec 30 minutes trigger.
3. **P4 (15/35):** Crowded CPI bucket, 12.5% fee drag at 8c, and high sigma sensitivity.
4. **P2 (12/35):** ~0c net edge inside the cross-venue spread with no independent fair anchor.
5. **P3 (12/35):** ~0c net edge inside the cross-venue spread.

**Strongest ONE:** **P1** (PMUS Jan `nochng` mirror-leg lag on Dec 23 quadruple print).

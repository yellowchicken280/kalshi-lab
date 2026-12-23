# Evening brainstorm triage 2026-12-22 (gemini-4-hydrogen, low)

## Prompt

Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility; (b) falsifiability; (c) novelty vs existing ledger; (d) expected edge per unit of collection effort; (e) viability after fees; (f) meatiness (capacity, dollars at probationary cap ~$2.50-3, catalyst close enough to trade); (g) executability at named leg/spread/fee. Rank best-first with one-line reasons and name the ONE strongest (evening run needs exactly 1 entry to complete the 4/day floor; morning already entered 3, only 1 PMUS-routable, so the evening winner should be PMUS-routable). Context: PMUS 70% API taker rebate ends Dec 31, 2026 (net fee coeff 0.02085 vs Kalshi 0.07). Live reads 2026-12-22 evening PT: PMUS Jan hike25 84/85, Jan nochng 14/15, Mar hike25 60/61 (frozen since Dec 19), Mar nochng 35/36, Apr hike25 25/26, Apr nochng 63/64. Kalshi Jan H25 83/84, H0 14/15, Mar H25 62/63, H0 35/36, Apr H25 23/24, H0 63/64. ZQ Dec 21 close: Jan hike 82.7%, Mar direct hike 71.7%. Existing ledger already covers: Dec 23 quadruple print (PCE+GDP3+durable+claims 8:30 ET) -> PMUS Jan/Mar/Apr hike25 lag (H-181/H-174/H-176) and PMUS Jan nochng mirror (H-186); Dec 30 FOMC minutes -> Kalshi Jan/Mar H25 (H-168/H-164) and PMUS Apr hike25 (H-178); Dec 31 claims -> PMUS Apr (H-180); payrolls Jan 8 -> PMUS Mar (H-188). Do not reward duplicates of those.

P1 — FOMC minutes Dec 30 -> PMUS Mar hike25 lag (uncovered venue x tenor cell). Mechanism M-01 print/communication-response: PMUS Mar book frozen 60/61 since Dec 19 vs Kalshi 62/63 and ZQ 71.7; minutes are the last communication catalyst inside the rebate window. Counterparty: PMUS MM updating off a stale template / NO buyers at stale prices. Why-it-survives: nobody wires PMUS Mar to ZQ intraday; freeze pattern repeated H-177/H-184. Economics: trigger-only, if Kalshi Mar mid moves >=3c by T+120m post-minutes and PMUS pass-through <50%, buy PMUS side toward Kalshi mid: conditional edge ~1.5-3c net of ~0.50c rebated fee at 61c (0.02085*0.61*0.39*100=0.50c), size 4 probationary (~$2.44) -> +$0.06-0.12 conditional. Leg rdc-usfed-fomc-2027-03-17-hike25, spread 1c, marketable IOC. Hard window Dec 30-31, verdict Jan 2. Pre-arm: trigger + >=50% catch-up by Dec 31 close -> thesis+bayes+gate same day. Sample 1 catalyst, 4 reads (pre/T+2m/T+120m/close). Honest weakness: minutes often non-events (H-127 lesson: Nov 18 minutes moved Jan -0.8pp); trigger may not fire.

P2 — Dec 23 quadruple print -> PMUS Mar nochng mirror-sum lag (Mar mirror slot, H-186 tests Jan). Baseline PMUS Mar hike25+nochng mids = 60.5+35.5 = 96.0c (residual = H26/cut buckets). If hike25 mid moves >=3c at T+120m and nochng mirror pass-through <50% with sum deviation >=2c from 96.0 and Kalshi Mar H0 confirming, trade nochng toward mirror. Counterparty: nochng MM static template. Economics: conditional ~2-2.75c net of 0.47c rebated fee at 36c, size 6 (~$2.16) -> +$0.12-0.16. Leg rdc-usfed-fomc-2027-03-17-nochng 35/36 spread 1c IOC. Window Dec 23-26, verdict Dec 27. Weakness: Mar nochng book may be wired to Kalshi H0 (identical 35/36 now); third-outcome shifts rationally break mirror.

P3 — Dec 23 new home sales 10:00 ET second wave -> PMUS Apr hike25 lag. Two-step print day: 8:30 quadruple reprices Kalshi/ZQ, 10:00 housing print is a second, smaller shock 90 min later when PMUS Apr (25/26, rich vs Kalshi 23/24, H-173 fade live) may not update twice. Trigger: Kalshi Apr mid moves >=2c between 9:55 and 12:00 ET and PMUS Apr pass-through <50%. Economics: conditional ~1-2c net of 0.40c rebated fee at 26c, size 9 (~$2.34) -> +$0.09-0.18. Leg rdc-usfed-fomc-2027-04-28-hike25 spread 1c IOC. Window Dec 23-24, verdict Dec 27. Weakness: home sales is Tier-3, Apr beta tiny; H-176 already reads Dec 23 Apr response, attribution overlap.

P4 — Dec 23 quadruple -> PMUS Apr nochng mirror sum. Baseline sum mids 25.5+63.5=89.0c. Same mirror design as P2 at Apr tenor. Economics: conditional ~2c net of 0.48c fee at 64c, size 3 (~$1.92) -> +$0.06. Leg rdc-usfed-fomc-2027-04-28-nochng 63/64 spread 1c. Window Dec 23-26, verdict Dec 27. Weakness: Apr mirror residual 11c (H26 20.3% ZQ bucket) makes sum deviation hard to attribute; Dec 21 evening triage already scored Apr nochng ~0c net vs Kalshi mid (12/35).

P5 — Jobless claims Dec 31 -> PMUS Mar hike25 lag (last rebate day, uncovered tenor for that print; H-180 is Apr). Claims 8:30 ET Dec 31, trade same day inside rebate. Trigger: Kalshi Mar mid moves >=2c by T+120m, PMUS Mar pass-through <50%, buy toward Kalshi. Economics: conditional ~1-2c net of 0.50c rebated fee, size 4 -> +$0.04-0.08. Leg Mar hike25 60/61 spread 1c IOC. Window Dec 31-Jan 2, verdict Jan 3. Weakness: holiday-week claims noisy, Tier-2, Mar beta small; H-182/H-170 claims-lag family already crowded.

All five: factor buckets fed-jan/mar/apr-2027 shared with existing entries, never stack beyond bucket cap. Score and rank; name the one winner and say plainly if none clears a +EV conditional bar.
## Response

### Red-Team Evaluation (Efficient-Market First)

**P1 — FOMC minutes Dec 30 -> PMUS Mar `hike25` lag**
- **Efficient-market / model-error case:** PMUS Mar `hike25` (60/61) vs Kalshi Mar H25 (62/63) is only a 2c mid-to-mid gap—well within cross-venue basis and half-spread friction. Both venues sit ~9–11pp below ZQ (71.7%), meaning prediction markets agree on the pricing. FOMC minutes are historically low-variance for near-term rate paths (H-127: Nov 18 minutes moved Jan -0.8pp), so a >=3c Kalshi move is either unlikely to fire or, if it does, will reflect a genuine surprise where PMUS MMs pull quotes rather than sit stale.
- **Scores (1–5):** (a) Mechanism: **4** | (b) Falsifiability: **4** | (c) Novelty: **4** | (d) Edge/effort: **3** | (e) Post-fee viability: **4** | (f) Meatiness: **3** | (g) Executability: **4** — **Total: 26/35**

**P2 — Dec 23 quadruple print -> PMUS Mar `nochng` mirror-sum lag**
- **Efficient-market / model-error case:** PMUS Mar `nochng` (35/36) is *identical* to Kalshi Mar H0 (35/36), which strongly implies the `nochng` book is already wired to Kalshi rather than stale. On a quadruple macro print, the 4c residual (H26/cut buckets) can shift *rationally*, breaking the 96.0c mirror-sum baseline without any MM lag.
- **Scores (1–5):** (a) Mechanism: **2** | (b) Falsifiability: **4** | (c) Novelty: **3** | (d) Edge/effort: **3** | (e) Post-fee viability: **4** | (f) Meatiness: **3** | (g) Executability: **4** — **Total: 23/35**

**P3 — Dec 23 new home sales 10:00 ET second wave -> PMUS Apr `hike25` lag**
- **Efficient-market / model-error case:** New home sales is a Tier-3 print with tiny Apr FOMC beta. A >=2c Kalshi Apr move between 9:55 and 12:00 ET is far more likely delayed digestion of the 8:30 ET quadruple print or thin-book noise than a housing shock. Moreover, PMUS Apr (25/26) is already 2c *rich* to Kalshi (23/24), and H-176 already reads Dec 23 Apr response—creating direct attribution overlap.
- **Scores (1–5):** (a) Mechanism: **2** | (b) Falsifiability: **3** | (c) Novelty: **2** | (d) Edge/effort: **2** | (e) Post-fee viability: **4** | (f) Meatiness: **3** | (g) Executability: **4** — **Total: 20/35**

**P4 — Dec 23 quadruple -> PMUS Apr `nochng` mirror sum**
- **Efficient-market / model-error case:** PMUS Apr `nochng` (63/64) is *identical* to Kalshi Apr H0 (63/64). With an 11c residual (H26 20.3% ZQ bucket), macro-driven shifts in tail probabilities make mirror-sum deviations unattributable to staleness. Dec 21 triage already scored this ~0c net.
- **Scores (1–5):** (a) Mechanism: **1** | (b) Falsifiability: **3** | (c) Novelty: **3** | (d) Edge/effort: **1** | (e) Post-fee viability: **3** | (f) Meatiness: **2** | (g) Executability: **4** — **Total: 17/35**

**P5 — Jobless claims Dec 31 -> PMUS Mar `hike25` lag**
- **Efficient-market / model-error case:** Holiday-week claims (Dec 31) suffer from seasonal-adjustment noise and thin year-end liquidity; a >=2c Kalshi Mar move is likely noise that mean-reverts. Claims is Tier-2 with small Mar beta, and the claims-lag family (H-182/H-170/H-180) is already crowded.
- **Scores (1–5):** (a) Mechanism: **2** | (b) Falsifiability: **4** | (c) Novelty: **2** | (d) Edge/effort: **2** | (e) Post-fee viability: **4** | (f) Meatiness: **2** | (g) Executability: **4** — **Total: 20/35**

---

### Ranking (Best-First)
1. **P1 (26/35)** — Cleanest uncovered venue × tenor cell (PMUS Mar), documented freeze pattern, and 0.50c rebated fee leaves +EV conditional on the >=3c trigger firing.
2. **P2 (23/35)** — Synced `nochng` book (35/36 = Kalshi) and rational 4c residual shifts undermine the mirror-lag thesis.
3. **P3 (20/35)** — Tier-3 print with tiny Apr beta and heavy attribution overlap with H-176 (8:30 ET quadruple print).
4. **P5 (20/35)** — Noisy holiday-week claims in an already crowded claims-lag family with minimal conditional edge (+$0.04–0.08).
5. **P4 (17/35)** — Synced `nochng` book (63/64 = Kalshi), 11c residual breaks attribution, and ~0c net edge.

### Winner & +EV Bar Verdict
**Winner: P1 (FOMC minutes Dec 30 -> PMUS Mar `hike25` lag)** — PMUS-routable, completes the 4/day floor. It **clears a +EV conditional bar** (1.5–3c net of 0.50c rebated fee *if* Kalshi Mar moves >=3c and PMUS passes through <50%), though trigger frequency is low because minutes are often non-events. None of P2–P5 clear a +EV bar.

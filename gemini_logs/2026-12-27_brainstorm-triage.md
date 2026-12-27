# 2026-12-27 brainstorm triage (Hydrogen)

## Prompt
Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility; (b) falsifiability; (c) novelty vs existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability after fees with a persistent counterparty; (f) meatiness — capacity/dollars at probationary size, catalyst close; (g) executability at named leg/spread/fee. Rank best-first with one-line reasons and name the TWO strongest. Context: Dec 27 2026 morning, PMUS 70% API taker rebate ends Dec 31 (net fee coeff 0.02085 vs Kalshi 0.07). Sports stale-book family just closed tracked (H-193/194/199 REJECTED, H-200 INCONCLUSIVE today: PMUS tracked book-open >=100%, pregame devs <=1.3c; today OKC NBA consensus collapsed 29->10.7 on rest news and PMUS tracked to 9/10). Existing live entries own: Dec27 NFL inactives (H-210), Dec27 NBA B2B (H-207), Dec28-29 bowls (H-203), Week18 rest (H-204), BTC wk Jan1 $48k NO (H-208), Mar basis convergence (H-209), Jan nochng level (H-196), minutes/claims Fed lags (many), BTC shoulders/tails (H-202/205).

P1 MNF Dec28 NYG cheap YES: PMUS aec-nfl-nyg-det-2026-12-28-v2 YES 27/28 vs devig consensus NYG 29.5% (Dec27 read; was +1.0c dev Dec26, now +1.5c gross, net ~+1.0c after 0.42c rebated fee). Mechanism: single-leg level dev persistence into pregame Dec28; counterparty PMUS MM template; why-survives: devig cross-check; economics size 5 probationary ~+$0.05. Pre-arm: dev >=1.5c net pregame. Hard window Dec27-28, verdict Dec29. Sample 1 leg, 3 reads. Honest: marquee primetime, sports family dead, 1.5c inside devig variance per learnings.

P2 PMUS Apr hike25 NO fade, Dec28 ZQ-refresh contingent: PMUS rdc-usfed-fomc-2027-04-28-hike25 25/26 vs ZQ Dec23 direct Apr bucket 22.8% (mid rich +2.7c; benchmark holiday-stale, CME reopens Dec28). Mechanism M-10 level-gap Apr tenor (H-159 Kalshi Apr CONFIRMED today on >=5c rich reads Dec18-19, T-026 traded it; PMUS leg is the untested venue slot). Counterparty: pause-narrative flow + MM pegging to Kalshi Mar. Economics: BUY NO ask 75c (100-25 bid), rebated fee 0.39c, net +2.3c if bucket holds; size 3 probationary ~+$0.07. Pre-arm bar: Dec28 ZQ bucket <=23.5% AND PMUS mid >=25c -> thesis+gate same day; kill if bucket rises to leg. Hard window Dec28-31, verdict Jan2. YES/NO: NO-side route unverified is the gate (verify by Dec30 or paper-log).

P3 Dec30-31 bowl panel: PMUS Fiesta Miami/Utah Dec30 + HOU/ORE Dec29 late + Dec31 bowls (Nebraska/Florida, UCLA/SMU, OleMiss/USC consensus read Dec27) vs devig consensus, opt-out news channel. Mechanism cross-venue stale-book non-marquee bowl slot, successor to H-203 (Dec28-29). Counterparty holiday MM templates. Economics trigger dev>=2c net>=1.5c rebated, size5/leg ~+$0.08. Hard window Dec27-31 verdict Jan1. Honest: bowl family H-194 REJECTED tracked 83-101%; this is same channel, later dates only.

P4 BTC wk Jan1 $51k shoulder rich: PMUS cpc-btc-above-wk-2027-01-01-51000 YES 37/38, spot $49,886 Dec27, Deribit-smile fair ~36-37% rough (IV~58%, 5d). Gross dev ~+1c rich, NO ask 63c fee 0.49c rebated net ~+0.5c. Mechanism M-04 shoulder richness weekly slot, sibling of H-208 ($48k leg, NO-gated). Size 3 ~+$0.02. Pre-arm: Dec28 smile recompute dev>=2c bid-side + NO route. Hard window Dec27-31 verdict Jan2.

P5 PMUS Jan nochng YES level, Dec28 ZQ contingent: rdc-usfed-fomc-2027-01-27-nochng 10/11 (was 11/12 Dec25-26) vs ZQ Dec23 hold bucket 15.0% stale. H-196 owns this level gap (entered Dec24 at 12c ask); today ask 11c is 1c cheaper, gap +4c gross vs stale bucket, fee 0.20c rebated, net +3.8c if bucket holds, size 8 ~+$0.30. Mechanism M-10 mirror-form level. Pre-arm: Dec28 ZQ hold bucket >=14% and ask <=12c. Hard window Dec28-Jan2 verdict Jan3. Honest: duplicate of H-196 unless framed as re-strike/averaging; factor fed-jan-2027 shared.

## Response
### Red-Team Evaluation (Efficient-Market / Model-Error First)

#### **P1: MNF Dec28 NYG cheap YES**
* **Efficient-Market / Model-Error Case:** A +1.5c gross discrepancy (27/28 vs. 29.5% devig consensus) in a marquee NFL primetime game is well within devigging model noise (vig-removal method, book weighting, stale-line inclusion). With the sports stale-book family just closed/rejected (H-193/194/199) and PMUS tracking pregame devs $\le 1.3$c, the market is almost certainly efficient and the +1.5c is devig variance.
* **Scores:**
  * (a) Mechanism plausibility: **1/5** (PMUS MMs are sharp on MNF; sports stale-book mechanism is empirically dead).
  * (b) Falsifiability: **4/5** (Clear pregame $\ge 1.5$c net bar, hard window Dec 27–28, verdict Dec 29; $n=1$ leg).
  * (c) Novelty vs. ledger: **2/5** (Same rejected sports stale-book family).
  * (d) Expected edge / effort: **1/5** (~+$0.05 at size 5; likely negative EV after model error).
  * (e) Viability after fees: **1/5** (+1.0c net after 0.42c rebated fee is inside devig noise).
  * (f) Meatiness: **1/5** ($0.05 probationary PnL, single leg).
  * (g) Executability: **4/5** (YES-side route works, 1c spread at 27/28, 0.42c fee).

---

#### **P2: PMUS Apr hike25 NO fade (Dec28 ZQ-refresh contingent)**
* **Efficient-Market / Model-Error Case:** The 22.8% ZQ benchmark is from Dec 23 (holiday-stale). Over Dec 24–27, macro sentiment or term-premium repricing could have moved true Apr hike25 fair value up to ~25%, making PMUS 25/26 efficient. Additionally, ZQ-to-FOMC-bucket mapping carries interpolation and basis model error.
* **Scores:**
  * (a) Mechanism plausibility: **4/5** (M-10 level-gap Apr tenor is already confirmed on Kalshi H-159; PMUS MMs pegging to Kalshi Mar or lagging ZQ is plausible).
  * (b) Falsifiability: **4/5** (Clear pre-arm: Dec 28 ZQ $\le 23.5\%$ & PMUS mid $\ge 25$c; kill if bucket rises; verdict Jan 2).
  * (c) Novelty vs. ledger: **4/5** (H-159 was Kalshi Apr; PMUS leg is an untested venue slot, not a dupe).
  * (d) Expected edge / effort: **3/5** (+2.3c net if bucket holds; low marginal effort checking Dec 28 ZQ).
  * (e) Viability after fees: **3/5** (0.39c rebated fee leaves +2.3c net, though 75c NO ask ties up capital).
  * (f) Meatiness: **2/5** (Size 3 ~+$0.07, 5-day window).
  * (g) Executability: **2/5** (NO-side route is unverified—major execution gate that must be cleared by Dec 30).

---

#### **P3: Dec30–31 bowl panel**
* **Efficient-Market / Model-Error Case:** The bowl family (H-194) was already REJECTED (PMUS tracked 83–101%, and even tracked today's OKC NBA collapse). Apparent 2c devs on Dec 27 for Dec 30–31 games are devigging noise or stale sportsbook consensus before opt-out/injury news settles, not PMUS MMs sleeping.
* **Scores:**
  * (a) Mechanism plausibility: **1/5** (Bowl family H-194 rejected; PMUS tracks book-open $\ge 100\%$).
  * (b) Falsifiability: **3/5** (Trigger dev $\ge 2$c, verdict Jan 1, multi-leg panel).
  * (c) Novelty vs. ledger: **1/5** (Same channel as H-194/H-203, just later dates).
  * (d) Expected edge / effort: **1/5** (~+$0.08/leg; high effort monitoring opt-out news across 5 games for a dead mechanism).
  * (e) Viability after fees: **2/5** (Requires $\ge 2$c gross for $\ge 1.5$c net rebated).
  * (f) Meatiness: **2/5** (Size 5/leg ~+$0.08, 4-day window).
  * (g) Executability: **3/5** (Standard routes, but non-marquee bowl spreads/liquidity can be thin).

---

#### **P4: BTC wk Jan1 $51k shoulder rich**
* **Efficient-Market / Model-Error Case:** A +1c gross gap (37/38 vs. ~36–37% rough Deribit-smile) is pure model error—rough IV (~58%), 5d smile interpolation, and spot-to-expiry basis easily explain 1%. At +0.5c net after 0.49c fee, you are paying spread/fees to trade noise.
* **Scores:**
  * (a) Mechanism plausibility: **2/5** (M-04 shoulder richness is real in principle, but +1c is below the noise floor).
  * (b) Falsifiability: **3/5** (Dec 28 smile recompute $\ge 2$c bid-side + NO route, verdict Jan 2).
  * (c) Novelty vs. ledger: **2/5** (Sibling of H-208 $48k leg and H-202/205 BTC shoulders/tails).
  * (d) Expected edge / effort: **1/5** (+$0.02 at size 3; requires Deribit smile recompute).
  * (e) Viability after fees: **1/5** (+0.5c net after 0.49c fee is not viable).
  * (f) Meatiness: **1/5** (~+$0.02 probationary).
  * (g) Executability: **2/5** (NO-gated, 63c ask, 0.49c fee).

---

#### **P5: PMUS Jan nochng YES level (Dec28 ZQ contingent)**
* **Efficient-Market / Model-Error Case:** The ZQ Dec 23 hold bucket (15.0%) is holiday-stale. If Dec 28 ZQ reopen prices hold probability closer to 11–12%, PMUS 10/11 is completely efficient. Moreover, ZQ-implied hold probability at low levels (10–15%) is sensitive to EFFR drift and basis assumptions.
* **Scores:**
  * (a) Mechanism plausibility: **3/5** (M-10 mirror-form level; if Dec 28 ZQ holds $\ge 14\%$, +3.8c net is real).
  * (b) Falsifiability: **4/5** (Clear pre-arm: Dec 28 ZQ $\ge 14\%$ and ask $\le 12$c; verdict Jan 3).
  * (c) Novelty vs. ledger: **1/5** (Direct duplicate of H-196, which already owns this exact level gap; shared `fed-jan-2027` factor).
  * (d) Expected edge / effort: **4/5** (+$0.30 at size 8, +3.8c net; low effort since ZQ is already checked Dec 28).
  * (e) Viability after fees: **4/5** (0.20c rebated fee on 11c ask leaves +3.8c net).
  * (f) Meatiness: **4/5** (Size 8 ~+$0.30; best dollar capacity of the five).
  * (g) Executability: **5/5** (YES-side route, 10/11 1c spread, 0.20c fee, cheaper than H-196's 12c entry).

---

### Ranking (Best-First)

1. **P2 (PMUS Apr hike25 NO fade):** Best mix of novelty (untested PMUS venue slot for a confirmed M-10 mechanism) and net edge (+2.3c), gated only by Dec 28 ZQ refresh and NO-route verification.
2. **P5 (PMUS Jan nochng YES level):** Highest net edge (+3.8c) and meatiness (+$0.30) with clean YES-side execution, though it is a duplicate/re-strike of H-196.
3. **P4 (BTC wk Jan1 $51k shoulder rich):** Weak +0.5c net edge inside Deribit smile noise and NO-gated; only worth revisiting if Dec 28 recompute clears $\ge 2$c.
4. **P3 (Dec30–31 bowl panel):** Dead sports/bowl stale-book family (H-194 rejected) with high monitoring effort for thin +1.5c net edge.
5. **P1 (MNF Dec28 NYG cheap YES):** Marquee NFL primetime line inside devig variance (+1.0c net) on a rejected sports family.

**Two Strongest:** **P2** and **P5**.

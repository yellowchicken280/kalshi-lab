# 2026-12-27 evening brainstorm triage (Hydrogen)

## Prompt
Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only. Rank them best-first with one-line reasons and name the strongest (evening run needs at least 1 new entry; name a second only if it honestly clears).

Context: Dec 27 2026 evening (20:46 PT). PMUS 70% API taker rebate ends Dec 31 (net fee coeff 0.02085 vs Kalshi 0.07). Morning entered H-211 PMUS Apr hike25 NO fade (Dec28 ZQ gate, NO-gated), H-212 Jan nochng YES re-strike 11c (Dec28 gate), H-213 Jun reopen lag. Existing live: H-207 Dec27 NBA B2B (trending REJECT, PMUS tracked OKC collapse), H-210 Dec27 NFL inactives (within 1.3c all legs), H-203 Dec28-29 bowls, H-204 Week18 rest, H-208 BTC wk Jan1 $48k NO (NO-gated, entry dev +2.5c), H-209 Mar basis, H-196 Jan nochng 12c, many minutes/claims Fed lags, H-202/205 BTC shoulders/tails. Sports stale-book family REJECTED tracked (H-193/194/199, H-200 inconclusive-dead). Evening books: PMUS Fed Jan hike25 89/90 nochng 9/10, Mar 62/63 nochng 34/35, Apr 25/26 nochng 63/64, Jun 30/31 nochng 62/63; Kalshi Jan 88/89 Mar 61/62 Apr 23/24. BTC spot fell $49,886 (morning) to $48,274 (evening).

P1 BTC crash-day weekly richness panel: PMUS wk Jan1 digitals vs Deribit 1JAN27 smile fair (Black d2, smile IV at strike, T~4d): $45k 84/85 vs fair 83.4, $48k 55/56 vs 52.5, $51k 21/22 vs 17.4, $54k 6/7 vs 3.8. All four strikes rich, upside shoulders +3.6/+2.7c mid. Mechanism M-04 shoulder/tail richness amplifies on a down day: retail lottery flow keeps buying upside digitals into the dip, PMUS MM flat-vol template does not mark smile skew. Counterparty dip-buying retail. Why-survives: nobody wires Deribit smile to PMUS weekly digitals. Economics: BUY NO $51k ask 79c (100-21 bid), rebated fee 0.35c, fair NO 82.6, net +3.25c/contract; size 3 probationary ($2.37 max loss) ~+$0.10; $54k NO ask 94 fee 0.12 net +2.1 size 2. Pre-arm: Dec28 smile recompute dev >=2.5c bid-side on >=2 strikes AND NO-route verified (shared gate, kill Dec30 if unverified) -> thesis+gate same day. Hard window Dec27-31, verdict Jan2, sample 4 strikes x 3 reads. Honest: sibling of H-208 ($48k leg) and morning P4 $51k was killed at +1c dev — dev widened to +3.6c after spot drop, that repricing is the claimed new evidence; expiry-time basis (PMUS Jan1 vs Deribit 1JAN27 08:00 UTC) is model risk; NO-gated.

P2 MNF Dec28 NYG cheap YES repriced: PMUS aec-nfl-nyg-det-2026-12-28-v2 YES 26/27 evening vs devig consensus NYG 29.5% (morning read; dev was +1.0c Dec26, +1.5c Dec27 morning, now +2.5c gross, net ~+2.1c after 0.40c rebated fee). Mechanism single-leg level dev widening into pregame as DET money arrives; counterparty PMUS MM template / DET retail flow. Why-survives devig cross-check only. Economics size 5 probationary ~+$0.10. Pre-arm dev >=1.5c net at Dec28 pregame read with fresh consensus. Hard window Dec27-28 verdict Dec29 sample 1 leg 3 reads. Honest: marquee primetime, sports family dead, morning triage killed this at 1.5c as devig variance; claim is only that 2.5c crosses the learnings >=2c level-dev bar.

P3 PMUS Jan nochng YES at 10c: ask fell 11/12 (Dec25-26) -> 10/11 morning -> 9/10 evening vs ZQ Dec23 hold bucket 15.0% stale; net +4.8c if bucket holds, fee 0.19c rebated, size 8 ~+$0.38. Mechanism M-10 mirror level. Pre-arm Dec28 ZQ hold >=14% ask <=11c. Hard window Dec28-Jan2 verdict Jan3. Honest: direct dupe/re-strike of H-196 (12c) and H-212 entered this morning at 11c — third strike same factor fed-jan-2027, novelty near zero; evening cheapening is the only new fact.

P4 PMUS Dec CPI legs rich vs Kalshi: PMUS headline gt-0.1 44/45 vs Kalshi T-0.1 42/43, gt0.0 8/9 vs T0.0 7/8, core gt0.2 23/24 vs T0.2 21/22 — PMUS systematically +1-2c rich across rungs, nowcast headline 0.0216 core 0.2407 unchanged. Mechanism cross-venue level: PMUS CPI MM marks off a stale/higher mu than Kalshi ladder. Counterparty PMUS retail inflation-hedge flow. Why-survives nobody wires Kalshi ladder to PMUS CPI tab. Economics BUY NO gt-0.1 ask 56c fee 0.51c rebated fair NO 57.5 net ~+1.0c size 4 ~+$0.04; core gt0.2 NO ask 77 fee 0.37 net +1.1 size 3. Pre-arm dev >=2c mid on >=2 rungs Dec29-30 -> thesis+gate. Hard window Dec27-31 verdict Jan2 (mark, print Jan13 post-rebate). Honest: definition basis (PMUS gt vs Kalshi rounding cutoffs) may explain 1c; morning Neon core-CPI mirror was killed as no dislocation vs Kalshi ~22-25 — evening read is tighter (Kalshi 21/22).

P5 Claims Dec31 -> PMUS Jun nochng lag: last rebate-day print into outer tenor nochng 62/63 (hike25 30/31); if claims surprise moves ZQ Jun bucket >=3pp, Jun nochng pass-through <50% at T+120m. Mechanism M-01/M-05 outer-tenor print lag, nochng mirror form. Counterparty holiday MM template. Economics trigger dev >=2c net >=1.5c rebated fee ~0.49c size 4 ~+$0.06. Pre-arm trigger fires Dec31 -> thesis+gate same day (trade inside rebate). Hard window Dec31-Jan2 verdict Jan3 sample 1 print. Honest: H-206 owns Jun print pass-through (minutes/claims) and H-180 claims->Apr, H-170 claims->Jan; Jun nochng mirror slot is the only novelty, Tier-2 claims rarely moves Jun 3pp.

## Response
### Red-Team Evaluation (Dec 27, 2026 Evening)

---

#### **P1: BTC crash-day weekly richness panel (PMUS wk Jan1 digitals vs Deribit 1JAN27 smile)**
* **Efficient-market / model-error first:** Two classic model errors can easily manufacture 2.7–3.6c of apparent richness: (1) **expiry-time basis** between PMUS Jan1 and Deribit 1JAN27 08:00 UTC at $T \approx 4\text{d}$, and (2) **naive `N(d2)` digital pricing** using smile IV at strike without the skew-slope correction ($-\text{vega} \cdot d\sigma/dK$), which widens on a down day. Also shares the NO-route gate with H-208 ($48k leg).
* **Scores:**
  * (a) Mechanism plausibility: **3/5** (retail dip-buying / flat-vol MM is plausible, though skew-slope & expiry basis may explain part of it)
  * (b) Falsifiability: **4/5** (Dec 28 smile recompute $\ge 2.5\text{c}$ on $\ge 2$ strikes + NO-route gate; verdict Jan 2)
  * (c) Novelty: **3/5** (sibling of H-208, but crash-day widening from +1c to +3.6c across 4 strikes is new evidence)
  * (d) Expected edge / effort: **3/5** (+3.25c net on $51k NO; low marginal effort)
  * (e) Viability: **3/5** (survives rebated fees if NO-gate clears)
  * (f) Meatiness: **2/5** (probationary size 3 = $2.37 max loss, ~+$0.10 expected)
  * (g) Executability: **2/5** (NO-gated; cannot trade until NO-route is verified)

---

#### **P2: MNF Dec28 NYG cheap YES repriced**
* **Efficient-market / model-error first:** Comparing PMUS *evening* (26/27) against a *morning* devigged consensus (29.5%) is a stale-benchmark error—DET money or news between morning and evening likely moved sharp consensus down too. Moreover, +2.1c net is within devigging variance on a 27% underdog in the sharpest NFL primetime market, and the sports stale-book family is already dead (H-193/194/199/200, H-207 trending REJECT).
* **Scores:**
  * (a) Mechanism plausibility: **1/5** (stale morning consensus; dead sports family)
  * (b) Falsifiability: **4/5** (Dec 28 pregame fresh consensus check)
  * (c) Novelty: **1/5** (retry of morning-killed P2 + dead family)
  * (d) Expected edge / effort: **2/5** (~+$0.10)
  * (e) Viability: **1/5** (edge likely illusory in marquee NFL)
  * (f) Meatiness: **2/5** (size 5, +$0.10)
  * (g) Executability: **4/5** (YES leg directly tradable, 1c spread)

---

#### **P3: PMUS Jan nochng YES at 10c**
* **Efficient-market / model-error first:** Comparing Dec 27 evening PMUS (9/10) against a *Dec 23* ZQ hold bucket (15.0%) is a 4-day stale-benchmark error. More importantly, this is a literal third-strike duplicate of H-196 (12c) and H-212 (entered *this morning* at 11c) on the exact same factor (`fed-jan-2027`).
* **Scores:**
  * (a) Mechanism plausibility: **2/5** (stale Dec 23 ZQ benchmark; 1c drop from morning is noise)
  * (b) Falsifiability: **4/5** (Dec 28 ZQ hold $\ge 14\%$ gate)
  * (c) Novelty: **1/5** (zero novelty—direct dupe of H-212 from this morning)
  * (d) Expected edge / effort: **3/5** (+4.8c if ZQ holds, size 8 ~+$0.38)
  * (e) Viability: **2/5** (vanishes if ZQ moved since Dec 23)
  * (f) Meatiness: **3/5** (+$0.38)
  * (g) Executability: **4/5** (9/10 YES leg directly tradable)

---

#### **P4: PMUS Dec CPI legs rich vs Kalshi**
* **Efficient-market / model-error first:** Definition basis—PMUS `gt-0.1` vs Kalshi `T-0.1` (and `gt0.0`/`T0.0`, `gt0.2`/`T0.2`) can differ on strict inequality vs rounding cutoffs, easily explaining 1–2c on a steep part of the CPI density. Net edge (+1.0c to +1.1c) is below the 2c bar and evaporates if basis explains even 1c.
* **Scores:**
  * (a) Mechanism plausibility: **2/5** (definition basis likely explains the 1–2c gap)
  * (b) Falsifiability: **3/5** (Dec 29–30 dev $\ge 2\text{c}$ mid gate; mark Jan 2 before Jan 13 print)
  * (c) Novelty: **3/5** (morning Neon core-CPI mirror killed; evening read tighter)
  * (d) Expected edge / effort: **1/5** (+1.0c net, size 4 = +$0.04)
  * (e) Viability: **1/5** (1c net edge is noise/basis)
  * (f) Meatiness: **1/5** (+$0.04; print is Jan 13 post-rebate)
  * (g) Executability: **3/5** (NO leg, 1c spread, but too thin)

---

#### **P5: Claims Dec31 -> PMUS Jun nochng lag**
* **Efficient-market / model-error first:** Tier-2 weekly jobless claims on Dec 31 (holiday-distorted seasonals) rarely move the *June* Fed bucket by $\ge 3\text{pp}$. Furthermore, H-206 already owns Jun print pass-through (minutes/claims), making this a low-probability conditional duplicate on the last day of the rebate.
* **Scores:**
  * (a) Mechanism plausibility: **2/5** (holiday claims rarely move Jun 3pp)
  * (b) Falsifiability: **3/5** (single print Dec 31, $N=1$)
  * (c) Novelty: **1/5** (H-206 already owns Jun print pass-through)
  * (d) Expected edge / effort: **1/5** (conditional trigger, size 4 ~+$0.06)
  * (e) Viability: **2/5** (last rebate day, $N=1$)
  * (f) Meatiness: **1/5** (+$0.06)
  * (g) Executability: **3/5** (conditional on Dec 31 trigger)

---

### Ranking (Best-First)
1. **P1 (BTC crash-day weekly richness panel)** — Only candidate with a genuine cross-venue vol/skew mechanism (+3.6c) and fresh crash-day widening, contingent on clearing the NO-route gate and checking expiry-time/skew-slope basis.
2. **P3 (PMUS Jan nochng YES at 10c)** — Highest raw edge (+4.8c) if Dec 23 ZQ holds, but zero novelty (direct dupe of H-212 from this morning).
3. **P4 (PMUS Dec CPI legs rich vs Kalshi)** — +1.0c net (+$0.04) is too thin and likely explained by PMUS vs Kalshi cutoff-definition basis.
4. **P2 (MNF Dec28 NYG cheap YES repriced)** — Stale morning devigged consensus in a dead sports family.
5. **P5 (Claims Dec31 -> PMUS Jun nochng lag)** — Dupe of H-206 on a Tier-2 holiday print unlikely to move Jun 3pp.

**Strongest / Evening Entry:** **P1** is the sole entry. No second candidate honestly clears (P3 is a direct duplicate of H-212 entered this morning, and P2/P4/P5 fail on mechanism, edge, or novelty).

# 2026-12-26 brainstorm triage (Hydrogen)

## Prompt

Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes; H-192 Sunday inactives panel, H-200 Dec 26 NBA listing panel, H-202/H-205 BTC digitals already exist); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only.
Rank them best-first with one-line reasons and name the TWO strongest. Give each a total /35.

Context Dec 26, 2026 morning PT. PMUS 70% API taker rebate ends Dec 31 (net fee coefficient 0.02085 vs Kalshi 0.07); prefer PMUS-routable, catalyst before Dec 31, short verdict windows. Lab probationary cap ~$2.50 max loss/position. Recent evidence: PMUS sports books tracked consensus >=80-100% pass-through on Christmas NBA (H-193), Dec 24-26 bowls (H-194: UVA/JMU/ILL/SDSU moved games tracked 83-101%), Dec 26 NBA book-open (H-200). Residual pregame devs are typically 0.5-1.5c. NO-side PMUS execution route is UNVERIFIED (build queued by Dec 30); YES-side IOC via pmus_trade.py works.

P1 — MNF Dec 28 NYG YES level gap (PMUS). Leg aec-nfl-nyg-det-2026-12-28-v2 BUY YES ask 29c, bid 28c, spread 1c, fee 0.42c rebated, size 8 ($2.32 max loss), marketable IOC. Consensus (Odds API 9 books devig median) NYG 30.0% Dec 26; PMUS mid 28.5c, dev -1.5c, net edge +0.58c/contract at ask (+$0.05 at size 8; +$0.29 at 50 contracts if cap were larger). Mechanism: primetime MNF leg opened rich on DET home favorite flow and PMUS MM anchored to opener while books moved toward NYG; dev widened from +0.19c noise Dec 25 evening to 1.5c Dec 26. Counterparty: DET-favorite retail flow + MM quoting off stale opener. Why-it-survives: nobody wires Odds consensus to PMUS MNF legs intraday; 1c spread + rebated fee leaves only sub-1c net so arbs ignore it. Catalyst Dec 28 kickoff 01:15Z Dec 29. Hard window Dec 26-28, verdict Dec 29. Verdict bar: CONFIRM mid converges to within 0.5c of consensus by kickoff with consensus >=29.5%; REJECT consensus falls to <=28.5% (PMUS right) or mid stays <=28.5c at kickoff with consensus >=29.5%; INCONCLUSIVE consensus 28.5-29.5% with gap ~1c. Sample: 1 leg, 3 reads (Dec 26/27/pregame). Pre-arm bar: pregame net dev >=1.5c persists -> thesis draft + bayes_arm + gate_check same day. Cost 2 Odds credits.

P2 — Dec 27 NBA listing + B2B rest-news panel (PMUS). PMUS lists 12 Dec 27 games (aec-nba-*-2026-12-27-v2, all spreads 1c, e.g. OKC 29/30, CHA 24/25, BKN 25/26, WAS 20/21, PHI 71/72, MEM 38/39) while Odds API books price ZERO Dec 27 NBA games Dec 26 morning. Several teams play Dec 26 then Dec 27 (B2B: CHA, IND, TOR/ORL opponents, DET, PHO/DAL, MEM, POR). Legs: triggered cheap YES legs, spread <=2c or drop, fee ~0.5c rebated, size 5/leg, marketable IOC, YES-side only. Mechanism: PMUS opens Sunday slate off power ratings before books price rest/injury news from Saturday games; book-open + Sunday injury reports move consensus, PMUS MM bandwidth lags on non-marquee legs. Counterparty: PMUS MM quoting rating-based openers. Why-it-survives: listing-time asymmetry + B2B news is team-specific, no wired consensus feed. Economics: target >=1 leg dev >=2c at pregame, net >=+1.5c/contract, ~+$0.08/leg at size 5. Catalyst Dec 27 tips. Hard window Dec 26-27, verdict Dec 28. Verdict bar: CONFIRM >=1 game books move >=3pp open-to-pregame with PMUS pass-through <50% at +90m or pregame dev >=2c; REJECT pass-through >=80% on every >=3pp game and all pregame devs <1c; INCONCLUSIVE no game moves >=3pp. Sample 12 games, 3 reads. Pre-arm bar: trigger leg >=1.5c net persisting to pregame read -> thesis + bayes + gate same day. Honest prior: H-200 same form Dec 26 trending REJECT (tracked book-open); this adds B2B rest-news channel H-200 lacked. Cost 2 Odds credits.

P3 — PMUS BTC week Jan 1 $48k shoulder rich vs Deribit (PMUS, NO-side gated). Leg cpc-btc-above-wk-2027-01-01-48000 YES 64/65, spread 1c; BUY NO ask 36c, fee 0.48c rebated, size 6 ($2.16 max loss), marketable IOC ONLY after NO-route verification (queued by Dec 30; no YES fallback, paper-log if unverified). Deribit 1JAN27 smile fair P(BTC>48k)=62.0% (index $49,296, IV 60.4% at 48k, T~6d); PMUS mid 64.5c rich +2.5c; NO net edge +1.52c/contract (+$0.09 at size 6). $51k leg 32/33 vs fair 31.2% rich +1.3c corroborates upside-shoulder richness. Mechanism: PMUS weekly BTC digitals priced off flat-vol / retail upside demand, smile-adjusted Deribit fair lower at downside shoulder. Counterparty: retail lottery/upside flow + MM flat-vol quoting. Why-it-survives: nobody wires Deribit smile to PMUS weekly digitals; NO-route gap blocks the fade. Catalyst: trade by Dec 31 inside rebate, settles Jan 1. Hard window Dec 26-Jan 1, verdict Jan 2. Verdict bar: CONFIRM mean net CLV at Dec 31 close >=+1.5c on >=2 strikes or realized net >0 with dev >=2c at entry; REJECT entry dev <1c on recheck Dec 28 or NO route unverified by Dec 30 (kill); INCONCLUSIVE dev 1-2c, CLV ~0. Sample 2-4 strikes. Pre-arm bar: Dec 28 recheck dev >=2c bid-side + NO route verified -> thesis + bayes + gate same day. Free. Distinct from H-202 (Dec 28-31 daily shoulders, still unlisted Dec 26) and H-205 (weekend tails).

P4 — Dec 26 NBA pregame residual cheap legs CHA/TOR (PMUS). Legs aec-nba-cha-atl-2026-12-26-v2 BUY YES ask 33.3c (bid 33.2, spread 0.1c) vs consensus CHA 34.2%, net +0.44c after 0.46c rebated fee, size 7 ($2.33); aec-nba-tor-orl-2026-12-26-v2 ask 39.9c vs consensus TOR 40.8%, net +0.39c, size 6. Marketable IOC. Mechanism: after book-open tracking (H-200), residual 0.9c devs persist on non-marquee legs into game day; sub-cent PMUS ticks mean spread cost ~0, rebate makes residual capturable. Counterparty: MM quoting rounded levels vs sharp consensus. Why-it-survives: dev inside normal fee floor unrebated; only rebated coefficient + 0.1c spread makes it +EV, window closes Dec 31. Catalyst tips Dec 26 20:40Z/00:10Z. Hard window Dec 26, verdict Dec 27. Verdict bar: CONFIRM both mids converge to within 0.3c of consensus by tip; REJECT either dev widens >=1.5c or consensus moves to PMUS; INCONCLUSIVE mixed. Sample 2 legs + 6-leg panel context. Pre-arm bar: none same-day (never arm on first dev); this is a level-capture test, thesis only if dev >=1.5c net at final pregame read. Cost 1 Odds credit (already pulled).

P5 — Dec 27 NFL Sunday level-dev panel, ARI cheap leg (PMUS). Leg aec-nfl-ari-no-2026-12-27-v2 BUY YES ask 29c, bid 28c, spread 1c, fee 0.42c rebated, size 8, marketable IOC. Consensus ARI 29.6% Dec 26; PMUS mid 28.5c dev -1.1c, net +0.18c/contract. Panel: 9 Sunday legs all devs <=1.1c (TB 60.5/60.9, CLE 39.5/40.3, CAR 59.5/58.8, LAC 66.5/66.4, NE 42.5/43.4, TEN 40.5/41.3, SF 59.5/58.7, JAX 65.5/65.1). Mechanism: non-marquee Sunday legs quoted off opener, consensus drifted toward ARI. Counterparty: NO home-favorite flow. Why-it-survives: sub-fee dev unrebated. Catalyst Dec 27 18:00Z. Hard window Dec 26-27, verdict Dec 28. Verdict bar: CONFIRM ARI mid within 0.5c of consensus by kickoff, consensus >=29%; REJECT consensus <=28.5% or mid stays <=28.5c; INCONCLUSIVE otherwise. Sample 9-leg panel, 3 reads. Pre-arm bar: inactives-window dev >=1.5c net on any leg -> thesis + bayes + gate (shared read with H-192, distinct level claim). Cost shared with H-192 reads.

## Response

### Red-Team Evaluation (Efficient-Market / Model-Error First)

---

#### **P1 — MNF Dec 28 NYG YES level gap (PMUS)**
* **Efficient-Market / Model-Error Case:** A 1.5c mid-to-consensus gap (28.5c vs 30.0%) 48+ hours before MNF kickoff is well within normal devigging variance across 9 books (shin/power/additive differences easily span 0.5–1.0c). At 29c ask + 0.42c fee = 29.42c break-even, the +0.58c/contract edge vanishes if consensus is 0.6% lower or if PMUS is reflecting early sharp action. Given H-193/H-194/H-200 showed 80–100% pass-through, betting on a stale opener surviving two days on primetime NFL is weak.
* **Scores:**
  * (a) Mechanism plausibility: **2/5** (primetime MNF MMs rarely leave stale openers for 48h; 1.5c is noise)
  * (b) Falsifiability: **4/5** (clean kickoff bar, though n=1 leg)
  * (c) Novelty: **3/5** (distinct from H-192 Sunday inactives, but just a single-game level gap)
  * (d) Expected edge / effort: **2/5** (2 Odds credits + 3 reads for +$0.05 at size 8)
  * (e) Viability: **2/5** (+0.58c net is razor-thin; devig error erases it)
  * (f) Meatiness: **2/5** (+$0.05 at size 8; +$0.29 at 50 contracts; Dec 28 catalyst)
  * (g) Executability: **5/5** (YES-side IOC works, 1c spread, 0.42c fee, size 8)
* **Total:** **20/35**

---

#### **P2 — Dec 27 NBA listing + B2B rest-news panel (PMUS)**
* **Efficient-Market / Model-Error Case:** H-200 (the exact same form on Dec 26 NBA) is already trending REJECT because PMUS tracked book-open at 80–100% pass-through. Assuming PMUS MMs will lag on B2B rest/injury news ignores that MMs subscribe to the same injury feeds and sharp action as sportsbooks, and 1c spreads across 12 games indicate active two-sided quoting.
* **Scores:**
  * (a) Mechanism plausibility: **3/5** (B2B rest-news is a real catalyst channel H-200 lacked, though prior evidence favors high pass-through)
  * (b) Falsifiability: **4/5** (clean 12-game panel test with <50% pass-through / >=2c dev bar)
  * (c) Novelty: **3/5** (builds on H-200 with a new B2B rest-news channel)
  * (d) Expected edge / effort: **3/5** (2 Odds credits, 3 reads across 12 games, targeting >=1.5c net/contract)
  * (e) Viability: **3/5** (if a B2B rest shock hits and PMUS lags, >=1.5c net is viable under the Dec 31 rebate)
  * (f) Meatiness: **3/5** (multiple potential legs, fast Dec 27 catalyst / Dec 28 verdict)
  * (g) Executability: **4/5** (YES-side IOC works, spread <=2c, size 5/leg; slightly penalized as specific legs aren't priced yet)
* **Total:** **23/35**

---

#### **P3 — PMUS BTC week Jan 1 $48k shoulder rich vs Deribit (PMUS, NO-side gated)**
* **Efficient-Market / Model-Error Case:** Comparing PMUS binary digitals to Deribit 1JAN27 smile-adjusted fair value (64.5c vs 62.0%, +2.5c) ignores binary-vs-vanilla replication costs, funding/basis, and Deribit's own spread/illiquidity at that strike. Crucially, the PMUS NO-side execution route is **UNVERIFIED**—this cannot be traded today and auto-kills if unverified by Dec 30.
* **Scores:**
  * (a) Mechanism plausibility: **4/5** (retail upside/lottery flow + flat-vol MM quoting vs Deribit smile is a real structural edge, corroborated by $51k +1.3c)
  * (b) Falsifiability: **4/5** (clear CLV / entry dev bar + hard Dec 30 kill switch)
  * (c) Novelty: **3/5** (distinct from H-202 daily shoulders and H-205 weekend tails)
  * (d) Expected edge / effort: **4/5** (free data, +1.52c/contract net)
  * (e) Viability: **4/5** (+1.52c net is the fattest edge in the slate; nobody wires Deribit smile to PMUS weeklies)
  * (f) Meatiness: **3/5** (2–4 strikes, trade by Dec 31 inside rebate, settles Jan 1)
  * (g) Executability: **1/5** (NO-side route UNVERIFIED; currently untradeable)
* **Total:** **23/35**

---

#### **P4 — Dec 26 NBA pregame residual cheap legs CHA/TOR (PMUS)**
* **Efficient-Market / Model-Error Case:** 0.9c devs (33.3c vs 34.2% CHA; 39.9c vs 40.8% TOR) sit squarely inside the 0.5–1.5c typical residual pregame noise observed in H-200. Net edges of +0.44c and +0.39c after rebated fees are indistinguishable from devigging error.
* **Scores:**
  * (a) Mechanism plausibility: **2/5** (sub-1c residuals are normal cross-market noise)
  * (b) Falsifiability: **3/5** (0.3c convergence bar on 2 legs is noisy)
  * (c) Novelty: **2/5** (very close to H-200 Dec 26 NBA panel)
  * (d) Expected edge / effort: **2/5** (1 Odds credit already pulled, but ~+$0.03/leg is tiny)
  * (e) Viability: **2/5** (+0.4c net is too thin to survive model error)
  * (f) Meatiness: **2/5** (tiny dollar edge, 2 legs, settles Dec 26)
  * (g) Executability: **5/5** (0.1c spread, YES-side IOC works, size 6–7)
* **Total:** **18/35**

---

#### **P5 — Dec 27 NFL Sunday level-dev panel, ARI cheap leg (PMUS)**
* **Efficient-Market / Model-Error Case:** All 9 Sunday legs have devs <=1.1c, which proves PMUS is already efficient. ARI at 28.5c mid vs 29.6% consensus (-1.1c) yields +0.18c/contract net after the 0.42c rebated fee—effectively zero edge and smaller than devigging variance.
* **Scores:**
  * (a) Mechanism plausibility: **1/5** (9/9 legs <=1.1c shows efficiency, not mispricing)
  * (b) Falsifiability: **3/5** (clean kickoff bar, but testing a 0.18c edge is drowned in noise)
  * (c) Novelty: **2/5** (shares reads with H-192 Sunday inactives panel)
  * (d) Expected edge / effort: **1/5** (+0.18c/contract / ~$0.014 at size 8 is not worth tracking)
  * (e) Viability: **1/5** (unviable; sub-0.2c net edge)
  * (f) Meatiness: **2/5** (Dec 27 catalyst, negligible expected dollars)
  * (g) Executability: **5/5** (YES-side IOC works, 1c spread, size 8)
* **Total:** **15/35**

---

### Ranking (Best-First) & Two Strongest

1. **P2 — Dec 27 NBA listing + B2B rest-news panel (23/35):** Best immediately executable shot; adds a real B2B rest-news catalyst channel to H-200 with a fast Dec 27 verdict.
2. **P3 — PMUS BTC week Jan 1 $48k shoulder rich vs Deribit (23/35):** Fattest structural net edge (+1.52c/contract) and free data, gated entirely on verifying the NO-side route by Dec 30.
3. **P1 — MNF Dec 28 NYG YES level gap (20/35):** Executable, but +0.58c net on a single primetime NFL leg 48h out is likely devig noise.
4. **P4 — Dec 26 NBA pregame residual cheap legs CHA/TOR (18/35):** Sub-1c residuals (+0.4c net) are within normal H-200 noise.
5. **P5 — Dec 27 NFL Sunday level-dev panel, ARI cheap leg (15/35):** +0.18c net edge is indistinguishable from zero.

**Two Strongest:** **P2** and **P3**.

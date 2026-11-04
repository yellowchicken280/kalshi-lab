# Gemini Flash triage — 2026-11-04 daily hypothesis run

## Prompt

PITCHES — 2026-11-04 daily hypothesis run (5 screened pitches for Flash triage)

P1 — Kalshi NBA moneylines trade wide vs book consensus (trade-track)
Mechanism: Kalshi's NBA book is thinner than its NFL book (fewer makers, less volume). S-014 day-1 (Nov 4 games, entered TRIAL Nov 3): 10 legs, mean |dev| 1.34c vs the NFL baseline ~0.5c (H-034: 0.32c), largest leg DAL +3.12c (2c spread). Retail NBA flow chases favorites while the multi-book consensus prices off deeper models.
Counterparty: Kalshi NBA retail flow + the thin NBA maker set.
Why-it-survives: the NFL moneyline agreement does not transfer — NBA Kalshi books are thinner, and nobody runs a daily NBA screen (S-014 just entered TRIAL). The test separates the venue (NBA thin) from the sport.
Economics: 1-2c spreads; taker fee ~1.7c at 50c; fade only at |dev| >= 3.5c (trade rule, like H-056); at the $13.29 cap ~26 contracts at 50c ~= $0.90/trade on a 3.5c dislocation.
Catalyst: NBA slate nightly Nov 5-9. Hard window: Nov 5-9, verdict Nov 10. Verdict bar: mean |dev| >= 1.0c AND >=3 legs at |dev| >= 3.5c -> CONFIRM as a screen; mean |dev| <= 0.5c -> REJECT. Sample: ~25-30 legs over 5 days. Cost: ~1 Odds API credit/day (S-014).
Trade shape: leg = largest-|dev| KXNBAGAME leg each day, side = fade the Kalshi-rich side, spread <=2c, fee ~1.7c, size ~26 contracts at 50c, route marketable via CA-egress prod client (Sports).

P2 — December FOMC hike leg: Kalshi vs PMUS cross-venue gap (trade-track)
Mechanism: H-037 tested the HOLD leg (INCONCLUSIVE, n=7, mean |dev| 0.93c between bars); the HIKE leg is where the Dec 9 repricing actually happens (Kalshi Dec-H25 moved 73.5c -> 76.5c on the Oct 28 decision). PMUS's Dec +25bp leg is a separate rebate-backed book; the two hike books can disagree persistently.
Counterparty: December back-month makers on each venue.
Why-it-survives: back-month books get less quoting attention; the venues' Dec books are not fungible; H-053 showed Kalshi tracks FedWatch (dev 1.0c) but never tested Kalshi vs PMUS on the hike leg itself.
Economics: Dec-H25 ~70c, 1c spread, 2c taker fee; a >=3c gap at 9 contracts (probationary cap) ~= $0.27/trade. The >=2c test bar is a screen, not a trade; trade rule needs >=5c.
Catalyst: Nov 18 FOMC minutes (moves the Dec leg); Dec 9 meeting. Hard window: Nov 4-18, verdict Nov 19. Verdict bar: mean |dev| >= 2c -> CONFIRM; <= 1c -> REJECT. Sample: ~10 daily reads. Cost: free (Kalshi + PMUS gateway).
Trade shape: leg KXFEDDECISION-26DEC-H25, side BUY YES if Kalshi sits >=5c below PMUS (SELL if above), spread 1c, fee 2c, size 9 contracts, route marketable via CA egress (Economics).

P3 — Paris home-nation premium: Gamma prices French players rich vs Kalshi (validation-track)
Mechanism: Gamma's global user base overprices French players at home (Paris Masters); Kalshi's US-only base does not. H-031's Ningbo design failed on n=0 treatment (no Chinese player in the draw); Paris HAS French players in R2/R3 (Fils, Humbert, Rinderknech, Halys).
Counterparty: n/a (validation-track). Why-it-survives: the H-031 lesson (pre-verify the treatment exists in the draw) is satisfied — the draw contains the treatment — and the demographic mechanism belongs on the global venue (Vinny's 2026-10-20 correction).
Economics: n/a (validation; Gamma is a fair-value reference, not executable for US persons).
Catalyst: Paris R2 Nov 4, R3 Nov 5, QF Nov 6. Hard window: Nov 4-6, verdict Nov 7. Verdict bar: mean (Gamma - Kalshi) on French-player legs >= 2c vs non-French controls ~0 -> CONFIRM; <= 0.5c -> REJECT. Sample: ~4-6 French legs + controls. Cost: free (Gamma + Kalshi).
Trade shape: none (validation-track).

P4 — CPI ladder term structure: November sigma vs October sigma (validation-track)
Mechanism: adjacent monthly ladders' fitted sigmas should be similar (same underlying monthly vol process). If the November ladder's sigma sits persistently above the October ladder's, makers quote November off a stale vol vintage. Uses NO nowcast — avoids the Nov 2 unanchored-early-month-nowcast kill.
Counterparty: n/a (validation-track). Why-it-survives: nobody compares adjacent monthly ladders' fitted sigmas; the October sigma is observable (~0.09) and the November ladder becomes the front month after the Nov 10 print.
Economics: n/a (validation; the sigma gap maps to off-ATM legs, not a clean ATM trade).
Catalyst: October CPI print Nov 10 (November ladder becomes front). Hard window: Nov 4-10, verdict Nov 11. Verdict bar: mean (sigma_Nov - sigma_Oct) >= 0.05pp -> CONFIRM; <= 0.02pp -> REJECT. Sample: ~5 daily reads. Cost: free (Kalshi only).
Trade shape: none (validation-track).

P5 — December hike-leg taker flow predicts the next-day move (trade-track)
Mechanism: the Kalshi trade tape (S-034, ACTIVE) shows one-sided taker flow on the Dec hike leg (H25 was 77% YES into the Oct 28 decision, 680 vs 198 taker trades). If the flow is informed, the next-morning mid moves in the flow's direction; if noise, it does not. The tape is public but nobody in the lab prices flow.
Counterparty: the taker flow itself (informed vs noise — the test separates them by the next-day move).
Why-it-survives: flow imbalance is a real signal on thin back-month books; the quote-only lab has never tested it; executed trades are a different data type from quotes.
Economics: Dec-H25 ~70c, 1c spread, 2c fee; a 3c next-day move at 9 contracts ~= $0.27/trade; repeats into Dec 9. Trade rule: follow the imbalance only when >=70% one-sided AND >=500 contracts/day.
Catalyst: Nov 18 FOMC minutes (flow builds into it). Hard window: Nov 4-10 (first week), verdict Nov 11. Verdict bar: next-day move follows the imbalance sign on >=4 of 5 days with mean |move| >= 2c -> CONFIRM; <=2 of 5 -> REJECT. Sample: 5-6 daily flow reads. Cost: free (keyless tape, paced pull).
Trade shape: leg KXFEDDECISION-26DEC-H25, side = flow direction (BUY YES on >=70% YES imbalance), spread 1c, fee 2c, size 9 contracts, route marketable via CA egress (Economics).

## Response (gemini-3.8-flash, thinking-level low)

Here is the red-team analysis assuming high market efficiency and proposers’ model error.

---

### Red-Team Assessments & Scores

```
Scoring Rubric (1 = Completely unviable / invalid / broken; 5 = Exceptional edge / bulletproof test)
(a) Mechanism Plausibility | (b) Falsifiability | (c) Novelty | (d) Edge / Effort 
(e) Viability | (f) Meatiness | (g) Executability
```

---

#### P1 — Kalshi NBA moneylines trade wide vs book consensus (trade-track)
* **The Proposer's Model Error (Red Team):**  
  The 1.34¢ mean deviation is an artifact of stale quote comparison and wide taker friction, not genuine structural mispricing. Kalshi books update via resting maker limit orders; multi-book consensus (The Odds API) incorporates fast offshore moves before Kalshi market makers re-peg. The 3.12¢ Dallas outlier reflects bid-ask midpoint measurement error during an active line move or illiquidity. Taker fees are ~1.7¢ each way (or 1.7¢ at 50¢), meaning a 3.5¢ dislocation has at best a ~0.1¢–0.5¢ net edge after accounting for slippage, quote staleness, and spread crossing (1–2¢). Furthermore, in-play and fast sports consensus arbs decay before slow egress routes can execute.
* **Scores:**  
  * (a) Mechanism Plausibility: **3/5** (Retail favorite chasing exists, but makers manage line exposure).  
  * (b) Falsifiability: **4/5** (Clear quantitative bars and quick slate of 25–30 legs).  
  * (c) Novelty: **3/5** (Derivative of H-034 NFL, but applied to a distinct, thinner book).  
  * (d) Edge / Effort: **3/5** (Cheap screen, but razor-thin net margin).  
  * (e) Viability: **2/5** (Taker fee of ~1.7¢ + 1.5¢ half-spread eats 3.2¢ of a 3.5¢ dev).  
  * (f) Meatiness: **3/5** (Daily volume and capacity exist, but capped tightly at modest portfolio sizes).  
  * (g) Executability: **3/5** (Marketable orders hit resting stale quotes; high fill-rejection/adverse selection risk).

---

#### P2 — December FOMC hike leg: Kalshi vs PMUS cross-venue gap (trade-track)
* **The Proposer's Model Error (Red Team):**  
  The ledger firmly demonstrates that liquid cross-venue gaps default to consensus (0.25¢–0.44¢, per H-030/H-032/H-034), and H-053 already showed Kalshi tracks CME FedWatch within 1.0¢. Kalshi and PMUS market makers are running identical pricing models off FedWatch / SOFR curves. Dec-H25 is a 70¢ contract: crossing a 1¢ spread plus 2¢ taker fees demands a sustained **>5¢ dislocation** just to clear round-trip breakeven. A persistent 5¢ structural gap on a headline macro event is pure fantasy; any observed 2¢ gap is non-executable midpoint noise between non-synchronized quote snaps.
* **Scores:**  
  * (a) Mechanism Plausibility: **1/5** (FedWatch arbitrage keeps institutional rate quotes linked tightly).  
  * (b) Falsifiability: **4/5** (10-day daily reads cleanly confirm whether gap exceeds 1¢ or 2¢).  
  * (c) Novelty: **2/5** (Duplicative in spirit of H-037 HOLD leg and macro cross-venue screens).  
  * (d) Edge / Effort: **2/5** (Zero dollar capture expected; friction exceeds divergence).  
  * (e) Viability: **1/5** (No sustained 5¢ gap exists; negative expected yield after 2¢ fee).  
  * (f) Meatiness: **1/5** (Cap of 9 contracts generates pennies even if an impossible 5¢ gap occurred).  
  * (g) Executability: **2/5** (Illiquid back-month books mean executing requires crossing wide maker spreads).

---

#### P3 — Paris home-nation premium: Gamma prices French players rich vs Kalshi (validation-track)
* **The Proposer's Model Error (Red Team):**  
  The pitch commits the classic "attention / demographic bias" mistake (already 0–3 in the ledger: H-007, H-008, H-018). Global market makers on Gamma (Polymarket / external) do not hand out free equity to retail French fans; professional liquidity providers peg match probabilities to sharp tennis exchange models (Pinnacle/Betfair). The sample size is practically unworkable: $N=4\text{ to }6$ total legs across 3 days yields zero statistical power, where single-break variance swamps any 2¢ demographic signal.
* **Scores:**  
  * (a) Mechanism Plausibility: **1/5** (Demographic/home-nation retail bias hypotheses have consistently failed across all venues).  
  * (b) Falsifiability: **2/5** (Tiny sample size, $n=4\text{--}6$, is statistically dead on arrival).  
  * (c) Novelty: **2/5** (Direct rehash of H-031 demographic tilt mechanism).  
  * (d) Edge / Effort: **2/5** (Free collection, but yields zero actionable alpha).  
  * (e) Viability: **1/5** (Pure validation; unexecutable for US entities on Gamma anyway).  
  * (f) Meatiness: **1/5** (Zero capacity, no trade track).  
  * (g) Executability: **1/5** (Non-executable structural observation only).

---

#### P4 — CPI ladder term structure: November sigma vs October sigma (validation-track)
* **The Proposer's Model Error (Red Team):**  
  The underlying assumption that adjacent months should share identical fitted implied volatilities is mathematically and macroeconomically incorrect. The October CPI print is days away (Nov 10), meaning October's ladder pricing reflects realized high-frequency data and terminal resolution compression (decaying variance). In contrast, the November CPI print is 36+ days away, with an unprinted October number serving as a compounding base uncertainty, alongside higher macro variance. A sigma premium of $\ge 0.05$pp on the forward month is not "maker staleness"—it is standard term-structure vol premium.
* **Scores:**  
  * (a) Mechanism Plausibility: **2/5** (Confuses forward term-structure variance with maker quote staleness).  
  * (b) Falsifiability: **4/5** (Sigma is easily fitted and compared mathematically over 5 days).  
  * (c) Novelty: **4/5** (Clean mathematical approach looking at fitted sigma rather than unanchored nowcasts).  
  * (d) Edge / Effort: **2/5** (Low effort, but validation-track on non-ATM legs leaves trading translation ambiguous).  
  * (e) Viability: **2/5** (Even if confirmed, mapping fitted implied volatility to tradeable multi-strike spreads after fees is problematic).  
  * (f) Meatiness: **1/5** (No capacity or execution path provided).  
  * (g) Executability: **2/5** (Constructing multi-leg volatility spreads across illiquid strikes on Kalshi bleeds immense fee drag).

---

#### P5 — December hike-leg taker flow predicts the next-day move (trade-track)
* **The Proposer's Model Error (Red Team):**  
  Kalshi retail taker flow is uninformed noise, not institutional toxic order flow. Institutional rates flow trades via CME/CBOE futures and SOFR swaps; what Kalshi prints is small retail retail-chasing (e.g., 77% YES buying *after* hawkish headlines, buying the local top). In addition, using an arbitrary next-day open/mid mark in low-volume back-month contracts exposes the test to artificial mark-to-market drift caused by wide maker quoting spreads rather than true continuous price discovery.
* **Scores:**  
  * (a) Mechanism Plausibility: **2/5** (Prediction-market retail takers are generally noise traders, not informed movers).  
  * (b) Falsifiability: **4/5** (Tape and midprints are logged; directionality over 5 days is straightforwardly scored).  
  * (c) Novelty: **4/5** (First hypothesis using active taker tape / order-flow imbalance instead of static resting quotes).  
  * (d) Edge / Effort: **3/5** (Cheap programmatic scrape via S-034; clean trade-rule logic).  
  * (e) Viability: **2/5** (2¢ fee + 1¢ spread requires consistent 3¢+ sustained continuation, which retail flow rarely produces).  
  * (f) Meatiness: **2/5** (Near catalyst, but modest contract cap limits gross PnL).  
  * (g) Executability: **4/5** (Direct marketable trade rule targeting a single specific leg).

---

### Final Ranking (Best to Worst)

1. **P1 (Kalshi NBA Moneylines vs Book Consensus)** — The only candidate with a verified non-zero historical baseline (S-014), clear external ground truth (consensus odds), and an actionable, high-turnover trade design (despite tight net-fee friction).
2. **P5 (Dec Hike-Leg Taker Flow Predicts Next-Day Move)** — Highly novel mechanic leveraging a live tape (S-034) with an explicit directional execution rule, though threatened by retail flow noisiness.
3. **P4 (CPI Ladder Term Structure Sigma)** — A methodologically clean, nowcast-free validation pitch, marred by theoretical ignorance of normal term-structure volatility upward slopes.
4. **P2 (Dec FOMC Hike Leg Kalshi vs PMUS Gap)** — Flawed belief that a 5¢ cross-venue arb exists in a macro market tethered by institutional FedWatch models; fails all net-fee tests.
5. **P3 (Paris Home-Nation Demographic Premium)** — Unsound mechanism (attention/demographic biases are 0–3), near-zero sample size ($n=4\text{--}6$), and completely unexecutable.

---

### The Two Strongest Hypotheses

* **P1 (Kalshi NBA Moneylines)**: Has a live signal baseline in trial, clear external bookmaker calibration, and an explicit threshold rule ($\ge 3.5¢$) designed to survive exchange friction.
* **P5 (December Hike-Leg Taker Flow)**: Breaks new ground on the ledger by testing flow toxicity/momentum over static quotes, featuring a hard trade shape and strict quantitative gates.

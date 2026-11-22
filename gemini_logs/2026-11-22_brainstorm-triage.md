# Brainstorm triage — 2026-11-22 (kalshi-hypothesis-daily)

Model: gemini-3.8-flash, thinking-level low. Call: gemini_ask.py (exit 0).

## Prompt (verbatim)

Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only.
Rank them best-first with one-line reasons and name the TWO strongest.

Context (today, Sun Nov 22 2026, all times PT; demo-only lab, $100 play-money book; probationary cap max(2.5% of book, $2.50) = $2.50; trade bar is +EV after fees with net edge >= 5c at execution for trade-track):
- BTC bounced +2.07% overnight ($59,938.76 -> $61,179.31); Deribit 23NOV26 ATM IV 63.03%; the daily ladder compressed -21.5% (sigma $725 vs time-scaled Deribit $923.7) on the Sunday close; max tail dev +7.71c at T60499.99.
- H-107 (BTC crash-weekend sigma split, verdict Nov 24): weekend mean -10.5% (Sat +0.5%, Sun -21.5%). H-094 (ETH daily weekend split, verdict Nov 25): weekend mean -8.75% vs weekday +9.7%.
- H-104 (Mar H25 crash-day beta, verdict Dec 5): crash day 1 PERSISTED — Mar fell -11.0c on the crash day and a further -3.0c over 2 days (0% reverted); Mar H25 now bid 44 / ask 50, spread 6c.
- H-106 (T-017 basis-risk test, verdict Nov 29): close-scaled dev -21.5% vs expiry-scaled -54.6%, gap 33.1pp (was 44.0pp); the gap is dominated by the fixed horizon ratio sqrt(15.03/5.03) = 1.73x.
- H-089 (clean-day IV-response, verdict Nov 29): 1 clean day scored of 2 (Nov 16, ratio +12.6%); today was NULL (IV -0.03pp, index +2.07%).
- H-090 (payrolls Dec 4 -> Mar H25 leg) is QUEUED, confirmation deadline Dec 1. Next prints: Oct Core PCE Nov 25, payrolls Dec 4, Nov CPI Dec 10, FOMC Dec 8-9.
- S-062 (Fear & Greed) trial closes Nov 23 with 0 consumptions so far; the index has sat at 11-12 Extreme Fear on every pull.
- Killed / do-not-recycle: T-018 (Nov CPI center-leg fade) was KILLED Nov 18 — the nowcast is cumulative state, not a second draw; do not re-pitch the T0.1/T0.0 ladder legs as a trade. H-056 (NFL injury attribution) REJECTED Nov 10. Sums/adding-up, definitional identities, attention, and cross-venue gaps without a settlement screen are dead families.

PITCH 1 (trade-track) — Sunday wings fade (H-107's trade shape). Mechanism: on Sunday closes the BTC daily ladder compresses vs Deribit (today -21.5%), so the ~1-sigma wings are cheap vs the Deribit-implied probability; the counterparty is weekend market makers quoting a compressed sigma. Leg: the ~+0.9-sigma wing YES on the next Sunday ladders (KXBTCD-26NOV2917 / 26DEC0617 equivalent), side YES at the ask, hold to the 17:00 ET close (settlement exit, no exit spread). Live exemplar today: KXBTCD-26NOV2217-T61999.99 ask 13c vs Deribit-implied fair 18.7c (strike +$820.68, z=0.89 on Deribit sigma $923.7); fee at 13c = 1c; NET EDGE +4.7c — BELOW the 5c bar (the next wing out, T62249.99 ask 8c vs fair 12.3c, nets +3.3c; the mid wing T61749.99 nets +2.8c). Size at probationary cap: $2.50 / 13c = 19 shares; expected dollars if fair: 19 x 4.7c = $0.89. Hard window Nov 23-Dec 6. Verdict bar: net edge >= 5c on >= 2 of 2 Sunday closes AND >= 1 wing settles in-the-money. Sample: 2 Sunday closes (Nov 29, Dec 6). Pre-arm bar: Nov 29 morning read shows net >= 5c AND the Nov 22 wing (T61999.99) settles in-the-money. Counterparty: weekend market makers quoting compressed sigma. Why-it-survives: the weekend book is thin and Deribit trades continuously while the ladder reprices only on flow. Economics: honest net +4.7c best case today — sub-bar; the trade only clears if the next Sunday's compression is deeper than today's -21.5%.

PITCH 2 (trade-track) — Mar H25 crash-day persistence follow (H-104's trade shape). Mechanism: a BTC crash day reprices the Mar hike leg -11c and the move PERSISTS (0% reverted in 2 days, fell a further -3c) — the crash-day move is information, not a spread artifact, so the follow trade is to be short Mar right after the next crash day. Leg: KXFEDDECISION-27MAR-H25, side NO at ask 56c (YES bid 44 / ask 50, spread 6c). Fee at 56c = 2c. Size at probationary cap: $2.50 / 56c = 4 shares. Expected dollars: the further drift after crash day 1 was -3c over 2 days; gross +3c, fees 2c in + 2c out, exit spread 6c -> NET ~-1c to +2c — BELOW the 5c bar. Hard window Nov 23-Dec 5. Verdict bar: the follow captures >= 5c net on >= 2 of 3 crash days. Sample: 3 crash days. Pre-arm bar: 2 of 3 crash days persist >= 80%. Counterparty: the flow that sold Mar on the crash day (positioning unwind per S-043 COT data). Why-it-survives: nobody wires crash-day persistence into a Mar-leg follow. Economics: honest net is negative-to-+2c — the persistence is real but the drift after the crash is too small and the 6c spread eats it.

PITCH 3 (validation-track) — Dec-leg payrolls response (M-01 untested slot: jobs print -> Dec leg). Mechanism: the print-response mechanism (M-01) is confirmed on the Dec leg for CPI (H-070: 81% of the futures move) but never tested for a JOBS print on the FRONT (Dec) leg — the Dec leg is near-decided (89.5c) so its response is capped and may be zero, which would bound M-01's scope. Adjudicates H-090 (payrolls Dec 4 -> Mar H25 leg, QUEUED). Test: score the Dec H25 leg's print-window move on the Nov 25 Core PCE print and the Dec 4 payrolls print against the ZQ-implied move. No trade leg (measurement only — the Dec leg is near-decided). Hard window Dec 1-5. Verdict bar: the Dec leg's print-window move within 2c of the ZQ-implied move on both prints, AND the Jan/Mar responses consistent in sign. Sample: 2 prints. Counterparty: n/a (validation). Why-it-survives: n/a. Economics: n/a — this adjudicates H-090's design, it is not a trade.

PITCH 4 (validation-track) — 5-day ladder basis-risk control (adjudicates H-106). Mechanism: H-106's 33.1pp gap may be a fixed horizon artifact (close 5.03h vs expiry 15.03h, ratio 1.73x) rather than real basis risk. The control: run the identical close-vs-expiry scaling on the 5-day ladder (KXBTCD-26NOV2717, close 125.03h vs expiry ~135h, ratio ~1.08x — nearly 1). If the 5-day gap is ~0pp while the daily gap is ~33pp, the gap is horizon-driven; if the 5-day gap is also ~30pp, the basis risk is real. Adjudicates H-106 (verdict Nov 29). Uses the H-093/H-099 reads already collected (no new data cost). Hard window Nov 23-27. Verdict bar: 5-day gap mean |gap| <= 5pp (horizon-driven) vs >= 20pp (real basis risk). Sample: 5 closes (Nov 23-27). Counterparty: n/a (validation). Why-it-survives: n/a. Economics: n/a — this decides whether H-106's gap is tradable at all.

PITCH 5 (validation-track) — H-089 sentiment-gated clean-day ratio (adjudicates H-089; consumes S-062). Mechanism: H-089's clean-day definition has no sentiment leg, and the Fear & Greed index has sat at 11-12 (Extreme Fear) on every pull — if extreme-fear clean days respond differently from neutral ones, the IV-response ratio is confounded by sentiment; if they don't, the sentiment gate is worthless and S-062's trial should be REJECTED. Test: score H-089's clean days with the F&G gate (exclude F&G <= 20) and compare the gated vs ungated IV-response ratio. Adjudicates H-089 (verdict Nov 29) and gives S-062 its trial consumption before its Nov 23 deadline. Hard window Nov 23-29. Verdict bar: >= 2 clean days scored, and either the gated ratio differs from ungated by >= 10pp (gate matters) or the gate excludes 0 days (gate is vacuous — S-062 rejected). Sample: 2 clean days. Counterparty: n/a (validation). Why-it-survives: n/a. Economics: n/a — this adjudicates H-089's gate and S-062's trial.

## Response (verbatim)

### Red-Team Analysis of Candidate Hypotheses

---

### Pitch 1: Sunday Wings Fade (Trade-Track)
* **Efficient Market / Model-Error Counter-Argument:**
  The apparent +4.7c edge on $T61999.99 is model error driven by treating Deribit’s flat ATM IV (63.03%) as a Gaussian distribution. Crypto returns exhibit heavy tails, weekend illiquidity, and negative jump risk. Deribit’s smile/skew for weekend expirations prices out-of-the-money upside wings lower than a Gaussian ATM projection. Kalshi market makers are not quoting a "compressed sigma"; they are pricing a truncated realization window over a dead-volume Sunday close. Furthermore, the proposer notes net edge is +4.7c—failing the hard 5c trade-track bar today.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **3** (Structural weekend flow mismatch exists, but smile/kurtosis model error explains most of the delta).
  * (b) Falsifiability: **4** (Directly testable over 2 Sunday closes with settlement outcome).
  * (c) Novelty: **3** (Derivative execution shape of H-107/H-094).
  * (d) Expected Edge / Collection Effort: **2** (Net edge +4.7c fails the 5c bar; relies on tail settlement).
  * (e) Viability: **2** (Fails net edge bar; tail event risk eats the thin edge over repeated samples).
  * (f) Meatiness: **1** ($0.89 expected dollars at a $2.50 probationary cap).
  * (g) Executability: **3** (Executable leg, but fails current pre-arm bar of net edge $\ge$ 5c).

---

### Pitch 2: Mar H25 Crash-Day Persistence Follow (Trade-Track)
* **Efficient Market / Model-Error Counter-Argument:**
  The proposer conflates a low-frequency macro regime shift with an executable momentum edge. Mar H25 dropped 11c on the crash day and 3c thereafter because macro rate expectations adjusted to systemic risk. Entering *after* the crash day pays an ask of 56c against a 6c spread (YES 44/50). As the proposer admits, a 3c gross follow move yields $-1$c to $+2$c after 2c taker fees each way plus spread. The market is not mispricing the follow; it prices a wide bid-ask spread that strictly dominates the post-crash drift.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **2** (Post-crash macro drift exists, but the trade cannot outrun the spread).
  * (b) Falsifiability: **4** (Clear quantitative persistence threshold over 3 crash days).
  * (c) Novelty: **2** (Recycled follow shape of H-104).
  * (d) Expected Edge / Collection Effort: **1** (Negative-to-negligible net edge vs. high collection latency).
  * (e) Viability: **1** (Structurally unviable after 6c spread and 4c round-trip fees).
  * (f) Meatiness: **1** (Negative expected dollars on 4 shares).
  * (g) Executability: **1** (Cannot clear the 5c net hurdle at current market microstructure).

---

### Pitch 3: Dec-Leg Payrolls Response (Validation-Track)
* **Efficient Market / Model-Error Counter-Argument:**
  Dec H25 is trading at 89.5c (near-decided). Testing an asymptotic boundary leg for a print response is a model misspecification: delta approaches zero near the bound ($P \to 1.0$). If Dec H25 barely moves on a payrolls shock, it tells us zero about M-01’s general transmission mechanism or H-090’s Mar H25 design; it simply reflects option gamma/delta collapse on a near-certain outcome.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **3** (Print response exists, but front-leg boundary pinning dampens the signal).
  * (b) Falsifiability: **4** (Clean benchmark against ZQ-implied moves on Nov 25 and Dec 4).
  * (c) Novelty: **4** (Unexplored boundary parameter of the M-01 mechanism).
  * (d) Expected Edge / Collection Effort: **4** (Low effort, high diagnostic utility for calibrating H-090).
  * (e) Viability: **3** (Validation only; prevents misallocation in front-leg rate trades).
  * (f) Meatiness: **2** (Zero immediate dollar PnL; downstream risk control only).
  * (g) Executability: **4** (Readily observable public prints and market marks).

---

### Pitch 4: 5-Day Ladder Basis-Risk Control (Validation-Track)
* **Efficient Market / Model-Error Counter-Argument:**
  The proposer’s core hypothesis—that H-106's 33.1pp gap is mostly a mechanical horizon ratio mismatch ($\sqrt{15.03/5.03} \approx 1.73$) rather than real basis risk—is likely completely true. The red-team objection is that this should have been caught analytically before building a hypothesis: dividing a 5-hour variance by a 15-hour variance and calling the discrepancy "basis risk" is a basic model failure. However, proving this definitively using the already-collected 5-day series cleanly kills or respecifies the entire H-106 line.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **5** (Mathematically tight: comparing horizon ratios isolates variance scaling from structural venue basis).
  * (b) Falsifiability: **5** (Decisive threshold: $\le$5pp kills basis risk; $\ge$20pp confirms it).
  * (c) Novelty: **4** (Orthogonal diagnostic isolating horizon scaling artifact in H-106).
  * (d) Expected Edge / Collection Effort: **5** (Zero marginal data cost; uses existing H-093/H-099 collection).
  * (e) Viability: **4** (Crucial gating diagnostic to prevent deploying capital on an artifact).
  * (f) Meatiness: **2** (Validation only; protects book capital).
  * (g) Executability: **5** (Data is already in hand; immediate execution).

---

### Pitch 5: H-089 Sentiment-Gated Clean-Day Ratio (Validation-Track)
* **Efficient Market / Model-Error Counter-Argument:**
  Fear & Greed (S-062) is a lagging, retail-weighted composite indicator that has zero structural link to Deribit/Kalshi institutional liquidity dynamics. With F&G glued at 11–12 across the entire window, conditioning an IV response on F&G $\le$ 20 creates zero sample variance. The gate will exclude 100% or 0% of observations, offering no statistical power. This pitch is merely a syntactic exercise to consume S-062 before its expiration deadline rather than a genuine structural thesis.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **1** (F&G is a retail meme-metric with no causal link to institutional crypto vol arb).
  * (b) Falsifiability: **3** (Trivially falsified/vacuous because F&G has zero variance across the sample).
  * (c) Novelty: **2** (Ad-hoc grafting of S-062 onto H-089).
  * (d) Expected Edge / Collection Effort: **2** (Low collection effort, but zero informational edge).
  * (e) Viability: **1** (Non-viable parameterization; risks over-fitting dead data).
  * (f) Meatiness: **1** (Validation only; zero economic impact).
  * (g) Executability: **4** (Metrics are measurable, but trial conditioning is vacuous).

---

### Ranked Hypotheses

1. **PITCH 4 (Validation-Track) — 5-day ladder basis-risk control**  
   *Reason:* Zero-cost diagnostic that mathematically isolates the $\sqrt{T}$ horizon artifact from true basis risk in H-106 with definitive falsification criteria.
2. **PITCH 3 (Validation-Track) — Dec-leg payrolls response**  
   *Reason:* High-utility diagnostic bounding M-01's delta limits near terminal boundaries before capital commits to the queued H-090 payroll trade.
3. **PITCH 1 (Trade-Track) — Sunday wings fade**  
   *Reason:* Mechanically plausible volatility skew mispricing, but currently disqualified by failing the $\ge$5c net edge bar (+4.7c actual).
4. **PITCH 2 (Trade-Track) — Mar H25 crash-day persistence follow**  
   *Reason:* Completely non-executable as a trade; the 6c spread and round-trip fees fully consume the post-crash drift.
5. **PITCH 5 (Validation-Track) — H-089 sentiment-gated clean-day ratio**  
   *Reason:* A forced consumption of a dead retail indicator (S-062) with zero empirical variance in the evaluation window.

---

### The Two Strongest Hypotheses

* **PITCH 4 (5-day ladder basis-risk control):** Decisive, costless diagnostic that determines whether H-106 is trading a mathematical artifact or a genuine venue dislocation.
* **PITCH 3 (Dec-leg payrolls response):** Essential calibration test that defines the terminal-boundary limits of M-01 ahead of H-090's Dec 4 execution.
---
Stderr tail:

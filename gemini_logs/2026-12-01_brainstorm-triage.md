Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only. Rank the five and name the top two. Be blunt: a pitch that fails (e) or (g) is dead, not "interesting".

Context: Kalshi demo-account lab, $100 play-money book. Probationary position cap: max loss max(2.5% of venue book, $2.50). Taker fee = ceil(0.07 * contracts * P * (1-P)) cents per contract. Live families: cross-venue, btc-vol, fed-term-structure, cpi-ladder, weather, print-response. Recent verdicts today: H-095 INCONCLUSIVE (crash-day fade unpowered), H-104 REJECTED (Mar crash-day move is a real repricing), H-115 REJECTED (5-day ladder tracks Deribit), H-128 REJECTED (pure-vega joint trigger 0-for-17). H-092 (Nov CPI ladder vs nowcast) is still TESTING, verdict Dec 10. H-088 (Dec CPI ladder mu vs nowcast) is TESTING, pre-arm bar is a Dec 2 read in the same direction >=0.03pp. H-081 (PMUS Nov CPI legs vs Kalshi T0.2) is live at a 1.5c dead heat. H-123 (FOMC decision-day Jan-leg lag) is TESTING; H-133 (Dec-leg version) drafts by Dec 8. H-110/H-132 (BTC wing IV-response) have missed 7 straight days of 07:00 PT wing capture — no read owner. The Nov 25 PCE print-time protocol failed (no T+2m/T+120m reads); the fix must run Dec 4 (payrolls, 8:30 AM ET, BLS-verified). ZQ benchmark (Yahoo fallback, fresh Nov 30 close): Dec hike 94.3%, Jan buckets 33.7/62.7/3.7, Mar hike 46.4%. Dec nowcast CPI 0.4145% (core 0.2379%), day-1-of-month vintage, unanchored.

PITCH 1 — ETH fixed-expiry IV-response wing (trade-track). Mechanism (M-09 IV-sensitivity, M-03 BTC weekend compression generalized to the other crypto ladder): on clean days when Deribit ETH IV rises, the ETH daily ladder's fitted sigma lags — the same under-response H-110/H-132 test on BTC — because ETH makers price off the expiry-after-close ATM IV, which mixes the term-structure slope with any genuine IV move. A fixed-expiry IV construction (S-085, Deribit 11DEC26 ETH ATM IV) removes the roll confound that killed H-110's Nov 25 and Nov 29 sessions (both were expiry rolls, not repricings). Counterparty: ETH ladder makers running the roll-contaminated IV series. Why it survives: the ETH book is thin and slow — the Dec 2 close ladder (KXETHD-26DEC0217) was listed but entirely unquoted (all legs "initialized", no bids/asks) at 09:10 PT Dec 1, while the BTC ladder was quotable at 08:06 PT; thin makers do not reprice IV intraday. Economics: NO executable price today (book unquoted), so no edge can be stated — the entry goes QUEUED behind the wing-capture fix, and the first executable read prices the wing (the BTC analogue wing, T-5% strike, trades ~20/21). Catalyst: clean IV-rise sessions, daily. Hard window Dec 2–16, verdict Dec 17. Verdict bar: CONFIRM if fixed-expiry R_rise <= 0.5 on >=3 of 5 clean sessions; REJECT if >= 0.8 on >= 3 of 5. Sample: 5 clean sessions. Pre-arm bar: N>=3 clean sessions + >=1 executable wing quote with net edge >0c. Owner: hypothesis job + the H-110/H-132 wing-capture fix, due Dec 5.

PITCH 2 — Global-venue Fed market as the leading indicator (validation-track; adjudicates H-123/H-133). Mechanism (M-05 Fed term-structure + cross-venue): the polymarket.com (global, non-US) Fed market moves first on decision days; the ZQ strip lags it by minutes, so H-123's "Jan-leg lag" may be a benchmark artifact rather than a Kalshi lag — if the global book leads ZQ, the H-123 trade is not real. Counterparty: none — validation only; the payoff is killing or confirming the H-123/H-133 pre-arm bars before the Dec 9 decision. Why it survives: the global book is a separate venue with its own flow and no reason to wait for ZQ; the ZQ strip is a computed benchmark that reprices on futures prints. Economics: validation only, no trade, no fee — cost is one S-084 trial construction (polymarket.com Fed strip, free public API) and three timed reads. Catalyst: Dec 9 FOMC decision (Dec 4 payrolls as a dry run). Hard window Dec 4–9, verdict Dec 10. Verdict bar: CONFIRM (leading indicator real) if the global book moves >=2c before the ZQ strip on >=2 of 3 scored events; REJECT if it never leads. Sample: 3 events. Pre-arm bar: S-084 trial day-1 lands Dec 4 (the global strip construction). Needs S-084 ACTIVE by Dec 4.

PITCH 3 — Dec CPI center-leg fade (trade-track; H-092 design on the Dec ladder). Mechanism (M-06 CPI mu anchoring): the Dec headline ladder's fitted mu (0.04%) sits 0.3745pp below the Dec nowcast (0.4145%) — the same anchor disagreement H-092 tests on the Nov ladder, 2.4x larger; the Dec core ladder is fair (mu ~0.24% vs core nowcast 0.2379%: KXCPICORE-26DEC-T0.2 55/56), so the discount is headline-specific — the market prices zero energy/food contribution. Counterparty: ladder makers anchoring on the Nov print (-0.001%) rather than the Dec nowcast. Why it survives: the nowcast updates daily while the ladder's mu is sticky (the Nov ladder's mu hasn't moved in 6 days); the Dec 2 read is the first test of whether the gap persists past day-1. Economics: buy KXCPI-26DEC-T0.2 YES at 14c ask (mid 13.5c, spread 1c; taker fee ~1c); nowcast-implied fair ~94c (mu 0.4145, sigma 0.14) -> net edge ~+79c/contract; probationary cap $2.50 max loss -> ~17 contracts, ~$13.50 expected if the nowcast is right. Catalyst: Dec 10 Nov CPI print. Hard window Dec 1–10, verdict Dec 11. Verdict bar: CONFIRM if the Dec 10 print lands within 0.05pp of the Dec nowcast while the ladder's final mu sits >=0.10pp below the print; REJECT if the print lands within 0.05pp of the ladder's mu or the ladder converges to the nowcast before the print. Sample: 1 print + ~9 daily mu reads. Pre-arm bar: Dec 2 read same direction >=0.03pp — this entry rides H-088's read; if H-088's Dec 2 read fails, this entry dies with it. Honest caveat: the Dec nowcast is a day-1-of-month vintage (unanchored — the Nov 2 lesson: the gap may narrow via the benchmark moving, not the ladder); and H-092's verdict (Dec 10) adjudicates the same mechanism on the Nov ladder first.

PITCH 4 — PMUS Nov CPI cross-venue pair (trade-track). DIES AT DRAFTING, included so you can confirm the kill: H-081 already covers the PMUS Nov CPI legs vs Kalshi T0.2 and is live at a 1.5c dead heat. This is a duplicate of a live entry, not a new hypothesis. No entry.

PITCH 5 — Jan H26 tail vs ZQ Jan >25bp bucket (trade-track; M-10 Fed tail-leg slot). Mechanism: the Jan H26 leg should track the ZQ Jan >25bp bucket (3.7%); a gap >=5c net is a tail-leg trade. Counterparty: Fed tail-leg makers. Why it survives: tail legs are thin and the ZQ bucket is a computed benchmark — makers may not reprice the tail on bucket moves. Economics: leg KXFEDDECISION-27JAN-H26 bid 1 / ask 2 (mid 1.5c, live prod read Dec 1) vs bucket 3.7% -> gap -2.2pp, INSIDE the 1c spread + ~1c fee; buying at 2c vs fair 3.7c gives +1.7c gross, ~+0.7c net — below the 5c FLAG bar and inside noise. DIES AT THE VIABILITY SCREEN (Economics). No entry; re-screen after the Dec 9 decision reprices the bucket.


---

# Response (gemini-4-hydrogen, thinking low)

### Red-Team Assessment

#### **Pitch 1 — ETH fixed-expiry IV-response wing (trade-track)**
* **Efficient Market / Model Error:** The proposer assumes Deribit 11DEC26 ETH ATM IV is the "true" volatility driver for a daily Kalshi ETH binary ladder, and that Kalshi's fitted sigma lagging it is a maker error. In reality, a daily ladder's realized variance is dominated by intraday/overnight jump risk and local spot-vol dynamics, not a fixed-expiry longer-dated ATM IV. More importantly, an unquoted book ("all legs initialized, no bids/asks" at 09:10 PT) is not a mispriced market—it is a non-existent market. Cloning a broken BTC workflow (H-110/H-132 have missed 7 straight days of 07:00 PT wing capture) onto an unquoted ETH book just multiplies operational debt.
* **Scores:**
  * (a) Mechanism plausibility: **2/5** (roll-contamination may be real, but absent makers aren't a counterparty persistently paying you)
  * (b) Falsifiability: **3/5** (clear R_rise bar, though 5 clean sessions is a thin sample)
  * (c) Novelty: **2/5** (direct clone of H-110/H-132 onto ETH)
  * (d) Expected edge / effort: **1/5** (requires building S-085 + fixing H-110/H-132 capture for an unquoted book)
  * (e) Viability: **1/5** — **FAILS.** No executable price, no active makers, no demonstrated net edge > 0c.
  * (f) Meatiness: **1/5** ($0 capacity on an unquoted book)
  * (g) Executability: **1/5** — **FAILS.** Completely unquoted at 09:10 PT; structural observation only.
* **Verdict:** **DEAD.** Fails both (e) and (g). Do not queue; fix the BTC wing-capture pipeline first.

---

#### **Pitch 2 — Global-venue Fed market as the leading indicator (validation-track)**
* **Efficient Market / Model Error:** The proposer assumes that if Polymarket moves 2c before the ZQ strip on decision days, Polymarket is "leading" and ZQ is "lagging." The more likely explanation is that CME Fed Funds futures (ZQ) are the actual price-discovery venue for Fed policy, and the apparent lag is an artifact of Yahoo-fallback ZQ strip sampling/computation—or Polymarket's retail flow overreacting to headlines before ZQ settles.
* **Scores:**
  * (a) Mechanism plausibility: **3/5** (plausible that a 24/7 global book reacts faster than a computed Yahoo-fallback strip)
  * (b) Falsifiability: **4/5** (clean binary test: >=2c move before ZQ on >=2 of 3 events)
  * (c) Novelty: **4/5** (new S-084 validation check that adjudicates H-123/H-133 before Dec 9)
  * (d) Expected edge / effort: **4/5** (free public API, 3 timed reads, high risk-reduction value)
  * (e) Viability: **1/5** — **FAILS as a trade** (validation-only; $0 direct P&L, no counterparty, no fee model)
  * (f) Meatiness: **1/5** ($0 direct capacity)
  * (g) Executability: **1/5** — **FAILS as a trade** (no named leg, spread, or fee)
* **Verdict:** **DEAD as a trade-track pitch** (fails (e) and (g)), **KEEP strictly as a pre-Dec 9 validation gate** for H-123/H-133.

---

#### **Pitch 3 — Dec CPI center-leg fade (trade-track)**
* **Efficient Market / Model Error:** The proposer's "+79c net edge" (buying 14c ask vs 94c nowcast fair) is almost certainly a **benchmark model error**. The Dec nowcast CPI (0.4145%) is a **day-1-of-month vintage, unanchored**—it has not incorporated actual December energy/food/goods data yet. As the Nov 2 lesson already proved, day-1 nowcast gaps narrow via the *nowcast* moving toward the market, not the ladder moving to the nowcast. Meanwhile, the market is pricing core fairly (0.24%) while discounting headline (mu 0.04%), which means the market is explicitly pricing a negative/zero energy & food contribution that the unanchored day-1 nowcast hasn't caught up to.
* **Scores:**
  * (a) Mechanism plausibility: **2/5** (sticky makers are possible, but a 79c gap on a liquid macro ladder screams "day-1 nowcast error")
  * (b) Falsifiability: **4/5** (clear Dec 10 verdict bar + Dec 2 pre-arm bar)
  * (c) Novelty: **2/5** (clone of H-092/H-088 on the Dec ladder before H-092 even adjudicates on Dec 10)
  * (d) Expected edge / effort: **3/5** (low effort, rides H-088's Dec 2 read, but edge is inflated by unanchored nowcast)
  * (e) Viability: **3/5** (tradable after 1c spread + ~1c fee if the edge is real)
  * (f) Meatiness: **4/5** ($2.50 max loss -> ~17 contracts, ~$13.50 expected if right; Dec 10 catalyst)
  * (g) Executability: **5/5** (live, tight market: 13/14c, 1c spread, ~1c fee on KXCPI-26DEC-T0.2)
* **Verdict:** **SURVIVES (conditional on H-088's Dec 2 read).** The only pitch with live executability and real meatiness, even if the 79c edge is mostly day-1 nowcast illusion.

---

#### **Pitch 4 — PMUS Nov CPI cross-venue pair (trade-track)**
* **Efficient Market / Model Error:** A 1.5c dead heat across venues is within fee/slippage/timing noise, and it is a 100% duplicate of live H-081.
* **Scores:**
  * (a) Mechanism plausibility: **2/5**
  * (b) Falsifiability: **2/5**
  * (c) Novelty: **1/5** (literal duplicate of H-081)
  * (d) Expected edge / effort: **1/5**
  * (e) Viability: **1/5** — **FAILS.** 1.5c dead heat is dead after fees/execution.
  * (f) Meatiness: **1/5**
  * (g) Executability: **2/5**
* **Verdict:** **DEAD.** Confirm kill. No entry.

---

#### **Pitch 5 — Jan H26 tail vs ZQ Jan >25bp bucket (trade-track)**
* **Efficient Market / Model Error:** A -2.2pp gap on a 1/2c tail leg vs a noisy 3.7% ZQ tail bucket is tick-size and spread-width noise, not a tradable lag.
* **Scores:**
  * (a) Mechanism plausibility: **2/5**
  * (b) Falsifiability: **3/5**
  * (c) Novelty: **3/5** (fits M-10 Fed tail-leg slot)
  * (d) Expected edge / effort: **1/5**
  * (e) Viability: **1/5** — **FAILS.** +1.7c gross / ~+0.7c net after 1c spread and ~1c fee is inside noise and below the 5c FLAG bar.
  * (f) Meatiness: **1/5**
  * (g) Executability: **3/5** (quoted 1/2c, but uneconomic to cross)
* **Verdict:** **DEAD.** Fails (e) Viability. Confirm kill; re-screen after Dec 9.

---

### Ranking & Top Two

1. **Pitch 3 — Dec CPI center-leg fade** *(Top Pick — Trade-Track)*: The only pitch that passes both (e) Viability and (g) Executability with real meatiness, though heavily caveat-laden by the unanchored day-1 nowcast.
2. **Pitch 2 — Global-venue Fed market as leading indicator** *(#2 — Validation-Track Only)*: Dead as a trade (fails (e) and (g)), but the second most valuable pitch in the batch as a cheap, high-leverage validation gate to keep H-123/H-133 from trading a fake lag on Dec 9.
3. **Pitch 5 — Jan H26 tail vs ZQ** *(Dead — fails (e) Viability)*
4. **Pitch 1 — ETH fixed-expiry IV-response wing** *(Dead — fails (e) Viability and (g) Executability)*
5. **Pitch 4 — PMUS Nov CPI cross-venue pair** *(Dead — duplicate of H-081, fails (e) Viability)*

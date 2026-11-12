# Flash triage — 2026-11-12 brainstorm

## Prompt

Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only.
Rank them best-first with one-line reasons and name the TWO strongest.

Context (verified today, 2026-11-12): Kalshi portfolio ~$260. Dec Fed: H25 89.5c, H0 4.5c, H26 7.5c; ZQ Dec >25bp bucket 12.7% (Nov 11 close) — the Dec H26-vs-ZQ gap flipped sign to -5.2c (H-083, TESTING, verdict Nov 20). Jan Fed legs verified live today: KXFEDDECISION-27JAN-H26 bid 2/ask 3 (mid 2.5c), H25 58/59c, H0 39/40c. ZQ Jan buckets at the Nov 10 close: hold 35.0% / hike25 60.1% / hike50 5.0%. BTC crashed overnight to $71,691 (-$2,430); Deribit 13NOV26 ATM IV 41.62%. The daily BTC ladder tracks Deribit (sigma dev -1.6% today) but the 5-day ladder compressed -51.3% (H-076, 2 of 4 reads in the >=20% confirm band, verdict Nov 14). On the two Deribit IV-move days so far (Nov 10: IV +6.58pp, Nov 11: IV -8.29pp) the Kalshi daily-ladder sigma over-responded ~1.4x (ratios 149.7% and 138.2%, T-corrected). The daily ladder's ATM leg sits +5.54c (Nov 11) and +2.52c (Nov 12) above its lognormal fit; the Deribit smile is put-skewed (IV 89.21% at strike 66000 vs ATM 41.62%). The weekend/weekday sigma-dev split holds on the daily ladder (weekday mean |dev| 3.2% over 4 reads; weekend -35.6%/-39.5%). No Nov 14/15/18 17:00 BTC events are listed yet. The PMUS Jan FOMC slug could not be verified (gateway resets the guessed slug; search is unreliable), so no Jan cross-venue pitch is offered. The S-040 depth screen is DEPRECATED (never built), so depth at size must be eyeballed from the orderbook.

PITCH A — Jan H26 vs the ZQ Jan tail bucket (M-10 generalization; trade-track).
Mechanism: the Dec H26-vs-ZQ gap just flipped sign (+3.5c to -5.2c), showing the two clocks disagree on the >25bp tail bucket. The Jan meeting is the next place the same dislocation shows: Kalshi Jan H26 (hike >25bp by Jan 27) sits at 2.5c mid while the ZQ Jan >25bp bucket is 5.0% (Nov 10 close) — a -2.5c gap at the Nov 10 vintage, with the Dec pair proving the gap can widen past 5c. Counterparty: retail tail-chasers on the thin Jan H26 book pricing a 50bp January hike; the ZQ strip is the institutional market. Why it survives: nobody wires the ZQ strip into a Kalshi tail-leg screen, and the Jan meeting is 11 weeks out with a thin tail bucket on both venues. Economics: H26 at 2.5c, spread 1c, taker fee ~0.2c; a 5c gap is 2x the leg price. At probationary size (max loss $2.50, ~100 contracts at 2.5c) a full close of a 5c gap is ~$5.00. Exact leg/side: KXFEDDECISION-27JAN-H26 — buy YES if the gap is <= -5c (H26 cheap vs ZQ), sell YES (buy NO) if >= +5c; marketable at 2/3c. Catalyst: live now; the gap is measured daily against the S-047 ZQ pull. Hard window end: Nov 19, 2026. Verdict bar: |gap| >= 5c with a STABLE sign on >= 3 of 5 reads (CONFIRM); |gap| <= 2c on >= 3 of 5 reads (REJECT); a persistent |gap| >= 5c with an unstable sign is two clocks disagreeing, not a dislocation (INCONCLUSIVE, per the H-083 adjudication rule). Sample size: 5 daily reads. Honest weakness: the H26 book is 2/3c and thin, and there is no systematic depth feed (S-040 deprecated), so size must be eyeballed from the orderbook.

PITCH B — IV-crush over-response fade on the daily BTC ladder (H-074 generalization; trade-track).
Mechanism: on both Deribit IV-move days so far the Kalshi daily-ladder sigma over-responded ~1.4x (149.7%, 138.2%) — the ladder reprices on the index crash and realized vol, not just IV, so after an overnight IV crush it is over-compressed and its deep tail legs are underpriced vs the Deribit-implied distribution. Counterparty: the ladder's makers, who reprice the whole ladder off the overnight move instead of the IV change. Why it survives: the over-response is a repricing-rule artifact (makers key off the index move), and nobody trades the morning-after reversal on a 5-hour ladder. Economics: deep tail legs ~2-5c, spread 1-2c, taker fee ~0.3c; if the over-compression partially reverses intraday, the tail legs gain ~2-3c. At probationary size (~80 contracts at 3c, $2.40 max loss) a 2.5c reversal is ~$2.00. Exact leg/side: on the morning after an overnight Deribit ATM IV fall >= 5pp, buy YES on the daily ladder's deep tail legs (strikes ~$1,500 from the index, ~2-5c) at the morning read; exit at the 17:00 ET close. Catalyst: conditional — the next IV-crush day within 14 days (two such days in the last three). Hard window end: Nov 26, 2026. Verdict bar: mean tail-leg P&L >= +2c on >= 2 of 3 crush days (CONFIRM); <= 0c on >= 2 of 3 (REJECT). Sample size: 3 IV-crush days. Honest weakness: n=2 so far, both crush days were also big index-crash days, so IV and realized vol are confounded; and the book is thin (probationary size only).

PITCH C — Weekend/weekday split on the 5-day BTC ladder (M-03 generalization; validation-track, QUEUED).
Mechanism: the daily ladder's sigma dev splits by close day (weekday mean |dev| 3.2% over 4 reads; weekend -35.6%/-39.5%) — H-078's mechanism. If the split is a BTC-book-wide calendar effect it should appear on the 5-day ladder too; if it is a daily-ladder artifact it will not. This adjudicates whether the weekend compression is structural. Counterparty: none (validation-track, no trade). Why it survives: n/a — the value is adjudication of H-078 before any thesis is built on it. Economics: n/a (validation-track). Exact leg: the 5-day ladder event closing Nov 18 (KXBTCD-26NOV1817) — read its fitted sigma vs the Deribit 5-day move on Nov 14 (Sat), 15 (Sun), 16, 17. Catalyst: the Nov 18 event must list first (not listed as of today) — QUEUED, confirm by Nov 13, owner this job. Hard window end: Nov 18, 2026. Verdict bar: weekend reads |dev| >= 20% on BOTH days AND weekday reads <= 10% (CONFIRM the split generalizes); weekend reads <= 10% (REJECT). Sample size: 4 reads (2 weekend, 2 weekday). Honest weakness: the event is not listed yet, so the test cannot start today; and the 5-day ladder's sigma is noisier than the daily's (n=2 reads in the confirm band already on H-076).

PITCH D — The daily ladder's ATM leg vs the Deribit smile (S-051 consumption; validation-track).
Mechanism: the daily ladder's ATM leg sits +5.54c (Nov 11) and +2.52c (Nov 12) above its symmetric lognormal fit — but the true distribution is put-skewed (Deribit IV 89.21% at strike 66000 vs ATM 41.62%), so a symmetric fit may misprice the ATM leg and the "richness" may be a model artifact. Recomputing the ATM leg's dev against the smile-implied probability (S-051) adjudicates whether the richness is real. Counterparty: none (validation-track). Why it survives: n/a — the value is deciding whether the ATM residual is a trade or a fit artifact before anyone trades it. Economics: n/a (validation-track; if the richness is real at >=4c, the ATM leg is a fade candidate for a later trade-track test). Exact leg: the daily ladder's ATM leg each day (KXBTCD-26NOV<DD>17), dev vs the smile-implied probability from the S-051 extraction. Catalyst: daily, starting Nov 13. Hard window end: Nov 19, 2026. Verdict bar: smile-implied dev <= 2c on >= 4 of 5 days (REJECT the richness — it was a fit artifact); >= 4c on >= 3 of 5 days (CONFIRM the ATM leg is genuinely rich). Sample size: 5 daily reads. Honest weakness: the Breeden-Litzenberger density from a discrete strike grid is noisy in the far tails, and the ATM leg's dev is partly a fit residual by construction.

PITCH E — H-076 successor: 5-day compression on the next 5-day event (QUEUED).
Mechanism: H-076's 5-day ladder compressed -51.3% today (2 of 4 reads in the >=20% confirm band; verdict Nov 14). If H-076 CONFIRMS, the next 5-day event (closing Nov 18) is the out-of-sample check: does the compression persist on a fresh event, or was it a one-event artifact of the Nov 9-13 crash window? Counterparty: the 5-day ladder's makers, who price the 5-day sigma off the daily ladder's compressed read rather than the Deribit 5-day move. Why it survives: the 5-day book is thinner than the daily book and its makers key off the daily ladder, not the options market. Economics: if the compression persists at >=20%, the fade (buy the 5-day tail legs) has the same shape as H-076's implied trade — ~$2-5 at probationary size. Exact leg: the Nov 18 5-day event's tail legs (KXBTCD-26NOV1817, deep downside strikes) — buy YES if the fitted sigma is >=20% below the Deribit-implied 5-day move. Catalyst: H-076's verdict Nov 14 — QUEUED, confirm by Nov 14, owner this job; the event must list first. Hard window end: Nov 18, 2026. Verdict bar: sigma dev >= 20% on >= 3 of 4 reads (CONFIRM); <= 10% on >= 3 of 4 (REJECT). Sample size: 4 reads. Honest weakness: it is a successor to an unconcluded test — if H-076 goes INCONCLUSIVE, this entry dies with it; and it shares its event with Pitch C, so the two tests are not independent samples.

## Response (gemini-3.8-flash, thinking-level low)

### Efficient Market / Model Error Red-Team & Scoring

---

### Pitch A: Jan H26 vs ZQ Jan Tail Bucket (Trade-Track)
* **The Skeptic / Model-Error View:** The proposer is conflating a 30-day average Fed Funds futures contract with an event-binary contract 11 weeks out. Fed Funds futures aggregate effective rates across an entire calendar month; with a January 27 decision, January ZQ reflects 27 days of the *old* rate and only 4 days of any *new* rate. Unpacking a 50bp hike probability out of the Jan contract requires extreme assumptions about December's outcome and path convexity. The 5.0% ZQ "tail probability" is likely an interpolation artifact of low volume in Jan options or an unadjusted strip model. On Kalshi, the 2.5c mid has a 1c spread (bid 2 / ask 3), meaning the 40% bid-ask spread instantly eats any 2.5c edge. You cannot trade ZQ synthetically against this at $260 total portfolio size; this is an unhedged directional bet on a ghost tail.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **2** (Strip math across meeting boundaries is notoriously mismodeled by retail).
  * (b) Falsifiability: **4** (Clear quantitative metric against S-047 reads).
  * (c) Novelty: **3** (Jan roll of H-083; basic extension).
  * (d) Edge per Effort: **2** (High collection overhead, zero executable spread).
  * (e) Viability: **1** (Taker fee + 1c spread kills the edge completely on a 2.5c contract).
  * (f) Meatiness: **1** (Probationary capacity of ~$2.50 to ~$5.00 total dollar upside; 11-week drag).
  * (g) Executability: **2** (Book is 2/3c wide, thin, un-arbable without massive capital to short CME).

---

### Pitch B: IV-Crush Over-Response Fade on Daily BTC Ladder (Trade-Track)
* **The Skeptic / Model-Error View:** The model is confusing local delta with implied volatility. In a -$2,430 BTC crash overnight, strikes $1,500 out become near-the-money before partially rebounding. The "1.4x over-response" is an artifact of estimating sigma with a lognormal symmetric fit when the real distribution experienced extreme negative jump-diffusion and put-skew. Market makers did not "reprice off realized instead of IV"; they priced in downside tail-risk where Deribit's 25-delta put IV sat at 89.21%. Buying deep tails morning-after is simply catching a falling knife: if BTC trends another 2% intraday (very common post-gap), the out-of-the-money legs decay to zero via gamma burn.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **3** (Overreaction exists, but severely confounded by crash skew).
  * (b) Falsifiability: **4** (Clean P&L-based stop/verdict over 3 distinct events).
  * (c) Novelty: **4** (Novel intraday dynamics testing maker rule artifacts).
  * (d) Edge per Effort: **3** (Requires fast morning-after execution and Deribit pull sync).
  * (e) Viability: **2** (Crossing a 1–2c spread on a 2–5c leg requires a 50% move just to scratch fees).
  * (f) Meatiness: **3** (Daily catalyst; trades inside 5 hours, freeing capital instantly).
  * (g) Executability: **3** (Can buy listed strikes, but slippage on 2–5c strikes destroys expected value).

---

### Pitch C: Weekend/Weekday Split on 5-Day BTC Ladder (Validation-Track)
* **The Skeptic / Model-Error View:** The proposer is looking at a sample size of literally two weekend reads (-35.6%, -39.5%) on a *daily* ladder and projecting a calendar anomaly onto a *5-day multi-session* contract. A 5-day ladder spans both weekdays and weekends simultaneously; attributing weekend compression to a multi-day contract ignores that the 5-day contract already prices the lower weekend trading volume through standard business-day volatility weighting. Furthermore, the Nov 18 contract is not even listed by Kalshi yet, meaning this "dislocation" is being pre-fit to a hypothetical structure that might list with entirely different strike spacing.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **2** (5-day contract naturally blurs weekend/weekday borders).
  * (b) Falsifiability: **4** (Precise dev criteria: >=20% weekend vs <=10% weekday).
  * (c) Novelty: **3** (Generalization of M-03/H-078).
  * (d) Edge per Effort: **2** (Validation track with low diagnostic yield due to unlisted contracts).
  * (e) Viability: **1** (Non-tradeable hypothesis directly; pure validation).
  * (f) Meatiness: **1** ($0 dollar upside; queued dependency on listing).
  * (g) Executability: **1** (Contract does not exist on Kalshi today).

---

### Pitch D: Daily Ladder's ATM Leg vs Deribit Smile (Validation-Track)
* **The Skeptic / Model-Error View:** The model admits its own flaw in the premise: the symmetric lognormal fit registers a +2.5c to +5.5c "ATM premium" entirely because it forces a symmetric bell curve onto an intensely skewed smile (Deribit 66k put IV is 89% vs ATM 41%). In any skewed distribution, the mode, mean, and median diverge; a simple lognormal fit will mechanically over-predict or under-predict the center mass density. Kalshi makers are pricing using full-surface interpolation or risk-neutral densities. The "richness" is 100% a mathematical fit error by the observer. 
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **5** (Strongly plausible that the proposer's current symmetric model is wrong and the smile explains it).
  * (b) Falsifiability: **5** (Trivially testable with S-051 Breeden-Litzenberger density extraction).
  * (c) Novelty: **5** (Direct audit of the model's pricing engine; prevents false trade-track pitches).
  * (d) Edge per Effort: **5** (Immediate math-only check; burns zero capital; cleans entire pipeline).
  * (e) Viability: **4** (High viability as a gatekeeper: disproves bad trades before fees eat the account).
  * (f) Meatiness: **2** ($0 direct P&L, but clears structural confusion across the whole BTC complex).
  * (g) Executability: **4** (Data is live today; can run instantly on S-051).

---

### Pitch E: H-076 Successor: 5-Day Compression on Next Event (Trade-Track / Queued)
* **The Skeptic / Model-Error View:** A -51.3% compression on a 5-day event during an overnight $2,400 plunge is not a structural maker bug—it is an event hazard pricing artifact. Multi-day options compress when the market prices that a violent vol expansion is mean-reverting (volatility term structure inversion). The 5-day implied vol *should* be lower than daily vol during a crash. Betting on tail-leg re-expansion assumes Kalshi 5-day makers will panic-widen their distribution when Deribit front-month rolls, which ignores the fact that Kalshi multi-day binary open interest is essentially zero and makers widen spreads instead of updating sigma. 
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **3** (Term-structure inversion explains the gap better than maker laziness).
  * (b) Falsifiability: **3** (Contingent on H-076; high risk of premature death).
  * (c) Novelty: **2** (Straight re-run of H-076 on event n+1).
  * (d) Edge per Effort: **2** (Blocked on listing and prior verdict).
  * (e) Viability: **2** (5-day tails have wide spreads and no depth; exiting pre-expiry is near impossible).
  * (f) Meatiness: **2** (Small capacity, locked up over multiple days).
  * (g) Executability: **1** (Event not listed yet; cannot execute).

---

### Comparative Ranking

1. **Pitch D (Daily ATM vs Deribit Smile):** Essential model validation. Adjudicating whether existing "edges" are just symmetric-model fit errors against a put-skewed surface prevents deploying capital into illusions.
2. **Pitch B (IV-Crush Over-Response Fade):** The only trade-track pitch with live listings, active volatility, immediate intraday turnover, and an identifiable behavioral/repricing lag mechanism.
3. **Pitch A (Jan H26 vs ZQ Jan Tail Bucket):** Clean quantitative setup, but crippled by strip-boundary calendar math mismatches, a wide 1c bid/ask on a 2.5c leg, and an 11-week duration.
4. **Pitch E (H-076 5-Day Successor):** Logical continuity, but queued behind both an unresolved prior test (H-076) and an unlisted Kalshi event.
5. **Pitch C (Weekend/Weekday 5-Day Split):** Conceptually flawed mechanism (applying a weekend day-effect to a 5-day spanning contract) and dependent on unlisted legs.

---

### The TWO Strongest Pitches

1. **PITCH D (Validation-Track):** Unquestionably the highest-value analytical step. Because Deribit put skew is massive (89% vs 41%), using a symmetric lognormal fit to declare Kalshi ATM legs "rich" by +2.5c to +5.5c is textbook model error. Running S-051 against it immediately kills false signals across all BTC ladder operations.
2. **PITCH B (Trade-Track):** If capital must be committed, this has the only viable trading setup: daily catalyst, same-day resolution (17:00 ET close), and an observable overreaction by makers during sharp post-crash repricing, avoiding the 11-week capital lockup of Pitch A.

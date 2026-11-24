# Flash triage — 2026-11-24

## Prompt

Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only.
Rank them best-first with one-line reasons and name the TWO strongest.

CONTEXT (today, 2026-11-24): BTC crashed −4.25% overnight ($62,128.98 → $59,487.22); Deribit 25NOV26 ATM IV 58.13%. Four verdicts landed today: H-093 REJECTED (5-day BTC weekend split, diff −1.80pp), H-099 REJECTED (5-day ETH weekend split, diff −1.80pp), H-094 REJECTED (ETH daily weekend split, weekend mean −8.75%), H-107 INCONCLUSIVE (crash-weekend split, diff −19.8pp, 0.2pp inside the −20pp CONFIRM bar). H-095 TRIGGER FIRED today: max tail dev +11.91c at T59749.99 (first qualifying fade leg in its window). The current 5-day BTC/ETH ladders (KXBTCD/KXETHD-26NOV2717) close Nov 27; the next 5-day ladders list ~Nov 27 and close ~Dec 2. The Dec CPI ladder (KXCPI-26DEC) is already listed (baseline Nov 16: mu 0.11%, sigma 0.22, poor fit); the Dec nowcast goes live ~Dec 1; the Nov CPI print is Dec 10. Live tests already covering nearby ground: H-087 (5-day BTC level, INCONCLUSIVE Nov 20 — 3 reads, late listing), H-095 (daily crash-day fade, TESTING), H-096 (Jan print-response, TESTING), H-101 (back-month drift, TESTING), H-104 (Mar crash-day beta, TESTING), H-108 (5-day basis control, TESTING), H-092 (Nov CPI center-leg fade, TESTING). Do not duplicate them.

PITCH 1 — H-087 successor: full 5-read panel on the next 5-day BTC ladder (trade-track, QUEUED, confirmation deadline Nov 27).
Mechanism: M-04/M-09 (5-day horizon-corrected level). H-087 went INCONCLUSIVE on 3 reads because the ladder listed late (Nov 16, not Nov 14); the learnings explicitly call for a successor with a full 5-read panel starting at listing, separating crash days from clean days the way H-089 does for the daily ladder. The corrected 5-day dev tracked at +7.3%/+6.1%/+10.8% — the question is whether a full panel confirms tracking or finds the gap.
Counterparty: the 5-day ladder's makers, repricing off index/realized vol, not the time-scaled Deribit IV. Why-it-survives: nobody wires a time-scaled Deribit IV into a 5-day Kalshi ladder screen; H-076's flaw was the benchmark, not the venue pair.
Economics: tail legs 2–5c, spread 1–2c, taker fee ~0.3c; a 5c dev at ~80 contracts nets ~$2.00 on a clean move (H-087's numbers).
Catalyst: next 5-day ladder lists ~Nov 27, closes Dec 2. Exact leg + side: the tail leg ≥5c from its horizon-corrected Deribit-implied probability on the listing-day read, side per the dev, spread ≤2c, size ~80 contracts, route marketable via CA egress. Trade shape: leg ticker TBD at listing (KXBTCD-26DEC0217-T*), side per dev, spread ≤2c, taker fee ~0.3c, size ~80 at the probationary cap, net edge >0c after fees (5c dev vs ~2c round-trip friction).
Hard window: Nov 27–Dec 2, verdict Dec 3. Sample: 5 daily reads (listing day + 4). Pre-arm bar: 2+ reads with |dev| ≥20% and ≥1 tail leg ≥5c → same-day thesis draft + bayes_arm + red-team.

PITCH 2 — 5-day crash-day tail fade (trade-track, QUEUED, confirmation deadline Nov 27).
Mechanism: M-04 crash regime on the 5-day horizon. H-095 fires on the daily ladder (today: first qualifying leg +11.91c); the 5-day ladder's tails should run rich on the same crash days (makers reprice the whole ladder off the overnight crash), but the 5-day horizon gives the fade 5 days to mean-revert instead of 1.
Counterparty: the 5-day ladder's makers + takers buying tails into crashes (S-052: takers BUY tails into crashes on the daily ladder). Why-it-survives: the expansion is a repricing-rule artifact; nobody sells crash-day tails on the 5-day ladder — everyone buys them.
Economics: the Nov 20 crash day's 5-day max tail dev was +4.6c (below bar); today's daily leg hit +11.91c. If the 5-day tail runs ≥5c rich, selling YES (buying NO) at ~5c with ~1c fee nets ~4c/contract; at ~80 contracts ≈ $3.20 per crash day.
Catalyst: the next crash day (index −3% overnight) within 14 days; the next 5-day ladder lists ~Nov 27, closes Dec 2. Exact leg + side: the 5-day ladder's deep tail leg ≥5c rich vs the Deribit-implied distribution at the morning read on a crash day, BUY NO, spread ≤2c, size ~80, route marketable. Exit at the ladder close (Dec 2).
Hard window: Nov 27–Dec 11, verdict Dec 12. Sample: 3 crash days. Pre-arm bar: 1 crash day with a tail leg ≥5c rich → thesis draft.

PITCH 3 — ETH 5-day level test (validation-track, QUEUED, confirmation deadline Nov 27).
Mechanism: M-04/M-03 generalized to ETH at the 5-day horizon. H-087 (BTC 5-day level) tracked (+7.3%/+6.1%/+10.8%); H-099 REJECTED the ETH 5-day weekend split today — but the ETH 5-day LEVEL was never scored. The question is whether the ETH 5-day ladder tracks the time-scaled Deribit ETH move the way BTC's does.
Counterparty: none (validation-track; adjudicates whether the BTC 5-day tracking generalizes to ETH). Why-it-survives: n/a — this decides whether an ETH 5-day trade-track successor is worth drafting.
Economics: n/a validation-track; a confirm (level gap ≥20%) justifies a trade-track ETH 5-day successor; a reject closes the ETH 5-day level direction.
Catalyst: next ETH 5-day ladder lists ~Nov 27, closes Dec 2. Exact leg + side: n/a (validation); the test fits the ladder's sigma daily vs the time-scaled Deribit ETH move (same construction as H-087/H-108).
Hard window: Nov 27–Dec 2, verdict Dec 3. Sample: 5 closes. Verdict bar: CONFIRM if mean |dev| ≥20% on ≥3 of 5 reads; REJECT if ≤10% on ≥3 of 5.

PITCH 4 — Jan H25 crash-day beta (validation-track, TESTING now).
Mechanism: M-05 crash-day regime, Jan leg. H-104 scores the Mar leg's crash-day collapse (day 1: Mar −11.0c vs Dec −1.0c, 0% reverted after 2 days — REJECT direction); the Jan leg's crash-day beta is unscored. If Jan over-moves like Mar, the crash-day over-move is term-structure-wide; if Jan tracks Dec, the Mar move is Mar-specific (thin-book artifact).
Counterparty: none (validation-track; adjudicates H-104's scope). Why-it-survives: n/a.
Economics: n/a validation-track; a confirm (Jan over-moves) extends H-104's question to the whole back end; a reject confines it to Mar.
Catalyst: crash days are live now (Nov 20, Nov 24 — 2 scored already). Exact leg + side: n/a (validation); the test records Jan/Dec H25 bid/ask on each risk-off day (BTC −3%+ overnight or SPX −2%+) and the 2-day-later levels.
Hard window: Nov 24–Dec 4, verdict Dec 5. Sample: 3 crash days. Verdict bar: CONFIRM (Jan over-moves, term-structure-wide) if beta ≥2 on ≥2 of 3 crash days; REJECT (Jan tracks Dec) if beta ≤1 on ≥2 of 3. First reads in hand: day 1 (Nov 20): Jan −3.0c vs Dec −1.0c → beta 3.0; day 2 (Nov 24): Jan −0.5c vs Dec −1.0c → beta 0.5.

PITCH 5 — Dec CPI center-leg fade (trade-track, QUEUED, confirmation deadline Dec 1).
Mechanism: M-06 (CPI ladder mu anchoring) on the Dec ladder's center legs. H-092 (Nov center-leg fade) is TESTING to Dec 10 with the center legs 18c below the nowcast-implied fairs (T0.1 1.5c vs fair 19.8c); the Dec ladder's center legs are the same construction on the next print. H-088 (Dec mu) opens Dec 1; this is the center-leg companion.
Counterparty: the Dec ladder's makers, quoting the center legs off the stale Nov vintage (H-088's mechanism). Why-it-survives: the Nov ladder's center legs never converged to the nowcast (mu frozen −0.15% vs nowcast 0.0653% for 17 days); the Dec ladder's baseline (Nov 16: mu 0.11%, sigma 0.22, poor fit, T0.8>T0.7 1c inversion) shows the same thin opening book.
Economics: HONEST CAVEAT — the paper gap is ~18c (Nov T0.1 1.5c vs fair 19.8c) but T-018 was KILLED on exactly this shape (nowcasts are cumulative state; the single live edge posterior was +0.54c, P 0.573). This entry SCORES whether the Dec ladder repeats the Nov gap; the fade arms only if the gap persists AND the bayes gates pass. If the gap repeats at ≥5c on 2+ reads, the paper edge is ~5c/contract at ~80 contracts ≈ $4.00; the realizable edge is gated by the T-018 lesson.
Catalyst: Dec nowcast live ~Dec 1; Nov CPI print Dec 10. Exact leg + side: KXCPI-26DEC-T0.1 (BUY YES) at the Dec 1 opening read if mid ≤2.5c vs the nowcast-implied fair ≥10c; spread ≤2c, taker fee ~0.3c at 2c, size ~80 contracts, route marketable. (Leg/side confirmed at the Dec 1 read; the entry is QUEUED until then.)
Hard window: Dec 1–10, verdict Dec 11. Sample: 10 daily reads. Pre-arm bar: 2+ reads with the center legs ≥5c below the nowcast-implied fairs AND the Dec nowcast live → same-day thesis draft + bayes_arm + red-team.

## Response (gemini-3.8-flash, thinking-level low)

### Red-Team Analysis of Candidate Hypotheses

---

### Pitch 1: H-087 Successor (5-Read Panel on Next 5-Day BTC Ladder)
* **The Efficient-Market / Model-Error Counterargument:** The 5-day Deribit surface implies continuous-time geometric Brownian motion or jump-diffusion dynamics over 120 hours. Kalshi’s 5-day market is a path-dependent or discrete settlement contract that trades wider bid-asks to compensate market makers for inventory risk and directional gamma across the weekend. The "mispricing" (+7% to +11% deviations) is almost entirely mid-point illusion: wide 2c spreads on 3c tail legs mean fair value sits comfortably within the bid-ask bounce. You are not discovering maker laziness; you are observing the required structural liquidity premium for tying up margin in a thin bucket for 5 days.

| Metric | Score (1–5) | Justification |
| :--- | :---: | :--- |
| **(a) Mechanism Plausibility** | 3 | Feasible that Kalshi retail/makers under-react to time-scaled IV, but inventory cost explains most delta. |
| **(b) Falsifiability** | 5 | Clean: 5 daily reads, fixed Deribit comparison, clear quantitative thresholds. |
| **(c) Novelty vs. Ledger** | 2 | Marginal iteration on H-087; merely rectifies late-listing sample size. |
| **(d) Edge / Collection Effort** | 3 | Low overhead (API pulls), but capturing 5c on a 2c spread with 0.3c taker fees leaves minimal juice. |
| **(e) Viability** | 3 | Survives marginally after frictions; taker fees + slippage consume ~50% of nominal edge. |
| **(f) Meatiness** | 2 | Capacity is microscopic (~80 contracts = $4 net profit). Capital is locked for 5 days. |
| **(g) Executability** | 4 | Leg and route clearly defined; marketable order feasible if depth exists at the quote. |

---

### Pitch 2: 5-Day Crash-Day Tail Fade
* **The Efficient-Market / Model-Error Counterargument:** Your model assumes a mechanical mean-reversion over 5 days because intraday daily crashes bounce. However, multi-day post-crash drift exhibits *volatility clustering* (Mandelbrot) and negative momentum. 5-day tail YES contracts should trade rich because jump-to-default / cascade risk over a 120-hour window is fat-tailed, not lognormal. Furthermore, the Nov 20 crash produced only a +4.6c tail dev on the 5-day (missing your ≥5c bar). Believing you can buy NO at 95c and safely harvest 4c ignores that one real continuation crash wipes out 20 successful fades.

| Metric | Score (1–5) | Justification |
| :--- | :---: | :--- |
| **(a) Mechanism Plausibility** | 3 | Retail panic-buys tails, but 5-day jump risk warrants a substantial risk premium. |
| **(b) Falsifiability** | 4 | Conditional on a crash day firing; bounded within a 14-day window. |
| **(c) Novelty vs. Ledger** | 3 | Adapts H-095 daily tail logic to the weekly tenor, though H-107/H-095 occupy adjacent space. |
| **(d) Edge / Collection Effort** | 2 | Requires monitoring for crash triggers to deploy into a tiny edge with catastrophic tail risk. |
| **(e) Viability** | 2 | Asymmetric downside: buying NO for 95c to earn 4c net exposes capital to momentum gap risk. |
| **(f) Meatiness** | 2 | 80 contracts at 4c yield $3.20. Extremely poor payoff profile relative to downside variance. |
| **(g) Executability** | 3 | During genuine crashes, the bid/ask spread blows out past 2c; fills at fair prices will evaporate. |

---

### Pitch 3: ETH 5-Day Level Test
* **The Efficient-Market / Model-Error Counterargument:** You are testing whether ETH 5-day Kalshi pricing matches Deribit-implied moves when the ledger already shows H-099 REJECTED (ETH 5-day weekend split) and H-094 REJECTED (ETH daily weekend split). ETH order books on Kalshi have notoriously anemic depth. Apparent dev ≥20% is not a behavioral mispricing waiting to be harvested—it is an illiquidity discount where quotes sit at historical defaults until a sporadic retail order crosses the book. Benchmarking dead quotes against Deribit IV is measuring shadow volume, not real market consensus.

| Metric | Score (1–5) | Justification |
| :--- | :---: | :--- |
| **(a) Mechanism Plausibility** | 2 | Dislocation is likely an illiquid book artifact, not an active behavioral bias. |
| **(b) Falsifiability** | 5 | Binary criteria: CONFIRM if mean dev ≥20% on ≥3 reads, REJECT if ≤10%. |
| **(c) Novelty vs. Ledger** | 3 | Closes an unanswered ledger question (ETH level vs split), though ETH products repeatedly disappoint. |
| **(d) Edge / Collection Effort** | 4 | Very cheap validation test: purely programmatic sigma comparisons over 5 days. |
| **(e) Viability** | 1 | Zero direct viability (validation-track), and likely invalidates trade successor viability due to spread. |
| **(f) Meatiness** | 1 | Diagnostic only; no capital deployed. |
| **(g) Executability** | 5 | Flawless validation run: data-logging only, no fill required. |

---

### Pitch 4: Jan H25 Crash-Day Beta
* **The Efficient-Market / Model-Error Counterargument:** The test presumes a continuous term-structure beta, but Kalshi's back-month contracts trade via non-continuous, lumpy market-maker updates. In your own preliminary reads, Day 1 had beta 3.0 and Day 2 had beta 0.5. This noise is not structural over-reaction versus under-reaction; it is simple quote latency. On Day 2, the Jan maker simply hadn't pulled or widened their quote before your snapshot, or the bid-ask was wide enough to produce arbitrary mid-point swings. You are measuring asynchronous quote updates across months with near-zero turnover.

| Metric | Score (1–5) | Justification |
| :--- | :---: | :--- |
| **(a) Mechanism Plausibility** | 3 | Distinguishing term-structure macro shock propagation vs. back-month book inertia is legitimate. |
| **(b) Falsifiability** | 4 | Test is bounded and 2/3 of data is already recorded, but 3-day sample size is fragile. |
| **(c) Novelty vs. Ledger** | 3 | Directly clarifies H-104 ambiguity without duplicating trades. |
| **(d) Edge / Collection Effort** | 4 | Minimal effort: already active, 1 read remaining, immediately closes out a parameter branch. |
| **(e) Viability** | 1 | Pure validation track; does not yield a tradeable edge on its own. |
| **(f) Meatiness** | 1 | Zero dollar capacity directly tied to the test. |
| **(g) Executability** | 5 | Passively observing already recorded quotes. |

---

### Pitch 5: Dec CPI Center-Leg Fade
* **The Efficient-Market / Model-Error Counterargument:** The proposer concedes that T-018 was killed on this exact pattern because nowcasts represent cumulative state updates, leaving posterior edge at +0.54c (P=0.573). The Cleveland Fed nowcast is not an arbitrage-free truth; it frequently misses actual CPI prints by 10–20 bps. The Kalshi market center legs are pricing in *nowcast error variance* and skewness around the print, not anchoring to a stale vintage out of ignorance. If the nowcast is at 0.11% and the market sits at 0.22%, the market is reflecting inflation upside risks and forecast revisions. Buying a 1.5c contract expecting a convergence to 19.8c is mistaking model conviction for free money.

| Metric | Score (1–5) | Justification |
| :--- | :---: | :--- |
| **(a) Mechanism Plausibility** | 2 | Flawed assumption that nowcasts equal ground truth; killed once already by T-018. |
| **(b) Falsifiability** | 4 | Well-specified pre-arm and execution criteria over a 10-day window. |
| **(c) Novelty vs. Ledger** | 2 | Borderline dupe of killed T-018 and active H-092/H-088 ecosystem. |
| **(d) Edge / Collection Effort** | 2 | High monitoring and Bayesian gating overhead for an edge that historical priors show is largely phantom. |
| **(e) Viability** | 2 | Surviving post-friction is dubious if true posterior edge remains <1c. |
| **(f) Meatiness** | 3 | $4.00 on 80 contracts at low capital outlay, but capital locked until Dec 11 settlement. |
| **(g) Executability** | 4 | Marketable route at 2.5c limit is viable on listed CPI strikes. |

---

### Ranked Order (Best to Worst)

1. **Pitch 1 — H-087 Successor (BTC 5-Day Level):** High falsifiability, completes a concrete queued learning from H-087, and targets a defined mispricing where execution friction leaves a thin but positive net margin.
2. **Pitch 4 — Jan H25 Crash-Day Beta:** Low-friction, high-clarity diagnostic that is 66% complete and definitively bounds the scope of live hypothesis H-104.
3. **Pitch 3 — ETH 5-Day Level Test:** Cheap, highly falsifiable parameter check, but degraded by a long series of ETH-contract rejections in the ledger.
4. **Pitch 2 — 5-Day Crash-Day Tail Fade:** Deep asymmetric tail risk (picking up pennies in front of steamrollers) and historically thin deviations on weekly horizons undermine the thesis.
5. **Pitch 5 — Dec CPI Center-Leg Fade:** Methodologically tainted by T-018's prior failure; treats model disagreement with a noisy nowcast as free market-maker alpha.

---

### The Two Strongest Hypotheses

* **Pitch 1 (H-087 Successor):** It is the only trade-track proposal that does not recycle a previously killed mechanism (unlike Pitch 5) or carry catastrophic left-tail asymmetry (unlike Pitch 2), while resolving a known sample-truncation flaw in the existing ledger.
* **Pitch 4 (Jan H25 Crash-Day Beta):** As a validation diagnostic, it is the most efficient and immediately falsifiable (verdict by Dec 5 with 2 of 3 reads already in hand), decisively determining whether back-month crash behavior is a systematic curve-wide phenomenon or a Mar-specific liquidity mirage.

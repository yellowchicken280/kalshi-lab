Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only.
Rank them best-first with one-line reasons and name the TWO strongest.

Context: Kalshi demo/paper lab, ~$260 portfolio, probationary cap max(2.5%, $2.50) max loss per position, full-size cap max(5%, $5). Taker fee = ceil(0.07*C*P*(1-P)) per contract, floors at 1c. Spreads on the named legs are 1c. Standing lessons: no new sum-of-legs/adding-up candidates; attention mechanisms are 0-3 (H-007/H-008/H-018 all rejected); cross-venue agreement is the default on liquid books (Kalshi vs PMUS hold legs 0.44c, WS series 0.25c, NFL moneylines vs Gamma 0.32c) — a cross-venue gap claim needs an illiquidity, timing, or settlement reason; every cross-venue pair must read BOTH contracts' settlement rules on day 1 (H-054 died on a Feb-1-snapshot vs election-attribution rules spread); in-play sports arb is saturated per the user; Odds API quota reset Nov 1 (500 fresh credits, ~1 credit per pull).

PITCH 1 — Dec FOMC hike leg: Kalshi vs PMUS (H-037's unmeasured leg).
Market: KXFEDDECISION-26DEC-H25 vs PMUS rdc-usfed-fomc-2026-12-09-hike25 (event 122355). Hypothesis: |Kalshi Dec-H25 mid − PMUS Dec hike25 mid| >= 1.5c mean over Nov 1–20. Mechanism: H-037 measured the HOLD leg (INCONCLUSIVE, mean |dev| 0.93c); the HIKE leg is where the Oct 28 presser news actually landed — Kalshi Dec-H25 rose 73.5c → 76.5c across the decision while Dec-H0 sat flat at 20.5c. The hike leg is the attention leg: retail reprices it on presser headlines while PMUS's macro book prices off futures; the back-month hike leg gets thinner quoting than the hold leg. Counterparty: the other venue's hike-leg maker set. Why-it-survives: the hike leg is the volatile leg and nobody has measured its cross-venue gap — H-030/H-037 both measured hold; contracts aren't fungible so no arb forces convergence. Economics: Dec-H25 ~70c, 1c spread, taker fee 2c at 70c; a 1.5c mean dev is ~$0.25/trade at the 5% cap (~17 contracts), ~$0.50 at a 3c dev; the bigger value is as the H-053 cross-check (if PMUS agrees with Kalshi, the ~10c FedWatch gap is a benchmark artifact; if PMUS agrees with FedWatch, Kalshi is the outlier). Catalyst: Dec 9 FOMC decision; test window Nov 1–20. Trade shape: BUY YES Dec-H25 at ~70c ask if Kalshi sits >=3c below PMUS, spread 1c, fee 2c, size 8 contracts probationary, route marketable via CA egress (Economics category). Hard window: collection to Nov 20, verdict by Nov 21. Verdict bar: mean |dev| >=1.5c CONFIRM-side, <=0.5c REJECT. Sample: ~15 daily reads. Cost: free (Kalshi + PMUS keyless gateway).

PITCH 2 — NBA back-to-back fatigue: Kalshi vs books.
Market: KXNBAGAME. Hypothesis: on teams playing the second night of a back-to-back, Kalshi's YES mid on the fatigued team sits >=1.5c above devigged book consensus (retail underweights fatigue), while rested teams show |dev| <=0.5c. Mechanism: schedule fatigue is a known books-side adjustment (rest days in the model); retail money on Kalshi overweights star narratives and recent form and underweights the second-night penalty. Books price it; Kalshi's retail book lags. Counterparty: Kalshi retail flow on the fatigued team. Why-it-survives: fatigue is a second-order factor nobody wires into a daily Kalshi-vs-books screen; the lab's CLV rig measures the level, not the fatigue split. Economics: NBA game legs liquid, 1c spreads; 1.5c edge at the 5% cap on a 50c leg (~26 contracts) ≈ $0.39/trade; nightly games Nov 1–14 give repeated shots. Catalyst: NBA nightly slate; window Nov 1–14. Trade shape: SELL YES on the fatigued team's leg if Kalshi sits >=2c above consensus, spread 1c, fee ~2c at 50c, size 13 contracts probationary, route marketable. Hard window: collection to Nov 14, verdict by Nov 15. Verdict bar: mean dev on fatigued legs >=+1.5c AND rested control |mean dev| <=0.5c; REJECT if fatigued mean <=0. Sample: >=10 fatigued legs + >=10 rested legs. Cost: ~1 Odds API credit per game-day pull (quota fresh Nov 1).

PITCH 3 — NFL injury-news |dev| amplification (S-008 extension).
Market: KXNFLGAME. Hypothesis: on games where ESPN reports a key injury (starter out/doubtful) within 24h of kickoff, mean |dev| (Kalshi mid − devigged book consensus) on the affected team's leg is >=1.5c, vs <=0.5c on clean games in the same weeks. Mechanism: injury headlines move Kalshi's retail book fast and far (H-006's MIN print: Kalshi priced the gutted Vikings O-line 3.52c more severely than consensus 8.6h after the news) while books adjust to replacement level; the question is whether the amplification is systematic or that one print was noise. Counterparty: Kalshi retail injury-news flow. Why-it-survives: S-008 gives the lab a news-timestamp matcher nobody else wires into a dev screen; the amplification is a flow effect, not a level effect — the CLV rig's level reads average it away. Economics: NFL legs most liquid; 1.5c+ |dev| with 1c spreads → fade-able at ~$0.30–0.40/trade at 5% sizing; Week 9–10 slates Nov 1–9. Catalyst: Week 9 slate today Nov 1 + Week 10 Nov 8. Trade shape: fade the |dev| direction on the affected team's leg (SELL YES if Kalshi above consensus, BUY YES if below), spread 1c, fee 1–2c, size at probationary cap, route marketable. Hard window: collection to Nov 9, verdict by Nov 10. Verdict bar: injury-game mean |dev| >=1.5c AND >=1c above clean-game mean |dev|; REJECT if injury mean <=0.5c or the gap vs clean <=0. Sample: >=6 injury games + >=10 clean games. Cost: piggybacks the 2h watch's CLV snapshots (free if they resumed after the Nov 1 quota reset; fallback is this cron pulling 1 credit/day — if no snapshots land by Nov 2 the test goes BLOCKED with a 3-day fix-or-kill).

PITCH 4 — PMUS House control vs PMUS House seats implied majority (H-042 cross-venue consistency; VALIDATION-TRACK).
Market: PMUS paccc-usho-midterms-2026-11-03-dem vs PMUS scc-hrep-rep-2026-11-03-gte* thresholds. Hypothesis: PMUS's own House control price (D ~94c) vs its House seats thresholds implied P(R <=217) shows |dev| <=1c — i.e. PMUS is internally consistent while Kalshi shows +4–6c, which localizes H-042's gap to Kalshi's books (a Kalshi-side fade) rather than a shared mispricing. Mechanism: same distribution→binary consistency as H-042, on the venue whose control book is deeper; if PMUS is consistent and Kalshi isn't, the gap is Kalshi book structure (different maker sets on control vs buckets), not a market-wide view. Counterparty: n/a (validation — decides whether H-042's gap is a Kalshi-side trade or a shared view). Why-it-survives: n/a — validation leg for H-042/T-014, whose Argon red-team EXIT is still holding. Economics: no trade; value is the T-014 red-team flag — if PMUS is consistent, T-014's Kalshi-side fade gains a leg; if PMUS shows the same gap, the "mispricing" is a shared view and T-014 stays blocked. Catalyst: Nov 3 midterms. Hard window: collection to Nov 3, verdict Nov 3. Verdict bar: |PMUS dev| <=1c → Kalshi-localized; >=2c same direction → shared view. Sample: 3 daily reads. Cost: free (PMUS keyless gateway).

PITCH 5 — Paris Masters qualifier legs: Kalshi vs Gamma.
Market: KXATPMATCH vs Gamma Paris Masters match markets. Hypothesis: on first-round matches involving a qualifier/lucky loser, |Kalshi mid − Gamma mid| >=1.5c mean, vs <=0.5c on seeded-player matches. Mechanism: qualifiers are thinly covered — books price off rankings with wide uncertainty; Kalshi's retail book prices off name recognition (favors the known name). The dev should be bigger where information is thinner. Counterparty: Kalshi retail name-recognition flow vs Gamma's global book. Why-it-survives: qualifier matches are the thinnest ATP matches; nobody splits cross-venue devs by entry path (qualifier vs direct acceptance) — H-031's control read pooled all matches. Economics: tennis legs 1–2c spreads; 1.5c dev at probationary cap (~13 contracts at 50c) ≈ $0.20/trade; Paris R1 Nov 1–3 gives ~8 qualifier matches. Catalyst: Paris Masters R1 Nov 1–3 (17 upcoming in today's /events pull). Trade shape: BUY YES on the leg Kalshi prices >=2c below Gamma (if the dev is a Kalshi discount), spread 1–2c, fee 1c, size ~13 contracts, route marketable. Hard window: collection to Nov 4, verdict by Nov 5. Verdict bar: qualifier mean |dev| >=1.5c AND >=1c above seeded control; REJECT if qualifier mean <=0.5c. Sample: >=6 qualifier matches + >=6 seeded matches. Cost: free (Gamma keyless + Kalshi). Caveat (H-031 lesson): pre-verify the treatment exists in the draw — qualifier matches must be listed on both venues before the first read counts.

===== FLASH RESPONSE =====
### Red-Team Analysis of Candidate Hypotheses

---

### PITCH 1 — Dec FOMC Hike Leg: Kalshi vs. PMUS

**Efficient-Market Red Team:**
This is an attention-mechanism duplicate in disguise (a direct violation of H-007, H-008, and H-018 lessons). The premise assumes retail traders blindly repriced Kalshi's hike leg on Oct 28 presser headlines while Polymarket US (PMUS) makers priced off SOFR/Fed Funds futures. In reality, modern cross-venue makers arb the hike leg via automated API feeds tied directly to CME FedWatch/futures; the observed 73.5¢ $\to$ 76.5¢ move on Kalshi coincided with a macro repricing of terminal rate paths across all institutional desks, not an isolated retail dislocation. Furthermore, Dec-H25 trades around 70¢. Taker fee at 70¢ is $\lceil 0.07 \times 1 \times 0.70 \times 0.30 \rceil = 2¢$. With a 1¢ bid-ask spread on Kalshi and a 1¢ spread on PMUS, executing a marketable leg requires paying at least 3¢–4¢ in crossing costs and fees. A 1.5¢ expected mean deviation is completely submerged by round-trip transaction costs.

* **(a) Mechanism Plausibility: 2/5** — Relies on retail presser attention; cross-venue arb bots track rates instruments tick-for-tick.
* **(b) Falsifiability: 5/5** — Clean test: 15 daily reads over Nov 1–20 evaluating $|Kalshi - PMUS| \ge 1.5¢$ vs. $\le 0.5¢$.
* **(c) Novelty: 2/5** — Re-treads H-030/H-037; merely shifts the measured strikes from hold to hike.
* **(d) Expected Edge/Effort: 2/5** — Data is free, but gross edge (1.5¢) is smaller than the 2¢ taker fee + 1¢ half-spread.
* **(e) Viability: 1/5** — Dead on economics; institutional makers price both venues off identical rate curves.
* **(f) Meatiness: 2/5** — At 5% sizing ($5 / ~70¢ \approx 7$ contracts), gross theoretical profit on a 1.5¢ dislocation is $0.10, which turns negative after fees.
* **(g) Executability: 2/5** — Cross-venue spread cannot be traded marketably without giving up 3¢–4¢.

---

### PITCH 2 — NBA Back-to-Back Fatigue: Kalshi vs. Devigged Books

**Efficient-Market Red Team:**
The assumption that Kalshi retail underweights back-to-back (B2B) fatigue while Vegas sportsbooks price it in relies on the myth that Kalshi sports books are un-arb'd retail playgrounds. High-frequency sports market-makers quote KXNBAGAME off live feeds (Pinnacle/Circa devigged lines). Furthermore, "rested" vs. "fatigued" differentials are already priced into the closing lines of the underlying sportsbooks; Kalshi’s quotes are simple programmatic conversions of these devigged book odds. Any apparent residual $\ge 1.5¢$ deviation is an artifact of latency differences between the Odds API polling interval and Kalshi's live book, or divergence in devigging methodology (e.g., additive vs. power vs. Shin methods), not a persistent behavioral anomaly.

* **(a) Mechanism Plausibility: 3/5** — Fatigue is a real physical edge, but market makers on Kalshi consume Pinnacle feeds that already devig this exact adjustment.
* **(b) Falsifiability: 4/5** — Easily falsified with 10 B2B legs vs. 10 rested legs across Nov 1–14.
* **(c) Novelty: 4/5** — Evaluates a specific, conditional physical state (B2B rest) against devigged consensus rather than an unconditional level read.
* **(d) Expected Edge/Effort: 3/5** — Moderate; costs 1 Odds API credit per slate, but execution edge after fees (2¢ taker fee at 50¢) will consume a 1.5¢ deviation.
* **(e) Viability: 2/5** — Maker fees are required to extract edge; entering via marketable orders pays 2¢ taker fee + 1¢ spread, resulting in negative EV.
* **(f) Meatiness: 3/5** — High frequency (daily slates), catalyst is immediate (nightly).
* **(g) Executability: 2/5** — Requires marketable entry on a 50¢ contract (fee: 2¢, spread: 1¢). To profit, dev must consistently exceed 3¢, which liquid NBA books rarely permit.

---

### PITCH 3 — NFL Injury-News Dev Amplification (S-008 Extension)

**Efficient-Market Red Team:**
H-006's 3.52¢ deviation on the Minnesota Vikings offensive line was an unrepeated single-event outlier. In NFL markets (the most liquid sports contracts on Kalshi), news-scraping latency arb dominates. Professional syndicates run sub-second scrapers on team beat reporters and official injury designations. Retail traders do not systematically drive prices away from consensus; rather, Kalshi books often move *ahead* of recreational sportsbooks (or the Odds API feed's cache), creating a phantom "deviation" that is purely a time-sync mismatch. If measured against true real-time Pinnacle lines, the deviation is near zero. Furthermore, an injury announced $<24$h before kickoff triggers wider spreads on Kalshi as makers pull depth, making a marketable fill trade at the crossing boundary ($>2¢$ cost).

* **(a) Mechanism Plausibility: 3/5** — Overreaction to breaking news exists behaviorally, but modern syndicates arb NFL books rapidly. Phantom arb from Odds API polling lag is the dominant risk.
* **(b) Falsifiability: 4/5** — Strict criteria ($\ge 6$ injury games vs. $\ge 10$ clean games across Weeks 9–10).
* **(c) Novelty: 4/5** — Tests event-driven conditional volatility rather than static consensus level.
* **(d) Expected Edge/Effort: 3/5** — Integrates with the existing CLV rig; minimal incremental effort, but high hurdle to clear fees.
* **(e) Viability: 2/5** — Fading injury moves via marketable orders runs directly into adverse selection (makers widening to 2¢–3¢ spreads post-news).
* **(f) Meatiness: 3/5** — Highly liquid, tight limits; at 5% sizing ($5), turnover is capped to Sundays/Mondays.
* **(g) Executability: 3/5** — Trade shape demands fading a fast-moving headline marketably; slippage and 1–2¢ taker fees make this unprofitable unless dev $>3.5¢$.

---

### PITCH 4 — PMUS House Control vs. PMUS House Seats Implied Majority (VALIDATION-TRACK)

**Efficient-Market Red Team:**
This is an internal consistency / adding-up pitch under an analytical alias, violating the standing instruction: *"no new sum-of-legs/adding-up candidates."* While pitched as a validation track to unblock T-014/H-042, treating a discrepancy between the seat-count threshold sum and the control binary as a localized Kalshi mispricing ignores basic structural convexity: PMUS seat thresholds allow ties/runoffs or have distinct edge-case settlement wording compared to the binary majority market. Even if PMUS is internally consistent ($|dev| \le 1¢$), it does not prove Kalshi's 4–6¢ spread is exploitable. Kalshi's seat buckets have prohibitive bid-ask friction and taker fees, preventing execution on the synthetic spread.

* **(a) Mechanism Plausibility: 4/5** — Plausible structural verification: isolating whether the distribution-to-binary mapping gap is venue-specific (maker fragmentation on Kalshi) or universal.
* **(b) Falsifiability: 5/5** — Crystal clear: 3 daily reads on PMUS keyless endpoints resolve it before Nov 3.
* **(c) Novelty: 2/5** — Pure validation extension of H-042/T-014; generates no independent trading thesis.
* **(d) Expected Edge/Effort: 4/5** — Zero capital at risk, zero API credits consumed (keyless gateway), directly resolves an active trade block.
* **(e) Viability: 3/5** — Has no standalone PnL (validation track), but provides the required statistical clearance to kill or clear T-014.
* **(f) Meatiness: 1/5** — $0 expected direct dollars (non-traded validation).
* **(g) Executability: 4/5** — Flawless purely as a validation read; 1/5 if attempting to trade the seat buckets due to multi-leg fee stacks.

---

### PITCH 5 — Paris Masters Qualifier Legs: Kalshi vs. Gamma

**Efficient-Market Red Team:**
ATP qualifier matches on Kalshi suffer from thin liquidity and wide spreads (frequently 2¢–4¢ wide, not the assumed 1¢). Gamma’s pricing reflects a global liquidity pool, but comparing mid-market prices between Kalshi and Gamma on low-profile qualifiers is a classic paper-trading illusion. You cannot execute at mid. The moment you cross the spread to buy YES on Kalshi, you hit an ask 2¢ above mid, and paying the 1¢ taker fee completely wipes out the targeted 1.5¢ edge. Furthermore, tennis match settlement rules across platforms are a notorious failure point: Gamma and Kalshi have divergent void/retirement rules (e.g., 1 full set played vs. match completion vs. first ball served), precisely echoing the H-054 settlement rule failure.

* **(a) Mechanism Plausibility: 3/5** — Retail name-recognition bias on qualifiers is plausible, but thin books reflect illiquidity, not necessarily mispricing.
* **(b) Falsifiability: 3/5** — Fragile: depends on qualifiers actually being listed simultaneously on both venues before R1 matches conclude (H-031 failure mode).
* **(c) Novelty: 4/5** — Isolates player qualification status as an information asymmetry split.
* **(d) Expected Edge/Effort: 2/5** — Significant execution drag from manual contract cross-referencing and settlement rule verification.
* **(e) Viability: 1/5** — Fatal settlement risk (retirement rules divergence) combined with wide 2¢ spreads on secondary tennis matches.
* **(f) Meatiness: 2/5** — Very short window (Nov 1–3), tiny book depth (often $<100$ contracts on qualifier bids).
* **(g) Executability: 1/5** — Cannot execute marketably. Spreads on ATP qualifier legs on Kalshi are wide, and rules-divergence risk is catastrophic.

---

### Comparative Scorecard & Ranking

| Pitch | Mechanism (a) | Falsifiability (b) | Novelty (c) | Edge/Effort (d) | Viability (e) | Meatiness (f) | Executability (g) | Total |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Pitch 3 (NFL Injury)** | 3 | 4 | 4 | 3 | 2 | 3 | 3 | **22** |
| **Pitch 2 (NBA Fatigue)** | 3 | 4 | 4 | 3 | 2 | 3 | 2 | **21** |
| **Pitch 4 (PMUS Midterms)** | 4 | 5 | 2 | 4 | 3 | 1 | 4 | **23\*** |
| **Pitch 1 (Dec FOMC Hike)** | 2 | 5 | 2 | 2 | 1 | 2 | 2 | **16** |
| **Pitch 5 (Paris Qualifiers)**| 3 | 3 | 4 | 2 | 1 | 2 | 1 | **16** |

*\*Pitch 4 has the highest technical score due to near-zero effort, zero cost, and decisive validation utility, but carries zero direct PnL.*

---

### Best-First Ranking with One-Line Reasons

1. **PITCH 4 — PMUS House Control vs. Implied Majority:** Best operational utility; costs zero API credits and uses a keyless gateway to decisively kill or unblock the lingering H-042/T-014 trade before Nov 3.
2. **PITCH 3 — NFL Injury-News Amplification:** Most viable tradable candidate; operates on the most liquid contracts (tightest spreads) and tests a genuine flow-driven overreaction rather than static latency.
3. **PITCH 2 — NBA Back-to-Back Fatigue:** Decent hypothesis with rapid cycle times, but likely dead on arrival after subtracting the 2¢ taker fee from devigged consensus.
4. **PITCH 1 — Dec FOMC Hike Leg:** Re-heats an attention-story failure (H-007/H-018) on an instrument where taker fees (2¢) and crossing costs heavily exceed any 1.5¢ macro mispricing.
5. **PITCH 5 — Paris Masters Qualifiers:** Worst of the batch; fatally exposed to H-054 style retirement settlement rule mismatches and untradable wide spreads on secondary tennis legs.

---

### The TWO Strongest Pitches

* **PITCH 4 (PMUS Midterm Validation Track):** The strongest analytical candidate. It does not risk execution capital on paper illusions, adheres to the rule that cross-venue divergences require structural checks, and provides an immediate, free, falsifiable answer to whether H-042 is an actionable Kalshi-localized maker dislocation.
* **PITCH 3 (NFL Injury-News Amplification):** The strongest trade-seeking candidate. The NFL book has the necessary liquidity and penny spreads to make execution possible; testing whether late-breaking news creates an exploitable retail overreaction isolates an actual flow mechanism rather than an impossible cross-venue arb.

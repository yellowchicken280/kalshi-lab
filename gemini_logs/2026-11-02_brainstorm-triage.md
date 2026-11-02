# 2026-11-02 brainstorm triage (gemini-3.8-flash, thinking low)

## Prompt

Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only.
Rank them best-first with one-line reasons and name the TWO strongest.

Context: Kalshi demo-money lab, ~$260 portfolio, 5% position cap ($13 max loss), probationary cap 2.5% ($6.50). Fees: Kalshi taker ceil(0.07*C*P*(1-P)), min 1c. Recent ledger state: cross-venue agreement is the default on liquid books (Kalshi vs PMUS hold legs 0.44c, WS series 0.25c); sums/adding-up are deprioritized (no new sum candidates); in-play sports arb is saturated; attention mechanisms are 0-3; the December hike leg vs FedWatch was just REJECTED as a stale-benchmark artifact; settlement-rules equivalence must be verified before any cross-venue pair counts (Senate seats E52 died on it); the Nov 3 midterm election is tomorrow; the Oct CPI print is Nov 10; FOMC minutes Nov 18; Dec 9 FOMC decision.

P1 — December hike leg cross-venue gap (Kalshi H25 vs PMUS hike25) [TRADE-TRACK]
Hypothesis: Kalshi's Dec hike leg sits persistently above PMUS's Dec hike leg (mean |dev| >= 1.5c, daily Nov 2-9).
Mechanism: December is the back month; Kalshi's back-month hike leg is quoted by a thinner maker set than PMUS's flagship macro book. Verified today: Kalshi Dec-H25 73.5c (73/74) vs PMUS hike25 70/71 (mid 70.5c) -> dev +3.0c; the hold leg agrees (Kalshi H0 26.5 vs PMUS nochng 27.5, dev -1.0c, matching H-037's 0.93c panel), so the segmentation is leg-specific (hike only), exactly where the Oct 28 presser news landed. PMUS's hike leg matches the futures-implied level (FedWatch hike 70.7% via the Oct 30 fallback benchmark) to 0.2c — Kalshi is the outlier, not the futures.
Counterparty: PMUS's macro makers vs Kalshi's thin back-month book. Why-it-survives: back-month legs get less quoting attention; contracts aren't fungible; H-037 showed the hold leg agrees so this is not a generic venue gap.
Economics: 3.0c gross today. Taker pair is fee-negative at 3c (Kalshi taker ~2c + PMUS taker ~2c = 4c); the trade needs the gap to widen to >=5c net (T-003 FLAG) or maker execution on the PMUS leg (rebate -0.26c). At the probationary cap a 5c-net convergence is ~$0.35-0.55/trade. The test measures persistence; the trade fires only on a FLAG.
Trade shape: leg KXFEDDECISION-26DEC-H25, side SELL YES at 73c bid (buy PMUS hike25 YES at 71c ask), spread 1c, fee ~2c Kalshi taker, size ~8 contracts at probationary cap, route marketable via CA egress IF gap reaches 5c net. Settlement equivalence: both resolve on the Dec 9 decision; verify rules day-1 per the H-054 lesson. Catalyst Dec 9 (37 days out — outside the 14-day graduation window, so a pass is measurement-only, no thesis draft). Hard window Nov 2-9, verdict Nov 10. Bar: mean |dev| >= 1.5c CONFIRM; <= 0.5c REJECT. Sample: 7 daily reads. Free.

P2 — November CPI ladder vs November nowcast [TRADE-TRACK]
Hypothesis: the November CPI ladder's fitted implied mu deviates from the Cleveland Fed November nowcast (0.5415%) by >= 0.05pp on the panel mean, daily Nov 2-16.
Mechanism: the November ladder just listed (thin: T0.6 unquotable, T0.5 bid 6/ask 7) while the nowcast rolled to November at 0.5415% — a hot early-month read with almost no November data behind it. Either the ladder is stale (makers haven't repriced to the new nowcast vintage) or the early-month nowcast is noise. The test separates the two by watching the dev as November data arrives. Day-1 implied mu ~0.19% (from T0.4 15.5c / T0.5 6.5c) vs nowcast 0.5415% -> dev ~-0.35pp, an order of magnitude above the bar.
Counterparty: November-ladder makers quoting off the stale October vintage (0.2421%). Why-it-survives: the nowcast roll is a calendar event nobody wires into a daily ladder screen; the ladder is thin and newly listed.
Economics: IF real, the ATM leg (T0.5, 6/7, fee 1c) is mispriced by tens of cents; at the probationary cap (~90 contracts at 7c) that's several dollars. But the nowcast-noise confound is severe — the verdict hinges on the nowcast's stability, not just the dev size.
Trade shape: leg KXCPI-26NOV-T0.5, side BUY YES at 7c ask IF the dev persists >= 0.05pp with a stable nowcast for 3+ reads AND the book fills (>=4 two-sided legs; day-1 gate: T0.6 quotable). Fee 1c at 7c, size ~90 contracts, route marketable via CA egress (Economics). Catalyst: Nov CPI print Dec 10. Hard window Nov 2-16, verdict Nov 17. Bar: mean |dev| >= 0.05pp CONFIRM; <= 0.02pp REJECT. Sample: 10 daily reads. Free.

P3 — Post-election seats + control convergence speed [VALIDATION-TRACK]
Hypothesis: after the Nov 3 election is called, one venue's seats/control books converge to the called outcome measurably slower than the other's (validation-track speed test, no trade).
Mechanism: PMUS's rebate-backed book should reprice to a called result faster than Kalshi's retail book. The Nov 3 election is the cleanest speed test in the lab's calendar. Reads owned by this job's 3x/day cycles (08:46/14:12/20:12 PT Nov 3) + Nov 4-5 morning runs — the H-047 ownership failure is fixed by naming this job's cycles as owner upfront.
Counterparty: n/a (validation). Why-it-survives: n/a — measures repricing speed; value is adjudicating whether Kalshi's seats/control books lag PMUS after a called result (bears on T-001/T-002 execution timing).
Economics: n/a (validation-track).
Test: at each read Nov 3 20:12 PT, Nov 4 08:46/14:12/20:12, Nov 5 08:46: Kalshi-implied P(R>=218) and PMUS-implied P(R>=218) vs the called outcome (100 if D House called, 0 if R; same for Senate control). Bar: one venue's dev stays >= 2c while the other's is <= 0.5c at the same read -> laggard identified; both <= 0.5c by Nov 4 20:12 -> no lag. INCONCLUSIVE if the House isn't called by Nov 5. Hard window Nov 3-5, verdict Nov 6. Sample: 5 reads x 2 venues. Free.

P4 — CPI headline-core wedge vs energy news [VALIDATION-TRACK]
Hypothesis: the ladder-implied headline-core wedge (headline mu minus core mu) breaks from the nowcast wedge (0.2421% - 0.2114% = 0.0307pp) by >= 0.05pp persisting 3+ days, daily Nov 2-9.
Mechanism: makers quote the headline and core ladders off the same nowcast vintage; gasoline moves headline only. If the wedge doesn't move when gasoline news lands, one ladder is stale. Today the ladders imply 0.22 - 0.19 = 0.03pp — glued to the nowcast wedge.
Counterparty: n/a (validation). Why-it-survives: nobody wires the wedge; the two ladders have separate maker sets.
Economics: n/a (validation-track; value is as the model-validation leg for H-045/H-052 — if the wedge breaks on energy news, one ladder is mispriced and the pair becomes a trade).
Test: daily Nov 2-9, wedge_ladder vs wedge_nowcast; on EIA gasoline-release days check the wedge move vs the gasoline move. Bar: |wedge_ladder - wedge_nowcast| >= 0.05pp persisting 3+ days -> CONFIRM as a real divergence; <= 0.02pp throughout -> REJECT (glued). Hard window Nov 2-9, verdict Nov 10. Sample: 7 daily reads. Free (piggybacks H-045/H-052 reads).

P5 — Senate ladder thin-leg overnight jumps: churn vs information [VALIDATION-TRACK]
Hypothesis: most >= 3c overnight moves in the seats ladder's thin interior legs (E46-E54) have no race-news driver behind them (quote churn, not information), daily Nov 2-9.
Mechanism: the H-029 quote-churn lesson applied to the ladder — E46 jumped +4c Nov 1 evening -> Nov 2 morning while the senate_model race probs barely moved. Thin legs + retail flow churn; the T-002 watch should not chase overnight ladder moves if they are mostly noise.
Counterparty: n/a (validation). Why-it-survives: n/a — measures whether leg moves are signal or noise; value is calibrating how much the T-002 watch should react to overnight ladder moves.
Economics: n/a (validation-track).
Test: daily Nov 2-9: for each interior leg (E46-E54), overnight Dmid (snapshot to snapshot) vs Dfitted-prob from senate_model race probs; classify each >= 3c leg-move as EXPLAINED (fitted move same direction >= 1c) or CHURN. Bar: >= 50% of >= 3c moves unexplained -> churn confirmed; <= 20% unexplained -> moves are information (REJECT). Hard window Nov 2-9, verdict Nov 10. Sample: 7 days x 9 legs. Free (piggybacks the snapshot + senate_model).

## Response

### Efficient-Market Red Teams & Hypothesis Scoring

---

### P1 — December Hike Leg Cross-Venue Gap (Kalshi H25 vs PMUS hike25)
* **Efficient-Market Red Team:** The observed +3.0c gap is an illusion created by non-fungibility, timing mismatches, and fee hurdles. If you attempt to short Kalshi at 73c and buy PMUS at 71c, taker fees instantly consume 4.0c (Kalshi ~2.0c + PMUS ~2.0c), making a static 3.0c spread structurally unharvestable. The quote difference persists not because Kalshi makers are "asleep," but because the round-trip arb boundary is roughly $\pm 4.5\text{c}$. Market makers on Kalshi widened the spread post-presser to account for inventory skew and the cost of capital over a 37-day holding horizon. If the gap widens to 5c, it will be due to order flow or news divergence that gets quickly faded before a multi-leg retail demo bot can execute both legs without adverse selection.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **3** (Structural fee barrier explains the wedge; makers aren't necessarily wrong).
  * (b) Falsifiability: **4** (Clean measurement bounds: $\ge 1.5\text{c}$ confirm, $\le 0.5\text{c}$ reject).
  * (c) Novelty: **3** (Iterates on H-037/H-054; standard cross-venue basis test).
  * (d) Expected Edge / Effort: **2** (Fee hurdle of $\sim 4\text{c}$ requires a rare 5c dislocation).
  * (e) Viability: **2** (Gross spread of 3c is net-negative; non-fungible capital lockup for 37 days on a $260 book).
  * (f) Meatiness: **1** (Probationary size of 8 contracts yields $<\$0.50$ profit if filled, while locking up $6.50 for over a month).
  * (g) Executability: **2** (Execution requires dual-leg marketable taker fills at extreme ends of the quote band without leg-risk).

---

### P2 — November CPI Ladder vs November Nowcast
* **Efficient-Market Red Team:** The massive 0.35pp discrepancy between the ladder ($\sim 0.19\%$) and the Cleveland Fed Nowcast ($0.54\%$) is textbook model error by the proposer. Early-month nowcasts (on day 2 of the month) are heavily driven by volatile historical autoregressive priors, statistical noise, and seasonal factors with virtually zero November high-frequency data ingested. The ladder makers are not pricing off a "stale October vintage"; they are pricing a rational distribution centered around underlying run rates ($\sim 0.20\text{--}0.25\%$) rather than an unhinged early-month nowcast print. Buying T0.5 at 7c assumes the Cleveland Fed's point estimate will hold; when the nowcast inevitably mean-reverts down toward 0.25% as data arrives, the 7c contract goes to 0c.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **1** (The mispricing story assumes an unproven early-month nowcast is ground truth over makers).
  * (b) Falsifiability: **4** (Dev tracking $\ge 0.05\text{pp}$ over 10 days is easily tracked and killed).
  * (c) Novelty: **4** (Applies CPI nowcast-vs-ladder to the newly listed front-month boundary).
  * (d) Expected Edge / Effort: **1** (High risk of bleeding demo capital on an unanchored out-of-the-money long shot).
  * (e) Viability: **1** (Negative expected value; counterparty is not dumb, the nowcast is simply premature).
  * (f) Meatiness: **3** (At 7c, capacity exists at the probationary cap for $\sim 90$ contracts, but the trade is structurally flawed).
  * (g) Executability: **3** (T0.5 is 6/7, but T0.6 is unquotable; book is too illiquid to support clean implied parameter fitting).

---

### P3 — Post-Election Seats + Control Convergence Speed
* **Efficient-Market Red Team:** Post-election speed differences on low-frequency snapshot schedules (08:46 / 14:12 / 20:12 PT) will capture nothing useful. Fast money and maker algos reprice called races within *seconds* or *minutes*. Checking books on a ~6-hour delay will show both venues sitting at $100$ or $0$ (or at the boundaries of the resolution fee schedule). The hypothesis assumes retail lag lingers across multi-hour cycles; in reality, any visible cross-venue lag on a 6-hour interval is driven by differing settlement date rules, concession ambiguities, or API caching artifacts—not actionable repricing latency.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **3** (Venue lag exists, but measuring it on a 6-hour resolution is like measuring millisecond latency with a calendar).
  * (b) Falsifiability: **4** (Clear binary metrics; if both venues are $\le 0.5\text{c}$ by Nov 4 20:12, it cleanly rejects).
  * (c) Novelty: **4** (Clean direct application to a scheduled major macro event).
  * (d) Expected Edge / Effort: **3** (Validation-track: zeroes direct dollar risk while evaluating execution timing for T-001/T-002).
  * (e) Viability: **3** (Structural diagnostic value only; cannot be monetized directly).
  * (f) Meatiness: **3** (Catalyst is immediate—tomorrow, Nov 3; fast resolution).
  * (g) Executability: **5** (Zero capital commitment; passive observational tracking).

---

### P4 — CPI Headline-Core Wedge vs Energy News
* **Efficient-Market Red Team:** The ladder-implied wedge ($0.03\text{pp}$) matching the nowcast wedge ($0.0307\text{pp}$) indicates the market is already efficiently pricing the correlation between the two distributions. The proposer assumes retail/independent maker sets on the core vs. headline ladders trade in isolation and miss EIA energy prints. In practice, automated market makers quote both ladders concurrently via correlated pricing kernels. If energy prices move, headline shifts and the wedge widens instantaneously. A divergence of $\ge 0.05\text{pp}$ surviving for 3+ consecutive days is structurally impossible unless energy markets reverse within that 72-hour window.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **4** (Identifies an exact structural mechanism—energy shocks passing through headline only).
  * (b) Falsifiability: **4** (Strict tracking: $\ge 0.05\text{pp}$ for 3+ days confirms; $\le 0.02\text{pp}$ rejects).
  * (c) Novelty: **4** (Novel synthetic structural validation tracking relative value across ladders).
  * (d) Expected Edge / Effort: **4** (Zero marginal collection cost; rides existing H-045/H-052 data infrastructure).
  * (e) Viability: **4** (Validation-track that sets up high-probability pairs trading if makers fail to co-integrate).
  * (f) Meatiness: **2** (Validation only; immediate catalyst on Nov 10 CPI release).
  * (g) Executability: **4** (Pure data-logging with no fee friction or fill risk).

---

### P5 — Senate Ladder Thin-Leg Overnight Jumps: Churn vs Information
* **Efficient-Market Red Team:** Interior ladder moves (E46–E54) of $\ge 3\text{c}$ overnight are not uninformative "retail quote churn"; they reflect inventory rebalancing by the sole quoting market maker or the pricing-in of late-breaking state-level polling drops (e.g., late Nevada or Pennsylvania early-vote updates) that aggregate models incorporate with a smoothing delay. Labeling any move that deviates from the `senate_model` as "churn" assumes the lab's local polling aggregation model possesses superior real-time information to the quoting participants.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **3** (Thin books do churn, but local model divergence does not conclusively prove the market's move was noise).
  * (b) Falsifiability: **3** (Subject to model misspecification: whether a move is "explained" depends entirely on the sensitivity parameter of `senate_model`).
  * (c) Novelty: **3** (Derivative of H-029 quote churn findings).
  * (d) Expected Edge / Effort: **2** (High effort to log 9 legs $\times$ 7 days with ambiguous signal attribution).
  * (e) Viability: **2** (Confirmatory calibration only; does not produce a standalone tradeable edge).
  * (f) Meatiness: **2** (Window closes Nov 10, but midterms resolve Nov 3–4, polluting the post-election data window).
  * (g) Executability: **4** (Passive observational logging; zero execution friction).

---

### Final Rankings (Best-First)

1. **P4 (CPI headline-core wedge vs energy news)** — *Zero-cost validation check on automated maker co-integration that lays the groundwork for high-conviction relative-value pair trades.*
2. **P3 (Post-election seats + control convergence speed)** — *Immediate catalyst with zero dollar risk that stress-tests platform execution latency across a live national macro event.*
3. **P1 (December hike leg cross-venue gap)** — *Real basis dislocation, but heavily degraded by Kalshi/PMUS taker fees and a 37-day capital tie-up on a small balance.*
4. **P5 (Senate ladder thin-leg overnight jumps)** — *High observation maintenance across 9 interior legs with noisy attribution against a static polling model during a live election.*
5. **P2 (November CPI ladder vs November nowcast)** — *Lethal model error: mistakes a noisy, unanchored early-month Cleveland Fed nowcast for actionable mispricing in the market.*

---

### The TWO Strongest Hypotheses
* **P4 (CPI headline-core wedge vs energy news)**: Strongest theoretical grounding. By auditing whether headline and core implied means decouple rationally upon EIA inventory data, it validates whether relative-value market makers are actually maintaining synthetic parity. It runs for free on existing pipeline runs.
* **P3 (Post-election seats + control convergence speed)**: Strongest operational utility. With the midterms occurring immediately, tracking the lag provides direct, empirical latency calibration for live execution routing (T-001/T-002) without placing the demo book's capital at risk.

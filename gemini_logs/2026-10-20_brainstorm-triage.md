# Brainstorm triage — 2026-10-20

## Prompt

```
Red-team these candidate prediction-market hypotheses. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort. Rank them best-first with one-line reasons and name the TWO strongest.

Context: this is a Kalshi prediction-market research lab (paper/demo only, never real money). Existing ledger already covers: tennis underdog timing (H-001), NFL divisional underdog premium (H-006), BTC ladder kinks/vol (H-010/H-011), WS dead-leg staleness (H-014), pennant-winner momentum vs books (H-015), WS futures adding-up (H-016), NBA futures adding-up (H-017), Fed blackout spreads (H-018), Fed dovish drift (H-020), WS game moneyline championship premium (H-019), Senate control vs seat-ladder parity (H-027), Senate tail lottery (H-026), House-control Kalshi-vs-PMUS lag (H-028), NBA futures Kalshi-vs-PMUS (H-025), WS Game 1 rest-vs-rust (H-024). Attention-based hypotheses have a 0-2 record (H-007 primetime, H-008 CPI-week spreads both REJECTED). The Odds API free quota is currently EXHAUSTED (resets monthly), so any candidate needing paid pulls is timing-risky. PMUS gateway large-search responses flake; /bbo reads work.

CANDIDATE A — WS Game 1: Kalshi repricing lag on the probable-pitcher announcement
- Market(s): KXMLBGAME (WS Game 1, Fri Oct 23, Brewers host Rays — AL clinch verified 2026-10-20: TB d. CLE 7-3 in ALCS Game 6 Oct 19, WS MIL vs TB)
- Hypothesis: Kalshi's WS Game 1 favorite leg moves <1c in the 2 hours after the probable-pitcher announcement, then reprices >=2c by first pitch — the thin Kalshi game book digests pitching news slowly.
- Mechanism: Kalshi's championship game book has few market makers; sportsbooks reprice within minutes on pitcher news while Kalshi's quote sits stale. If Kalshi moves >=2c within 2h of the announcement, the lag story dies.
- Test: anchor WS Game 1, Fri Oct 23. S-013 (ESPN probables) timestamps the announcement (~Oct 21-22); read Kalshi Game 1 mid pre-announcement, +2h, and pre-first-pitch. Metric: |move| at +2h vs by first pitch. Predicts <1c at +2h and >=2c by first pitch. Free (Kalshi + S-013). Single-shot; verdict Oct 23.
- Different cut: H-019 tests the championship premium LEVEL across games; H-024 tests the rest/rust NARRATIVE on Game 1; this is news-digestion TIMING on the same game.

CANDIDATE B — FOMC decision legs: market-maker size withdrawal into the decision
- Market(s): KXFEDDECISION-26OCT (H25/H0 — the only two-sided legs)
- Hypothesis: top-of-book YES-bid SIZE on H0/H25 contracts >=40% from the Oct 15-16 baseline by Oct 27, while spreads stay glued <=1.5c — makers pull size ahead of the binary jump rather than widening.
- Mechanism: H-018's spreads have sat at 1.0c through 4 blackout days (Oct 17-20) — if makers managed jump risk via spreads, they'd have widened by now; the remaining margin is depth. If size is flat into the decision, the withdrawal story dies.
- Test: anchor the Oct 27-28 FOMC meeting (decision Oct 28 2pm ET; blackout Oct 17-27 per S-011). Daily ~9am PT size reads piggybacking the --h18 reads; baseline Oct 15-16 vs Oct 26-27. Metric: median top-of-book YES-bid size per window. Predicts >=40% contraction. REJECT if contraction <=10%. Free (Kalshi only). Verdict by Oct 28.
- Different cut: H-018 is SPREADS (flat so far); H-020 is the hike leg's LEVEL drift; this is DEPTH.

CANDIDATE C — Ningbo Open home-nation premium on Kalshi
- Market(s): KXWTAMATCH (WTA Ningbo Open, R1 starts TODAY Oct 20 through ~Oct 25)
- Hypothesis: Kalshi KXWTAMATCH Chinese-player legs trade >=2c rich vs devigged book consensus during Ningbo, while non-Chinese-player legs show no such premium.
- Mechanism: home-nation retail bias — Chinese tennis fans overback home players on Kalshi's retail-heavy book while books price off rankings/form. If Chinese-player legs don't diverge from the rest, the home-bias story dies.
- Test: anchor WTA Ningbo, Oct 20-25. Per match-day: dev = Kalshi mid - devigged book consensus on Chinese-player legs vs other legs. Metric: mean dev Chinese vs non-Chinese, ~10-20 leg-days. Predicts Chinese mean dev >= +2c AND non-Chinese <= +0.5c. REJECT if Chinese mean dev <= +0.5c. Cost: ~1 Odds API credit per pull day (quota EXHAUSTED until the monthly reset — collection fires on reset; the tournament may be partially over by then, noted as a timing risk). 
- Different cut: H-001 is underdog TIMING into match start; this is a nationality SEGMENT split.

CANDIDATE D — NBA opening-week game premium vs books (H-019's mechanism, new sport)
- Market(s): KXNBAGAME
- Hypothesis: Kalshi KXNBAGAME favorite legs trade >=1.5c rich vs devigged book consensus on opening-night games (tonight Oct 20 tripleheader: BOS@DET, PHI@NYK, OKC@SAS), decaying to |dev| < 1c by the weekend slate.
- Mechanism: opening-night narrative money (ring night, tripleheader) piles on favorites in Kalshi's retail game book; books price off models and hold the line — the same championship-attention premium H-019 tests for WS games, replicated cross-sport. If Kalshi <= books on opening night, the story dies on this sample.
- Test: anchor NBA opening night Tue Oct 20. Dev = Kalshi favorite-leg mid - devigged book consensus per game, pre-tip reads. Metric: mean dev over the 3 opening-night games vs the Oct 24-25 weekend slate. Predicts opening-night mean >= +1.5c AND weekend |mean| < 1c. REJECT if opening-night mean <= 0. Cost: needs S-014 (Odds API NBA game moneylines, ~1 credit/game-day, ~4-6 credits) — quota EXHAUSTED; fires on reset. Free beyond credits.
- Different cut: H-019 is MLB championship games; H-025 is NBA FUTURES vs PMUS; this is NBA GAME-level vs books.

CANDIDATE E — Fed hold leg: Kalshi vs PMUS cross-venue gap into the decision
- Market(s): Kalshi KXFEDDECISION-26OCT-H0 vs PMUS rdc-usfed-fomc-2026-10-28-nochng
- Hypothesis: Kalshi's H0 (hold) YES mid sits persistently >=1.5c away from PMUS's no-change mid (same direction) over Oct 20-28 — the two venues' Fed books are quoted by different maker sets and nobody enforces the parity.
- Mechanism: Kalshi's Fed book is retail-heavy (H20's dovish-drift test); PMUS's rdc macro book draws a different crowd; the contracts aren't fungible so the gap persists unarbitraged. If |dev| <= 0.5c throughout, the segmentation story dies.
- Test: anchor the Oct 28 2pm ET decision. Daily ~9am PT Oct 20-28: dev = Kalshi H0 mid - PMUS no-change mid (S-017-style pulls; PMUS slug verified in the Oct 13 gateway enumeration). Metric: mean |dev| over ~9 days. Predicts >= 1.5c. REJECT if <= 0.5c. Free (Kalshi + PMUS keyless gateway; /bbo endpoint works, only large gateway searches flake).
- Different cut: H-018/H-020 are Kalshi-INTERNAL (spreads, dovish drift); T-010 is Kalshi vs FedWatch (professional rates); this is Kalshi vs PMUS retail-venue parity.
```

## Response (gemini-3.8-flash, thinking low)

Here is the red-team evaluation across mechanism plausibility, falsifiability, novelty, and edge per effort unit.

---

### Candidate Evaluations

#### CANDIDATE A — WS Game 1: Repricing Lag on Probable Pitchers
* **(a) Mechanism Plausibility: 2/5** — Major flaw: Probable pitchers for World Series Game 1 are largely known days in advance based on rotation rest. The formal "announcement" is mostly administrative, not genuine news shock. Even if delayed, WS markets attract high automated attention; cross-market arb bots reprice Kalshi game markets off Pinnacle/Cris feeds inside seconds, not 2 hours.
* **(b) Falsifiability: 2/5** — Single-shot $N=1$. If the line moves 0.5c by first pitch because the market was already priced efficiently, did the lag fail or was the announcement non-informative? Unresolvable attribution error on an $N=1$ test.
* **(c) Novelty: 4/5** — Distinct timing cut from H-019 (level) and H-024 (rest/rust).
* **(d) Edge / Effort: 2/5** — Zero data cost, but extremely high fragility; betting on an $N=1$ news delay yields low durable edge.

#### CANDIDATE B — FOMC Decision Legs: MM Size Withdrawal into Decision
* **(a) Mechanism Plausibility: 5/5** — Textbook market microstructure. When binary jump risk looms (central bank announcement) and price discovery halts under blackout, adverse selection skyrockets. Makers who are bound by tight spread incentives or tick bounds will naturally collapse resting top-of-book depth to minimize toxic fill sizes. 
* **(b) Falsifiability: 5/5** — Clean, hard numerical bound ($\ge 40\%$ vs $\le 10\%$). High temporal density over Oct 26–28 eliminates $N=1$ noise.
* **(c) Novelty: 5/5** — High. The ledger has examined spreads (H-018) and price drift (H-020), but has zero coverage of depth/liquidity withdrawal dynamics.
* **(d) Edge / Effort: 5/5** — Piggybacks existing H-018 reads; zero API cost; direct, high-utility execution insights for quote sizing around jump events.

#### CANDIDATE C — Ningbo Open: Home-Nation Premium on Kalshi
* **(a) Mechanism Plausibility: 1/5** — Kalshi is a US-regulated, CFTC-compliant exchange predominantly populated by US/Western retail and quant prop desks. The assumption that mainland Chinese retail traders are flocking to Kalshi's WTA book to bet on domestic players defies userbase reality and onboarding/funding barriers.
* **(b) Falsifiability: 2/5** — Broken by execution. The Odds API quota is exhausted, meaning baseline ground truth cannot be established during R1/R2 when Chinese players are active. Delayed collection invalidates the experiment.
* **(c) Novelty: 4/5** — Novel nationality cut vs H-001.
* **(d) Edge / Effort: 1/5** — Blocked by API limits; relies on a fundamentally flawed demographic premise.

#### CANDIDATE D — NBA Opening-Week Game Premium vs Books
* **(a) Mechanism Plausibility: 2/5** — Relies on attention/narrative bias ("ring night"), a class of hypotheses that has already gone 0-2 on the ledger (H-007, H-008). Furthermore, opening games have massive liquidity and sharp eyes; books and exchange arbers do not leave 1.5c free on the table on opening night.
* **(b) Falsifiability: 1/5** — Dead on arrival for opening night. Odds API quota is exhausted *today* (Oct 20); you cannot test opening night pre-tip vs devigged consensus without the consensus feed.
* **(c) Novelty: 3/5** — H-019 cross-sport port, but standard favorite-bias logic.
* **(d) Edge / Effort: 1/5** — Blocked by data starvation at $T=0$.

#### CANDIDATE E — Fed Hold Leg: Kalshi vs PMUS Cross-Venue Gap
* **(a) Mechanism Plausibility: 4/5** — Plausible structural friction. Kalshi and PMUS operate under different regulatory boundaries, clearing frameworks, fee structures, and capital pools. Without an automated, capital-efficient cross-venue fungible arb mechanism, disjoint market-maker sets can allow a sticky basis to persist on low-vol macro legs.
* **(b) Falsifiability: 4/5** — Highly falsifiable with continuous 9-day parallel /bbo time series; unambiguous thresholds ($\ge 1.5\text{c}$ vs $\le 0.5\text{c}$).
* **(c) Novelty: 4/5** — Distinct from internal drift (H-020) and FedWatch institutional comparisons (T-010); extends H-028/H-025 cross-venue architecture to macro contracts.
* **(d) Edge / Effort: 5/5** — Zero external API cost (Kalshi + PMUS `/bbo` endpoints are working/free); actionable basis-trading insight.

---

### Ranked Hypotheses

1. **CANDIDATE B (FOMC Size Withdrawal)** — *Flawless microstructural grounding that repurposes active zero-cost collection infrastructure to measure jump-risk depth collapse.*
2. **CANDIDATE E (Fed Hold Kalshi vs PMUS)** — *Exploits real cross-venue capital-segmentation frictions using proven, free `/bbo` endpoints without dependency on broken APIs.*
3. **CANDIDATE A (WS Game 1 Pitcher Lag)** — *Suffers from an uninformative $N=1$ event and likely pre-digested rotation news, but is at least fully operational and zero-cost.*
4. **CANDIDATE D (NBA Opening-Week Premium)** — *Mechanism is crippled by prior 0-2 attention-hypothesis failures and is physically untestable tonight due to an exhausted Odds API quota.*
5. **CANDIDATE C (Ningbo Open Home Bias)** — *Suffers from a completely inverted geographic demographic assumption for Kalshi and has no usable data pipeline.*

---

### The TWO Strongest Candidates

1. **CANDIDATE B (FOMC Size Withdrawal)**
2. **CANDIDATE E (Fed Hold: Kalshi vs PMUS Gap)**

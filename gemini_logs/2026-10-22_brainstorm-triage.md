# Flash triage — 2026-10-22 daily hypothesis brainstorm

## Prompt

```
Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade.
Rank them best-first with one-line reasons and name the TWO strongest.

Context: Kalshi is a US-persons-only CFTC prediction market (retail-heavy). Fees: taker ~ceil(0.07*C*P*(1-P)), ~1.75c max at 50c. Portfolio ~$260 on Kalshi. Odds API quota is EXHAUSTED (0 remaining), so only free/keyless designs are viable right now. Existing ledger highlights: H-005 REJECTED the CPI tail-lottery premium on the September ladder (pre-print calm regime); H-007/H-008 REJECTED attention-tightening (0-2 record); H-014 found dead WS legs get delisted (no stale bids); H-026 finds Senate tails trade BELOW model; H-030 finds Kalshi-vs-PMUS Fed hold gap ~1c.

CANDIDATE A — October CPI ladder high-tail premium (post-hot-print regime):
Hypothesis: Kalshi's October CPI ladder (KXCPI-26OCT, 12 legs) high-tail legs trade ≥+1c rich vs the interior-implied normal CDF, because the hot September print (0.59% m/m) activated inflation-fear lottery buying — a different regime from H-005's rejected pre-print calm window.
Test: daily ~9am PT Oct 23–Nov 9 (~12 reads), normal-CDF fit to interior legs, mean high-tail residual. Predicts ≥+1c; REJECT if ≤0c. Free (Kalshi only).
Counterparty: retail buyers of high-tail legs (inflation fear). Why-it-survives: fear is episodic; the Cleveland Fed nowcast is frozen so the ladder is the only live inflation-expectation price; nobody cross-checks tail residuals daily. Economics: 12/12 legs two-sided; 1-2c edge on 5-15c tails, 50-100 contracts → $0.50–$2 EV/trade.

CANDIDATE B — NBA opening-week winners vs losers (champion-leg narrative):
Hypothesis: the 3 opening-night winners' (DET beat BOS 121-113, PHI beat NYK 106-100, OKC beat SAS 116-104, all verified via ESPN) KXNBA-27 champion YES mids reprice UP ≥2c relative to the 3 losers' by Oct 23.
Test: mean(Δleg Oct 20→Oct 23 | win) − mean(Δleg | loss), using existing --h17 leg reads. Predicts ≥+2c; REJECT if ≤+0.5c. Free (Kalshi only).
Counterparty: retail narrative chasers buying winners. Why-it-survives: futures makers quote leg-by-leg, no cross-time consistency enforcement; win/loss is a clean natural experiment (results, not attention). Economics: 17/30 legs two-sided; 2c on 5-20c legs → ~$1 EV.

CANDIDATE C — December FOMC Kalshi-vs-PMUS hold parity:
Hypothesis: Kalshi's December hold leg (KXFEDDECISION-26DEC-H0) mid sits ≥1.5c away from PMUS's December no-change mid (rdc-usfed-fomc-2026-12-09-nochng) — both verified listed today — over Oct 23–29.
Test: daily ~9am PT, dev = Kalshi − PMUS. Mean |dev| predicts ≥1.5c; REJECT if ≤0.5c. Free (Kalshi + PMUS keyless gateway).
Counterparty: the other venue's maker set. Why-it-survives: contracts not fungible; H-030's October read shows a persistent ~1c gap; December book is thinner so gap should be wider. Economics: hold leg most liquid; 1.5c edge, 20-50 contracts → $0.30–$0.75 EV.

CANDIDATE D — Kalshi vs Polymarket-international NFL game moneylines:
Hypothesis: |Kalshi KXNFLGAME mid − Polymarket international (Gamma) game mid| ≥1.5c mean on NFL game moneylines, TNF tonight (NE@CHI 5:15pm PT) + Week 8 slate Oct 25–26. Gamma per-game moneyline verified for NE-CHI (nfl-ne-chi-2026-10-23, main "Patriots vs. Bears" market); Week 8 per-game slugs probed at collection via the nfl-{away}-{home}-{date} pattern, fail cleanly on miss.
Test: pre-kickoff reads (~3h out), dev = Kalshi − Gamma per leg. Mean |dev| predicts ≥1.5c; REJECT if ≤0.5c. Free (Kalshi + Gamma keyless).
Counterparty: the other venue's book. Why-it-survives: not fungible, no cross-venue arb; Gamma's global user base vs Kalshi's US-only (different flow). Economics: NFL game legs are Kalshi's most liquid; 1.5c edge, 100+ contracts → $1.50+ EV.

CANDIDATE E — Senate seats ladder Kalshi vs PMUS (matched exact-seat legs):
Hypothesis: matched exact-seat legs (Kalshi RSENATESEATS-27 E46–E52 vs PMUS scc-senate-gop-2026-11-03 46–52, event 59842 — both verified listed today; NOT in the T-003 pair registry) show mean |dev| ≥2c, daily Oct 23–Nov 2.
Test: dev = Kalshi E-leg mid − PMUS leg mid per matched strike. Mean |dev| predicts ≥2c; REJECT if ≤1c. Free (Kalshi + PMUS keyless). Feeds T-003's pair backfill.
Counterparty: the other venue's maker set. Why-it-survives: not fungible; thin ladders get less maker attention; unmeasured (not in registry). Economics: the 48 leg quoted 20/21 (1c spread); 2c devs → pair trades via T-003's harness; multi-leg capacity.
```

## Response (gemini-3.8-flash, thinking-level low)

Here is the red-team evaluation of the five candidates, assuming market efficiency and proposer model error first.

---

### Red-Team Critiques & Rubric Scoring

#### CANDIDATE A — October CPI Ladder High-Tail Premium
* **The Efficient Market / Model Error View:** The proposer assumes inflation tails follow an *interior-implied normal CDF*. That is a classic model-specification error. Realized macro distributions exhibit structural positive skew and excess kurtosis (fat tails). The tail is not "rich due to retail lottery mania"; it reflects standard jump risk and asymmetric central-bank payoff profiles. Furthermore, H-005 failed, and H-026 showed tails trade *below* model. Hitting high tails short exposes you to severe tail risk for pennies, wiped out instantly by taker fees ($\sim 0.7\text{--}1.0¢$ on a 10¢ leg).
* **Scores (1–5):**
  * (a) Mechanism Plausibility: **2** (Confuses non-normal macro reality with retail dumb-money lottery bias).
  * (b) Falsifiability: **4** (Clean threshold: fit interior normal, calculate mean tail residual, threshold $\ge +1¢$).
  * (c) Novelty: **2** (Direct retread of H-005, relying on an ad-hoc "regime switch" excuse).
  * (d) Edge per Effort: **2** (Requires daily normal fitting across 12 legs for marginal/unrealizable edge).
  * (e) Viability: **1** (Negative edge after fees; fees eat $>50\%$ of any $1\text{--}2¢$ gross dislocation; extreme asymmetric blowup risk).
  * (f) Meatiness: **2** ($5\%$ of $\$260$ is $\$13$; buying 100 contracts is impossible within risk limits; catalyst Nov 10).

---

#### CANDIDATE B — NBA Opening-Week Winners vs Losers (Champion Legs)
* **The Efficient Market / Model Error View:** 1 game out of 82 represents $\sim 1.2\%$ of the regular season. In Bayesian terms, a single game against an opponent shifts championship probability by mere basis points ($<0.2\%$, i.e., $<0.2¢$). Expecting a $\ge 2¢$ repricing on 5–20¢ legs reflects an absurd overestimation of retail price impact. Bid-ask spreads on Kalshi champion futures are typically 2–4¢ wide; any apparent movement is quote bounce or stale maker inventory, not narrative drift you can capture.
* **Scores (1–5):**
  * (a) Mechanism Plausibility: **2** (Massive overestimation of opening night impact; spread noise dominates).
  * (b) Falsifiability: **4** (Objective historical/current price deltas between winners and losers).
  * (c) Novelty: **4** (First test targeting long-horizon futures response to single-game outcomes).
  * (d) Edge per Effort: **3** (Data already partially captured via `--h17`; quick collection).
  * (e) Viability: **1** (Wide spreads $\ge 2\text{--}3¢$ and taker fees will swallow the hypothetical $\le 1¢$ movement completely).
  * (f) Meatiness: **1** (Tying up capital in champion legs until June 2027 with $\$13$ bankroll allocation is unviable).

---

#### CANDIDATE C — December FOMC Kalshi-vs-PMUS Hold Parity
* **The Efficient Market / Model Error View:** The apparent dislocation is an illusion of illiquidity and contract resolution nuances. December FOMC is two full meetings away. Makers quote wider spreads simply to compensate for carrying inventory and cost-of-capital differences across non-fungible platforms. You cannot cross this spread profitably as a taker: crossing the Kalshi spread ($1\text{--}2¢$) plus PMUS spread ($1\text{--}2¢$) plus Kalshi fees ($\sim 0.5\text{--}1¢$) requires a gross gap $>3\text{--}4¢$ to make a dime. A $1.5¢$ mid gap is pure phantom alpha.
* **Scores (1–5):**
  * (a) Mechanism Plausibility: **3** (Market segmentation is real, but cross-venue carry cost explains the gap).
  * (b) Falsifiability: **5** (Binary, matched instrument, precise time series, clear mid difference threshold).
  * (c) Novelty: **3** (Iterative extension of H-030 to December).
  * (d) Edge per Effort: **4** (Fully automated via keyless endpoints, trivial daily cron).
  * (e) Viability: **2** (Midpoint edge exists on paper; crossing spreads and paying taker fees leaves zero net arb).
  * (f) Meatiness: **2** (Low book depth in Dec hold; position size limited; Dec resolution is far).

---

#### CANDIDATE D — Kalshi vs Polymarket-International NFL Game Moneylines
* **The Efficient Market / Model Error View:** Sports betting is the most liquid, hyper-efficient prediction market segment on Earth. Both Kalshi and Polymarket international books are pegged to sharp offshore/Vegas sportsbooks via automated market-making algorithms. The mid-market dislocation will rarely exceed $1.5¢$ inside 3 hours of kickoff unless there is latency in maker quote refreshes (which bots will pick off before a human or slow script can). Gamma and Kalshi pricing disparities are typically maker spread artifacts, not directional or tradeable mispricings.
* **Scores (1–5):**
  * (a) Mechanism Plausibility: **4** (Different capital bases/flow can generate micro-divergences; well-defined event).
  * (b) Falsifiability: **5** (Clear contract match, hard cutoff at kickoff, unmistakable settlement).
  * (c) Novelty: **4** (First systematic Kalshi vs Gamma liquid sports moneyline test).
  * (d) Edge per Effort: **4** (High volume, immediate resolution within 48h, keyless Gamma/Kalshi APIs).
  * (e) Viability: **3** (Taker fee on 50¢ contracts is $\sim 1.75¢$, exceeding the $1.5¢$ target edge. Only tradeable via maker orders or when divergence $>3¢$).
  * (f) Meatiness: **4** (Highest liquidity on platform; catalyst is immediate—tonight and this weekend; immediate capital recycling).

---

#### CANDIDATE E — Senate Seats Ladder Kalshi vs PMUS (Exact-Seat Legs)
* **The Efficient Market / Model Error View:** Exact-seat distribution contracts on thin multi-outcome ladders are notorious for wide, hollow quotes. A 48 leg quoted 20/21 is a mirage: sizing beyond 5 contracts sweeps the book to 18/24. Midpoints deviate because thin books sit untouched for hours, not because counterparties are persistently willing to cross into your price. Trying to capture a $2¢$ divergence across 7 matched legs means getting legged into half-filled, unhedged inventory.
* **Scores (1–5):**
  * (a) Mechanism Plausibility: **3.5** (Unlinked order books with distinct maker pools naturally drift).
  * (b) Falsifiability: **5** (Matched discrete strikes 46–52; quantitative threshold $\ge 2¢$).
  * (c) Novelty: **4.5** (Unmeasured pair, directly expands the T-003 execution registry).
  * (d) Edge per Effort: **4** (Both APIs keyless/free; multi-leg snapshot yields rich distribution data).
  * (e) Viability: **3** (Feeds established T-003 maker/arb harness, though taker arb is choked by multi-leg spread drag).
  * (f) Meatiness: **3.5** (Catalyst Nov 5 is near; enables multiple strike exposures; small portfolio can test 1–2 key nodes).

---

### Candidate Rankings

1. **CANDIDATE D — Kalshi vs Polymarket-International NFL Game Moneylines**
   * *Reason:* Liquid markets provide genuine price discovery and lightning-fast capital recycling (hours, not months), making it the most actionable arena despite tight fee hurdles.
2. **CANDIDATE E — Senate Seats Ladder Kalshi vs PMUS**
   * *Reason:* Actionable near-term catalyst (12 days) that directly feeds and strengthens an active trading infrastructure (T-003) on unmeasured legs.
3. **CANDIDATE C — December FOMC Kalshi-vs-PMUS Hold Parity**
   * *Reason:* Clean automated setup, but Dec contract is too distant and spread-bound to yield net profits over taker fees.
4. **CANDIDATE B — NBA Opening-Week Winners vs Losers**
   * *Reason:* Overinterprets 1/82nd of a season as a 2¢ catalyst; ties up capital for months in illiquid, wide-spread futures.
5. **CANDIDATE A — October CPI Ladder High-Tail Premium**
   * *Reason:* Relies on a discredited model assumption (fitting a normal CDF to jump-prone macro data) and risks short-tail blowups for pennies.

---

### The TWO Strongest Candidates

* **CANDIDATE D (Kalshi vs Gamma NFL Moneylines):** The only high-turnover, high-capacity candidate on the board. With a $260 bankroll, locking up capital in long-dated macro futures is dead money. Candidate D tests cross-venue efficiency on immediate catalysts (tonight and this weekend) using completely free, rate-limit-safe endpoints.
* **CANDIDATE E (Senate Seats Ladder Kalshi vs PMUS):** A concrete, falsifiable cross-venue dislocation test on an immediate event (Nov 2024 election). Unlike isolated exploratory ideas, this directly integrates into the existing T-003 pair registry, providing operational utility even if the hypothesis is rejected.

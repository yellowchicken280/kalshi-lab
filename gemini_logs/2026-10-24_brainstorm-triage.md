# Flash triage — 2026-10-24 (gemini-3.8-flash, thinking low)

## Prompt

Red-team these five candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position (Kalshi cap ~$13.29 max loss per position), and a catalyst close enough to trade.
Rank them best-first with one-line reasons and name the TWO strongest.

Context: all five designs are FREE to collect (Kalshi API + keyless Polymarket/PMUS/Gamma gateways). The Odds API paid quota is exhausted (0 remaining), so any design needing paid pulls is dead. Kalshi's book is US-persons-only retail-heavy; Polymarket international (Gamma) is a fair-value reference only — US persons cannot trade there, so a Gamma gap is faded one-sided on Kalshi, not paired. PMUS-US is executable via a paired harness. Existing ledger already covers: NFL divisional underdogs, WS futures adding-up, NBA futures adding-up, Senate tails vs model, Senate control vs seat ladder, House control lag vs PMUS, Fed spreads/level/depth/cross-venue, Dec-leg overreaction to the Oct decision, Senate seats Kalshi vs PMUS (exact legs 46-52), WS post-game-morning Kalshi vs PMUS series gap, weather-ladder warmth bias, BTC kink/vol, CPI tails/spreads (rejected), dead-team legs, pennant momentum, WS game premium vs books (quota-blocked), FOMC minutes lag (went STALE Oct 8 for lack of an intraday read owner). Do not reward re-treads of these.

CANDIDATE A — WS games: Kalshi game moneylines vs Gamma (free rescue of the quota-blocked books test).
Hypothesis: In World Series games G2-G7 (Oct 24-31), the favorite leg's Kalshi YES mid sits >=1.5c above Gamma's moneyline mid on average.
Mechanism: championship attention concentrates recreational money on the favorite in Kalshi's retail-heavy game book; Gamma's global crypto-native book prices off the same pitching matchups without the US-narrative flow.
Test: pre-first-pitch reads (~3h out) each WS game day; dev = Kalshi favorite-leg mid minus Gamma main-market mid (Gamma slug pattern mlb-{away}-{home}-{date}; G2 slug mlb-tb-mil-2026-10-24 verified resolving today). Sample: G2-G7 as played (up to 6 games). Predicts WS mean dev >= +1.5c. REJECT if <= 0. Comparator: the single ALCS control read (+1.58c on TB, Oct 17) — if WS ≈ ALCS, it is a postseason effect, not championship-specific. Pairing filters per the ledger's Gamma lesson: upcoming matches only, main match-winner market only, outcomePrices repr-strings parsed.
Counterparty: Kalshi retail favorite-backers. Why-it-survives: venues are not fungible and Gamma is not accessible to Kalshi's flow; the gap is a reference dislocation, not an arb. Economics: favorite ~55c -> ~24 contracts at the $13.29 cap -> ~$0.36/trade at 1.5c; ~$2.20 across a 6-game panel if it holds. Free collection.

CANDIDATE B — NBA champion: Kalshi vs Gamma.
Hypothesis: matched NBA champion legs show mean |Kalshi mid minus Gamma mid| >= 2c daily Oct 25-Nov 2.
Mechanism: venue segmentation, global vs US maker sets, non-fungible contracts; Kalshi's own champion sum already deviates 5.5c from 100 (Oct 24 read), so cross-venue legs are unmeasured.
Test: daily ~9am PT Oct 25-Nov 2; Gamma event nba-2027-champion (36 open markets, verified Oct 21) vs Kalshi KXNBA-27 legs, team-name matched; metric mean |dev| over ~30 legs x 9 days. Predicts >= 2c. REJECT if <= 1c. Free collection.
Counterparty: the other venue's maker set; trade is a one-sided Kalshi fade (Gamma not executable for US persons). Why-it-survives: non-fungible; Gamma champion book depth varies by leg; nobody wires Kalshi-vs-Gamma champion legs together. Economics: top-8 legs liquid at 1c spreads; a 2c dev on a 20c leg -> ~66 contracts at cap -> ~$1.32/trade; panel across 9 days of repricing.

CANDIDATE C — House seats: Kalshi buckets vs PMUS thresholds.
Hypothesis: Kalshi bucket-implied P(R seats >= X) deviates >= 2c (mean) from PMUS gte-X mids daily Oct 25-Nov 2.
Mechanism: venue segmentation on the House seats ladder, unmeasured (the pair registry has no House seats pair; the Senate seats pair covers Senate only). Kalshi lists R-seat buckets (KXRHOUSESEATS-27: Below 193, 193-197, 198-202, ...); PMUS lists thresholds (scc-hrep-rep-2026-11-03-gte{180,185,...}, event 59841) — the bucket/threshold format mismatch deters anyone from wiring the comparison.
Test: daily ~9am PT Oct 25-Nov 2; Kalshi-implied P(R>=X) = sum of buckets entirely >= X plus a uniform-within-bucket split for the straddling bucket (assumption stated upfront; if the assumption drives the result, the test is INCONCLUSIVE, not confirmed). Metric mean |dev| over 6 thresholds x 9 days. Predicts >= 2c. REJECT if <= 1c. Free collection. Settlement caveat (standing rule): Kalshi settles 2027-02-01, PMUS ends 2027-01-15 — a persistent dev may be rules spread, not segmentation; check equivalence before any paired execution.
Counterparty: the other venue's maker set; paired execution via the existing paired harness IF equivalence clears, else a Kalshi-side fade. Why-it-survives: unmeasured pair + format mismatch. Economics: PMUS threshold legs liquid (Senate 48 leg quoted 20/21); 2c dev -> ~$0.50/trade at cap, daily panel through Nov 3.

CANDIDATE D — WS series legs: Kalshi overreacts to each game vs PMUS (move size, not morning level).
Hypothesis: after each WS game, Kalshi's series legs move MORE than PMUS's: mean(|delta Kalshi| minus |delta PMUS|) >= +1.5c per game.
Mechanism: Kalshi's thinner futures book reprices on retail game-outcome flow; PMUS's flagship book (maker rebate, deeper) absorbs it. Different cut from the ledger's post-game-morning LEVEL gap test (which compares morning levels, not move sizes).
Test: for each played game G2-G7: delta = post-game-morning mid minus pre-game-morning mid per venue per team. Today's reads (Kalshi MIL 72.5/TB 27.5, PMUS MIL 72.5/TB 27.5, after G1 MIL 3-2) are the clean pre-G2 baseline for both venues. Metric mean(|delta Kalshi| minus |delta PMUS|) over games x teams. Predicts >= +1.5c. REJECT if <= 0. Free: piggybacks the existing post-game-morning reads and daily futures reads, zero new collection.
Counterparty: Kalshi retail series-leg flow. Why-it-survives: series legs are quoted leg-by-leg for retail flow on Kalshi; PMUS's rebate-backed book is structurally deeper overnight. Economics: series legs liquid at 1c spreads; 1.5c excess move faded on Kalshi -> ~$0.35/trade at cap on a 70c leg; 6-game panel.

CANDIDATE E — FOMC minutes revival: Kalshi Dec legs lag the Nov 18 minutes (H-009 revival with a named read owner).
Hypothesis: Kalshi's December FOMC decision legs take hours to fully reprice the Oct-meeting minutes (Nov 18, 2pm ET), while CME FedWatch moves within the day: |dev| >= 3c at +1h, converging to < 1.5c by next morning. Dev = Kalshi Dec-hike mid minus FedWatch Dec hike probability.
Mechanism: retail digests long, ambiguous minutes text slowly and overweights soundbites; the professional rates market prices the full text faster. This revival differs from the STALE Oct 7 attempt in two ways: (1) the FedWatch side is now programmatic (S-003 package, daily series live), not hand-looked-up; (2) the read owner is NAMED upfront — the 2h thesis watch's Nov 18 cycles (approx +1h at the 12:12 PT cycle, approx +3h at the 14:12 PT cycle) plus the Nov 19 08:12 PT cycle for next morning. The +15m read is dropped (no watch cycle) and the design says so upfront.
Test: anchor Nov 18 2pm ET minutes (3.5 weeks out). Single-shot event: a flat read (|dev| < 1.5c at every timestamp) REJECTs the revival and retires the minutes-lag family — note the first strike: the Oct 7 window also showed no lag at t0/nextday (-1.2c/-2.5c). Free collection (Kalshi + S-003; S-024 Fed communications feed for tone context).
Counterparty: Kalshi retail minutes-flow. Why-it-survives: minutes text is genuinely hard to price in real time; soundbite-driven retail flow is a repeatable microstructure, not "nobody noticed." Economics: Dec legs liquid (Dec-H0 22/23, 1c spread); a 3c lag -> ~$0.50-1.00 per trade at cap; one-shot, so the panel value is establishing (or killing) a repeatable minutes-day playbook for future meetings.

## Response

Here is the red-team analysis assuming full market efficiency and operator-model error.

---

### Candidate A: World Series Moneylines (Kalshi vs. Gamma)
* **The "Nothing Here" Argument:** The proposition fundamentally confuses fee drag, maker spread capture, and liquidity premium with directional retail bias. Gamma’s book maker sets wide bid-asks on individual MLB game matches (frequently 2–4c wide on illiquid international crypto rails). Taking Kalshi's mid vs. Gamma's mid will pick up mechanical artifacts of Gamma's stale limit orders or rounding errors rather than genuine retail bias on Kalshi. Furthermore, one-sided fading on Kalshi without Gamma execution leaves naked directional MLB risk, where a 1.5c edge is entirely wiped out by the bid-ask spread and Kalshi's taker fees.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **3/5** (Retail favorite bias is real in sportsbooks, but institutional arb bots keep Kalshi moneylines pegged tightly to Pinnacle/Betfair lines, not Gamma).
  * (b) Falsifiability: **4/5** (Pre-game read cleanly rules this out if dev $\le 0$).
  * (c) Novelty: **3/5** (Derivative of the quota-blocked book-comparison test; replaces the source with a less liquid reference).
  * (d) Edge / Collection Effort: **3/5** (Effort is low, but edge is easily an artifact of Gamma illiquidity).
  * (e) Viability: **2/5** (Cannot cross-arb; naked Kalshi fading on a 1.5c edge gets consumed by slippage and execution fees).
  * (f) Meatiness: **2/5** (~$0.36 expected payout per trade across at most 6 games = ~$2 total capacity; trivial dollars).

---

### Candidate B: NBA Champion (Kalshi vs. Gamma)
* **The "Nothing Here" Argument:** NBA Champion is an 8-month, 30-team outright market with enormous capital lockup. Kalshi's 5.5c over-round sum deviation is an endogenous consequence of Kalshi's capital constraints and margin rules, not a tradeable cross-venue mispricing. Gamma's long-tail NBA legs routinely sit with zero bids or stale makers who haven't updated since pre-season. The observed 2c deviation is not an edge; it is the cost of tying up capital until June 2027, cross-venue capital-cost divergence, and stale order books.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **2/5** (Variance is driven by stale crypto limits and opportunity cost of capital across divergent regulatory regimes, not uninformed flow).
  * (b) Falsifiability: **4/5** (Clear rejection threshold of mean $|dev| \le 1c$).
  * (c) Novelty: **4/5** (Unmeasured cross-venue NBA outright pair).
  * (d) Edge / Collection Effort: **2/5** (Requires tracking 30+ legs daily for 9 days to produce an unexecutable paper edge).
  * (e) Viability: **1/5** (Zero capital efficiency. Fading an outright winner leg locks max loss for 8 months to capture 2c. Unexecutable).
  * (f) Meatiness: **1/5** (Extreme duration risk; capital is frozen indefinitely for pennies).

---

### Candidate C: House Seats (Kalshi Buckets vs. PMUS Thresholds)
* **The "Nothing Here" Argument:** The proposed edge is almost certainly an interpolation error invented by the model's "uniform-within-bucket split" assumption. Real electoral distributions are non-linear, discrete, and clustered around structural district tipping points. If Kalshi’s 5-seat bucket is priced at historical district correlations and the proposer smears it uniformly across a threshold, the 2c "dislocation" is purely mathematical model error. Additionally, the settlement mismatch (Kalshi Feb 2027 vs. PMUS mid-Jan 2027) introduces unpriced legal/recount tail risk.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **3/5** (Format mismatch genuinely deters retail, but cross-venue political arbs run parametric copulas, not uniform bucket splits).
  * (b) Falsifiability: **3/5** (Self-admitted vulnerability: if uniform assumption accounts for the variance, the test defaults to INCONCLUSIVE).
  * (c) Novelty: **4/5** (Unregistered pair; exploits structural listing asymmetry).
  * (d) Edge / Collection Effort: **3/5** (Math transform required; free automated pull).
  * (e) Viability: **4/5** (Executable on paired harness if real, since PMUS is accessible to US persons).
  * (f) Meatiness: **4/5** (Near-term catalyst: Nov 3 election date creates rapid resolution and decent liquidity).

---

### Candidate D: WS Series Legs Overreaction (Kalshi vs. PMUS)
* **The "Nothing Here" Argument:** This assumes Kalshi retail overreacts *relative to PMUS*, but ignores liquidity microstructures: PMUS has a maker rebate program, meaning its spreads compress and its mid-market price reflects passive limit orders placed by market makers that lag news, whereas Kalshi's tick might move immediately via market orders. The measured $|delta Kalshi| - |delta PMUS|$ is simply PMUS's maker book taking 30 minutes longer to step up, or the difference between bid/ask bounce across discrete ticks. If measured as morning-to-morning snaps, both books have already cleared; any residual 1.5c gap is within standard wide-spread tick bounce on illiquid series futures.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **4/5** (Retail game-to-game recency bias on Kalshi vs rebate-backed institutional liquidity on PMUS is well-documented).
  * (b) Falsifiability: **5/5** (Clean delta metric; immediate failure if Kalshi does not consistently over-move relative to PMUS).
  * (c) Novelty: **4/5** (Shifts metric from static morning absolute level spread to dynamic per-game elasticity/reaction spread).
  * (d) Edge / Collection Effort: **5/5** (Zero new API footprint; uses existing daily morning collection scripts).
  * (e) Viability: **4/5** (Both sides are US-executable; paired harness handles real execution without directional exposure).
  * (f) Meatiness: **3/5** (Immediate catalyst: runs tonight through next week; max payoff ~$2.00 over the series at cap).

---

### Candidate E: FOMC Minutes Revival (Kalshi vs. FedWatch)
* **The "Nothing Here" Argument:** The hypothesis has already struck out once (Oct 7 showed no lag: $-1.2c$ and $-2.5c$). The market does not "digest soundbites slowly" for 3 hours; institutional algo feeds ingest FOMC minutes text via NLP within milliseconds, and Kalshi market makers use CME Fed Funds futures directly to refresh quotes within seconds. Any observed deviation between Kalshi and FedWatch is the difference between CME's cash-settled futures math and Kalshi’s discrete, binary contract structure (convexity and meeting-date timing nuances), not maker latency.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **1/5** (Rates market makers do not take 3 hours to read FOMC minutes; they peg to CME front-month futures immediately).
  * (b) Falsifiability: **5/5** (Rigid single-shot criterion; fails cleanly if $|dev| < 1.5c$).
  * (c) Novelty: **2/5** (Re-tread of H-009, which already failed on its primary execution window).
  * (d) Edge / Collection Effort: **3/5** (Automated S-003 FedWatch pull, but waiting 3.5 weeks for an event with prior negative signal).
  * (e) Viability: **2/5** (Even if Kalshi lags, maker spreads widen instantaneously at 2:00 PM ET; taker orders cross wide spreads, destroying any 3c theoretical alpha).
  * (f) Meatiness: **3/5** (Liquid Dec contract, but 3.5-week dead time for a single-shot execution).

---

### Ranked Order & Summary

1. **Candidate D (WS Series Move Overreaction)** — *Best-in-class risk-adjusted execution: zero new collection cost, testable immediately, and leverages paired US-executable venues instead of naked international fades.*
2. **Candidate C (House Seats Kalshi vs. PMUS)** — *Exploits a legitimate structural bucket mismatch with high paired-execution feasibility before the Nov 3 catalyst.*
3. **Candidate A (WS Moneylines vs. Gamma)** — *Low collection effort, but suffers from naked Kalshi retail risk and unexecutable Gamma reference liquidity.*
4. **Candidate E (FOMC Minutes Revival)** — *Weak underlying microstructure assumption (institutional algos do not lag for 3 hours) and already burned once on Oct 7.*
5. **Candidate B (NBA Champion Outrights)** — *Dead money: captures theoretical pennies while locking capital for 8 months across stale markets.*

### The TWO Strongest Candidates:
* **Candidate D (WS Series Overreaction)**
* **Candidate C (House Seats Ladder Mismatch)**

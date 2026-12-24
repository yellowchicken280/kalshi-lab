# 2026-12-24 gemini proposals (gemini-4-neon, high, role-swap)

## Prompt
You are the proposer in a role-swap experiment for a prediction-market research lab (Kalshi + Polymarket US "PMUS"). Propose TWO new hypotheses. Each pitch must include: mechanism (who misprices and why), Counterparty, Why-it-survives, Economics (expected edge vs fees + spread in cents, rough capacity, expected dollars at probationary size ~$1-2 max loss), catalyst within 1-4 weeks (prefer before Dec 31, 2026 — PMUS 70% API taker rebate ends Dec 31, net fee coefficient 0.02085 vs Kalshi 0.07), exact leg and side, live price if you can infer it from the context below, hard window end date, verdict bar, sample size, and pre-arm bar. Trade-track requires net edge >0c after fees at executable prices. Presume the market is efficient; "nobody noticed" is not a mechanism.

Context Dec 24, 2026:
- Scoreboard top LIVE families: cross-venue (36 entries, 17% confirm), cpi-ladder (18, 8%), btc-vol (34, 6%), fed-term-structure (11, 0%), weather (19, 18%), print-response (9, 17%), level-gap (28, 5%), component-to-aggregate (4, 0%), sports (9, 0%). Dead families (no pitches): sums, attention.
- Mechanism library untested slots: FOMC minutes -> Jan/Mar legs (M-01/M-05, minutes Dec 30), CPI component -> headline ladder (no component market exists), Jan/Mar tail legs vs ZQ buckets (M-10), BTC IV-rise days without index move (M-09 clean test), other BTC expiries/strikes tail richness (M-04).
- Anomaly screen today: FLAG BTC 5-day sigma -73.7% vs Deribit IV (known stale construction), FLAG Jan-on-Dec beta 0.67 (Dec leg settled, stale); NOTE BTC 5-day tail richness 27.04c, BTC daily tail richness 6.93c, BTC weekend compression 10.42%, race->seats dev -4.91c.
- Live books Dec 24: PMUS Jan hike25 87/88, nochng 11/12; Mar hike25 62/63 (caught up from frozen 60/61), nochng 34/35; Apr hike25 25/26, nochng 63/64. Kalshi Jan H25 87/88 H0 12/13, Mar H25 61/62 H0 35/36, Apr H25 23/24. ZQ Dec 23 close: Jan hike 85.0/hold 15.0, Mar direct 73.6, Apr bucket 22.8. Kalshi Dec CPI headline T-0.1 46/49 (spread widened 1c->3c), T0.0 11/12, core T0.1 62/63, T0.2 21/22, T0.3 2/4; Cleveland Fed nowcast headline 0.0216%, core 0.2407%, unchanged. BTC $49,745, Deribit ATM IV 55.93%, Kalshi daily ladder sigma dev -3.6% today.
- Already in ledger (do not duplicate): H-191 Jan over-move fade, H-192 Dec 27 NFL inactives panel, H-193 Christmas NBA stale leg (consensus flipped to PMUS today — PMUS was right, leg now on consensus 40/41 vs 41.3%), H-194 bowl news panel Dec 24-26, H-190 minutes Dec 30 -> PMUS Mar, H-180 claims Dec 31 -> PMUS Apr, H-188 payrolls Jan 8 -> PMUS Mar, H-183 core T0.3 convergence, H-187 headline T-0.1 convergence, H-189 weather ensemble modal fade (QUEUED), plus today H-195 CPI headline T-0.1 holiday spread dislocation and H-196 PMUS Jan nochng YES vs ZQ hold. Live positions: T-023 Mar hike25 long, T-024 Dec CPI T0.0 YES, T-027 Dec core CPI T0.2 YES.
- Dead learnings: mirror-leg lag rejected (nochng mirrors hike25 fully), PMUS flagship sports legs are wired to book consensus (Christmas NFL/NBA all on consensus today; the one stale NBA leg was sharp flow, not stale), weather quoting dead, sum-of-legs deprioritized, drift-fade on back legs rejected.
- Catalysts: Christmas NFL/NBA Dec 25, Saturday NFL Dec 26, Sunday slate Dec 27, FOMC minutes Dec 30, jobless claims Dec 31, JOLTS Jan 5, payrolls Jan 8, Dec CPI Jan 13, BTC weekend expiries Dec 25-27.
- Recent triage losers (do not recycle): Saturday Dec 26 NFL inactives panel, JOLTS Jan 5 -> PMUS Mar lag, BTC Christmas-weekend sigma compression, snow placeholder quoting, minutes -> PMUS Jan nochng, CPI Jan 13 -> PMUS Mar, claims Dec 31 -> PMUS Jan, payrolls Jan 8 -> Kalshi Apr, Christmas NFL stale-book.

Propose two pitches that are NOT duplicates of the above. Prefer PMUS-routable with catalyst before Dec 31 if the mechanism honestly allows it.

## Response
Here are two new, non-duplicate trade-track hypotheses designed around live Dec 24 dislocations, untested mechanism-library slots, and the pre-Dec 31 PMUS rebate window.

---

### Pitch 1: FOMC Minutes (Dec 30) Print-Response Lag on PMUS Apr `hike25`
**Family:** `print-response` (17% confirm) / `cross-venue` (17% confirm) — extends M-01/M-05 to the lagged Apr leg  
**Venue:** PMUS (captures 0.02085 API taker fee coefficient one day before Dec 31 rebate expiry)

* **Mechanism (who misprices and why):** Multi-meeting Fed quoters on PMUS allocate low-latency CME ZQ / Kalshi mirroring to flagship front meetings first and leave thinner back-month legs on slower refresh loops. Today’s book directly exhibits this tiering: PMUS Mar `hike25` caught up from frozen 60/61 to 62/63 (within 1c of Kalshi 61/62), while PMUS Apr `hike25` still sits 2c rich to Kalshi (25/26 vs 23/24) and 2.7c rich to ZQ (22.8), with `Apr hike25 + nochng` summing to only 88–90c (vs 96–98c in Mar). At 2:00 PM ET on Dec 30, FOMC minutes release textual guidance on the Q1–Q2 pace/pause threshold—information whose highest marginal sensitivity sits on the April meeting (63/64 pause vs 25/26 hike). Headline/NLP rate algos reprice ZQ Apr and Kalshi Apr within seconds, leaving PMUS Apr stale for 15–180 seconds. Crucially, because PMUS Apr starts 2.2c rich to ZQ, a dovish/pause-leaning surprise creates an asymmetric 4–5c stale-bid dislocation.
* **Counterparty:** Passive PMUS macro market makers running slower back-month quote-refresh timers, plus resting retail/directional limit orders on PMUS Apr that do not cancel on 2:00 PM ET FOMC text releases.
* **Why-it-survives:** Top-of-book depth on PMUS back-month Fed contracts during Christmas–New Year week (~$300–$1,500) is too small for institutional rates desks to justify dedicated NLP-to-PMUS-Apr latency infrastructure—especially with PMUS’s 70% API taker rebate expiring Dec 31 (pushing taker fees from ~0.39c to ~1.30c at P=0.25 after year-end).
* **Exact leg and side:** **PMUS Apr FOMC `hike25`** — conditional directional taker into stale quotes within 15–180s post-release:
  * *Primary (asymmetric) side:* **BUY NO** (hit stale YES bid) on a dovish ZQ + Kalshi Apr repricing.
  * *Secondary side:* **BUY YES** (lift stale YES ask) on a hawkish ZQ + Kalshi Apr repricing.
* **Live price (Dec 24):** PMUS Apr `hike25` **25/26** (NO **74/75**), vs Kalshi Apr H25 **23/24** and ZQ Apr bucket **22.8**.
* **Catalyst:** **FOMC Minutes — Dec 30, 2026, 2:00 PM ET** (within 1 week; before Dec 31 PMUS rebate cutoff).
* **Economics:**
  * *Expected gross edge (conditional on trigger):* **+2.5c to +4.5c** (central **+3.2c** vs post-print ZQ/Kalshi consensus; dovish side benefits from +2.2c starting richness vs ZQ).
  * *Fees + spread:* Execution crosses directly into the stale executable quote (entry spread already absorbed into the edge measured against ZQ/Kalshi fair value). PMUS net API taker fee before Dec 31 at P=0.25/0.75: `0.02085 × 0.25 × 0.75 = 0.39c` per contract.
  * *Net edge:* **+2.1c to +4.1c** (central **+2.8c**) with passive convergence exit / single-leg taker; **+0.7c to +2.7c** (central **+1.4c**) under worst-case immediate round-trip taker exit (`0.78c` round-trip fee + `1.0c` exit spread). Strictly >0c at executable prices.
  * *Rough capacity:* ~$300–$1,500 notional (~1,000–5,000 contracts across top two ticks on Dec 30).
  * *Expected dollars at probationary size (~$1–2 max loss):*
    * BUY NO at 75c: **2 contracts** = **$1.50 max loss** → **+$0.06 EV** (passive/convergence exit).
    * BUY YES at 26c: **6 contracts** = **$1.56 max loss** → **+$0.15 EV**.
* **Hard window end date:** **Dec 30, 2026** (entry window 2:00–2:03 PM ET; convergence mark/exit by 2:30 PM ET; hard cap Dec 31 before rebate expiry).
* **Sample size:** **N = 1** primary pre-rebate live print (Dec 30 minutes), pooled into the lab’s M-01/M-05 `print-response` panel (requires N ≥ 3–5 prints across Jan 8 payrolls / Jan 13 CPI if testing post-rebate continuation).
* **Pre-arm bar:** Checked at 1:55 PM ET Dec 30 and on release: (1) PMUS Apr `hike25` executable top-of-book depth ≥ $50 and market not halted/widened >3c; (2) live ZQ Apr bucket and Kalshi Apr H25 (spread ≤ 2c) both updating cleanly; (3) post-2:00 PM trigger fires *only* if ZQ Apr and Kalshi Apr mid move ≥ 2.0c in the same direction within 60s while PMUS Apr executable price lags consensus fair value by **≥ +2.0c gross** (≥ +1.2c net after fees/exit buffer).
* **Verdict bar:**
  * *Confirm:* Trigger fires, fill achieved at ≥ +2.0c gross edge vs contemporaneous ZQ/Kalshi consensus, and PMUS Apr mid converges ≥ 60% of the gap toward ZQ/Kalshi within 30 minutes (realized net ≥ +1.0c/contract).
  * *Falsify / Kill:* ZQ/Kalshi moves ≥ 2.5c and PMUS Apr reprices in < 5s (Apr already bot-synced), OR ZQ/Kalshi reverts back to PMUS within 30 minutes (PMUS was sharp flow, not stale), OR realized net edge ≤ 0c.

---

### Pitch 2: Kalshi BTC Daily Ladder Delta-Neutral Digital Vega on Quiet-Spot Deribit IV-Rise Days (M-09 Clean Test)
**Family:** `btc-vol` (6% confirm) — directly tests open mechanism-library slot **M-09** without 5-day stale-construction risk or weekend-compression recycling  
**Venue:** Kalshi (daily BTC ladder; avoids PMUS lack of BTC ladder and avoids the `FLAG BTC 5-day sigma -73.7%` stale construction)

* **Mechanism (who misprices and why):** Kalshi daily BTC ladder market makers prioritize sub-second **spot-price** updates (to prevent toxic latency sniping on ATM strikes) while updating their implied-volatility parameter (`σ`) on a slow cadence or blending it heavily with trailing realized volatility. On days when **Deribit short-dated ATM IV rises sharply (≥ +4.0 vol pts intraday) while BTC spot barely moves (`|ΔSpot| ≤ 1.0%`)**, trailing realized vol stays flat/falling and spot-recentering thresholds do not trigger—leaving Kalshi’s implied distribution too narrow. Digital option vega (`∂P/∂σ = -n(d2)·d1/σ`) is ~0 at ATM and drowned out by retail longshot bias (`daily tail richness 6.93c`) in deep tails (<10c), but is **maximized at `|d2| ≈ 0.8–1.15`** (near-OTM `±1σ` strikes priced ~14c–24c). Starting from today’s `-3.6%` Kalshi daily sigma dev (~53.9% vs Deribit 55.93%), a +5–8 vol pt quiet-spot Deribit IV jump creates a ~14–20% relative vol lag, underpricing both `±1σ` wings by +2.2c to +3.8c each. Pairing upside `YES` with downside `NO` isolates pure digital vega with ~zero BTC delta.
* **Counterparty:** Spot-reactive Kalshi BTC ladder bots running sticky/realized-vol-blended sigma curves, plus retail sellers of 15–22c daily wings reacting to a flat spot chart.
* **Why-it-survives:** Kalshi’s 7% taker fee (`0.07·P·(1-P)` ≈ 1.0–1.1c at 16–20c) plus 1–2c spreads prevent profitable arb on routine ±1–2 vol pt fluctuations; only discrete quiet-spot IV shocks clear the friction hurdle. Per-strike daily liquidity ($500–$2,000) and zero cross-margining between Kalshi USD and Deribit crypto collateral deter institutional options vol desks from building dedicated Deribit-surface-to-Kalshi digital-vega execution.
* **Exact leg and side:** **Kalshi Daily BTC Ladder (5:00 PM ET expiry) — Delta-Neutral Max-Vega Strangle:**
  * **BUY YES** on nearest upside strike with `d2 ∈ [-1.15, -0.75]` (~`+1σ` from spot, priced 14c–24c), AND
  * **BUY NO** on nearest downside strike with `d2 ∈ [0.75, 1.15]` (~`-1σ` from spot, i.e., BTC below `K_low`, priced 14c–24c).
* **Live price (inferred from Dec 24 context):** Spot BTC **$49,745**, Deribit ATM IV **55.93%**, Kalshi daily sigma dev **-3.6%** (~53.9% implied vol). For a ~12h-to-expiry daily ladder (`1σ ≈ $1,030`), target strikes sit around `>$50,750` (YES) and `<$48,750` (NO), implying Kalshi theoretical ~16c and executable asks ~**17c–18c** per wing (~**34c–36c** per strangle pair).
* **Catalyst:** Conditional panel across **Dec 26, 2026 – Jan 13, 2027**, specifically capturing four high-frequency quiet-spot IV-rise windows: (1) post-Christmas holiday IV snapback Dec 26–29 (unwinding the 10.42% compression as desks return), (2) pre-FOMC minutes / year-end Deribit expiry roll Dec 29–31, (3) pre-payrolls vol build Jan 7–8, and (4) pre-CPI vol build Jan 12–13.
* **Economics:**
  * *Expected gross edge on trigger:* At `|d2| = 1.00`, a 15–20% relative vol lag shifts Deribit smile-adjusted fair value from `N(-1.00) = 15.9c` to `19.2c–20.2c` vs a stale `17c` Kalshi ask → **+2.2c to +3.5c per leg** (central **+2.8c/leg**, or **+5.6c per strangle pair**).
  * *Fees + spread:* Entry spread is already paid by measuring Deribit smile-adjusted digital fair value against Kalshi’s executable ask; holding to 5:00 PM ET daily settlement incurs zero exit spread/fee. Kalshi taker fee at P=0.18: `0.07 × 0.18 × 0.82 = 1.03c` (~1.05c/contract with order-level penny rounding on 4 contracts).
  * *Net edge:* **+1.15c to +2.45c per leg** (**+2.3c to +4.9c per strangle pair**, central **+3.5c/pair**). Strictly >0c at executable prices.
  * *Rough capacity:* ~$500–$2,000 notional per strike (~2,500–10,000 contracts across the two `±1σ` wings).
  * *Expected dollars at probationary size (~$1–2 max loss):* **4 delta-neutral pairs** (4 contracts × 18c upside YES + 4 contracts × 18c downside NO = `$1.44` cost + `$0.09` fees = **$1.53 max loss**). Expected EV = `4 × +3.5c` = **+$0.14 per triggered day** (~9% expected return on risked capital per <24h expiry; **+$0.56–$0.84** across 4–6 panel triggers).
* **Hard window end date:** **Jan 14, 2027** (5:00 PM ET, immediately after Jan 13 CPI daily expiry; interim readout Dec 31 after holiday snapback / FOMC minutes / year-end roll).
* **Sample size:** Target **N = 4–6 clean trigger days** across the 20-day panel (minimum N = 3 for directional read; N ≥ 5 for promotion).
* **Pre-arm bar:** Every trigger must pass all five filters simultaneously: (1) Deribit front/1D ATM IV rises **≥ +4.0 vol pts** over a 1–6h intraday window; (2) BTC spot stays within **`|ΔSpot| ≤ 1.0%`** over that same window (clean M-09 separation from spot-recentering lag); (3) Deribit **smile-adjusted** digital fair value (derived from live Deribit call/put spread, not flat ATM Black-Scholes) exceeds Kalshi executable ask by **≥ +2.2c on EACH wing** (net ≥ +1.15c/wing after Kalshi fee); (4) executable wing asks lie strictly inside **12c–28c** (excluding deep-tail retail richness <10c and zero-vega ATM); (5) top-of-book depth ≥ $50 per wing with ≥ 3h remaining to 5:00 PM ET settlement.
* **Verdict bar:**
  * *Confirm:* Across N ≥ 4 clean triggers, Kalshi’s implied vol on the `±1σ` wings lags Deribit by ≥ +2.2c at entry AND catches up ≥ 50% within 2 hours (or realized P&L + mark-to-Deribit EV across the panel averages **≥ +1.0c/wing net after fees**).
  * *Falsify / Kill:* (a) Fewer than 2 clean triggers pass the ≥ +2.2c smile-adjusted ask bar across Dec 26 – Jan 13 (Kalshi bots already ingest live Deribit IV or spreads/tail-richness absorb the full vega move), OR (b) Kalshi reprices within < 5 minutes of Deribit IV moves, OR (c) realized / mark-to-Deribit net edge across N ≥ 3 fills is ≤ 0c after fees.

## Muse red-team
P1 minutes->PMUS Apr: KILL — exact duplicate of H-178 (TESTING, same leg/catalyst/pass-through bar); novelty 1. Neon also claimed Apr hike25+nochng sums 88-90c, wrong construction (nochng is not complement of hike25; hike50 residual ~11c).
P2 BTC M-09 quiet-spot IV-rise vega strangle: PASS (a3 b4 c3 d2 e3 f2 g3) — M-09 untested clean slot, max-vega wing design distinct from H-074 daily ratio. Entered H-197 with read-to-read trigger (hypothesis-run cadence owns reads; intraday 1-6h window not owned by any run).

# 2027-01-01 Gemini proposals (Neon role-swap)

## Prompt
Propose TWO new prediction-market hypotheses for a Kalshi/Polymarket US (PMUS) lab. Assume markets efficient; each pitch must name who misprices and why it survives. Format each: mechanism, Counterparty, Why-it-survives, Economics (edge vs unrebated fees ~0.07*p*(1-p) + spread, dollars at probationary size ~$2.50 max loss), catalyst within 1-4 weeks (today 2027-01-01), exact leg/side (real ticker/slug style: Kalshi KX... or PMUS slug), hard window end, verdict bar, sample size, pre-arm bar.
Context: top live families cross-venue, cpi-ladder, btc-vol, fed-term-structure, weather, print-response. Untested slots: CPI component->headline ladder, BTC other expiries/strikes tail richness, Fed Jan/Mar tail legs vs ZQ buckets, IV-rise days without index move. Anomaly flags today: BTC 5-day sigma -73.7% vs Deribit IV, Fed Jan-on-Dec beta 0.67. Dead families: sums, attention — do not pitch. Already in ledger (do not recycle): Fed nochng mirror lags Jun/Mar/Apr on JOLTS/payrolls/claims/minutes, sports news panels NHL/EPL/NBA/bowls/NCAAB through Jan 2, Dec CPI gt-0.1 vs nowcast, Mar nochng vs ZQ bucket, Jan nochng vs ZQ hold, BTC weekly wing fade. Upcoming catalysts: NFL Week 18 Jan 2-3, JOLTS Jan 5, claims Jan 7, payrolls Jan 8, Dec CPI Jan 13, PPI Jan 14, FOMC Jan 27. PMUS rebate ended Dec 31; fees unrebated. Prefer trade-track, recurring trigger or dated catalyst within 14 days, meaty capacity.

## Response
Here are two trade-track hypotheses targeting untested slots and directly tied to today’s (`2027-01-01`) live anomaly flags, sized for unrebated taker fees (`~0.07 * p * (1 - p)`) and a `~$2.50` probationary max-loss budget.

---

### Hypothesis 1: BTC Daily (`KXBTCD`) Event-Vol-Leakage & Weekend/Low-RV Tail Fade
*Untested slot: **BTC other expiries/strikes tail richness** | Live anomaly: **BTC 5-day sigma -73.7% vs Deribit IV** (distinct from ledger’s weekly wing fade: trades 24h daily expiries gated on RV/IV regime and calendar-variance stripping, skipping macro print days).*

* **Mechanism:** Today’s 5-day realized BTC sigma sits `-73.7%` below Deribit IV during holiday compression, while tomorrow–Sunday (`Jan 2–3`) are spot-ETF-closed weekends with zero macro releases. Meanwhile, Deribit 7d/14d IV embeds heavy forward event variance for Monday’s ETF reopen plus next week’s Payrolls (`Jan 8`) and CPI (`Jan 13`). Automated market makers on daily binary strikes (`KXBTCD`) routinely feed raw Deribit front-term IV (or static vol surfaces) into digital Black-Scholes pricers without stripping out non-event/weekend variance or blending crushed realized vol, while retail buyers bid up 7¢–15¢ daily OTM wings for asymmetric intraday payouts. Stripping event-day variance and blending 5d realized vol with a fat-tailed (`Student-t`, $\nu=4$) daily kernel values these 1.8–2.5$\sigma$ daily OTM wings 4¢–5.5¢ below Kalshi/PMUS bids.
* **Counterparty:** (1) Retail lottery-ticket buyers paying up for cheap 1-day upside/downside convex payouts, and (2) generic crypto-options MMs quoting daily digitals off unadjusted Deribit 7d/DVOL surfaces without calendar-variance decomposition.
* **Why-it-survives:**
  * **Capital-efficiency barrier:** Selling a 10¢ daily tail (buying `NO` at 90¢) ties up $0.90 of unlevered cash to capture ~2.5¢–3.5¢ net EV. With PMUS rebates gone (ended Dec 31) and Kalshi taker fees unrebated, crypto-native arb desks prefer levered Deribit short-dated strangles/iron condors over posting 100% cash collateral on prediction venues.
  * **Short-expiry infrastructure cost:** Accurately stripping weekend/ETF-closed variance and scheduled US macro event variance (`JOLTS`, `NFP`, `CPI`) from Deribit term structure requires dedicated intraday vol-calendar modeling that most prediction-market-only MMs don’t run.
* **Economics (Unrebated Taker + Spread, Probationary Size `~$2.50` Max Loss):**
  * *Representative strike:* `p_YES_mid = 0.11`, crossing `NO` ask at `$0.90` (`1.0¢` half-spread on a `2¢` book).
  * *Unrebated fee:* `0.07 * 0.90 * 0.10 = $0.0063` (`0.63¢`/contract). Total cost / max loss = `$0.9063`/contract.
  * *Edge:* Calendar-adjusted model fair `p_YES = 0.055` (`NO = $0.945`). Gross edge vs mid = `5.5¢` (conservative band `4.0¢–5.5¢`). Net EV after `1.0¢` half-spread + `0.63¢` fee = **`+$0.0237 to +$0.0387`/contract** (`+2.6% to +4.3%` per 12–24h cycle).
  * *Probationary size:* **2 contracts** at `$0.9063` = **`$1.81` max loss** (stays strictly $\le \$2.50$; 3 contracts only if `NO <= $0.82`). Expected profit = **`+$0.047 to +$0.077`/trade**, or **`+$0.57 to +$0.93` cumulative EV** over `N = 12` qualifying days on a `$1.81` rotating risk budget.
  * *Capacity:* Meaty — `KXBTCD` daily OTM strikes + PMUS daily BTC markets support `$20k–$100k+` daily across top 2–3 OTM rungs.
* **Catalyst (1–4 weeks):** Immediate ETF-closed weekend expiries **Jan 2 & Jan 3** (Sat–Sun), plus recurring non-event daily expiries through **Jan 15** whenever `RV5 / Deribit_7d_IV <= 0.65` (hard blackout on **Jan 8 NFP** and **Jan 13 CPI**).
* **Exact Leg / Side:** Kalshi `KXBTCD-27JAN0217-T{K}` and `KXBTCD-27JAN0317-T{K}` (rolling `KXBTCD-27JAN{DD}17-T{K}`, 17:00 ET settlement) — **Buy NO** on the 1–2 OTM threshold strikes (`p_YES ∈ [0.07, 0.15]`) with highest `p_YES_bid - p_fair >= +0.035`. Cross-check PMUS `bitcoin-above-on-january-2` (rolling daily `bitcoin-above-on-january-{d}`), executing on whichever venue gives higher net EV after unrebated fees.
* **Hard Window End:** **2027-01-15 17:00 ET** (14 days; covers two weekends + non-catalyst weekdays).
* **Verdict Bar:**
  * *Pass / Scale:* Mean entry-to-`T-1h` closing-line / Deribit-1d fair-value edge (CLV) `>= +1.5¢/contract` across `N >= 10` qualifying days, Brier score beats raw venue price, and realized PnL `>= -$0.50` (at most 1 tail hit across 12–16 days; 0 hits $\approx +\$2.00$).
  * *Kill:* Mean CLV `< +0.5¢` after `N >= 8` trades, OR `>= 2` realized tail hits within `N <= 12` days (realized hit rate $\ge 16.7\%$ vs ~5.5% model), OR median realized fee+spread friction `> 2.5¢`.
* **Sample Size:** **N = 12–16 independent daily expiries** inside the 14-day window (count *days* as independent N; cap total daily max loss at `$2.50` if trading both upper and lower wings). Because binary ~95% win rates have low power at N=15, graduation relies on CLV + calibration first and requires ~40–60 days for full binary-PnL significance.
* **Pre-Arm Bar:**
  1. Live `BTC 5d RV / Deribit 7d IV <= 0.65` (currently `0.263`, i.e., `-73.7%`).
  2. Variance-stripped Deribit 1d/weekend model shows `p_YES_bid - p_fair >= +3.5¢` on at least one `KXBTCD-27JAN0217-T{K}` strike with `p_YES ∈ [0.07, 0.15]`.
  3. Live bid-ask spread `<= 2¢` and resting top-of-book depth `>= $500` on target strike.
  4. No major idiosyncratic crypto shock (exchange halt, regulatory/ETF emergency headline) in prior 6 hours.

---

### Hypothesis 2: Fed Jan/Mar Non-Hold Tail Richness & Sticky-Beta Fade vs CME ZQ+SOFR Options Buckets
*Untested slot: **Fed Jan/Mar tail legs vs ZQ buckets** | Live anomaly: **Fed Jan-on-Dec beta 0.67** (strictly distinct from the ledger’s three `nochng` strategies: never trades `nochng` and benchmarks against CME ZQ + SOFR options-implied discrete bucket density rather than linear ZQ futures alone).*

* **Mechanism:** On multi-outcome FOMC meetings (Jan 27 and Mar 2027), linear CME Fed Funds futures (`ZQ`) pin only the *expected* rate (`E[r]`), which `nochng` arb bots anchor to, leaving the discrete **non-hold tail buckets** (`H25` hike, `C50` 50bp cut, or `C25` when hold > 80%) under-constrained by futures alone. Two frictions push these 6¢–18¢ tail legs 3.5¢–5.5¢ above CME `ZQ` + `SR3` (SOFR) options-implied bucket probabilities: (1) retail macro traders buy cheap non-margin `YES` tails as asymmetric headline insurance—especially spiking bids after noisy prints (`JOLTS`, `Payrolls`, `CPI`, `PPI`), and (2) sticky cross-meeting repricing (flagged today by `Fed Jan-on-Dec beta 0.67`) slows tail decay when front-end rate expectations stabilize or shift back away from the tail.
* **Counterparty:** (1) Retail macro hedgers/directional speculators using 6¢–18¢ `YES` tail contracts as cheap portfolio protection without futures-margin accounts, and (2) futures-only `ZQ` arb bots that enforce `nochng` parity while leaving secondary tail books unhedged and slow to decay.
* **Why-it-survives:**
  * **Futures-only arb cannot pin multi-outcome tails:** Separating `H25`, `C25`, and `C50` requires extracting risk-neutral bucket densities from CME `SR3`/`ZQ` options (options margin + rates desk infrastructure).
  * **Multi-leg fee wall kills internal sum-to-1 arb:** Hedging an overpriced tail leg against `nochng` and adjacent buckets inside Kalshi/PMUS incurs 3–4× unrebated taker fees (`~3¢–4¢`) plus 3–4× spreads (`~4¢–6¢`), far exceeding a 4¢–5¢ tail richness.
  * **Unlevered cash drag:** Locking `$0.88` on Kalshi/PMUS for 2–14 days with zero PMUS rebate to harvest ~2.5¢–3.3¢ net EV fails the ROE hurdle of institutional rates desks running 20× levered CME positions.
* **Economics (Unrebated Taker + Spread, Probationary Size `~$2.50` Max Loss):**
  * *Representative leg:* `p_YES_mid = 0.13`, crossing `NO` ask at `$0.88` (`1.0¢` half-spread on a `2¢` book).
  * *Unrebated fee:* `0.07 * 0.88 * 0.12 = $0.0074` (`0.74¢`/contract). Total cost / max loss = `$0.8874`/contract.
  * *Edge:* CME `ZQ` + `SR3` options-implied tail bucket `p_CME = 0.080` (`NO fair = $0.920`). Gross edge vs mid = `5.0¢` (conservative band `4.0¢–5.0¢`). Net EV after `1.0¢` half-spread + `0.74¢` fee = **`+$0.0226 to +$0.0326`/contract** (`+2.5% to +3.7%` return on risk over 2–14 days; `~65%+` annualized on convergence exits).
  * *Probationary size:* **2 contracts** at `$0.8874` = **`$1.77` max loss** (stays $\le \$2.50$ per signal; cap aggregate meeting-level max loss at `$2.50`). Expected profit = **`+$0.045 to +$0.065`/trade** (`+$0.32 to +$0.46` across `N = 7` triggered entries).
  * *Capacity:* Very meaty — `KXFEDDECISION` and PMUS Fed decision series are flagship macro books with `$100k–$1M+` meeting liquidity and `$10k–$75k+` executable on non-hold tails around `NFP`/`CPI`.
* **Catalyst (1–4 weeks):** Five tier-1 macro repricing catalysts within 14 days — **JOLTS (Jan 5)**, **Claims (Jan 7)**, **Payrolls (Jan 8)**, **Dec CPI (Jan 13)**, **PPI (Jan 14)** (targeting retail tail spikes / sticky decay from `T+15m` to `T+48h` post-print) — culminating in **FOMC resolution (Jan 27 14:00 ET)**.
* **Exact Leg / Side:** Kalshi `KXFEDDECISION-27JAN-H25`, `KXFEDDECISION-27JAN-C50`, `KXFEDDECISION-27JAN-C25` (only if tail `<= 0.18`), and `KXFEDDECISION-27MAR-H25`, `KXFEDDECISION-27MAR-C50` — **Buy NO** whenever `p_YES ∈ [0.06, 0.18]` and `p_YES_bid - p_CME_options_bucket >= +0.035`. Cross-venue execution on PMUS `fed-decision-in-january` / `fed-decision-in-march` corresponding non-hold tail legs (`25-bps-increase`, `50-bps-decrease`, `25-bps-decrease`) when net EV is higher unrebated. Exit on convergence (`<= 1.0¢` gap) or hold Jan legs to Jan 27 settlement.
* **Hard Window End:** **2027-01-27 15:30 ET** (Jan legs settle at 14:00 ET FOMC decision; open Mar legs marked/exited post-presser at 15:30 ET).
* **Verdict Bar:**
  * *Pass / Scale:* Mean mark-to-market convergence toward CME `ZQ+SR3` options fair value `>= +2.0¢/contract` net of unrebated fees + spread within `T+72h` (or by Jan 27 close) across `N >= 5` entries, positive realized PnL (`>= +$0.10`), and CME leads Kalshi/PMUS on $\ge 80\%$ of episodes.
  * *Kill:* Mean net convergence `< +0.5¢` across `N >= 5` entries, OR CME options converge *up* to Kalshi/PMUS tail price on `>= 2` prints (invalidating CME leadership), OR post-print spreads on tail legs stay `> 3¢` (total friction `> 2.5¢`).
* **Sample Size:** **N = 6–10 signal entries** across 5 macro prints (`Jan 5, 7, 8, 13, 14`) × 2 meetings (`Jan, Mar`) × 2 venues, yielding **~4–5 effective independent convergence episodes** plus 1 binary FOMC settlement (`Jan 27`). Full graduation requires 2–3 FOMC cycles (`N >= 15–20` episodes).
* **Pre-Arm Bar:**
  1. Live CME `ZQ` + `SR3` options density solver calibrated within `<= 0.5¢` of CME FedWatch on Jan/Mar `hold` buckets before arming tails.
  2. At least one qualifying Jan/Mar non-hold tail leg sits in `p_YES ∈ [0.06, 0.18]` with `p_YES_bid - p_CME_options >= +3.5¢`.
  3. Live bid-ask spread `<= 2¢` and resting book depth `>= $1,000` on target tail leg.
  4. **Ledger de-duplication check:** Confirm net meeting-level rate delta against existing ledger `Jan/Mar nochng` positions so selling tail `YES` does not inadvertently double-size an identical directional bet on `Hold`.

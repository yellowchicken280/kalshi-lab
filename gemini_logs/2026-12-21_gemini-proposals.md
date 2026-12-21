# 2026-12-21 Gemini proposals (gemini-4-neon, high, role-swap)

TRUNCATION NOTE: first call empty (MAX_TOKENS, 32768 thought tokens, zero answer), --retry returned truncated response (MAX_TOKENS, 28296 thought + 4472 candidate tokens) cutting off mid-Hypothesis-2 verdict bar. Per job procedure: red-teamed what arrived, no further retry.

## Prompt

You are proposing candidate prediction-market hypotheses for a small lab that trades Kalshi and Polymarket US (PMUS). PMUS has a 70% API taker rebate through Dec 31, 2026 (net fee coefficient 0.02085 vs Kalshi 0.07), so PMUS-routable candidates with catalysts before Dec 31 are preferred. Propose TWO new hypotheses.

Each pitch must include: mechanism (who misprices and why), Counterparty (who pays us and why they persistently accept the losing side), Why-it-survives (structural angle vs an efficient market; "nobody noticed" is not an answer), Economics (expected edge vs fees + spread in cents, rough capacity, expected dollars at a probationary position size — max loss $2.50 on PMUS / ~$6.70 on Kalshi), catalyst within 1-4 weeks (prefer before Dec 31), exact leg and side with current spread/fee if known, hard window end date, verdict bar (CONFIRM/REJECT/INCONCLUSIVE conditions), sample size, and a pre-arm bar (evidence threshold that triggers a same-day thesis draft). Presume the market is efficient and any apparent dislocation is our model error until the design separates the two. No sum-of-legs / adding-up tests, no attention mechanisms, no lottery-premium tails, no cross-venue gaps on liquid books without a timing/illiquidity/settlement reason.

Context 2026-12-21 (Monday): Live reads — Kalshi Fed Jan H25 84/85, Mar H25 62/63 (was 60/61 all weekend), Apr H25 23/24; PMUS Jan hike25 83/84, Mar 60/61 (frozen all weekend), Apr 25/26, nochng Jan 15/16 Mar 35/36 Apr 63/64. ZQ Dec 18 close strip: Jan hike 85.0%, Mar direct 71.9%, Apr direct bucket 19.6%. Dec CPI ladders: headline T0.0 14/16, core T0.1 63/64, T0.2 24/25, T0.3 4/5; Cleveland nowcast headline 0.0526% / core 0.2407% stable. Catalysts: consumer confidence Dec 22; Dec 23 8:30 ET quadruple print (Nov PCE + Q3 GDP 3rd + durable goods + jobless claims, claims moved a day early for Christmas Eve federal closure) + new home sales 10:00 ET; Christmas NFL Dec 25 (GB@CHI, BUF@DEN, HOU@PHI Dec 24 eve); FOMC minutes Dec 30; claims Dec 31; JOLTS Jan 5; payrolls Jan 8; Dec CPI Jan 13.

Top LIVE families by yield scoreboard: cross-venue (17% confirm), cpi-ladder (8%), btc-vol (7%), fed-term-structure (0% but 1 thesis), weather (19%), print-response (17%), level-gap (6%). Dead families (no pitch slots): sums, attention.

Mechanism library untested generalization slots: M-01 print-response lag (minutes slot now covered), M-02 component-to-aggregate (CPI component → headline ladder untested; state-level → national untested), M-04 BTC tail richness (other expiries/strikes untested), M-09 BTC IV-sensitivity (IV-rise days without index move untested — the clean test), M-10 Fed tail-leg vs ZQ bucket (Jan/Mar tail legs vs ZQ >25bp buckets untested; Jan H26 Kalshi 1/2 today).

Anomaly screen today: FLAG BTC 5-day sigma -73.7% (known horizon artifact, stale), FLAG Jan-on-Dec beta 0.67 (stale); NOTE BTC 5-day tail richness 27.04c, daily tail 6.93c, weekend compression 10.42%, race→seats B45 dev -4.91c (Senate B45 Kalshi 97/98).

Dead list (do not re-propose): attention tightening, lottery premium on tails (CPI + Senate both flat/negative), cross-venue agreement on liquid books (gaps need timing/illiquidity reason), in-play sports arb (saturated), quoting liquid books (adverse selection), fundraising residuals, weather point-residual bracket trades (rung spacing unexecutable), level gaps vs stale benchmarks.

Already in ledger (do not duplicate): Dec 23 quadruple-print lag into Jan/Mar/Apr both venues; claims lag Jan/Mar/Apr; minutes Dec 30 lag Jan/Mar/Apr; JOLTS Jan 5 PMUS Mar; payrolls Jan 8 Mar; PMUS Apr rich fade NO; PMUS Jan weekend lag (CONFIRM bar met today); PMUS Mar Monday stale-lag (entered today); Dec core CPI T0.3 tail (entered today); headline T0.0 + core T0.2 nowcast convergence (filled theses); BTC weekend compression; BTC crash-day tail fade (INCONCLUSIVE today, trigger never fired); Monday-reopen Jan catch-up (REJECTED today, Sunday discount 0.5c).

Last 3 days' triage losers (do not recycle): claims Dec 24 → PMUS Jan lag; minutes Dec 30 → PMUS Mar lag (duplicate tenor); consumer confidence Dec 22 → PMUS Apr lag; new home sales second-wave lag; quadruple-print claims attribution (validation, ranked 3rd today).

## Response (truncated)

Both pitches below target **untested Mechanism Library slots** (**M-09** and **M-10**), route primarily to **PMUS** to capture the 70% API taker rebate (`0.02085` net fee coefficient) before **Dec 31, 2026**, avoid all dead-list/ledger duplicates, and explicitly separate genuine mispricing from model error before committing capital.

---

### Hypothesis 1: BTC Non-Directional IV-Rise Vega Lag (`M-09` Clean Test)

**Presumption of efficiency / model-error separation:** The anomaly screen notes baseline BTC tail richness (`5-day +27.04c`, `daily +6.93c`). That alone could reflect flat-vol Black–Scholes underpricing jump/skew kurtosis or a persistent retail premium on PMUS—not tradeable edge. To separate model error from genuine vega lag, we (1) benchmark PMUS binaries against **live Deribit call/put-spread digital replication** (`[C(K−Δ) − C(K+Δ)] / (2Δ)` matched to exact expiry timestamp), which embeds Deribit’s full market-priced smile, skew, and jump risk; (2) restrict trades to the **20–35c vega-peak OTM band** (~0.5–0.9σ OTM), excluding `<15c` lottery tails; and (3) condition strictly on **flat-spot IV-rise windows** (`|ΔSpot| ≤ 0.75%` while Deribit matching-tenor ATM IV jumps `≥ +5 vol pts` over 4–6h), isolating pure vega transmission ($\beta_{\text{vega}} = \Delta\sigma_{\text{PM}}/\Delta\sigma_{\text{Deribit}}$) with near-zero delta contamination.

* **Mechanism (who misprices and why):** Retail traders and simplified quoting bots on PMUS short-dated (1D–3D) BTC binaries price OTM thresholds off distance from spot (`|K − S| / S`) using static or slow-moving realized-vol heuristics rather than streaming Deribit’s live front-end IV surface. For a 2-day, 25c OTM digital ($d_2 \approx -0.69$, $\sigma \approx 45\%$), binary vega is strictly positive at **~+0.46c per +1 vol pt**. When Deribit short-dated IV rises +6 to +10 vol pts without spot moving (pre-macro vol ramps, post-expiry unpinning, post-holiday vol expansion), fair binary value rises **+2.8c to +4.6c**, but spot-anchored PMUS asks stay frozen ($\beta_{\text{vega}} \ll 1$).
* **Counterparty (who pays us and why they persistently accept the losing side):**
  1. *Spot-anchored retail limit sellers* who post resting asks based on perceived spot distance ("BTC hasn't moved all day, still 3% away") and do not monitor Deribit vol surfaces.
  2. *Spot-triggered small MM bots* on PMUS that re-quote when BTC spot moves ≥ $250–$500; on flat-spot IV-rise regimes, their repricing trigger never fires.
  They persist because spot moves dominate binary P&L on 80%+ of days, so spot-only quoting is "good enough" on average days to mask occasional vega adverse selection.
* **Why-it-survives:**
  1. *Jurisdictional/infrastructure segmentation:* Deribit is non-US and quotes coin-margined vanilla options; PMUS is a regulated US CFTC venue with modest per-strike depth ($300–$1,500). Institutional crypto vol desks face US onboarding/compliance friction for sub-$2k clips, while US prediction-market bots mostly ingest Coinbase/spot feeds rather than live Deribit surfaces.
  2. *Rebate-gated profitability:* Crossing a 1–2c spread on a 3–4c vega lag is marginal or negative at unrebated taker fees (`~1.3c` one-way on Kalshi at 25c), whereas PMUS’s 70% API rebate cuts crossing cost to `0.39c` one-way.
* **Economics:**
  * *Spread & fees:* Typical PMUS 1D–3D BTC binary spread is **1–2c** (entry gate benchmarks directly against the live ask, absorbing entry half-spread). PMUS net taker fee at `p = 0.25` is `0.02085 × 0.25 × 0.75 = 0.39c` one-way (`~0.80c` round-trip if exited via taker; vs `1.31c` one-way on Kalshi).
  * *Expected edge:* Entry requires `P_Deribit_rep(K) − PMUS_ask ≥ +2.5c`. On a +6 to +10 vol pt IV jump with $\beta_{\text{vega}} \le 0.35$, gross edge above ask is **+2.5c to +4.0c**; net of fees (and passive/mid exit or hold-to-expiry), expected net edge is **+2.0c to +3.0c/contract**.
  * *Rough capacity:* ~$300–$1,500 per strike/event on PMUS short-dated BTC books.
  * *Probationary sizing (max loss $2.50 PMUS):* At 25c ask (+0.39c fee = `$0.2539/contract`), buy **9 contracts** (`$2.29` max loss). Expected P&L ≈ **+$0.23/trade** (`+$0.90 to +$1.40` across 4–6 events over the 10-day window).
* **Catalysts (all before Dec 31):**
  1. **Dec 23 (Wed) 8:30 ET** quadruple macro print (pre-print front-end IV ramp).
  2. **Dec 25 (Fri) 08:00 UTC** Deribit annual/quarterly BTC options expiry (post-expiry gamma unpinning / IV reset Dec 25–26).
  3. **Dec 27–28 (Sun eve–Mon)** post-Christmas 3.5-day TradFi holiday reopen vol expansion.
  4. **Dec 30 (Wed) 14:00 ET** FOMC minutes (pre-release IV ramp).
* **Exact leg and side:** **BUY YES** on PMUS short-dated (1D–3D) BTC OTM binary (`BTC above K` or `BTC below K`, whichever wing maximizes `P_Deribit_rep − PMUS_ask`) in the **20–35c ask zone** (typical spread 1–2c; PMUS net fee `0.33c–0.47c` across 20–35c). Exit via passive limit at convergence (`gap ≤ 0.5c`) or at t+6h / expiry.
* **Hard window end date:** **2026-12-31 23:59 ET** (coincides with PMUS 70% API rebate expiry).
* **Sample size:** Pre-arm backtest of **N ≥ 12** historical flat-spot IV-rise windows (last 30–60d hourly snapshots); live forward test targeting **N = 4–6** independent qualifying event windows Dec 21–31 (non-overlapping expiries).
* **Verdict bar:**
  * **CONFIRM:** Across N ≥ 4 live qualifying events (and consistent with pre-arm sample), (a) t+30m vega transmission $\hat{\beta}_{\text{vega}} < 0.50$, AND (b) realized mean net edge ≥ **+1.5c/contract** (at t+6h mark-to-mid or expiry, net of `0.02085` fee) with ≥ 60% positive convergence within 6h.
  * **REJECT:** $\hat{\beta}_{\text{vega}} \ge 0.75$ within 30m (efficient vega repricing), OR PMUS baseline richness prevents `P_Deribit_rep − PMUS_ask ≥ 2.5c` in >90% of IV-rise windows, OR mean realized net edge ≤ **0.0c/contract** across N ≥ 4 live events.
  * **INCONCLUSIVE:** Fewer than **N = 3** flat-spot IV-rise windows occur before Dec 31 (all IV spikes accompanied by `|ΔSpot| > 1.5%`), OR net edge falls in `(0.0c, +1.5c)` with high variance.
* **Pre-arm bar (same-day thesis draft trigger):** Build exact expiry-matched Deribit call/put-spread digital replication on last 30d archived BTC options + PMUS 20–35c quotes; trigger same-day thesis draft ONLY if **≥ 60%** of historical flat-spot IV-rise windows (`|ΔSpot| ≤ 0.75%`, `ΔIV ≥ +4 vol pts` in 4–6h, N ≥ 8) show t+30m $\beta_{\text{vega}} < 0.50$ AND `P_Deribit_rep − PMUS_ask ≥ +2.5c` on a strike with ≥ $200 visible ask depth.

---

### Hypothesis 2: Fed March >25bp Tail-Leg Under-Transmission vs. CME Rate-Options Bucket (`M-10` Test)

**Presumption of efficiency / model-error separation:** Today’s strip shows a stark **9.4–11.4 pp** gap in March: `ZQ Mar direct = 71.9%` (`17.98 bp`), while `Kalshi Mar H25 = 62/63` (`15.63 bp`) and `PMUS Mar hike25 = 60/61` (`15.13 bp`; `nochng = 35/36`). Under a zero-term-premium, zero-cut decomposition, $p_{50} = [(\text{ZQ}_{direct}) - p_{25}]/2$ implies **4.7%–5.7%** for a March ≥50bp hike, whereas `PMUS hike25 + nochng = 96%` implies the `>25bp` leg likely sits around **2–4c**. **However, raw ZQ futures alone cannot separate genuine right-tail probability from a 2–3 bp ZQ term/hedging premium or FOMC-date stripping artifact** (especially since Jan ZQ `85.0%` matches Jan H25 `84.5%`, while Apr ZQ `19.6%` sits *below* Apr H25 `23.5%–25.5%`). Therefore, we **do not** trade off raw ZQ futures: our benchmark is **CME SR1 (1M SOFR) / ZQ options-implied risk-neutral probability** $P_{RN}(\Delta r_{\text{Mar}} \ge 50\text{bp})$ (via matching-expiry put spreads bracketing the +25bp vs +50bp rate nodes). If CME options show $P_{RN}(\ge 50\text{bp}) \le 3\%$, the ZQ-minus-H25 gap is proven to be term-premium model error and pre-arm kills the hypothesis at $0 cost.

* **Mechanism (who misprices and why):** Prediction-market traders and single-leg macro repricing bots concentrate >90% of event order flow into the headline binary (`Mar hike25` / `Mar nochng`) because retail narratives frame FOMC meetings as "hike vs. pause." When hawkish inflation/growth news raises both the mean rate path *and* right-tail tightening risk—pushing CME options-implied $P_{RN}(\text{Mar} \ge 50\text{bp})$ up (or leaving it structurally above the PMUS/Kalshi tail book)—the secondary `Mar hike50+` (`H26`) tail leg suffers severe **second-moment transmission lag**, staying anchored at low single-digit ticks for hours to days after CME options and flagship `H25` reprice. (Distinct from the ledger’s M-01 Dec 23/Dec 30 flagship `H25` lags: this tests cross-instrument right-tail transmission into the untested `>25bp` leg.)
* **Counterparty (who pays us and why they persistently accept the losing side):**
  1. *Yield-harvesting retail NO buyers* who treat 3–4c Fed tail contracts as "free 4% yield" ("the Fed doesn't do 50bp hikes anymore") and leave resting YES asks (NO bids) unhedged across macro prints.
  2. *Flagship-only prediction-market MMs* whose automated pricing models update `hike25` and `nochng` off ZQ futures linearly (assuming binary 0 vs. +25bp outcomes) and only manually adjust tail legs once `hike25` approaches 80%+.
* **Why-it-survives:**
  1. *Small tail-book capacity ($150–$600):* Institutional STIR/rates-vol desks that price SR1/ZQ option smiles cannot deploy meaningful capital into a 3–4c prediction-market tail contract with a few hundred dollars of depth.
  2. *Non-linear pricing requirement:* Extracting $P_{RN}(\ge 50\text{bp})$ requires mapping CME SR1/ZQ option strikes across FOMC meeting dates—beyond simple ZQ-futures-to-`H25` scripts used by most prediction-market bots.
  3. *PMUS rebate edge on low-priced legs:* At `p = 0.04`, PMUS net taker fee is only **0.08c/contract** (`0.02085 × 0.04 × 0.96`), vs `0.27c` on Kalshi—making short-horizon mark-to-market convergence trades viable.
* **Economics:**
  * *Spread & fees:* Expected live spread on `PMUS Mar hike50+` (or `Kalshi Mar H26` fallback) is **1–2c** (indicative 2/4c or 3/4c; exact quote verified at pre-arm). PMUS net taker fee at `p = 0.04` is **0.08c** entry / **~0.22c** round-trip if exiting at 7–8c (Kalshi fallback: `0.27c` entry / `~0.70c` round-trip).
  * *Expected edge:* Entry gate requires CME options-implied $P_{RN}(\text{Mar} \ge 50\text{bp}) - \text{PMUS\_ask} \ge +3.5\text{c}$ (e.g., CME options ≥ 7.5c vs 4c ask, either pre-catalyst or within 15m of a hawkish print). Gross edge above ask = **+3.5c to +5.0c**; net of ~0.2c PMUS round-trip fee and ~1.0c exit spread on convergence, expected net edge = **+2.3c to +3.8c/contract** (~**+2.5c** base case on PMUS; ~**+2.0c** on Kalshi fallback).
  * *Rough capacity:* ~$150–$600 per repricing wave on `Mar hike50+` / `Mar H26`.
  * *Probationary sizing:*
    * **PMUS (max loss $2.50):** At 4c ask (`$0.0408` incl. fee), buy **61 contracts** (`$2.49` max loss) → expected P&L ≈ **+$1.53/trade** (at 3c ask: 81 contracts → `+$2.03/trade`).
    * **Kalshi fallback (max loss ~$6.70):** At 4c ask (`$0.0427` incl. fee), buy **156 contracts** (`$6.66` max loss) → expected P&L ≈ **+$3.12/trade**.
* **Catalysts (before Dec 31):**
  1. **Dec 23 (Wed) 8:30 ET** quadruple print (**Nov PCE** + Q3 GDP 3rd + durable goods + jobless claims)—primary right-tail inflation/growth repricing catalyst.
  2. **Dec 30 (Wed) 14:00 ET** **FOMC minutes**—primary policy-reaction-function / >25bp optionality catalyst.
  *(Note: if pre-arm already verifies `P_RN(Mar ≥ 50bp) − PMUS_ask ≥ +3.5c` today, a pre-catalyst entry captures static convergence into Dec 23/Dec 30.)*
* **Exact leg and side:** **BUY YES** on **PMUS `Mar hike50+` (>25bp March FOMC hike)**; **Kalshi `Mar H26` BUY YES** as fallback if PMUS does not list the March >25bp leg or has spread > 2c / depth < $100. Exit rule: mark-to-market exit at t+48h post-catalyst or when `P_RN − PMUS_bid ≤ 1.0c`, with hard flat close by window end (avoiding 3-month capital lockup).
* **Hard window end date:** **2026-12-31 17:00 ET** (post-Dec 30 minutes 24h+ convergence window and prior to PMUS rebate expiration).
* **Sample size:** Pre-arm historical/cross-meeting check across Jan/Mar/Apr tail legs and prior 2026 FOMC cycles around **N ≥ 12** macro prints/minutes; live forward test covers **2 primary catalyst windows** (Dec 23, Dec 30) plus optional static entry (**N = 2–3** live windows).
* **Verdict bar:**
  * **CONFIRM:** Pre-arm backtest confirms systematic tail under-transmission (≥ 60% of hawkish CME options ≥ +2.5pp tail shocks lag in PMUS/Kalshi `H26` by ≥ 2.0c at t+15m), AND live trades across ≥ 2 qualifying Dec 21–31 windows realize mean net mark-to-market edge **≥ +1.5c/contract** within 48h (with `Mar hike50+` closing ≥ 50% of the initial CME-options gap).
  * **REJECT:** Pre-arm shows CME SR1/ZQ options-implied $P_{RN}(\text{Mar} \ge 50\text{bp})$ already matches `PMUS Mar hike50+` / `Kalshi Mar H26` within 1.5c (confirming the 9.4pp ZQ-minus-H25 gap is term-premium model error), OR on hawkish Dec 23/Dec 30 prints `Mar hike50+` reprices within 5 minutes (`lag < 1.0c`), OR live realized net edge ≤ **0.0c/contract**.
  * **INCONCLUSIVE:** Both Dec 23 and Dec 30 print dovish/in-line so the hawkish options trigger (`P_RN − ask ≥ +3.5c`) fires `< 2` times (and static

## Muse red-team (2026-12-21)

H1 BTC IV-rise vega lag (M-09): scores (a)4 (b)4 (c)4 (d)3 (e)3 (f)3 (g)2 — KILL. PMUS catalog snapshot (results/pmus_markets.json, Dec 21) lists only year-end BTC hit-price/range futures (feeCoefficient 0.11), no 1D-3D binaries; pitch asserted 1-2c spreads and $300-1500 depth with no live read, and the Deribit digital-replication benchmark does not exist. Executability gate fails; Kalshi KXBTCD salvage duplicates H-160/H-147 family. Dead for this run, not recycled without a verified leg + BBO.

H2 Mar >25bp tail-leg under-transmission (M-10): scores (a)4 (b)3 (c)4 (d)3 (e)3 (f)3 (g)3 — PASS as QUEUED (H-185). PMUS hike50 slug not in catalog snapshot; Kalshi Mar H26 1/2 live today (fee 1c ceil at 2c, not Neon 0.27c un-ceiled — corrected in entry). ZQ-implied p50 4.7-5.7% vs ask 2c; benchmark CME options route unverified (S-114 PROPOSED) so entry is QUEUED behind that build, confirmation deadline Dec 23.

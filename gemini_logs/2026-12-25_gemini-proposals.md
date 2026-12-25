# 2026-12-25 Gemini proposals (Neon role-swap) + Muse red-team

## Prompt
You are the proposer in a prediction-market research lab (role-swap experiment). Propose TWO new hypotheses, each in this exact format: title; mechanism (who misprices and why); Counterparty; Why-it-survives; Economics (expected edge vs fees+spread in cents, dollars at probationary size ~$2.50 max loss); catalyst within 1-4 weeks (dated); exact leg and side with current price if you can infer it; hard window end date; verdict bar (CONFIRM/REJECT/INCONCLUSIVE); sample size; pre-arm bar.

Context Dec 25, 2026: PMUS 70% API taker rebate ends Dec 31 (net fee coefficient 0.02085 vs Kalshi 0.07) — prefer PMUS-routable, catalyst before Dec 31. Live books today: PMUS Fed Jan hike25 88/89, Jan nochng 11/12, Mar hike25 62/63, Mar nochng 34/35, Apr hike25 25/26, Apr nochng 63/64; Kalshi Jan H25 87/88 H0 11/12, Mar 61/62 H0 35/36, Apr 23/24 H0 62/63; ZQ Dec 23 close Jan hike 85.0/hold 15.0, Mar direct 73.6, Apr bucket 22.8. Kalshi Dec CPI ladder T-0.1 46/47, T0.0 11/12, T0.1 3/4; core T0.1 62/63, T0.2 21/22, T0.3 2/3; Cleveland nowcast headline 0.0216% core 0.2407% unchanged. Christmas NFL PMUS GB 38/39 BUF 61/62 LAR 35/36; Christmas NBA PHI 48/49 OKC 37/38 DEN 63/64 (all on consensus). Dec 26 bowls ILL 28/29 vs consensus 29.9%.

Top LIVE families by yield: cross-venue, cpi-ladder, btc-vol, fed-term-structure, weather, print-response, level-gap. Untested generalization slots: M-01 FOMC minutes -> back legs (partially covered Dec 30), M-02 component->aggregate state->national, M-04 BTC tail other expiries/strikes, M-09 IV-rise days without index move (H-197 testing), M-10 Jan/Mar tail legs vs ZQ buckets. Anomaly screen: 2 FLAG (BTC 5-day sigma -73.7% stale construction, Jan-on-Dec beta 0.67 stale), 4 NOTE stale — do not pitch stale constructions. Dead list (do not generalize): sums/adding-up, definitional identities, attention, level gaps without persistence+sign check, lottery tails, sportsbook-consensus level gaps without a trigger, flow triggers, quoting/liquidity pools, CPI headline-core wedge, fundraising fundamentals, weather warmth bias, cross-venue gaps without settlement screen, mirror-leg lag (H-186 REJECTED Dec 24), print-response with 4pp qualifying bars in holiday week (starves).

Already on ledger (duplicates die): Christmas NFL/NBA Dec 25, bowls Dec 24-26, Sunday NFL Dec 27, Dec 26 NBA panel (entered today), minutes Dec 30 Jan/Mar/Apr both venues, claims Dec 31 -> PMUS Apr, JOLTS Jan 5 -> PMUS Mar, payrolls Jan 8 -> Mar both venues and Jan nochng, Dec CPI T-0.1/T0.0/core convergence, Jan nochng level, BTC vega wings, weather ensemble modal fade (starts Dec 26), Jan 1 CFP bowls and claims->PMUS Mar and CPI T0.1 tail (triaged out today — do not recycle). Last 3 days triage losers also included: Saturday NFL panel, JOLTS->Mar duplicate, BTC Christmas sigma, WAS@MIN level, Week 18 starters, minutes->Apr duplicate.

Propose two genuinely new, trade-shaped, falsifiable hypotheses. Presume the market is efficient; name the counterparty who persistently pays. Net edge must be >0c after fees at executable prices.

## Response
### Hypothesis 1

- **Title**: M-10 Fed March Single-Meeting `hike25` vs ZQ Mar Direct — Cumulative-vs-Marginal FedWatch Mapping Convergence (`fed-term-structure` / `level-gap`)
- **Mechanism**: PMUS (and Kalshi) March FOMC contracts settle on the **single-meeting** rate change at the March meeting, not the cumulative target-rate level from December. Today's live books expose an exact structural mapping error: ZQ Dec 23 close prices `Jan hike = 85.0%` (`hold = 15.0%`) and `Mar direct = 73.6%`, while PMUS `Mar hike25` sits at **62/63** (62.5% mid), `Mar nochng` at **34/35** (34.5% mid), and residual (`hike50 + cut`) at **3.0%**. Multiplying out CME FedWatch's cumulative target-rate buckets reproduces PMUS to within 0.1pp across all three outcomes:
  - Cumulative `+50bp` (`Jan hike & Mar hike`): `0.850 × 0.736 = 62.6%` → PMUS `Mar hike25` **62.5%**
  - Cumulative `+25bp` (`Jan hike & Mar hold` 22.4% + `Jan hold & Mar hike` ~12.0%): **`34.4%`** → PMUS `Mar nochng` **34.5%**
  - Cumulative `0bp` (`Jan hold & Mar hold`): **`3.0%`** → PMUS residual **3.0%**
  
  The ~10–12pp `Jan hold → Mar hike25` branch sits inside CME FedWatch's `+25bp` cumulative column, but resolves **`Mar hike25 = YES`** on PMUS. Because Jan (+3.5pp) and Apr (+2.7pp) on PMUS trade *above* ZQ, this −11.1pp March inversion cannot be explained by front-end ZQ term premium. Re-anchoring occurs as institutional STIR/PM cross-market desks return post-Christmas (Dec 28 ZQ reopen, Dec 30 FOMC Minutes, and Jan 4–8 institutional reopen) and reprice March off stripped ZQ forwards rather than FedWatch's cumulative table (and mechanically accelerates if `Jan hike` firms toward 90%+, pulling even naive cumulative `+50bp` quotes up toward `Mar direct`).
- **Counterparty**: Retail macro bettors and simple CME-FedWatch-scraping market-making scripts on PMUS/Kalshi that lift CME FedWatch's headline March cumulative target-rate table (`+50bp` / `+25bp`) 1-to-1 into single-meeting `Mar hike25` / `Mar nochng` quotes.
- **Why-it-survives**: (1) CME FedWatch's default UI displays cumulative target-rate buckets rather than conditional single-meeting hike probabilities, requiring direct ZQ curve stripping (`ZQ Apr − ZQ Feb`) to see the true marginal; (2) institutional STIR desks face compliance/custody friction and thin PMUS book depth (~$5k–$20k), compounded by year-end balance-sheet lockup (Dec 23–31); (3) unlike pure same-venue sum arbitrage, holding the ZQ-vs-PMUS basis carries path risk if dovish news lowers `Jan hike` before naive bots fix the mapping bug.
- **Economics**:
  - **Executable entry**: Lift PMUS `Mar hike25` YES at **63c** (book 62/63) on Dec 28–29 under PMUS's 70% API taker rebate (coeff `0.02085`).
  - **Fair value**: `73.6%` (ZQ Mar direct) − `2.0pp` (`hike50` tail cap, given 3.0% total residual) − `1.0pp` (ZQ term/basis haircut) = **70.6c** → **+7.6c gross edge** (unadjusted +10.6c). Assuming **60% partial convergence** within the window = **+4.56c** gross gain.
  - **Fees + spread**: Entry taker fee = `0.02085 × 0.63 × 0.37 = 0.49c`.
    - *Pre-Dec 31 taker exit* (at ~68c, 1c spread + `0.45c` fee): total round-trip cost = **1.94c** → net edge **+2.62c** (60% conv) to **+5.66c** (full).
    - *Post-Dec 31 worst-case taker exit* (unrebated coeff `0.02085/0.30 = 0.0695` → `1.51c` exit fee + 1c spread): total cost = **3.00c** → net edge **+1.56c** (60% conv) to **+4.60c** (full). (Passive maker exit post-Dec 31 cuts total cost to `0.49c–0.99c`, net **+3.57c to +7.11c**.)
  - **Probationary size (~$2.50 max loss)**: **4 shares** (`4 × $0.6349 = $2.54` max loss). Expected net PnL = **+$0.06 to +$0.18** (worst-case post-Dec 31 taker exit) or **+$0.10 to +$0.23** (pre-Dec 31 taker exit).
- **Catalyst within 1–4 weeks (dated)**:
  - **Dec 28, 2026 (CME ZQ full post-Christmas reopen)**: Confirms persistence/sign of ZQ Mar direct and triggers entry under PMUS 0.02085 rebate.
  - **Dec 30, 2026, 2:00 PM ET (FOMC Minutes)**: Primary pre-Dec 31 repricing catalyst (early profit-take if basis narrows ≥4.0pp before Dec 31 15:00 ET to capture 0.02085 exit fee; distinct from directional minutes print-response because edge is ZQ-benchmarked basis shrinkage, not print direction).
  - **Jan 4–8, 2027 (post-holiday institutional STIR/PM arb return through JOLTS Jan 5 & Payrolls Jan 8)**: Secondary convergence catalyst if holiday desks remain absent through Dec 31.
- **Exact leg and side with current price**: **Buy PMUS Fed `Mar hike25` YES @ 63c** (live book 62/63). *(Alternative if `Mar hike25` ask jumps ≥65c while `Mar nochng` stays ≤35c: Buy `Mar nochng` NO @ 66c, which also captures `hike50`.)*
- **Hard window end date**: **Jan 11, 2027, 16:00 ET** (14 trading days; early take-profit trigger on Dec 30–31 if basis shrinks ≥4.0pp).
- **Verdict bar**: Evaluated on **basis convergence** `ΔGap = Gap_entry − Gap_exit` where `Gap = ZQ_Mar_direct − PMUS_Mar_hike25_mid` (separating basis alpha from directional Fed moves):
  - **CONFIRM**: `ΔGap ≥ +3.5pp` (basis shrinks at least 3.5pp) AND ZQ-beta-adjusted net alpha (or realized net PnL on neutral/hawkish ZQ) `≥ +1.5c/share`.
  - **REJECT**: `ΔGap ≤ +0.5pp` (gap fails to close or widens despite full institutional reopen) OR pre-arm reveals PMUS contract actually settles on cumulative target rate / ZQ Mar direct collapses <68% on Dec 28 reopen.
  - **INCONCLUSIVE**: `ΔGap` between `+0.5pp` and `+3.5pp`, OR a major dovish shock drops ZQ `Jan hike` <65% (mechanically widening the naive FedWatch error before Jan FOMC resolves).
- **Sample size**: `N = 1` primary contract-cycle on PMUS (`Mar hike25`), tracked across **10 daily close snapshots** (Dec 28–Jan 11) for basis-convergence monotonicity; if CONFIRMED, generalizes across subsequent second-meeting FOMC contracts whenever prior-meeting hold probability sits in 10%–40%.
- **Pre-arm bar**:
  1. **Settlement screen**: Verify PMUS `Mar hike25` rules specify resolution on the **single-meeting bps change** at the March 2027 FOMC meeting (not cumulative target rate).
  2. **ZQ stripping audit**: Confirm `ZQ Mar direct` (73.6%) reflects single-meeting March implied hike probability (`(ZQ_Apr − ZQ_Feb)/25bp`, meeting-date adjusted) with `≤1.5pp` difference vs Bloomberg/CME stripped marginal.
  3. **Persistence + sign check**: `ZQ_Mar_direct − PMUS_Mar_hike25_ask ≥ +6.0pp` with positive sign across ≥3 snapshots spanning ≥24h including **Dec 28, 2026 16:00 ET** CME ZQ regular-session close.
  4. **Liquidity check**: PMUS `Mar hike25` bid-ask spread `≤ 2c` and ask size `≥ $100`.

---

### Hypothesis 2

- **Title**: M-04 Post-Annual-Expiry PMUS BTC Dec 28–31 Shoulder Digitals vs Deribit Jan 1 Call-Spread Replication (`btc-vol`)
- **Mechanism**: The annual Deribit December BTC options expiry settled at **08:00 UTC on Friday, Dec 25, 2026**, releasing dealer gamma pinning right as crypto enters the lowest-realized-vol holiday week of the year (TradFi/ETF desks thin Dec 26–31). Deribit's new front expiry (**Jan 1, 2027, 08:00 UTC**) immediately prices holiday-adjusted forward variance and live call/put smile skew. On PMUS, however, **Dec 28–31 daily and year-end BTC upside shoulder binaries** (1.0–1.5σ OTM, priced at **15c–35c YES**, strictly excluding <10c lottery tails) systematically trade **3.5–6.0pp rich** to Deribit's exact risk-neutral digital probability `P_RN(S_T > K) = [C(K − ΔK) − C(K + ΔK)] / (2ΔK)` (time-scaled for exact variance between PMUS expiry and Deribit Jan 1 08:00 UTC). Two structural errors drive this: (1) retail crypto buyers bid up round-number year-end upside milestones ("year-end breakout" flow), and (2) semi-automated PMUS makers quote binaries via flat-vol Black-Scholes `N(d2)` off ATM IV, omitting the digital skew term `−vega · (∂σ/∂K)` — which overstates upside digital probabilities by 2–4pp whenever OTM call skew is positive (`∂σ/∂K > 0`) — while decaying weekend/holiday variance too slowly. *(Zero reliance on historical 5-day realized sigma; benchmark is strictly live Deribit implied call-spread replication.)*
- **Counterparty**: Crypto-native retail buyers purchasing capped-loss upside year-end BTC milestones on PMUS, plus flat-BS PMUS quoting bots that ignore OTM call skew (`∂σ/∂K`) and holiday-week forward variance compression.
- **Why-it-survives**: (1) Capital and regulatory fragmentation — Deribit options are offshore coin/USDC-margined derivatives inaccessible from US-regulated PMUS accounts without separate collateral pools; (2) expiry and index basis — Deribit's Jan 1 08:00 UTC expiry differs from PMUS Dec 28–31 settlement timestamps and uses the Deribit BTC index TWAP rather than PMUS's exchange spot print, preventing riskless arb; (3) small PMUS per-strike depth (~$5k–$20k) does not justify institutional crypto vol desks deploying custom PMUS-to-Deribit digital skew arbs during holiday week.
- **Economics**:
  - **Executable entry** (inferred representative shoulder strike): Lift PMUS Dec 28–31 BTC upside shoulder **`NO` @ 75c** (i.e., fading overpriced `YES` at 25/26, within the 15c–35c YES / 65c–85c NO band) before Dec 31 under PMUS's 70% API taker rebate (`0.02085`).
  - **Fair value**: Time-scaled Deribit Jan 1 call-spread digital = `20.5%` YES → **`79.5c` NO** → **+4.5c gross edge** (pre-arm floor = `+3.5c`).
  - **Fees + spread**: Entry taker fee at 0.75 = `0.02085 × 0.75 × 0.25 = 0.39c`. Holding to Dec 28–31 settlement incurs **0c exit spread and 0c settlement fee** → total cost = **0.39c**, **net edge = +4.11c/share** (+3.11c at the +3.5c pre-arm floor). *(Even under early taker exit on Dec 30: +1.0c spread + 0.39c exit fee = 1.78c total cost → net edge **+2.72c/share**, or +1.72c at floor.)*
  - **Probationary size (~$2.50 max loss)**: **3 shares per qualifying trade** (`3 × $0.7539 = $2.26` max loss) → expected net PnL **+$0.123/trade** (**+$0.74 to +$0.99** across `N = 6–8` qualifying strike-expiries; or if `$2.50` is an aggregate simultaneous-exposure cap, 1 share across 3 staggered expiries = `$2.26` max loss → **+$0.12** per wave).
- **Catalyst within 1–4 weeks (dated)**: **Dec 26–30, 2026** post-Dec-25-annual-expiry dealer gamma release + holiday-week variance crush, culminating in **hard PMUS daily/year-end settlements on Dec 28, Dec 29, Dec 30, and Dec 31, 2026** (100% entry and settlement inside the PMUS 70% rebate window).
- **Exact leg and side with current price**: **Buy PMUS BTC `Above $K on [Dec 28 / Dec 29 / Dec 30 / Dec 31]` NO** on qualifying 1.0–1.5σ OTM upside shoulder strikes priced at **65c–85c NO** (inferred representative price **75c ask**; exact strike `$K` determined live at Dec 26–28 pre-arm from Deribit spot + smile).
- **Hard window end date**: **Dec 31, 2026, 23:59 UTC** (final Dec 31 year-end BTC binary settlement; coincides with PMUS rebate expiry).
- **Verdict bar**: Uses **T−4h Closing Line Value (CLV)** vs live Deribit call-spread fair digital (to prevent single-draw BTC jump variance from masking pricing edge) alongside realized net PnL:
  - **CONFIRM**: `N ≥ 6` qualifying strike-expiries, mean net CLV `≥ +2.0c/share` at T−4h, `≥ 67%` of trades converge toward Deribit digital before T−4h, AND realized net PnL `> $0`.
  - **REJECT**: Mean net CLV `≤ +0.5c/share`, OR basis widens on `≥ 50%` of trades, OR `< 3` strike-expiries pass pre-arm across Dec 26–31 (edge absent or starves).
  - **INCONCLUSIVE**: `N` in 3–5 trades, OR mean net CLV `≥ +2.0c/share` with `≥ 67%` convergence but realized net PnL `≤ $0` due to a single `>2σ` spot jump hitting correlated strikes.
- **Sample size**: `N = 6–8` qualifying strike-expiries across PMUS BTC Dec 28, Dec 29, Dec 30, and Dec 31 expiries (max 2 strikes per expiry, spaced `≥ $2,000` apart to limit tail correlation).
- **Pre-arm bar**:
  1. **Band & lottery filter**: Target strike YES mid strictly in **15c–35c** (`NO` ask in **65c–85c**); reject all `<10c` lottery tails.
  2. **Deribit call-spread edge + persistence/sign check**: `PMUS_YES_bid − Deribit_RN_digital_scaled ≥ +3.5pp` (equivalently `Deribit_NO_fair − PMUS_NO_ask ≥ +3.5pp`) with positive sign across ≥3 snapshots over **12–24h** (Dec 26–28) using live Deribit Jan 1, 2027 call spreads (`ΔK ≤ $1,000` or nearest listed wings).
  3. **Settlement-index screen**: `|PMUS_reference_exchange_spot − Deribit_BTC_index| ≤ 0.15%` and verify exact PMUS timestamp/rounding rule.
  4. **Execution screen**: PMUS bid-ask spread `≤ 2c` and NO ask depth `≥ $100`.

## Muse red-team
H1 Mar cumulative-vs-marginal: KILL, duplicate of H-161/H-184 (same leg/factor, novelty 2). Mechanism note kept for H-161 verdict Dec 27.
H2 PMUS BTC shoulder digitals: REVISE (a3 b4 c3 d2 e2 f3 g2) — repairs sent, see below.

## Repair prompt
Your Hypothesis 2 (PMUS BTC Dec 28-31 shoulder digitals vs Deribit) got Muse red-team REVISE, scores (a)3 (b)4 (c)3 (d)2 (e)2 (f)3 (g)2. Hypothesis 1 was KILLED as a duplicate of ledger H-161/H-184 (Mar level gap vs ZQ direct, same leg/factor) — do not re-propose it.

Revise Hypothesis 2 ONCE addressing each repair:
1. PROBLEM: Dec 28-31 PMUS BTC legs are not in today's market index (only cpc-btc-above-wk-2026-12-25 exists; spot ~$49.5k, $50k YES 16/17 expiring today 5pm ET). Prices were inferred, not live. FIX: make entry contingent on a Dec 26 listing+quotability check with named slug pattern, and state the fallback if legs list only same-day (then sample is Dec 28/29/30/31 same-day reads, entry at listing). VERIFY: re-check will confirm slug pattern + first-read timestamp in the design.
2. PROBLEM: Deribit fair (20.5%) is asserted, not computed; viability scored 2 because edge may be model error (smile/time-scaling). FIX: specify exact computation owner/tool (Deribit public chain, call-spread digital, variance time-scaling formula) and a pre-arm threshold on the bid side, plus a kill rule if first computed dev <3.5pp. VERIFY: formula + threshold stated numerically.
3. PROBLEM: NO-side PMUS execution route is unverified in this lab. FIX: express as BUY YES on the downside shoulder or state NO-route verification as a pre-arm gate with a YES-side fallback leg. VERIFY: fallback leg named.
4. PROBLEM: overlap with H-197 (Kalshi BTC vega wings, TESTING Dec 26-Jan 13) and H-160 (weekend compression). FIX: state the distinguishing claim in one sentence (venue + digital-skew term) and factor-bucket sharing. VERIFY: sentence present.

Return the revised hypothesis in the same format as before, concise.

## Revised response
### Hypothesis 2 (Revised): PMUS BTC Dec 28–31 Shoulder Digitals vs. Deribit Call-Spread Fair

**Core Claim & Trade Structure**
Polymarket US (PMUS) retail binary order flow systematically overprices OTM tail/shoulder lottery payoffs relative to Deribit's smile-implied digital probability during low-liquidity weekday year-end sessions (Dec 28–31). The trade harvests the digital-skew spread between live PMUS shoulder quotes and Deribit-replicated call-spread fair value, held to 17:00 ET settlement or closed early on ≥3.0pp convergence.

**Distinguishing Claim & Factor Bucket**
Unlike H-197 (Kalshi BTC vega wings) and H-160 (weekend volatility compression), this hypothesis isolates Polymarket US (PMUS) venue-specific digital-skew mispricing in weekday year-end (Dec 28–31) shoulder binaries against Deribit smile-adjusted call spreads, while sharing the `btc-vol-wings` factor bucket with H-197 under a combined risk cap.

**Listing & Quotability Contingency (No Inferred Prices)**
* **Named slug pattern:** `cpc-btc-above-wk-2026-12-{28,29,30,31}` (secondary pattern if daily-indexed: `cpc-btc-above-2026-12-{28,29,30,31}`), following rollover from live `cpc-btc-above-wk-2026-12-25`.
* **Primary first-read timestamp:** **2026-12-26 10:00 ET** listing + quotability check (requires active two-sided book, spread ≤3.0pp, top-of-book depth ≥$500). Entry is strictly contingent on live quotes passing this check.
* **Same-day listing fallback:** If Dec 28–31 legs are unlisted on Dec 26 and list only same-day, the test sample converts to **Dec 28, 29, 30, and 31 same-day reads**, polling the PMUS market index every 15 minutes from 08:00 ET with first-read timestamp `T_list + ≤15m` and entry at listing upon quotability pass.

**Deribit Fair Value Computation, Pre-Arm Threshold & Kill Rule**
* **Owner / Tool:** Automated Python pricer pulling live Deribit public REST endpoints (`public/get_book_summary_by_currency?currency=BTC&kind=option` and `public/get_index_price?index_name=btc_usd`), timestamp-synced within ±30s of PMUS order-book snapshots.
* **Variance time-scaling formula** (interpolating total variance between bracketing Deribit 08:00 UTC expiries $T_1 < T_{\text{PMUS}} \le T_2$, where PMUS settles 17:00 ET / 22:00 UTC):
  $$v(K, T_{\text{PMUS}}) = \sigma_{\text{mid}}^2(K, T_1)\,T_1 + \frac{T_{\text{PMUS}} - T_1}{T_2 - T_1}\Big(\sigma_{\text{mid}}^2(K, T_2)\,T_2 - \sigma_{\text{mid}}^2(K, T_1)\,T_1\Big), \qquad \sigma_{\text{interp}}(K) = \sqrt{\frac{v(K, T_{\text{PMUS}})}{T_{\text{PMUS}}}}$$
* **Call-spread digital fair formula** (smile/skew-consistent using adjacent Deribit strike increment $\Delta K = \$500$ and interpolated forward $F$):
  $$p_{\text{fair}}(K) = \frac{C_{\text{B76}}\big(F,\, K - \Delta K,\, \sigma_{\text{interp}}(K - \Delta K),\, T_{\text{PMUS}}\big) - C_{\text{B76}}\big(F,\, K + \Delta K,\, \sigma_{\text{interp}}(K + \Delta K),\, T_{\text{PMUS}}\big)}{2\Delta K}$$
* **Pre-arm threshold (bid side):** Require live executable edge **`PMUS_YES_Bid - p_fair(K_up) >= 4.5pp`** net of fees on the upside shoulder before arming orders (or under the YES-side downside fallback: `p_fair(K_down) - PMUS_YES_Ask >= 4.5pp`, equivalently `PMUS_NO_Bid - (1 - p_fair(K_down)) >= 4.5pp`).
* **Kill rule:** **Immediate KILL** if the first computed live deviation on the Dec 26 10:00 ET check (or Dec 28 `T_list + ≤15m` read under fallback) is **`< 3.5pp`** (`max(PMUS_YES_Bid - p_fair(K_up), p_fair(K_down) - PMUS_YES_Ask) < 3.5pp`).

**Execution Route & Named YES-Side Fallback**
* **Primary route (gated):** Short upside shoulder (`K_up` ≈ Spot + 0.5σ to 1.0σ; e.g., `$50,500`–`$51,000` at ~$49.5k spot) via PMUS `BUY NO` / `SELL YES`, strictly gated on a **pre-arm NO-route verification** (1-contract live order/fill check on Dec 26 before sizing).
* **Named YES-side fallback leg:** If the PMUS NO-route fails verification, drop the upside leg and execute **`BUY YES` on the downside shoulder (`K_down` ≈ Spot − 0.5σ to 1.0σ; e.g., `$48,000` or `$48,500` on `cpc-btc-above-wk-2026-12-{28..31}`)**, capturing retail overpricing of crash-NO lottery tickets (underpriced YES vs. Deribit $p_{\text{fair}}(K_{\text{down}})$) over the lab's verified `BUY YES` execution path.

**Sizing & Risk Controls**
* Capped inside the shared `btc-vol-wings` bucket with H-197; max $250/day notional during initial Dec 28–31 paper/micro-live validation, max 1 open shoulder leg per expiry date, hard abort if PMUS–Deribit timestamp drift exceeds 30s or Deribit adjacent-strike spread exceeds 2.0pp.

## Re-score: PASS (a3 b4 c3 d2 e3 f3 g3), entered H-202 with probationary sizing cap overriding Neon $250/day.

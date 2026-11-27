===== PROMPT (2026-11-27 Neon role-swap proposals) =====
You are proposing two new prediction-market hypotheses for the Kalshi lab (role-swap experiment: Gemini proposes, Muse red-teams). Propose TWO hypotheses in the step-3 format — each with: mechanism (who misprices and why), Counterparty, Why-it-survives, Economics (expected edge vs fees + spread, dollars at a realistic position size), catalyst within 1-4 weeks, exact leg and side it would trade, hard window end date, verdict bar, sample size. For trade-track pitches also name the pre-arm bar (evidence threshold triggering a same-day thesis draft) and the executability numbers (leg ticker, side, live ask/bid, spread, fee, size at the probationary cap, net edge in cents, execution route). Taker fee = ceil(0.07*C*P*(1-P)) per contract; probationary cap = max loss max(2.5% of venue book, $2.50).

CONTEXT (today, Fri 2026-11-27): Funnel 121 entries → 113 TESTING → 89 closed → 10 CONFIRMED → 5 theses → 0 armed → 0 traded; bottleneck theses → armed. Top LIVE families by confirm rate: weather 40%, cross-venue 20%, btc-vol 13%, fed-term-structure 0%, cpi-ladder 0%, print-response 0%. Dead families (do not revive without new regime evidence): sums/adding-up, definitional identities, attention, level gaps as a level trade, lottery tails/longshot bias, sportsbook-consensus level gaps, flow triggers, quoting/liquidity pools, CPI headline-core wedge, fundamentals (fundraising), weather warmth bias as a trade, cross-venue gaps without a settlement screen, weather ladder width vs model-average, cross-venue drift gaps.

UNTESTED GENERALIZATION SLOTS (mechanisms.md — pitch from these before inventing a new mechanism): M-05 Fed term-structure lag — Dec→Jan on the Nov 13 PPI print and Dec→Jan-Mar on the Nov 18 FOMC minutes (both untested; H-114 covers the Nov 25 PCE + Dec 4 payrolls prints, not these two events — a RETROSPECTIVE backfill is possible via the intraday-ZQ source S-076 and the Fed trade tape S-063); M-09 BTC IV-sensitivity — clean IV-rise days WITHOUT a spot move (H-110 covers IV rises with |spot| <2.5%, but the pure no-move case |spot| <0.5% is untested); M-03 BTC weekend compression — other expiries (the 5-day ladder weekend split was REJECTED Nov 24 on both assets; the daily-ladder weekend question is H-078 INCONCLUSIVE / H-120 QUEUED for Nov 28-29 — do not duplicate either); M-02 CPI component→headline — TODAY'S triage already entered a validation test of the Dec-opening component anchor (H-125/H-126 are today's winners; do not duplicate the Dec-opening component pitch).

ANOMALY SCREEN (today): 2 FLAGs, both already adjudicated — c_btc_5day -73.7% vs bar -20% (H-076, adjudicated by H-087 INCONCLUSIVE) and d_fed_beta 0.67 vs bar 1.0 (H-071, closed). 4 NOTEs: e_btc_tail_5day 27.04c (H-076), e_btc_tail_daily 6.93c (H-072), c_btc_weekend 10.42% (H-078), f_race_seats -4.91c (H-069). Cross-venue quiet — max net edge -2c, no FLAG ≥5c. Do not draft from the adjudicated FLAGs; a NOTE is a watch item only if it moves.

TODAY'S NEW ENTRIES (do not duplicate): H-125 cold-trigger below-bracket YES (weather trade-track — BUY YES the below-bracket on H-117 cold-trigger days; CHI B43.5 7/8 today); H-126 quiet-day tail-dev fade panel (btc-vol validation — adjudicates H-095). Live coverage: payrolls Dec 4 (H-090/H-098/H-096/H-109/H-114/H-118), FOMC Dec 8-9 (H-123), Nov CPI Dec 10 (H-081/H-088/H-092), H-120 weekend Nov 28-29, H-105 whiplash (1 qualifying day of 20), H-119 modal fade (build done today).

LAST 3 DAYS' TRIAGE LOSERS (do not recycle): Nov 24 — ETH 5-day level test; 5-day crash-day tail fade; Dec CPI center-leg fade (T-018-tainted). Nov 25 — ETH daily ladder clean-day IV-response; Jan/Mar H26 tail legs vs ZQ buckets; NFL Thanksgiving in-game injury repricing lag. Nov 26 — Dec CPI cross-venue pair; Nov PPI → Jan H25 (redundant H-082 roll); 5-day ladder last-day tail fade (horizon-mismatch error). Today — jobs-week ISM/ADP print-response on Jan H25 (ranked 5th, not entered); Dec CPI component anchor (ranked 3rd, not entered); Trenton low-ladder mechanism test (ranked 4th, not entered).

ZQ benchmark = Nov 25 last_good close (Thanksgiving, no Nov 26 session): Dec hike 97.0%, Jan fair 60.4%, Mar fair 60.2%. Fed legs today: Dec H25 93/94 mid 93.5, Jan H25 56/57 mid 56.5, Mar H25 52/53 mid 52.5, Jan H0 40/41, Jan H26 2/3, Mar H0 44/45, Mar H26 stub (ask-only 3). BTC index $60,123, Deribit ATM IV 40.39%. Nov CPI ladder mu -0.14%, T0.1 2.0c vs fair 6.6c, T0.0 7.5c vs fair 30.5c.

Propose TWO hypotheses. Prefer trade-track with a recurring trigger or a dated catalyst within 14 days. Presume the market is right and any apparent dislocation is our model error until the design separates the two. Do not propose anything in the dead list, and do not restate a live or dead ledger entry.

===== RESPONSE =====
Here are two **backfill-gated trade-track** proposals drawn directly from the two open generalization slots in `mechanisms.md` (**M-05** and **M-09**). Both are designed to break the `5 theses → 0 armed` bottleneck with dated catalysts inside 14 days, while closing cleanly on Dec 1 (at zero capital risk) if their immediate retrospective backfills fail to separate true repricing lag from model error.

---

### Proposal 1: Fed Term-Structure Lag — Nov 13 PPI & Nov 18 FOMC Minutes Backfill → Dec 10 CPI `Jan → Mar` Trade-Track (`M-05`, trade-track)

* **Mechanism (who misprices and why — and separation from model error):**
  * On Tier-1 macro releases and FOMC minutes, CME Fed Funds futures (`ZQ`) reprice the full rate path within seconds. On Kalshi, generalist event-market makers and retail participants focus updates on the **front meeting** (`Dec` before Dec 9; `Jan` once Dec resolves on Dec 9) while updating the **adjacent back-month hike contract** (`Jan H25` pre-Dec 9; `Mar H25` post-Dec 9) with a 10-minute to 4-hour lag.
  * **Separating lag from model error & `H-071` (`d_fed_beta = 0.67`):** Today's static level wedges (`Dec H25` 93.5 vs ZQ 97.0; `Jan H25` 56.5 vs 60.4; `Mar H25` 52.5 vs 60.2) are presumed to be **model error / structural basis** (ZQ month-averaging, `H26` tail mass of 2–3c, path-reversal optionality) and are **never traded as a level gap**. Instead, we test **two-window intraday first-differences**:
    1. *Shock window (`T-5m → T+10m`):* $\Delta P_{\text{ZQ,back}}$ vs $\Delta P_{\text{Kalshi,back}}$.
    2. *Convergence window (`T+10m → T+4h`):* Excess catch-up $C_{\text{lag}} = \text{sign}(\Delta P_{\text{ZQ,back}}^{\text{shock}})\cdot\big[\Delta P_{\text{Kalshi,back}}(10\text{m}\to 4\text{h}) - \hat{\beta}\cdot\Delta P_{\text{ZQ,back}}(10\text{m}\to 4\text{h})\big]$.
    * A permanent low beta (`H-071`) yields $C_{\text{lag}} \approx 0$ (no catch-up). Only genuine `M-05` lag produces $C_{\text{lag}} > 0$ alongside actual stale-price tape prints in `S-063` (ruling out empty/ghost books).
* **Counterparty:** Slow-updating Kalshi Fed-series market makers and resting retail limit orders left stale on out-month cumulative hike books while attention concentrates on the front meeting and headline release.
* **Why it survives:** Kalshi Fed books have modest retail notional and ~1.75c/contract taker fees near 50c; CME rates HFTs cannot justify dedicated cross-venue latency infrastructure for capped retail binary books, leaving a recurring multi-minute-to-multi-hour repricing gap on back-end meetings after large macro shocks.
* **Catalyst (within 1–4 weeks):**
  * *Stage 1 (Backfill gate, Nov 27 – Dec 1):* Immediate retrospective test of the two untested `M-05` events — **Nov 13 PPI** (`Dec→Jan`) and **Nov 18 FOMC minutes** (`Dec→Jan`, `Dec→Mar`) — using `S-076` (intraday ZQ) and `S-063` (Kalshi Fed trade tape). Zero overlap with `H-114` (Nov 25 PCE / Dec 4 payrolls).
  * *Stage 2 (Live dated catalyst, 13 days out):* **Thu 2026-12-10, 8:30 AM ET — Nov CPI**, the first Tier-1 macro print after the Dec 8–9 FOMC resolves the Dec contract, promoting `Jan H25` to front month and `Mar H25` to the adjacent back leg (distinct from `H-123` FOMC, `H-081/H-088/H-092` CPI-ladder legs, and the Nov 26 PPI→Jan `H-082` loser).
* **Exact leg and side:**
  * Primary live leg: **Mar H25** (currently `52/53`, mid `52.5`).
  * Conditional directional entry at `T+10m` post-Dec 10 CPI **only if** `|ΔP_ZQ_Mar(T-5m → T+10m)| ≥ 6.0c`, `Mar H25` has captured `≤ 40%` of its ZQ-implied shift (leaving residual lag `≥ 6.0c`), and live spread `≤ 2c`:
    * **BUY YES `Mar H25`** on a hawkish shock (`ΔP_ZQ_Mar ≥ +6.0c`).
    * **BUY NO `Mar H25`** on a dovish shock (`ΔP_ZQ_Mar ≤ -6.0c`).
    * *(Stand-down guard: if Dec 8–9 FOMC pushes `Mar H25` outside `[20c, 80c]`, switch to the active near-50c Mar hike/hold leg or stand down.)*
* **Economics (expected edge vs fees + spread; realistic sizing):**
  * Conditional on trigger firing (expected residual lag `~7.5c`, capturing `70–80%` convergence = **+5.5c to +6.0c** mid move by `T+4h`):
    * *Primary route (taker entry at ask, resting-limit maker exit at target within `T+4h`):* Entry taker fee = **1.75c**, spread cost = **0–1.0c** (entering at ask, exiting passively at converged offer/target; 0c maker fee, or 0.5c if maker-fee tier applies) → total friction **1.75c–2.75c**. On +6.0c convergence (`53c → 59c` offer fill): **+3.25c to +4.25c net/contract**.
    * *Stress-test route (taker entry + forced taker exit at `T+4h` if unfilled):* Entry fee `1.75c` + exit fee `1.75c` + `1.0c` spread = **4.50c round-trip friction**. Requires `≥ 6.0c` mid shift (`53c → 59/60`, sell at `59c`) for **+1.50c net/contract**; hence the strict `≥ 6.0c` residual-lag trigger.
  * *Dollar P&L:* At probationary cap (`4` contracts YES / `$2.19` risk): **+$0.13 to +$0.17** expected per trigger (taker-maker). At realistic scaled post-probation size (`200` contracts / `~$109.50` risk): **+$6.50 to +$8.50** per trigger (`+$3.00` under worst-case taker-taker).
* **Executability numbers (live quotes as of Fri 2026-11-27):**
  * **Leg ticker:** `Mar H25` (Fed March 2027/2026 +25bp cumulative hike contract — exact live Mar H25 book; front reference `Jan H25` `56/57`)
  * **Side:** Conditional `BUY YES` (hawkish) or `BUY NO` (dovish); numbers below shown for `BUY YES` (`BUY NO` at `48c` ask = `5` contracts, `$2.40` + `$0.09` fee = `$2.49 ≤ $2.50`)
  * **Live bid / ask:** `52c / 53c` (mid `52.5c`)
  * **Spread:** `1c` (live entry gate: `≤ 2c` at `T+10m`)
  * **Taker fee:** `ceil(0.07 × 4 × 0.53 × 0.47) = $0.07` = **1.75c/contract** entry (`$0.07` exit if forced taker)
  * **Size at probationary cap (`max(2.5% book, $2.50)` = `$2.50` floor):** **4 contracts** (`4 × $0.53 = $2.12` max loss + `$0.07` entry fee = **$2.19 ≤ $2.50**; 5 contracts = `$2.65`, exceeds cap)
  * **Net edge:** **+3.25c to +4.25c/contract** (primary taker-in / passive-exit route); **+1.50c/contract** (taker-taker stress case on +6.0c shift)
  * **Execution route:** Taker limit order at live ask (`T+10m`, spread `≤ 2c`) → immediately post resting exit offer at `entry + 6c` (or `entry + 0.75 × residual_lag`) → cancel/cross at `T+4h` time-stop if unfilled.
* **Pre-arm bar (triggers same-day thesis draft by Tue 2026-12-01):**
  * Across the 3 untested backfill event-legs (`Nov 13 PPI Dec→Jan`, `Nov 18 Minutes Dec→Jan`, `Nov 18 Minutes Dec→Mar`):
    1. `≥ 2 of 3` legs exhibit `|ΔP_ZQ| ≥ 4.0c` by `T+10m` with Kalshi pass-through `≤ 50%`;
    2. Excess convergence `C_lag ≥ +4.0c` (`T+10m → T+4h`) on `≥ 2 of 3` legs with mean `C_lag ≥ +4.5c` (separating lag from `H-071` static low-beta);
    3. `S-063` trade-tape confirms executable prints/quotes in `T+5m → T+15m` at effective spread `≤ 2c`.
* **Sample size:** `N = 3` targeted backfill event-legs (plus any additional `|ΔZQ| ≥ 4c` Nov intraday shocks in `S-076`/`S-063` reported separately) + `N = 1` live forward catalyst (Dec 10 CPI `Jan→Mar`).
* **Hard window end date:** **Tue 2026-12-01** (Stage 1 backfill gate; auto-reject if failed) / **Fri 2026-12-11** (Stage 2 live 24h post-CPI window).
* **Verdict bar:**
  * *CONFIRM:* Stage 1 pre-arm bar passes AND Dec 10 CPI triggers with realized net edge `≥ +2.0c/contract` (`C_lag ≥ +4.5c`).
  * *INCONCLUSIVE:* Stage 1 passes, but Dec 10 CPI produces `|ΔP_ZQ_Mar| < 6.0c` (no qualifying shock — roll armed thesis to next Tier-1 macro print).
  * *REJECT:* Stage 1 fails pre-arm bar (closes Dec 1, $0 risked), OR Dec 10 triggers and fails spread gate (`> 2c`) or yields `C_lag < +2.0c` / negative net P&L.

---

### Proposal 2: BTC Daily Ladder Pure-Vega IV-Rise — Delta-Neutral `±1σ` Wing Pair on Clean No-Move Windows (`|Δspot| < 0.5%`) (`M-09`, trade-track)

* **Mechanism (who misprices and why — and separation from model error):**
  * Digital option vega ($\partial \Phi(d_2)/\partial \sigma = -\phi(d_2)d_1/\sigma$) is maximized at `|z| = 1.0` (`±1σ` OTM strikes). At today's BTC `$60,123` and Deribit ATM IV `40.39%` (`1-day 1σ = 2.114% = $1,271`), a **+6 to +8 vol pt** jump in short-dated (1D–2D) Deribit IV increases the combined fair probability of finishing outside `±1σ` by **+6.5c to +8.7c** (+3.25c to +4.35c per wing).
  * Why `|Δspot| < 0.5%` is structurally untested vs `H-110` (`|Δspot| < 2.5%`): At `40.4%` IV, a `2.5%` spot move is **1.18σ**, injecting 25–35c of delta noise that overwhelms a 3–4c vega signal. Restricting to `|Δspot| < 0.5%` (`≤ 0.24σ`) **and** trading a symmetric **`+1σ YES` + `-1σ NO`** binary strangle cancels first-order delta to **zero** (with positive gamma!), cleanly isolating pure vega.
  * **Separating lag from model error & `e_btc_tail_daily = 6.93c` (`H-072`/`H-126`):** Because Kalshi daily tails can trade structurally rich to flat-vol Gaussian BS (due to retail longshot demand or Gaussian kurtosis error), we enforce **three guards**:
    1. *Smile- and horizon-matched benchmark:* Price `±1σ` wings off **Deribit 1D–2D strike-matched IV / tight call-put digital spreads** (avoiding both flat-BS kurtosis bias and the Nov 26 horizon-mismatch error).
    2. *Vega pass-through ratio:* Measure $\beta_{\text{IV}} = \Delta\sigma_{\text{Kalshi,}\pm 1\sigma} / \Delta\sigma_{\text{Deribit,1D}}$ on clean `|Δspot| < 0.5%` windows (excluding Sun→Mon weekend rolls so `M-09` never confounds `M-03`/`H-078`/`H-120`).
    3. *Strict post-shock level gate:* Trade **only** if combined post-shock Kalshi asks sit **≥ 5.0c below** Deribit smile-adjusted combined fair (`Fair_pair - Ask_pair ≥ 5.0c`), ensuring we never buy into `e_btc_tail_daily` baseline richness.
* **Counterparty:** Spot-anchored Kalshi `KXBTCD` retail sellers and passive ladder market makers who update quotes on spot ticks (`ΔS`) rather than live 1D Deribit options surface shifts (`Δσ_1D`), especially when scheduled macro event-variance rolls into the 24-hour expiry window while spot sits quiet.
* **Why it survives:** Pricing 1D digital wings accurately requires real-time Deribit short-dated vol-surface ingestion, butterfly/smile adjustment, and event-variance calendar modeling — infrastructure that marginal Kalshi daily-ladder MMs do not run on low-cap retail strikes, while retail traders rarely check 1D Deribit IV when BTC spot is unchanged.
* **Catalyst (within 1–4 weeks — dated + recurring):**
  * *Stage 1 (Backfill gate, Nov 27 – Dec 1):* Re-slice the existing BTC daily ladder + Deribit 1D/nearest-expiry IV archive (from `H-110`) to `|Δspot| < 0.5%`, `ΔIV_1D ≥ +5.0 vol pts` (excluding Sun→Mon rolls).
  * *Stage 2 (Live dated + recurring triggers, Dec 2 – Dec 15):* **Three scheduled Tier-1 macro event-vol roll-ins into the 24h expiry window inside 14 days** — **Dec 3→4 (Payrolls)**, **Dec 8→9 (FOMC)**, and **Dec 9→10 (Nov CPI)** — when 1D Deribit IV routinely steps up +6 to +12 vol pts independent of spot direction, plus any spontaneous weekday 6h–24h clean IV jump (`ΔIV_1D ≥ +5.0 vol pts`, `|Δspot| < 0.5%`).
* **Exact leg and side:**
  * **Symmetric `±1σ` binary strangle on `KXBTCD` (next-day 5:00 PM ET expiry), held to expiry** (zero exit spread, zero exit fee):
    * Leg A: **BUY YES** on the nearest `+1σ` strike (at `$60,123` / `40.39%` IV → `$61,250` or `$61,500`, e.g., `KXBTCD-[YYMMDD]17-T61250`).
    * Leg B: **BUY NO** on the nearest `-1σ` strike (`$58,750` or `$59,000`, e.g., `KXBTCD-[YYMMDD]17-T58750`, paying $1 if BTC finishes `< $58,750`).
* **Economics (expected edge vs fees + spread; realistic sizing):**
  * Pre-shock BS fair at `40.39%` IV: `15.7c` per wing (`31.5c` pair). After a `+7 vol pt` clean 1D IV jump (`47.4%` IV): fair rises to `19.55c` per wing (`39.1c` pair, `+7.6c` shift).
  * Entering stale `15/17` wing books (combined ask `34.0c`, already absorbing full ask prices) and **holding ≤24h to 5:00 PM ET settlement** eliminates exit spread and exit fees entirely:
    * Gross edge above asks = `39.1c - 34.0c` = **+5.1c/pair**.
    * Total taker fees = `1.0c` per leg = **2.0c/pair** (`0c` settlement fee).
    * **Net EV = +3.1c/pair** (`+1.55c/contract`, **+8.6% EV on risk in ≤24h**).
  * *Dollar P&L:* At probationary cap (`6` pairs / `12` contracts / `$2.16` risk): **+$0.19** expected per trigger. At realistic post-probation size (`250` pairs / `$90` max loss): **+$7.75** per trigger (`+$23` to `+$39` across 3–5 monthly triggers).
* **Executability numbers (illustrative BS-anchored book — live `KXBTCD` quotes not in today's briefing; `[LIVE BOOK PULL REQUIRED AT PRE-ARM]`):**
  * **Leg tickers:** `KXBTCD-[YYMMDD]17-T61250` (`+1σ` YES) + `KXBTCD-[YYMMDD]17-T58750` (`-1σ` NO) — dynamically rolled to nearest `±1σ` (`S × e^{±σ_1d}`) on trigger day
  * **Side:** `BUY YES` (`+1σ`) + `BUY NO` (`-1σ`)
  * **Live bid / ask:** `[LIVE BOOK PULL REQUIRED]` — BS-anchored reference: `15c / 17c` per wing (`34c` combined ask; hard entry gate: wing spread `≤ 3c` and `Deribit_smile_fair_pair - Ask_pair ≥ 5.0c`)
  * **Spread:** Assumed `2c` per wing (absorbed directly in ask price; `0c` exit spread via hold-to-expiry)
  * **Taker fee:** `ceil(0.07 × 6 × 0.17 × 0.83) = $0.06` per leg = **1.00c/contract** (**2.00c/pair** total; `0c` exit fee)
  * **Size at probationary cap (`
---EXIT:0---
===== STDERR =====
truncated response: finishReasons=['MAX_TOKENS'] usage={'promptTokenCount': 1607, 'candidatesTokenCount': 4787, 'totalTokenCount': 34375, 'promptTokensDetails': [{'modality': 'TEXT', 'tokenCount': 1607}], 'candidatesTokensDetails': [{'modality': 'TEXT', 'tokenCount': 4787}], 'thoughtsTokenCount': 27981, 'serviceTier': 'standard'} extras={}

===== REVISE PROMPT (Proposal 2 completion) =====
REVISE the proposal below (it arrived TRUNCATED mid-sentence in its executability section — finishReason MAX_TOKENS). Complete ONLY the missing parts; do not rewrite what already arrived. Keep your answer SHORT (under 800 words) so it fits.

PROPOSAL AS RECEIVED (Proposal 2: BTC Daily Ladder Pure-Vega IV-Rise — Delta-Neutral ±1σ Wing Pair on Clean No-Move Windows, |Δspot| < 0.5%, M-09, trade-track):
- Mechanism: digital vega maximized at |z|=1.0 (±1σ OTM strikes). At BTC $60,123 / Deribit ATM IV 40.39% (1-day 1σ = 2.114% = $1,271), a +6 to +8 vol pt jump in 1D-2D Deribit IV lifts the combined fair probability of finishing outside ±1σ by +6.5c to +8.7c (+3.25c to +4.35c per wing). Restricting to |Δspot| < 0.5% (≤0.24σ) AND trading a symmetric +1σ YES + -1σ NO binary strangle cancels first-order delta to zero, isolating pure vega. Guards: (1) smile- and horizon-matched benchmark (Deribit 1D-2D strike-matched IV / tight call-put digital spreads); (2) vega pass-through ratio β_IV = Δσ_Kalshi,±1σ / Δσ_Deribit,1D on clean |Δspot| < 0.5% windows (excluding Sun→Mon rolls); (3) strict post-shock level gate: trade only if combined post-shock Kalshi asks sit ≥5.0c below Deribit smile-adjusted combined fair. Counterparty: spot-anchored Kalshi KXBTCD retail sellers and passive ladder MMs who update on spot ticks, not live 1D Deribit IV shifts. Why it survives: pricing 1D digital wings needs real-time Deribit short-dated vol-surface ingestion + smile adjustment + event-variance calendar modeling — infrastructure marginal Kalshi MMs do not run. Catalyst: Stage 1 backfill gate Nov 27-Dec 1 (re-slice H-110 archive to |Δspot| < 0.5%, ΔIV_1D ≥ +5.0 vol pts, excluding Sun→Mon rolls); Stage 2 live triggers Dec 2-15: three scheduled Tier-1 macro event-vol roll-ins (Dec 3→4 Payrolls, Dec 8→9 FOMC, Dec 9→10 Nov CPI) + any spontaneous weekday 6h-24h clean IV jump (ΔIV_1D ≥ +5.0 vol pts, |Δspot| < 0.5%). Exact legs: BUY YES nearest +1σ strike (e.g. KXBTCD-[YYMMDD]17-T61250) + BUY NO nearest -1σ strike (e.g. T58750), held to 5:00 PM ET expiry. Economics: pre-shock BS fair 15.7c/wing (31.5c pair); after +7 vol pt IV jump fair 19.55c/wing (39.1c pair, +7.6c shift). Entering stale 15/17 wing books (combined ask 34.0c), holding to settlement: gross edge +5.1c/pair, taker fees 2.0c/pair, net EV +3.1c/pair (+1.55c/contract). At probationary cap (6 pairs / 12 contracts / $2.16 risk): +$0.19 expected per trigger. Executability (BS-anchored, live book pull required at pre-arm): legs as above; live bid/ask NOT YET PULLED — reference 15c/17c per wing (34c combined ask; hard entry gate: wing spread ≤3c and Deribit_smile_fair_pair - Ask_pair ≥ 5.0c); spread assumed 2c/wing; taker fee 1.00c/contract (2.00c/pair); size at probationary cap: [TRUNCATED HERE].

REPAIR LIST (each repair: PROBLEM / FIX / VERIFY):
1. PROBLEM: Executability numbers are BS-anchored illustrations, not live quotes — the entry cannot pass the executability-first gates without a live book. FIX: state the exact live-book pull that must run before any entry (which tickers, which read time) and restate the size/net-edge numbers as CONDITIONAL on that pull (do not present 15/17 as executable). VERIFY: name the script/read that produces the live quotes.
2. PROBLEM: The event-vol roll-in triggers (Dec 3→4, Dec 8→9, Dec 9→10) happen OVERNIGHT, but the KXBTCD daily ladder lists in the morning — the proposal never says WHEN the strangle is entered relative to the roll-in. FIX: state the entry timing precisely (e.g. at the morning listing read if the overnight IV step-up is already in the ladder's opening sigma, or intraday if the jump happens during the session) and which case each of the three dated triggers falls into. VERIFY: the backfill gate must score the roll-in case separately from the intraday-jump case.
3. PROBLEM: Missing required pitch elements — no pre-arm bar, no sample size, no hard window end date, no verdict bar. FIX: add all four, with numbers (pre-arm bar: the evidence threshold triggering a same-day thesis draft; sample size: number of triggers; hard window end date; verdict bar: CONFIRM/REJECT thresholds on β_IV and realized net edge). VERIFY: each element is present with a number.

Return ONLY the completed executability section (with the live-book pull specified), the entry-timing clarification, and the four missing elements. Do not restate the mechanism or economics.

===== REVISE RESPONSE =====
### Completed Executability Section (Continuation from Truncation)

...size at probationary cap: **6 pairs (12 contracts total)** — **STRICTLY CONDITIONAL** on passing the pre-entry live-book pull below. The 15c/17c wing quotes (34c combined ask, $2.16 max risk, +3.1c/pair net EV) in the economics block are BS-anchored illustrations only and are **not executable quotes**.

* **Required Pre-Entry Live-Book Pull (Executable Gate):** Before any order is placed, run `scripts/kxbtcd_vega_book_pull.py` (calling Kalshi `GET /trade-api/v2/markets/{ticker}/orderbook` + Deribit `public/get_book_summary_by_currency` and `public/get_ticker` for spot and 1D–2D strike-matched IV).
  * **Tickers pulled:** The two `KXBTCD-[YYMMDD]17-T[strike]` contracts nearest `+1σ` (YES leg) and `-1σ` (NO leg) computed from live Deribit spot and 1D IV at read time.
  * **Read times:** `09:05–09:15 ET` for scheduled morning-open roll-ins (or `07:45–08:10 ET` for pre-08:30 ET prints if the ladder is already listed); `T+0 to T+5 min` immediately upon alert firing for intraday IV jumps.
* **Conditional Size & Net-Edge Gates:** Entry at 6 pairs (12 contracts; conditional max outlay `≤ $2.70` including `2.00c/pair` taker fees) is authorized **only if** the live pull confirms all four conditions simultaneously:
  1. `Deribit_smile_fair_pair - Live_Combined_Ask ≥ 5.0c` (implying conditional net EV `≥ +3.0c/pair` / `≥ +1.5c/contract` after `2.00c/pair` taker fees);
  2. Live bid-ask spread `≤ 3.0c` on each wing individually;
  3. Resting ask depth `≥ 6 contracts` within `1.0c` of top-of-book ask on both legs;
  4. Realized `|Δspot| < 0.5%` over the trigger lookback window.

---

### Entry-Timing Clarification (Roll-In vs. Intraday Triggers)

Because `KXBTCD` daily ladders expire at 17:00 ET and open liquidity builds in the morning, triggers split into two distinct entry regimes:

1. **Case A — Overnight Event-Vol Roll-Ins (Listing-Open Entry):** Entered at the **first liquid listing read** after the overnight Deribit 1D IV step-up, provided the opening Kalshi ladder still anchors to pre-event IV and clears the `≥ 5.0c` live-book gate.
   * **Dec 8→9 (FOMC, 14:00 ET release on Dec 9):** **Case A — Morning Listing Read (`09:05–09:30 ET` on Dec 9).** FOMC sits ~5 hours ahead inside the same-day ladder, so the overnight 1D IV jump is already live in Deribit at the morning open.
   * **Dec 3→4 (Payrolls, 08:30 ET on Dec 4) & Dec 9→10 (Nov CPI, 08:30 ET on Dec 10):** **Case A-Pre — Pre-Print Listing Read (`07:45–08:15 ET` on Day T, or Day T-1 post-listing read if the T+1 ladder opens prior afternoon).** Hard cutoff at **`08:20 ET`**; if the target expiry ladder does not list with live two-sided quotes before `08:20 ET`, **skip** (never enter after an 08:30 ET print into post-event vol crush).
2. **Case B — Spontaneous Weekday Clean IV Jumps (Intraday Entry):** Entered **intraday** within `15 min` of a qualifying 6h–24h alert (`ΔIV_1D ≥ +5.0 vol pts`, `|Δspot| < 0.5%`) between **`09:30–15:30 ET`** (hard cutoff `15:30 ET` to preserve `≥ 90 min` to 17:00 ET settlement).

* **Backfill Stratification (Verify):** The Stage 1 backfill gate (Nov 27–Dec 1) must score **Case A (overnight roll-ins at listing open)** and **Case B (intraday IV jumps)** as **separate strata** with independent `β_IV` and net-edge metrics. Only strata passing the pre-arm bar below advance to Stage 2.

---

### Missing Pitch Elements

* **Pre-Arm Bar (Stage 1 → Same-Day Thesis Draft Trigger):** In the Nov 27–Dec 1 H-110 backfill re-slice (`|Δspot| < 0.5%`, `ΔIV_1D ≥ +5.0 vol pts`, excl. Sun→Mon), a stratum arms for Stage 2 only if it shows **`N ≥ 4` historical windows**, median pass-through **`β_IV ≤ 0.65`**, and stale-book edge **`Deribit_smile_fair_pair - Ask_pair ≥ +5.0c`** on **`≥ 60%`** of qualifying windows.
* **Sample Size:** Minimum **`N = 5` live triggers** across Stage 2 (target `5–8` triggers: up to `3` scheduled Tier-1 macro roll-ins + `2–5` spontaneous intraday clean IV jumps; cap `1` strangle entry per expiry date).
* **Hard Window End Date:** **December 15, 17:00 ET** (Stage 1 closes Dec 1 23:59 ET; Stage 2 live window runs Dec 2–Dec 15 and terminates automatically on Dec 15 regardless of trigger count).
* **Verdict Bar:**
  * **CONFIRM:** Across `N ≥ 5` live triggers, median **`β_IV ≤ 0.60`** AND realized mean net edge **`≥ +2.0c/pair`** (`≥ +1.0c/contract` after `2.00c/pair` taker fees) AND live entry edge `≥ +5.0c/pair` on `≥ 70%` of triggers.
  * **REJECT:** Median **`β_IV > 0.75`**, OR realized mean net edge **`< +1.0c/pair`** after fees, OR **`< 3` executable live triggers** pass the live-book gate by Dec 15.
  * *(Intermediate results — `0.60 < β_IV ≤ 0.75`, `+1.0c ≤ net edge < +2.0c/pair`, or `N = 3–4` — score INCONCLUSIVE and hold at probationary cap without scaling.)*
---EXIT:0---
===== STDERR =====

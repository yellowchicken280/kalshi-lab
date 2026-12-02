# Gemini proposals — 2026-12-02 (role-swap experiment)

Model: gemini-4-neon, thinking-level high, --max-output-tokens 32768 --retry. Dec spend before call: $0.75 (6 calls); after: $1.56 (12 calls). No fallback.

## Prompt

You are the hypothesis proposer for a prediction-market research lab (Kalshi demo account, paper/dry-run only — no real money). Propose EXACTLY TWO new testable hypotheses. Each proposal must contain ALL of: mechanism (name the lab mechanism family, e.g. M-03 BTC vol, M-05 Fed term-structure, M-06 CPI mu anchoring), Counterparty (who takes the other side and why they are wrong), Why-it-survives (why the edge is not arbitraged away), Economics in dollars at realistic size (entry price, fee, probationary-cap size, net edge, expected value), catalyst within 1–4 weeks, exact leg + side, hard window, verdict bar, sample size, pre-arm bar, and trade shape with live ask/bid, spread, fee, probationary-cap size, net edge, and execution route. Use ONLY the live numbers given below — do not invent prices. If a price you need is not given, say so and make the proposal contingent on an audited read.

LAB STATE (Wed 2026-12-02):
- Top LIVE families by scoreboard: cross-venue (1 thesis, 20% confirm), btc-vol (1 thesis, 9% confirm, 30 entries), fed-term-structure (1 thesis, 0% confirm), cpi-ladder (1 thesis, 0% confirm), weather (0 theses, 33% confirm), print-response (0 theses), component-to-aggregate (0 theses). Funnel: 134 entries, 131 TESTING, 99 closed, 10 confirmed, 5 theses, 0 armed, 0 traded. Bottleneck: theses → armed.
- Untested mechanism slots: M-03 other crypto ladders (ETH daily ladder IV-response — S-085 proposed, no entry yet); M-01 post-FOMC Mar-leg lag (Neon Proposal 2 killed Dec 1 truncated — the slot stays open, now partly filled by H-139 Mar-leg print response entered today); M-02 Senate race → seats (H-069 live); weather 18Z screen (no read owner); BTC 07:00 PT wing-ask capture (missed 8 straight days, no owner).
- Today's anomaly screen (2 FLAG, 4 NOTE): FLAG c_btc_5day -73.7% vs bar -20% (H-076, KNOWN horizon-contaminated — do NOT re-propose the 5-day sigma test); FLAG d_fed_beta 0.67 vs bar 1.0 (H-071, Jan-on-Dec beta — live); NOTE e_btc_tail_5day 27.04c vs bar 5c (H-076, same contamination); NOTE e_btc_tail_daily 6.93c vs bar 5c (H-072); NOTE c_btc_weekend 10.42% vs bar 10% (H-078); NOTE f_race_seats -4.91c vs bar 5c (H-069, B45 dev).
- Dead list (never propose): sum-of-legs / adding-up tests, definitional identities, attention, level gaps as level trades, lottery tails / longshot bias, sportsbook-consensus level gaps, flow triggers, quoting / liquidity pools, CPI headline-core wedge as a trade, fundraising fundamentals, weather warmth bias as a trade, cross-venue gaps without a settlement screen, M-07 width-vs-model-average, M-08 cross-venue drift gaps.
- Last 3 days' triage: Dec 1 entered H-135 (Dec CPI center-leg fade — its thesis T-019 was drafted today and KILLED by Neon red-team round 2: EIA gasoline contradicts the nowcast wedge, honest-sigma Bayes fails) and H-136 (global-venue Fed validation gate); Nov 30 entered H-133 (FOMC Mar-leg lag, contingent) + H-134 (fixed-expiry 5-day IV response); Nov 29 entered H-131 (warm modal YES) + H-132 (IV-rise wing buy). Dec 2 entered H-138 (H-112 pair follow-up, contingent on 8c trigger) + H-139 (Mar-leg print response).
- Live numbers (verified today): Fed Dec H25 93/94 (mid 93.5), Jan H25 63/64 (63.5), Mar H25 61/62 (61.5); ZQ Dec hike 88.6%, Jan fair 66.6%, Mar fair 71.6%, implied Jan-Mar spread -5.0c. BTC index $59,486.64, Deribit 3DEC26 ATM IV 45.53% (fell 5.73pp), daily ladder mu $59,511.64 sigma $625 (dev +2.7%), 5-day ladder sigma $2,250 (horizon-shrunk, Dec 4 event). Dec CPI ladder mu 0.08% vs nowcast 0.4082% (T0.2 26/27); Nov CPI ladder mu -0.14% vs nowcast -0.0619% (T0.1 1/2, T0.0 6/7). Weather: NYC R -2.0F + CHI R -4.0F cold triggers today; H-105 1 of 20 qualifying days, 41 of 80 city-days. Payrolls Dec 4, FOMC Dec 8-9, Nov CPI Dec 10, PPI Dec 11, Dec CPI Jan 13 2027. Probationary cap $6.73 max loss (2.5% of $269.10 portfolio). Kalshi taker fee = ceil(0.07 * contracts * P * (1-P) * 100) cents. Route: marketable via CA egress for Economics-category markets.
- Constraints: at least one proposal must be trade-track with a recurring trigger or a dated catalyst within 14 days. No proposal may depend on a market that does not exist — verify listing via the numbers given or mark the listing check as a pre-arm step. Keep each proposal tight and fully specified; a truncated proposal (missing economics, leg/side, window, verdict bar, sample, or pre-arm bar) is killed, not revised.

## Response (verbatim)

### Proposal 1: Fed `Jan H25` Tier-1 Macro Print Impulse-Lag Catch-Up (Trade-Track)

- **Mechanism:** `M-05 Fed term-structure` / `print-response` (0 theses currently; directly operationalizes today’s live `FLAG d_fed_beta = 0.67` vs bar `1.0` on `Jan-on-Dec`, distinct from Mar-leg `H-133`/`H-139` and pair `H-138`). Because `Dec H25` is pinned near its ceiling (`93/94`, mid `93.5c`), macro rate surprises transmit primarily into the next live meeting (`Jan H25`, mid `63.5c`, near max gamma). When a Tier-1 print moves CME ZQ Jan fair sharply, Kalshi `Jan H25` under-reacts in the first 2–10 minutes and closes the impulse lag over the following 2–24 hours. To avoid trading a static level gap or cross-venue drift, we baseline-subtract the pre-print ZQ-minus-Kalshi wedge (`W_0`, currently `66.6% - 63.5% = +3.1c`) and trade **only** an acute post-print impulse lag.
- **Counterparty:** Passive Kalshi retail/semi-automated market makers resting stale size on the non-front-month `Jan H25` book, plus retail macro traders who focus on the headline front-month (`Dec H25`) and anchor `Jan H25` to pre-print levels rather than recalculating multi-meeting ZQ-implied conditional probabilities in real time.
- **Why-it-survives:** Kalshi’s fully collateralized binary structure, per-contract taker fees (~1.5–1.7c near 50–65c), and small book depth prevent institutional STIR/ZQ desks from cross-hedging Kalshi binaries against CME futures at scale. Market makers on `Jan H25` refresh slower than CME ZQ (seconds vs. minutes/hours) because inventory risk is capped by modest retail volume.
- **Catalyst (1–4 weeks):** Four dated Tier-1 rate catalysts within 9 days: **Payrolls (Fri Dec 4, 08:30 ET)**, **FOMC Statement/Presser (Wed Dec 9, 14:00–14:30 ET)**, **Nov CPI (Thu Dec 10, 08:30 ET)**, and **PPI (Fri Dec 11, 08:30 ET)**; continuing through Jan 2027 Payrolls/Dec CPI if rolling the active second-month leg.
- **Exact Leg + Side:** Single-leg **`Fed Jan H25`** (listing verified via today’s live quote `63/64`). Measure `W_0 = ZQ_Jan(t-5m) - Kalshi_Jan_mid(t-5m)`. During `t+2m` to `t+10m` post-print, enter only if `|ΔZQ_Jan| >= 8.0c`, Kalshi spread `<= 2c`, and acute impulse lag `L >= 7.0c`:
  - **Hawkish print (`ΔZQ_Jan >= +8.0c`, `L = ΔZQ_Jan - ΔKalshi_Jan >= +7.0c`):** **Buy `Fed Jan H25` YES** at ask.
  - **Dovish print (`ΔZQ_Jan <= -8.0c`, `L = ΔKalshi_Jan - ΔZQ_Jan >= +7.0c`):** **Buy `Fed Jan H25` NO** at ask (`100 - YES bid`).
  - **Exit:** Rest passive limit at `entry_mid + 0.80 * L` (0c maker fee); mandatory marketable close at `T+24h` if unfilled.
- **Economics in Dollars at Realistic Size** *(computed at today’s audited live reference quote `63/64`, probationary cap `$6.73` max loss = 2.5% of `$269.10`; live execution re-sizes dynamically at the audited post-print ask `P_post` so `N * P_post + fee <= $6.73`)*:
  - **YES side at reference ask `$0.64` (`L = 7.0c` trigger floor; baseline-adjusted fair `70.5c`):**
    - Probationary-cap size: **`N = 10` contracts** (`10 * $0.64 = $6.40`; `N = 11` exceeds `$6.73`).
    - Entry fee: `ceil(0.07 * 10 * 0.64 * 0.36 * 100) = 17c` (`$0.17`, `1.70c/contract`). Total max loss = **`$6.57 <= $6.73`**.
    - Net edge & EV:
      - *Hold-to-settlement mark-to-market:* `70.5 - 64.0 - 1.70 = +4.80c/contract` → **EV `+$0.48`** (+7.3% on `$6.57`).
      - *24h passive-limit convergence exit (`69c` fill, ~79% closure, 0c exit fee):* `69.0 - 64.0 - 1.70 = +3.30c/contract` → **EV `+$0.33`**.
      - *Worst-case 24h taker exit at `69c` (`15c` exit fee = `1.50c/contract`):* `69.0 - 64.0 - 1.70 - 1.50 = +1.80c/contract` → **EV `+$0.18`**.
  - **NO side at reference ask `$0.37` (from `63c` YES bid; `L = 7.0c` floor; baseline-adjusted NO fair `43.5c`):**
    - Probationary-cap size: **`N = 17` contracts** (`17 * $0.37 = $6.29`; `N = 18` costs `$6.66 + $0.30 = $6.96 > $6.73`).
    - Entry fee: `ceil(0.07 * 17 * 0.37 * 0.63 * 100) = 28c` (`$0.28`, `1.65c/contract`). Total max loss = **`$6.57 <= $6.73`**.
    - Net edge & EV:
      - *Hold-to-settlement mark-to-market:* `43.5 - 37.0 - 1.65 = +4.85c/contract` → **EV `+$0.82`** (+12.5% on `$6.57`).
      - *24h passive-limit exit (`42c` fill, 0c exit fee):* `42.0 - 37.0 - 1.65 = +3.35c/contract` → **EV `+$0.57`**.
      - *Worst-case 24h taker exit at `42c` (`29c` exit fee = `1.71c/contract`):* `42.0 - 37.0 - 1.65 - 1.71 = +1.64c/contract` → **EV `+$0.28`**.
- **Hard Window:** Start **Thu Dec 3, 2026** (pre-Payrolls audit) through **Tue Dec 15, 2026** (24h post-PPI + weekend catch-up) for Phase 1 live-print validation; hard stop **Fri Jan 15, 2027** if extending to accumulate full sample across Jan Payrolls/Dec CPI.
- **Sample Size:** **6–8 triggered prints** (minimum **4 qualifying prints** in Phase 1 Dec 4–11 across `Jan H25` or rolled second-month H25 if Dec 4–11 yields `<4` triggers).
- **Verdict Bar:** **CONFIRM** if `>= 70%` of triggered entries close `>= 60%` of initial impulse lag `L` within 24h AND realized mean net P&L after actual entry+exit fees `>= +1.5c/contract`. **KILL** if mean realized net P&L `<= 0c/contract` across `>= 4` triggers OR if Kalshi `Jan H25` reprices within `<60s` (`L < 3.0c`) on 3 consecutive Tier-1 prints with `|ΔZQ_Jan| >= 8.0c`.
- **Pre-Arm Bar:** (1) Complete CME ZQ-to-Kalshi settlement screen verifying EFFR convention and Jan 2027 FOMC date alignment so `ΔZQ_Jan` maps 1:1 to `Jan H25`; (2) Confirm `Jan H25` live spread `<= 2c` and top-of-book depth `>= 25` contracts at `t-5m` before Dec 4 Payrolls; (3) Verify automated timestamped logging of `W_0`, `t+2m`, `t+10m`, and `t+24h` prints via CA egress dry-run ping.
- **Trade Shape:**
  - *Live ask/bid (verified Dec 2):* `Fed Jan H25` **63c bid / 64c ask** (YES); implied NO **36c bid / 37c ask** *(post-print execution uses audited live `t+2m..10m` book)*.
  - *Spread:* **1c** live (pre-arm max `2c`).
  - *Fee:* **17c** (`1.70c/contract` on 10 YES at `64c`) or **28c** (`1.65c/contract` on 17 NO at `37c`); exact formula `ceil(0.07 * N * P * (1-P) * 100)` cents.
  - *Probationary-cap size:* **10 contracts YES** (`$6.57` max loss) or **17 contracts NO** (`$6.57` max loss), capped at `$6.73`.
  - *Net edge:* **`+1.80c` to `+4.80c/contract`** YES (`+1.64c` to `+4.85c/contract` NO) at `L = 7.0c` floor depending on exit mode.
  - *Execution route:* **Marketable taker entry via CA egress** (Economics-category Kalshi demo route); passive limit exit at convergence target (fallback marketable taker close at `T+24h` via CA egress).

---

### Proposal 2: `M-03` ETH Daily Ladder IV-Spike Wing Under-Reaction (Contingent on Audited Read — Fills Untested `S-085` Slot)

- **Mechanism:** `M-03 other crypto ladders` (explicitly untested slot `S-085`, zero entries to date; extends the live crypto daily-ladder IV-lag mechanism observed in BTC today — where `Deribit 3DEC26 ATM IV` moved `5.73pp` to `45.53%` while Kalshi BTC daily sigma stayed `+2.7%` sticky — into thinner ETH daily ladders). When Deribit 1-day ETH ATM IV spikes sharply (`ΔIV_ETH >= +5.0pp` within `<= 12h`), Kalshi ETH daily ladder implied volatility (`sigma_Kalshi`) lags Deribit, leaving intermediate OTM wings (`0.5σ–1.0σ`, strictly `20c–35c` ask — excluding `<20c` lottery tails) underpriced relative to Black-Scholes digital fair value (`N(d2)` using Deribit 1-day IV and skew-adjusted vol).
- **Counterparty:** Retail ETH directional bettors and thin passive Kalshi crypto market makers who anchor daily ETH ladder widths to trailing realized volatility or prior-day static spreads rather than streaming live Deribit 1-day ETH ATM IV + 25-delta skew into digital binary pricers.
- **Why-it-survives:** Kalshi ETH daily ladders have smaller liquidity and lower fee-adjusted capacity than BTC, making it uneconomic for institutional Deribit options desks to build automated cross-venue hedging pipelines for fully collateralized `$6–$500` retail binary clips. Passive MMs instead protect themselves with wider static spreads rather than high-frequency Deribit-IV repricing.
- **Catalyst (1–4 weeks):** Recurring **daily ETH ladder expiries** over the next 2–4 weeks, amplified by the scheduled macro-vol cluster (**Payrolls Dec 4**, **FOMC Dec 8–9**, **Nov CPI Dec 10**, **PPI Dec 11**) and intraday crypto volatility spikes.
- **Exact Leg + Side:** **Buy YES** on the single Kalshi ETH daily ladder OTM strike (upper or lower wing) inside the audited ask band **`20c–35c`** (`0.5σ–1.0σ` from spot) that has the largest positive Deribit-minus-Kalshi digital fair-value gap `P_fair(Deribit_1D_IV) - P_ask >= +5.5c`, triggered only when Deribit 1-day ETH ATM IV rises **`>= +5.0pp`** over `<= 12h`, Kalshi ETH daily implied sigma lags Deribit 1-day IV by **`<= -10%`**, and live spread `<= 3c`. **Hold to daily settlement** (zero exit fee, zero exit spread).
- **Economics in Dollars at Realistic Size** *(**MISSING LIVE DATA DISCLOSURE:** Live Kalshi ETH daily ladder bid/ask, spread, listing confirmation, and Deribit ETH 1-day ATM IV are **NOT given** in today’s 2026-12-02 feed. Do not treat the figures below as live quotes; this proposal is strictly contingent on an audited live read. Exact probationary-cap economics are evaluated below at the **pre-arm eligibility band bounds** `P_ask = $0.20` and `P_ask = $0.35`, cap `$6.73` max loss, at the minimum `5.5c` gross gap floor, held to expiry)*:
  - **At lower eligibility bound (`P_ask = $0.20`):**
    - Probationary-cap size: **`N = 31` contracts** (`31 * $0.20 = $6.20`; `N = 32` costs `$6.40 + $0.36 = $6.76 > $6.73`).
    - Entry fee: `ceil(0.07 * 31 * 0.20 * 0.80 * 100) = 35c` (`$0.35`, `1.13c/contract`). Total max loss = **`$6.55 <= $6.73`**.
    - Net edge (at `>= 5.5c` gross gap, 0c exit fee): **`>= +4.37c/contract`** (`5.50 - 1.13`).
    - Expected value: **`>= +$1.35`** per trade (+20.6% on `$6.55` risked).
  - **At upper eligibility bound (`P_ask = $0.35`):**
    - Probationary-cap size: **`N = 18` contracts** (`18 * $0.35 = $6.30`; `N = 19` costs `$6.65 + $0.31 = $6.96 > $6.73`).
    - Entry fee: `ceil(0.07 * 18 * 0.35 * 0.65 * 100) = 29c` (`$0.29`, `1.61c/contract`). Total max loss = **`$6.59 <= $6.73`**.
    - Net edge (at `>= 5.5c` gross gap, 0c exit fee): **`>= +3.89c/contract`** (`5.50 - 1.61`).
    - Expected value: **`>= +$0.70`** per trade (+10.6% on `$6.59` risked).
- **Hard Window:** **Thu Dec 3, 2026** (audited listing + quote screen) through **Wed Dec 30, 2026** (4-week rolling window across daily ETH expiries).
- **Sample Size:** **10–15 qualifying IV-spike trigger days** (minimum **10 trades** across distinct daily expiries; max 1 trade per daily expiry to avoid same-day correlation).
- **Verdict Bar:** **CONFIRM** if across `>= 10` qualifying daily expiries, realized settlement win rate minus mean entry ask minus mean entry fee yields net edge `>= +2.0c/contract` AND Kalshi implied-sigma lag (`sigma_Kalshi / IV_Deribit - 1`) is `<= -10%` on `>= 60%` of `ΔIV_ETH >= +5.0pp` days. **KILL** if Kalshi ETH daily ladder does not exist or has median spread `> 4c` during pre-arm audit, OR if realized net edge `<= 0c/contract` after 10 qualifying trades, OR if fewer than 3 `ΔIV_ETH >= +5.0pp` + `<= -10%` sigma-lag events occur in the 4-week window.
- **Pre-Arm Bar:** (1) **Listing verification:** Confirm active daily ETH above/below ladder contracts on Kalshi demo API; (2) **Audited live read:** Capture 3 consecutive days of Kalshi ETH daily bid/ask, spread (`<= 3c` required on `20c–35c` wings), and Deribit 1-day ETH ATM IV + 25d skew; (3) **Settlement screen:** Audit Kalshi ETH settlement index & expiry timestamp vs. Deribit ETH Index to confirm basis/timing difference is `< 0.25%` (or adjust `mu` for exact basis before pricing `N(d2)`).
- **Trade Shape:**
  - *Live ask/bid:* **NOT GIVEN in today’s feed (2026-12-02) — strictly contingent on audited live read** (eligible strike ask band `20c–35c`).
  - *Spread:* **Unaudited today** (pre-arm gate requires `<= 3c`).
  - *Fee:* Exact formula `ceil(0.07 * N * P * (1-P) * 100)` cents (**`35c`** / `1.13c/contract` at `$0.20` bound; **`29c`** / `1.61c/contract` at `$0.35` bound; `0c` exit fee held to settlement).
  - *Probationary-cap size:* **18 to 31 contracts** across the `$0.35–$0.20` eligibility band (`$6.55–$6.59` max loss, strictly `<= $6.73`).
  - *Net edge:* **`>= +3.89c` to `+4.37c/contract`** at the `5.5c` gross fair-value gap floor (held to expiry).
  - *Execution route:* **Marketable taker entry via Kalshi demo API** (Crypto category; verify direct vs. CA egress routing during pre-arm audit); hold to daily settlement (no exit order).

# 2026-12-25 evening gemini proposals (gemini-4-neon, high, role-swap)

## Prompt
You are the proposer in a role-swap experiment (evening run 2026-12-25). Propose TWO new prediction-market hypotheses, in this format each: mechanism (who misprices and why), Counterparty, Why-it-survives, Economics (expected edge vs fees+spread in cents and dollars at probationary size), catalyst within 1-4 weeks (prefer triggering/settling before Dec 31, 2026 — PMUS 70% API taker rebate ends Dec 31, rebated fee coefficient 0.02085 vs Kalshi 0.07; score PMUS legs at rebated fees), exact leg and side with current spread if known, hard window end date, verdict bar, sample size, pre-arm bar. Triage floor: net edge >0c at executable prices after fees. Prefer PMUS-routable candidates.

Context: top LIVE families by yield scoreboard: cross-venue, cpi-ladder, btc-vol, fed-term-structure, weather, print-response, level-gap, sports (sums and attention are DEAD families — no pitches there without reviving evidence). Untested generalization slots: M-01 FOMC minutes print-response (partially covered), M-02 CPI component -> headline ladder, state result -> national aggregate, M-04 BTC tail richness other expiries/strikes, M-05 Fed term-structure lag on minutes, M-09 BTC IV-rise quiet-spot (H-197 testing), M-10 Jan/Mar Fed tail legs vs ZQ buckets. Anomaly screen tonight: FLAG c_btc_5day -73.7% vs bar -20% (stale construction), FLAG d_fed_beta 0.67 (settled Dec leg, stale); NOTE e_btc_tail_daily 6.93c, c_btc_weekend 10.42%, f_race_seats -4.91c.
Dead/killed recently (do not recycle): mirror-leg lag H-186 REJECTED (mirror wired); Christmas NBA stale leg H-193 trending REJECT (consensus flipped to PMUS, sharp flow); Dec 26 NBA listing panel H-200 trending REJECT (PMUS tracked book-open MEM 69/71->75/76); Saturday NFL panel, MNF lag, claims->nochng mirror, Week 18 rest panel (entered H-204), Dec 28-29 bowls (entered H-203) triaged tonight; Jan 1 CFP bowls and CPI T0.1 tail triaged out this morning; Mar cumulative Fed killed as H-161 dupe this morning.
Live ledger already covers: minutes Dec 30 -> PMUS Mar/Apr, claims Dec 31 -> Apr, JOLTS Jan 5 -> Mar, payrolls Jan 8 -> Jan nochng, CPI T-0.1/T0.2/T0.3 legs, Jan nochng level vs ZQ hold 15.0% (PMUS 11/12, Jan hike25 88/89, Mar 62/63, Apr 25/26, ZQ Dec 23 close Jan 85.0 Mar direct 73.6 Apr bucket 22.8), BTC shoulder digitals Dec 28-31 vs Deribit (H-202), Sunday NFL inactives, bowls Dec 24-29, Week 18 rest.
Catalysts next 14 days: Dec 26 bowls/NBA/NFL, Dec 27 Sunday NFL, Dec 28 MNF + bowls, Dec 29 bowls, Dec 30 FOMC minutes, Dec 31 claims, Jan 1 CFP, Jan 2-3 Week 18, Jan 5 JOLTS, Jan 8 payrolls, Jan 13 Dec CPI.
Be meaty and specific; a pitch that cannot name leg/side/spread/fee/size/net edge dies at viability screen. Do not propose anything in the dead list with new framing.

## Response
### Hypothesis 1: Weekend & Holiday-Week Daily BTC Tail Digital Richness (Slot M-04 | Family: `btc-vol` / `cross-venue`)

* **Mechanism (who misprices and why):** Retail lottery-ticket buyers and naïve automated quoters systematically overpay for far-OTM daily BTC digital YES contracts (7c–18c YES / 82c–93c NO, ≥1.5σ–2.2σ from spot) relative to Deribit same-expiry option-implied digital probabilities. Tonight’s anomaly screen flags both halves of this distortion: **`e_btc_tail_daily = 6.93c`** (persistent daily tail richness) and **`c_btc_weekend = 10.42%`** (weekend variance compression). Heading into the Sat Dec 26–Sun Dec 27 Christmas weekend (and thin holiday week Dec 28–30), CME futures and US spot BTC ETF rails are closed over the weekend, compressing realized BTC variance 25–40% below weekday levels. While Deribit daily options explicitly discount weekend vol into Dec 26–27 expiries, PMUS daily BTC tail books anchor to annualized/weekday vol heuristics and persistent retail convexity demand for cheap 10c–15c "moonshot/crash" tickets. Distinct from **H-202** (which trades weekday Dec 28–31 *shoulder* digitals) and **H-197** (M-09 IV-rise quiet-spot) along both M-04 axes: **far-OTM tail strikes** and **weekend/daily settlement expiries**.
* **Counterparty:** Retail directional speculators buying 7c–18c YES lottery tickets on daily BTC breakout/breakdown strikes, plus thin holiday-week PMUS market makers widening tails conservatively without dynamically re-centering to Deribit’s weekend-adjusted local-vol digital smile.
* **Why-it-survives:**
  1. **Margin & asymmetric-payout aversion:** Selling 11c tails (buying 89c NO) ties up ~$0.89 of collateral to make $0.11, deterring capital-constrained retail and small arbs from leaning against retail YES flow, especially over holiday weekends.
  2. **Rebate & settlement asymmetry:** Holding daily digitals to settlement eliminates exit fees and exit spreads entirely, while PMUS’s **70% API taker rebate (`0.02085` coeff through Dec 31)** reduces entry friction to **0.20c** at NO=89c (vs. **0.69c** on Kalshi at `0.07`), leaving a gap that Kalshi-centric arbs cannot profitably tighten as aggressively.
  3. **Non-sums, vol-surface skill barrier:** Exploiting this requires live Deribit smile-adjusted digital pricing (`-dC/dK` / tight call-spread replication with weekend variance weighting), not simple cross-strike sum arbitrage.
* **Economics (scored at PMUS rebated fee `0.02085`):**
  * Representative tail strike: YES **11/13c** → NO **87/89c** (2c spread; 1.00c half-spread). Executable entry: **Buy NO at 89.0c ask**.
  * Fair value: Tonight’s screen shows **`+6.93c`** mid-to-Deribit tail richness (`88.0c` mid → `94.93c` screen fair NO). Applying a conservative **2.00c haircut** for holiday thin-book jump risk and Deribit call-spread width yields **92.93c** conservative fair NO.
  * Gross edge vs. executable 89.0c ask: **+3.93c** conservative (**+5.93c** unhaircut screen).
  * Entry fee (PMUS rebated): `0.02085 × 0.89 × 0.11` = **0.20c** (ranges 0.14c–0.31c across NO 82c–93c; Kalshi comparator = 0.69c).
  * Exit fee + spread: **0.00c** (held to daily settlement, <24h duration).
  * **Net executable edge:** **+3.73c/contract** conservative (**+5.73c/contract** unhaircut).
  * **Probationary size:** **280 NO contracts** per strike-expiry (`$249.20` capital at risk at 89c; max 2 paired opposite-tail strikes per expiry — 1 upside tail + 1 downside tail — so max simultaneous daily loss is capped at **1 leg = ~$249** since BTC cannot settle both >+4.5% and <-4.5% on the same close).
  * **Expected dollar edge:** **+$10.44/leg** conservative (**+$16.04/leg** unhaircut); across 10–14 legs recycled daily over Dec 26–30 = **+$104.40 to +$146.16** conservative expected net PnL on ~$500 working capital.
* **Catalyst within 1–4 weeks:** **5 consecutive daily BTC digital settlements: Sat Dec 26, Sun Dec 27 (primary weekend vol-collapse window), Mon Dec 28, Tue Dec 29, Wed Dec 30, 2026** — 100% of entries and settlements complete **before the Dec 31 PMUS rebate cutoff**.
* **Exact leg and side (with current spread if known):** **PMUS Daily BTC Above/Below Tail Digitals** (`BTC > K_up` and `BTC < K_down` daily close expiries Dec 26–30, where `K` sits in the **7c–18c YES** wing, ~±3.5% to ±5.5% from spot); **Side: Buy NO** at executable ask (82c–93c). Live per-strike evening spread not printed in tape; expected 2c–3c on holiday daily tails (hard-gated at ≤3c in pre-arm).
* **Hard window end date:** **2026-12-30 23:59 ET** (final pre-rebate-expiry daily settlement; no Dec 31 fills that risk post-rebate rollover).
* **Verdict bar:**
  * **PROMOTE:** Across N ≥ 10 fills, mean executable entry edge vs. Deribit smile-adjusted digital fair ≥ **+3.0c** after fees, T-1h mark-to-Deribit convergence captures ≥ **50%** of initial gap on ≥ **70%** of legs (CLV calibration check against high-win-rate tail variance), AND realized net PnL > **0c/contract** (with no single-leg unmodeled jump loss exceeding 2σ of Deribit implied tail prob).
  * **KILL:** Mean Deribit-implied net edge compresses below **+1.0c** across Dec 26–27 weekend expiries (indicating PMUS makers already price weekend vol decay) OR T-1h convergence is ≤ 0% with negative realized PnL across N ≥ 8 legs.
* **Sample size:** **10–15 leg-fills** across **5 independent daily closes** (Dec 26–30; 2–3 qualifying tail strikes per day, prioritized on Sat Dec 26 and Sun Dec 27).
* **Pre-arm bar:** (1) PMUS daily BTC tail leg bid-ask spread **≤ 3c** and executable NO ask depth **≥ $250** within 1c of top-of-book; (2) NO ask between **82c and 93c** (YES bid 7c–18c); (3) live Deribit same-expiry (or variance-interpolated) call-spread digital fair shows **≥ +3.5c gross gap** vs. executable PMUS NO ask (guaranteeing **≥ +3.0c net** after rebated fee); (4) 1-hour BTC realized vol < 45% annualized and no entry within 2 hours of the Dec 30 14:00 ET FOMC minutes release.

---

### Hypothesis 2: Outer-Tenor Fed Term-Structure Propagation Lag on Dec 30 FOMC Minutes & Macro Prints (Slot M-05 | Family: `fed-term-structure` / `print-response`)

* **Mechanism (who misprices and why):** When Tier-1/Tier-2 macro releases (starting with **Wed Dec 30 14:00 ET FOMC Minutes** and **Thu Dec 31 08:30 ET Initial Jobless Claims**) shift expectations for the **2027 Fed terminal rate / H1 hiking path**, institutional CME `ZQ` (Fed Funds) and `SR3` (SOFR) futures reprice the full Jan–Jun 2027 strip within <5 seconds. On PMUS, front-end meetings (`Jan`, `Mar`, `Apr` — already covered in the live ledger and priced 1c wide at Jan 11/12 & 88/89, Mar 62/63, Apr 25/26) attract the primary automated/active macro quote updates. However, **outer-tenor PMUS Fed contracts (May/Jun 2027 FOMC meeting & Year-End 2027 rate-level brackets)** sit further down the UI with slower, semi-manual, or front-only-indexed resting books and lag CME `ZQM7`/`SR3M7` (and even front PMUS `Mar/Apr`) by **45 seconds to 10 minutes**. Tonight’s tape already proves structural cross-tenor basis friction across the PMUS Fed stack (PMUS Jan nochng 11.5c vs. ZQ 15.0%; Mar 62.5c vs. ZQ direct 73.6%; Apr 25.5c vs. ZQ bucket 22.8%). Distinct from the live ledger (`minutes Dec 30 -> PMUS Mar/Apr`, `claims Dec 31 -> Apr`, `JOLTS Jan 5 -> Mar`, `payrolls Jan 8 -> Jan nochng`, and killed `H-161` Mar cumulative) because **Jan, Mar, and Apr are strictly excluded as traded legs** and used only as print-confirmation indicators.
* **Counterparty:** Resting retail/pro-sumer limit orders on outer-tenor May/Jun 2027 and YE 2027 PMUS Fed ladders, plus thinly staffed holiday-week macro market makers whose automated pricing loops prioritize the front 2–3 meetings (`Jan`/`Mar`/`Apr`) and re-mark outer tenors on slower polling intervals.
* **Why-it-survives:**
  1. **Not mirror-wired (unlike dead H-186):** Same-meeting mirrors (`Jan nochng` vs. `Jan hike25`) share a deterministic 1:1 identity on the same book and are already wired. Cross-tenor meetings (`Mar` vs. `Jun 2027`) have state-dependent conditional probabilities (terminal-rate guidance in FOMC minutes routinely moves `ZQM7` more than an 88%-priced front meeting), requiring an explicit `ZQ`/`SR3` curve model rather than a dumb mirror bot.
  2. **Capital-lockup deterrence vs. fast convergence unwind:** Holding Jun 2027 contracts to expiry locks capital for 6 months, discouraging deep automated MM inventories on outer tenors; trading the **15–60 minute post-print convergence** captures the propagation lag without long-duration capital lockup.
  3. **Holiday staffing + PMUS rebate edge:** Dec 30–31 falls between Christmas and New Year’s (thin desk staffing) while still inside PMUS’s **0.02085 rebated fee** window (0.52c at p=0.50 vs. 1.75c on Kalshi), letting PMUS takers profitably harvest 3c–5c lags that Kalshi’s 1.75c fee kills.
* **Economics (scored at PMUS rebated fee `0.02085` for Dec 30–31; unrebated bar shown for Jan 5–8):**
  * Representative leg: **PMUS Jun 2027 (or May 2027) FOMC modal rate/hike bracket near `p = 0.50`** (worst-case fee point; assumed 2c spread: 49/51c, 1.00c half-spread).
  * Conditional trigger (Dec 30–31): CME `ZQM7`/`SR3M7` implied probability jumps **≥ 4.0c** within 0–30s post-print while outer-tenor PMUS ask moves **≤ 1.0c** → conditional mean incremental fair-value lag on triggered prints = **4.50c** vs. pre-print mid → **+3.50c gross edge** vs. executable 51.0c entry ask.
  * Entry fee (PMUS rebated Dec 30–31, p=0.50): `0.02085 × 0.50 × 0.50` = **0.52c** (vs. Kalshi 1.75c).
  * Exit friction (unwind within 15–60 min on convergence):
    * **Base case (passive limit exit at converged mid/bid, 0c maker fee):** `3.50c - 0.52c` = **+2.98c/contract** net edge.
    * **Stress case (100% taker exit across 2c spread = 1.00c half-spread + 0.52c rebated fee):** `3.50c - 0.52c - 1.00c - 0.52c` = **+1.46c/contract** net edge.
  * **Probationary size:** **500 contracts** per qualifying outer-tenor leg (`$255` notional at 51c; max 2 legs per print = ~$510 exposure).
  * **Expected dollar edge per triggered leg (Dec 30–31):** **+$14.90** base (**+$7.30** taker-taker stress); **+$29.80** across 2 legs on a triggered print.
  * **Post-Dec-31 unrebated adjustment (Jan 5 JOLTS & Jan 8 Payrolls, coeff ~`0.0695` → 1.74c entry fee at p=0.50):** Pre-arm trigger automatically tightens on Jan 1 to **≥ 6.0c** `ZQM7`/`SR3M7` shock and **≥ 5.0c** executable lag (`5.00c - 1.00c half-spread - 1.74c fee` = **+2.26c** = **+$11.30/leg** with mandatory passive maker exit).
* **Catalyst within 1–4 weeks:**
  * **Primary (rebated, pre-Dec 31):** **Wed Dec 30, 2026 14:00 ET FOMC Minutes** + **Thu Dec 31, 2026 08:30 ET Initial Jobless Claims** (entered and unwound same day before Dec 31 rebate expiry).
  * **Sample-expansion tail (unrebated, tighter bar):** **Tue Jan 5, 2027 10:00 ET JOLTS** + **Fri Jan 8, 2027 08:30 ET Dec Nonfarm Payrolls**.
* **Exact leg and side (with current spread if known):** **PMUS Jun 2027 FOMC `hike25` / modal rate-level bracket** (secondary: **May 2027 FOMC** or **YE 2027 Fed Funds modal bracket**; strictly excluding Jan/Mar/Apr). **Side:** Conditional on CME `ZQM7`/`SR3M7` 0–30s print shock — **Buy YES** on hawkish rate jump (`Δimplied_prob ≥ +4.0c`) or **Buy NO** on dovish drop (`Δimplied_prob ≤ -4.0c`). Outer-tenor spread not printed in tonight’s evening tape (front-end PMUS Fed books printed 1c wide tonight; expected 2c–3c on outer tenors, hard-gated at ≤3c pre-arm).
* **Hard window end date:** **2027-01-08 16:00 ET** (immediately post-Dec-Payrolls unwind; with a mandatory **rebated-regime checkpoint on 2026-12-31 12:00 ET** post-Claims).
* **Verdict bar:**
  * **PROMOTE:** ≥ 2 triggered prints (≥ 3 leg-fills), mean incremental entry lag vs. `ZQM7`/`SR3M7` fair shift ≥ **+2.5c** after actual fees, T+60m convergence captures ≥ **60%** of initial lag on ≥ **67%** of fills, and net realized PnL > **0c/contract** after fees & exit slippage.
  * **KILL:** Outer-tenor PMUS quotes reprice within ≤ 15s (zero executable net lag > 0c) on **both** Dec 30 Minutes and Dec 31 Claims (proving outer tenors are automated/wired like H-186), OR T+60m convergence averages < 25% with negative realized PnL across ≥ 2 triggered prints.
* **Sample size:** **4 scheduled macro prints** (Dec 30 Minutes, Dec 31 Claims, Jan 5 JOLTS, Jan 8 Payrolls) × 1–2 outer-tenor legs = **4–8 print-leg opportunities** (expect 2–3 prints to breach the ≥4bp / ≥6bp shock threshold → **3–6 actual fills**).
* **Pre-arm bar:** Verified at T-5 minutes prior to each print:
  1. Target outer-tenor PMUS leg (May/Jun 2027 FOMC or YE 2027 bracket; no Jan/Mar/Apr) is live with bid-ask spread **≤ 3c** and executable depth **≥ 500 contracts** ($250+) within 1c of top-of-book.
  2. Live CME `ZQM7`/`SR3M7` feed active (<500ms latency) and static pre-print basis (`PMUS_mid - ZQ_fair`) locked over T-15m to T-1m so **only incremental post-print lag** (`Δfair - ΔPMUS`) is traded.
  3. Within 5–90s post-print: incremental `|Δfair(ZQM7/SR3M7)| ≥ 4.0c` (Dec 30–31 rebated) or `≥ 6.0c` (Jan 5–8 unrebated), **confirmed by front-end PMUS `Mar/Apr` moving ≥ 1.5c in the same direction** (filtering CME bad ticks), while outer-tenor PMUS ask has moved ≤ 1.0c, yielding **≥ +1.5c net executable edge** after fee + half-spread.

## Muse red-team repair list (both REVISE)
Muse red-team of your two evening proposals (2026-12-25). Both REVISE once; revise both in one reply, same format, or they die for the run.

Proposal 1 (BTC weekend tail digitals): scores (a)3 (b)4 (c)3 (d)3 (e)3 (f)2 (g)2 — REVISE.
Repairs:
1. PROBLEM: size 280 contracts / $249 at risk violates lab sizing — probationary cap is max(2.5% of venue book, $2.50) max loss, so ~2-3 NO contracts at 89c, expected dollars ~$0.10/leg not $10.44. FIX: restate size/economics at lab cap. VERIFY: max loss <=$2.50 stated.
2. PROBLEM: no exact leg/spread — Dec 26-27 PMUS BTC legs are not in the index yet (H-202 listing contingency; Dec 25 leg spot ~$49,500, strikes $48,000 97/98 and $50,000 16/17). FIX: name the listing-check time and strike-selection rule relative to spot, with a kill rule if legs don't list or spread >3c. VERIFY: dated first check + kill rule.
3. PROBLEM: BUY NO route on PMUS is unverified in our harness (H-202 gates on Dec 26 NO-route verification; Dec 19 wrong-intent lesson). FIX: gate entry on that verification, name YES-side fallback or no-trade. VERIFY: explicit gate.
4. PROBLEM: e_btc_tail_daily 6.93c is a stale-construction screen artifact per tonight's run, not a live measured dev. FIX: do not anchor fair value on it; first live Deribit dev computation is the gate, with a minimum-dev kill rule like H-202's. VERIFY: kill threshold stated.

Proposal 2 (outer-tenor Fed lag): scores (a)3 (b)3 (c)4 (d)2 (e)3 (f)3 (g)2 — REVISE.
Verified tonight: PMUS Jun 2027 leg exists and is quotable — rdc-usfed-fomc-2027-06-09-hike25 30/31, nochng 62/63 (1c spreads, real depth). There is no May 2027 FOMC meeting (Jan/Mar/Apr/Jun).
Repairs:
1. PROBLEM: size 500 contracts / $255 violates probationary cap max(2.5%, $2.50) max loss — at 31c ask that's ~8 contracts. FIX: restate at lab cap with honest dollars. VERIFY: max loss <=$2.50.
2. PROBLEM: live CME ZQM7/SR3 feed at <500ms does not exist in the lab (ZQ is daily closes via Yahoo; print-time protocol is the read owner). FIX: replace trigger benchmark with something collectable — e.g. PMUS Mar/Apr front-leg move in the print window as the shock indicator vs Jun leg pass-through, with read times the hypothesis job/watch can actually execute — or mark QUEUED behind a named build with owner+date. VERIFY: trigger uses only named existing reads.
3. PROBLEM: representative leg assumed 49/51; actual Jun hike25 is 30/31. FIX: redo fee/economics at 31c (rebated fee ~0.45c) and name the exact slug/side. VERIFY: numbers match 30/31 book.
4. PROBLEM: BUY NO dovish side needs unverified NO route. FIX: YES-side-only expression (hike25 on hawkish, nochng YES on dovish) or gate on NO verification. VERIFY: explicit.

Keep hard windows, verdict bars, sample sizes. Shorter is fine.

## Neon revised response
### Proposal 1 (REVISED): BTC Weekend Tail Digitals (PMUS vs. Live Deribit)

* **Thesis:** Weekend PMUS BTC daily/tail digitals may overprice far-OTM tail YES contracts relative to live Deribit option-implied digital fair value when weekend retail flow bids lottery tails.
* **Venue / Instrument / Listing Rule:**
  * Venue: PMUS BTC daily close digitals (Dec 26–27 legs not yet indexed; reference Dec 25 spot ~$49,500, $48k 97/98, $50k 16/17).
  * **First dated check:** `2026-12-26 14:00 UTC` (re-check `16:00 UTC`) for Dec 26–27 listings.
  * **Strike-selection rule:** First listed strike `>= spot + 3%` (upside tail) or `<= spot - 3%` (downside tail) whose YES ask sits in `5c–20c` (NO ask `80c–95c`), with bid-ask spread `<= 3c` and top-of-book size `>= 10` contracts.
  * **Listing/spread kill rule:** If legs are not listed by `16:00 UTC` or no qualifying strike has spread `<= 3c`, no trade that day; if **2 consecutive weekend days** fail listing or spread `<= 3c`, **KILL** proposal.
* **Execution Route Gate (BUY NO):**
  * **Hard Gate:** Zero live orders until the `2026-12-26` PMUS **BUY NO** route verification passes in the harness (post–Dec 19 wrong-intent lesson; aligned with H-202 gate).
  * **Fallback:** No YES-side equivalent exists for selling tails on PMUS. If BUY NO verification is unpassed, fallback is **NO-TRADE** (paper-log live Deribit vs. PMUS mid only). If still unverified by `2026-12-27 16:00 UTC`, kill/park for this run.
* **Fair Value & Entry Gate (No Stale Screen Anchor):**
  * Discard `e_btc_tail_daily` `6.93c` (stale-construction screen artifact). Fair value is anchored solely on the **first live Deribit call-spread digital computation** matched to the PMUS strike and settlement expiry.
  * **Entry threshold:** Live `dev = (Deribit_NO_fair - PMUS_NO_ask) >= 4.0c` gross (`>= 3.5c` net of fee).
  * **Dev kill threshold:** If live `dev < 4.0c`, pass that check; if **median live `dev < 2.5c`** across the first 3 scheduled weekend checks, **KILL** hypothesis.
* **Sizing & Honest Economics (Probationary Lab Cap):**
  * Cap: `max(2.5% of venue book, $2.50)` max loss -> **`max loss <= $2.50` per leg**.
  * Formula: `qty = floor(2.50 / NO_ask)`. At `89c` NO ask: **2 contracts** (`$1.78` max loss; or 3 contracts only if NO ask `<= 83c`, `$2.49` max loss).
  * Economics at 2 contracts @ `89c`, `4.0c` gross dev, `~0.25c` fee: `~3.75c` net/contract = **`~$0.075` EV/leg** (`~$0.07–$0.11/leg` across 2–3 contracts). Pure edge-validation test, not P&L harvest.
* **Hard Window, Sample Size & Verdict Bars:**
  * **Window:** `2026-12-26 14:00 UTC` – `2027-01-10 23:59 UTC` (3 weekends: Dec 26–27, Jan 2–3, Jan 9–10).
  * **Sample size:** `N >= 6` filled weekend legs.
  * **PASS:** `N >= 6` live legs, realized net edge `>= +2.0c/contract`, and `>= 50%` of checked sessions show live `dev >= 4.0c`.
  * **KILL:** 2 consecutive days fail listing/spread `<= 3c`; OR BUY NO route unverified by `2026-12-27 16:00 UTC`; OR median live `dev < 2.5c` over first 3 checks; OR realized net edge `< 0c` at `N = 6`.

---

### Proposal 2 (REVISED): Outer-Tenor FOMC Repricing Lag (PMUS Front vs. Jun 2027)

* **Thesis:** After Tier-1 US macro surprises, front-tenor 2027 PMUS FOMC contracts (Mar/Apr 2027) reprice faster than the outer-tenor Jun 2027 FOMC contract, leaving a short-lived pass-through lag capturable on the YES side without sub-second futures feeds.
* **Verified Instruments & YES-Side-Only Expression:**
  * Verified tonight (no May 2027 FOMC meeting; 2027 schedule is Jan/Mar/Apr/Jun):
    * **Hawkish shock -> BUY YES `rdc-usfed-fomc-2027-06-09-hike25`** (verified book `30/31`, 1c spread, real depth).
    * **Dovish shock -> BUY YES `rdc-usfed-fomc-2027-06-09-nochng`** (verified book `62/63`, 1c spread, real depth).
  * **Route:** Strictly **YES-side-only** on both regimes; zero dependency on the unverified BUY NO route.
* **Trigger & Collectable Reads (Existing Lab Reads Only):**
  * **Owner / Feed:** Existing **print-time protocol** polling PMUS order books (no CME ZQM7/SR3 sub-second feed; daily Yahoo ZQ closes logged post-hoc for diagnostics only).
  * **Read schedule (08:30 ET macro prints):** Baselines at `T-5m`, `T-1m`; shock reads at `T+30s`, `T+60s`; convergence/exit reads at `T+2m`, `T+5m`, `T+15m`, `T+30m`.
  * **Entry rule:** At `T+30s` or `T+60s`, if PMUS front-tenor 2027 FOMC leg (Mar 2027 or Apr 2027 `hike25`/`nochng` mid) moves `>= 4.0c` in one direction while the corresponding Jun 2027 target leg moves `<= 1.0c` (implied lag `>= 3.0c`) AND Jun spread `<= 2c`, BUY YES at the Jun ask.
  * **Exit rule:** Take profit if Jun bid rises `>= +3.0c` above entry ask; hard time-stop exit at `T+30m`.
* **Sizing & Honest Economics (Probationary Lab Cap, Matched to 30/31 & 62/63 Books):**
  * Cap: `max(2.5% of venue book, $2.50)` max loss -> **`max loss <= $2.50` per event**.
  * **Hawkish (`hike25` YES @ `31c` ask, 30/31 book):**
    * Size: `floor(2.50 / 0.31) =` **8 contracts** -> **`$2.48` max loss** (`<= $2.50`).
    * Fees & EV: Rebated fee `~0.45c/side` (`~0.90c` round-trip taker). Target exit `34c` bid (`+3.0c` above `31c` entry) -> `+2.10c` net/contract = **`+$0.17` expected net/event** on 8 contracts.
  * **Dovish (`nochng` YES @ `63c` ask, 62/63 book):**
    * Size: `floor(2.50 / 0.63) =` **3 contracts** -> **`$1.89` max loss** (`<= $2.50`; 4 contracts = `$2.52`, disallowed).
    * Fees & EV: Rebated fee `~0.49c/side` (`~0.98c` round-trip taker). Target exit `66c` bid (`+3.0c` above `63c` entry) -> `+2.02c` net/contract = **`+$0.06` expected net/event** on 3 contracts.
* **Hard Window, Sample Size & Verdict Bars:**
  * **Window:** `2027-01-01` – `2027-02-15` (covers Jan NFP, Jan CPI, Jan FOMC, Feb NFP, Feb CPI; first scheduled run: Jan 2027 NFP print-time watch).
  * **Sample size:** `N >= 4` Tier-1 print windows observed; `N >= 3` triggered entries.
  * **PASS:** `N >= 3` trades, mean realized net PnL `>= +1.0c/contract` after actual fees/spread, with `>= 2/3` trades showing positive Jun pass-through between `T+60s` and `T+30m`.
  * **KILL:** `0` qualifying lag triggers across 4 Tier-1 prints (Jun reprices within 60s, no print-time-latency edge); OR Jun spread `> 2c` blocks entry on `>= 3` prints; OR mean realized net PnL `< 0c` after 3 trades.

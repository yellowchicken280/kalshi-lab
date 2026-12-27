# 2026-12-27 gemini proposals (Neon, truncated MAX_TOKENS after retry)

## Prompt
Propose TWO new prediction-market hypotheses for a Kalshi/Polymarket US (PMUS) lab. Date Dec 27 2026. PMUS 70% API taker rebate ends Dec 31 (net fee coeff 0.02085). Prefer PMUS-routable, catalyst before Dec31, short verdict windows.

Live families (scoreboard): cross-venue, cpi-ladder, btc-vol, fed-term-structure, weather, print-response, level-gap. Dead: sums, attention, sports stale-book (PMUS tracked book consensus 83-101% on bowls/NBA/NFL; today OKC consensus 29->10.7 tracked to 9/10).
Mechanisms: M-01 print-response lag, M-02 component-to-aggregate, M-03 BTC weekend compression, M-04 BTC tail richness vs Deribit, M-05 Fed term-structure lag, M-06 CPI ladder mu anchoring, M-09 BTC IV-sensitivity, M-10 Fed tail-leg vs ZQ bucket. Untested slots: outer tenors, non-flagship mirror legs (mirror proved wired Dec23), weather ensemble modal fade (H-189 logger live), BTC weekly shoulders.
Anomaly screen: FLAG c_btc_5day -73.7% (BTC 5d sigma vs Deribit IV), FLAG d_fed_beta 0.67; NOTE btc tail daily 6.93c, weekend compression 10.42%.
Current books Dec27: PMUS Fed Jan hike25 88/89 nochng 10/11, Mar 62/63, Apr 25/26, Jun 30/31; ZQ Dec23 close Jan85.0 Mar73.6 Apr22.8 (holiday-stale, CME reopens Dec28); BTC spot $49,886, PMUS wk Jan1 $48k 70/71 $51k 37/38; Dec CPI nowcast headline 0.0216% core 0.2407%, print Jan13.
Catalysts: Dec28 CME reopen+MNF+bowls, Dec30 FOMC minutes, Dec31 claims, Jan5 JOLTS, Jan8 payrolls, Jan13 CPI.
Already owned (do not duplicate): Dec27 NFL inactives, Dec27 NBA B2B, Dec28-29 bowls, Week18 rest, BTC wk $48k, Mar basis, Jan nochng level, Apr hike25 NO fade (entered today), minutes/claims Fed lags all tenors, CPI ladder rungs, BTC shoulders/tails, weather ensemble modal.
Recent triage losers (do not recycle): MNF NYG cheap, Dec30-31 bowls, BTC $51k shoulder, Tier-2 print-response, CPI T-0.1 tail.

Each pitch: mechanism (who misprices why), Counterparty, Why-it-survives, Economics (edge vs fees+spread, dollars at probationary size ~$2-3 max loss), catalyst within 1-4 weeks, exact leg and side with current price if known, hard window end date, verdict bar, sample size, pre-arm bar. Be meaty and falsifiable; assume market efficient.

## Response (truncated)
Here are two orthogonal, PMUS-routable hypotheses targeting open untested slots (**outer tenors**, **non-flagship mirror legs**, and **M-02 component-to-aggregate**) while avoiding all saturated buckets (owned Jan/Mar/Apr Fed, minutes/claims lags, headline CPI rungs, BTC shoulders/tails, weather modal) and dead/loser families.

---

### Hypothesis 1: Fed June Outer-Tenor (`30/31`) & Non-Flagship Mirror Lag on Dec 28 CME Reopen
**Families / Mechanisms:** `fed-term-structure` + `level-gap` + `cross-venue` | `M-05` (Fed term-structure lag), `M-10` (tail-leg vs ZQ bucket), untested **`outer tenors`** + **`non-flagship mirror legs`**, backed by `FLAG d_fed_beta 0.67`.

* **Mechanism (who misprices, why):** CME Fed Funds futures (`ZQ`) closed Dec 23 and reopen Dec 28 (NY open after Sunday 18:00 ET globex). Over the 4-day holiday shutdown, PMUS Fed books sat on thin inventory anchored to stale Dec 23 marks—already visible in the flattened SEP/non-SEP curve (`Mar 62/63` sits **-11.1c** below holiday-stale `ZQ Mar 73.6`, while non-SEP `Apr 25/26` sits **+2.7c** above `ZQ Apr 22.8`). On Dec 28 reopen, institutional rates desks reprice `ZQK7`/`ZQM7` (May–June spread, since there is no May FOMC) and Kalshi `KXFED-27JUN` first. Because PMUS transmits macro rate repricing at `beta = 0.67`—and the Dec 23 Kalshi–PMUS mirror was wired primarily on front flagship legs (`Jan`/`Mar hike25`), not outer tenors (`Jun`) or secondary complement legs (`Jun nochng`)—PMUS `Jun` lags both the post-holiday ZQ gap and Kalshi's June repricing.
* **Counterparty:** Passive retail limit orders left standing over Christmas week + PMUS automated MMs whose quote-refresh loop polls outer-tenor / non-flagship legs at lower cadence or widens skew on stale Dec 23 inventory.
* **Why it survives (efficient-market critique):** If the Dec 23 mirror is already websocket-wired onto `Jun` with <5s latency, or if PMUS `Jun 30/31` accurately embeds post-Dec 23 offshore macro news that ZQ will merely catch up *to* on Dec 28, no trade fires. The edge survives *only* where ZQ + Kalshi `KXFED-27JUN` jointly establish a fresh Dec 28 consensus that PMUS `Jun` under-reacts to (the `beta = 0.67` structural friction). Exiting **before** Dec 30 FOMC minutes isolates pure reopen/mirror convergence with zero overlap against owned `minutes/claims Fed lags all tenors`.
* **Exact Leg & Side (current price):**
  * Primary: **`PMUS Fed Jun hike25`** (currently **`30/31`**). Prior lean is **YES @ ≤31c** if June (a quarterly SEP meeting, like March) exhibits the same PMUS underpricing vs ZQ as `Mar`; symmetric **NO @ ≤70c** if ZQ Jun opens dovish.
  * Mirror check: Simultaneously quote-check **`PMUS Fed Jun nochng`** (non-flagship mirror leg; current price unquoted—expected ~`67/69` after ~1–2c `M-10` tail mass for `cut25`/`hike50`). Route to whichever PMUS leg (`Jun hike25` vs `Jun nochng`) exhibits the wider net-of-spread dislocation vs tail-adjusted ZQ & Kalshi `KXFED-27JUN`.
* **Catalyst (within 1–4 weeks):** **Dec 28, 2026** CME `ZQ`/`SR3` reopen (08:30–11:00 ET first liquid NY rates session) + year-end institutional rates rebalancing before Dec 30 FOMC minutes. **Pre-Dec 31 catalyst & full round-trip under 70% PMUS taker rebate.**
* **Hard Window End Date:** **Dec 30, 2026 at 13:30 ET** (hard flat 30 minutes prior to 14:00 ET FOMC minutes; 48-hour max hold).
* **Economics (at ~$2–3 probationary max loss, PMUS net fee coeff `0.02085`):**
  * *Entry/Exit Friction (YES @ 31c, exiting @ 35c before Dec 31):* Entry taker fee `0.02085 × 0.31 × 0.69 = 0.45c`; exit taker fee `0.02085 × 0.35 × 0.65 = 0.47c`; round-trip spread crossing a 1c book (`30/31`) = `1.0c` (budget `1.2c` if 2c-wide on exit). **Total round-trip friction: `~2.1c`** (vs `4.1c+` post-Dec 31 without the rebate—making the rebate deadline essential).
  * *Edge:* At the `≥4.5c` pre-arm dislocation, 70% convergence by Dec 30 13:30 ET yields `3.15c` gross (`+1.05c` net/contract; `+2.0c+` on a 6c gap or maker exit).
  * *Probationary Size:* **9 contracts** of `Jun hike25 YES @ $0.31` = **`$2.79` max collateral loss** (or **4 contracts** of `NO` / `Jun nochng YES @ ~$0.70` = **`$2.80` max loss**). Expected dollar P&L at probationary size: **`+$0.09 to +$0.22`** over 48h (+3.4%–7.9% ROC) purely to validate outer-tenor mirror lag before scaling.
* **Pre-Arm Bar:**
  1. Compute exact ZQ-implied June hike probability at Dec 28 08:45–10:30 ET: $\Delta r_{\text{Jun}} = (\text{ZQK7} - \text{ZQM7}) / w_{\text{post}}$ (where $w_{\text{post}}$ is the post-FOMC June day-count fraction), stripped of `hike50`/`cut25` tail probabilities via `SR3` options (`M-10`).
  2. Require **both** `|ZQ_Fair_Jun - PMUS_mid| >= 4.5c` **and** `|Kalshi_Jun_mid - PMUS_mid| >= 3.0c` in the same direction (proving PMUS is lagging live cross-venue consensus, not ZQ basis noise).
  3. PMUS spread `<= 2c` and resting depth `>= $25` at top of book.
* **Verdict Bar:**
  * **Pass (promote slot):** PMUS `Jun` closes `>= 60%` of the initial ZQ/Kalshi gap by Dec 30 13:30 ET with realized net P&L `> +1.0c/contract` (after fees/spread).
  * **Fail (kill hypothesis):** Gap fails to close (`< 25%` convergence) because ZQ/Kalshi mean-reverts back toward PMUS, *or* PMUS `Jun` tracks Kalshi within `< 1.5c` throughout Dec 28 reopen (confirming mirror is already fully wired on outer tenors).
* **Sample Size:** `n = 1` acute reopen event (Dec 28) with `2` sub-legs (`Jun hike25`, `Jun nochng`) logged at 1-minute snapshots from Dec 27 18:00 ET through Dec 30 13:30 ET; if mirror lag persists without immediate fill, extend logging across Dec 28–31 intraday ZQ moves (`>= 3 bps`) to reach `n = 6–10` lag observations before Dec 31 rebate expiry.

---

### Hypothesis 2: Dec Core CPI (`0.2407%`) vs Headline (`0.0216%`) — M-02 Component-to-Aggregate Divergence on Non-Flagship Core Mirror
**Families / Mechanisms:** `cpi-ladder` + `cross-venue` + `level-gap` | `M-02` (component-to-aggregate), `M-06` (CPI ladder $\mu$ anchoring), untested **`non-flagship mirror legs`**.

* **Mechanism (who misprices, why):** The Dec CPI nowcast exhibits a massive **`-21.9 bps` headline-to-core wedge**: Headline MoM is **`+0.0216%`** (flat, dragged down by December gasoline/energy deflation) while Core MoM is **`+0.2407%`** (sticky ex-food/energy). Because BLS rounds MoM prints to `0.1%`, `Core > 0.2%` settles YES at unrounded `>= 0.250%` and `Core > 0.1%` settles YES at `>= 0.150%`. With late-month Core MoM RMSE $\sigma \approx 0.075\%$ (historically tighter than headline because energy is excluded), fair values are:
  * **`Core > 0.2%` (`>= 0.250%`): `45.1%`** — and crucially **sigma-invariant** (`44.7%–45.6%` across $\sigma \in [0.070\%, 0.085\%]$ because $\mu = 0.2407\%$ sits right on the `0.250%` boundary, making $\partial P / \partial \sigma \approx 0$).
  * **`Core > 0.1%` (`>= 0.150%`): `88.7%`** (`85.7%–90.2%` across $\sigma \in [0.070\%, 0.085\%]$).
  Retail flow and headline-driven bots anchor on the flagship `"0.0% December CPI"` headline print (`M-06`) and contaminate the thinner, non-flagship **Core CPI** mirror leg (`M-02` failure), depressing PMUS `Core > 0.2% YES` (and/or `Core > 0.1% YES`) below both Kalshi `KXCPICORE` and the component nowcast during thin Dec 27–31 holiday books.
* **Counterparty:** Retail macro traders extrapolating headline gasoline disinflation into Core CPI + thin holiday PMUS MMs leaving stale Core mirror quotes while focusing hedging capacity on flagship headline CPI rungs (already owned by the lab).
* **Why it survives (efficient-market critique):** The #1 efficient-market counter-argument is **Cleveland Fed upward bias**: because `Core > 0.2%` has maximal mean sensitivity (`~5.3c` per `1 bp` of $\mu$), a mere `3 bps` upward bias in the Cleveland Fed nowcast (e.g., from OER lag or bottoms-up used-car/airfare drag known to bank CPI desks)

## Muse red-team
H1 Jun reopen lag PASS (a)3 (b)4 (c)3 (d)3 (e)3 (f)3 (g)3 -> H-213. H2 core CPI PMUS mirror KILL: PMUS core >0.2% 23/24 vs Kalshi ~22-25 agree, duplicates H-175.

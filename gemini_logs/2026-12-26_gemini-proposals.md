# 2026-12-26 Gemini proposals (Neon role-swap) — TRUNCATED response (MAX_TOKENS, 28821 thinking tokens); both proposals arrived, H2 verdict bar cut mid-sentence; red-teamed what arrived, no retry per procedure

## Prompt

You are the proposer in a prediction-market research lab (Kalshi + Polymarket US "PMUS"). Propose TWO new hypotheses, trade-track, PMUS-routable preferred (70% PMUS API taker rebate ends Dec 31, 2026; net fee coefficient 0.02085 vs Kalshi 0.07), catalyst within 1-4 weeks, preferably triggering/settling before Dec 31, short verdict windows.

Today Dec 26, 2026. Live books: PMUS Fed Jan hike25 88/89 nochng 11/12, Mar 62/63 nochng 34/35, Apr 25/26 nochng 63/64, Jun 30/31 nochng 62/63; Kalshi Jan 88/89 H0 10/11, Mar 61/62, Apr 23/24. ZQ Dec 23 close: Jan hike 85.0%, Mar direct 73.6%, Apr bucket 22.8%. Kalshi Dec CPI headline T-0.1 43/44, T0.0 10/11, T0.1 2/3; core T0.2 22/23, T0.3 2/3; nowcast headline +0.0216%, core +0.2407% (print Jan 13). BTC spot $49,296, Deribit 1JAN27 IV ~58-60%; PMUS BTC wk Jan 1 $48k YES 64/65, $51k 32/33; PMUS BTC day Dec 26 $50k 7/8, $48k 97/no-ask. Sports: PMUS tracked book consensus 80-100% pass-through on Christmas NBA, Dec 24-26 bowls, Dec 26 NBA book-open; residual devs 0.5-1.5c. Dec 27 NFL slate devs all <=1.1c; MNF Dec 28 NYG PMUS 28/29 vs consensus 30.0%. PMUS lists 12 Dec 27 NBA games, books price none yet. Catalysts: Dec 27 NFL/NBA, Dec 28 MNF + bowls, Dec 29 bowls, Dec 30 FOMC minutes, Dec 31 jobless claims, Jan 2-3 NFL Week 18, Jan 5 JOLTS, Jan 8 payrolls, Jan 13 Dec CPI.

Top LIVE families (scoreboard): cross-venue, cpi-ladder, btc-vol, fed-term-structure, weather, print-response, level-gap, component-to-aggregate, awards, sports. Dead: sums, attention (no pitch without reviving evidence).
Mechanism library untested slots: M-01 FOMC minutes -> policy legs; M-02 CPI component -> headline ladder, state result -> national aggregate; M-04 BTC tail richness other expiries/strikes; M-05 Dec->Jan/Mar on FOMC minutes; M-09 BTC IV-rise quiet-spot clean test; M-10 Jan/Mar Fed tail legs vs ZQ buckets.
Anomaly screen FLAGs (stale constructions, treat skeptically): BTC 5-day sigma vs Deribit IV -73.7%; Jan-on-Dec Fed beta 0.67. NOTEs: BTC tail richness 5-day 27.04c / daily 6.93c vs 5c bar; BTC weekend compression 10.42%; race->seats dev -4.91c.
Dead list (do not repropose): mirror-leg lag (H-186 rejected, mirror books wired), Christmas NBA stale leg (H-193, consensus moved to PMUS), bowl news-lag (H-194, tracked >=80%), Illinois bowl level (H-199, consensus fell to PMUS), sum-of-legs identities, cross-venue drift gaps on liquid Fed legs, weather warmth bias, CPI headline-core wedge.
Already TESTING (do not duplicate): FOMC minutes -> Jan/Mar/Apr/Jun legs (H-164/168/178/190/206), claims Dec 31 -> Jan/Apr (H-170/180), payrolls Jan 8 -> Mar/Jan nochng (H-172/188/201), JOLTS Jan 5 -> Mar (H-179), Dec CPI convergence T-0.1/T0.0/core T0.2/T0.3 (H-169/175/183/187/195), Jan nochng level (H-196), Apr rich fade (H-173), Sunday NFL inactives (H-192), Dec 28-29 bowls (H-203), Week 18 rest (H-204), BTC daily wing IV (H-197), PMUS BTC Dec 28-31 shoulders (H-202), BTC weekend tails (H-205), weather ensemble modal fade (H-189), Dec 27 NBA B2B panel and PMUS BTC wk Jan 1 $48k NO (entered today).
Last 3 days triage losers (do not recycle): CPI T0.1 tail, Jan 1 CFP bowls, claims->Mar, MNF NYG lag (now entered as level form today is NOT available to you), Dec 26 NBA residual cheap legs, Dec 27 NFL ARI level, snow placeholder quoting, minutes->Jan nochng mirror.
Constraints: PMUS NO-side execution route is UNVERIFIED (build queued by Dec 30) — YES-side IOC works; a NO-side pitch must gate on verification with a kill date. Probationary cap ~$2.50 max loss. Net edge must be >0c after fees at executable prices. Presume market efficient; name counterparty and why edge survives.

Format per pitch: title; mechanism; Counterparty; Why-it-survives; Economics (edge vs fees+spread in cents, dollars at probationary size); exact leg ticker/slug and side, live ask/bid, spread, fee, size, execution route; catalyst; hard window end date; verdict bar (CONFIRM/REJECT/INCONCLUSIVE); sample size; pre-arm bar.

## Response

### Hypothesis 1

- **Title:** PMUS Fed Mar `hike25` YES Level-Gap Convergence vs. CME ZQ Direct Curve (`fed-term-structure` / `level-gap`)
- **Mechanism:** PMUS Fed March `hike25` (`62/63`, mid `62.5c`) trades **11.1c below** ZQ Dec 23 close Mar direct (`73.6%`) while Jan (`88.5c` vs. `85.0%`, `+3.5c`) and Apr (`25.5c` vs. `22.8%`, `+2.7c`) both trade *above* ZQ. Because PMUS Mar `hike25` (`62.5c`) + `nochng` (`34.5c`) = `97.0c`, combined tail probability (`hike50+` + `cut`) is capped at `3.0%`. Accounting for ZQ’s `2x` linear weighting of a 50bp hike (`E[Δr_Mar]/25bp = P(hike25) + 2·P(hike50) - P(cut)`), even a worst-case `3.0%` `hike50` / `0%` `cut` implies ZQ `P(hike25) = 67.6%` (`+4.6c` vs. `63c` ask), and a central `2.0%` `hike50` / `1.0%` `cut` implies `70.6%` (`+7.6c` vs. `63c` ask). When CME ZQ reopens from the Christmas break (Dec 28) and macro liquidity returns into year-end / Dec 30 FOMC minutes, STIR-anchored pricing pulls PMUS/Kalshi March `hike25` up toward the ZQ direct curve (isolated as a **basis-convergence** trade, distinct from directional FOMC-minutes event-response bets `H-164/168/178/190/206`).
- **Counterparty:** (1) Retail/narrative traders on PMUS and Kalshi selling consecutive-hike risk (buying Mar `nochng` at `34/35`) on a "hike Jan, pause Mar, reassess Apr" heuristic that hollows out March relative to Jan/Apr; (2) cross-venue prediction-market MMs pegging PMUS Mar (`62/63`) to Kalshi Mar (`61/62`) rather than live STIR forwards while CME ZQ is closed Dec 24 midday–Dec 27.
- **Why-it-survives:** Kalshi’s `0.07` fee coefficient imposes `~1.65c` taker fee per side on a `62c` contract (`~4.3c` round-trip with `1c` spread), plus `~0.63c` 81-day capital lockup cost through March FOMC, deterring small cross-asset arbs during thin holiday week. PMUS’s 70% API taker rebate (`0.02085` coeff, expiring Dec 31) cuts entry friction to `0.49c`, opening a positive-EV window ahead of institutional return.
- **Economics:**
  - Gross edge vs. `63c` ask: **`+4.60c` (conservative tail bound) to `+7.60c` (central tail est.)** (`+10.6c` raw vs. ZQ `73.6%`).
  - Friction: Entry fee `0.02085 × 0.63 × 0.37 = 0.49c`; spread `1.0c` (already crossed at `63c` ask). If exiting aggressively on Dec 31 (before rebate expiry) at `~68c`: exit fee `0.45c` + `1.0c` spread = `1.45c` -> worst-case round-trip cost **`1.94c`**. (Passive Dec 31 limit exit: **`0.49c`** total fee.)
  - Net edge: **`+2.66c` to `+5.66c`** (aggressive round-trip) / **`+4.11c` to `+7.11c`** (passive exit).
  - Probationary size (**3 contracts**): Outlay `$1.89` + `$0.015` fee = **`$1.905` max loss** (strictly `<= $2.50` cap). Expected net PnL: **`+$0.08` to `+$0.17`** (aggressive exit) / **`+$0.12` to `+$0.21`** (passive exit).
- **Leg & Execution Details:**
  - **Ticker/Slug & Side:** PMUS Fed March 2027 FOMC `hike25` (`fed-mar-2027-hike25` / live March +25bp slug), **BUY YES**
  - **Live Bid/Ask:** `62c / 63c` (ref: PMUS Mar `nochng` `34/35`; Kalshi Mar `61/62`)
  - **Spread:** `1.0c`
  - **Fee:** `0.49c`/contract (`0.02085` net coeff; pre-Dec 31 70% API rebate)
  - **Size:** `3` contracts (`$1.905` max loss)
  - **Execution Route:** **PMUS YES-side IOC** (verified live; no NO-side gate required)
- **Catalyst:** Dec 28, 2026 CME ZQ post-Christmas reopen + institutional year-end rebalancing, with Dec 30 FOMC minutes acting as the liquidity/attention forcing event that re-anchors PMUS/Kalshi quotes to live ZQ.
- **Hard Window End Date:** **Dec 31, 2026, 16:00 ET** (mark-to-market exit prior to 70% rebate expiration; 5-day window).
- **Verdict Bar:** Measure **ZQ-adjusted basis convergence** `ΔB = (PMUS_mid_exit - ZQ_adj_exit) - (PMUS_mid_entry - ZQ_adj_entry)` to strip out macro rate shocks (cleanly orthogonal to directional minutes bets):
  - **CONFIRM:** `ΔB >= +3.0c` (basis closes by at least 3c) **AND** ZQ-hedged residual PnL after full round-trip friction `>= +1.5c`/contract.
  - **REJECT:** `ΔB <= 0.0c` (basis fails to narrow or widens through CME reopen + FOMC minutes) **OR** adjusted basis collapses `< +2.5c` at Dec 28 CME open solely due to ZQ moving down to PMUS (meaning PMUS was right and Dec 23 ZQ was stale).
  - **INCONCLUSIVE:** `+0.1c < ΔB < +3.0c` with positive but sub-hurdle convergence, OR PMUS liquidity/spread degrades to `>= 4c` preventing clean Dec 31 exit pricing.
- **Sample Size:** `N = 1` primary trade leg (`3` contracts) tracked across `16` intraday basis snapshots (every 6h, Dec 28–31) and benchmarked against the `N = 3` front FOMC meeting basis panel (Jan/Mar/Apr) to confirm March-specific trough compression.
- **Pre-Arm Bar:** On **Dec 28, 2026 (08:30–10:00 ET)** post-CME reopen, recompute live `P_ZQ_adj(Mar hike25)` from live `ZQG7`/`ZQH7`/`ZQJ7` mids using exact 2027 FOMC dates, explicit Mar 31 quarter-end EFFR adjustment, and live PMUS Mar `hike50`/`cut` quotes. **Arm ONLY if:** (1) `P_ZQ_adj(Mar hike25) - PMUS_ask >= +4.0c` (net `>= +2.0c` after worst-case round-trip); (2) PMUS Mar `hike25` ask `<= 64c` with spread `<= 2c` and top-of-book depth `>= 10` contracts; (3) kill immediately if pre-arm basis `< +4.0c` (proving Dec 23 ZQ `73.6%` was a stripping/holiday artifact).

---

### Hypothesis 2

- **Title:** PMUS BTC Weekly Jan 1 OTM Downside Tail Fade via YES-Side Ladder (`btc-vol` / `M-04`)
- **Mechanism:** Untested slot **`M-04` (BTC tail richness other expiries/strikes)** backed by the live anomaly screen (`BTC tail richness 5-day 27.04c` vs. `5c` bar; `BTC weekend compression 10.42%`). Quoted Jan 1 ATM shoulders (`$48k` `64/65`, `$51k` `32/33`) are too close to spot (`$49,296`) to carry meaningful tail premium (`$51k` implies ~63.5% IV vs. Deribit `1JAN27` 58–60% — only ~1c rich; `$48k NO` is already entered today). True 5-day tail richness concentrates in `1.1–1.6σ` wings (`$44k` / `$45k` downside, `$54k` / `$55k` upside). Crucially, fading the **downside** crash tail (`BTC < $44k` / `< $45k`) means **buying YES** (`BTC > $44k` / `> $45k`), bypassing the unverified PMUS NO-side execution route entirely while earning rapid 5.5-day theta decay through weekend vol compression into Jan 1 settlement. Using Deribit `1JAN27` ATM IV (`60%`) plus generous `+5–6pt` downside put skew and digital skew-slope adjustment (`P(S_T > K) = N(d_2) - Vega·dσ/dK`):
  - `$45k` (`-8.71%` OTM): `~86.5c` fair (`87.4c` at flat 60% IV).
  - `$44k` (`-10.74%` OTM): `~91.3c` fair (`92.5c` at flat 60% IV).
  If retail lottery demand prices downside `NO` tails `+4.5c` to `+6.0c` rich (consistent with 27c 5-day ladder tail richness), executable YES asks (`~82–83c` on `$45k`, `~87–88c` on `$44k`) offer `+3.5c` to `+6.0c` gross edge with near-zero quadratic fee (`0.22–0.29c`) and `0c` exit cost held to Jan 1 settlement. Also provides natural directional hedge to today's `$48k NO` entry.
- **Counterparty:** Retail crypto directional speculators and hedging buyers purchasing cheap (`8–18c`) downside crash `NO` tickets on PMUS without comparing implied tail probability to Deribit put spreads; thin PMUS holiday makers widening/shading high-probability YES bids (`82–90c`) to avoid asymmetric jump-risk inventory.
- **Why-it-survives:** (1) Capital efficiency barrier: tying up `83–88c` to earn `3.5–5.5c` looks unattractive to retail and small balance-sheet MMs (low nominal return per dollar locked, even though annualized ROI over 6 days is `>250%`); (2) cross-market Deribit-to-PMUS delta/gamma hedging requires options margin + discrete digital replication friction; (3) Kalshi/non-rebated taker fees (`~0.75–1.0c` at `85c`) erode thin tail edges, whereas PMUS’s pre-Dec 31 rebate cuts fee to `~0.25c`.
- **Economics:**
  - Target gross edge at executable YES ask (gated by Pre-Arm Bar): **`>= +3.50c`** (central expectation `+4.5c` to `+6.0c` per contract, e.g., `$45k YES` @ `<=83c` vs. `86.5c` fair; `$44k YES` @ `<=88c` vs. `91.3c` fair).
  - Friction (held to Jan 1 binary settlement): Entry fee `0.02085 × 0.83 × 0.17 = 0.29c` (`$45k`) / `0.02085 × 0.88 × 0.12 = 0.22c` (`$44k`). Spread `<= 2.0c` (already crossed on YES-side IOC entry). Exit fee = `0c`; exit spread = `0c`.
  - Net edge to settlement: **`>= +3.21c`** at pre-arm floor (**`+4.2c` to `+5.7c`** central case).
  - Probationary size (**2 contracts total: 1× `$45k YES` + 1× `$44k YES`**, or 2× single best qualifying strike in `$43k–$46k`): Outlay `~$1.71` + `$0.005` fees = **`~$1.72` max loss** (strictly `<= $2.50` cap). Expected net PnL: **`+$0.064` to `+$0.114`** over 6 days (`+3.7%` to `+6.6%` ROI).
- **Leg & Execution Details:**
  - **Ticker/Slug & Side:** PMUS BTC Weekly Jan 1, 2027 downside OTM strikes — target `btc-wk-jan1-45k` **BUY YES** & `btc-wk-jan1-44k` **BUY YES** (exact PMUS slug verified from live Jan 1 ladder; fallback `$43k`/`$46k` if `$44k/$45k` unlisted)
  - **Live Bid/Ask:** **Unquoted in Dec 26 brief** (brief quotes Jan 1 `$48k` `64/65` and `$51k` `32/33` only); target executable ceiling `<= 83c` ask (`$45k`) / `<= 88c` ask (`$44k`), spread `<= 2c`
  - **Spread:** `<= 2.0c` (pre-arm hard cap)
  - **Fee:** `0.22–0.29c`/contract (`0.02085` net coeff; pre-Dec 31 70% API rebate; `0c` at Jan 1 settlement)
  - **Size:** `2` contracts (`1` per strike across 2 downside wings; `~$1.72` max loss `<= $2.50`)
  - **Execution Route:** **PMUS YES-side IOC** (verified live; bypasses unverified Dec 30 NO-side build completely)
- **Catalyst:** Weekend realized-vol compression (`10.42%` historical compression) + 5.5-day theta decay crushing OTM crash-tail premium into **Jan 1, 2027 weekly binary settlement**.
- **Hard Window End Date:** **Jan 1, 2027 settlement** (with intermediate basis-convergence audit on **Dec 31, 2026, 16:00 UTC**; 6-day window).
- **Verdict Bar:** Because single high-probability (`~87–91%`) binary settlements have low statistical power on `N = 2`, primary evaluation uses **Deribit-benchmarked basis convergence** `B_t = PMUS_mid_t - Fair_Deribit_t` tracked daily across the qualifying Jan 1 downside tail ladder:
  - **CONFIRM:** Mean entry-to-Dec-31 basis across the qualifying downside tail strikes narrows by `>= +2.5c` (or `>= 60%` of initial basis) **AND** Deribit-replicated delta-hedged alpha through Dec 31 is `>= +2.0c`/contract after entry fee (with positive realized PnL if spot remains above strikes).
  - **REJECT:** Mean basis fails to narrow (`ΔB <= 0c`) through Dec 30–31 while spot stays `> $47k`, **OR** Deribit-hedged alpha `<= 0c` (indicating PMUS downside tail pricing reflected real jump risk omitted by Deribit spreads).
  - **INCONCLUSIVE:** BTC spot sells off below `$46,000` prior to Dec 30 (converting tail strikes into ATM gamma strikes before tail-richness decay can be isolated), **OR

## Muse red-team

H1 Mar hike25 basis convergence: (a)3 (b)4 (c)3 (d)3 (e)3 (f)3 (g)5 PASS — slug corrected to rdc-usfed-fomc-2027-03-17-hike25 (62/63 verified); tail legs hike50 1/2, cut25 3/4, cut50 1/2 (sum mids 103.5, Neon's 3.0% tail cap understates tails — Dec 28 pre-arm recompute + kill if basis <4c is the safeguard, H-098 construction lesson). Entered H-209.
H2 BTC wk downside tail YES fade: (a)2 (b)4 (c)3 (d)2 (e)1 (f)2 (g)4 KILL — live book falsifies premise: $45k YES 88/89 vs Neon fair 86.5 (target ask <=83 fails by 6c), $44k 90/91 vs fair 91.3 (net ~+0.08c), $46k 81/82 vs ~80.1 fair. PMUS ladder is rich vs Deribit across strikes (consistent H-208); repair flips to NO side = H-208 dupe. Viability gate fails.

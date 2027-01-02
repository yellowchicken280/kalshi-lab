# 2027-01-02 Gemini proposals (Neon role-swap)

Diagnosis: first call (--thinking-level high --max-output-tokens 32768 --retry) returned empty twice, finishReasons MAX_TOKENS, thoughtsTokenCount 32768 both attempts — thinking filled the whole budget. Bounded fix: one retry at --thinking-level low, same cap, succeeded. Transcript below is the low-thinking response; treat as Neon proposal with that caveat.

## Prompt

You are proposing TWO new prediction-market hypotheses for a research lab (Kalshi + Polymarket US "PMUS"). Date: 2027-01-02. PMUS rebate ended Dec 31; unrebated fees 0.07*p*(1-p) both venues.

Live books today (YES bid/ask cents): PMUS/Kalshi Fed Jan 27 hike25 91/92 nochng 7/8; Mar 17 hike25 70/71 (Kalshi 71/72) nochng 24/25; Apr 28 hike25 40/41 nochng 44/45 (Kalshi H0 48/49); Jun 9 hike25 42/43 nochng 48/49. Dec CPI PMUS gt-0.1% 48/49, gt0.0% 9/10, gt0.1% 1/2; Kalshi core T0.2 12/13, T0.3 2/3. ZQ strip Dec 31 close: Jan hold 10.4/hike 89.6, Mar buckets 2.0/25.7/72.3, mar27_hike step 80.7, Apr buckets 1.0/14.0/49.3/35.6. Cleveland Fed nowcast Dec headline +0.0048%, core +0.2407% (unchanged). BTC spot $46,672, Deribit ATM IV 72.1%, Kalshi KXBTCD daily sigma dev -17.1% vs Deribit today.

Scoreboard: 230 entries, 184 closed, 18 CONFIRMED. Top LIVE families: cross-venue (15% confirm), cpi-ladder (7%), btc-vol (6%), fed-term-structure (0% of 11), weather (18%), print-response (17%). DEAD, do not propose: sums/adding-up, attention, sports stale-book vs book consensus (PMUS wired, devs 0.5-1.7c; H-193/194/199 REJECTED), mirror-leg lag (H-186/219/220 REJECTED), Monday-reopen catch-up, lottery tails, level gaps without persistence. Anomaly screen today: FLAG BTC 5-day sigma -73.7% vs Deribit IV (stale construction; fresh daily read -17.1%), FLAG fed beta 0.67 vs bar 1.0; NOTE BTC 5-day tail richness 27.04c, BTC daily tail 6.93c, BTC weekend compression 10.42%, race-seats dev -4.91c.
Untested generalization slots: M-01 print-response on PPI (never cleanly scored), M-02 component-to-aggregate causal links, M-04 BTC tail richness other expiries, M-09 BTC IV-rise days without spot move, M-10 Fed tail legs vs ZQ buckets.
Already TESTING, do not duplicate: H-231 Dec CPI gt-0.1 vs nowcast, H-232 Mar nochng vs bucket (gap closed), H-233 BTC daily tail fade Jan 2-15, H-215 BTC weekend compression, H-179 JOLTS Jan 5 -> Mar, H-227 JOLTS -> Jun nochng, payrolls Jan 8 -> Mar (H-172/188), Jan nochng (H-201), Jun nochng (H-230), Apr asymmetric pass-through (entered today), Mar hike25 tail-adjusted basis (entered today), H-204 NFL Week 18, H-229 EPL Jan 1-2, H-228 NHL Jan 1, H-189 weather ensemble modal fade, H-197 BTC max-vega wing IV-rise, H-205 BTC weekend tails, H-206 Jun outer-tenor lag.
Last 3 days triage losers, do not recycle: Jan nochng vs ZQ level, claims->Mar mirror, BTC weekly wing, Fed tail fade vs SR3, claims Jan 7 -> Jan nochng, PPI Jan 14 -> Mar, FOMC Jan 27 nochng convergence.
Upcoming catalysts: NFL Week 18 Jan 2-3, JOLTS Jan 5, claims Jan 7, payrolls Jan 8, Dec CPI Jan 13, PPI Jan 14, FOMC Jan 27.

Propose TWO pitches, each with: mechanism (who misprices and why), Counterparty, Why-it-survives, Economics (expected edge vs fees+spread in cents, dollars at probationary size ~$2.50 max loss), catalyst within 1-4 weeks, exact leg (ticker/slug if known from above, else series) and side, current spread, hard window end date, verdict bar (CONFIRM/REJECT/INCONCLUSIVE with numbers), sample size, pre-arm bar. Presume the market is right; a pitch whose edge is inside the fee floor is dead. Prefer trade-track with recurring trigger or dated catalyst within 14 days.
## Response

### Pitch 1: Long Kalshi Dec Core CPI `T0.2` YES vs. Cleveland Fed Core Nowcast
*(Family: `cpi-ladder` [7% confirm] / Untested slot: `M-02` component-to-aggregate)*

* **Exact leg & side:** Buy YES on Kalshi Dec Core CPI `T0.2` (series `KXCPICORE`, Dec 2026 release; settles YES if BLS 1-decimal Core CPI MoM > 0.2%, i.e., ≥ 0.3% / unrounded ≥ 0.25%).
* **Current spread:** 12/13c (1c spread).
* **Mechanism:** Retail and cross-market participants anchor Dec Core CPI to Headline CPI, which is depressed by December energy/gasoline deflation (PMUS Headline `gt0.0%` is 9/10; Cleveland Fed headline nowcast is +0.0048%). They fail to separate sticky core shelter/services—where the Cleveland Fed Core nowcast sits at **+0.2407%**—from headline energy drag. With a typical core nowcast RMSE of ~7 bps, even applying a conservative 4 bps downward hair-cut for historical Cleveland Fed core bias (adjusted mean +0.20%) implies $P(\text{unrounded} \ge 0.25\%) \approx 24\%$ (unadjusted: ~45%) versus the 13c ask.
* **Counterparty:** Retail headline-anchoring flow and automated cross-market makers quoting Core off Headline without ingesting component-level (energy vs. shelter) nowcast divergence.
* **Why-it-survives:** Kalshi Core CPI books are thinner than Headline books, and under unrebated fees (`0.07*p*(1-p)`), institutional rates desks do not arbitrage $1k–$5k prediction-market books 11 days ahead of a print.
* **Economics:**
  * Entry: 13c ask + `0.07 * 0.13 * 0.87 = 0.79c` fee = **13.79c** all-in (held to Jan 13 settlement; 0c exit fee/spread).
  * Expected edge: Conservative fair value 24c → **+10.2c/contract** net edge (clears fee+spread floor by >12x).
  * Probationary sizing (~$2.50 max loss): **18 contracts** = $2.48 max loss; expected profit **+$1.84** (+74% EV on risk).
* **Catalyst:** BLS Dec CPI release, **2027-01-13 (8:30 AM ET)** (11 days).
* **Hard window end date:** **2027-01-13** (settlement at print).
* **Pre-arm bar:** Enter if Kalshi Core `T0.2` ask ≤ 15c AND Cleveland Fed Core nowcast remains ≥ +0.22% (no downward revision > 2 bps before entry).
* **Sample size:** $N = 1$ dated catalyst (probationary live trade; track alongside historical Cleveland Fed core-vs-headline divergence backtest $N \ge 12$ releases for family promotion).
* **Verdict bar:**
  * **CONFIRM:** Print settles YES (≥ 0.3% Core MoM) OR pre-print mid rallies to ≥ 22c (+8.2c net of fees/spread) on consensus/nowcast convergence.
  * **REJECT:** Print settles NO AND pre-print mid never exceeds 16c (market correctly priced a downward core surprise).
  * **INCONCLUSIVE:** Nowcast revises below +0.20% before Jan 13, invalidating the divergence prior to print.

---

### Pitch 2: Post-PPI Lagged Drift on PMUS Fed Apr 28 `hike25`
*(Family: `print-response` [17% confirm] / Untested slot: `M-01` PPI print-response; distinct from triage loser `PPI Jan 14 -> Mar`)*

* **Exact leg & side:** Directional (YES on hot surprise, NO on cool surprise) on PMUS Fed Apr 28 `hike25` (currently 40/41; Mar is excluded as a prior triage loser and already 70/71).
* **Current spread:** 40/41c (1c spread).
* **Mechanism:** PPI prints one day after Dec CPI (Jan 14 vs. Jan 13). Retail prediction-market participants treat the monthly inflation cycle as "over" after CPI and tune out PPI, even though PPI components (healthcare, portfolio management, airfares) feed directly into Core PCE—the Fed's actual target. Consistent with today's anomaly screen (`FLAG fed beta 0.67 vs bar 1.0`), ZQ/2Y rates reprice immediately at 8:30 AM ET on a PPI surprise while PMUS Apr 28 `hike25` under-reacts for 2–4 hours before macro-aware flow closes the beta gap.
* **Counterparty:** Passive resting liquidity on PMUS that does not auto-reprice off ZQ/SOFR futures on secondary tier-1 inflation prints.
* **Why-it-survives:** Unrebated fees (`~1.7c/side` near 40–50c) deter HFT/stat-arb bots from scraping small 1–3c PPI moves; edge only clears the fee floor on tail surprises where passive quotes lag by ≥ 5c.
* **Economics:**
  * Round-trip friction (at p ≈ 0.41 entry, p ≈ 0.47 exit): `1.69c` entry fee + `1.74c` exit fee + `1.00c` spread = **4.43c** total friction.
  * Expected edge: Conditional on pre-arm trigger (ZQ Apr implied move ≥ 5c, PMUS lag ≥ 5c), expected 2–4h catch-up is 6.5–8.0c → **+2.1c to +3.6c/contract** net edge.
  * Probationary sizing (~$2.50 max loss): **6 contracts** at 41c = **$2.46** max loss (or up to 25 contracts with a hard -10c stop-loss); at 6 contracts, expected profit **+$0.13 to +$0.22** per triggered event (probationary validation of M-01 before scaling).
* **Catalyst:** BLS Dec PPI release, **2027-01-14 (8:30 AM ET)** (12 days).
* **Hard window end date:** **2027-01-14 (12:30 PM ET)** (4-hour post-print exit).
* **Pre-arm bar:** Conditional trigger—**DO NOT ENTER** unless at 8:32 AM ET: (1) Core PPI MoM surprises consensus by ≥ |0.15%|, (2) ZQ Apr implied hike probability moves ≥ 5.0c, AND (3) PMUS Apr 28 `hike25` has moved ≤ 40% of the ZQ move, leaving a ≥ 5.0c residual gap.
* **Sample size:** $N = 1$ live print (Jan 14); recurring monthly trigger (next: Feb PPI) to build $N \ge 5$ triggered prints for full family validation.
* **Verdict bar:**
  * **CONFIRM:** Trigger fires and PMUS Apr 28 `hike25` closes ≥ 50% of the 8:32 AM ET ZQ gap within 4 hours, netting ≥ +1.5c/contract after all fees and spread.
  * **REJECT:** Trigger fires and PMUS fails to catch up (net P&L ≤ 0c after fees/spread) OR ZQ mean-reverts back to PMUS.
  * **INCONCLUSIVE:** Pre-arm bar not met (in-line PPI print or PMUS reprices instantly with beta ≥ 0.80 at 8:32 AM ET).

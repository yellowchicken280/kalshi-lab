# Gemini brainstorm triage — 2026-10-19

Model: gemini-3.8-flash (thinking-level low)

## Prompt

Red-team these five candidate prediction-market hypotheses for a Kalshi prediction-market research lab (demo/paper trading only — no real money). Context: the lab runs a daily hypothesis engine; the ledger already contains tennis underdog timing (H-001), festival buzz (H-003), weather ladders (H-004), NFL divisional underdogs (H-006), BTC round-number kink (H-010), BTC ATM vol (H-011), WS dead-leg staleness (H-014), pennant-winner momentum vs books (H-015), WS futures adding-up (H-016), NBA futures adding-up (H-017), Fed-blackout spreads (H-018), WS game moneylines vs books (H-019), Fed-blackout level drift (H-020), WS Game-1 rest/rust (H-024), NBA Kalshi-vs-PMUS cross-venue (H-025), Senate tail lottery vs model (H-026). Killed by verdict: CPI tail lottery premium (no premium found), primetime attention tightening, CPI-week spread tightening, in-play sports divergence (faded as saturated), YoY CPI staleness. Key constraint: the lab's Odds API free-tier quota is EXHAUSTED this month, so all five candidates below are designed free (Kalshi API + keyless feeds only).

CANDIDATE A — "Senate control vs the seat ladder": Kalshi's Senate-control market price deviates persistently (≥2c) from the control probability implied by the RSENATESEATS-27 seat ladder's own CDF. Mechanism: different market-maker sets quote the single control market vs the 21-leg ladder; retail flow concentrates in the control market while modelers trade the ladder; nobody arbitrages the mechanical link. Test: daily Oct 19–Nov 2, ladder-implied P(R≥50) vs control-market mid; predicts mean |dev| ≥2c; REJECT if ≤1c. Free (Kalshi only). Anchored to Nov 3 midterms.

CANDIDATE B — "December FOMC leg repricing lag": after the Oct 28 2pm ET FOMC decision, the December meeting legs' Kalshi-vs-FedWatch deviation decays with a half-life ≥2x the October legs' half-life. Mechanism: attention concentrates on the front meeting; fewer makers quote the far legs and they update on the SEP/dot plot with a lag. Test: snapshot Dec-leg and Oct-leg Kalshi mids + FedWatch probs at +1h/+4h/+24h/+48h post-decision; predicts Dec half-life ≥2x Oct's; REJECT if equal. Free (Kalshi + programmatic FedWatch feed). Anchored Oct 28.

CANDIDATE C — "NFL favorite-steaming into the Oct 25 slate": favorite-leg dev (Kalshi mid minus devigged book consensus) rises ≥1c on average from ~48h to ~2h before kickoff across the 9-game Oct 25 slate. Mechanism: recreational money piles onto favorites late in Kalshi's retail-heavy book while books hold the line on models. Test: paired dev change per favorite leg (48h-out vs latest pre-kickoff 2h-snapshot reads); predicts mean ≥+1c; REJECT if ≤0. Free — piggybacks the lab's running 2h snapshots (zero marginal cost; note the snapshots themselves are quota-paused until the Odds API resets). Anchored Oct 25.

CANDIDATE D — "October CPI ladder anchors on the hot September print": the KXCPI-26OCT ladder's fitted implied m/m sits ≥0.10 above the Cleveland Fed nowcast-implied October m/m persistently (retail carries September's hot 0.59% print forward; the nowcast mechanics disagree). Test: daily ~9am PT Oct 19–Nov 9, normal-CDF fit to two-sided October legs vs nowcast October m/m; predicts mean gap ≥+0.10; REJECT if ≤0. Free (Kalshi + nowcast feed). Anchored to the Oct CPI print Nov 10.

CANDIDATE E — "House control: Kalshi lags PMUS": Kalshi's House-control mid lags Polymarket US's House-control mid — regressing Kalshi's daily change on PMUS's lagged daily change gives a positive coefficient (t-stat ≥2). Mechanism: PMUS's deeper flagship politics books move first on news; Kalshi's thinner control book follows with a lag; the contracts aren't fungible so the lag persists. Test: daily Oct 19–Nov 2 both venues' House-control mids (verify both list the market; fail clean if not); REJECT if coefficient ≤0. Free (Kalshi + PMUS public gateway). Anchored Nov 3.

For each candidate, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort. Rank them best-first with one-line reasons and name the TWO strongest.

## Response

Here is the red-team evaluation across your four criteria (Mechanism Plausibility, Falsifiability, Novelty, and Edge/Effort Ratio).

---

### Candidate Evaluations

#### CANDIDATE A — Senate Control vs the Seat Ladder
* **Mechanism Plausibility (4/5):** Strong and grounded in structural market microstructure. The single-headline market attracts dumb retail attention and casual punters; the 21-leg ladder attracts quantitative market makers who don't always maintain programmatic cross-instrument arbitrage because synthetic package trades on Kalshi tie up collateral non-optimally.
* **Falsifiability (5/5):** Impeccable. The CDF arithmetic is purely mechanical. Either $\sum_{k=50}^{100} P(\text{seats}=k)$ equals the control market mid $\pm 2¢$ or it does not. Clean daily data from a single API.
* **Novelty vs Ledger (4/5):** Distinct. H-016/H-017 test mutually exclusive outcome sums within a single ladder; H-026 compares tails to external models. A is an **internal cross-contract structural parity** test between a derivative and its underlying distribution.
* **Edge / Effort Ratio (5/5):** Maximum efficiency. Zero third-party API dependencies, zero rate-limit risks, fully deterministic calculation, high data reliability.

#### CANDIDATE B — December FOMC Leg Repricing Lag
* **Mechanism Plausibility (3/5):** Real-world calendar bug: **There is no SEP / dot plot release at the October FOMC meeting** (SEPs occur in March, June, September, December). Dec repricing depends strictly on the statement/presser nuances. While far legs are thinner, claiming a 2x half-life decay requires robust post-event trading volume, which might just be illiquid wide spreads rather than an actual tradeable repricing curve.
* **Falsifiability (2/5):** Very weak. Four point-in-time snapshots ($+1\text{h}, +4\text{h}, +24\text{h}, +48\text{h}$) are far too sparse to fit an exponential half-life decay function with statistical validity ($N=1$ event). Bid-ask bounce alone will dwarf the measured decay signal.
* **Novelty vs Ledger (3/5):** Close cousin to H-018 and H-020 (Fed blackout pricing/drift).
* **Edge / Effort Ratio (2/5):** Poor. Complex programmatic scraping of FedWatch probabilities for an unstable $N=1$ event test.

#### CANDIDATE C — NFL Favorite-Steaming into the Oct 25 Slate
* **Mechanism Plausibility (4/5):** Highly plausible behavioral phenomenon; retail bias toward favorites ramps sharply leading into kickoff.
* **Falsifiability (1/5):** **Fatal Operational Flaw.** The prompt notes: *"note the snapshots themselves are quota-paused until the Odds API resets."* If the lab's Odds API free-tier is already exhausted this month, you **cannot** capture the devigged book consensus at $-48\text{h}$ and $-2\text{h}$ across those 9 games. You cannot claim zero marginal cost on an engine that is out of fuel.
* **Novelty vs Ledger (2/5):** Overlaps heavily with H-006, H-019, and the dead "primetime attention tightening" / "in-play divergence" threads.
* **Edge / Effort Ratio (1/5):** Unviable under current hard quota constraints.

#### CANDIDATE D — October CPI Ladder Anchors on Hot September Print
* **Mechanism Plausibility (2/5):** Flawed assumption. Institutional macro participants dominate inflation ladders; anchoring on the prior month’s top-line without adjusting for known high-frequency sub-components (used cars, energy, shelter lags) is rare. Furthermore, the Cleveland Fed Nowcast has well-documented systematic bias near turning points, so an observed gap often reflects nowcast error rather than Kalshi mispricing.
* **Falsifiability (4/5):** Clean, quantitative, and easily testable via daily parametric CDF fits vs. the Cleveland Fed scrape.
* **Novelty vs Ledger (3/5):** Moderately saturated; the lab has already killed multiple CPI hypotheses (CPI tail lottery, CPI-week spreads, YoY CPI staleness).
* **Edge / Effort Ratio (3/5):** Moderate. Easy public data pull, but high likelihood of chasing model discrepancy noise instead of tradeable alpha.

#### CANDIDATE E — House Control: Kalshi Lags PMUS
* **Mechanism Plausibility (4/5):** Polymarket's order-book liquidity and global crypto capital base dwarf Kalshi on flagship political races, frequently serving as the price discovery venue while Kalshi's US-only order book adjusts reactively.
* **Falsifiability (3/5):** Fragile test design. Using **daily changes** over a short 14-day sample ($N=14$ timesteps) yields practically zero statistical power (achieving a $t \ge 2$ with $df=12$ demands an implausibly high $R^2$). Lead-lag across modern prediction venues operates on minute-to-hour scales, not 24-hour daily boundaries.
* **Novelty vs Ledger (3/5):** Derivative of H-025 (NBA Kalshi vs PMUS cross-venue).
* **Edge / Effort Ratio (3/5):** Low marginal scraping cost via PMUS public endpoints, but severely handicapped by an underpowered daily regression framework.

---

### Scorecard Summary

| Candidate | Mechanism (a) | Falsifiability (b) | Novelty (c) | Edge/Effort (d) | **Total** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **A (Senate Ladder vs Control)** | **4** | **5** | **4** | **5** | **18** |
| **D (CPI Ladder vs Nowcast)** | **2** | **4** | **3** | **3** | **12** |
| **E (House Control: Kalshi vs PMUS)**| **4** | **3** | **3** | **3** | **13** |
| **B (Dec FOMC Lag)** | **3** | **2** | **3** | **2** | **10** |
| **C (NFL Favorite-Steaming)** | **4** | **1** | **2** | **1** | **8** |

---

### Ranked Hierarchy

1. **CANDIDATE A (Senate Ladder vs Control):** Best-in-class internal arbitrage test; bypasses all external quota limits, relies on pure mathematical CDF consistency, and exploits real retail-vs-market-maker segmentation.
2. **CANDIDATE E (House Control: Kalshi vs PMUS):** Viable cross-venue discovery thesis that uses free public endpoints, though the test window requires intraday hourly sampling rather than daily bins to find signal.
3. **CANDIDATE D (CPI Ladder vs Nowcast):** Fully free and runnable, but risks retreading a saturated CPI track where apparent spread reflects nowcast tracking error rather than retail anchoring.
4. **CANDIDATE B (Dec FOMC Lag):** Crippled by an $N=1$ event setup, a faulty factual premise (no Oct SEP/dot plot), and snapshot frequencies too wide to parameterize a half-life.
5. **CANDIDATE C (NFL Favorite-Steaming):** Dead on arrival because the Odds API free quota is exhausted, making book-devigged pairing unexecutable.

---

### The Two Strongest Hypotheses

* **CANDIDATE A** (Strongest overall): Pristine test mechanics with zero external dependencies and an undeniable structural no-arbitrage boundary.
* **CANDIDATE E** (Runner-up): Genuine market-microstructure thesis tapping accessible free gateways, provided the team tightens the sampling interval from daily to hourly.

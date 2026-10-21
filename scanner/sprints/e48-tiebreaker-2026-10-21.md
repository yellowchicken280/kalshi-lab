# E48 tiebreaker — 2026-10-21 (SPR-002)

## VERDICT: DEAD

Pre-registered rule, first branch: **any credible external distribution
putting P(R = 48) ≥ 17% kills the trade.** Polymarket (international)
lists an exact seat-count market for the 2026 Senate and quotes
**exactly-48 at 17.5%** (bid 17.0 / ask 18.0, mid 17.5; fetched
2026-10-21 22:47Z). Our copula's 11.2c fair is the outlier; the
external market consensus is high-teens, nowhere near the ≤14% the
RESOLVED branch required. Candidate A does not proceed. No orders were
placed; the T-002 hold stays exactly as it was.

Transparency note on the one sub-reading below the line: Polymarket's
legs sum to 104.65%, so its overround-normalized share for 48 is
16.72%. The quoted-price reading governs, for three reasons: (1) the
pre-registration asks what P a distribution "puts" on 48, and a market
puts its probability as its price; (2) every other number in this
investigation was treated the same way — Kalshi's E48 was judged on
its raw mid (22c), with normalization used only inside Check 1's shape
test; re-normalizing Polymarket after seeing the number would be
post-hoc rescue; (3) even the *bid* — the price a seller of the 48 leg
actually gets — is 17.0, at the threshold. And substantively it would
not matter: at P(48) = 16.7–17.5%, the Kalshi NO at 79c carries only
~+2.3–3.1c post-fee edge against the external benchmark (vs +9.6c
against our model) — below the written trigger's stressed gate and
inside the noise band. The ~10c dislocation was mostly model error.

Research only. Inputs: audit memo
`scanner/sprints/e48-audit-2026-10-21.md` and resolution
`scanner/sprints/e48-redteam-resolution-2026-10-21.md` (the two Argon
EXITs this test was designed to settle).

## Check 1 — Modal-mass bound (Kalshi ladder, fresh read 2026-10-21 ~15:52 PT)

Fresh orderbooks pulled live this session (orderbook_fp: bid lists
ascending, best bid = last, YES ask = 1 − best NO bid). E48 has
tightened slightly since the audit: bid 21 / ask 22, **mid 21.5c**.
E55–E57 bidless (ask 1c only), as before.

Normalization, stated plainly: legs with two-sided mids (B45 bucket at
its boundary value 44, A57 bucket at 58, E45–E54, E55–E57 excluded as
unpriced) sum to **103.0c**; each leg's share = mid / 103.0. Variants:
filling the three missing legs at half their 1c ask (total 104.5c),
and the 21:15Z watch-reads cross-check (total 106.0c).

| variant | mkt mean | mkt sd | E48 norm. share | best-fit disc.-normal mode | excess |
|---|---|---|---|---|---|
| fresh, priced legs | 48.21 | 2.78 | 20.87% | 14.25% | **+6.63 pts** |
| fresh, missing at ½-ask | 48.33 | 2.91 | 20.57% | 13.56% | **+7.02 pts** |
| watch-reads 21:15Z | 48.39 | 2.96 | 20.75% | 13.30% | **+7.46 pts** |

(The 1/(sd·√2π) approximation gives 14.37% at sd 2.78 — same answer.)
E48's raw 21.5–22c price, if it were the mode of a smooth
distribution, implies sd ≈ 1.8–1.9 seats. The ladder's own other legs
price sd ≈ 2.8. **So Check 1's factual claim stands in full: Kalshi's
ladder is internally inconsistent — no smooth unimodal distribution
with the width Kalshi itself prices elsewhere puts ~21% on one bin.**
The excess is 2–2.5× the pre-registered 3pt bar.

**The honest caveat, assessed as required.** The bound breaks if the
true distribution is genuinely multimodal / degenerate. That would
require the seat total to be substantially determined by one common
binary event (or a counting lattice with negative cross-race
correlation). The race-level inputs show no such structure: six-plus
races are priced as genuinely uncertain on their own terms (IA 42.5%
D, KS 39.5%, AK 75.5%, ME 63.5%, MI 68.5%, TX 66.5%, OHs 68.5%),
each carrying candidate/state-specific variance no single event
flips in lockstep; the known common factor (national environment)
correlates races *positively*, which widens the total and lowers the
mode — the opposite of a needle. A race priced near 50 (IA) is
ordinary uncertainty, not degeneracy. Conclusion: degeneracy is not
supported by evidence — **but Check 1 was never able to distinguish
"Kalshi's needle is fake" from "the true distribution has a modal
bump that Kalshi over-amplifies." That is exactly what Check 2 was
for.**

## Check 2 — External seat-count distributions

### (a) Polymarket (international) — exact seat-count market ✅ primary

Event 106193, "Republican Senate seats after the 2026 midterm
elections?", gamma-api.polymarket.com, fetched 2026-10-21 22:47Z
(event updatedAt the same minute; market open since Dec 18, 2025;
$3.2M event volume per Polymarket's own FAQ).

| R seats | price | | R seats | price |
|---|---|---|---|---|
| ≤47 | 40.5% | | 52 | 4.45% |
| **48** | **17.5%** | | 53 | 4.2% |
| 49 | 12.5% | | 54 | 2.75% |
| 50 | 11.5% | | 55 | 1.5% |
| 51 | 8.5% | | 56 | 0.7% |
| | | | 57+ | 0.55% |

Exactly-48 leg: last 17.5%, **bid 17.0 / ask 18.0**, liquidity
$196,599, leg volume $109,680. Sum of legs 104.65% → normalized share
16.72%. **P(R = 48) = 17.5% as quoted (16.7% normalized).** Note its
shape: 48 is also Polymarket's modal point and also bumps above its
49 leg (17.5 vs 12.5) — a milder version of the same modal premium,
on a wider overall distribution (≤47 bucket at 40.5%). The bump looks
cross-venue, not Kalshi-specific.

### (b) PredictionMarketPicks Senate simulator — independent of our copula

10,000 runs over Kalshi race prices (Oct 21, 5:07 PM ET) with a 35%
national-swing dependence model — a different dependence structure
from our Gaussian copula, though the marginals are Kalshi's, so it is
independent of the *model*, not of the *venue's race prices*.
Distribution reconstructed from the site's published histogram bars
(axis ≤40…64+ verified against printed labels): mean D+Ind 51.87,
sd 3.64, **P(R = 48) = P(D+Ind = 52) ≈ 11.5%** — smooth-consistent
(its own modal bound ≈ 11.0%). This one agrees with our copula.

### (c) Bounds only (not counted as full distributions)

- **Dugas model** (Substack, forecast of Oct 13): central estimate
  52–48 D, 80% range for Dem seats 49–55 → implied sd ≈ 2.34 → any
  smooth distribution with that width has mode ≤ **~17.0%**. A bound,
  not a published P(=48); it does not clear the RESOLVED bar either.
- **Crosstab** (20,000 sims, polling averages + ratings + shared
  national error — genuinely independent inputs; updated Oct 21):
  published mode is 52–48, but the exact modal percentage is not
  extractable from the page (chart renders client-side, no data in
  source). Recorded as unfound-exact.

## Application of the pre-registered verdict

- DEAD branch: Polymarket (credible: independent venue, exact
  seat-count market, deep two-sided liquidity) puts P(R=48) at
  **17.5% ≥ 17%**. → **DEAD.** Our model is the outlier.
- RESOLVED branch: fails at the first condition (not all externals
  ≤14%) even though Check 1's excess (+6.6 to +7.5 pts) clears its
  >3pt bar easily.
- The two externals straddle our fair (11.5% simulator vs 17.5%
  Polymarket) — but the rule was written for exactly this situation
  and names the market distribution as the arbiter. Applied
  mechanically, as pre-registered.

**What this means for the book:** the red-teams' core claim — that a
smooth copula cannot see the modal mass at exactly 48 — is, on the
external evidence, *substantively right about the level* (the world
prices ~17%, not 11%) even though Kalshi's own 22c still overstates
it. The remaining Kalshi-vs-Polymarket gap (~3.5c gross, ~+2.3c
post-fee on the NO) is a different, smaller trade than the one
audited, does not meet T-002's written stressed gate, and is not
pursued under this sprint. SPR-002's candidate A is closed;
per the resolution doc, the sprint's remaining paths are the
FOMC/WS backups. T-002's trigger and hold are untouched.

## Provenance

- Kalshi ladder: live public-API orderbook reads, this session
  (2026-10-21 ~15:52 PT); cross-checked against
  `scanner/results/watch-reads-20261021-2115Z.json`.
- Polymarket: gamma-api.polymarket.com event 106193, fetched
  2026-10-21 22:47Z.
- Simulator histogram: predictionmarketspicks.com/midterms-2026,
  fetched 2026-10-21; bar heights are rendered values, so 11.5%
  carries ±~0.3pt reconstruction tolerance.
- Forecaster bounds: regulatoryintelligence.substack.com (Dugas,
  Oct 13 forecast); crosstab.vote/senate-forecast (updated Oct 21).
- No repo code added (one-off scripts in /tmp); no orders; no thesis
  or hold modified.

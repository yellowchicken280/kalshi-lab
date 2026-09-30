# Paper-trading theses

Every demo order needs a thesis id from this file. A thesis states the edge,
the trigger, and how it dies. No thesis, no trade.

Status values: `research` (being built) · `armed` (watching for trigger) ·
`live` (position open) · `closed` (done, see journal) · `dead` (invalidated).

---

## T-001 — Senate control consistency (parts vs whole)
- **Status:** research
- **Hypothesis:** Kalshi's per-race Senate markets (SENATE\<ST\>-26-D) and its
  aggregate control market (CONTROLS-2026-D) are priced by different crowds and
  can disagree with each other beyond what correlation justifies.
- **Edge source:** `senate_model.py` — Gaussian-copula aggregation of race
  marginals with calibrated correlation (rho=0.65). The market's whole should
  equal the model's implied whole; persistent gaps are mispricing, not views.
- **Entry trigger:** |implied P(Dem control, rho=0.65) − control-mid| ≥ 8¢ AND
  ≥10/14 competitive races on executable Kalshi quotes AND control leg spread
  ≤ 6¢. (Polymarket's 62.5¢ control price is a second reference, not the venue.)
- **Size:** ≤10 contracts, ≤$20 notional per trigger.
- **Invalidation:** race quotes move to close the gap; coverage drops below
  trigger; model assumption breaks (e.g. candidate dropout changes race set).
- **Notes:** 2026-10-01: per-race books unquoted overnight; first real read
  expected from the morning scan.

## T-002 — Senate seat-count ladder vs simulated distribution
- **Status:** research
- **Hypothesis:** RSENATESEATS-27 legs (exact R seats E45–E57 + B45/A57 tails)
  form a full distribution that can be compared leg-by-leg against the
  senate_model simulated seat distribution. Tails are usually mispriced
  because nobody simulates them.
- **Edge source:** same copula model; compare model P(R seats = k) vs each
  leg's mid. Flag legs where |model − market| ≥ 10¢ with spread ≤ 8¢.
- **Entry trigger:** TBD after first quotable read of the ladder.
- **Size:** ≤5 contracts per leg, ≤3 legs per thesis.
- **Invalidation:** leg quotes converge to model; race inputs go stale.
- **Next step:** add `--dist` output to senate_model.py printing P(R=k).

## T-003 — Kalshi↔Polymarket politics pairs
- **Status:** research
- **Hypothesis:** the same political event priced on Kalshi and Polymarket can
  diverge beyond resolution-language differences; Polymarket is the deeper
  book, Kalshi the thinner one.
- **Edge source:** `polymarket_compare.py` curated pairs (resolution wording
  manually verified). Current pair: Warsh-out-as-Fed-Chair (Kalshi 1.5¢ vs
  Poly ~2.0¢, no flag).
- **Entry trigger:** deviation ≥ 5¢ on a verified pair, both sides quotable,
  resolution language confirmed equivalent.
- **Size:** ≤10 contracts.
- **Invalidation:** wording mismatch found on re-read; volumes too thin to exit.
- **Next step:** curate 5–10 more pairs (Fed meetings, midterms margins).

## T-004 — Sportsbook consensus vs Kalshi game markets
- **Status:** research
- **Hypothesis:** devigged Pinnacle/DK/FanDuel consensus is sharper than
  Kalshi's thin sports book; stale Kalshi quotes deviate ≥6¢ from consensus.
- **Edge source:** `odds_compare.py`.
- **Entry trigger:** deviation ≥ 6¢, Kalshi leg quotable with spread ≤ 10¢,
  game not started.
- **Size:** ≤10 contracts.
- **Invalidation:** line moves at books before fill; game starts.
- **Notes:** matcher needs work on Kalshi's parlay/cross-category schemas
  before this is armed. No game markets were listed in recent scans.

---

## Closed / dead
(none yet)

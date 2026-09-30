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
- **Notes:** 2026-09-30: per-race books unquoted even at midday; first real
  read whenever books wake up. Senate theses stay armed; T-005/T-007 cover
  the quotable board meanwhile.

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
- **Next step:** `--dist` output added (a61e7be); waiting on first quotable
  ladder read.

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

## T-005 — Record-leg broken-quote fade (career props)
- **Status:** armed
- **Hypothesis:** market-maker quoting on extreme record legs (Henry 18,356+,
  Mahomes/Allen 89,215+) is thin and occasionally prints broken quotes an
  order of magnitude from any defensible fair value. Fading the broken side
  captures the dislocation before the quote is pulled.
- **Edge source:** comp-based fair-value bound from public career totals +
  historical age comps. Henry: ~13,300 yards (9th all-time, passed Dickerson
  9/27/26), age 32, needs ~5,100 more — no RB has ever gained 5,000+ yards
  after age 32 (Gore ~3,960 post-32, Emmitt ~3,190 post-32). Fair ≤ 8¢.
- **Entry trigger (ALL):** (a) two-sided quote present; (b) YES bid ≥ 30¢ on a
  record leg with comp-based fair ≤ 8¢ (bid ≥ ~4x fair); (c) spread ≤ 40¢.
  Action: SELL YES into the bid (taker).
- **Size:** ≤5 contracts, single leg. Worked example (9/30 morning print
  60/98): sell 5x @ 60¢, fair 5% → EV ≈ +$2.66 after ~9¢ fees.
- **Invalidation:** quote pulled before fill; rules re-read changes the leg's
  meaning — re-verify `rules_primary` = regular season before every trade
  (verified 9/30); material news is quote-driven here, not news-driven.
- **Notes:** resolves at retirement — years away. Demo lesson: capital lockup.
  Evidence: 9/30 08:46 PT scan, KXNFLCAREERRSHYDS-DHENRY-18356 @ 60/98; gone
  by 4:15pm — quote ephemerality is the dominant risk, so this runs as a
  standing screen, not a one-off.

## T-006 — Mahomes ladder vs QB aging-curve survival model
- **Status:** research (model needs building)
- **Hypothesis:** the six Mahomes legs form a survival curve; an independent
  age-based QB yardage model prices each leg better than the ladder's implied
  conditionals. Informational edge candidate: the ladder may not fully price
  the 2025 ACL tear — the 60k leg at 63.5¢ implies ~6 more 4,000-yard seasons,
  the 70k leg at 38.5¢ needs 8+ healthy seasons post-ACL.
- **Edge source:** new model build (`career_model.py`): P(reach N) =
  P(accumulate N−36,505 before retirement), calibrated on QB comps with a
  post-ACL adjustment. Context (verified 9/30): tore ACL+LCL 12/14/25 vs
  Chargers, surgery next day; 2025 was his career worst (3,587 yds, 22 TD,
  11 INT, 14 starts); turned 31 Sept 2026; back Week 1 2026, 812 yds in 3
  games, Chiefs 3-0. Career total 36,505 TBD at model build.
- **Entry trigger:** |model fair − executable mid| ≥ 12¢ on any leg with
  spread ≤ 12¢ (9/30 morning Mahomes spreads were 5–9¢, mids 96.5/87/63.5/
  38.5/16.5/5.5, monotone).
- **Size:** ≤10 contracts per leg, ≤2 legs.
- **Invalidation:** model recalibration (re-injury / sharp 2026 decline);
  spreads widen beyond 12¢; rules change.
- **Next step:** build the aging-curve model; validate implied conditionals
  against 3–5 historical QB careers first.

## T-007 — CPI cross-year term-structure consistency
- **Status:** armed
- **Hypothesis:** linkcheck verifies *within*-event monotonicity but never
  compares the same strike across years. 10+ years out there is no
  year-specific information: P(CPI above X% in Dec 2035) vs Dec 2036 vs Dec
  2037 should be nearly identical. Same-strike gaps across adjacent years are
  mechanical mispricings, not views.
- **Edge source:** structural (far-future inflation expectations have no term
  structure) + anchor: 10Y TIPS breakeven (FRED T10YIE 2.35% on 9/23/26)
  bounds the above-2.5/3.0% legs' plausibility. Series KXUSCPIYEAR: 10 events
  (Dec 2028–2037), 13 legs each "12-month % change in CPI-U (NSA) in
  December 20XX above X%", X = 0.0–6.0 in 0.5 steps, resolves on the
  initially-reported December print.
- **Entry trigger:** same strike K, adjacent years Y/Y+1: |mid(K,Y) −
  mid(K,Y+1)| ≥ 10¢ with both legs spread ≤ 25¢. Action: take the cheap side
  vs fair ≈ pair average (buy YES on cheap leg, or sell YES on rich leg).
- **Size:** ≤5 contracts per leg pair.
- **Invalidation:** spreads widen beyond 25¢ or quotes go one-sided/stale;
  TIPS breakeven regime shift (re-anchor fair).
- **Notes:** resolves a decade out — demo lesson: capital lockup. Evidence:
  9/30 morning 35FEB01-T5.5 mid 12.5 vs 37FEB01-T5.5 mid 13.5 — consistent,
  no trigger. Expect rare but clean triggers.

---

## Closed / dead
(none yet)

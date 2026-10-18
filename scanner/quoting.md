# Quoting Plan Template

A quoting plan authorizes a thesis to place **resting (maker) orders** instead of
(or in addition to) marketable takes. Marketable-only remains the default;
a thesis may quote IFF it carries a filled-in copy of this plan and the plan
clears the normal arming gates (methodology.md, Quoting rule). The hard
guardrails ($5/order risk-based, 10/order, 15/ticker, $10/day loss kill, kill
switch) apply to quoting too.

Copy this file to `scanner/quoting_<THESIS>.md`, fill in every [BRACKETED]
section, and get it reviewed (Argon) before any resting order is placed.

Why quote at all: makers pay no taker fee on most Kalshi series (and PMUS
pays a maker *rebate*), resting orders can earn Liquidity Incentive Program
payments, and quoting both sides harvests the spread instead of paying it.
The cost is adverse-selection risk (getting filled when the fair moved
against you) and inventory risk — which is what this plan prices in.

---

## 1. Fair-value source [REQUIRED]

State exactly where the quote mid comes from. It must be the same fair value
the thesis already uses for marketable triggers — quoting does not get a
second, looser fair.

- [THESIS], fair value = [SOURCE, e.g. "Cleveland Fed nowcast via nowcast_watch.py"]
- Refresh cadence: [e.g. "every 2h watch run, plus on nowcast change events"]
- Fair-value uncertainty (1-sigma, in cents): [e.g. "~19c for T-009 legs"]
  This drives the spread (section 2). If you cannot quantify uncertainty,
  you cannot quote — use marketable takes instead.

## 2. Spread policy [REQUIRED]

Quotes are placed symmetrically around fair, widened for uncertainty and
skewed for inventory (section 3):

```
bid = fair - half_spread - skew
ask = fair + half_spread - skew
```

- Base half-spread: `max([MIN]c, [K] x fair_uncertainty)`
  - [MIN]: floor in cents, e.g. 2c. Covers residual fees and the minimum
    compensation for providing liquidity.
  - [K]: uncertainty multiplier, e.g. 0.15. A 19c-uncertainty fair with
    K=0.15 gives ~2.9c half-spread → 3c after the floor.
- [WHEN TO WIDEN]: e.g. "double the half-spread in the 30 min after a
  scheduled data release; widen 50% if the book's touch spread exceeds 10c
  (thin book = toxic flow risk)."
- Maker rebate / incentive offset: [e.g. "Kalshi maker fee is 0 on this
  series; Liquidity Incentive Program payments (section 7) are tracked
  separately and do not narrow the spread."]

## 3. Per-side inventory cap and skew [REQUIRED]

- Hard per-ticker cap: 15 contracts (guardrail, not raisable here).
- Thesis position max: [e.g. "5 per leg for T-009"].
- Quoting inventory bands for [TICKER]:
  - |pos| <= [SOFT, e.g. 3]: quote both sides at full size.
  - [SOFT] < |pos| <= [HARD, e.g. 5]: quote only the reducing side
    (the side that flattens inventory).
  - |pos| = [HARD]: no new quotes; working orders canceled.
- Skew: `skew = [SKEW_FACTOR, e.g. 0.5c] x position` (signed YES exposure).
  Long 4 → both quotes shift down 2c, encouraging sells and discouraging
  further buys. Skew never overrides the hard bands above.
- Quote size per order: [e.g. "2 contracts"] — must satisfy 10/order and
  the risk-based $5/order (buys: count x price; sells: count x (100-price)).

## 4. Stale-quote cancel conditions [REQUIRED]

A resting quote is a free option to the market; pull it when the world moves.

- Cancel/replace all quotes when fair value moves by >= [X, e.g. 2c]
  since placement.
- Cancel/replace on a timer every [N, e.g. 15] minutes regardless.
- Cancel immediately if the market touch trades through our quote
  (we are stale and about to be adversely selected).
- Cancel-all triggers (no re-quote until reviewed): kill switch file
  appears, thesis invalidation rule trips, [THESIS-SPECIFIC, e.g. "nowcast
  feed goes stale >24h"], or day realized loss exceeds $10.
- Maximum quote lifetime: [e.g. "one watch cycle (2h)"] — no quote
  survives past its review window.

## 5. Fill tracking (P&L correctness)

The journal P&L reader (`_compute_journal_pnl_events`) treats journaled
orders as filled. For resting orders that is wrong until they actually fill.

- Every quoting session must poll fills and journal them:
  `{"kind": "fill", "order_id": ..., "filled_count": ..., "avg_price_c": ...}`
- Until fill rows exist for a quoting thesis, its P&L rows are provisional.
- Partial fills: journal each partial fill; the lot tracker consumes them
  in order. Cancel the remainder via the harness so a `cancel` row exists.
- [THESIS]: fill poll cadence [e.g. "every 5 min while quotes are working"].

## 6. Liquidity Incentive Program

Resting orders that meet the per-market Target Size on both sides may earn
a share of that market's daily incentive pool (program runs through
2027-01-01; see methodology.md). Track incentive payments as a SEPARATE
line from trading P&L — they are a market-making subsidy, not edge, and
must never be used to justify narrowing the spread below section 2.

- [THESIS]: expected pool per market $[X]/day, our likely share [Y]%,
  i.e. ~[Z]c/day. [Or: "not pursued; our size is below Target Size."]

## 7. Arming path

- Paper-quote first: [e.g. "2 weeks of simulated fills on demo, or replay
  historical book snapshots if available"].
- Graduation bars are the standard ones (methodology.md §2): the spread
  policy must show positive fee-adjusted P&L net of adverse selection.
- The quoting plan itself is reviewed (Argon) as a code-adjacent change
  before the first resting order.

---

## Worked example: T-009 (CPI ladder vs nowcast) — ILLUSTRATIVE, not armed

1. **Fair:** Cleveland Fed nowcast via `nowcast_watch.py`; e.g. T0.3 fair
   33.46c at nowcast 0.2688. Uncertainty ~19c (model sigma).
2. **Spread:** half_spread = max(2c, 0.15 x 19c) = max(2, 2.85) = 3c.
   T0.3 quotes: bid 30.5c, ask 36.5c (before skew). Widen 2x for 30 min
   after CPI/PCE prints.
3. **Inventory:** thesis max 5/leg. Bands: |pos|<=3 both sides size 2;
   3<|pos|<=5 reducing side only; =5 flat. Skew 0.5c/contract.
4. **Stale:** cancel/replace if nowcast-implied fair moves >=2c; 15-min
   timer; cancel-all on nowcast staleness >24h or invalidation.
5. **Fills:** poll every 5 min while working; journal fill rows.
6. **Incentives:** KXCPI legs are thin; Target Size likely unmet at our
   size — tracked, not counted on.
7. **Arming:** paper-quote 2 weeks, then probationary arming per §2b.

Note the tension this example exposes: T-009 is currently NO ADD per the
2026-10-12 EXIT standing decision, so quoting it would need that decision
revisited first. The template does not override standing decisions.

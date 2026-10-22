# PMUS pair candidates — from full catalog enumeration (2026-10-22)

**Status: CANDIDATES ONLY for T-003 review.** Nothing in this file is
VERIFIED and `pmus_pairs.json` is deliberately untouched. These candidates
exist because the 2026-10-22 discovery overhaul enumerated the full PMUS
catalog (`scanner/results/market_index.json`) instead of trusting the
hand-built 13-pair registry — the registry had none of these.

All rule texts below were fetched live from both venues on 2026-10-22.

---

## 1. GOP Senate seats — exact-count ladder (headline candidate)

- **Kalshi:** `RSENATESEATS-27` — 15 legs: B45 (below 45), E45–E57 (exact),
  A57 (above 57).
- **PMUS:** event 59842 `senate-gop-2026-11-03` — 13 markets:
  `scc-senate-gop-2026-11-03-{lte45,46,47,48,49,50,51,52,53,54,55,56,gte57}`.

### Leg map

| PMUS leg | Kalshi leg | Relation |
|---|---|---|
| 46 … 56 (exact) | E46 … E56 | **1:1 exact** (11 legs) |
| lte45 (≤45) | B45 (≤44) + E45 | synthetic (2 Kalshi legs) |
| gte57 (≥57) | E57 + A57 (≥58) | synthetic (2 Kalshi legs) |

### Resolution-equivalence note (both rule texts read in full)

- **Same underlying:** Republican seat count in the 120th Congress arising
  from the Nov 3, 2026 midterms.
- **Kalshi rule (per leg):** "If the Republican party has exactly N Senate
  seats on **Feb 1, 2027**, then the market resolves to Yes." A
  point-in-time holdings test on Feb 1, 2027 (close 2027-02-01T15:00Z).
  No attribution machinery in the rule text.
- **PMUS rule:** settles on the seat count "as a result of the 2026 United
  States midterm election," sourced from state electoral authorities and
  the U.S. Senate, with explicit attribution rules: seats are attributed
  to the party **under which the member was elected** (a member-elect who
  switches party or vacates between election day and the organization of
  Congress still counts for the elected party); runoffs determine
  attribution even after November; seats not contested count for the
  party holding them on election day; vacant seats with no scheduled
  election count for the most recent holder's party; independents count
  if they caucus or announce intent to caucus, with a Jan 4 fallback
  after which an unannounced independent counts for nobody. Market end
  2027-01-15.
- **Where they can diverge** (small probability, real basis): (a) a
  senator-elect switches party before Feb 1, 2027 — PMUS counts the
  elected party, Kalshi counts whoever holds the seat on Feb 1; (b) a
  seat is vacant on Feb 1, 2027 (death/resignation, no special election
  yet) — PMUS still attributes it, Kalshi's "has N seats" plausibly does
  not count a vacant seat; (c) an independent announces caucus intent
  between Jan 4 and Feb 1 — PMUS excludes (post-deadline), Kalshi
  includes.
- **Assessment for the reviewer:** identical in every ordinary outcome;
  divergence needs a switch/vacancy edge case in a ~3-month window.
  Near-equivalent, NOT identical. Recommend T-003 decides whether the
  edge-case basis is acceptable; do not assume VERIFIED.

### Snapshot at discovery (2026-10-22)

<!-- SNAPSHOT -->
Snapshot of the 11 exact pairs, fetched 2026-10-22 ~07:45 PT (PMUS
gateway BBO; Kalshi public orderbook):

| Leg | PMUS bid/ask | Kalshi bid/ask | Mid gap (PMUS − Kalshi) |
|---|---|---|---|
| 46 | 0.09/0.10 | 0.09/0.10 | 0.0c |
| 47 | 0.11/0.12 | 0.12/0.13 | −1.0c |
| 48 | 0.20/0.21 | 0.20/0.23 | −1.0c |
| 49 | 0.11/0.12 | 0.09/0.11 | +1.5c |
| 50 | 0.11/0.12 | 0.11/0.12 | 0.0c |
| 51 | 0.06/0.07 | 0.06/0.07 | 0.0c |
| 52 | 0.05/0.06 | 0.05/0.06 | 0.0c |
| 53 | 0.04/0.05 | 0.03/0.04 | +1.0c |
| 54 | 0.02/0.03 | 0.01/0.02 | +1.0c |
| 55 | 0.02/0.03 | 0.01/0.02 | +1.0c |
| 56 | 0.01/0.02 | —/0.01 | n/a (no Kalshi bid) |

The two books are tightly aligned — no executable cross-venue gap on
any exact leg at snapshot time (consistent with the lab's pair
literature: post-fee gaps are usually ≤0). Checked on the correct
sides: a lock-in costs PMUS ask + Kalshi NO ask (= 1 − Kalshi YES
bid), or Kalshi YES ask + PMUS NO ask (= 1 − PMUS bid); computing
both directions for all 11 legs gives a cheapest lock-in of
**1.00–1.02 per pair everywhere** — no gross arb even before fees.
For the E48 leg specifically: PMUS ask 21c + Kalshi NO ask 80c =
101c at snapshot time. (At T-012's entry the night before, the NO
fill was 79c against a 21c PMUS ask = 100c gross — still no hedge
profit after fees.) Careful with sides: 77c on the Kalshi book is
the NO *bid* (1 − YES ask 23c), not the ask a hedge would pay.
T-012's reference remains the deeper PM *global* book (17.5c mid at
entry), not PMUS.

---

## 2. Dem Senate seats — cumulative strikes vs exact legs (synthetic)

- **PMUS:** event 122145 `senate-demst-2026-11-03` — 7 markets, all
  **cumulative ≥ strikes**: `gte45, gte47, gte49, gte51, gte53, gte55,
  gte57` (odd strikes only).
- **Kalshi:** `KXDSENATESEATS-27` — 10 legs: exact 45–52 (tickers
  `-45`…`-52`, no E prefix), `ABOVE52` (≥53), `BELOW45` (≤44).
- **Relation:** no 1:1 legs. Each PMUS ≥k leg equals the sum of the
  Kalshi exact legs ≥ k (the Kalshi ladder partitions the outcome
  space, modulo overround): e.g. PMUS ≥45 ↔ 1 − Kalshi BELOW45;
  PMUS ≥51 ↔ Kalshi exact 51 + 52 + ABOVE52.
- **Rules basis:** same structural difference as §1 — Kalshi is a
  Feb 1, 2027 point-in-time test ("exactly N Senate seats on Feb 1,
  2029" template, 2027 for this event); the PMUS demst description was
  verified to use the same elected-party attribution template as §1.
- **Assessment:** usable only as synthetic (multi-leg) pairs; hedging
  one PMUS leg needs up to 3 Kalshi legs. Weaker candidate than §1.

## 3. House Republican seats — range buckets vs cumulative strikes

- **PMUS:** event 59841 `hrep-rep-2026-11-03` — 12 markets, cumulative
  ≥ strikes 180–235 in steps of 5.
- **Kalshi:** `KXRHOUSESEATS-27` — 11 legs: Below 193, 5-wide buckets
  193-197 … 233-237, Above 237. (The plain `RHOUSESEATS` series exists
  but had **0 open markets** when probed 2026-10-22.)
- **Relation:** strikes fall *inside* Kalshi buckets (≥195 splits the
  193-197 bucket; ≥200 splits 198-202, …), so every synthetic pair
  straddles a bucket boundary. No clean synthetic either.
- **Rules basis:** Kalshi legs resolve on seats held Feb 1, 2027;
  PMUS hrep text uses the same attribution template (verified for the
  gte180 leg: elected-party attribution, runoff attribution, Jan 4
  independent-caucus fallback; sourced from state authorities and the
  U.S. House).
- **Assessment:** weakest of the three. Listed for completeness; a pair
  here needs bucket-splitting assumptions, not just fee math.

## 4. Also surfaced by the enumeration (no action proposed)

- `usse-midterms-2026-11-03` (PMUS Senate control) — already a VERIFIED
  T-003 pair against Kalshi CONTROLS-2026. No change.
- Turnout / margin-of-victory events exist on PMUS for every Senate
  race (`usseto-*`, `ussemov-*`). No Kalshi counterpart series was
  found in the full Kalshi series enumeration as of the 2026-10-22
  index build — phrased deliberately: not in index, not "doesn't
  exist"; a direct series probe is the check if this ever matters.
- PMUS also lists a Democratic House seats event alongside
  `KXDHOUSESEATS` on Kalshi — same bucket/strike mismatch family as
  §3; not written up in detail.

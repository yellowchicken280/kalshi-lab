# Market-discovery overhaul — 2026-10-22

## What was wrong

Existence claims ("market X doesn't exist on venue Y") were being made
from **hand-built registries and single search calls**:

- The T-003 `pmus_pairs.json` registry (13 hand-verified pairs) was
  treated as if it were the PMUS catalog. It is a pair list, not a
  catalog. On 2026-10-22 Muse told Vinny Polymarket US "doesn't even
  list" an exact-Senate-seats market; PMUS lists the full ladder
  (event 59842) — Vinny's screenshot caught it.
- PMUS `/v1/search` was used as an existence test. It is **incomplete**:
  it missed the Senate-seats event entirely.
- Kalshi existence was probed one `series_ticker=` at a time, and the
  unfiltered `/markets` cursor sweep is unreliable (silent cursor
  loops/truncation — AGENTS.md), so "probe returned empty" kept being
  read as "doesn't exist."
- Same failure family three times before: CONTROLH (Kalshi), the
  Ningbo Open (sibling venue unchecked), a World Series leg
  (Cleveland) written up as missing before mundane explanations were
  exhausted.

## The new design

**`scanner/market_index.py`** builds **`scanner/results/market_index.json`**
by full enumeration, never search:

- **PMUS:** `GET gateway.polymarket.us/v1/events?closed=false&limit=100
  &offset=N` until a short page (the `category` param is ignored by the
  gateway; `active=true` is unreliable; `closed=false` is the correct
  filter). Events embed their markets. The gateway cuts large urllib
  responses mid-stream (IncompleteRead at ~9 MB), so pages are fetched
  via curl with `--retry 5 --retry-all-errors`, and every page is
  checkpointed (`results/.market_index_work/`) so a killed run resumes
  with `--resume`.
- **Kalshi:** `GET /series` returns **all series in one call** (no
  cursor) — the deterministic skeleton. Market level comes from
  `GET /events?status=open&with_nested_markets=true` cursor pagination
  with guards learned from the /markets sweep failures: repeat-cursor
  break, dedup by event ticker, page cap, wall-time budget, per-page
  checkpoint + resume. The multivariate parlay universe does not flow
  through `/events` at all (zero KXMV* events in the sweep) — see
  blind spots.

**`scanner/market_find.py`** is the only sanctioned existence check.
It queries the index with normalized fuzzy matching (case/punctuation
insensitive, GOP↔Republican / Dem↔Democratic synonyms, whole-token
number matching) and prints matches with venue + identifiers + **index
age**. `--live` fetches current BBOs for top matches (PMUS gateway BBO;
Kalshi orderbook via the live client through the CA tunnel).

## Index stats (build of 2026-10-22)

<!-- STATS -->
- **PMUS:** 4,506 open events, 27,149 markets — complete (empty final
  page), 80 s.
- **Kalshi:** 15,337 series (one `/series` call), 15,481 open events,
  162,524 market records — events sweep **complete** (78 pages, cursor
  exhausted, no repeats), 232 s.
- **Total:** 220,491 records, 124 MB JSON; full refresh ≈ 5.2 min.
  Counts drift by small amounts between builds (venue churn); three
  independent full builds agreed to within ~0.3%.
- Verification anecdote: "world series champion" returns the PMUS
  outright legs and Kalshi WS markets; a direct `series_ticker=KXMLBWS`
  probe confirms Kalshi currently has **0 open** WS-outright markets
  (it runs the TB–MIL matchup-outcome event instead) — the index's
  silence and a direct venue probe agree, which is what a trustworthy
  "not there" looks like.

## How existence questions are answered from now on

1. Query `market_find.py` first. Quote its result **with the index
   age**.
2. No match → say **"not found in index as of \<build time\>"** —
   never "doesn't exist." Then either refresh the index
   (`market_index.py`, resumable) or probe the venue directly
   (PMUS: enumerate/filter events, never `/v1/search`; Kalshi:
   `GET /series` for the series list, then a per-series
   `series_ticker=` market probe — a single empty probe is evidence
   about the probe, not the venue).
3. For a specific Kalshi ticker, a direct `GET /markets/{ticker}` read
   settles it — enumeration gaps do not apply to direct reads.

## Remaining blind spots

- **Kalshi market level is bounded by the events sweep.** If a run
  hits its page cap / time budget, meta flags `kalshi.complete=false`
  and the tail of the event ordering is unindexed; `market_find`
  prints INCOMPLETE next to the venue. Series level is always complete
  (single call), so "does a series exist" is never a blind spot.
- **The parlay universe is outside this index.** The `/events` sweep
  returned zero KXMV* events: the millions of multivariate parlay legs
  behind the 5M+ `/markets` count are not exposed as nested event
  markets. Existence questions about a specific parlay leg can only be
  settled by a direct `GET /markets/{ticker}` read.
- **PMUS events that are open but `closed=false`-filtered oddly**: the
  enumeration trusts the gateway's `closed` flag; an event mislabeled
  closed would be missed. Mitigation is the direct slug/id fetch,
  which bypasses listing filters entirely.
- **Index staleness**: markets open/close between builds. `market_find`
  prints the index age and warns past 24h; `--live` BBO fetches are
  the freshness check for anything that matters.
- **Kalshi categories with no series at all** (ad-hoc markets not under
  a series) would not appear even in a complete events sweep if the
  events endpoint also omits them; none are known, and the direct
  ticker read remains the fallback.

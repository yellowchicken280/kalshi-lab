# Cross-venue market pairing: research + system (2026-10-12)

## What was built

A general Kalshi <-> Polymarket US pair pipeline, superseding the
politics-only `pmus_discover.py`:

- **`scanner/pair_discover.py`** — rule-based structured matchers
  (senate, senate-special, governor, Fed, senate-control) plus a fuzzy
  fallback. Probes Kalshi `series_ticker=` directly (the open-market
  sweep is unreliable for discovery) and matches against the PMUS
  open-markets snapshot. Every candidate lands in
  `results/pair_candidates.jsonl` with BOTH resolution wordings
  attached and status PROPOSED. Nothing auto-promotes.
- **`scanner/pair_review.py`** — `list` / `show` / `promote` / `reject`
  for the candidate queue. Promotion appends a VERIFIED entry to
  `pmus_pairs.json` with a written resolution-equivalence note (the
  audit trail).
- **`scanner/pmus_pairs.py`** — the read-only executable-gap screener
  now handles same-slug NO sides (buying NO @ q == selling YES @
  100-q, so executable buy-NO = 100 - yes_bid). New registry pairs
  flow into the 2h watch automatically.
- **Registry: 6 -> 13 pairs.** New: FOMC Oct 2026 no-change, FOMC Oct
  2026 hike-25bp (macro), OH Senate special, GA/MN/NH Senate, CA
  Governor (Becerra). All 13 screen cleanly; no pair shows a positive
  executable edge right now (edges -2c to -9c). Closest: OH special
  dir B at -2c (Kalshi Dem 59/60 vs PMUS dem 56/57).

## What the literature/chatter says (web-derived, verify before citing)

Full report: `~/workspace/research_notes/
prediction-market-cross-venue-pairing-20261013-0144/report.md`
(20 GitHub repos, 7 papers/posts, all URLs inside).

1. **Mechanical cross-venue arb is largely unprofitable at retail.**
   Fee floor ~2-3.5c/contract at 50/50; natural spreads 0.5-3c sit
   below breakeven (jetmendoza30, oracle3 break-even tables, tinli:
   only 9.9% of 788k pair-ticks positive after exact taker fees).
   Our screen agrees: zero positive edges across 13 pairs.
2. **The binding problems are matching + rule divergence, not
   prices.** jklein07 rejected 11/25 lexically near-identical pairs
   (44%) on rule text alone; ruleguard found 7/341 settled "same"
   pairs that settled opposite on rules. Gebele & Matthes (2026) call
   it "semantic non-fungibility": persistent 2-4% deviations are
   structural, not informational.
3. **Structured keys beat fuzzy titles** (pytheum: ~140k pairs from
   deterministic keys + gates, publishes precision). Our rule-based
   matchers follow this; fuzzy is fallback only.
4. **Mids overstate edge; spread-crossing is the honest signal.**
   frahank's "profitable" strategy dissolved into a bid/ask
   normalization bug. We never use mids in trigger math.
5. **Genuine edges persist** (median ~7 min, up to 6.6 days); capacity
   binds, not latency (tinli). Our 2h screen cadence is fine for
   persistent gaps; we are not and should not try to be latency arb.
6. **Mismatch-probability bound** (jklein07): a convergence trade with
   margin m cents needs P(rule mismatch) < m/(100+m). At 2c margin
   that is <2% — which is why the written resolution note per pair
   is load-bearing, not paperwork.
7. **Both our venues are CFTC-regulated US exchanges** (Kalshi,
   PMUS/QCEX). The oracle-divergence horror stories (UMA vs
   internal team, Chainlink vs CF Benchmarks 5.7-6.2% disagreement)
   are mostly about international Polymarket. Our rule risk is lower
   but not zero.

## What it means for us

- T-003 stays paper-only with manual paired execution. The literature
  says the arb surface is thin; our 13-pair screen confirms it
  locally. The value of the system is (a) catching the rare genuine
  5c+ dislocation fast, and (b) widening the hypothesis surface —
  every new pair is a new relative-value thesis candidate, not just
  an arb leg.
- The next widening: international Polymarket as reference-only
  (already partially via polymarket_compare.py), sportsbook
  consensus for sports pairs (dozor: PM+Kalshi rarely disagree with
  each other; the volume is prediction-market-vs-sportsbook), and
  PMUS sports pairs (23 open in the snapshot: WS champ, NFL champ,
  MLB awards — Kalshi equivalents not yet mapped).
- Pair-level paper trading (not just gap screening) is the missing
  piece for the probationary arming path: marked-to-market paper
  edges on triggered pairs are the observations the Bayesian update
  needs. Next build: `paper_pair.py` that paper-trades FLAGged pairs
  in the journal when the screen fires.

## Caveats

- The literature is almost entirely Kalshi <-> *international*
  Polymarket. Kalshi <-> PMUS is less studied; our fee math uses
  PMUS's official 0.0695 taker schedule (confirmed empirically
  2026-10-08), not the comparison-page figures in the report.
- Chatter sources (dev.to, blogs) are practitioner anecdotes, not
  peer review. Treat numbers as directional.

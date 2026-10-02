# Hypotheses ledger

One new hypothesis every day, tested on a rolling window, scored honestly.
Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi lists.

## Rules

1. **Mechanism first.** Every hypothesis states *why* the pattern would exist
   (who is mispricing, what friction causes it). No vibes-only hypotheses.
2. **Falsifiable.** Each has a metric, a window, and a sample size that would
   change our minds. "Tennis feels off" is not a hypothesis.
3. **Forward by default.** Kalshi serves no historical intraday prices, so
   movement hypotheses test forward (days/weeks each). Cross-sectional
   hypotheses (mispricing across markets *right now*) can test immediately.
4. **One verdict each.** CONFIRMED / REJECTED / INCONCLUSIVE — with the numbers.
   A rejected hypothesis is a win; it cost us measurement, not money.
5. **No hypothesis trades real money.** Paper only until the ledger earns it.
6. **Upcoming-anchored.** Every hypothesis names its next scheduled catalyst
   within roughly 1–4 weeks (a match, a meeting, a release, a data print, a
   festival). The test window starts at a date on the calendar, not "sometime."
   If there is no upcoming event to test against, it is not today's hypothesis.

## Format

### H-NNN — title
- **Proposed:** YYYY-MM-DD
- **Status:** PROPOSED / TESTING / CONFIRMED / REJECTED / INCONCLUSIVE
- **Market(s):** series tickers
- **Hypothesis:** one sharp sentence.
- **Mechanism:** why this pattern would exist.
- **Test:** metric, window, sample size, data source, credit cost if any.
- **Result:** numbers when available.
- **Verdict:** ...

---

### H-001 — Tennis underdogs shorten into match time
- **Proposed:** 2026-10-01
- **Status:** TESTING
- **Market(s):** KXATPMATCH, KXWTAMATCH
- **Hypothesis:** Kalshi tour-level underdogs systematically shorten (their YES
  price rises) in the final 2 hours before a match relative to book consensus.
- **Mechanism:** recreational money chases longshots late; Kalshi's retail-heavy
  book absorbs it while sharper books hold the line.
- **Test:** tennis_clv.py snapshots every 2h; compare dev_c (consensus minus
  Kalshi mid) at >4h vs <2h before commence, per underdog leg. Need ~30
  underdog-leg snapshots. ~3 Odds API credits/snapshot while tournaments active.
- **Result:** first snapshot 2026-10-01: 16 legs, mean |dev| 1.22c, max 2.5c.
  Too early for a verdict.
- **Verdict:** pending.

### H-002 — Books and Kalshi diverge more in-play than pre-game
- **Proposed:** 2026-10-01
- **Status:** TESTING
- **Market(s):** KXNFLGAME
- **Hypothesis:** |Kalshi mid minus book consensus| is larger during NFL games
  than in the hours before kickoff.
- **Mechanism:** different update latencies; books suspend around big plays;
  Kalshi market makers go stale mid-game.
- **Test:** clv_tracker.py live mode on PIT@CLE 2026-10-01 (5-min snapshots
  17:10–20:30 PT, ~40 credits); live_report compares pre-kickoff vs in-play
  divergence distributions.
- **Result:** pending (game tonight).
- **Verdict:** pending.

### H-003 — Festival-to-release drift in awards markets
- **Proposed:** 2026-10-01 (Vinny's example)
- **Status:** PROPOSED
- **Market(s):** Kalshi Best Picture winner, series **KXOSCARPIC**
  (event KXOSCARPIC-27 = 99th Oscars; 41 open legs as of 2026-10-01.
  Pattern: KXOSCAR+PIC/ACTO/ANIMATED/... found via kalshi.com market page.)
- **Hypothesis:** Best Picture favorites that premiere well at festivals
  systematically shorten between festival debut and wide release, then give
  some back after public release.
- **Mechanism:** critics/industry voters move first on festival buzz; the
  public-release wave brings contrarian/recreational money the other way.
  Two-phase drift, not one.
- **Test:** anchor on the 70th BFI London Film Festival, Oct 7–18 2026.
  Identify awards-contender films premiering there; record their Kalshi
  Best Picture (or relevant category) YES prices at (a) Oct 7 festival open,
  (b) Oct 18 festival close, (c) wide release date, (d) +14d. Two-phase read:
  does buzz shorten them (a)->(b), and does the public-release wave give some
  back (c)->(d)? Need ~8-10 films for a read. Free (Kalshi only).
- **Result:** —
- **Verdict:** pending. Series confirmed 2026-10-01; LFF lineup mapping is the
  next step (daily cron).

### H-004 — Daily weather ladders overprice warmth
- **Proposed:** 2026-10-01
- **Status:** PROPOSED
- **Market(s):** KXHIGHNY (and other KXHIGH* city dailies)
- **Hypothesis:** the full ladder of 1-day high-temp buckets prices ~2°F warmer
  than the NWS forecast implies.
- **Mechanism:** observed 2026-10-01: whole KXHIGHNY ladder sat ~2°F warmer
  than NWS; retail anchors on "feels like" / yesterday's temp, not the forecast
  distribution.
- **Test:** each morning, record NWS forecast high vs the probability-weighted
  mean of the Kalshi ladder; track the bias across ~14 days x several cities.
  Free (Kalshi + NWS).
- **Result:** —
- **Verdict:** —

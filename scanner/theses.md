# Paper-trading theses

Every demo order needs a thesis id from this file. A thesis states the edge,
the trigger, and how it dies. No thesis, no trade.

Status values: `research` (being built) · `armed` (watching for trigger) ·
`live` (position open) · `hold-only` (existing position managed per exit rules; no new entries) ·
`closed` (done, see journal) · `dead` (invalidated).

## LIVE-ARMED (real money)

Vinny approved live auto-trading 2026-10-02 (Kalshi) and 2026-10-12
(Polymarket US — same level, same rules). Only theses listed here may
place new live entries, by `live_trade.py` (Kalshi) or `pmus_trade.py`
(Polymarket US). Arming and disarming is autonomous per methodology
§2/§2b/§3 — new theses arm when the graduation bars clear mechanically
(or the probationary path clears), theses demote to WATCH on the
viability dials; every change gets a digest line with the evidence.
Guardrails (in code, per venue): $5 max notional/order, 10 contracts/order,
15 contracts/ticker-or-slug, $10/day realized-loss kill, kill switch,
--marketable (never rest blind on a thin book in auto mode).
PMUS live orders additionally require the key-rotation interlock
(~/.polymarket_us/key_rotated) — no live PMUS trading until the
exposed Oct-2026 key is rotated.

- T-001, T-002, T-005, T-008
- T-003 is a Kalshi↔Polymarket PAIR — never trade either leg alone.
  Paired execution goes live autonomously once a reviewed paired-trade
  harness exists (both legs placed atomically, within per-venue
  guardrails); until then the screener stays read-only and reports the
  signal.

## HOLD-ONLY (open positions, no new entries)

Theses with standing EXIT / no-new-entry decisions where existing live
positions are held and managed strictly per their invalidation and exit
rules (no new live entries may fire):

- T-007 — holding +5 YES `KXUSCPIYEAR-29FEB01-T1.5` (2026-10-12 standing decision: no new entries; exit per invalidation rules).
- T-009 — holding +5 YES `KXCPI-26OCT-T0.3` and +5 NO `KXCPI-26OCT-T0.4` (2026-10-12 standing decision: no new entries; exit per invalidation rules / standing close-trigger).

---

## T-001 — Senate control consistency (parts vs whole)
- **Status:** armed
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
  the quotable board meanwhile. Caveat (2026-10-17): deliberately armed,
  though it has never fired and therefore has no paper-trade history behind
  the arming.

## T-002 — Senate seat-count ladder vs simulated distribution
- **Status:** armed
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
  ladder read. Caveat (2026-10-17): deliberately armed, though it has never
  fired and therefore has no paper-trade history behind the arming.

## T-003 — Kalshi↔Polymarket politics pairs
- **Status:** research
- **Hypothesis:** the same political event priced on Kalshi and Polymarket can
  diverge beyond resolution-language differences; Polymarket is the deeper
  book, Kalshi the thinner one.
- **Edge source:** `polymarket_compare.py` curated pairs vs international
  Polymarket (resolution wording manually verified). Current pair:
  Warsh-out-as-Fed-Chair (Kalshi 1.5¢ vs Poly ~2.0¢, no flag).
  `pmus_pairs.py` + `pmus_pairs.json` — executable cross-venue screen vs
  **Polymarket US** (own CFTC books, USD-settled; auth + buy/sell verified
  2026-10-08). Six verified pairs: TX/ME/AK/IA/MI Senate races + Senate
  control. Edge math uses executable prices only (never mids):
  dir A = buy X on Kalshi @ yes_ask + buy not-X on PMUS @ comp ask;
  dir B = buy X on PMUS @ ask + buy not-X on Kalshi @ (100 − yes_bid);
  edge = 100 − legs − fees. Fees: Kalshi ceil(0.07·p·(1−p)), PMUS
  ceil(0.0695·p·(1−p)) per contract/share — near-identical; PMUS maker
  rebate is −0.0125·p·(1−p) (paid to rest). Paper log:
  results/pmus_pairs.jsonl; FLAG ≥ 5¢, NOTE ≥ 2¢. Runs inside the 2h watch.
- **Entry trigger:** executable edge ≥ 5¢ on a verified pair, both sides
  quotable, resolution language confirmed equivalent.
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
  standing screen, not a one-off. History: 9/30–10/01 sold 4x @ 60¢ resting,
  canceled with zero fills (quote pulled). 2026-10-01 08:15 PT: trigger
  re-fired — book back at 60 bid / 1¢ no-bid (implied ask 99¢), spread 39¢;
  rules re-verified (regular season). Sold 4x YES @ 60¢
  (order 01a0f807-dce0-759d-b9a6-79d117e8434b), resting, est fee 7¢.
  2026-10-01 14:15 PT: YES bid pulled again (book one-sided: no YES bid,
  NO bid 40 → implied YES ask 60); resting sell canceled with zero fills,
  thesis stays armed — re-place if the 60¢ bid returns.
  2026-10-01 22:15 PT: prod book 7 bid / 16 ask — no bid ≥ 30¢, no trigger.
  2026-10-02 08:15 PT: prod book YES 7 / NO 16 (implied YES ask 84) — bid 7¢,
  no trigger.
  2026-10-02 14:12 PT: prod book YES 7 x200 / implied ask 99 (NO bids 1–84;
  NO 16 x64 sits mid-book) — bid still 7¢, no trigger. Demo quote on this
  leg not needed (no bid ≥30¢ to fade).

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
- **Status:** hold-only (2026-10-12 standing EXIT decision; holding +5 29FEB01-T1.5, no new entries)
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
- **Standing decision 2026-10-12:** weekly red-team returned EXIT (capital
  lockup, spread friction, term-structure critique). Vinny: HOLD the live
  +5 29FEB01-T1.5; exit only per invalidation rules above. Noted: the
  term-structure critique has teeth — the "no term structure" claim was
  written for 10+ years out, but the traded pair is 2028/29 where
  year-specific information exists.
- **Notes:** resolves a decade out — demo lesson: capital lockup. Evidence:
  9/30 morning 35FEB01-T5.5 mid 12.5 vs 37FEB01-T5.5 mid 13.5 — consistent,
  no trigger. Expect rare but clean triggers.
  2026-10-01 22:15 PT: raw adjacent-year mid gaps up to 48¢ exist (e.g. 34T4.0
  mid 49.5 vs 35T4.0 mid 18.5) but every flagged pair has spread 38–97¢ or
  one-sided quotes — trigger-invalid on the ≤25¢ spread rule. Structural
  thesis stands; execution needs tight pairs, which are rare here.

## T-008 — NFL moneyline vs sportsbook consensus (Week 5)
- **Status:** armed
- **Hypothesis:** Kalshi's NFL moneylines are quoted by a tight MM (1–2¢),
  but the *level* can deviate from the devigged multi-book consensus — and
  with 4–5 days to resolution, the test scores fast.
- **Edge source:** `odds_compare.py` — devigged Pinnacle/DK/FanDuel consensus
  vs executable Kalshi quotes. Series KXNFLGAME: all 14 Week 5 games
  (Oct 4–5), all 28 legs quoted 1–2¢ on 9/30 ~5pm PT with depth from hundreds
  to 100k+ contracts (e.g. NO 56/57, ATL 43/44; DET 64/65, CAR 35/36;
  KC 64/66, LV 34/36; BAL 85/86, TEN 14/15). Rules: "If [team] wins the ...
  game originally scheduled for Oct 4, 2026, then the market resolves to Yes"
  — pure moneyline. NOTE: tie-game resolution not specified in rule text;
  re-read before any trigger.
- **Entry trigger:** |consensus-implied prob − Kalshi mid| ≥ 6¢ on either leg
  of a Week 5 game, Kalshi spread ≤ 3¢, game not started.
- **Size:** ≤10 contracts per game, ≤2 games per weekend.
- **Invalidation:** sportsbook line moves to close the gap before fill; key
  injury news breaks (re-run consensus); game starts.
- **Expected resolution:** Oct 4–5, 2026 (4–5 days).
- **Notes:** this is T-004 with a live book. Depth means fills are not a
  constraint. Repeats weekly — the fastest feedback loop on the board.

## T-009 — October CPI ladder vs Cleveland Fed nowcast
- **Status:** hold-only (2026-10-12 standing EXIT decision; holding +5 T0.3 / +5 NO T0.4, no new entries)
- **Hypothesis:** the 12-leg October CPI ladder should track the Cleveland
  Fed's daily m/m nowcast; legs far from the nowcast-implied distribution are
  mispriced, and any executable monotonicity inversion is mechanical.
- **Edge source:** Cleveland Fed Inflation Nowcasting (daily, public) mapped
  to P(CPI m/m > X%) under N(nowcast, 0.19²). Sigma calibrated 2026-10-06
  from FRED (S-001): 138 months m/m CPI, std 0.27; first-release revision
  noise 0.02; see scanner/results/fred_cpi_backtest.json. (Was 0.13 —
  too tight vs empirical volatility.)
  secondary screen: within-ladder monotonicity on executable quotes. Series
  KXCPI-26OCT: "Will CPI rise more than X% in October 2026?" (m/m,
  single-decimal), X = −0.1 to 1.0; all 12 legs quoted 9/30 ~5pm PT,
  spreads 1–7¢ (T0.2 74/78, T0.3 40/43, T0.4 4/11, tails 1–2¢ with 6k–15k
  depth). Resolves on the October CPI print (~Nov 10).
- **Entry trigger (either):** (a) |nowcast-implied P − leg mid| ≥ 8¢ on any leg
  with spread ≤ 5¢; (b) executable mid-inversion ≥ 2¢ between adjacent legs
  with ≥50 contracts depth on both sides of both legs.
- **Size:** ≤5 contracts per leg, ≤2 legs.
- **Invalidation:** nowcast revises to close the gap; spreads widen beyond
  trigger; BLS methodology note changes the leg's meaning (re-read rules).
- **Standing decision 2026-10-12:** weekly red-team returned EXIT. Vinny:
  HOLD live +5 T0.3 / -5 T0.4; no new entries (no leg meets the 8c
  trigger). Red-team's invalidation claim rejected: the rule is "nowcast
  revises to close the gap" and the nowcast has NOT revised (0.2693 for
  days) — market convergence toward the nowcast is the trade working,
  not invalidation. Exit per invalidation rules above only.
- **Expected resolution:** ~Nov 10, 2026 (~41 days; scorable on price
  convergence well before).
- **Notes:** 9/30 ladder internally consistent except a 1¢ T0.6/T0.7
  mid-inversion — no trigger. Watch T0.2 and T0.3, the nowcast-sensitive
  middle.

## T-010 — October FOMC: Kalshi vs Fed funds futures
- **Status:** closed (invalidated 2026-10-02; exit ~breakeven price, -7c fee)
- **Position:** 2026-10-01 20:25 PT: bought 5x YES KXFEDDECISION-26OCT-H25 @ 27¢
  (order 01a0fa9c-4f18-7af1-8027-25292ba91390, filled immediately; $1.35
  notional, ~7¢ taker fee). Trigger: FedWatch (data as of Oct 1) 62.1%
  maintain -> 37.9% implied hike vs Kalshi H25 mid 26.5¢ (quote 26/27) =
  11.4¢ gap (H0 73¢ vs 62.1% = 10.9¢ gap, same dislocation). Even the
  stale Sep-30 FedWatch read (34.87% hike) gives 8.4¢ >= 8¢ trigger.
- **Hypothesis:** Kalshi's October decision legs should track CME
  FedWatch-implied probabilities; the hike/maintain margin is the contested
  question (dot plot pencils in one more hike, meeting unspecified).
- **Edge source:** CME FedWatch October-meeting probabilities vs
  KXFEDDECISION-26OCT-H0 (64/65 on 9/30 ~5pm PT) and -H25 (34/35); cut legs
  ~0–1¢. Legs sum ~99¢ (mutually exclusive, consistent). Rules: "If the
  Federal Reserve does a Hike of 0bps on October 28, 2026." Context: Fed
  hiked Sept 16 to 3.75–4.00%, median dot 4.1% end-2026.
- **Entry trigger:** |FedWatch-implied P − Kalshi mid| ≥ 8¢ on H0 or H25.
  (9/30: FedWatch ~37% hike vs Kalshi 34.5¢ — 2.5¢ gap, no trigger.)
- **Size:** ≤10 contracts, single leg.
- **Invalidation:** Fed speaker reprices the meeting; CPI/PPI prints shift
  hike odds; spread widens beyond 3¢.
- **Expected resolution:** Oct 28, 2026 (28 days).
- 2026-10-02 06:15 PT: INVALIDATION FIRED — NY Fed Pres. John Williams said
  "no need for urgency" on another hike (Sep 29-30); CME FedWatch Oct-2 read
  ~71% maintain (~29% hike) vs Kalshi H25 now 14/19 (mid 16.5, 5c spread —
  also trips the "spread beyond 3c" invalidation). Closed: sold 5x YES @ 27c
  (order 01a0fcc0-5be0-75a0-873c-9962cb9fd3cb), breakeven on price, ~-7c fee
  => realized ~-14c net for the trade. DEMO ARTIFACT CAVEAT: the close filled
  at 27c because the DEMO book (YES bids 23-27c, deep) never repriced after
  Williams — prod's live book is 14/19. The flat close is a stale-book gift,
  not a real mark: true P&L vs prod is ~(16.5-27)*5 = -$0.52. Lesson: demo
  exits on liquid series can ride stale quotes; prefer closing BEFORE the
  move when invalidation is foreseeable, or mark exits against prod.
  Thesis closed — the "Kalshi underprices hike vs FedWatch" read is dead;
  the market now UNDERPRICES hike vs FedWatch on the other side (16.5 vs 29),
  but re-entering would need a fresh thesis on why the market (not FedWatch)
  is wrong, not a revival of this one.

## T-011 — NYC high-temp daily vs NWS forecast
- **Status:** closed (settled YES 2026-10-02; +$4.68 realized: 5x YES @ 6¢ avg, ~2¢ fee)
- **Position:** 2026-10-01 02:15 PT: bought 5x YES KXHIGHNY-26OCT01-B75.5 @ 6¢
  (order 01a0f6bf-a570-7965-8a68-a6ffae9efb30, filled immediately; $0.30
  notional, ~2¢ taker fee). Resolves on today's CLINYC max obs (~tonight).
- **Hypothesis:** the NYC temp ladder's 1–2¢ quotes can deviate from the NWS
  point forecast's implied bucket probabilities on the eve of resolution.
- **Edge source:** NWS NYC point forecast (high temp) → Gaussian error model
  over the six buckets; compare vs executable mids. Series KXHIGHNY-26OCT01
  (resolves Oct 1 per The Weather Company's recorded max temp at CLINYC):
  5 of 6 legs quoted 1–2¢ on 9/30 ~5pm PT (e.g. <75° at 32/33).
- **Entry trigger:** |forecast-implied P − leg mid| ≥ 10¢ on any leg with
  spread ≤ 3¢.
- **Size:** ≤5 contracts.
- **Invalidation:** forecast update closes the gap; obs already recorded.
- **Expected resolution:** Oct 1, 2026 obs (closes Oct 2) — 1-day test.
- **Notes:** leg resolves per The Weather Company's obs, not NWS; they should
  agree to the degree, but verify on any trigger. 2026-10-01 02:15 PT entry
  note: B75.5 is the *between 75–76°F* bucket (floor 75/cap 76), not
  below-75.5 — corrected from the 9/30 notes. NWS period forecast 76°F +
  Central Park hourly max 75°F → Gaussian σ≈2–2.5 gives P([75,76]) ≈ 19–30%
  (higher if TWC records integer degrees); market offered 5/6. Whole ladder
  coherently priced ~2°F warmer (mode at B77.5, T75 only 12/28), so the
  market is NOT tracking NWS — it likely follows TWC's own forecast. This
  trade is NWS-vs-market, not a mechanical dislocation; scored tonight on
  the obs. Watch for anchor drift: if the market never tracks NWS, the
  thesis edge source needs re-anchoring to TWC.
- 2026-10-02 00:15 PT: market closed 2026-10-02T05:00:00Z (10pm PT Oct 1),
  result unsettled as of this run. Position 5x YES @ 6c still open — no
  action until settlement; pre-close book ~97/99 implies likely YES at
  ~+$4.55 unrealized. Realized P&L still +0c.
- 2026-10-02 ~04:20 PT: market status=determined, result YES (obs high fell
  in the 75–76°F bucket). Position closed via settlement: +468c realized
  (5×(100−6) − ~2c fee). Thesis closed — 1-day test passed, but note the
  anchor caveat stands: the ladder tracked ~2°F warmer than NWS, so the win
  came from the mispriced 5/6¢ tail quote, not from NWS being the right
  anchor. Re-arm only with a TWC-anchored edge source.

## SPR-001 — FOMC minutes repricing sprint (measure-only)
- **Status:** armed (measure-only; places NO orders on any book)
- **Hypothesis (H-009):** Kalshi's October FOMC legs lag CME FedWatch after the FOMC minutes release (Sept 15-16 meeting), and the lag is measurable at 60s polling.
- **Edge source:** none traded — data collection only. Window 2026-10-07 10:45am-1:00pm PT; minutes release 11:00am PT. Five KXFEDDECISION-26OCT legs polled every 60s into results/sprint-SPR-001.jsonl; FedWatch captures at 11:00/11:15/12:00/1:00pm PT into the notes sidecar.
- **Entry trigger:** none — if a trigger-looking move appears, log it; do not trade it.
- **Invalidation:** plan invalidated only if the rig can't capture (legs unquotable, page failures).
- **Notes:** plan approved 2026-10-06 14:21 PT (scanner/sprints/SPR-001.md); kill switch gates; prod keys required for quote reads.

---

## Closed / dead
- T-010 (closed 2026-10-02 — invalidated after Williams remarks)
- T-011 (closed 2026-10-02 — settled YES, +$4.68 realized)
- Historical 2h watch logs moved to `scanner/thesis_watch_log.md` and `scanner/results/thesis_watch_log.jsonl`.

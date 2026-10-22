# T-012 skeptic's audit — 2026-10-22

**Mandate (Vinny, 2026-10-22):** question the anchor. A ~4pt gap between
Kalshi and Polymarket global that "sits constant and unexploited" is
suspicious. Read-only audit; no orders, no position changes.

**Position under audit:** T-012 — bought NO 6ct RSENATESEATS-27-E48 @ 79c
(2026-10-21 22:44 PT, order 01a16223, max loss $4.74). Entry fair =
Polymarket GLOBAL exact-48 mid 17.5%; Kalshi YES mid ~22c; post-fee edge
+2.33c/ct; breakeven fair ≈ 19.8%. Gemini fair check at entry: 19.0%.

**Reads:** 2026-10-22 ~07:45–08:15 PT, live (Kalshi via prod client /
CA tunnel; PMUS via gateway; PM global via Gamma/CLOB). Prices move;
every number below is stamped to this window unless noted.

---

## Q1 — Rules diff (Kalshi vs PM global vs PMUS)

The two Polymarket venues use the **same rulebook text** (PMUS's
description is word-for-word PM global's, modulo the source line).
**Kalshi's contract is a different bet.** Operative texts:

- **Kalshi** (API market object, `rules_primary`; `rules_secondary`
  empty): *"If the Republican party has exactly 48 Senate seats on
  **Feb 1, 2027**, then the market resolves to Yes."* Title: "…hold
  exactly 48 Senate seats in the 120th Congress?" Expiration/close:
  **2027-02-01T15:00:00Z**. No source named in the rule text.
- **PM global** (Gamma event 106193 market description) and **PMUS**
  (gateway event 59842, market `scc-senate-gop-2026-11-03-48`): settle
  on the seat count **"as a result of the 2026 midterm election"** with
  explicit attribution rules, sourced from state electoral authorities
  + the US Senate/Congress (+ "consensus of credible reporting" on
  global).

Differences that matter:

| Dimension | Kalshi | PM global / PMUS |
|---|---|---|
| Determination | Snapshot: seats actually held **on Feb 1, 2027** (after the 120th Congress convenes Jan 3 and organizes) | Attribution **as of the election**: contested seats to the party *under which the member was elected*; uncontested seats to the party holding them *on election day* |
| Party switches | **Count** — a switch before Feb 1 changes the Feb-1 snapshot | **Explicitly disregarded** — switch between election day and formal organization does not change attribution |
| Vacancies / deaths | **Count** — a seat vacant on Feb 1 is not "held" by the party; an appointee of another party counts for that party | **Disregarded / back-filled** — vacated seats keep their election attribution; seats with no Nov-2026 election are attributed to the *most recent holder's party* |
| Runoffs | Included in practice (a Dec runoff winner holds the seat Feb 1) | Explicitly included, "even if they take place after November 2026" |
| Independents | Silent (snapshot of party affiliation Feb 1 governs) | Counted for R only if they caucus with / announce intent to caucus with R; unresolved caucus can hold settlement to **Jan 4, 2027 11:59 PM ET**, after which the member counts for no party |
| Source of truth | Not named in rule text | State electoral authorities + US Senate/Congress (+ credible-reporting consensus on global) |

**Divergence scenarios (the two markets settle differently):**
1. A senator (either party) **switches parties** in Nov 2026–Jan 2027
   with the seat count near 48 — PM settles on the election result,
   Kalshi on the switch. (±1 seat)
2. A Republican senator-elect or sitting R senator **dies or resigns**
   before Feb 1 and the seat is vacant on Feb 1, or is filled by a
   Democratic appointee — PM counts the seat R; Kalshi counts it
   not-R (or D). (±1 seat) The January window is exactly when
   administration appointments pull senators out.
3. Mirror cases for a D seat moving toward R pre-Feb 1 (affects our
   NO the other way).

**Verdict: MATERIAL DIVERGENCE.** Not "ambiguity" — both texts are
clear — but the contracts are not the same event. Kalshi embeds ~4
extra weeks of real-world churn (convening, organizing, switches,
vacancies) that both Polymarket contracts explicitly strip out. The
T-012 fade implicitly assumed settle-identical contracts; that
assumption is false in the tail, and the tail here is not exotic —
it only needs one seat of post-election churn when the count is near
48. This basis risk was not in the entry math.

*Caveat:* Kalshi's full terms beyond the API's one-sentence
`rules_primary` could not be captured (kalshi.com page fetch failed,
HTTP 429; `rules_secondary` is empty via API). If Kalshi's underlying
product terms add attribution clauses, the divergence narrows; on the
operative text available, it stands.

## Q2 — Ladder map (all three venues, ~08:00 PT 2026-10-22)

Matched bins, YES mid % (Kalshi tails E56/E57 are one-sided — ask 1c,
no bid — so Kalshi 56 and 57+ are upper-bound estimates):

| Bin | Kalshi | PMUS | PM global | K − G | US − G |
|---|---|---|---|---|---|
| ≤47 | 40.0 | 44.5 | 42.5 | −2.5 | +2.0 |
| **48** | **21.5** (20/23) | **20.5** (20/21) | **17.5** (17/18) | **+4.0** | **+3.0** |
| 49 | 10.0 | 11.5 | 11.5 | −1.5 | 0.0 |
| 50 | 11.5 | 11.5 | 11.5 | 0.0 | 0.0 |
| 51 | 6.5 | 6.5 | 8.0 | −1.5 | −1.5 |
| 52 | 5.5 | 5.5 | 4.5 | +1.0 | +1.0 |
| 53 | 3.5 | 4.5 | 4.25 | −0.75 | +0.25 |
| 54 | 1.5 | 2.5 | 2.55 | −1.05 | −0.05 |
| 55 | 1.5 | 2.5 | 1.5 | 0.0 | +1.0 |
| 56 | ~0.5 | 1.5 | 0.75 | ~−0.25 | +0.75 |
| 57+ | ~2.0 | 1.5 | 0.55 | ~+1.45 | +0.95 |
| **Mid-sum (overround)** | **103.0** | **112.5** | **105.1** | | |
| **48 share, normalized** | **20.87** | **18.22** | **16.65** | | |

Note the ladders don't even share binning: Kalshi has 15 legs (B45 =
≤44, E45…E57, A57 = ≥58), PMUS 13 (lte45 = ≤45 … gte57 = ≥57), PM
global 11 (one ≤47 bucket). The ≤47 / 57+ rows above are sums over
matched bins.

Findings:
- **Kalshi's premium is concentrated, not a level shift.** +4.0 on the
  48 bin while the ≤47 bin sits 2.5 *below* global and 49/51 sit
  below too. Kalshi isn't "higher on everything" — it specifically
  over-weights the modal bin.
- **PMUS carries the same disease, slightly milder, plus a fat
  overround.** Its 112.5 mid-sum (≈1pt/leg of inflation) means its raw
  mids overstate every probability; normalized, its 48 share is 18.2,
  still +3.0 raw / +1.6 normalized above global.
- **Modal excess over each ladder's own smooth fit** (discretized-
  normal bound, tiebreaker method): Kalshi **+6.6pt**, PMUS
  **+4.1 to +5.0pt**, PM global **+1.3 to +2.4pt**. Every venue bumps
  the modal bin; the two US venues bump it 2–4× harder than global.
- Depth check: Kalshi E48 OI ≈ 283k contracts; PMUS 48 OI 22.3k
  shares with ~951k shares traded lifetime (the PMUS ladder is
  heavily traded — millions of shares per leg); PM global 48 leg
  liquidity ≈ $175k, volume ≈ $116k (event ≈ $3.2M). None of the
  three is a ghost book; global is the deepest single book.

## Q3 — Persistence: the gap is 2 days old, not a standing feature

Daily closes, Kalshi E48 YES mid (bid/ask close) vs PM global price,
Sep 7 – Oct 21, 2026 (45 overlapping days; Kalshi candlesticks +
CLOB prices-history):

- Gap (K − G): **mean −0.66c, min −4.5c, max +4.0c, sd 1.71c.**
  **23 of 45 days |gap| < 1c.** Days with gap ≥ +3c: **exactly 2 —
  Oct 20 (+3.0) and Oct 21 (+4.0).**
- Through most of September the gap ran the *other way* (Kalshi 13.5
  vs global up to 15.5–18.5; gap −2 to −4.5).
- Both venues rose over the window — Kalshi 13.5 → 21.5, global
  13.5 → 17.5 — but the spike is Kalshi's: Oct 19→21 Kalshi went
  17.0 → 19.5 → 21.5 while global went 16.5 → 16.5 → 17.5. The
  Oct 21 Kalshi candle shows 36.9k contracts of volume: real flow,
  not a stale quote.
- The timing matches the thesis's own counterparty story (Oct 19–20
  "52-48" forecast coverage saturation) — US books repriced the
  modal leg on headlines; the offshore book mostly didn't follow.

**Verdict: "constant and unexploited" is FALSE.** There is no
long-standing 4pt spread. There is a fresh, news-window dislocation
that was 1–2 days old at entry. That reframes the position honestly:
it is a bet that a 2-day-old US-retail headline spike overdid it —
a mean-reversion bet — not the harvesting of a stable structural
inefficiency. (Vinny's instinct to question it was right; the
specific premise he questioned turns out to be factually wrong,
which cuts in the position's favor on this axis.)

## Q4 — Segmentation: the arb channel is closed by construction

- **Kalshi** admits only US residents: full KYC with US residential
  address + SSN (CFTC DCM membership terms; uniform across Kalshi's
  eligibility materials).
- **Polymarket International** prohibits US persons: Polymarket's own
  transparency FAQ — *"Can United States traders trade on Polymarket
  International? No. Users in restricted jurisdictions, including the
  United States, are prohibited from trading on Polymarket
  International or using tools intended to circumvent geographic
  restrictions… United States traders are served by Polymarket US,
  the CFTC-licensed exchange."* The US sits on Polymarket's blocked-
  countries list (help center), a legacy of the Jan 2022 CFTC
  settlement that forced the geoblock.

**Mechanism, precisely:** cross-venue arbitrage needs one balance
sheet holding both accounts. Anyone who can pass Kalshi KYC (US
resident) is barred from PM global; anyone eligible for PM global
(non-US) cannot pass Kalshi KYC. The intersection is empty, so no
legal arbitrage flow exists to compress a Kalshi↔global gap — gaps
between the *segments* can persist indefinitely, and this one needs
no other explanation. The model also predicts the two **US** venues
(Kalshi, PMUS — same eligible population) should agree with each
other: they do (21.5 vs 20.5 raw on E48, and within ~1pt on nearly
every matched bin). The corollary is colder: no convergence force
acts on our position either — the "edge" only pays if the election
resolves our way or Kalshi's own flow normalizes; nobody can arb
Kalshi down toward global.

## Q5 — Triangulation: where independent estimates sit

P(R = exactly 48), % — from the tiebreaker memo
(`scanner/sprints/e48-tiebreaker-2026-10-21.md`) and this audit:

| Source | P(48) | Type |
|---|---|---|
| Our copula (senate_model, ρ=0.65) | 11.2 | model |
| PredictionMarketPicks simulator (10k runs, 35% swing dep.) | ~11.5 | model |
| Dugas model (Oct 13) — smooth-mode bound from its sd ≈ 2.34 | ≤17.0 (bound) | model |
| Crosstab forecast (Oct 21) | modal outcome is 52–48 D (R=48); exact % not extractable | model |
| **PM global** | **17.5 raw / 16.65 normalized** | market |
| Gemini fair check (at entry) | 19.0 | LLM estimate |
| **PMUS** | **20.5 raw / 18.22 normalized** | market |
| **Kalshi** | **21.5 raw / 20.87 normalized** | market |

Two model families with different dependence structures both land at
~11–11.5 — far below *every* market. If the models are right, even
global overprices 48 and the NO is comfortably good. But both models
produce *smooth* distributions, and the tiebreaker already established
that the market world prices a modal bump the models can't see;
Crosstab (independent inputs) also makes 48 its modal outcome. The
defensible read: model estimates are a lower bound flavored by their
smoothness assumption; market estimates cluster 16.7–20.9 normalized
with the ordering global < PMUS < Kalshi tracking each book's
overround and modal-bump size.

---

## Bottom line — mapping to T-012's written exits

T-012 exits: hold to settlement; early exit if (a) Kalshi NO bid ≥
PM-implied fair NO − 1c on two consecutive watch runs (gap closed),
(b) PM exactly-48 mid ≥ 20%, or (c) any resolution-rule ambiguity
emerges between the two markets.

- **(a) Not triggered.** PM-implied fair NO = 82.5c; threshold 81.5c;
  Kalshi NO bid now = 77c (YES ask 23).
- **(b) Not triggered.** PM *global* mid is 17.5%, unchanged from
  entry, below the 20% line. (PMUS at 20.5% is not the clause's
  reference and never was.)
- **(c) The live question.** This audit finds the two contracts are
  **materially non-equivalent by design** (Q1): Kalshi settles on a
  Feb 1, 2027 snapshot; both Polymarket contracts settle on
  as-elected attribution. Honest mapping: the divergence did not
  *emerge* after entry — both rule texts predate the trade; it was
  **unexamined at entry**. Whether clause (c) fires on a discovered-
  late-but-always-present divergence is a judgment call above this
  audit's pay grade; what is not a judgment call is that the position
  carries **unpriced basis risk of ±1 seat** in plausible scenarios
  (pre-Feb-1 party switch; R vacancy on Feb 1), and that risk is
  one-sided against the fade narrative, because it lives exactly in
  the Kalshi contract we hold.

**My verdict on fair vs the 19.8% breakeven: more likely below than
above, but thinly.** Central range ≈ **16.5–19%**. Reasoning: the
deepest, oldest, least-overrounded book (global) anchors at 17.5 raw
/ 16.65 normalized; the second US book, corrected for its 12.5%
overround, says 18.2; only Kalshi itself (20.9 normalized) and
Gemini's 19.0 sit at/above breakeven. Offsetting: model estimates
(11–11.5) pull the truth *below* global if anything, and the Q3
finding (gap is a 2-day headline artifact, not a structural
constant) supports the fade's mean-reversion story. Net: **the
anchor survives — PM global is still the best single reference —
but the entry's +2.33c/ct edge was overstated.** It treated one
venue's mid as exact fair, ignored a second US venue disagreeing
upward, and priced zero basis risk. A fair ex-ante EV is closer to
**0 to +1c/ct**, i.e., the position is roughly a coin-flip-weighted
small bet, not a clear dislocation. At 6ct / $4.74 max loss, holding
to settlement remains defensible; adding would not be; and if the
lab wants clause (c) to mean anything, this is the fact pattern it
was written for.

## Provenance

- Kalshi rules + ladder + candlesticks: prod API via
  `scanner/live_trade.py client()`, 2026-10-22 ~07:45–08:05 PT
  (candlesticks via `/series/RSENATESEATS/markets/{ticker}/candlesticks`,
  45 daily bars).
- PM global: gamma-api.polymarket.com event 106193 (rules, ladder),
  clob.polymarket.com prices-history (279 daily points).
- PMUS: gateway.polymarket.us `/v1/events/59842` (rules) +
  `/v1/markets/{slug}/bbo` (ladder).
- Segmentation: polymarket.com/transparency FAQ;
  help.polymarket.com geographic-restrictions (US blocked);
  Kalshi US-resident KYC eligibility (multiple secondary sources,
  uniform).
- Models: `scanner/sprints/e48-tiebreaker-2026-10-21.md` (PMP sim,
  Dugas, Crosstab) — reused, not re-derived.
- Gap noted: Kalshi's full product terms beyond `rules_primary`
  not captured (kalshi.com returned 429 on the market page).

---

## Appendix — Argon red-team on this memo's bottom line (2026-10-22)

Run: `second_opinion.py --mode redteam --thesis T-012
--thinking-level high --context <this memo>`. **VERDICT: EXIT**
(verified in the transcript,
`gemini_logs/2026-10-22_144834_redteam-T-012.md` — not the poll
payload). Its three arguments, with this audit's assessment:

1. **"Unhedged tail risk for pennies"** — risking $4.74 to capture
   ~14c of entry-stated EV; one loss = 34× the trade's EV.
   *Assessment: substantially agrees with this audit.* My own
   restated EV (0 to +1c/ct ⇒ 0 to +6c total) makes the ratio worse,
   not better.
2. **"Kalshi flow may be informed or structurally distinct"** —
   Kalshi's price hasn't converged a day later; US flow may model
   the 48 node better, or "subtle resolution differences… could
   justify the 3.5c spread." *Assessment: partially corroborated by
   Q1/Q3 of this audit* — the resolution difference is real (though
   its sign is churn, not a clear +P(48)), and the Oct 20–21 move
   came with 36.9k contracts of volume. "Informed vs headline flow"
   remains genuinely undecidable from outside.
3. **"Truncated risk parameters and execution lag"** — claims the
   thesis log is "literally cut off mid-sentence" and the fill came
   6h after the read. *Assessment: artifact, rebutted on evidence.*
   The truncation is Argon's context extraction (the T-012 entry in
   theses.md is complete — same artifact as in the pre-trade
   red-team, resolved in `t012-redteam-resolution-2026-10-21.md`),
   and the 22:44 fill followed a *fresh* all-pass trigger re-check
   at execution time, not the 16:07 read.

**Where this leaves it:** Argon says EXIT; this audit says exits
(a)/(b) are not triggered, (c) is a judgment call on a real and
material rules divergence, fair is more likely just below the 19.8%
breakeven, and the position is 6ct / $4.74 max loss. Both agree the
entry edge was overstated. The exit decision itself belongs to the
parent/Vinny under methodology §6 — this memo takes no action.


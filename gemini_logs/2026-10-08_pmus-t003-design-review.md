# Gemini conversation — pmus-t003-design-review
- date: 2026-10-08T14:44:00-07:00
- model: gemini-3.1-pro-preview
- thinking level: high
- context: design review of the Polymarket US integration plan (market enumeration, fee model, T-003 pair screener) before building it.

## Prompt

You are reviewing an integration design for a retail prediction-market trading lab. Be blunt; find holes.

CONTEXT
- We trade on Kalshi (US, CFTC, USD-settled) with a coded live harness: $5/order max, marketable limit orders only, written thesis required per trade.
- We just connected Polymarket US (api.polymarket.us, also CFTC, USD-settled — separate books/liquidity from polymarket.com). Authenticated trading works (buy AND sell verified with 1-share test trades). Read-only public market data at gateway.polymarket.us.
- Thesis T-003: trade the same political event priced on Kalshi vs Polymarket when they diverge >= 5c net of fees, both sides quotable, resolution language confirmed equivalent. Currently RESEARCH status, paper-only, never live-armed.

PROBED FACTS (all verified today via the public gateway)
- GET /v1/markets supports limit (tested to 500) + offset pagination; pages are disjoint; no cursor/total in response.
- Market objects carry: id, slug, question, status (MARKET_STATUS_OPEN / MARKET_STATUS_RESOLVED), category (sports/politics), marketType, outcomes[], outcomePrices[], feeCoefficient, orderPriceMinTickSize, endDate, tags[].
- feeCoefficient = 0.0695 on every market sampled (sports and politics). One empirical fill: bought 1 YES @ 90c, position cost recorded $0.91, so taker fee was exactly 1c at P=0.90. Hypothesis: fee/share = ceil(0.0695 * P * (1-P)) in cents, min 1c.
- status=MARKET_STATUS_OPEN filter param is IGNORED by the API; active=true returns active:true/closed:true junk. Reliable open detection = status == MARKET_STATUS_OPEN client-side.
- Default ordering returns resolved markets first; orderBy=volume&orderDirection=desc surfaces open markets (15 open in top 300 by volume).
- Universe is 200k+ markets (offset=200000 still returns full 500-pages).
- BBO endpoint: GET /v1/markets/{slug}/bbo returns bestBid/bestAsk with depth; spreads on flagship politics ~1c, 36M+ shares traded.
- /v1/search ignores the query (returns identical events for unrelated queries) — broken.
- Authenticated endpoints use Ed25519 signatures per request.

PROPOSED DESIGN
1. Enumerator (batch, weekly): page /v1/markets with limit=500, offset+=500, until a short page; persist id/slug/question/status/category/outcomes/feeCoefficient/endDate to a local registry. Expected ~400+ pages, ~4-8 min.
2. Screener (every 2h, inside existing thesis watch): curated JSON mapping of Kalshi ticker <-> PMUS slug pairs (hand-verified resolution equivalence, starting with 2026 midterms House/Senate markets). For each pair: fetch Kalshi BBO (prod) + PMUS BBO; compute net gap = |mid_K - mid_P| - (half_spread_K + half_spread_P) - fee_K - fee_P; flag if >= 5c. Paper-log every evaluation to results/pmus_pairs.jsonl; alert only on flags.
3. Fees: Kalshi taker = ceil(0.07*C*P*(1-P)) per contract; PMUS taker = ceil(0.0695*P*(1-P)) per share, min 1c (to be confirmed with more fills).
4. No order placement on either venue from this screener. Kalshi leg stays manual until T-003 is ever armed.

QUESTIONS
a) Holes in the enumeration plan? (rate limits unknown; offset drift as new markets list during paging; anything smarter than offset?)
b) Holes in the fee model? Does the 1c-at-90c observation pin the formula, or are multiple formulas consistent with it?
c) What breaks in cross-venue pair comparison that retail builders usually miss? (tick sizes, settlement timing, resolution wording, currency, short-sale mechanics — anything else?)
d) Is the 5c flag threshold sane given ~1c spreads on flagships and ~2c round-trip fees, or would you set it differently for paper screening?
e) Any smarter pair-discovery approach than hand-curated mapping, given /v1/search is broken?

Keep the review tight: numbered issues, each with severity (blocker / should-fix / nit) and a concrete fix.


## Response

Here is a blunt, rigorous review of your proposed integration design, organized by your questions.

### A. Enumerator Plan
**1. Offset Drift & Rate Limiting (Severity: BLOCKER)**
*   **The Hole:** Paginating 200k+ markets takes 400+ sequential calls. If new markets are added or removed during those 4-8 minutes, offsets shift, causing you to duplicate or completely skip records. Furthermore, 400+ unthrottled requests will likely trigger Cloudflare/WAF IP bans on an undocumented endpoint.
*   **The Fix:** Stop pulling the whole universe. Use `orderBy=volume&orderDirection=desc` (or `createdAt` if supported). The vast majority of the 200k markets are dead/resolved. Fetch until you hit markets with 0 volume or timestamps older than your last run, then stop. Add a `time.sleep(0.1)` between pages. 

### B. Fee Model
**2. Extrapolating from a Single Data Point (Severity: BLOCKER)**
*   **The Hole:** Your single observation (1c fee on a 90c buy) fits *dozens* of different fee models. It could be `ceil(0.0695*P*(1-P))` as hypothesized, but it could also just be a flat $0.01/share fee, a 1% of underlying cost fee `ceil(0.01 * 0.90)`, or a 10% of profit fee `ceil(0.10 * (1.00 - 0.90))`.
*   **The Fix:** Execute three more 1-share paper trades right now at different price points: $0.10, $0.50, and $0.99. Reverse-engineer the actual formula using these vectors.

### C. Cross-Venue Mechanics
**3. "Net Gap" Math is Wrong for Execution (Severity: SHOULD-FIX)**
*   **The Hole:** Your formula: `|mid_K - mid_P| - (half_spread_K + half_spread_P) - fees`. Never use mid-prices for arbitrage. Mids are a theoretical fiction. You cross the spread. 
*   **The Fix:** Calculate the actual executable gap: `MAX((Bid_K - Ask_P - fees), (Bid_P - Ask_K - fees))`. If this is > 0, you have an arb. 

**4. Short-Sale Mechanics & Position Legging (Severity: BLOCKER)**
*   **The Hole:** Retail traders cannot naked-short CFTC prediction markets. To arb, you do not "buy" on one and "sell" on the other. You must "Buy YES" on Kalshi and "Buy NO" on PMUS (or vice versa). You must verify that `Ask_NO = 1 - Bid_YES` cleanly on PMUS, and your fee formula must be calculated on the NO price, not the YES price.
*   **The Fix:** Explicitly model the transaction as buying mutually exclusive shares on both venues. 

**5. Resolution Oracle Mismatches (Severity: SHOULD-FIX)**
*   **The Hole:** "Equivalent resolution language" doesn't mean equivalent settlement timing or dispute risk. Kalshi uses internal clearing and resolves fast. Polymarket US likely relies on UMA (Optimistic Oracle) or similar crypto-native dispute mechanisms. If PMUS gets disputed, your capital on the PMUS leg could be locked up for days/weeks while Kalshi settles immediately.
*   **The Fix:** Document the dispute process for PMUS. Size your trades to survive a 2-week capital lockup on one leg. 

### D. Screener & Thresholds
**6. 2-Hour Polling for Arbitrage (Severity: BLOCKER)**
*   **The Hole:** You are hunting for 5c arbs on highly liquid flagship political markets (36M+ shares), but you are checking BBO *every 2 hours*. Arbitrage on flagship events is closed by HFT bots in milliseconds. If you poll every 2 hours, you will exclusively log structural oracle pricing errors (which are traps) or literal noise, and you'll miss the transient flow-driven arbs entirely.
*   **The Fix:** For a curated list of <50 pairs, poll the BBO every 1 to 5 seconds. PMUS/Kalshi API limits will allow this for a small curated subset. 

**7. 5c Threshold Sanity (Severity: NIT)**
*   **The Hole:** A 5c threshold (net of fees) is very wide. Given a $5 max order, 5c/share nets you a maximum of $0.25 profit per trade. It's a safe threshold, but you will likely log 0 events in paper trading because the gap will rarely get that wide.
*   **The Fix:** Lower your paper-logging threshold to 1c or 2c net of fees. You want your research phase to generate data on spread volatility, not sit in silence.

### E. Smarter Pair Discovery
**8. Manual Curation Bottleneck (Severity: SHOULD-FIX)**
*   **The Hole:** Maintaining a hardcoded JSON mapping will break as new derivative markets (e.g., "Margin of Victory") spin up dynamically closer to the election.
*   **The Fix:** Since you only care about open/active politics markets, the true actionable universe is small (maybe 200 markets per venue). 
    1. Fetch the active Kalshi politics universe.
    2. Fetch the top 500 active PMUS markets (via `orderBy=volume`).
    3. Run a lightweight string-similarity matching script (Jaccard similarity or standard Python `difflib`) on the `question`/`title` strings.
    4. Auto-flag any pair with > 80% similarity to a Slack/Discord hook or a CLI prompt for your one-click human approval to add it to the curated JSON.

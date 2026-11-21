# Code review — revamp-4e-maker-quote-v14 (2026-11-21)

- model: gemini-4-carbon
- thinking: high

## Prompt (diff reviewed)

You are reviewing a code diff for a small quantitative-trading lab
(Kalshi/Polymarket US prediction markets, Python). Real money is on the line,
so correctness matters more than style.

For the diff below, report:
1. BLOCKERs: bugs, logic errors, wrong formulas, off-by-one / sign errors,
   race conditions, unhandled exceptions on plausible inputs, security issues
   (key handling, injection), or anything that would silently produce wrong
   numbers in a trading context. Quote the offending lines.
2. MINORs: edge cases worth handling, misleading comments/naming, dead code.
2b. PONYTAIL pass (simplicity audit — Vinny 2026-10-21: the laziest
   solution that works wins; less code is the feature):
   - Does every added function, class, parameter, or abstraction earn its
     existence? Flag speculative generality: options/config/wrappers built
     for a single use site, or for a future that has not arrived.
   - Is anything re-implemented that this codebase or the Python stdlib
     already provides? Name the existing helper to call instead.
   - Dead code, unused imports/params, unreachable branches, debug
     leftovers: flag for deletion, not improvement.
   - Could the same behavior be a smaller diff? Say how, concretely
     (which lines collapse into what).
   Report these as PONYTAIL items, each with the simpler alternative.
   They count as MINOR-class unless the excess complexity sits on the
   money path (order placement, sizing, P&L, kill switch) or hides a
   correctness risk — then say so explicitly and treat as a BLOCKER.
3. Anything you cannot judge from the diff alone (say what context is missing).

Be concrete and terse. Do not praise. If the diff is clean, say CLEAN and
stop. End with one line: VERDICT: CLEAN | MINOR | BLOCKER.

Diff:
```diff
diff --git a/scanner/maker_quote.py b/scanner/maker_quote.py
new file mode 100644
index 0000000..9a0c2e2
--- /dev/null
+++ b/scanner/maker_quote.py
@@ -0,0 +1,2936 @@
+#!/usr/bin/env python3
+"""maker_quote.py — paper-only maker quoting harness (revamp §4E item 15).
+
+Ungates H-097's maker leg: it implements the quoting-plan mechanics from
+scanner/quoting.md — fair-value input, spread policy, per-side inventory
+cap + skew, stale-quote cancel conditions — as a PAPER engine that reads
+live books, computes where quotes WOULD sit, tracks hypothetical inventory
+and fill logic against subsequent book prints, and logs rows to
+results/maker_quotes.jsonl (live paper runs) or
+results/maker_quotes_synthetic.jsonl (synthetic replays — never mixed
+into the live paper file).
+
+PAPER ONLY. This script NEVER submits an order: it has no order-submission
+path at all — no live_trade import, no create_order call, no --live flag.
+It builds its own read-only prod client (kalshi_client.KalshiClient, the
+same construction live_trade.client() uses) and calls get_orderbook and
+the public trades endpoint only. Live quoting needs a filled-in
+quoting_<THESIS>.md plan clearing the normal arming gates first
+(quoting.md §7); this harness is the paper-quote step that plan requires,
+not the quoting itself.
+
+Mechanics (quoting.md §2-4), in YES cents
+------------------------------------------
+* Spread: half_spread = max(min_half_spread_c, k * fair_uncertainty_c);
+  bid = fair - half - skew, ask = fair + half - skew;
+  skew = skew_per_contract_c * position (signed YES exposure).
+* Quotes are INTEGER cents (standard Kalshi ticks), computed with
+  Decimal so float dust cannot move a tick: the bid is floored, the
+  ask ceiled, so the placed spread is never narrower than the computed
+  one; a side whose integer quote falls outside [1, 99] is suppressed,
+  not placed at an impossible price. A quote that would cross the
+  touch (bid >= ask, ask <= bid) is REJECTED, not placed — a post_only
+  maker order there is rejected outright.
+* Inventory bands: |pos| <= soft_cap quotes both sides at full size;
+  soft_cap < |pos| < hard_cap quotes only the reducing side; |pos| =
+  hard_cap quotes nothing (flat — quoting.md §3's worked example
+  settles the contradiction in its band list). At hard_cap inventory
+  cannot move except by a marketable take, which is out of scope for
+  this paper maker harness — the wedge is quoting.md §3's own rule
+  ("no new quotes; working orders canceled"), not a harness bug. A
+  fill's size is FIXED AT PLACEMENT (our_bid_size / our_ask_size):
+  buy at most hard_cap - position, sell at most hard_cap + position,
+  computed when the quote is placed — never re-clamped against the
+  post-fill position, or a whipsaw's second leg fills more than the
+  order that was actually resting (round-4 B3: at pos 3, soft 3,
+  hard 5, size 3, a sell-then-buy whipsaw fills 3 then 2, not 3
+  then 3). Above the soft cap the reducing side is additionally
+  clamped to the open position, so a reducing fill cannot flip the
+  sign (round-11 M1, gated on |position| > soft_cap per round-12 B2
+  — inside the soft cap both sides quote at full size). Quote size
+  per order is --quote-size. A side whose quote
+  was crossed at placement is placed INDEPENDENTLY on a later poll
+  once the book uncrosses — a missing side does not wait for the
+  resting side to fill or age out (round-4 M3); a side added late
+  gets its OWN fair/half baseline (round-6 B3 — judged against its
+  own placement fair, not the first side's) but inherits the working
+  quote's age clock (conservative: it re-pegs with the older quote,
+  never later).
+* Maker fee: 0 by default (most Kalshi series); pass
+  --maker-fee-coeff for a series that charges one (deducted per fill,
+  Kalshi-style ceil(100*coeff*C*P*(1-P)) cents, computed with Decimal
+  so an exact 7.0c fee is never ceiled to 8c by float dust).
+* Stale-quote cancels: fair moved >= --fair-move-cancel-c since the
+  quote was placed; the half-spread moved >= --fair-move-cancel-c
+  (cancel:spread_widen — the fair producer widened uncertainty_c
+  without the fair moving, which would otherwise leave a narrow
+  quote exposed for up to max_age_min); every --max-age-min minutes
+  (re-peg); the quote's review window exceeds --max-lifetime-min
+  (which HALTS the session, no re-quote). The review window is
+  clocked separately from quote age: it starts when a quote is placed
+  and is CLEARED by a fill — the replacement placement restarts it
+  (round-8 B2: a fill that pushes inventory to the hard cap, where no
+  replacement is placeable, must not start a clock that halts the
+  session 120 min later while the position is still open). Re-peg /
+  fair-move re-placements do NOT reset it, or the 15-min re-peg timer
+  would make a 4h lifetime unreachable. BOTH clocks are owned by
+  PaperQuoter (placed_ts / window_ts, monotonic seconds; callers pass
+  now_sec into step()) — a transient poll with no working quote (fair
+  read failed, book fetch failed, crossed touch) must NOT wipe the
+  window, or a 1-poll gap at hour 3 of a 4h H-097 session silently
+  restarts the 4h lifetime (round-4 B4). The window survives such
+  gaps and only restarts when a replacement quote is placed. The
+  lifetime is a property of the WINDOW, not of a resting quote: it is
+  checked whether or not a quote is resting (round-5 B2 — quotes
+  cleared by a fair outage at minute 115 must not let the session
+  place fresh quotes at minute 120), and it is checked even when the
+  fair is None (it does not depend on the fair — a quote whose window
+  expired while the fair feed was dead still dies on max_lifetime,
+  not fair_unavailable).
+  On the FINAL poll of a run no fresh quotes are placed (round-4
+  M6), max_lifetime is not reported (round-4 M2 — which of
+  max_lifetime / session_end fires otherwise depends on millisecond
+  fetch latency), and any working quotes are cancelled with
+  cancel:session_end in the final poll's own row (round-5 P5). A
+  lifetime expiring on any earlier poll still halts.
+  The kill-switch file appears; or hypothetical paper loss exceeds
+  --max-paper-loss-c (default 1000c = the $10/day kill, paper form),
+  gated on last_mark (round-10 B1 — the mark the row logs, not this
+  poll's observe_mark return, so a fill that pushes P&L past the cap
+  on a mark-None poll still trips it). The loss mark: on a two-sided
+  book, the mid when the spread is <= 50c and neither side is a stub,
+  else the reference clamped into the book (a wide/scavenger book's
+  mid is not a market — round-6 M1, round-10 M2: a stub side makes
+  the mid meaningless even below the 50c cliff). With no reference a
+  wide book carries no mark at all, and a lone side never anchors the
+  reference (round-8 B1) — a lone side only bounds the price. A lone
+  side marks only when it is adverse price discovery against the
+  reference (lone bid >= ref, lone ask <= ref); a lone side on the
+  stale side of the reference is dust and the latest trade print (a
+  real execution) is the mark instead, so a sweep that lifts our
+  quote and leaves a stub book behind does not leave the mark stuck
+  at the pre-sweep mid (round-4 B2). A BBO fill with no trade prints
+  refreshes the reference to the fill price (round-10 B2) — had the
+  quote been live, the crossing bid would have printed a trade there.
+  An empty book with trade prints marks at the latest print
+  (round-5 B3b). The reference price updates on ANY mark (round-5
+  B3a): a reference that never updates lets the next quiet poll snap
+  back to a stub and false-trip the loss cap. A failed --fair-file
+  read cancels
+  any working quotes that poll (cancel:fair_unavailable — a dead fair
+  feed must not leave quotes exposed, and age/lifetime cancels cannot
+  fire without a fair to compare against); fills + kill switch still
+  run. The kill switch itself checks fills FIRST (round-4 B1): a
+  market that blew through our resting quote during the poll interval
+  before the switch was pulled is a real fill, not erased by the halt.
+  A fair file older than --max-fair-age-sec is stale and raises in
+  _read_fair. A bad --fair-cents / --fair-file fails fast at startup,
+  before run_live starts.
+* Fill logic (conservative — the H-050/H-051 adverse-selection lesson):
+  a resting YES bid fills when the market ask reaches it (ask <= our
+  bid); a resting YES ask fills when the market bid reaches it (bid
+  >= our ask). A BBO lock is a guaranteed fill (round-9 B2): an
+  opposite-side order cannot rest at our price unless every bid at
+  >= that price already matched, and step() rejects a quote crossed
+  at placement, so a lock can only form after our quote was resting.
+  The same-side touch (market bid == our bid) is joining the queue
+  and is not a fill. Trade prints stay STRICT (round-9 B2): a print
+  at our price means some order at that price filled, not necessarily
+  ours — queue position is unknown — so only a print strictly through
+  a working quote fills it. BBO snapshots alone cannot see a sweep
+  that happens and reverses between polls (at poll_sec=300 a taker
+  can lift our ask and the book can move on, leaving no BBO trace),
+  so each poll also fetches recent trade prints (GET
+  /trade-api/v2/markets/trades, the endpoint scanner/scan.py already
+  uses): any print strictly through a working quote — priced in YES
+  cents, after the quote was placed — fills it at the quote price.
+  BBO fills take precedence in a poll; trade prints only fill quotes
+  the BBO did not already fill. Fills are volume-blind (round-9 M3):
+  the BBO / print counts are ignored, so a 1-contract print fills
+  the full quote size — do not run a large --quote-size expecting
+  partial fills. Fills update hypothetical position/cash at the quote
+  price. API dollar prices are parsed with Decimal, so an exact 28c
+  print is 28.0, not float("0.28")*100 = 28.000000000000004 — a 1-ulp
+  error that would falsely fill at-the-touch quotes and place crossed
+  ones. Trade prints are fetched on EVERY poll (even when flat) to
+  maintain
+  a server-time anchor (round-5 M5): trades_since is the newest
+  Kalshi created_time observed, never a host wall time — mixing host
+  time in admits pre-placement prints when the host lags and skips
+  real prints when it leads. Prints are credited to step only when a
+  quote is working or inventory is open (round-5 B3c): with no
+  resting quote they cannot fill, but with open inventory they are
+  still the mark after a sweep. A late side must not self-cross our
+  own resting opposite quote (round-5 B4): paper quotes are not
+  reflected in the market book, so a side placed after a
+  sub-threshold fair move can sit at or through our own resting
+  quote — it is rejected (no_quote:self_crossed_*), not placed.
+
+Fair value is an INPUT, not computed here: --fair-cents, or --fair-file
+(a JSON file {"fair_c": ..., "uncertainty_c": ...} re-read every poll,
+so the hypothesis job can feed a live fair — e.g. the Deribit 25-delta-
+implied fair for H-097 — and can widen the uncertainty as the market
+moves; when the file carries no uncertainty_c, --fair-uncertainty-c is
+used). The harness never invents a fair.
+
+Sides are in YES terms: --side buy rests a YES bid (buy YES),
+--side sell rests a YES ask (sell YES). H-097's trade is BUY NO on the
++1-sigma tail leg at ~25c NO, which in YES terms is SELL YES at ~75c —
+so the H-097 preset uses --side sell with the YES fair.
+
+Usage:
+  python maker_quote.py --ticker KXBTCD-26NOV2017-T66999.99 --fair-cents 16.5 \
+      --fair-uncertainty-c 5 --duration-min 30 --poll-sec 60
+  python maker_quote.py --preset H-097 --ticker ... --fair-file /tmp/h97_fair.json
+  python maker_quote.py --synthetic FILE.json  # replay book snapshots
+  python maker_quote.py --selftest             # no-network unit checks
+"""
+import argparse
+import json
+import math
+import sys
+import time
+import uuid
+from datetime import datetime, timezone
+from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
+from pathlib import Path
+
+sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
+# kalshi_client.py lives at repo root (same line as
+# scanner/live_trade.py) — the round-7 reviewer misread this as the
+# repo root; this file is scanner/maker_quote.py, so .parent.parent
+# IS the repo root.
+from kalshi_client import KalshiClient  # noqa: E402 (read-only client)
+
+BASE = Path(__file__).resolve().parent
+OUT = BASE / "results" / "maker_quotes.jsonl"
+OUT_SYNTHETIC = BASE / "results" / "maker_quotes_synthetic.jsonl"
+# One id per process run (round-13 M4): sequential or concurrent paper
+# runs on the same ticker cannot be separated downstream without it.
+SESSION_ID = uuid.uuid4().hex[:12]
+KEY_PEM = Path.home() / ".kalshi" / "prod-key.pem"
+KEY_JSON = Path.home() / ".kalshi" / "prod-key.json"
+KILL_SWITCH = Path.home() / ".kalshi" / "kill_switch"
+
+# Epoch (server-time anchor floor for the trades fetch — see run_live).
+_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
+
+# Presets fill in quoting.md §2-4 parameters for a named thesis. Explicit
+# flags override the preset. H-097 (from hypotheses.md): BUY NO on the
+# +1-sigma tail leg = SELL YES in YES terms; re-peg if the fair moves
+# (BTC drift shows up as a fair move); cancel unfilled after 4h. Maker
+# fee is 0.00c per hypotheses.md ("maker fee 0.00c", "0c maker fee"),
+# so no maker_fee_coeff is set here.
+PRESETS = {
+    "H-097": {"side": "sell", "max_lifetime_min": 240,
+              "fair_move_cancel_c": 2.0, "poll_sec": 300,
+              "duration_min": 240, "max_fair_age_sec": 900},
+}
+
+
+def read_only_client():
+    """Prod client for orderbook reads only. Mirrors live_trade.client()'s
+    key loading + prod assertion, without importing live_trade (this
+    script must have no order-submission path)."""
+    if not KEY_PEM.exists():
+        raise SystemExit(f"no prod key at {KEY_PEM} — attach it first")
+    if not KEY_JSON.exists():
+        raise SystemExit(f"no prod key id at {KEY_JSON}")
+    key_id = json.loads(KEY_JSON.read_text())["key_id"]
+    c = KalshiClient(env="prod", key_id=key_id, key_path=str(KEY_PEM))
+    if "demo" in c.base or "elections.kalshi" not in c.base:
+        raise SystemExit(f"client base is not prod: {c.base}")
+    return c
+
+
+def orderbook_bbo(c, ticker):
+    """(best YES bid cents|None, best YES ask cents|None) as floats.
+
+    Same parse as hypothesis_reads.book (best YES bid = max yes_dollars,
+    best YES ask = 100 - max no_dollars; both sides are YES/NO BIDS sorted
+    ascending — see AGENTS.md, the orderbook_fp lesson). Re-implemented
+    here rather than imported because hypothesis_reads imports live_trade,
+    which this paper-only script must not touch. Prices are parsed with
+    Decimal, NOT float * 100: float("0.28") * 100 is 28.000000000000004,
+    which would falsely fill an at-the-touch 28c ask and falsely reject
+    a crossed quote. Subpenny series exist, so no rounding to integer
+    cents either (a 70.4c ask rounded to 70c would falsely reject a 70c
+    bid as crossed).
+    """
+    # Kalshi returns "orderbook_fp": null on some empty books; .get()
+    # returns None for that key, so `or {}` guards the .get(side)
+    # calls below (round-4 B6 — a bare .get("orderbook_fp", {}) raised
+    # AttributeError and the run refused to quote empty books).
+    ob = c.get_orderbook(ticker, depth=10).get("orderbook_fp") or {}
+
+    def best(side):
+        # Dollar prices are 0..1: a corrupt "nan" / "inf" / 1e500 level
+        # is dropped, not parsed into a NaN mark that poisons
+        # last_mid and writes invalid NaN JSON (round-9 M1).
+        # Decimal NaN comparisons RAISE InvalidOperation (unlike
+        # float, where they are False), so is_finite() must gate the
+        # range check.
+        out = []
+        for p, q in (ob.get(side) or []):
+            if p is None:
+                continue
+            # Both parses are guarded (round-10 M4): a malformed `q`
+            # used to fail the whole book read (it sat outside the
+            # try), instead of skipping that level.
+            try:
+                qty = float(q or 0)
+                d = Decimal(str(p))
+            except (TypeError, ValueError, ArithmeticError):
+                continue
+            if not qty > 0:
+                continue
+            # Strictly inside (0, 1) (round-12 M2): Kalshi binary
+            # bids live strictly in (0, 1). A 1.0 no_dollars level
+            # would yield a 0.0c YES ask (filling any resting bid)
+            # and a 1.0 yes_dollars level a 100.0c YES bid.
+            if d.is_finite() and Decimal(0) < d < Decimal(1):
+                out.append(d)
+        return max(out) if out else None
+
+    yb = best("yes_dollars")
+    nb = best("no_dollars")
+    return (float(yb * 100) if yb is not None else None,
+            float(Decimal(100) - nb * 100) if nb is not None else None)
+
+
+QUOTABLE_STATUSES = ("active", "open")
+
+
+def market_status(c, ticker):
+    """Market status string, or None if the fetch failed / is unknown.
+
+    GET /trade-api/v2/markets/{ticker} (kalshi_client.get_market).
+    Only "active" (and "open") is quotable; closed / determined /
+    settled / finalized / paused are not (round-13 B2). A failed
+    fetch returns None (fail-open): a transient error must not halt
+    a live session, and the orderbook will show the empty book.
+    """
+    try:
+        m = c.get_market(ticker)
+    except Exception as e:  # noqa: BLE001 - status is best-effort
+        print(f"  !! market status fetch failed: {e}", file=sys.stderr)
+        return None
+    if not isinstance(m, dict):
+        return None
+    market = m.get("market", {})
+    if not isinstance(market, dict):
+        return None
+    return market.get("status")
+
+
+def _latest_trade_ts(c, ticker):
+    """Newest trade timestamp on the market (1 request, no pagination).
+
+    Anchor-only helper for run_live (round-11 B1): returns
+    (latest_ts, ok). A fetch failure returns (None, False); no trades
+    returns (None, True). Forcing "just read the newest timestamp"
+    through the paginated since-scan with limit=1, max_pages=1 always
+    "truncated" on any market with >= 2 trades (the for/else in
+    recent_trade_prices fires), wedging trades_since=None and
+    disabling trade-print fills/marks for the whole run.
+    """
+    try:
+        tr = c._request("GET", "/trade-api/v2/markets/trades",
+                        params={"ticker": ticker, "limit": 1})
+        trades = tr.get("trades", []) or []
+    except Exception as e:  # noqa: BLE001 - trades are best-effort
+        print(f"  !! trades fetch failed: {e}", file=sys.stderr)
+        return None, False
+    if not trades:
+        return None, True
+    try:
+        # Newest print is trades[0] (newest-first); a naive timestamp
+        # is skipped, not assumed UTC (round-8 M1).
+        ts = datetime.fromisoformat(trades[0].get("created_time"))
+        if ts.tzinfo is None:
+            raise ValueError("naive created_time")
+    except (TypeError, ValueError, AttributeError):
+        # trades[0] is not a dict, or its timestamp is missing /
+        # malformed / naive. The market HAS prints, so this is a
+        # FAILED anchor, not "zero trades" (round-12 B1): returning
+        # ok=True would set trades_since=_EPOCH and replay the
+        # market's history as live fills on the next poll.
+        return None, False
+    return ts, True
+
+
+def recent_trade_prices(c, ticker, since, limit=1000, max_pages=10):
+    """(YES prices oldest-first, newest trade timestamp seen, ok,
+    per-print timestamps oldest-first parallel to the prices) after
+    `since`.
+
+    GET /trade-api/v2/markets/trades — the endpoint scanner/scan.py
+    already uses. A trade's YES price is yes_price_dollars, or
+    1 - no_price_dollars when only the NO leg is reported. Prices are
+    parsed with Decimal (see orderbook_bbo). ok is False iff any page
+    fetch raised (a partial page is still returned, but the anchor
+    must not advance past a gap — the next poll re-fetches the full
+    window instead of silently skipping prints). Returns ([], None,
+    False, []) on a first-page fetch failure (trade prints are a
+    fill-detection aid, never a reason to kill the run). The
+    per-print timestamps let the caller feed only FRESH prints to
+    observe_mark (round-13 B1): a re-fetch after a failed poll
+    replays already-consumed prints, which must not overwrite a
+    newer book mark. Pages are
+    newest-first and carry a `cursor`; pagination follows it until a
+    page's oldest trade is at or before `since` (all later pages are
+    older) or max_pages is hit, so a >1000-print spike inside one poll
+    window does not silently drop the earlier through-prints
+    (round-4 B5). The newest timestamp lets the caller advance its
+    fetch window to a Kalshi server time (no host-clock skew on later
+    polls). No min_ts param is passed (unverified on this endpoint —
+    an unknown param could 400 and empty the prints entirely).
+    Timestamps are truncated to microseconds (round-6 M2 note): two
+    fills matched in the same microsecond and split across a
+    page/poll boundary can drop the later one (the `ts <= since`
+    filter cannot tell it from the anchor print). That needs two
+    prints in one microsecond straddling a fetch — vanishingly rare
+    on a sequential matching engine — and fixing it needs trade_id
+    filtering, which is not plumbed through; documented, not fixed.
+    """
+    pages = []
+    ts_pages = []
+    latest_ts = None
+    cursor = None
+    ok = True
+    for _ in range(max_pages):
+        params = {"ticker": ticker, "limit": limit}
+        if cursor:
+            params["cursor"] = cursor
+        try:
+            tr = c._request("GET", "/trade-api/v2/markets/trades",
+                            params=params)
+            # Inside the try (round-11 M2): a non-dict response
+            # (None / a list) would raise AttributeError on .get and
+            # crash run_live; trades are best-effort, so it is a
+            # failed fetch instead.
+            trades = tr.get("trades", []) or []
+        except Exception as e:  # noqa: BLE001 - trades are best-effort
+            print(f"  !! trades fetch failed: {e}", file=sys.stderr)
+            ok = False
+            break
+        if not trades:
+            break
+        page_out = []
+        page_ts = []
+        oldest_on_page = None
+        for t in reversed(trades):
+            try:
+                # Requires Python >= 3.11 (the lab venv is 3.12.3,
+                # verified): stdlib fromisoformat natively parses 'Z'
+                # and arbitrary-length RFC3339Nano fractions
+                # (.12Z, .12345Z, .123456789Z — truncated to
+                # microseconds). A naive timestamp (no timezone
+                # suffix) is skipped, not assumed UTC: comparing it
+                # against the aware `since` anchor would raise
+                # TypeError outside this try (round-8 M1).
+                ts = datetime.fromisoformat(t.get("created_time"))
+                if ts.tzinfo is None:
+                    raise ValueError("naive created_time")
+            except (TypeError, ValueError, AttributeError):
+                # AttributeError: a non-dict trade record has no .get
+                # (round-12 B1) — skip the record, not the run.
+                continue
+            if oldest_on_page is None:
+                oldest_on_page = ts
+            if latest_ts is None or ts > latest_ts:
+                latest_ts = ts
+            if ts <= since:
+                continue
+            try:
+                if t.get("yes_price_dollars") is not None:
+                    px = float(Decimal(str(t["yes_price_dollars"])) * 100)
+                elif t.get("no_price_dollars") is not None:
+                    px = float((Decimal(1)
+                                - Decimal(str(t["no_price_dollars"]))) * 100)
+                else:
+                    continue
+            except (TypeError, ValueError, ArithmeticError,
+                    AttributeError):
+                # ArithmeticError covers decimal.InvalidOperation
+                # (Decimal("nan") / garbage strings raise it, not
+                # ValueError) and OverflowError on float() of a huge
+                # Decimal — a bad trade record must not abort the run
+                # (round-5 M1).
+                continue
+            # NaN / inf prices do NOT raise (Decimal("nan") * 100 is
+            # quiet NaN, float(Decimal("1e500")) is inf), so range
+            # -check them: a corrupt "nan" print must not set
+            # last_mid = nan and write invalid NaN JSON (round-9 M1).
+            # Strictly inside (0, 100) (round-13 M1): Kalshi binary
+            # trades live strictly in (0, 100); a corrupt "0" or "1"
+            # dollar field would fill every resting quote.
+            if not 0.0 < px < 100.0:
+                continue
+            page_out.append(px)
+            page_ts.append(ts)
+        pages.append(page_out)
+        ts_pages.append(page_ts)
+        cursor = tr.get("cursor")
+        if not cursor or (oldest_on_page is not None
+                          and oldest_on_page <= since):
+            break
+    else:
+        # Ran out of pages with more prints still unfetched
+        # (round-10 M3, round-13 B1): log the warning, but do NOT
+        # report ok=False — the API paginates newest-first, so the
+        # count since trades_since only grows and holding the anchor
+        # back would wedge it permanently (no future poll could ever
+        # reach it). Advance the anchor to latest_ts instead; the
+        # unfetched older prints are skipped, not replayed.
+        print(f"  !! trades pagination hit max_pages={max_pages}; "
+              f"prints truncated, anchor advancing to newest",
+              file=sys.stderr)
+    # Pages arrive newest-first; within a page the list is oldest-first.
+    # Reverse the page order so the whole return is oldest-first (fill
+    # order in check_fills is chronological).
+    return ([px for page in reversed(pages) for px in page], latest_ts,
+            ok, [ts for page in reversed(ts_pages) for ts in page])
+
+
+class PaperQuoter:
+    """Pure quoting engine: no I/O. Owns its quote clocks (placed_ts /
+    window_ts, monotonic seconds); callers pass now_sec into step().
+
+    position is signed YES contracts; cash_c is hypothetical (negative =
+    spent buying). A fill buys/sells at the QUOTE price, not the touch.
+    """
+
+    def __init__(self, min_half_c=2.0, k=0.15, skew_per_c=0.5, soft_cap=3,
+                 hard_cap=5, quote_size=2, fair_move_cancel_c=2.0,
+                 max_age_min=15, max_lifetime_min=120, maker_fee_coeff=0.0):
+        self.min_half_c = min_half_c
+        self.k = k
+        self.skew_per_c = skew_per_c
+        self.soft_cap = soft_cap
+        self.hard_cap = hard_cap
+        self.quote_size = quote_size
+        self.fair_move_cancel_c = fair_move_cancel_c
+        self.max_age_min = max_age_min
+        self.max_lifetime_min = max_lifetime_min
+        # Maker-fee coefficient (Kalshi-style ceil(coeff*C*P*(1-P)) per
+        # fill, in cents). 0.0 on most Kalshi series; pass the series'
+        # coefficient if it charges a maker fee.
+        self.maker_fee_coeff = maker_fee_coeff
+        self.position = 0
+        self.cash_c = 0.0
+        self.fills = []
+        # Working-quote state, owned by step(): the quote prices and
+        # the sizes they were placed for (fixed at placement — see
+        # _fill), the fair / half-spread each side was placed at (for
+        # the fair-move / spread-widen cancels — PER SIDE, round-6
+        # B3: a late side placed after a sub-threshold fair move is
+        # judged against ITS OWN placement fair, not the first side's,
+        # or up to 2x fair_move_cancel_c of drift goes uncancelled),
+        # the last reference price (two-sided mid, or the last mark
+        # from a lone side / trade print — a lone side is judged
+        # against it, so stub dust cannot false-trip the loss cap; it
+        # updates on any mark so a quiet poll cannot snap it back to
+        # a stub), and the last valid mark (retained across
+        # empty-book polls so a transient fetch failure never wipes
+        # end-of-session P&L reporting).
+        self.our_bid = None
+        self.our_ask = None
+        self.our_bid_size = None
+        self.our_ask_size = None
+        self.placed_fair_bid = None
+        self.placed_fair_ask = None
+        self.placed_half_bid = None
+        self.placed_half_ask = None
+        self.last_mid = None
+        self.last_mark = None
+        # Quote clocks (monotonic seconds). placed_ts is when the
+        # current quote was (re-)placed (the re-peg / fair-move age
+        # clock); window_ts is when the review window started (the
+        # max_lifetime clock). They live here, not in the callers: a
+        # transient poll with no working quote (fair read failed, book
+        # fetch failed, crossed touch) must NOT wipe the window, or a
+        # 1-poll gap at hour 3 of a 4h H-097 session silently restarts
+        # the 4h lifetime (round-4 B4). The window survives such gaps
+        # and only restarts on a fill.
+        self.placed_ts = None
+        self.window_ts = None
+
+    def _clear_quotes(self):
+        """Clear the working quote (prices, sizes, per-side placed
+        fair / half, age clock). The review window (window_ts) is NOT
+        cleared: it survives a transient gap with no working quote and
+        only restarts on a fill or a new session."""
+        self.our_bid = self.our_ask = None
+        self.our_bid_size = self.our_ask_size = None
+        self.placed_fair_bid = self.placed_fair_ask = None
+        self.placed_half_bid = self.placed_half_ask = None
+        self.placed_ts = None
+
+    @classmethod
+    def from_args(cls, args):
+        """One construction site for run_live / run_synthetic."""
+        return cls(min_half_c=args.min_half_spread_c, k=args.k,
+                   skew_per_c=args.skew_per_c, soft_cap=args.soft_cap,
+                   hard_cap=args.hard_cap, quote_size=args.quote_size,
+                   fair_move_cancel_c=args.fair_move_cancel_c,
+                   max_age_min=args.max_age_min,
+                   max_lifetime_min=args.max_lifetime_min,
+                   maker_fee_coeff=args.maker_fee_coeff)
+
+    def _half_spread_c(self, uncertainty_c):
+        """Half-spread in cents (Decimal) at this uncertainty:
+        max(min_half, k * uncertainty). Decimal throughout: str() of
+        a float product (0.1 * 23.0) is '2.3000000000000003', which
+        would floor a 50c bid to 49c."""
+        return max(Decimal(str(self.min_half_c)),
+                   Decimal(str(self.k)) * Decimal(str(uncertainty_c)))
+
+    def quotes(self, fair_c, uncertainty_c):
+        """(bid_c|None, ask_c|None) after skew + inventory bands.
+
+        Integer cents (standard Kalshi ticks), computed with Decimal so
+        float dust cannot move a tick: the bid is floored and the ask
+        ceiled, so the placed spread is never narrower than the computed
+        one — a fractional quote (e.g. 14.5/18.5) is not placeable and
+        would break the fill rule (an ask at 14 would fill a 14.5c bid
+        that can never rest on the book). A side whose integer quote
+        falls outside [1, 99] is suppressed (None), not clamped into an
+        impossible price. Bands (quoting.md §3): |pos| <= soft_cap both
+        sides; soft_cap < |pos| < hard_cap reducing side only;
+        |pos| = hard_cap flat (no quotes). The §3 text contradicts
+        itself at |pos| = hard_cap ("reducing side" vs "no new
+        quotes"); the worked example ("=5 flat") settles it: at the
+        hard cap there are no quotes at all — and inventory then cannot
+        move except by a marketable take, which is out of scope here.
+        """
+        # Decimal throughout: str() of a float product (0.1 * 23.0) is
+        # '2.3000000000000003', which would floor a 50c bid to 49c.
+        half = self._half_spread_c(uncertainty_c)
+        skew = Decimal(str(self.skew_per_c)) * self.position
+        bid = int((Decimal(str(fair_c)) - half - skew)
+                  .to_integral_value(rounding=ROUND_FLOOR))
+        ask = int((Decimal(str(fair_c)) + half - skew)
+                  .to_integral_value(rounding=ROUND_CEILING))
+        if not 1 <= bid <= 99:
+            bid = None
+        if not 1 <= ask <= 99:
+            ask = None
+        if abs(self.position) >= self.hard_cap:
+            return None, None
+        if abs(self.position) <= self.soft_cap:
+            return bid, ask
+        # Reducing side only: long -> sell (ask) only; short -> buy only.
+        return (None, ask) if self.position > 0 else (bid, None)
+
+    def check_fills(self, mkt_bid_c, mkt_ask_c, trades_c=None):
+        """Fills from one book print + trade prints since last poll.
+        Returns a list of fill dicts (possibly empty). Each side fills
+        at most once per poll, independently: a whipsaw that lifts both
+        resting orders records both legs (net flat), not one fabricated
+        directional position. Order is fixed — BBO buy, BBO sell, then
+        trade prints oldest-first — so same-poll two-sided fills apply
+        in that order. Fill sizes are the placement-fixed our_bid_size /
+        our_ask_size (see _fill): a whipsaw's second leg fills the
+        size the resting order was placed for, not a size re-clamped
+        against the post-first-fill position. The quote prices are
+        read off self (round-7 P2): passing them as arguments while
+        reading sizes off self let a caller pass non-None prices with
+        a None size and crash inside _fill.
+        BBO vs trade prints are different (round-9 B2): a BBO fill
+        uses <= / >= — an opposite-side order RESTING at our price is
+        a guaranteed fill (in a price-time CLOB no ask can rest at P
+        until 100% of bids at >= P have matched, and step() rejects
+        a quote crossed at placement, so a lock can only form after
+        our quote was resting). A trade print AT our price stays
+        STRICT (< / >): a print at P means some order at P filled,
+        not necessarily ours — queue position is unknown. Fills are
+        volume-blind (round-9 M3): the BBO / print counts are
+        ignored, so a 1-contract print fills the full quote size.
+        """
+        our_bid_c, our_ask_c = self.our_bid, self.our_ask
+        out = []
+        buy_filled = sell_filled = False
+        if (our_bid_c is not None and mkt_ask_c is not None
+                and mkt_ask_c <= our_bid_c):
+            f = self._fill("buy", our_bid_c, self.our_bid_size)
+            if f is not None:
+                out.append(f)
+                buy_filled = True
+        if (our_ask_c is not None and mkt_bid_c is not None
+                and mkt_bid_c >= our_ask_c):
+            f = self._fill("sell", our_ask_c, self.our_ask_size)
+            if f is not None:
+                out.append(f)
+                sell_filled = True
+        if trades_c:
+            for px in trades_c:
+                if not buy_filled and our_bid_c is not None \
+                        and px < our_bid_c:
+                    f = self._fill("buy", our_bid_c, self.our_bid_size)
+                    if f is not None:
+                        out.append(f)
+                        buy_filled = True
+                elif not sell_filled and our_ask_c is not None \
+                        and px > our_ask_c:
+                    f = self._fill("sell", our_ask_c, self.our_ask_size)
+                    if f is not None:
+                        out.append(f)
+                        sell_filled = True
+                if buy_filled and sell_filled:
+                    break
+        return out
+
+    def _fill(self, side, price_c, size):
+        # `size` is the size the quote was placed for (fixed at
+        # placement — round-4 B3: a whipsaw's second leg cannot fill
+        # more than the order that was actually resting). It is
+        # computed in step() from the room to the hard cap at
+        # placement time (buy at most hard_cap - position, sell at
+        # most hard_cap + position; an opening sell from 0 is clamped
+        # too — it is not a reducing fill). Required, not defaulted:
+        # a fallback clamp here would silently re-clamp against the
+        # post-fill position, which is the B3 bug (round-6 P2).
+        # size <= 0 is a no-fill (only reachable by a direct call —
+        # step() always passes >= 1).
+        if size <= 0:
+            return None
+        # Maker fee, Kalshi-style: ceil(100 * coeff * size * P * (1-P))
+        # in cents (P as a fraction; price_c is in cents, so the code
+        # computes coeff * size * price_c * (100 - price_c) / 100).
+        # (P as a fraction). Decimal so an exact 7.0c fee stays 7c
+        # (float 0.07*4*0.5*0.5*100 = 7.000000000000001 -> ceil 8).
+        # Decimal(str(price_c)), not Decimal(price_c): a non-dyadic
+        # float price (e.g. 0.29) reintroduces binary dust without
+        # the str() (round-5 M2). Zero when maker_fee_coeff is 0.
+        fee_c = int((Decimal(str(self.maker_fee_coeff)) * size
+                     * Decimal(str(price_c))
+                     * (100 - Decimal(str(price_c)))
+                     / 100).to_integral_value(rounding=ROUND_CEILING)) \
+            if self.maker_fee_coeff else 0
+        if side == "buy":
+            self.position += size
+            self.cash_c -= price_c * size + fee_c
+        else:
+            self.position -= size
+            self.cash_c += price_c * size - fee_c
+        fill = {"side": side, "price_c": price_c, "count": size,
+                "fee_c": fee_c, "position": self.position,
+                "cash_c": round(self.cash_c, 2)}
+        self.fills.append(fill)
+        return fill
+
+    def cancel_reason(self, placed_fair_c, fair_c, placed_half_c,
+                      half_c, age_min):
+        """First applicable stale-quote cancel reason, or None.
+
+        fair_move: the fair moved >= fair_move_cancel_c since
+        placement. spread_widen: the half-spread WIDENED >=
+        fair_move_cancel_c since placement (the fair producer widened
+        uncertainty_c without the fair moving — a narrow quote left
+        exposed for up to max_age_min, round-5 M3); the same threshold
+        is used because a 2c half widening leaves the quote 2c too
+        narrow per side, the same order as a 2c fair move. A
+        TIGHTENING is not a cancel: a narrower half leaves the
+        resting quote wider than policy (safe, not stale) and the
+        re-peg timer re-tightens it — logging "spread_widen" for a
+        tightening is misleading (round-7 M1). repeg_timer:
+        max_age_min of quote age. Lifetime is NOT here: it is a
+        property of the review window, enforced in step() whether or
+        not a quote is resting (round-5 B2) — a quote cleared by a
+        fair outage at minute 115 must not let the session place fresh
+        quotes at minute 120. Decimal throughout (round-7 M1):
+        float subtraction misses exact-threshold moves
+        (abs(33.3 - 31.3) = 1.9999999999999964 < 2.0).
+        """
+        if abs(Decimal(str(fair_c)) - Decimal(str(placed_fair_c))) \
+                >= Decimal(str(self.fair_move_cancel_c)):
+            return "fair_move"
+        # No `half_c > placed_half_c` guard: fair_move_cancel_c > 0
+        # already implies a qualifying difference is a widening
+        # (round-8 P3). half_c / placed_half_c are Decimal from step()
+        # (floats in direct selftest calls) — Decimal(str(...))
+        # normalizes both without binary dust.
+        if Decimal(str(half_c)) - Decimal(str(placed_half_c)) \
+                >= Decimal(str(self.fair_move_cancel_c)):
+            return "spread_widen"
+        if age_min >= self.max_age_min:
+            return "repeg_timer"
+        return None
+
+    def paper_pnl_c(self, mark_c):
+        """Hypothetical P&L vs a mark (the market mid), in cents."""
+        return round(self.cash_c + self.position * mark_c, 2)
+
+    def observe_mark(self, mkt_bid_c, mkt_ask_c, trades_c=None):
+        """Mark for a book print; updates last_mid / last_mark.
+
+        The reference is the latest real print if there is one, else
+        the last reference price (round-7 P1 — a single `ref` replaces
+        the round-5/6 tangle of last_mid-vs-last_trade branches). When
+        there is NO reference (`ref is None`), nothing anchors
+        last_mid (round-8 B1): a >50c-spread mid is not a market price
+        and a lone side only bounds the price (a lone ask bounds
+        price <= ask, a lone bid price >= bid) — anchoring either one
+        fabricates a reference that later marks real fills at a
+        phantom price and false-trips the loss cap. Two-sided book:
+        the mid when the spread is <= 50c (a genuine two-sided
+        market), or `ref` clamped into the book when the spread is
+        wider (a trade print, or the last reference when the book is
+        unchanged and quiet — round-7 B2a: a quiet (1, 99) poll must
+        not overwrite the mark to the 50c mid and fabricate a ~38c
+        P&L swing out of zero market activity). A wide book with no
+        reference carries no mark at all. A lone side with no
+        reference is ignored entirely — no mark this poll, last_mark
+        retained (round-7 B2b: a 99c stub after a fill must not mark
+        a 27c short at 99c and false-trip the loss cap). With a
+        reference, a lone side marks only when it is adverse price
+        discovery against `ref` (lone bid >= ref, lone ask <= ref) —
+        there is no explicit 1c/99c stub threshold in this branch
+        (round-11 M4): a 1c bid marks only when ref <= 1c, a 99c ask
+        only when ref >= 99c, which is exactly the adversity test.
+        A lone side on the stale side of `ref` is dust and the latest
+        trade print (a real execution) is the mark instead, so a
+        sweep that lifts our quote and leaves a stub book behind does
+        not leave last_mark stuck at the pre-sweep mid (round-4 B2).
+        An empty book with trade prints marks at the latest print
+        (round-5 B3b).
+        last_mid IS the reference: it updates on ANY mark. last_mark
+        is retained across empty-book polls so a transient fetch
+        failure never wipes P&L reporting.
+        Returns the mark, or None when this print carries no usable
+        mark.
+        """
+        mark = None
+        last_trade = trades_c[-1] if trades_c else None
+        ref = last_trade if last_trade is not None else self.last_mid
+        if mkt_bid_c is not None and mkt_ask_c is not None:
+            spread = mkt_ask_c - mkt_bid_c
+            # Scavenger liquidity routinely sits at 2-3c / 97-98c, not
+            # only 1c / 99c (round-13 M3): a 98c ask is a stub side
+            # too, so (48, 98) must clamp like (47, 98), not jump to
+            # a 73c mid.
+            stub_side = mkt_bid_c <= 3 or mkt_ask_c >= 97
+            # Wide when the spread is > 50c, or when a stub side
+            # makes the mid meaningless even below the 50c cliff
+            # (round-10 M2): (49, 99) must not jump to a 74c mid when
+            # (48, 99) clamps to the 48c bid. A tight stub book
+            # (spread <= 10, e.g. (1, 2)) still takes the mid — the
+            # market genuinely sits there.
+            if spread > 50 or (stub_side and spread > 10):
+                # Wide / scavenger book: the mid is not a market.
+                # With a reference, clamp it into the book; without
+                # one, no mark (round-8 B1 — never anchor a wide
+                # mid as the reference).
+                mark = (max(mkt_bid_c, min(mkt_ask_c, ref))
+                        if ref is not None else None)
+            else:
+                mark = (mkt_bid_c + mkt_ask_c) / 2
+        elif mkt_bid_c is not None or mkt_ask_c is not None:
+            single = (mkt_bid_c if mkt_bid_c is not None else mkt_ask_c)
+            lone_bid = mkt_bid_c is not None
+            if ref is None:
+                # No reference: a lone side only bounds the price,
+                # it never anchors last_mid (round-8 B1).
+                mark = None
+            elif (lone_bid and single >= ref) or \
+                    (not lone_bid and single <= ref):
+                mark = single
+            elif last_trade is not None:
+                mark = last_trade
+        elif last_trade is not None:
+            mark = last_trade
+        if mark is not None:
+            self.last_mid = mark
+            self.last_mark = mark
+        return mark
+
+    def step(self, fair_c, uncertainty_c, mkt_bid_c, mkt_ask_c, side,
+             now_sec, max_paper_loss_c, trades_c=None, book_ok=True,
+             final_poll=False, kill_switch=False, mark_trades_c=None,
+             market_closed=False):
+        """One poll transition (the single state machine for run_live,
+        run_synthetic, and the selftest — PONYTAIL 1). Updates
+        self.our_bid / self.our_ask / self.placed_fair_* /
+        self.placed_half_* / the quote clocks. Returns (events, halt,
+        placed): `placed` is True when quotes were (re-)placed this
+        poll — run_live uses it to invalidate the trade-print anchor
+        when the trades fetch failed (round-6 B1(2)): a new quote must
+        not inherit a stale anchor.
+
+        now_sec is monotonic seconds (time.monotonic() in run_live,
+        i * poll_sec in run_synthetic). The quote clocks are derived
+        from it and the quoter's own placed_ts / window_ts — the
+        callers keep no timer state. age_min is minutes since the
+        working quote was (re-)placed (re-peg / fair-move clock);
+        window_min is minutes since the review window started (first
+        placement, cleared by a fill and restarted when a replacement
+        quote is placed (round-8 B2 — the window times the
+        replacement quote, so a fill that pushes inventory to the
+        hard cap, where no replacement is placeable, must not start
+        a clock that halts the session 120 min later while the
+        position is still open). The two must stay separate: the
+        re-peg timer re-places every max_age_min, so a lifetime
+        measured from placement would never fire. The window survives
+        a transient poll with no working quote (fair read failed, book
+        fetch failed, crossed touch): only a fill clears it, so a
+        1-poll gap at hour 3 of a 4h session does not silently
+        restart the 4h lifetime (round-4 B4).
+
+        fair_c may be None (the fair read failed): fills and the
+        paper-loss kill switch still run (they need only the book),
+        but working quotes are CANCELLED (cancel:fair_unavailable) —
+        a dead fair feed must not leave quotes exposed. The lifetime
+        does NOT depend on the fair, so it is still checked on a
+        fair=None poll: a quote whose window expired while the feed
+        was dead dies on max_lifetime, not fair_unavailable. A poll
+        with no fair never invents quotes.
+
+        book_ok=False means the orderbook fetch itself failed (not an
+        empty book): placement is skipped that poll, so a quote is
+        never placed blind past a crossed touch the fetch would have
+        shown. Fills and the kill switch still run on whatever book
+        data exists (both None on a failed fetch, so they no-op).
+
+        final_poll is the last poll of a run: max_lifetime is not
+        reported (the session is ending anyway — which of max_lifetime
+        / session_end fires otherwise depends on millisecond fetch
+        latency, round-4 M2), no fresh quotes are placed (round-4
+        M6), and any working quotes are cancelled with
+        "cancel:session_end" in this poll's own row (round-5 P5 —
+        no duplicate post-loop row). A lifetime expiring on any
+        earlier poll still halts.
+        """
+        events = []
+        halt = False
+        placed = False
+        age_min = ((now_sec - self.placed_ts) / 60.0
+                   if self.placed_ts is not None else 0.0)
+        window_min = ((now_sec - self.window_ts) / 60.0
+                      if self.window_ts is not None else 0.0)
+        # 1. Fills (None-safe per side — check_fills guards each side,
+        # so a one-sided book still fills the side that traded through
+        # and still trips the kill switch below). Trade prints fill
+        # quotes the BBO missed (see check_fills).
+        fills = self.check_fills(
+                                 mkt_bid_c, mkt_ask_c, trades_c)
+        events += [f"fill:{f['side']}@{f['price_c']}x{f['count']}"
+                   for f in fills]
+        if fills:
+            self._clear_quotes()
+            # A fill does NOT start a review window (round-8 B2): the
+            # window is for the REPLACEMENT quote, and step 4 starts
+            # it when (and only when) a replacement is actually
+            # placed. Starting it here would halt the session on
+            # max_lifetime 120 min after a fill that pushed inventory
+            # to the hard cap (no replacement placeable), disabling
+            # loss-cap monitoring and P&L logging on the open
+            # position for the rest of a long run. (Round-7 B1's
+            # fill-at-expiry case is covered too: with no window
+            # running, the lifetime check below cannot fire on the
+            # fill poll.)
+            self.window_ts = None
+            # The fill price is the reference when there are no trade
+            # prints (round-10 B2, superseding round-9 B1's
+            # "only when last_mid is None"): a fill is a real
+            # execution at that price. Had the quote been live, a
+            # crossing bid would have printed a trade at the fill
+            # price; without it, a stale last_mid from a much earlier
+            # book would mark the new fill at a phantom price (a 22c
+            # short filled on a 23c bid marked at a frozen 75c ref).
+            # With trade prints, observe_mark uses the print as the
+            # reference instead, so no seeding is needed — and a flat
+            # Poll-0 wide/stub book (no fill) stays unanchored.
+            if not trades_c:
+                self.last_mid = fills[-1]["price_c"]
+                self.last_mark = fills[-1]["price_c"]
+        # 2. Paper-loss kill switch, marked via observe_mark (mid on a
+        # two-sided book; a lone side only when it is adverse price
+        # discovery, never stub dust; a trade print when the lone side
+        # is dust — see observe_mark). The external kill switch
+        # (quoting.md §4) is handled here too (round-8 P1): fills run
+        # first (round-4 B1 — a market that blew through the resting
+        # quote before the switch was pulled is a real fill), then the
+        # switch cancels everything and halts; it takes precedence
+        # over the loss cap on the same poll. run_live passes it in
+        # instead of duplicating fill/mark/clear plumbing.
+        # The loss cap is gated on last_mark, NOT this poll's mark
+        # (round-10 B1): a fill can push paper_pnl_c(last_mark) past
+        # the cap on a poll where observe_mark returns None (one-sided
+        # book on the non-adverse side of last_mid), and gating on
+        # mark would skip the trip even though the row logs that P&L.
+        # observe_mark updates last_mid / last_mark (the cap below
+        # reads last_mark, not this poll's return — see the round-10
+        # B1 note above). It sees mark_trades_c, not trades_c:
+        # re-fetched already-consumed prints may still fill (they are
+        # real executions after the anchor), but they must not
+        # overwrite a newer book mark (round-13 B1). None means "same
+        # as trades_c" (synthetic replays and selftest, which have no
+        # timestamps and no re-fetch).
+        self.observe_mark(mkt_bid_c, mkt_ask_c,
+                          trades_c if mark_trades_c is None
+                          else mark_trades_c)
+        if kill_switch:
+            events.append("cancel_all:kill_switch")
+            self._clear_quotes()
+            halt = True
+        elif market_closed:
+            # The market closed / settled mid-session (round-13 B2):
+            # cancel everything and halt — no re-quote on a dead
+            # market, and open inventory stays marked at last_mark
+            # (the frozen pre-close mark) instead of being re-pegged.
+            events.append("cancel_all:market_closed")
+            self._clear_quotes()
+            halt = True
+        elif self.last_mark is not None \
+                and self.paper_pnl_c(self.last_mark) \
+                <= -max_paper_loss_c:
+            events.append("cancel_all:paper_loss_cap")
+            self._clear_quotes()
+            halt = True
+        # 3. Lifetime (review-window property, NOT a resting-quote
+        # property): if the window has expired, the session halts even
+        # when no quote is resting (round-5 B2 — quotes cleared by a
+        # fair outage at minute 115 must not let the session place
+        # fresh quotes at minute 120). On the final poll the session
+        # is ending anyway, so an expired window is reported as
+        # session_end below, not max_lifetime.
+        if (not halt and self.window_ts is not None
+                and window_min >= self.max_lifetime_min
+                and not final_poll):
+            events.append("cancel:max_lifetime")
+            self._clear_quotes()
+            halt = True
+        # 3b. Final poll: working quotes end as session_end in this
+        # poll's own row (round-5 P5 — no duplicate post-loop row).
+        elif final_poll and (self.our_bid is not None
+                             or self.our_ask is not None):
+            events.append("cancel:session_end")
+            self._clear_quotes()
+        # 3c. Stale-quote cancel (fair move / spread widen / re-peg
+        # timer) for a resting quote. max_lifetime HALTS the session
+        # (enforced above, not here): the quote's review window is
+        # over, and re-placing on the same poll would turn "cancel
+        # unfilled after 4h" into a 1-poll re-peg forever.
+        elif ((self.our_bid is not None or self.our_ask is not None)
+                and not halt):
+            if fair_c is None:
+                events.append("cancel:fair_unavailable")
+                self._clear_quotes()
+            else:
+                half_now = self._half_spread_c(uncertainty_c)
+                reason = None
+                # Per-side baselines (round-6 B3): each side is judged
+                # against ITS OWN placement fair/half. A side without
+                # a baseline (only manually-set test quotes) is
+                # skipped, not crashed on.
+                if self.our_bid is not None \
+                        and self.placed_fair_bid is not None:
+                    reason = self.cancel_reason(
+                        self.placed_fair_bid, fair_c,
+                        self.placed_half_bid, half_now, age_min)
+                if reason is None and self.our_ask is not None \
+                        and self.placed_fair_ask is not None:
+                    reason = self.cancel_reason(
+                        self.placed_fair_ask, fair_c,
+                        self.placed_half_ask, half_now, age_min)
+                if reason:
+                    events.append(f"cancel:{reason}")
+                    self._clear_quotes()
+        # 4. (Re-)place, each side independently: a side crossed at
+        # placement is placed on a later poll once the book uncrosses,
+        # without waiting for the resting side to fill or age out
+        # (round-4 M3). A quote that would cross the touch
+        # (our_bid >= mkt_ask, our_ask <= mkt_bid) is REJECTED, not
+        # placed: a post_only maker order there is rejected outright,
+        # and without post_only it would execute immediately as a
+        # taker — neither is a maker quote, and logging it as one
+        # would fabricate a fill at the crossed price on the next
+        # poll. Sizes are fixed at placement (see _fill); quotes()
+        # already guarantees room to the hard cap. A side added late
+        # to a working quote gets its OWN fair / half baseline
+        # (round-6 B3) but inherits the working quote's age clock
+        # (placed_ts is only (re-)based when nothing was working):
+        # conservative — it re-pegs with the older quote, never
+        # later. A late side must also not self-cross our own resting
+        # opposite quote (round-5 B4). No fresh quotes on the final
+        # poll (round-4 M6).
+        if not halt and fair_c is not None and not final_poll:
+            if not book_ok:
+                if self.our_bid is None and self.our_ask is None:
+                    events.append("no_quote:book_unavailable")
+            else:
+                raw_bid, raw_ask = self.quotes(fair_c, uncertainty_c)
+                bid, ask = raw_bid, raw_ask
+                # One half-spread for this poll (round-7 P3): the
+                # per-side baselines below reuse it instead of
+                # recomputing _half_spread_c per side.
+                half_now = self._half_spread_c(uncertainty_c)
+                if side == "buy":
+                    ask = None
+                elif side == "sell":
+                    bid = None
+                # Placement-fixed sizes (round-4 B3).
+                bid_size = (min(self.quote_size,
+                                self.hard_cap - self.position)
+                            if bid is not None else None)
+                ask_size = (min(self.quote_size,
+                                self.hard_cap + self.position)
+                            if ask is not None else None)
+                # A reducing fill must not flip the sign (round-11
+                # M1): above the soft cap only the reducing side is
+                # quoted, and a quote larger than the open position
+                # would overshoot flat to the opposite side (e.g.
+                # position +2, quote-size 4 -> -2). Inside the soft
+                # cap both sides quote at FULL size (quoting.md §3),
+                # so the clamp is gated on |position| > soft_cap
+                # (round-12 B2) — clamping inside the cap would make
+                # a symmetric whipsaw ratchet inventory upward.
+                # An increasing (opening) fill is already bounded by
+                # the hard-cap room above.
+                if bid is not None and self.position < -self.soft_cap:
+                    bid_size = min(bid_size, -self.position)
+                if ask is not None and self.position > self.soft_cap:
+                    ask_size = min(ask_size, self.position)
+                crossed = False
+                if self.our_bid is None and bid is not None:
+                    if mkt_ask_c is not None and bid >= mkt_ask_c:
+                        events.append("no_quote:crossed_bid")
+                        crossed = True
+                    elif self.our_ask is not None \
+                            and bid >= self.our_ask:
+                        # Self-cross (round-5 B4): paper quotes are not
+                        # reflected in mkt_bid/ask, so a late side
+                        # placed after a sub-threshold fair move can
+                        # sit at or through our own resting opposite
+                        # quote (when fair_move_cancel_c > 2 *
+                        # min_half). Reject it; the resting side is
+                        # untouched.
+                        events.append("no_quote:self_crossed_bid")
+                        crossed = True
+                    else:
+                        self.our_bid = bid
+                        self.our_bid_size = bid_size
+                        # Per-side baseline (round-6 B3): this side is
+                        # judged against ITS OWN placement fair/half.
+                        self.placed_fair_bid = fair_c
+                        self.placed_half_bid = half_now
+                        placed = True
+                if self.our_ask is None and ask is not None:
+                    if mkt_bid_c is not None and ask <= mkt_bid_c:
+                        events.append("no_quote:crossed_ask")
+                        crossed = True
+                    elif self.our_bid is not None \
+                            and ask <= self.our_bid:
+                        events.append("no_quote:self_crossed_ask")
+                        crossed = True
+                    else:
+                        self.our_ask = ask
+                        self.our_ask_size = ask_size
+                        self.placed_fair_ask = fair_c
+                        self.placed_half_ask = half_now
+                        placed = True
+                if placed and self.placed_ts is None:
+                    # Fresh (re-)placement, not a late side added to
+                    # a working quote: (re-)base the age clock, and
+                    # start the review window if there is none (a
+                    # fill cleared it — round-8 B2 — and the window
+                    # only runs while a quote is actually working).
+                    # Fair/half baselines are per-side (set above).
+                    # The age clock stays shared: a late side inherits
+                    # the working quote's age (conservative — it
+                    # re-pegs with the older quote, never later).
+                    self.placed_ts = now_sec
+                    if self.window_ts is None:
+                        self.window_ts = now_sec
+                elif self.our_bid is None and self.our_ask is None:
+                    # The reason follows the REQUESTED side's raw
+                    # quote (round-10 M1): with --side sell and the
+                    # ask out of [1, 99], raw_bid exists but the sell
+                    # side is out of range — not side_filtered. A raw
+                    # None can also mean band-suppressed (above the
+                    # soft cap only the reducing side is quotable),
+                    # so the band is checked per side: a short above
+                    # the soft cap has no quotable ask, and the bid
+                    # was side-filtered, not out of range.
+                    if not crossed:
+                        if abs(self.position) >= self.hard_cap:
+                            events.append("no_quote:inventory_cap")
+                        elif ((side in ("both", "buy")
+                               and raw_bid is None
+                               and not self.position > self.soft_cap)
+                              or (side in ("both", "sell")
+                                  and raw_ask is None
+                                  and not self.position < -self.soft_cap)):
+                            events.append("no_quote:out_of_range")
+                        else:
+                            # A side existed but --side filtered it out
+                            # (e.g. sell-only while short, where only
+                            # the buy side reduces inventory).
+                            events.append("no_quote:side_filtered")
+        return events, halt, placed
+
+
+def _finite_num(val, label):
+    """A finite number (not bool), or raise ValueError."""
+    if isinstance(val, bool):
+        raise ValueError(f"{label} must be a number, not a boolean")
+    try:
+        num = float(val)
+    except (TypeError, ValueError):
+        raise ValueError(f"{label} {val!r} is not a number")
+    if not math.isfinite(num):
+        raise ValueError(f"{label} {num!r} is not finite")
+    return num
+
+
+def _price_num(val, label):
+    """A finite 0..100c price (not bool), or raise ValueError."""
+    num = _finite_num(val, label)
+    if not 0.0 <= num <= 100.0:
+        raise ValueError(f"{label} {num!r} is not a 0..100c price")
+    return num
+
+
+def _validate_fair_value(fair_raw, unc_raw, default_unc, where):
+    """(fair, unc) in YES cents, validated: numbers (not bool), finite,
+    fair 0..100, unc >= 0. Shared by _read_fair (fair file / CLI) and
+    run_synthetic (snapshot fair) so the two sites cannot drift
+    (round-5 P4). `where` names the source for error messages;
+    unc_raw None means "use default_unc"."""
+    fair = _price_num(fair_raw, f"{where} fair_c")
+    unc = _finite_num(default_unc if unc_raw is None else unc_raw,
+                      f"{where} uncertainty_c")
+    if unc < 0:
+        raise ValueError(f"{where} uncertainty_c {unc!r} is not "
+                         "a finite >= 0 value")
+    return fair, unc
+
+
+def _read_fair(args):
+    """(fair value, uncertainty) in YES cents, validated (finite,
+    fair 0..100, uncertainty >= 0).
+
+    --fair-file is re-read every poll; a non-atomic truncate-and-write
+    by the fair producer raises JSONDecodeError (the caller catches it
+    per poll — a failed fair read cancels working quotes that poll, it
+    never kills a multi-hour run). A fair file older than
+    --max-fair-age-sec is stale (the feed died) and raises too.
+    --fair-cents is a single CLI value, no staleness check.
+    The file may also carry "uncertainty_c" (round-4 M4): the live
+    fair producer can widen it as the market moves — the CLI default
+    is dead under the min-half floor unless uncertainty_c > 13.33c,
+    so a file that cannot update it can never widen the spread. When
+    absent, --fair-uncertainty-c is used. JSON booleans are rejected
+    (round-4 M5): bool subclasses int, so {"fair_c": true} would
+    silently become 1.0.
+    """
+    if args.fair_file:
+        path = Path(args.fair_file)
+        try:
+            raw = json.loads(path.read_text())
+            age = time.time() - path.stat().st_mtime
+        except (OSError, json.JSONDecodeError) as e:
+            raise ValueError(f"cannot read fair file {path}: {e}")
+        # A producer that writes `null`, a scalar, or a list on an
+        # upstream outage would make raw["fair_c"] raise TypeError —
+        # and run_live only catches ValueError around _read_fair, so
+        # the session would crash mid-run instead of cancelling
+        # quotes for one poll (round-6 B4).
+        if not isinstance(raw, dict):
+            raise ValueError(f"fair file {path} is not a JSON object: "
+                             f"{raw!r}")
+        try:
+            fair, unc = _validate_fair_value(
+                raw["fair_c"], raw.get("uncertainty_c"),
+                args.fair_uncertainty_c, f"fair file {path}")
+        except KeyError as e:
+            raise ValueError(f"fair file {path} has no numeric fair_c: {e}")
+        if age > args.max_fair_age_sec:
+            raise ValueError(f"fair file {path} is stale "
+                             f"({age:.0f}s > {args.max_fair_age_sec}s)")
+    else:
+        fair, unc = _validate_fair_value(
+            args.fair_cents, None, args.fair_uncertainty_c, "--fair-cents")
+    return fair, unc
+
+
+def _emit_row(path, row):
+    """Append one row to a results JSONL file and print it."""
+    path.parent.mkdir(parents=True, exist_ok=True)
+    s = json.dumps(row)
+    with open(path, "a") as f:
+        f.write(s + "\n")
+    print(s)
+
+
+def _row_base(args, fair, mkt_bid, mkt_ask, q, events, paper_pnl,
+              unc=None, **extra):
+    row = {"ts": datetime.now(timezone.utc).isoformat(),
+           "paper_only": True, "session_id": SESSION_ID,
+           "ticker": args.ticker,
+           "hypothesis": args.hypothesis, "preset": args.preset,
+           "fair_c": fair, "uncertainty_c": unc,
+           "fair_source": args.fair_file or "cli",
+           "mkt_bid_c": mkt_bid, "mkt_ask_c": mkt_ask,
+           "our_bid_c": q.our_bid, "our_ask_c": q.our_ask,
+           "our_bid_size": q.our_bid_size,
+           "our_ask_size": q.our_ask_size,
+           "position": q.position, "cash_c": round(q.cash_c, 2),
+           "paper_pnl_c": paper_pnl,
+           "events": events}
+    row.update(extra)
+    return row
+
+
+def run_live(args):
+    """Poll the live book, paper-quote, log every poll to maker_quotes.jsonl.
+
+    Polls once at t=0 and once more at/after duration end, so fills in
+    the final interval are observed instead of silently dropped. The
+    quoter owns the quote / review-window clocks (PaperQuoter.placed_ts
+    / window_ts, driven by now_sec passed into step()); this runner
+    only owns the poll loop, the kill-switch check, and the trade-print
+    fetch window (trades_since).
+    """
+    q = PaperQuoter.from_args(args)
+    c = read_only_client()
+    # Fail fast on a closed / settled / paused market (round-13 B2):
+    # a dead market returns HTTP 200 with an empty orderbook, so
+    # without this the run would log phantom quotes for the full
+    # duration. A failed status fetch (None) proceeds — the book
+    # will show the empty book.
+    _status = market_status(c, args.ticker)
+    if _status is not None and _status not in QUOTABLE_STATUSES:
+        print(f"market {args.ticker} is {_status}, not quotable — "
+              f"aborting", file=sys.stderr)
+        return 2
+    t0 = time.monotonic()
+    # trades_since is a KALSHI SERVER timestamp (the newest trade
+    # created_time observed), never a host wall time (round-5 M5):
+    # mixing host time in admits pre-placement prints when the host
+    # lags and skips real prints when it leads. It is the latest print
+    # observed before the current quote's placement, so prints fetched
+    # after it are post-placement (up to the ~0.3s between the fetch
+    # and the placement in the same poll — the residual window, bounded
+    # by poll execution time). The anchor is maintained by fetching
+    # trades on EVERY poll, even when flat: a flat poll's fetch only
+    # advances the anchor, so a placement always has a fresh
+    # pre-placement anchor. When no print has ever been observed
+    # (trades_since is None) the fetch is anchor-only (newest print,
+    # 1 page) and nothing is credited that poll — prints fetched then
+    # may predate the placement, and crediting them would fabricate
+    # fills; only that one poll's prints are missed (conservative).
+    trades_since = None
+    # fed_trade_ts: the newest trade timestamp already fed to
+    # observe_mark (round-13 B1). A re-fetch after a failed poll
+    # replays already-consumed prints; only prints NEWER than this
+    # watermark may mark (a stale 95c spike print must not overwrite
+    # a newer 74c book mark). Fills still use all of trades_c.
+    fed_trade_ts = None
+    polls = 0
+    paper_pnl = None
+    while True:
+        try:
+            fair, unc = _read_fair(args)
+        except ValueError as e:
+            # A failed fair read skips this poll's quoting (step()
+            # cancels working quotes with fair_c=None), it never kills
+            # the run.
+            print(f"  !! fair read failed: {e}", file=sys.stderr)
+            fair, unc = None, args.fair_uncertainty_c
+        # Trade prints FIRST, then the book (round-7 M2): if a sweep
+        # happens between the two fetches, the prints fill the resting
+        # quote and step 4 cross-checks the replacement against a
+        # pre-sweep book, potentially placing an already-crossed
+        # quote. Fetching trades first makes the BBO at placement at
+        # least as fresh as the prints. Credited to step only when a
+        # quote is working or inventory is open (round-5 B3c): with no
+        # resting quote the prints cannot fill anything, but with open
+        # inventory they are still the mark after a sweep
+        # (observe_mark's trade fallback). When flat they only advance
+        # the anchor. A failed fetch (trades_ok False) credits nothing
+        # and does not advance the anchor — the next poll re-fetches
+        # the full window (round-6 B1(2)). A successful fetch that
+        # finds zero trades in history anchors trades_since at _EPOCH
+        # (round-6 B1(1)): without it, a strike that starts trading
+        # hours into a session would have its first burst discarded by
+        # the anchor-only branch forever.
+        trades_c = []
+        trade_ts = []
+        latest_ts = None
+        trades_ok = True
+        credit = (q.our_bid is not None or q.our_ask is not None
+                  or q.position != 0)
+        if credit and trades_since is not None:
+            # Partial pages are KEPT on failure (round-12 M1): every
+            # returned print already satisfies ts > since, so wiping
+            # trades_c would permanently erase a real sweep fill if
+            # this poll then cancels/re-pegs the quote. Only the
+            # ANCHOR is held back (ok=False), so the next poll
+            # re-fetches the full window past the gap.
+            trades_c, latest_ts, trades_ok, trade_ts = \
+                recent_trade_prices(c, args.ticker, trades_since)
+        else:
+            # Anchor-only fetch (flat, or no anchor yet): the newest
+            # print's timestamp only, via the dedicated 1-request
+            # helper (round-11 B1). Nothing is credited — prints
+            # fetched now may predate the placement. Forcing this
+            # through the paginated since-scan with limit=1,
+            # max_pages=1 always "truncated" on any market with >= 2
+            # trades, wedging trades_since=None for the whole run.
+            latest_ts, trades_ok = _latest_trade_ts(c, args.ticker)
+        if trades_ok:
+            if latest_ts is not None:
+                if trades_since is None or latest_ts > trades_since:
+                    trades_since = latest_ts
+            elif trades_since is None:
+                trades_since = _EPOCH
+        # Mark trades: only prints NEWER than the fed watermark
+        # (round-13 B1). A re-fetch replays already-consumed prints;
+        # those may still fill (they are real executions after the
+        # anchor), but they must not overwrite a newer book mark.
+        # The watermark advances to the newest FED print only.
+        fresh_ts = [t for t in trade_ts
+                    if fed_trade_ts is None or t > fed_trade_ts]
+        mark_trades_c = [p for p, t in zip(trades_c, trade_ts)
+                         if fed_trade_ts is None or t > fed_trade_ts]
+        if fresh_ts:
+            fed_trade_ts = max(fresh_ts)
+        book_ok = True
+        try:
+            mkt_bid, mkt_ask = orderbook_bbo(c, args.ticker)
+        except Exception as e:  # noqa: BLE001 - a failed poll logs, not dies
+            print(f"  !! orderbook fetch failed: {e}", file=sys.stderr)
+            mkt_bid, mkt_ask = None, None
+            book_ok = False
+        # Market status (round-13 B2): a KXBTCD strike can close or
+        # settle mid-session; the book alone cannot tell a dead
+        # market from an illiquid live one (both are empty). A
+        # failed fetch (None) proceeds — only a definitive
+        # non-quotable status halts.
+        _mkt_status = market_status(c, args.ticker)
+        market_closed = (_mkt_status is not None
+                         and _mkt_status not in QUOTABLE_STATUSES)
+        now_sec = time.monotonic()
+        remaining_before = (args.duration_min * 60.0 - (now_sec - t0))
+        # The final poll: remaining_before <= 0 exactly on the last
+        # poll (round-5 B1 — the old `< poll_sec` fired on the
+        # penultimate poll too: each poll's fetch latency accumulates,
+        # so by the penultimate poll remaining_before is already under
+        # poll_sec, suppressing re-placement and max_lifetime for a
+        # whole final interval). A non-final poll starts before the
+        # session end, so its remaining_before is > 0; the final poll
+        # starts at or after it. Never on poll 0 (a 1-poll run still
+        # has to place quotes).
+        final_poll = polls > 0 and remaining_before <= 0
+        events, halt, placed = q.step(
+            fair, unc, mkt_bid, mkt_ask, args.side, now_sec,
+            args.max_paper_loss_c, trades_c=trades_c,
+            book_ok=book_ok, final_poll=final_poll,
+            kill_switch=KILL_SWITCH.exists(),
+            mark_trades_c=mark_trades_c,
+            market_closed=market_closed)
+        if placed and not trades_ok:
+            # The trades fetch failed on a poll that (re-)placed a
+            # quote: the old anchor predates the new quote, so the
+            # next poll would replay pre-placement prints as
+            # fills. Invalidate — the next poll re-anchors
+            # (missing at most one poll of prints, conservative)
+            # rather than fabricating a fill (round-6 B1(2)).
+            trades_since = None
+        paper_pnl = (q.paper_pnl_c(q.last_mark)
+                     if q.last_mark is not None else None)
+        row = _row_base(args, fair, mkt_bid, mkt_ask, q, events, paper_pnl, unc=unc)
+        _emit_row(OUT, row)
+        polls += 1
+        if halt:
+            print("paper quoting halted (cancel-all / max lifetime) — "
+                  "no re-quote until reviewed")
+            break
+        if final_poll:
+            # This poll started at/after duration end and already
+            # session_ended any working quotes in-step: done.
+            break
+        # Sleep to the next poll, never past the session end. A poll
+        # that started just before duration end (remaining_before in
+        # (0, poll execution time]) sleeps ~0 and the next iteration
+        # is the final poll, so no post-loop backstop row is needed
+        # (round-9 P1 — the old dual time.monotonic() read plus
+        # backstop existed only to patch that ~5ms edge).
+        time.sleep(min(args.poll_sec, max(0.0, remaining_before)))
+    print(f"paper quoting done: {polls} polls, position {q.position}, "
+          f"cash {q.cash_c:.2f}c, paper P&L "
+          f"{(f'{paper_pnl:.2f}c' if paper_pnl is not None else 'n/a')} "
+          f"(marked at {q.last_mark if q.last_mark is not None else 'n/a'}), "
+          f"{len(q.fills)} fills -> {OUT}")
+    return 0
+
+
+def _validate_snapshot(s, i, args):
+    """(fair, unc, mkt_bid, mkt_ask, trades) for one snapshot, or raise
+    ValueError. Shared by the pre-validation pass and the replay loop
+    so the two cannot drift (round-8 M2)."""
+    if not isinstance(s, dict):
+        raise ValueError(f"snapshot {i} is not a JSON object: {s!r}")
+    # Fair and uncertainty are resolved separately (round-12 M3).
+    # Fair: snapshot wins; an explicit null is an outage row (the
+    # fair is unavailable this poll, not defaulted from CLI/file —
+    # so a live log's cancel:fair_unavailable replays); absent means
+    # CLI / --fair-file. Uncertainty: snapshot wins, else the fair
+    # source's unc (a snapshot unc used to be silently dropped when
+    # the fair came from CLI/file).
+    if s.get("fair_c") is not None:
+        fair = _price_num(s.get("fair_c"), f"snapshot {i} fair_c")
+        fair_source_unc = args.fair_uncertainty_c
+    elif "fair_c" in s:
+        fair = None
+        fair_source_unc = args.fair_uncertainty_c
+    else:
+        # No fair anywhere: say so plainly (round-9 M4) instead of
+        # surfacing _read_fair's "--fair-cents fair_c None is not a
+        # number".
+        if args.fair_cents is None and not args.fair_file:
+            raise ValueError(f"snapshot {i} has no fair_c and no "
+                             "--fair-cents / --fair-file given")
+        fair, fair_source_unc = _read_fair(args)
+    if s.get("uncertainty_c") is not None:
+        unc = _finite_num(s.get("uncertainty_c"),
+                          f"snapshot {i} uncertainty_c")
+        if unc < 0:
+            raise ValueError(f"snapshot {i} uncertainty_c {unc!r} is "
+                             "not a finite >= 0 value")
+    else:
+        unc = fair_source_unc
+    # Snapshot book / trade validation (round-7 M4, round-8 M2):
+    # bid/ask/trades are 0..100c prices (not bool), bid <= ask (a
+    # crossed book is an input error, not a book).
+    mkt_bid, mkt_ask = s.get("bid_c"), s.get("ask_c")
+    if mkt_bid is not None:
+        mkt_bid = _price_num(mkt_bid, f"snapshot {i} bid_c")
+    if mkt_ask is not None:
+        mkt_ask = _price_num(mkt_ask, f"snapshot {i} ask_c")
+    if (mkt_bid is not None and mkt_ask is not None
+            and mkt_bid > mkt_ask):
+        raise ValueError(f"snapshot {i} bid_c {mkt_bid} > ask_c "
+                         f"{mkt_ask} (crossed book)")
+    trades = s.get("trades_c")
+    if trades is not None:
+        if not isinstance(trades, list):
+            raise ValueError(f"snapshot {i} trades_c is not a list")
+        trades = [_price_num(t, f"snapshot {i} trades_c")
+                  for t in trades]
+    return fair, unc, mkt_bid, mkt_ask, trades
+
+
+def run_synthetic(args, out_path=None):
+    """Replay a JSON list of {bid_c, ask_c, fair_c?, trades_c?} snapshots
+    as polls. Same engine, no network — the selftest path and the replay
+    path. A snapshot's fair_c wins; otherwise the fair comes from
+    --fair-file / --fair-cents via _read_fair (validated — a missing
+    fair errors per snapshot, it is never silently invented as None).
+    Rows go to out_path (default results/maker_quotes_synthetic.jsonl),
+    never the live paper file. `trades_c` on a snapshot is a list of YES
+    prices (cents) printed since the previous snapshot. Bad input exits
+    cleanly with code 2 (round-7 M4): a missing file, invalid JSON, a
+    non-list root, or an invalid snapshot value prints one line to
+    stderr instead of an unhandled traceback.
+    """
+    try:
+        snaps = json.loads(Path(args.synthetic).read_text())
+    except OSError as e:
+        print(f"synthetic file unreadable: {e}", file=sys.stderr)
+        return 2
+    except json.JSONDecodeError as e:
+        print(f"synthetic file is not valid JSON: {e}", file=sys.stderr)
+        return 2
+    if not isinstance(snaps, list):
+        print("synthetic file must be a JSON list of snapshots, got "
+              f"{type(snaps).__name__}", file=sys.stderr)
+        return 2
+    # Pre-validate ALL snapshots before writing any row (round-8 M2):
+    # a bad snapshot at i > 0 must not leave partial rows behind.
+    try:
+        validated = [_validate_snapshot(s, i, args)
+                     for i, s in enumerate(snaps)]
+    except ValueError as e:
+        print(f"synthetic file: {e}", file=sys.stderr)
+        return 2
+    q = PaperQuoter.from_args(args)
+    if out_path is None:
+        out_path = OUT_SYNTHETIC
+    paper_pnl = None
+    n_rows = 0
+    for i, (fair, unc, mkt_bid, mkt_ask, trades) in \
+            enumerate(validated):
+        # Synthetic clock: poll i is i * poll_sec seconds in (the
+        # quoter owns the age/window clocks — no caller timer state).
+        # The last snapshot is the final poll (round-6 M3): like
+        # run_live, no fresh quotes are placed on it and working
+        # quotes are cancelled with session_end in its own row. A
+        # 1-snapshot replay has no final poll (its only poll is also
+        # its first — the same polls > 0 guard run_live uses), so a
+        # post-loop backstop below cancels any working quotes with
+        # session_end (round-9 M5 — otherwise the single row leaves
+        # quotes open, unlike >= 2-snapshot replays and run_live).
+        # The backstop stays a manual cancel+emit, not a q.step()
+        # call (round-10 P4): step() would re-run fills against the
+        # last snapshot's book, double-counting a fill.
+        final_poll = len(snaps) > 1 and i == len(snaps) - 1
+        events, halt, _placed = q.step(
+            fair, unc, mkt_bid, mkt_ask, args.side,
+            i * args.poll_sec, args.max_paper_loss_c,
+            trades_c=trades, final_poll=final_poll)
+        # No "halted" event appended (round-11 M3): run_live does not
+        # emit one, so the synthetic and live event schemas match.
+        paper_pnl = (q.paper_pnl_c(q.last_mark)
+                     if q.last_mark is not None else None)
+        row = _row_base(args, fair, mkt_bid, mkt_ask, q, events,
+                        paper_pnl, unc=unc, synthetic=True, poll=i)
+        _emit_row(out_path, row)
+        n_rows += 1
+        if halt:
+            break
+    if q.our_bid is not None or q.our_ask is not None:
+        # Backstop (round-9 M5): only a 1-snapshot replay can reach
+        # here with working quotes (multi-snapshot replays end on a
+        # final poll that already session_ends them). One row, same
+        # shape as the polls, so the file never ends with open quotes.
+        q._clear_quotes()
+        paper_pnl = (q.paper_pnl_c(q.last_mark)
+                     if q.last_mark is not None else None)
+        row = _row_base(args, fair, mkt_bid, mkt_ask, q,
+                        ["cancel:session_end"], paper_pnl, unc=unc,
+                        synthetic=True, poll=n_rows)
+        _emit_row(out_path, row)
+        n_rows += 1
+    print(f"synthetic replay done: {n_rows} polls, position "
+          f"{q.position}, paper P&L "
+          f"{(f'{paper_pnl:.2f}c' if paper_pnl is not None else 'n/a')}, "
+          f"{len(q.fills)} fills -> {out_path}")
+    return 0
+
+
+def selftest():
+    """No-network unit checks of the spread / inventory / cancel / fill
+    logic, on a deterministic synthetic book."""
+    ok = True
+
+    def check(name, cond):
+        nonlocal ok
+        print(f"  {'ok' if cond else 'FAIL'} {name}")
+        ok = ok and bool(cond)
+
+    q = PaperQuoter()
+    # 1. Spread: half = max(2, 0.15*19) = 2.85 at fair 50, flat.
+    # Integer cents: bid floored (47.15 -> 47), ask ceiled (52.85 -> 53).
+    bid, ask = q.quotes(50.0, 19.0)
+    check("half-spread max(2, 0.15*19)=2.85, integer cents",
+          bid == 47 and ask == 53)
+    # 2. Floor binds when uncertainty is small: half = 2.
+    bid, ask = q.quotes(50.0, 5.0)
+    check("min half-spread floor 2c binds", bid == 48.0 and ask == 52.0)
+    # 3. Skew: long 3 (inside the soft cap) shifts both quotes down
+    # 1.5c (0.5 * 3).
+    q.position = 3
+    bid, ask = q.quotes(50.0, 5.0)
+    check("long 3 skews both quotes down 1.5c (integer cents)",
+          bid == 46 and ask == 51)
+    # 4. Above soft cap (4 > 3) long quotes the reducing (sell) side only.
+    q.position = 4
+    bid, ask = q.quotes(50.0, 5.0)
+    check("above soft cap, long quotes ask only",
+          bid is None and ask == 50.0)
+    # 5. Short -4 quotes the reducing (buy) side only: skew -2c, so the
+    # bid sits at 50 - 2 - (-2) = 50.
+    q.position = -4
+    bid, ask = q.quotes(50.0, 5.0)
+    check("above soft cap, short quotes bid only",
+          bid == 50.0 and ask is None)
+    # 6. At hard cap (5) no quotes either side.
+    q.position = 5
+    check("at hard cap no quotes",
+          q.quotes(50.0, 5.0) == (None, None))
+    q.position = 0
+    # 7. Cancel on a fair move >= 2c since placement.
+    check("fair move >= 2c cancels",
+          q.cancel_reason(50.0, 52.0, 2.0, 2.0, 0.0) == "fair_move")
+    check("fair move < 2c does not cancel",
+          q.cancel_reason(50.0, 51.5, 2.0, 2.0, 0.0) is None)
+    # 8. Re-peg timer at 15 min of quote age.
+    check("15-min timer cancels",
+          q.cancel_reason(50.0, 50.0, 2.0, 2.0, 15.0) == "repeg_timer")
+    # 9. Spread widen >= 2c cancels (round-5 M3): the half-spread
+    # moved 2.0 -> 4.5c while the fair held. Max lifetime is NOT a
+    # cancel_reason case anymore — it is a property of the review
+    # window, enforced in step() whether or not a quote is resting
+    # (round-5 B2; see checks 20, 44, 44b and 50).
+    check("spread widen >= 2c cancels (spread_widen)",
+          q.cancel_reason(50.0, 50.0, 2.0, 4.5, 0.0) == "spread_widen")
+    check("spread widen < 2c does not cancel",
+          q.cancel_reason(50.0, 50.0, 2.0, 3.5, 0.0) is None)
+    # 10. Fill: market ask strictly through our bid fills the buy.
+    q2 = PaperQuoter(quote_size=2)
+    q2.our_bid, q2.our_ask = 30.0, 36.0
+    q2.our_bid_size = q2.our_ask_size = 2
+    fills = q2.check_fills(29.0, 29.5)
+    check("ask through bid fills the buy",
+          len(fills) == 1 and fills[0]["side"] == "buy"
+          and q2.position == 2 and q2.cash_c == -60.0)
+    # 11. A locked opposite BBO FILLS (round-9 B2): an ask resting at
+    # our bid price means every bid at >= that price already matched,
+    # and our quote was resting (crossed at placement is rejected),
+    # so the lock can only have formed after our quote was there.
+    # The same-side touch (market bid == our bid) is joining the
+    # queue and is not a fill. A trade print AT our price stays
+    # strict: a print at P means some order at P filled, not
+    # necessarily ours.
+    q3 = PaperQuoter(quote_size=2)
+    q3.our_bid, q3.our_ask = 30.0, 36.0
+    q3.our_bid_size = q3.our_ask_size = 2
+    fills = q3.check_fills(29.0, 30.0)
+    check("locked ask (ask == bid) fills the buy",
+          len(fills) == 1 and fills[0]["side"] == "buy"
+          and q3.position == 2 and q3.cash_c == -60.0)
+    q3b = PaperQuoter(quote_size=2)
+    q3b.our_bid, q3b.our_ask = 30.0, 36.0
+    q3b.our_bid_size = q3b.our_ask_size = 2
+    check("same-side touch (bid == bid) does not fill",
+          q3b.check_fills(30.0, 37.0) == [] and q3b.position == 0)
+    check("trade print at our bid does not fill (queue-dependent)",
+          q3b.check_fills(29.0, 37.0, trades_c=[30.0]) == []
+          and q3b.position == 0)
+    check("trade print at our ask does not fill (queue-dependent)",
+          q3b.check_fills(29.0, 37.0, trades_c=[36.0]) == []
+          and q3b.position == 0)
+    # 12. No fill while the touch stays away.
+    check("no fill while touch stays away",
+          q3b.check_fills(29.0, 31.0) == [])
+    # 13. Sell fill: market bid strictly through our ask.
+    fills = q3b.check_fills(36.5, 37.0)
+    check("bid through ask fills the sell",
+          len(fills) == 1 and fills[0]["side"] == "sell"
+          and q3b.position == -2 and q3b.cash_c == 72.0)
+    # 14. P&L marks the position at the mid.
+    check("paper P&L marks at mid",
+          q3b.paper_pnl_c(35.0) == round(72.0 - 2 * 35.0, 2))
+    # 15. End-to-end replay through step(): fair jumps through the
+    # bid on poll 2, so the resting bid fills and the engine re-quotes.
+    q4 = PaperQuoter()
+    snaps = [{"bid_c": 48, "ask_c": 52, "fair_c": 50},
+             {"bid_c": 48, "ask_c": 52, "fair_c": 50},
+             {"bid_c": 40, "ask_c": 41, "fair_c": 42}]
+    filled_at = None
+    for i, s in enumerate(snaps):
+        ev, _halt, _placed = q4.step(
+            s["fair_c"], 5.0, s["bid_c"], s["ask_c"], "both",
+            i * 60.0, 1000.0)
+        if any(e.startswith("fill:") for e in ev):
+            filled_at = i
+    check("synthetic replay fills when the market crashes through",
+          filled_at == 2 and q4.position == 2)
+    # 16. Integer quotes at a fractional fair: floor bid, ceil ask.
+    q5 = PaperQuoter()
+    bid, ask = q5.quotes(16.5, 5.0)
+    check("fractional fair quotes floor bid / ceil ask (14/19)",
+          bid == 14 and ask == 19)
+    # 17. Out-of-bounds sides are suppressed, not placed impossibly.
+    bid, ask = q5.quotes(99.0, 5.0)
+    check("fair 99 suppresses the ask (>99)",
+          bid == 97 and ask is None)
+    bid, ask = q5.quotes(1.0, 5.0)
+    check("fair 1 suppresses the bid (<1)",
+          bid is None and ask == 3)
+    # 18. One-sided book still fills the side that traded through.
+    q6 = PaperQuoter(quote_size=2)
+    q6.our_bid, q6.our_ask = 30, 36
+    q6.our_bid_size = q6.our_ask_size = 2
+    fills = q6.check_fills(37.0, None)
+    check("one-sided book (no ask) still fills the sell",
+          len(fills) == 1 and fills[0]["side"] == "sell"
+          and q6.position == -2)
+    q7 = PaperQuoter(quote_size=2)
+    q7.our_bid, q7.our_ask = 30, 36
+    q7.our_bid_size = q7.our_ask_size = 2
+    fills = q7.check_fills(None, 29.0)
+    check("one-sided book (no bid) still fills the buy",
+          len(fills) == 1 and fills[0]["side"] == "buy"
+          and q7.position == 2)
+    # 19. A quote that would cross the touch is rejected, not placed.
+    q8 = PaperQuoter()
+    ev, halt, placed = q8.step(50.0, 5.0, 60, 62, "both",
+                               0.0, 1000.0)
+    check("crossed ask is rejected (ask 52 <= bid 60)",
+          q8.our_ask is None and "no_quote:crossed_ask" in ev
+          and q8.our_bid == 48 and not halt)
+    # 20. max_lifetime halts the session without re-quoting.
+    q9 = PaperQuoter()
+    q9.step(50.0, 5.0, 48, 52, "both", 0.0, 1000.0)
+    check("quotes placed on poll 0",
+          q9.our_bid == 48 and q9.our_ask == 52)
+    ev, halt, placed = q9.step(50.0, 5.0, 48, 52, "both",
+                               7200.0, 1000.0)
+    check("max_lifetime halts without re-quoting",
+          halt and not placed and q9.our_bid is None
+          and q9.our_ask is None
+          and "cancel:max_lifetime" in ev)
+    # 21. An increasing fill is clamped to the hard cap; a reducing
+    # fill is full size — driven through step() (round-13 M2), so the
+    # placement-time clamping is actually tested, not bypassed by
+    # passing a pre-clamped size to _fill.
+    q10 = PaperQuoter(quote_size=2, soft_cap=3, hard_cap=3)
+    q10.position = 2
+    ev, halt, placed = q10.step(50.0, 5.0, 48, 52, "both",
+                                0.0, 1000.0)
+    check("increasing bid placed at size 1 (hard-cap room)",
+          q10.our_bid == 47 and q10.our_bid_size == 1)
+    ev, halt, placed = q10.step(50.0, 5.0, 46, 47, "both",
+                                60.0, 1000.0)
+    check("increasing fill clamped to the hard cap (2 -> 3, not 4)",
+          any(e.startswith("fill:buy@47x1") for e in ev)
+          and q10.position == 3)
+    q10b = PaperQuoter(quote_size=2, soft_cap=3, hard_cap=5)
+    q10b.position = 3
+    ev, halt, placed = q10b.step(50.0, 5.0, 48, 52, "both",
+                                 0.0, 1000.0)
+    check("reducing ask placed at full size 2",
+          q10b.our_ask == 51 and q10b.our_ask_size == 2)
+    ev, halt, placed = q10b.step(50.0, 5.0, 52, 54, "both",
+                                 60.0, 1000.0)
+    check("reducing fill is full size (3 -> 1)",
+          any(e.startswith("fill:sell@51x2") for e in ev)
+          and q10b.position == 1)
+    # 22. Preset parsing accepts --preset=NAME and --preset NAME.
+    check("preset=H-097 parses (equals form)",
+          _preset_defaults(["--preset=H-097"]).get("side") == "sell"
+          and _preset_defaults(["--preset=H-097"]).get("poll_sec") == 300
+          and _preset_defaults(["--preset=H-097"]).get("max_fair_age_sec")
+          == 900)
+    check("preset H-097 parses (space form)",
+          _preset_defaults(["--preset", "H-097"]).get("side") == "sell")
+    check("no preset gives no defaults",
+          _preset_defaults([]) == {})
+    # 23. Fair validation: missing, corrupt, out-of-range, stale.
+    import os
+    import tempfile
+    from pathlib import Path as _Path
+    with tempfile.TemporaryDirectory() as td:
+        _files = {
+            "corrupt": ("{not json", 3600.0),
+            "out-of-range": (json.dumps({"fair_c": 150}), 3600.0),
+            "stale": (json.dumps({"fair_c": 50}), 1.0),
+        }
+        _cases = [("missing fair",
+                   argparse.Namespace(fair_file=None, fair_cents=None,
+                                      fair_uncertainty_c=5.0,
+                                      max_fair_age_sec=3600.0))]
+        for _label, (_content, _max_age) in _files.items():
+            _p = _Path(td) / f"{_label}.json"
+            _p.write_text(_content)
+            if _label == "stale":
+                # Backdate (round-9 M2): asserting age > 0.0 on a
+                # just-written file flakes on 1s-resolution
+                # filesystems where age == 0.0.
+                os.utime(_p, (0, 0))
+            _cases.append((_label,
+                           argparse.Namespace(fair_file=str(_p),
+                                              fair_cents=None,
+                                              fair_uncertainty_c=5.0,
+                                              max_fair_age_sec=_max_age)))
+        for _label, _ns in _cases:
+            try:
+                _read_fair(_ns)
+                check(f"{_label} raises", False)
+            except ValueError:
+                check(f"{_label} raises", True)
+        # 23b. A fair file may carry uncertainty_c (round-4 M4): it
+        # overrides the CLI default. A boolean fair_c raises
+        # (round-4 M5 — bool subclasses int, {"fair_c": true} would
+        # silently become 1.0).
+        _p = _Path(td) / "with_unc.json"
+        _p.write_text(json.dumps({"fair_c": 50, "uncertainty_c": 30}))
+        check("fair file uncertainty_c overrides the CLI default",
+              _read_fair(argparse.Namespace(
+                  fair_file=str(_p), fair_cents=None,
+                  fair_uncertainty_c=5.0, max_fair_age_sec=3600.0))
+              == (50.0, 30.0))
+        _p = _Path(td) / "bool.json"
+        _p.write_text(json.dumps({"fair_c": True}))
+        try:
+            _read_fair(argparse.Namespace(
+                fair_file=str(_p), fair_cents=None,
+                fair_uncertainty_c=5.0, max_fair_age_sec=3600.0))
+            check("bool fair_c raises", False)
+        except ValueError:
+            check("bool fair_c raises", True)
+        # 23c. A non-dict fair file (`null` on an upstream outage)
+        # raises ValueError, not an unhandled TypeError that would
+        # crash a multi-hour run (round-6 B4).
+        _p = _Path(td) / "null.json"
+        _p.write_text("null")
+        try:
+            _read_fair(argparse.Namespace(
+                fair_file=str(_p), fair_cents=None,
+                fair_uncertainty_c=5.0, max_fair_age_sec=3600.0))
+            check("null fair file raises ValueError (not TypeError)",
+                  False)
+        except ValueError:
+            check("null fair file raises ValueError (not TypeError)",
+                  True)
+        except TypeError:
+            check("null fair file raises ValueError (not TypeError)",
+                  False)
+    # 24. Maker fee is deducted per fill (Kalshi-style ceil).
+    q11 = PaperQuoter(quote_size=2, maker_fee_coeff=0.07)
+    f = q11._fill("buy", 50, 2)
+    check("maker fee deducted (ceil 3.5c -> 4c)",
+          f is not None and f["fee_c"] == 4 and q11.cash_c == -104.0)
+    # 25. One-sided book still trips the paper-loss kill switch.
+    # The market was at 98 (two-sided), then the ask vanished
+    # leaving a lone 99 bid — adverse price discovery against the
+    # 98 reference, so the 50c short is marked at 99c and trips.
+    # (A lone side with NO reference carries no mark at all —
+    # round-8 B1 — so the reference is established first.)
+    q12 = PaperQuoter()
+    q12.position = -2
+    q12.cash_c = 33.0
+    q12.observe_mark(97, 99)  # last_mid = 98
+    ev, halt, placed = q12.step(50.0, 5.0, 99, None, "both",
+                                0.0, 100.0)
+    check("one-sided deep-ITM book trips the loss cap",
+          halt and "cancel_all:paper_loss_cap" in ev)
+    # 26. A failed fair read skips quoting but still checks fills.
+    q13 = PaperQuoter()
+    q13.our_bid, q13.our_ask = 30, 36
+    q13.our_bid_size = q13.our_ask_size = 2
+    ev, halt, placed = q13.step(None, 5.0, 29.0, 29.5, "both",
+                                0.0, 1000.0)
+    check("fair=None still fills the buy, places nothing",
+          any(e.startswith("fill:buy") for e in ev)
+          and q13.position == 2 and not placed and not halt)
+    # 27. A failed fair read with working quotes and no fill cancels
+    # them (a dead fair feed must not leave quotes exposed).
+    q14 = PaperQuoter()
+    q14.our_bid, q14.our_ask = 30, 36
+    q14.our_bid_size = q14.our_ask_size = 2
+    ev, halt, placed = q14.step(None, 5.0, 29.0, 37.0, "both",
+                                0.0, 1000.0)
+    check("fair=None cancels working quotes (fair_unavailable)",
+          "cancel:fair_unavailable" in ev
+          and q14.our_bid is None and q14.our_ask is None
+          and not halt and not placed)
+    # 28. A trade print strictly through the ask fills it even when
+    # the BBO shows no cross (sweep between polls, book moved on).
+    q15 = PaperQuoter(quote_size=2)
+    q15.our_bid, q15.our_ask = 48, 77
+    q15.our_bid_size = q15.our_ask_size = 2
+    q15.placed_fair_bid = q15.placed_fair_ask = 75.0
+    q15.placed_half_bid = q15.placed_half_ask = 2.0
+    ev, halt, placed = q15.step(75.0, 5.0, 76, 84, "both",
+                                0.0, 1000.0, trades_c=[80.0])
+    check("trade print through ask fills the sell (BBO shows nothing)",
+          any(e.startswith("fill:sell@77") for e in ev)
+          and q15.position == -2)
+    # 29. A trade print exactly at the quote price does NOT fill.
+    q16 = PaperQuoter(quote_size=2)
+    q16.our_bid, q16.our_ask = 48, 77
+    q16.our_bid_size = q16.our_ask_size = 2
+    q16.placed_fair_bid = q16.placed_fair_ask = 75.0
+    q16.placed_half_bid = q16.placed_half_ask = 2.0
+    ev, halt, placed = q16.step(75.0, 5.0, 76, 84, "both",
+                                0.0, 1000.0, trades_c=[77.0])
+    check("trade print at the touch does not fill",
+          not any(e.startswith("fill:") for e in ev)
+          and q16.position == 0)
+    # 30. Decimal fee: an exact 7.0c fee stays 7c (float ceils to 8c).
+    q17 = PaperQuoter(quote_size=4, maker_fee_coeff=0.07)
+    f = q17._fill("buy", 50, 4)
+    check("maker fee exact 7c is not ceiled to 8c by float dust",
+          f is not None and f["fee_c"] == 7)
+    q18 = PaperQuoter(quote_size=16, hard_cap=20, maker_fee_coeff=0.0175)
+    f = q18._fill("buy", 50, 16)
+    check("maker fee 0.0175 coeff, n=16, exact 7c",
+          f is not None and f["fee_c"] == 7)
+    # 31. Decimal quotes: 6.6 - 2.6 floors to 4, not 3.
+    q19 = PaperQuoter(min_half_c=2.6, k=0.0)
+    bid, ask = q19.quotes(6.6, 0.0)
+    check("Decimal quote math: 6.6 - 2.6 floors to 4",
+          bid == 4 and ask == 10)
+    # 32. A lone stub side far from the last two-sided mid does not
+    # trip the loss cap; a lone side near it still does.
+    q20 = PaperQuoter()
+    q20.position = -2
+    q20.cash_c = 40.0
+    q20.step(50.0, 5.0, 19, 21, "both", 0.0, 1000.0)  # last_mid = 20
+    ev, halt, placed = q20.step(50.0, 5.0, None, 99, "both",
+                                0.0, 1000.0)
+    check("stub 99 ask above last mid 20 does not trip the cap",
+          not halt and "cancel_all:paper_loss_cap" not in ev)
+    q21 = PaperQuoter()
+    q21.position = -2
+    q21.cash_c = 150.0
+    q21.step(50.0, 5.0, 79, 81, "both", 0.0, 1000.0)  # last_mid = 80
+    ev, halt, placed = q21.step(50.0, 5.0, 99, None, "both",
+                                0.0, 40.0)
+    check("lone 99 bid above last mid 80 still trips the cap",
+          halt and "cancel_all:paper_loss_cap" in ev)
+    # 33. A failed orderbook fetch skips placement (no blind quote).
+    q22 = PaperQuoter()
+    ev, halt, placed = q22.step(50.0, 5.0, None, None, "both",
+                                0.0, 1000.0, book_ok=False)
+    check("book_ok=False skips placement",
+          q22.our_bid is None and q22.our_ask is None
+          and "no_quote:book_unavailable" in ev and not placed)
+    # 34. no_quote events name the cause: inventory cap, out of range,
+    # side filtered.
+    q23 = PaperQuoter()
+    q23.position = 5
+    ev, halt, placed = q23.step(50.0, 5.0, 48, 52, "both",
+                                0.0, 1000.0)
+    check("hard cap logs no_quote:inventory_cap",
+          "no_quote:inventory_cap" in ev)
+    q24 = PaperQuoter()
+    ev, halt, placed = q24.step(50.0, 1000.0, 48, 52, "both",
+                                0.0, 1000.0)
+    check("both sides out of range logs no_quote:out_of_range",
+          "no_quote:out_of_range" in ev)
+    q25 = PaperQuoter()
+    q25.position = -4
+    ev, halt, placed = q25.step(50.0, 5.0, 48, 52, "sell",
+                                0.0, 1000.0)
+    check("sell-only while short logs no_quote:side_filtered",
+          "no_quote:side_filtered" in ev)
+    # 36. A re-peg does NOT reset the review-window clock: the quote
+    # re-pegs at 15 min of age, then max_lifetime fires at 120 min of
+    # window age even though the fresh quote is 0 min old.
+    q26 = PaperQuoter()
+    q26.step(50.0, 5.0, 48, 52, "both", 0.0, 1000.0)
+    ev, halt, placed = q26.step(50.0, 5.0, 48, 52, "both",
+                                900.0, 1000.0)
+    check("re-peg fires at 15 min of quote age",
+          "cancel:repeg_timer" in ev and placed and not halt)
+    ev, halt, placed = q26.step(50.0, 5.0, 48, 52, "both",
+                                7200.0, 1000.0)
+    check("max_lifetime fires at 120 min of window age "
+          "(re-peg did not reset it)",
+          halt and "cancel:max_lifetime" in ev and not placed)
+    # 37. An opening sell from 0 is clamped to the hard cap (it is not
+    # a reducing fill); hard_cap 0 fills nothing.
+    q27 = PaperQuoter(quote_size=2, soft_cap=1, hard_cap=1)
+    ev, halt, placed = q27.step(50.0, 5.0, 48, 52, "sell",
+                                0.0, 1000.0)
+    check("opening sell placed at size 1 (hard-cap room)",
+          q27.our_ask == 52 and q27.our_ask_size == 1)
+    ev, halt, placed = q27.step(50.0, 5.0, 53, 54, "sell",
+                                60.0, 1000.0)
+    check("opening sell clamped to hard cap 1 (0 -> -1, not -2)",
+          any(e.startswith("fill:sell@52x1") for e in ev)
+          and q27.position == -1)
+    q28 = PaperQuoter(quote_size=2, soft_cap=0, hard_cap=0)
+    # Direct _fill guard test (not a clamping test): size 0 fills
+    # nothing. Kept direct because step() never passes size 0.
+    check("hard_cap 0 fills nothing",
+          q28._fill("sell", 50, 0) is None and q28.position == 0)
+    q29 = PaperQuoter(quote_size=6, soft_cap=4, hard_cap=5)
+    q29.position = 4
+    ev, halt, placed = q29.step(50.0, 5.0, 48, 52, "both",
+                                0.0, 1000.0)
+    check("increasing buy placed at size 1 (hard-cap room)",
+          q29.our_bid == 46 and q29.our_bid_size == 1)
+    ev, halt, placed = q29.step(50.0, 5.0, 44, 46, "both",
+                                60.0, 1000.0)
+    check("increasing buy clamped at the cap (4 -> 5, not 10)",
+          any(e.startswith("fill:buy@46x1") for e in ev)
+          and q29.position == 5)
+    # 38. Quotes outside [1, 99] on either side are suppressed: a
+    # short near fair 100 gets no 100c bid; a long near fair 0 gets no
+    # 0c ask.
+    q30 = PaperQuoter()
+    q30.position = -4
+    check("fair 100 short: bid 100 suppressed",
+          q30.quotes(100.0, 5.0) == (None, None))
+    q31 = PaperQuoter()
+    q31.position = 4
+    check("fair 0 long: ask 0 suppressed",
+          q31.quotes(0.0, 5.0) == (None, None))
+    # 39. A two-sided whipsaw fills both legs (net flat) — via trade
+    # prints alone, and via BBO on one side + a print on the other.
+    # (One BBO print can only ever cross one side of an uncrossed
+    # book, so the BBO-only case is a single fill by construction.)
+    q32 = PaperQuoter(quote_size=2)
+    q32.our_bid, q32.our_ask = 30, 36
+    q32.our_bid_size = q32.our_ask_size = 2
+    fills = q32.check_fills(28.0, 29.0, trades_c=[40.0])
+    check("BBO buy + trade sell fills both legs (net flat, +12c)",
+          len(fills) == 2 and q32.position == 0
+          and q32.cash_c == 12.0)
+    q33 = PaperQuoter(quote_size=2)
+    q33.our_bid, q33.our_ask = 30, 36
+    q33.our_bid_size = q33.our_ask_size = 2
+    fills = q33.check_fills(31.0, 35.0, trades_c=[25.0, 40.0])
+    check("trade whipsaw fills both legs (net flat, +12c)",
+          len(fills) == 2 and q33.position == 0
+          and q33.cash_c == 12.0)
+    # 40. API dollar strings parse with Decimal: an exact 28c BBO bid
+    # is 28.0 (not 28.000000000000004), so at-the-touch quotes do not
+    # fill and crossed quotes are still rejected.
+    class _StubBook:
+        def get_orderbook(self, ticker, depth=10):
+            return {"orderbook_fp": {"yes_dollars": [["0.28", 10]],
+                                     "no_dollars": [["0.56", 10]]}}
+    _yb, _ya = orderbook_bbo(_StubBook(), "X")
+    check("Decimal BBO parse: 0.28 -> 28.0, 0.56 NO -> 44.0 ask",
+          _yb == 28.0 and _ya == 44.0)
+    q34 = PaperQuoter(quote_size=2)
+    q34.our_bid, q34.our_ask = 44, 50
+    q34.our_bid_size = q34.our_ask_size = 2
+    fills = q34.check_fills(28.0, 44.0)
+    check("exact locked ask (44.0 == bid 44) fills the buy",
+          len(fills) == 1 and fills[0]["side"] == "buy"
+          and q34.position == 2)
+    q34b = PaperQuoter(quote_size=2)
+    q34b.our_bid, q34b.our_ask = 44, 50
+    q34b.our_bid_size = q34b.our_ask_size = 2
+    check("ask strictly above the bid does not fill",
+          q34b.check_fills(28.0, 45.0) == []
+          and q34b.position == 0)
+
+    class _StubTrades:
+        def _request(self, method, path, params=None, body=None):
+            return {"trades": [
+                {"yes_price_dollars": "0.29",
+                 "created_time": "2026-11-21T10:00:00Z"},
+                {"no_price_dollars": "0.71",
+                 "created_time": "2026-11-21T10:01:00Z"}]}
+    _px, _latest, _ok, _ts = recent_trade_prices(
+        _StubTrades(), "X",
+        datetime(2026, 11, 21, 9, 0, tzinfo=timezone.utc))
+    check("Decimal trade parse: 0.29 YES / 0.71 NO -> [29.0, 29.0]",
+          _px == [29.0, 29.0]
+          and _latest == datetime(2026, 11, 21, 10, 1,
+                                  tzinfo=timezone.utc)
+          and _ok is True)
+    # 41. Round-4 B2(a): no two-sided book yet, a lone 99c stub ask,
+    # and a trade print at 30c — the mark is the print (30c), not the
+    # stub (99c), so the fresh short is not marked at a fabricated
+    # -72c/contract loss.
+    q35 = PaperQuoter()
+    q35.position = -2
+    q35.cash_c = 54.0
+    ev, halt, placed = q35.step(50.0, 5.0, None, 99, "both",
+                                0.0, 100.0, trades_c=[30.0])
+    check("no-history stub ask + trade print marks at the print (30c)",
+          q35.last_mark == 30.0 and not halt
+          and "cancel_all:paper_loss_cap" not in ev)
+    # 41b. Round-5 B3a: the reference price updates on a trade mark,
+    # so the NEXT quiet poll on the same stub book does not snap back
+    # to 99c and false-trip the loss cap.
+    ev, halt, placed = q35.step(50.0, 5.0, None, 99, "both",
+                                60.0, 100.0, trades_c=[])
+    check("quiet poll after a trade mark does not snap back to the stub",
+          q35.last_mark == 30.0 and not halt
+          and "cancel_all:paper_loss_cap" not in ev)
+    # 42. Round-4 B2(b): a sweep lifts our ask and leaves a stub book
+    # behind — the mark is the latest print (95c), not the stub (99c)
+    # and not the pre-sweep mid (75c). (The pre-existing short skews
+    # the ask to 78, not 77: skew = 0.5 * -2 = -1c.)
+    q36 = PaperQuoter()
+    q36.position = -2
+    q36.cash_c = 154.0
+    q36.step(75.0, 5.0, 74, 76, "both", 0.0, 1000.0)  # last_mid = 75
+    ev, halt, placed = q36.step(75.0, 5.0, None, 99, "both",
+                                60.0, 1000.0, trades_c=[80.0, 95.0])
+    check("swept book marks at the latest print (95c)",
+          any(e.startswith("fill:sell@78") for e in ev)
+          and q36.last_mark == 95.0 and q36.position == -4
+          and q36.paper_pnl_c(95.0) == -70.0 and not halt)
+    # 42b. Round-5 B3a: after the sweep the reference is the 95c
+    # print, so a later real lone ask at 85c is adverse (85 <= 95)
+    # and marks — against the stale 75 mid it would be rejected as
+    # dust.
+    ev, halt, placed = q36.step(75.0, 5.0, None, 85, "both",
+                                120.0, 1000.0, trades_c=[])
+    check("lone 85 ask marks against the updated 95 reference",
+          q36.last_mark == 85.0 and not halt)
+    # 43. Round-4 B3: order sizes are fixed at placement. At pos 3
+    # (soft 3, hard 5, size 3) the bid is placed for 2 (5-3) and the
+    # ask for 3 (5+3); a sell-then-buy whipsaw fills 3 then 2 (pos 2),
+    # not 3 then 3 (pos 3).
+    q37 = PaperQuoter(quote_size=3, soft_cap=3, hard_cap=5)
+    q37.position = 3
+    ev, halt, placed = q37.step(50.0, 5.0, 48, 52, "both",
+                                0.0, 1000.0)
+    check("placement fixes sizes (bid 2, ask 3 at pos 3 / hard 5)",
+          q37.our_bid_size == 2 and q37.our_ask_size == 3)
+    ev, halt, placed = q37.step(50.0, 5.0, 48, 52, "both",
+                                60.0, 1000.0, trades_c=[60.0, 20.0])
+    check("whipsaw fills placement sizes (sell 3, buy 2 -> pos 2)",
+          [f["count"] for f in q37.fills] == [3, 2]
+          and q37.position == 2)
+    # 44. Round-4 B4: the review window survives a transient poll with
+    # no working quote. A fair=None gap at 100 min of window age does
+    # not restart the window: after the fair recovers and re-places,
+    # max_lifetime still fires at 120 min of the ORIGINAL window.
+    q38 = PaperQuoter()
+    q38.step(50.0, 5.0, 48, 52, "both", 0.0, 1000.0)
+    ev, halt, placed = q38.step(None, 5.0, 48, 52, "both",
+                                6000.0, 1000.0)
+    check("fair=None gap cancels quotes but keeps the window",
+          "cancel:fair_unavailable" in ev and not halt
+          and q38.window_ts == 0.0)
+    ev, halt, placed = q38.step(50.0, 5.0, 48, 52, "both",
+                                6600.0, 1000.0)
+    check("re-placement after the gap keeps the original window",
+          placed and q38.window_ts == 0.0)
+    ev, halt, placed = q38.step(50.0, 5.0, 48, 52, "both",
+                                7200.0, 1000.0)
+    check("max_lifetime fires at 120 min of the original window",
+          halt and "cancel:max_lifetime" in ev and not placed)
+    # 44b. The lifetime is checked even when the fair is None (it
+    # does not depend on the fair): a quote whose window expired
+    # while the feed was dead dies on max_lifetime.
+    q39 = PaperQuoter()
+    q39.step(50.0, 5.0, 48, 52, "both", 0.0, 1000.0)
+    ev, halt, placed = q39.step(None, 5.0, 48, 52, "both",
+                                7200.0, 1000.0)
+    check("fair=None at 120 min of window age dies on max_lifetime",
+          halt and "cancel:max_lifetime" in ev
+          and "cancel:fair_unavailable" not in ev)
+    # 45. Round-4 B5: Go RFC3339Nano fractions (.12, .12345,
+    # .123456789) parse via stdlib fromisoformat (3.11+), and trade
+    # pagination follows the cursor. A naive created_time (no
+    # timezone suffix) is skipped, not assumed UTC (round-8 M1).
+    class _StubNaiveTrades:
+        def _request(self, method, path, params=None, body=None):
+            return {"trades": [
+                {"yes_price_dollars": "0.29", "count_fp": "1",
+                 "created_time": "2026-11-21T10:00:00"},
+                {"yes_price_dollars": "0.30", "count_fp": "1",
+                 "created_time": "2026-11-21T10:01:00Z"}]}
+    _px, _latest, _ok, _ts = recent_trade_prices(
+        _StubNaiveTrades(), "X",
+        datetime(2026, 11, 21, 9, 0, tzinfo=timezone.utc))
+    check("naive created_time skipped, aware print kept",
+          _px == [30.0] and _ok is True)
+
+    class _StubPagedTrades:
+        def __init__(self):
+            self.calls = 0
+
+        def _request(self, method, path, params=None, body=None):
+            self.calls += 1
+            if params and params.get("cursor") == "c1":
+                return {"trades": [
+                    {"yes_price_dollars": "0.20",
+                     "created_time": "2026-11-21T09:59:00Z"}]}
+            return {"trades": [
+                {"yes_price_dollars": "0.22",
+                 "created_time": "2026-11-21T10:02:00Z"},
+                {"yes_price_dollars": "0.21",
+                 "created_time": "2026-11-21T10:01:00Z"}],
+                    "cursor": "c1"}
+    _stub = _StubPagedTrades()
+    _px, _latest, _ok, _ts = recent_trade_prices(
+        _stub, "X", datetime(2026, 11, 21, 9, 30, tzinfo=timezone.utc))
+    check("paged trades follow cursor, oldest-first, all 3 prints",
+          _px == [20.0, 21.0, 22.0] and _stub.calls == 2
+          and _latest == datetime(2026, 11, 21, 10, 2,
+                                  tzinfo=timezone.utc)
+          and _ok is True)
+    _stub2 = _StubPagedTrades()
+    _px, _latest, _ok, _ts = recent_trade_prices(
+        _stub2, "X", datetime(2026, 11, 21, 10, 0, tzinfo=timezone.utc))
+    check("pagination stops once a page's oldest print is <= since",
+          _px == [21.0, 22.0] and _stub2.calls == 2 and _ok is True)
+
+    class _StubFailingTrades:
+        def _request(self, method, path, params=None, body=None):
+            raise RuntimeError("boom")
+    _px, _latest, _ok, _ts = recent_trade_prices(
+        _StubFailingTrades(), "X",
+        datetime(2026, 11, 21, 9, 0, tzinfo=timezone.utc))
+    check("failed trades fetch returns ([], None, False)",
+          _px == [] and _latest is None and _ok is False)
+    # 46. Round-4 B6: "orderbook_fp": null returns (None, None).
+    class _StubNullBook:
+        def get_orderbook(self, ticker, depth=10):
+            return {"orderbook_fp": None}
+    check("orderbook_fp null returns (None, None), no AttributeError",
+          orderbook_bbo(_StubNullBook(), "X") == (None, None))
+    # 47. Round-4 M3: a side crossed at placement is placed on a
+    # later poll once the book uncrosses, without waiting for the
+    # resting side to fill or age out. (The uncrossing book must not
+    # trade through the resting bid: bid 50 / ask 55 leaves the 48
+    # bid alone while the 52 ask becomes placeable.)
+    q40 = PaperQuoter()
+    ev, halt, placed = q40.step(50.0, 5.0, 60, 62, "both",
+                                0.0, 1000.0)
+    check("crossed ask suppressed, bid rests",
+          q40.our_bid == 48 and q40.our_ask is None
+          and "no_quote:crossed_ask" in ev)
+    ev, halt, placed = q40.step(50.0, 5.0, 50, 55, "both",
+                                60.0, 1000.0)
+    check("ask placed once the book uncrosses (bid still resting)",
+          q40.our_bid == 48 and q40.our_ask == 52
+          and "no_quote:crossed_ask" not in ev)
+    # 48. Round-5 P5 / round-4 M6/M2: on the final poll no fresh
+    # quotes are placed, max_lifetime is not reported, and working
+    # quotes are cancelled with cancel:session_end in the final
+    # poll's own row (no duplicate post-loop row).
+    q41 = PaperQuoter(max_age_min=1000.0, max_lifetime_min=120.0)
+    q41.step(50.0, 5.0, 48, 52, "both", 0.0, 1000.0)
+    ev, halt, placed = q41.step(50.0, 5.0, 48, 52, "both",
+                                7200.0, 1000.0, final_poll=True)
+    check("final poll ends working quotes as session_end, not lifetime",
+          not halt and q41.our_bid is None and q41.our_ask is None
+          and "cancel:session_end" in ev
+          and "cancel:max_lifetime" not in ev)
+    q42 = PaperQuoter()
+    ev, halt, placed = q42.step(50.0, 5.0, 48, 52, "both",
+                                0.0, 1000.0, final_poll=True)
+    check("final poll places no fresh quotes",
+          not placed and q42.our_bid is None and q42.our_ask is None
+          and not halt)
+    # 49. Round-5 B2: max_lifetime fires even when NO quote is resting
+    # at expiry. Quotes cleared by a fair outage at minute 115 must
+    # not let the session place fresh quotes at minute 120.
+    q43 = PaperQuoter()
+    q43.step(50.0, 5.0, 48, 52, "both", 0.0, 1000.0)
+    ev, halt, placed = q43.step(None, 5.0, 48, 52, "both",
+                                6900.0, 1000.0)
+    check("fair=None at 115 min clears quotes, window survives",
+          "cancel:fair_unavailable" in ev and not halt
+          and q43.window_ts == 0.0)
+    ev, halt, placed = q43.step(50.0, 5.0, 48, 52, "both",
+                                7200.0, 1000.0)
+    check("no resting quote at 120 min still halts on max_lifetime",
+          halt and "cancel:max_lifetime" in ev and not placed
+          and q43.our_bid is None and q43.our_ask is None)
+    # 50. Round-5 B3b: an empty book with trade prints marks at the
+    # latest print (a sweep that cleared both sides).
+    q44 = PaperQuoter()
+    q44.position = -2
+    q44.cash_c = 154.0
+    ev, halt, placed = q44.step(75.0, 5.0, None, None, "both",
+                                0.0, 1000.0, trades_c=[95.0])
+    check("empty book + trade print marks at the print (95c)",
+          q44.last_mark == 95.0 and not halt
+          and q44.paper_pnl_c(95.0) == -36.0)
+    # 51. Round-5 B4: a late bid must not self-cross our resting ask.
+    # min_half 0.5, fair_move 2.0 (a 2c fair move cancels, wider than
+    # the 1c spread): poll 0 rests the ask at 51 while the bid is
+    # crossed; poll 1 (fair 51.5, sub-threshold) would place a bid at
+    # 51 — at the resting ask — which the market check (51 < ask 54)
+    # would pass.
+    q45 = PaperQuoter(min_half_c=0.5, fair_move_cancel_c=2.0)
+    ev, halt, placed = q45.step(50.0, 0.0, 48, 49, "both",
+                                0.0, 1000.0)
+    check("poll 0 rests ask 51, bid crossed",
+          q45.our_bid is None and q45.our_ask == 51
+          and "no_quote:crossed_bid" in ev)
+    ev, halt, placed = q45.step(51.5, 0.0, 50, 54, "both",
+                                60.0, 1000.0)
+    check("late bid at the resting ask is rejected (self_crossed_bid)",
+          q45.our_bid is None and q45.our_ask == 51
+          and "no_quote:self_crossed_bid" in ev and not halt)
+    # 52. Round-5 B4, mirror case: a late ask must not self-cross our
+    # resting bid. (Poll-1 ask is 50, not 49: a 49c ask would LOCK
+    # our 49c bid and fill it first under round-9 B2, so the
+    # self-cross would never be reached.)
+    q46 = PaperQuoter(min_half_c=0.5, fair_move_cancel_c=2.0)
+    ev, halt, placed = q46.step(50.0, 0.0, 51, 52, "both",
+                                0.0, 1000.0)
+    check("poll 0 rests bid 49, ask crossed",
+          q46.our_bid == 49 and q46.our_ask is None
+          and "no_quote:crossed_ask" in ev)
+    ev, halt, placed = q46.step(48.5, 0.0, 46, 50, "both",
+                                60.0, 1000.0)
+    check("late ask at the resting bid is rejected (self_crossed_ask)",
+          q46.our_bid == 49 and q46.our_ask is None
+          and "no_quote:self_crossed_ask" in ev and not halt)
+    # 53. Round-5 M3, step level: uncertainty widens 5 -> 30 (half
+    # 2.0 -> 4.5c) with the fair held — the narrow quote is cancelled
+    # (spread_widen) and re-placed wider.
+    q47 = PaperQuoter()
+    ev, halt, placed = q47.step(50.0, 5.0, 48, 52, "both",
+                                0.0, 1000.0)
+    check("placed at half 2.0 (48/52)",
+          q47.our_bid == 48 and q47.our_ask == 52)
+    ev, halt, placed = q47.step(50.0, 30.0, 48, 52, "both",
+                                60.0, 1000.0)
+    check("uncertainty widening cancels + re-places wider (45/55)",
+          "cancel:spread_widen" in ev and placed
+          and q47.our_bid == 45 and q47.our_ask == 55)
+    # 54. Round-6 B2: a one-sided stub on poll 0 must not poison
+    # last_mid. Poll 0 (flat, book (None, 99), no trades) places ask
+    # 29 at fair 27; poll 1 fills it via a 30c print while the book
+    # stays (None, 99). The mark must be the 30c print, not the 99c
+    # stub — the old code anchored last_mid=99 on poll 0 and marked
+    # the short at 99 (a -140c fabricated loss, tripping a 100c cap).
+    q48 = PaperQuoter()
+    ev, halt, placed = q48.step(27.0, 5.0, None, 99, "both",
+                                0.0, 100.0, trades_c=[])
+    check("poll 0 stub ask is ignored (no mark, no anchor)",
+          q48.last_mid is None and q48.last_mark is None
+          and q48.our_ask == 29 and not halt)
+    ev, halt, placed = q48.step(27.0, 5.0, None, 99, "both",
+                                60.0, 100.0, trades_c=[30.0])
+    check("poll 1 marks the fill at the 30c print, not the 99c stub",
+          any(e.startswith("fill:sell@29") for e in ev)
+          and q48.last_mark == 30.0 and q48.last_mid == 30.0
+          and q48.position == -2 and not halt
+          and "cancel_all:paper_loss_cap" not in ev)
+    # 55. Round-6 B3: a late side is judged against ITS OWN placement
+    # fair. Poll 0 rests bid 48 (fair 50); poll 1 fair 48.1 (no
+    # cancel, 1.9 < 2) places ask 51; poll 2 fair 51.9 must cancel —
+    # the ask moved 3.8c from ITS placement fair, even though the
+    # move from the bid's fair (50.0) is only 1.9c.
+    q49 = PaperQuoter()
+    ev, halt, placed = q49.step(50.0, 5.0, 53, 55, "both",
+                                0.0, 1000.0)
+    check("poll 0 rests bid 48, ask crossed",
+          q49.our_bid == 48 and q49.our_ask is None
+          and "no_quote:crossed_ask" in ev)
+    ev, halt, placed = q49.step(48.1, 5.0, 49, 55, "both",
+                                60.0, 1000.0)
+    check("poll 1 places ask 51 at fair 48.1",
+          q49.our_bid == 48 and q49.our_ask == 51
+          and q49.placed_fair_ask == 48.1)
+    ev, halt, placed = q49.step(51.9, 5.0, 50, 55, "both",
+                                120.0, 1000.0)
+    check("poll 2 cancels the stale ask + re-places at the new fair",
+          "cancel:fair_move" in ev and placed
+          and q49.our_bid == 49 and q49.our_ask == 54)
+    # 56. Round-6 M1 / round-8 B1: a (1, 99) scavenger book's mid
+    # (50c) is not a market — with a trade print, the print is the
+    # mark; without a reference at all, there is NO mark (the old
+    # "mid is the only price" fallback anchored a bogus 50c reference
+    # that later marked real fills at 50c).
+    q50 = PaperQuoter()
+    check("(1, 99) book + 12c print marks at the print, not 50c",
+          q50.observe_mark(1.0, 99.0, trades_c=[12.0]) == 12.0
+          and q50.last_mid == 12.0)
+    q51 = PaperQuoter()
+    check("(1, 99) book with no reference carries no mark",
+          q51.observe_mark(1.0, 99.0) is None
+          and q51.last_mid is None and q51.last_mark is None)
+    # 57. Round-7 B1 / round-8 B2: a fill on the poll the prior review
+    # window expires must NOT halt on max_lifetime. The fill clears
+    # the window and the replacement quote (placed the same poll)
+    # starts a fresh one; the session continues with open inventory
+    # instead of aborting. (The old code kept the pre-fill window_min
+    # and halted here.)
+    q52 = PaperQuoter(max_lifetime_min=120)
+    q52.step(50.0, 5.0, 48, 52, "both", 0.0, 1000.0)
+    ev, halt, placed = q52.step(50.0, 5.0, 46, 47, "both",
+                                7200.0, 1000.0)
+    check("fill at 120 min restarts the window, no lifetime halt",
+          any(e.startswith("fill:buy@48") for e in ev)
+          and "cancel:max_lifetime" not in ev and not halt
+          and q52.position == 2 and q52.window_ts == 7200.0)
+    # 58. Round-7 B2a: a quiet (1, 99) poll after a trade-marked one
+    # must not swing the mark to the 50c mid. The reference (12c)
+    # is clamped into the book and stays the mark.
+    q53 = PaperQuoter()
+    check("(1, 99) + 12c print marks 12c",
+          q53.observe_mark(1.0, 99.0, trades_c=[12.0]) == 12.0)
+    check("next quiet (1, 99) poll keeps the 12c mark (no 50c swing)",
+          q53.observe_mark(1.0, 99.0, trades_c=[]) == 12.0
+          and q53.last_mark == 12.0 and q53.last_mid == 12.0)
+    # 59. Round-7 B2b / round-8 B1: a 1c/99c stub after a one-sided
+    # fill must not mark the short at the stub. A two-sided book
+    # anchors the reference (26c); the next poll's lone 99c stub is
+    # ignored (no mark), so a 27c short is not marked at 99c and the
+    # loss cap does not trip. (A lone side with NO reference carries
+    # no mark at all — it only bounds the price.)
+    q54 = PaperQuoter()
+    check("two-sided book (24, 28) marks and anchors 26c",
+          q54.observe_mark(24, 28) == 26.0 and q54.last_mid == 26.0)
+    check("uncorroborated 99c stub is ignored (no mark)",
+          q54.observe_mark(None, 99) is None
+          and q54.last_mark == 26.0 and q54.last_mid == 26.0)
+    check("lone side with no reference carries no mark",
+          PaperQuoter().observe_mark(26, None) is None)
+    q55 = PaperQuoter()
+    q55.position = -2
+    q55.cash_c = 54.0
+    q55.last_mid = 26.0
+    q55.last_mark = 26.0
+    ev, halt, placed = q55.step(27.0, 5.0, None, 99, "both",
+                                60.0, 100.0)
+    check("stub poll does not false-trip the loss cap",
+          "cancel_all:paper_loss_cap" not in ev and not halt)
+    # 60. Round-7 M1: exact-threshold fair moves cancel (Decimal, not
+    # float), and a spread TIGHTENING is not a "spread_widen" cancel.
+    check("exact 2.0c fair move cancels (Decimal, no float dust)",
+          q.cancel_reason(31.3, 33.3, 2.0, 2.0, 0.0) == "fair_move")
+    check("spread tightening 4.5 -> 2.0c does not cancel",
+          q.cancel_reason(50.0, 50.0, 4.5, 2.0, 0.0) is None)
+    # 62. Round-8 B1a: a wide scavenger book on Poll 0 must not
+    # poison the reference. Fair 16.5, sell side, book (15, 99):
+    # ask 19 is placed, but the (15, 99) mid (57c) is NOT the mark.
+    # Poll 1 the book posts a 20c bid, the sell fills at 19c, and
+    # the short must NOT be marked at the poisoned 57c (or 50c) —
+    # there is still no reference, so no mark and no loss-cap trip.
+    q56 = PaperQuoter()
+    ev, halt, placed = q56.step(16.5, 5.0, 15, 99, "sell",
+                                0.0, 100.0)
+    check("poll 0 wide book places ask 19, anchors no reference",
+          q56.our_ask == 19 and q56.last_mid is None
+          and q56.last_mark is None and not halt)
+    ev, halt, placed = q56.step(16.5, 5.0, 20, 99, "sell",
+                                60.0, 100.0)
+    check("poll 1 fill is marked at the real 20c bid, not a phantom mid",
+          any(e.startswith("fill:sell@19") for e in ev)
+          and q56.position == -2 and q56.last_mark == 20.0
+          and q56.last_mid == 20.0
+          and "cancel_all:paper_loss_cap" not in ev and not halt)
+    # 63. Round-8 B1b: a lone 98c ask on Poll 0 only bounds the
+    # price (<= 98c), it is not a 98c market. Same scenario as #62
+    # with a lone ask instead of a wide book.
+    q57 = PaperQuoter()
+    ev, halt, placed = q57.step(16.5, 5.0, None, 98, "sell",
+                                0.0, 100.0)
+    check("poll 0 lone 98c ask places ask 19, anchors no reference",
+          q57.our_ask == 19 and q57.last_mid is None
+          and q57.last_mark is None and not halt)
+    ev, halt, placed = q57.step(16.5, 5.0, 20, 98, "sell",
+                                60.0, 100.0)
+    check("poll 1 fill is marked at the real 20c bid, not the 98c bound",
+          any(e.startswith("fill:sell@19") for e in ev)
+          and q57.position == -2 and q57.last_mark == 20.0
+          and "cancel_all:paper_loss_cap" not in ev and not halt)
+    # 64. Round-8 B2: a fill that pushes inventory to the hard cap
+    # (no replacement placeable) must NOT start a lifetime clock.
+    # The session keeps monitoring the open position past 120 min
+    # instead of halting on a max_lifetime that cancels nothing.
+    q58 = PaperQuoter(hard_cap=2, quote_size=2,
+                      max_lifetime_min=120)
+    q58.step(50.0, 5.0, 48, 52, "sell", 0.0, 1000.0)
+    ev, halt, placed = q58.step(50.0, 5.0, 54, 56, "sell",
+                                3600.0, 1000.0)
+    check("fill to hard cap clears the window (no clock started)",
+          any(e.startswith("fill:sell@52") for e in ev)
+          and q58.position == -2 and q58.window_ts is None
+          and not halt)
+    ev, halt, placed = q58.step(50.0, 5.0, 48, 52, "sell",
+                                10860.0, 1000.0)
+    check("121 min after a capped fill, no lifetime halt",
+          "cancel:max_lifetime" not in ev and not halt
+          and q58.position == -2)
+    # 65. Round-8 P1: the kill switch runs inside step() — fills
+    # first (round-4 B1), then cancel_all + halt.
+    q59 = PaperQuoter()
+    q59.step(75.0, 5.0, 73, 77, "sell", 0.0, 1000.0)
+    ev, halt, placed = q59.step(75.0, 5.0, 78, 80, "sell",
+                                60.0, 1000.0, kill_switch=True)
+    check("kill switch records the fill, then cancels all + halts",
+          any(e.startswith("fill:sell@77") for e in ev)
+          and "cancel_all:kill_switch" in ev and halt
+          and q59.position == -2 and q59.our_ask is None)
+    # 61. Round-7 M4: run_synthetic bad input exits 2 with one clean
+    # line, not an unhandled traceback. Rows go to a temp file, never
+    # the real results file.
+    def _synth_args(path):
+        return argparse.Namespace(
+            synthetic=str(path), ticker="SYNTHETIC", hypothesis=None,
+            preset=None, fair_file=None, fair_cents=50.0,
+            fair_uncertainty_c=5.0, min_half_spread_c=2.0, k=0.15,
+            skew_per_c=0.5, soft_cap=3, hard_cap=5, quote_size=2,
+            fair_move_cancel_c=2.0, max_age_min=15.0,
+            max_lifetime_min=120.0, maker_fee_coeff=0.0,
+            max_paper_loss_c=1000.0, side="both", poll_sec=60)
+    # Rows go to a temp file via the out_path param (round-9 P2),
+    # never the real results file and never via globals() mutation.
+    with tempfile.TemporaryDirectory() as td:
+        _synth_out = _Path(td) / "synth.jsonl"
+        def _run_synth(path):
+            return run_synthetic(_synth_args(path), out_path=_synth_out)
+        _p = _Path(td) / "missing.json"
+        check("missing synthetic file exits 2",
+              _run_synth(_p) == 2)
+        _p = _Path(td) / "bad.json"
+        _p.write_text("{not json")
+        check("invalid JSON synthetic file exits 2",
+              _run_synth(_p) == 2)
+        _p = _Path(td) / "dict.json"
+        _p.write_text(json.dumps({"snapshots": []}))
+        check("dict-root synthetic file exits 2",
+              _run_synth(_p) == 2)
+        _p = _Path(td) / "crossed.json"
+        _p.write_text(json.dumps([{"bid_c": 60, "ask_c": 50,
+                                   "fair_c": 50}]))
+        check("crossed-book snapshot exits 2",
+              _run_synth(_p) == 2)
+        _p = _Path(td) / "bool.json"
+        _p.write_text(json.dumps([{"bid_c": True, "ask_c": 52,
+                                   "fair_c": 50}]))
+        check("bool bid_c snapshot exits 2",
+              _run_synth(_p) == 2)
+        _p = _Path(td) / "badfair.json"
+        _p.write_text(json.dumps([{"bid_c": 48, "ask_c": 52,
+                                   "fair_c": "high"}]))
+        check("non-numeric fair_c snapshot exits 2",
+              _run_synth(_p) == 2)
+        _p = _Path(td) / "range.json"
+        _p.write_text(json.dumps([{"bid_c": 48, "ask_c": 52,
+                                   "fair_c": 50,
+                                   "trades_c": [150.0]}]))
+        check("out-of-range trade price exits 2",
+              _run_synth(_p) == 2)
+        _p = _Path(td) / "late_bad.json"
+        _p.write_text(json.dumps([
+            {"bid_c": 48, "ask_c": 52, "fair_c": 50},
+            {"bid_c": 48, "ask_c": 52, "fair_c": 50},
+            {"bid_c": 60, "ask_c": 50, "fair_c": 50}]))
+        check("late bad snapshot exits 2 with no partial rows",
+              _run_synth(_p) == 2
+              and not (_Path(td) / "synth.jsonl").exists())
+    # 66. Round-9 B1: after a fill with no prior reference, the fill
+    # price seeds the reference, so a later rip marks at the adverse
+    # book side and the loss cap fires. Fair 16.5, sell side, cap 100.
+    q60 = PaperQuoter()
+    q60.step(16.5, 5.0, 15, 99, "sell", 0.0, 100.0)  # ask 19, no ref
+    ev, halt, placed = q60.step(16.5, 5.0, 20, 99, "sell",
+                                60.0, 100.0)  # fill sell@19
+    check("fill with no reference seeds it (mark 20c, the real bid)",
+          q60.last_mid == 20.0 and q60.last_mark == 20.0
+          and q60.position == -2 and not halt)
+    ev, halt, placed = q60.step(16.5, 5.0, 48, 99, "sell",
+                                120.0, 100.0)  # rip to (48, 99)
+    check("rip to (48, 99) marks at the 48c bid, not the stub",
+          q60.last_mark == 48.0 and not halt)
+    ev, halt, placed = q60.step(16.5, 5.0, 99, None, "sell",
+                                180.0, 100.0)  # asks pull: (99, None)
+    check("rip to (99, None) marks at 99c and trips the loss cap",
+          halt and "cancel_all:paper_loss_cap" in ev)
+    # 67. Round-9 M1: NaN / inf prices are dropped, not parsed into
+    # a NaN mark. A corrupt "nan" trade print is skipped; a "nan"
+    # orderbook level is ignored.
+    class _StubNanTrades:
+        def _request(self, method, path, params=None, body=None):
+            return {"trades": [
+                {"yes_price_dollars": "nan", "count_fp": "1",
+                 "created_time": "2026-11-21T10:00:00Z"},
+                {"yes_price_dollars": "0.30", "count_fp": "1",
+                 "created_time": "2026-11-21T10:01:00Z"}]}
+    _px, _latest, _ok, _ts = recent_trade_prices(
+        _StubNanTrades(), "X",
+        datetime(2026, 11, 21, 9, 0, tzinfo=timezone.utc))
+    check("NaN trade print skipped, good print kept",
+          _px == [30.0] and _ok is True)
+
+    class _StubNanBook:
+        def get_orderbook(self, ticker, depth=10):
+            return {"orderbook_fp": {"yes_dollars": [["nan", 10],
+                                                     ["0.28", 10]],
+                                     "no_dollars": [["0.56", 10]]}}
+    _yb, _ya = orderbook_bbo(_StubNanBook(), "X")
+    check("NaN book level ignored (best bid 28.0, ask 44.0)",
+          _yb == 28.0 and _ya == 44.0)
+    # 68. Round-9 M5: a 1-snapshot replay ends with a session_end
+    # backstop row (2 rows), not an open quote. Uses the out_path
+    # param (round-9 P2), not the globals() mutation.
+    with tempfile.TemporaryDirectory() as td2:
+        _p = _Path(td2) / "one.json"
+        _p.write_text(json.dumps([{"bid_c": 48, "ask_c": 52,
+                                   "fair_c": 50}]))
+        _out1 = _Path(td2) / "one_out.jsonl"
+        _rc = run_synthetic(_synth_args(_p), out_path=_out1)
+        _rows = _out1.read_text().splitlines() if _out1.exists() else []
+        check("1-snapshot replay gains a session_end backstop row",
+              _rc == 0 and len(_rows) == 2
+              and json.loads(_rows[1])["events"]
+              == ["cancel:session_end"])
+        check("1-snapshot replay leaves no open quote",
+              len(_rows) == 2
+              and json.loads(_rows[1])["our_ask_c"] is None)
+    # 69. Round-10 B1: the loss cap is gated on last_mark, not this
+    # poll's mark. Position -5, cash 234, last_mark 67 (pnl -101,
+    # past a 100c cap); a one-sided (64, None) book gives no mark,
+    # but the cap must still fire on the logged P&L.
+    q61 = PaperQuoter()
+    q61.position = -5
+    q61.cash_c = 234.0
+    q61.last_mid = 67.0
+    q61.last_mark = 67.0
+    ev, halt, placed = q61.step(60.0, 5.0, 64, None, "sell",
+                                60.0, 100.0)
+    check("loss cap fires on a mark-None poll (last_mark past cap)",
+          halt and "cancel_all:paper_loss_cap" in ev)
+    # 70. Round-10 B2: a BBO fill with no trade prints refreshes a
+    # stale reference to the fill price. Poll 0 anchors last_mid=75;
+    # the fair collapses, the book widens to (15, 99), the ask
+    # re-pegs to 22; a 23c bid then fills the 22c ask. The short
+    # must be marked at 23c (the real bid), not the frozen 75c ref.
+    q62 = PaperQuoter()
+    q62.step(75.0, 5.0, 73, 77, "sell", 0.0, 1000.0)  # ask 77, ref 75
+    ev, halt, placed = q62.step(20.0, 5.0, 15, 99, "sell",
+                                60.0, 1000.0)
+    check("fair collapse re-pegs ask to 22",
+          q62.our_ask == 22 and "cancel:fair_move" in ev)
+    ev, halt, placed = q62.step(20.0, 5.0, 23, 99, "sell",
+                                120.0, 1000.0)
+    check("BBO fill refreshes the stale 75c reference to 23c",
+          any(e.startswith("fill:sell@22") for e in ev)
+          and q62.last_mark == 23.0 and q62.last_mid == 23.0
+          and "cancel_all:paper_loss_cap" not in ev and not halt)
+    # 71. Round-10 M1: --side sell with the ask out of [1, 99] logs
+    # out_of_range, not side_filtered (and symmetrically for buy).
+    q63 = PaperQuoter()
+    ev, halt, placed = q63.step(99.0, 5.0, 97, 99, "sell",
+                                0.0, 1000.0)
+    check("sell-only, ask out of range -> no_quote:out_of_range",
+          "no_quote:out_of_range" in ev
+          and "no_quote:side_filtered" not in ev)
+    q64 = PaperQuoter()
+    ev, halt, placed = q64.step(1.0, 5.0, 1, 3, "buy",
+                                0.0, 1000.0)
+    check("buy-only, bid out of range -> no_quote:out_of_range",
+          "no_quote:out_of_range" in ev
+          and "no_quote:side_filtered" not in ev)
+    # 72. Round-10 M2: no 50c spread cliff on stub books. With ref 48,
+    # (48, 99) and (49, 99) mark 1c apart (48/49), not 26c apart.
+    q65 = PaperQuoter()
+    q65.observe_mark(47, 49)  # last_mid = 48
+    check("stub book (48, 99) clamps ref (no 74c mid)",
+          q65.observe_mark(48, 99) == 48.0)
+    check("stub book (49, 99) clamps ref (no cliff to 74c)",
+          q65.observe_mark(49, 99) == 49.0)
+    check("tight stub book (1, 2) still takes the mid",
+          PaperQuoter().observe_mark(1, 2) == 1.5)
+    # 73. Round-10 M3: pagination hitting max_pages reports ok=False.
+    class _StubTruncTrades:
+        def __init__(self):
+            self.calls = 0
+
+        def _request(self, method, path, params=None, body=None):
+            self.calls += 1
+            return {"trades": [
+                {"yes_price_dollars": "0.50", "count_fp": "1",
+                 "created_time": "2026-11-21T10:00:00Z"}],
+                "cursor": "next"}
+    _stub = _StubTruncTrades()
+    _px, _latest, _ok, _ts = recent_trade_prices(
+        _stub, "X", datetime(2026, 11, 21, 9, 0, tzinfo=timezone.utc),
+        limit=1, max_pages=3)
+    check("max_pages truncation advances the anchor (ok=True)",
+          _ok is True and _stub.calls == 3
+          and _latest == datetime(2026, 11, 21, 10, 0,
+                                  tzinfo=timezone.utc))
+    # 74. Round-10 M4: a malformed qty level is skipped, not fatal.
+    class _StubBadQty:
+        def get_orderbook(self, ticker, depth=10):
+            return {"orderbook_fp": {"yes_dollars": [["0.28", "abc"],
+                                                     ["0.27", 10]],
+                                     "no_dollars": [["0.56", 10]]}}
+    _yb, _ya = orderbook_bbo(_StubBadQty(), "X")
+    check("malformed qty level skipped (best bid 27.0)",
+          _yb == 27.0 and _ya == 44.0)
+    # 80. Round-13 B1: re-fetched (already-consumed) prints must not
+    # overwrite a newer book mark. A (72, 76) book marks 74; a later
+    # poll with a widened (72, 99) book and only the stale 95c print
+    # (mark_trades_c=[]) keeps the 74c mark — while a FRESH 95c
+    # print (mark_trades_c=[95.0]) still marks at 95c.
+    q68 = PaperQuoter()
+    q68.observe_mark(72, 76)  # last_mark = 74
+    ev, halt, placed = q68.step(74.0, 5.0, 72, 99, "both",
+                                60.0, 1000.0, trades_c=[95.0],
+                                mark_trades_c=[])
+    check("stale re-fetched print does not overwrite the 74c mark",
+          q68.last_mark == 74.0)
+    ev, halt, placed = q68.step(74.0, 5.0, 72, 99, "both",
+                                120.0, 1000.0, trades_c=[95.0],
+                                mark_trades_c=[95.0])
+    check("fresh 95c print still marks at 95c",
+          q68.last_mark == 95.0)
+    # 75. Round-11 M1: a reducing fill cannot flip the sign. Position
+    # +2, soft_cap 1, hard_cap 5, quote-size 4: the reducing ask is
+    # clamped to 2 (the open position), so the fill lands flat, not -2.
+    q66 = PaperQuoter(soft_cap=1, hard_cap=5, quote_size=4)
+    q66.position = 2
+    ev, halt, placed = q66.step(50.0, 5.0, 48, 52, "both",
+                                0.0, 1000.0)
+    check("reducing ask size clamped to the open position (2, not 4)",
+          q66.our_ask == 51 and q66.our_ask_size == 2)
+    ev, halt, placed = q66.step(50.0, 5.0, 52, 54, "both",
+                                60.0, 1000.0)
+    check("reducing fill lands flat (position 0, not -2)",
+          any(e.startswith("fill:sell@51x2") for e in ev)
+          and q66.position == 0)
+    # 76. Round-11 M2: a non-dict trades response is a failed fetch
+    # (ok=False), not an unhandled AttributeError.
+    class _StubNoneTrades:
+        def _request(self, method, path, params=None, body=None):
+            return None
+    _px, _latest, _ok, _ts = recent_trade_prices(
+        _StubNoneTrades(), "X",
+        datetime(2026, 11, 21, 9, 0, tzinfo=timezone.utc))
+    check("None trades response returns ([], None, False)",
+          _px == [] and _latest is None and _ok is False)
+    # 77. Round-12 B2: inside the soft cap the reducing side quotes
+    # at FULL size (quoting.md §3) — the sign-flip clamp is gated on
+    # |position| > soft_cap. Position +1, soft_cap 2, quote-size 2:
+    # the ask stays size 2 (not clamped to 1).
+    q67 = PaperQuoter(soft_cap=2, hard_cap=3, quote_size=2)
+    q67.position = 1
+    ev, halt, placed = q67.step(50.0, 5.0, 48, 52, "both",
+                                0.0, 1000.0)
+    check("inside soft cap, reducing ask is full size (2, not 1)",
+          q67.our_bid == 47 and q67.our_ask == 52
+          and q67.our_bid_size == 2 and q67.our_ask_size == 2)
+    # 78. Round-12 B1: a corrupt/naive newest trade is a FAILED
+    # anchor (None, False), not "zero trades" (None, True) — the
+    # latter would set trades_since=_EPOCH and replay history.
+    class _StubBadNewest:
+        def _request(self, method, path, params=None, body=None):
+            return {"trades": [
+                {"yes_price_dollars": "0.60", "count_fp": "1",
+                 "created_time": "2026-11-21T10:01:00"},
+                {"yes_price_dollars": "0.59", "count_fp": "1",
+                 "created_time": "2026-11-21T10:00:00Z"}]}
+    _ts, _ok = _latest_trade_ts(_StubBadNewest(), "X")
+    check("naive newest trade -> (None, False), not (None, True)",
+          _ts is None and _ok is False)
+
+    class _StubNonDictTrade:
+        def _request(self, method, path, params=None, body=None):
+            return {"trades": [
+                "not-a-dict",
+                {"yes_price_dollars": "0.30", "count_fp": "1",
+                 "created_time": "2026-11-21T10:01:00Z"}]}
+    _px, _latest, _ok, _ts = recent_trade_prices(
+        _StubNonDictTrade(), "X",
+        datetime(2026, 11, 21, 9, 0, tzinfo=timezone.utc))
+    check("non-dict trade record skipped, good print kept",
+          _px == [30.0] and _ok is True)
+    # 79. Round-12 M3: a snapshot uncertainty_c wins even when the
+    # fair comes from CLI, and an explicit null fair_c is an outage
+    # (fair None), not a defaulted CLI fair.
+    _ns = _synth_args("/tmp/never-read.json")
+    _fair, _unc, _b, _a, _t = _validate_snapshot(
+        {"bid_c": 48, "ask_c": 52, "uncertainty_c": 30}, 0, _ns)
+    check("snapshot uncertainty_c wins over CLI default (30, not 5)",
+          _fair == 50.0 and _unc == 30.0)
+    _fair, _unc, _b, _a, _t = _validate_snapshot(
+        {"bid_c": 48, "ask_c": 52, "fair_c": None}, 1, _ns)
+    check("explicit null fair_c is an outage (fair None)",
+          _fair is None)
+    print("selftest: " + ("ALL OK" if ok else "FAILURES — see above"))
+    return 0 if ok else 1
+
+
+def _preset_defaults(argv):
+    """Preset defaults from argv, accepting --preset NAME and
+    --preset=NAME alike (a hand-rolled `"--preset" in argv` scan
+    silently missed the `=` form and ran the wrong parameters)."""
+    pre = argparse.ArgumentParser(add_help=False)
+    pre.add_argument("--preset", choices=sorted(PRESETS), default=None)
+    known, _ = pre.parse_known_args(argv)
+    return dict(PRESETS.get(known.preset, {}))
+
+
+def main(argv):
+    # Presets set defaults before parsing so explicit flags override them.
+    defaults = _preset_defaults(argv)
+    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
+    ap.add_argument("--ticker", default=None,
+                    help="Kalshi ticker to paper-quote")
+    fair_group = ap.add_mutually_exclusive_group()
+    fair_group.add_argument("--fair-cents", type=float, default=None,
+                            help="fair value in YES cents (input, not "
+                            "computed)")
+    fair_group.add_argument("--fair-file", default=None,
+                            help='JSON {"fair_c": ..., "uncertainty_c": ...} '
+                            "re-read every poll")
+    ap.add_argument("--fair-uncertainty-c", type=float, default=5.0)
+    ap.add_argument("--min-half-spread-c", type=float, default=2.0)
+    ap.add_argument("--k", type=float, default=0.15)
+    ap.add_argument("--skew-per-c", type=float, default=0.5)
+    ap.add_argument("--soft-cap", type=int, default=3)
+    ap.add_argument("--hard-cap", type=int, default=5)
+    ap.add_argument("--quote-size", type=int, default=2)
+    ap.add_argument("--fair-move-cancel-c", type=float, default=2.0)
+    ap.add_argument("--max-age-min", type=float, default=15.0)
+    ap.add_argument("--max-lifetime-min", type=float, default=120.0)
+    ap.add_argument("--max-paper-loss-c", type=float, default=1000.0,
+                    help="paper cancel-all at this hypothetical loss (c)")
+    ap.add_argument("--maker-fee-coeff", type=float, default=0.0,
+                    help="maker-fee coefficient (0 on most Kalshi series)")
+    ap.add_argument("--max-fair-age-sec", type=float, default=3600.0,
+                    help="a --fair-file older than this is stale (sec)")
+    ap.add_argument("--side", choices=("both", "buy", "sell"),
+                    default="both")
+    ap.add_argument("--poll-sec", type=float, default=60.0)
+    ap.add_argument("--duration-min", type=float, default=30.0)
+    ap.add_argument("--hypothesis", default=None)
+    ap.add_argument("--preset", choices=sorted(PRESETS), default=None)
+    ap.add_argument("--synthetic", metavar="FILE",
+                    help="replay a JSON list of {bid_c, ask_c, fair_c?}")
+    ap.add_argument("--selftest", action="store_true",
+                    help="no-network unit checks")
+    ap.set_defaults(**defaults)
+    a = ap.parse_args(argv)
+    # CLI bounds: nonsense caps/sizes fail fast, not mid-run. NaN/inf
+    # pass every `< 0` / `<= 0` comparison, so check finiteness first.
+    for _name in ("fair_uncertainty_c", "min_half_spread_c", "k",
+                  "skew_per_c", "fair_move_cancel_c", "max_age_min",
+                  "max_lifetime_min", "max_paper_loss_c",
+                  "maker_fee_coeff", "max_fair_age_sec", "poll_sec",
+                  "duration_min"):
+        if not math.isfinite(getattr(a, _name)):
+            ap.error(f"--{_name.replace('_', '-')} must be finite")
+    if not 0 <= a.soft_cap <= a.hard_cap or a.hard_cap <= 0:
+        ap.error("--hard-cap must be > 0 and "
+                 "0 <= --soft-cap <= --hard-cap")
+    if a.quote_size <= 0:
+        ap.error("--quote-size must be > 0")
+    if a.poll_sec <= 0 or a.duration_min <= 0:
+        ap.error("--poll-sec and --duration-min must be > 0")
+    # min_half_spread_c > 0 keeps bid < ask always (ask - bid >=
+    # 2 * half); 0 would place a self-crossed quote. fair_move 0
+    # would cancel on every poll.
+    if a.min_half_spread_c <= 0:
+        ap.error("--min-half-spread-c must be > 0 (else bid == ask)")
+    if a.fair_uncertainty_c < 0 or a.k < 0:
+        ap.error("spread parameters must be >= 0")
+    if a.skew_per_c < 0 or a.fair_move_cancel_c <= 0:
+        ap.error("--skew-per-c must be >= 0, "
+                 "--fair-move-cancel-c must be > 0")
+    if a.max_age_min <= 0 or a.max_lifetime_min <= 0:
+        ap.error("--max-age-min and --max-lifetime-min must be > 0")
+    if a.max_paper_loss_c <= 0 or a.maker_fee_coeff < 0 \
+            or a.maker_fee_coeff > 1.0:
+        ap.error("--max-paper-loss-c must be > 0, --maker-fee-coeff "
+                 "in [0, 1] (a coeff > 1 would overflow cash_c)")
+    if a.max_fair_age_sec <= 0:
+        ap.error("--max-fair-age-sec must be > 0")
+    # A preset is a hypothesis: log it as one unless --hypothesis
+    # was given explicitly.
+    if a.hypothesis is None:
+        a.hypothesis = a.preset
+    if a.selftest:
+        return selftest()
+    if a.synthetic:
+        # No fair gate here: run_synthetic takes each snapshot's
+        # fair_c, else --fair-file / --fair-cents via _read_fair
+        # (a snapshot with no fair anywhere errors there, not here).
+        if a.ticker is None:
+            a.ticker = "SYNTHETIC"
+        return run_synthetic(a)
+    if not a.ticker:
+        ap.error("--ticker is required (or --selftest / --synthetic)")
+    if a.fair_cents is None and not a.fair_file:
+        ap.error("give --fair-cents or --fair-file (the harness never "
+                 "invents a fair)")
+    # Fail fast on a bad startup fair (bad --fair-cents, typo'd
+    # --fair-file): never log "fair_c": null rows for a whole session.
+    try:
+        _read_fair(a)
+    except ValueError as e:
+        ap.error(str(e))
+    return run_live(a)
+
+
+if __name__ == "__main__":
+    sys.exit(main(sys.argv[1:]))

```


## Review

### 1. BLOCKERs

None.

### 2. MINORs

1. **No `selftest()` coverage for `market_status()` / `market_closed=True`, and fragile envelope assumption** (`scanner/maker_quote.py`:285-303, 777-783):
   ```python
   market = m.get("market", {})
   if not isinstance(market, dict):
       return None
   return market.get("status")
   ```
   Neither `market_status()` nor `step(..., market_closed=True)` is tested in `selftest()`. Also, if `KalshiClient.get_market()` returns an unwrapped market dict rather than `{"market": {...}}`, `m.get("market", {})` silently evaluates to `{}` and returns `None` (fail-open) on every poll without logging a warning. Use `m.get("market") if "market" in m else m` and add a selftest for `market_closed=True`.

2. **Typo'd / 404 `--ticker` runs for the entire `duration_min` instead of failing fast** (`scanner/maker_quote.py`:294-297, 991-995):
   ```python
   _status = market_status(c, args.ticker)
   if _status is not None and _status not in QUOTABLE_STATUSES:
   ```
   `market_status` swallows HTTP 404s and returns `None`. Unlike `_read_fair` (which fails fast before `run_live`), a bad `--ticker` enters the loop and writes `"no_quote:book_unavailable"` rows to `results/maker_quotes.jsonl` for up to 4 hours (`H-097` default). Distinguish 404 / invalid ticker at startup from transient mid-run network errors.

3. **Expiry inside a poll interval freezes `last_mark` pre-settlement** (`scanner/maker_quote.py`:777-783, 1070-1072):
   With `PRESETS["H-097"]["poll_sec"] = 300`, `KXBTCD` strikes close at `:00` and settle ~60s later inside a single 5-minute poll window. On the next poll the orderbook is empty and `market_closed=True` halts with `paper_pnl_c` marked at the pre-close `last_mark`, ignoring `market.get("result")` (`"yes"` -> `100.0`, `"no"` -> `0.0`). Acceptable if measuring pre-close markout only, but misleading if downstream gates treat end-of-session `paper_pnl_c` across expiry as realized P&L.

4. **Mismatched comments in `selftest()`**:
   - `# 73. Round-10 M3: pagination hitting max_pages reports ok=False.` sits directly above `check("max_pages truncation advances the anchor (ok=True)", _ok is True ...)` (lines 1521-1536).
   - `# 45. Round-4 B5: Go RFC3339Nano fractions (.12, .12345, .123456789) parse via stdlib fromisoformat (3.11+)` sits above stubs that test only whole-second timestamps (`10:00:00`, `10:01:00Z`) and never exercise fractional nanoseconds (lines 1340-1375).

5. **`oldest_on_page` assumes strict descending order within a trades page** (`scanner/maker_quote.py`:418-419):
   ```python
   if oldest_on_page is None:
       oldest_on_page = ts
   ```
   Using `if oldest_on_page is None or ts < oldest_on_page:` avoids stopping pagination a page early if two trades on a page arrive out of `created_time` order near `since`.

### 2b. PONYTAIL Pass

1. **Unreachable `size <= 0` branch in `_fill` + four dead `None` guards in `check_fills`** (lines 619-642, 657-658, 1301-1304):
   As line 655 notes, `step()` always passes `size >= 1` (`quote_size >= 1`, `|position| < hard_cap`, and the reducing clamp is gated on `|position| > soft_cap >= 0`). Delete `if size <= 0: return None`, remove the four `if f is not None:` wrappers in `check_fills` (`out.append(self._fill(...))`), and delete `q28` in `selftest()`.

2. **`_latest_trade_ts` duplicates `recent_trade_prices`** (lines 306-335 vs 385-417):
   `_latest_trade_ts` re-implements the `/trade-api/v2/markets/trades` request, error handling, and `fromisoformat` + `tzinfo` check solely to avoid `recent_trade_prices`'s truncation warning on `limit=1`. Handling `since=None` inside `recent_trade_prices` (1 request with `limit=1`, return `([], latest_ts, ok, [])`) deletes the 30-line helper.

3. **Parallel lists + two-pass watermark filter** (lines 380-462, 1056-1061):
   `recent_trade_prices` builds parallel `pages` / `ts_pages` lists to return a 4-tuple, and `run_live` iterates `trade_ts` twice (`fresh_ts` and `mark_trades_c`). Returning `([(ts, px), ...], latest_ts, ok)` collapses both into one list and one pass in `run_live`.

4. **11 one-liner stub classes in `selftest()`** (lines 1322-1602):
   `_StubBook`, `_StubNullBook`, `_StubNanBook`, `_StubBadQty`, `_StubTrades`, `_StubNaiveTrades`, `_StubFailingTrades`, `_StubNanTrades`, `_StubNoneTrades`, `_StubBadNewest`, `_StubNonDictTrade` each implement one method returning a constant or raising. Two `types.SimpleNamespace` helpers cut ~55 lines.

5. **~450 lines of draft-by-draft review archaeology in comments/docstrings** (lines 19-178, 490-540, 697-925, etc.):
   Over 90 `(round-4 ...)` through `(round-13 ...)` notes explain bugs in unshipped intermediate drafts (`the round-7 reviewer misread...`, `superseding round-9 B1...`, `the old < poll_sec...`), and the 160-line module docstring repeats the method docstrings verbatim. Replace changelog prose with 1-line statements of current invariants.

6. **`--synthetic` CLI mode, `_validate_snapshot`, and 1-snapshot backstop** (lines 1112-1242, 1419-1460, 1502-1519):
   `selftest()` already tests `PaperQuoter.step()` directly in memory, and `--synthetic`'s custom JSON-list schema (`bid_c`/`ask_c`) cannot replay `maker_quotes.jsonl` (`mkt_bid_c`/`mkt_ask_c`). Unless `revamp §4E item 15` explicitly requires `--synthetic`, delete it (~200 lines).

### 3. Cannot Judge From the Diff Alone

1. **`kalshi_client.KalshiClient` implementation**:
   - Whether `KalshiClient.get_market(ticker)` returns `{"market": {...}}` (raw envelope, like `get_orderbook`) or an unwrapped dict (which would silently disable `market_status`).
   - Whether `KalshiClient` already provides a public `get_trades()` method so `maker_quote.py` need not call private `c._request(...)`, and whether `c.base` always contains `"elections.kalshi"` in prod.
2. **`scanner/quoting.md`, `hypotheses.md` (H-097), and `revamp §4E item 15`**:
   - Whether the `KXBTCD` series targeted by `PRESETS["H-097"]` currently charges zero maker fee (`maker_fee_coeff=0.0`) under Kalshi's active fee schedule.
   - Whether any downstream gate script consumes `results/maker_quotes.jsonl` or `--synthetic` and expects a specific schema.

VERDICT: MINOR

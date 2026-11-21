# Code review — revamp-4e-maker-quote-v5 (2026-11-21)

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
index 0000000..865bbe1
--- /dev/null
+++ b/scanner/maker_quote.py
@@ -0,0 +1,1664 @@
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
+  then 3). Quote size per order is --quote-size. A side whose quote
+  was crossed at placement is placed INDEPENDENTLY on a later poll
+  once the book uncrosses — a missing side does not wait for the
+  resting side to fill or age out (round-4 M3); a side added late
+  inherits the working quote's fair/age clocks (conservative: it
+  re-pegs / fair-moves with the older quote, never later).
+* Maker fee: 0 by default (most Kalshi series); pass
+  --maker-fee-coeff for a series that charges one (deducted per fill,
+  Kalshi-style ceil(coeff*C*P*(1-P)), computed with Decimal so an
+  exact 7.0c fee is never ceiled to 8c by float dust).
+* Stale-quote cancels: fair moved >= --fair-move-cancel-c since the
+  quote was placed; every --max-age-min minutes (re-peg); the quote's
+  review window exceeds --max-lifetime-min (which HALTS the session,
+  no re-quote). The review window is clocked separately from quote
+  age: it starts when quotes are first placed and resets when a fill
+  occurs — re-peg / fair-move re-placements do NOT reset it, or the
+  15-min re-peg timer would make a 4h lifetime unreachable. BOTH
+  clocks are owned by PaperQuoter (placed_ts / window_ts, monotonic
+  seconds; callers pass now_sec into step()) — a transient poll with
+  no working quote (fair read failed, book fetch failed, crossed
+  touch) must NOT wipe the window, or a 1-poll gap at hour 3 of a
+  4h H-097 session silently restarts the 4h lifetime (round-4 B4).
+  The window survives such gaps and only restarts on a fill. The
+  lifetime is checked even when the fair is None (it does not depend
+  on the fair — a quote whose window expired while the fair feed was
+  dead still dies on max_lifetime, not fair_unavailable).
+  On the FINAL poll of a run the lifetime is suppressed and no fresh
+  quotes are placed (round-4 M2/M6): the session is ending anyway,
+  and which of max_lifetime / session_end fires otherwise depends on
+  millisecond fetch latency. A lifetime expiring on any earlier poll
+  still halts.
+  The kill-switch file appears; or hypothetical paper loss exceeds
+  --max-paper-loss-c (default 1000c = the $10/day kill, paper form).
+  The loss mark is the mid on a two-sided book; a lone side marks
+  only when it is adverse price discovery (lone bid >= last mid, lone
+  ask <= last mid) — a lone ask above the last mid / lone bid below
+  it is stub dust and is ignored. When the lone side is dust, the
+  latest trade print (a real execution) is the mark instead, so a
+  sweep that lifts our quote and leaves a stub book behind does not
+  leave the mark stuck at the pre-sweep mid; before any two-sided
+  book has been seen, a trade print is likewise preferred over a lone
+  1c/99c side (round-4 B2). A failed --fair-file read cancels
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
+  a resting YES bid fills only when the market ask trades STRICTLY
+  through it (ask < our bid); a resting YES ask fills only when the
+  market bid trades strictly through it (bid > our ask). At-the-touch
+  (ask == bid) is queue-dependent and is NOT credited as a fill.
+  BBO snapshots alone cannot see a sweep that happens and reverses
+  between polls (at poll_sec=300 a taker can lift our ask and the
+  book can move on, leaving no BBO trace), so each poll also fetches
+  recent trade prints (GET /trade-api/v2/markets/trades, the endpoint
+  scanner/scan.py already uses): any print strictly through a working
+  quote — priced in YES cents, after the quote was placed — fills it
+  at the quote price. BBO fills take precedence in a poll; trade
+  prints only fill quotes the BBO did not already fill. A print
+  exactly at the quote price is queue-dependent and is not credited.
+  Fills update hypothetical position/cash at the quote price. API
+  dollar prices are parsed with Decimal, so an exact 28c print is
+  28.0, not float("0.28")*100 = 28.000000000000004 — a 1-ulp error
+  that would falsely fill at-the-touch quotes and place crossed ones.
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
+import re
+import sys
+import time
+from datetime import datetime, timedelta, timezone
+from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
+from pathlib import Path
+
+sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
+from kalshi_client import KalshiClient  # noqa: E402 (read-only client)
+
+BASE = Path(__file__).resolve().parent
+OUT = BASE / "results" / "maker_quotes.jsonl"
+OUT_SYNTHETIC = BASE / "results" / "maker_quotes_synthetic.jsonl"
+KEY_PEM = Path.home() / ".kalshi" / "prod-key.pem"
+KEY_JSON = Path.home() / ".kalshi" / "prod-key.json"
+KILL_SWITCH = Path.home() / ".kalshi" / "kill_switch"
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
+              "duration_min": 240},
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
+        lvls = [(Decimal(str(p)), float(q)) for p, q in (ob.get(side) or [])
+                if p is not None and float(q or 0) > 0]
+        if not lvls:
+            return None
+        return max(p for p, _ in lvls)
+
+    yb = best("yes_dollars")
+    nb = best("no_dollars")
+    return (float(yb * 100) if yb is not None else None,
+            float(Decimal(100) - nb * 100) if nb is not None else None)
+
+
+def _parse_ts(s):
+    """ISO timestamp (Kalshi created_time, '...Z' form) -> aware datetime.
+
+    Go's RFC3339Nano emits variable-length fractions (.12Z, .12345Z,
+    .123456789Z); datetime.fromisoformat on Python < 3.11 only accepts
+    3- or 6-digit fractions, so normalize any fraction to exactly 6
+    digits (truncate past microseconds) before parsing (round-4 B5).
+    """
+    s = str(s).replace("Z", "+00:00")
+    m = re.match(r"^(.*T\d{2}:\d{2}:\d{2})\.(\d+)(.*)$", s)
+    if m:
+        s = m.group(1) + "." + (m.group(2) + "000000")[:6] + m.group(3)
+    return datetime.fromisoformat(s)
+
+
+def recent_trade_prices(c, ticker, since, limit=1000, max_pages=10):
+    """(YES prices oldest-first, newest trade timestamp seen) after `since`.
+
+    GET /trade-api/v2/markets/trades — the endpoint scanner/scan.py
+    already uses. A trade's YES price is yes_price_dollars, or
+    1 - no_price_dollars when only the NO leg is reported. Prices are
+    parsed with Decimal (see orderbook_bbo). Returns ([], None) on any
+    fetch failure (trade prints are a fill-detection aid, never a
+    reason to kill the run). Pages are newest-first and carry a
+    `cursor`; pagination follows it until a page's oldest trade is at
+    or before `since` (all later pages are older) or max_pages is hit,
+    so a >1000-print spike inside one poll window does not silently
+    drop the earlier through-prints (round-4 B5). The newest timestamp
+    lets the caller advance its fetch window to a Kalshi server time
+    (no host-clock skew on later polls). No min_ts param is passed
+    (unverified on this endpoint — an unknown param could 400 and
+    empty the prints entirely).
+    """
+    pages = []
+    latest_ts = None
+    cursor = None
+    for _ in range(max_pages):
+        params = {"ticker": ticker, "limit": limit}
+        if cursor:
+            params["cursor"] = cursor
+        try:
+            tr = c._request("GET", "/trade-api/v2/markets/trades",
+                            params=params)
+        except Exception as e:  # noqa: BLE001 - trades are best-effort
+            print(f"  !! trades fetch failed: {e}", file=sys.stderr)
+            break
+        trades = tr.get("trades", []) or []
+        if not trades:
+            break
+        page_out = []
+        oldest_on_page = None
+        for t in reversed(trades):
+            try:
+                ts = _parse_ts(t.get("created_time"))
+            except (TypeError, ValueError):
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
+            except (TypeError, ValueError):
+                continue
+            page_out.append(px)
+        pages.append(page_out)
+        cursor = tr.get("cursor")
+        if not cursor or (oldest_on_page is not None
+                          and oldest_on_page <= since):
+            break
+    # Pages arrive newest-first; within a page the list is oldest-first.
+    # Reverse the page order so the whole return is oldest-first (fill
+    # order in check_fills is chronological).
+    return ([px for page in reversed(pages) for px in page], latest_ts)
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
+        # _fill), the fair they were placed at (for the fair-move
+        # cancel), the last two-sided mid (a lone side is judged
+        # against it, so stub dust cannot false-trip the loss cap),
+        # and the last valid mark (retained across empty-book polls so
+        # a transient fetch failure never wipes end-of-session P&L
+        # reporting).
+        self.our_bid = None
+        self.our_ask = None
+        self.our_bid_size = None
+        self.our_ask_size = None
+        self.placed_fair = None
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
+        """Clear the working quote (prices, sizes, placed fair, age
+        clock). The review window (window_ts) is NOT cleared: it
+        survives a transient gap with no working quote and only
+        restarts on a fill or a new session."""
+        self.our_bid = self.our_ask = None
+        self.our_bid_size = self.our_ask_size = None
+        self.placed_fair = None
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
+    def quotes(self, fair_c, uncertainty_c):
+        """(bid_c|None, ask_c|None) after skew + inventory bands.
+
+        Integer cents (standard Kalshi ticks), computed with Decimal so
+        float dust cannot move a tick: the bid is floored and the ask
+        ceiled, so the placed spread is never narrower than the computed
+        one — a fractional quote (e.g. 14.5/18.5) is not placeable and
+        would break the strictly-through fill rule (a touch at 14 <
+        14.5 would falsely credit a fill). A side whose integer quote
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
+        half = max(Decimal(str(self.min_half_c)),
+                   Decimal(str(self.k)) * Decimal(str(uncertainty_c)))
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
+    def check_fills(self, our_bid_c, our_ask_c, mkt_bid_c, mkt_ask_c,
+                    trades_c=None):
+        """Fills from one book print + trade prints since last poll.
+        Strictly-through only (see module docstring). Returns a list of
+        fill dicts (possibly empty). Each side fills at most once per
+        poll, independently: a whipsaw that lifts both resting orders
+        records both legs (net flat), not one fabricated directional
+        position. Order is fixed — BBO buy, BBO sell, then trade prints
+        oldest-first — so same-poll two-sided fills apply in that
+        order. Fill sizes are the placement-fixed our_bid_size /
+        our_ask_size (see _fill): a whipsaw's second leg fills the
+        size the resting order was placed for, not a size re-clamped
+        against the post-first-fill position."""
+        out = []
+        buy_filled = sell_filled = False
+        if (our_bid_c is not None and mkt_ask_c is not None
+                and mkt_ask_c < our_bid_c):
+            f = self._fill("buy", our_bid_c, self.our_bid_size)
+            if f is not None:
+                out.append(f)
+                buy_filled = True
+        if (our_ask_c is not None and mkt_bid_c is not None
+                and mkt_bid_c > our_ask_c):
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
+    def _fill(self, side, price_c, size=None):
+        # `size` is the size the quote was placed for (fixed at
+        # placement, so a whipsaw's second leg cannot fill more than
+        # the order that was actually resting — round-4 B3). Direct
+        # calls without a size (selftest only) fall back to the same
+        # clamp against the current position: buy at most
+        # hard_cap - position, sell at most hard_cap + position. At
+        # position 0 a sell is an OPENING trade (not reducing), so it
+        # is clamped too; a zero-crossing fill is bounded the same
+        # way. A clamped size of 0 means no fill.
+        if size is None:
+            size = min(self.quote_size,
+                       self.hard_cap - self.position if side == "buy"
+                       else self.hard_cap + self.position)
+        n = size
+        if n <= 0:
+            return None
+        # Maker fee, Kalshi-style: ceil(coeff * n * P * (1-P)) in cents
+        # (P as a fraction). Decimal so an exact 7.0c fee stays 7c
+        # (float 0.07*4*0.5*0.5*100 = 7.000000000000001 -> ceil 8).
+        # Zero when maker_fee_coeff is 0.
+        fee_c = int((Decimal(str(self.maker_fee_coeff)) * n
+                     * Decimal(price_c) * (100 - Decimal(price_c))
+                     / 100).to_integral_value(rounding=ROUND_CEILING)) \
+            if self.maker_fee_coeff else 0
+        if side == "buy":
+            self.position += n
+            self.cash_c -= price_c * n + fee_c
+        else:
+            self.position -= n
+            self.cash_c += price_c * n - fee_c
+        fill = {"side": side, "price_c": price_c, "count": n,
+                "fee_c": fee_c, "position": self.position,
+                "cash_c": round(self.cash_c, 2)}
+        self.fills.append(fill)
+        return fill
+
+    def cancel_reason(self, placed_fair_c, fair_c, age_min, window_min,
+                      suppress_lifetime=False):
+        """First applicable stale-quote cancel reason, or None.
+
+        Lifetime is measured on the review-window clock (window_min:
+        time since quotes were first placed, reset by a fill), NOT on
+        quote age — the 15-min re-peg timer re-places every 15 min, so
+        measuring lifetime from placement would make it unreachable.
+        suppress_lifetime (the final poll of a run) skips the lifetime
+        check: the session is ending anyway, and which of max_lifetime
+        / session_end fires otherwise depends on millisecond fetch
+        latency (round-4 M2).
+        """
+        if window_min >= self.max_lifetime_min and not suppress_lifetime:
+            return "max_lifetime"
+        if abs(fair_c - placed_fair_c) >= self.fair_move_cancel_c:
+            return "fair_move"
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
+        Two-sided book: the mid. A lone side marks only when it is
+        adverse price discovery — a lone bid >= last mid, or a lone ask
+        <= last mid (or any lone side before any mid has been seen,
+        when no trade print exists to prefer). A lone bid below the
+        last mid / lone ask above it is stub dust left after the other
+        side vanished, not a market, and is ignored — the latest trade
+        print (a real execution) is the mark instead, so a sweep that
+        lifts our quote and leaves a stub book behind does not leave
+        last_mark stuck at the pre-sweep mid (round-4 B2). Before any
+        two-sided book has been seen, a trade print is likewise
+        preferred over a lone 1c/99c side: marking a fresh fill at a
+        stub ask fabricates a loss. last_mark is retained across
+        empty-book polls so a transient fetch failure never wipes P&L
+        reporting.
+        Returns the mark, or None when this print carries no usable
+        mark.
+        """
+        mark = None
+        last_trade = trades_c[-1] if trades_c else None
+        if mkt_bid_c is not None and mkt_ask_c is not None:
+            mark = (mkt_bid_c + mkt_ask_c) / 2
+            self.last_mid = mark
+        elif mkt_bid_c is not None or mkt_ask_c is not None:
+            single = (mkt_bid_c if mkt_bid_c is not None else mkt_ask_c)
+            lone_bid = mkt_bid_c is not None
+            if self.last_mid is None:
+                mark = (last_trade if last_trade is not None else single)
+            elif single >= self.last_mid if lone_bid \
+                    else single <= self.last_mid:
+                mark = single
+            elif last_trade is not None:
+                mark = last_trade
+        if mark is not None:
+            self.last_mark = mark
+        return mark
+
+    def step(self, fair_c, uncertainty_c, mkt_bid_c, mkt_ask_c, side,
+             now_sec, max_paper_loss_c, trades_c=None, book_ok=True,
+             final_poll=False):
+        """One poll transition (the single state machine for run_live,
+        run_synthetic, and the selftest — PONYTAIL 1). Updates
+        self.our_bid / self.our_ask / self.placed_fair / the quote
+        clocks. Returns (events, halt, placed): `placed` is True when
+        quotes were (re-)placed this poll (the caller advances its
+        trade-print fetch window then).
+
+        now_sec is monotonic seconds (time.monotonic() in run_live,
+        i * poll_sec in run_synthetic). The quote clocks are derived
+        from it and the quoter's own placed_ts / window_ts — the
+        callers keep no timer state. age_min is minutes since the
+        working quote was (re-)placed (re-peg / fair-move clock);
+        window_min is minutes since the review window started (first
+        placement, reset by a fill — the max_lifetime clock). The two
+        must stay separate: the re-peg timer re-places every
+        max_age_min, so a lifetime measured from placement would never
+        fire. The window survives a transient poll with no working
+        quote (fair read failed, book fetch failed, crossed touch):
+        only a fill restarts it, so a 1-poll gap at hour 3 of a 4h
+        session does not silently restart the 4h lifetime (round-4 B4).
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
+        final_poll is the last poll of a run: the lifetime is
+        suppressed and no fresh quotes are placed (round-4 M2/M6) —
+        the session is ending anyway, and a fresh quote would be
+        cancelled 0ms later by session end. A lifetime expiring on
+        any earlier poll still halts.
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
+        fills = self.check_fills(self.our_bid, self.our_ask,
+                                 mkt_bid_c, mkt_ask_c, trades_c)
+        events += [f"fill:{f['side']}@{f['price_c']}x{f['count']}"
+                   for f in fills]
+        if fills:
+            self._clear_quotes()
+            # A fill starts a fresh review window for the replacement
+            # quote.
+            self.window_ts = now_sec
+        # 2. Paper-loss kill switch, marked via observe_mark (mid on a
+        # two-sided book; a lone side only when it is adverse price
+        # discovery, never stub dust; a trade print when the lone side
+        # is dust — see observe_mark).
+        mark = self.observe_mark(mkt_bid_c, mkt_ask_c, trades_c)
+        if mark is not None \
+                and self.paper_pnl_c(mark) <= -max_paper_loss_c:
+            events.append("cancel_all:paper_loss_cap")
+            self._clear_quotes()
+            halt = True
+        # 3. Stale-quote cancel (fair move / re-peg timer / lifetime).
+        # max_lifetime HALTS the session: the quote's review window is
+        # over, and re-placing on the same poll would turn "cancel
+        # unfilled after 4h" into a 1-poll re-peg forever.
+        if ((self.our_bid is not None or self.our_ask is not None)
+                and self.placed_fair is not None and not halt):
+            if fair_c is None:
+                if window_min >= self.max_lifetime_min \
+                        and not final_poll:
+                    events.append("cancel:max_lifetime")
+                    self._clear_quotes()
+                    halt = True
+                else:
+                    events.append("cancel:fair_unavailable")
+                    self._clear_quotes()
+            else:
+                reason = self.cancel_reason(self.placed_fair, fair_c,
+                                            age_min, window_min,
+                                            suppress_lifetime=final_poll)
+                if reason:
+                    events.append(f"cancel:{reason}")
+                    self._clear_quotes()
+                    if reason == "max_lifetime":
+                        halt = True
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
+        # already guarantees room to the hard cap, so a computed size
+        # of <= 0 is defensive only. A side added late to a working
+        # quote inherits the working quote's fair/age clocks
+        # (placed_fair / placed_ts are only (re-)based when nothing
+        # was working): conservative — it re-pegs / fair-moves with
+        # the older quote, never later. No fresh quotes on the final
+        # poll (round-4 M6).
+        if not halt and fair_c is not None and not final_poll:
+            if not book_ok:
+                if self.our_bid is None and self.our_ask is None:
+                    events.append("no_quote:book_unavailable")
+            else:
+                raw_bid, raw_ask = self.quotes(fair_c, uncertainty_c)
+                bid, ask = raw_bid, raw_ask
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
+                crossed = False
+                if self.our_bid is None and bid is not None:
+                    if mkt_ask_c is not None and bid >= mkt_ask_c:
+                        events.append("no_quote:crossed_bid")
+                        crossed = True
+                    elif bid_size is not None and bid_size <= 0:
+                        pass  # defensive: quotes() guarantees room
+                    else:
+                        self.our_bid = bid
+                        self.our_bid_size = bid_size
+                        placed = True
+                if self.our_ask is None and ask is not None:
+                    if mkt_bid_c is not None and ask <= mkt_bid_c:
+                        events.append("no_quote:crossed_ask")
+                        crossed = True
+                    elif ask_size is not None and ask_size <= 0:
+                        pass  # defensive: quotes() guarantees room
+                    else:
+                        self.our_ask = ask
+                        self.our_ask_size = ask_size
+                        placed = True
+                if placed and self.placed_ts is None:
+                    # Fresh (re-)placement, not a late side added to
+                    # a working quote: (re-)base the fair-move and
+                    # age clocks, and start the review window if
+                    # there is none (a fill already started one).
+                    self.placed_fair = fair_c
+                    self.placed_ts = now_sec
+                    if self.window_ts is None:
+                        self.window_ts = now_sec
+                elif self.our_bid is None and self.our_ask is None:
+                    if raw_bid is None and raw_ask is None:
+                        # quotes() itself returned nothing.
+                        if abs(self.position) >= self.hard_cap:
+                            events.append("no_quote:inventory_cap")
+                        else:
+                            events.append("no_quote:out_of_range")
+                    elif not crossed:
+                        # A side existed but --side filtered it out
+                        # (e.g. sell-only while short, where only the
+                        # buy side reduces inventory).
+                        events.append("no_quote:side_filtered")
+        return events, halt, placed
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
+    unc = args.fair_uncertainty_c
+    if args.fair_file:
+        path = Path(args.fair_file)
+        try:
+            raw = json.loads(path.read_text())
+            age = time.time() - path.stat().st_mtime
+        except (OSError, json.JSONDecodeError) as e:
+            raise ValueError(f"cannot read fair file {path}: {e}")
+        try:
+            v = raw["fair_c"]
+            if isinstance(v, bool):
+                raise ValueError("fair_c must be a number, not a boolean")
+            fair = float(v)
+            if "uncertainty_c" in raw:
+                u = raw["uncertainty_c"]
+                if isinstance(u, bool):
+                    raise ValueError(
+                        "uncertainty_c must be a number, not a boolean")
+                unc = float(u)
+        except (KeyError, TypeError, ValueError) as e:
+            raise ValueError(f"fair file {path} has no numeric fair_c: {e}")
+        if age > args.max_fair_age_sec:
+            raise ValueError(f"fair file {path} is stale "
+                             f"({age:.0f}s > {args.max_fair_age_sec}s)")
+    else:
+        fair = args.fair_cents
+    if fair is None or not math.isfinite(fair) or not 0.0 <= fair <= 100.0:
+        raise ValueError(f"fair value {fair!r} is not a finite 0..100c price")
+    if unc is None or not math.isfinite(unc) or unc < 0:
+        raise ValueError(f"uncertainty {unc!r} is not a finite >= 0 value")
+    return fair, unc
+
+
+def _emit_row(path, row):
+    """Append one row to a results JSONL file and print it."""
+    path.parent.mkdir(parents=True, exist_ok=True)
+    with open(path, "a") as f:
+        f.write(json.dumps(row) + "\n")
+    print(json.dumps(row))
+
+
+def _row_base(args, fair, mkt_bid, mkt_ask, q, events, paper_pnl,
+              **extra):
+    row = {"ts": datetime.now(timezone.utc).isoformat(),
+           "paper_only": True, "ticker": args.ticker,
+           "hypothesis": args.hypothesis, "preset": args.preset,
+           "fair_c": fair, "fair_source": args.fair_file or "cli",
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
+    t0 = time.monotonic()
+    trades_since = None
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
+        book_ok = True
+        try:
+            mkt_bid, mkt_ask = orderbook_bbo(c, args.ticker)
+        except Exception as e:  # noqa: BLE001 - a failed poll logs, not dies
+            print(f"  !! orderbook fetch failed: {e}", file=sys.stderr)
+            mkt_bid, mkt_ask = None, None
+            book_ok = False
+        # Trade prints since the working quote was placed (only
+        # meaningful while quotes are working — a print from before
+        # placement cannot fill a quote that did not exist yet).
+        # trades_since is a Kalshi server timestamp once prints have
+        # been seen (no host-clock skew on later polls); on a fresh
+        # placement it is the host wall time captured just after step()
+        # returns, so a print that arrived between the fetch and the
+        # placement is excluded (round-4 M1 — the old code captured
+        # the poll wall time after the fetches and dropped prints in
+        # between). It only ever advances, never moves backward.
+        trades_c = []
+        if q.our_bid is not None or q.our_ask is not None:
+            if trades_since is None:
+                # Defensive (a placement always sets it): fetch from
+                # now, missing prints since placement rather than
+                # risking a false fill from a pre-placement print.
+                trades_since = datetime.now(timezone.utc)
+            trades_c, latest_ts = recent_trade_prices(
+                c, args.ticker, trades_since)
+            if latest_ts is not None and latest_ts > trades_since:
+                trades_since = latest_ts
+        events = []
+        halt = False
+        now_sec = time.monotonic()
+        remaining_before = (args.duration_min * 60.0 - (now_sec - t0))
+        # The final poll: remaining_before < poll_sec only on the last
+        # poll (the previous poll's remaining is ~poll_sec), and never
+        # on poll 0 (a 1-poll run still has to place quotes). On it,
+        # max_lifetime is suppressed and no fresh quotes are placed —
+        # the session is ending anyway, and which of max_lifetime /
+        # session_end fires otherwise depends on millisecond fetch
+        # latency (round-4 M2/M6). A lifetime expiring on any earlier
+        # poll still halts.
+        final_poll = polls > 0 and remaining_before < args.poll_sec
+        if KILL_SWITCH.exists():
+            # Cancel-all trigger (quoting.md §4): no re-quote until
+            # reviewed — the session ends here. Fills are checked
+            # FIRST (round-4 B1): a market that blew through our
+            # resting quote during the poll interval before the switch
+            # was pulled is a real fill, not erased by the halt.
+            fills = q.check_fills(q.our_bid, q.our_ask,
+                                  mkt_bid, mkt_ask, trades_c)
+            events += [f"fill:{f['side']}@{f['price_c']}x{f['count']}"
+                       for f in fills]
+            events.append("cancel_all:kill_switch")
+            q._clear_quotes()
+            q.observe_mark(mkt_bid, mkt_ask, trades_c)
+            halt = True
+        else:
+            events, halt, placed = q.step(
+                fair, unc, mkt_bid, mkt_ask, args.side, now_sec,
+                args.max_paper_loss_c, trades_c=trades_c,
+                book_ok=book_ok, final_poll=final_poll)
+            if placed:
+                _placed_wall = datetime.now(timezone.utc)
+                trades_since = (max(trades_since, _placed_wall)
+                                if trades_since is not None
+                                else _placed_wall)
+        paper_pnl = (q.paper_pnl_c(q.last_mark)
+                     if q.last_mark is not None else None)
+        row = _row_base(args, fair, mkt_bid, mkt_ask, q, events, paper_pnl)
+        _emit_row(OUT, row)
+        polls += 1
+        if halt:
+            print("paper quoting halted (cancel-all / max lifetime) — "
+                  "no re-quote until reviewed")
+            break
+        # Sleep only to the end of the session, never past it. The
+        # next loop iteration polls at/after duration end (the final
+        # poll), then remaining <= 0 breaks out.
+        remaining = args.duration_min * 60.0 - (time.monotonic() - t0)
+        if remaining <= 0:
+            break
+        time.sleep(min(args.poll_sec, remaining))
+    if q.our_bid is not None or q.our_ask is not None:
+        # The session ended with quotes still working (duration ran
+        # out inside their lifetime): log an explicit session-end
+        # cancel so the final row never implies live resting orders.
+        q._clear_quotes()
+        paper_pnl = (q.paper_pnl_c(q.last_mark)
+                     if q.last_mark is not None else None)
+        row = _row_base(args, fair, mkt_bid, mkt_ask, q,
+                        ["cancel:session_end"], paper_pnl)
+        _emit_row(OUT, row)
+    print(f"paper quoting done: {polls} polls, position {q.position}, "
+          f"cash {q.cash_c:.2f}c, paper P&L "
+          f"{(f'{paper_pnl:.2f}c' if paper_pnl is not None else 'n/a')} "
+          f"(marked at {q.last_mark if q.last_mark is not None else 'n/a'}), "
+          f"{len(q.fills)} fills -> {OUT}")
+    return 0
+
+
+def run_synthetic(args):
+    """Replay a JSON list of {bid_c, ask_c, fair_c?, trades_c?} snapshots
+    as polls. Same engine, no network — the selftest path and the replay
+    path. A snapshot's fair_c wins; otherwise the fair comes from
+    --fair-file / --fair-cents via _read_fair (validated — a missing
+    fair errors per snapshot, it is never silently invented as None).
+    Rows go to results/maker_quotes_synthetic.jsonl, never the live
+    paper file. `trades_c` on a snapshot is a list of YES prices (cents)
+    printed since the previous snapshot.
+    """
+    snaps = json.loads(Path(args.synthetic).read_text())
+    q = PaperQuoter.from_args(args)
+    paper_pnl = None
+    n_rows = 0
+    halted = False
+    for i, s in enumerate(snaps):
+        if halted:
+            break
+        if s.get("fair_c") is not None:
+            # Snapshot fair, validated the same way _read_fair
+            # validates a file (round-4 M5: a numeric string or a
+            # boolean must not raise an unhandled TypeError here).
+            v = s["fair_c"]
+            if isinstance(v, bool):
+                raise ValueError(
+                    f"snapshot {i} fair_c must be a number, not a boolean")
+            try:
+                fair = float(v)
+            except (TypeError, ValueError):
+                raise ValueError(
+                    f"snapshot {i} fair_c {v!r} is not a number")
+            if not math.isfinite(fair) or not 0.0 <= fair <= 100.0:
+                raise ValueError(f"snapshot {i} fair_c {fair!r} is not "
+                                 "a finite 0..100c price")
+            unc = args.fair_uncertainty_c
+            if s.get("uncertainty_c") is not None:
+                u = s["uncertainty_c"]
+                if isinstance(u, bool):
+                    raise ValueError(
+                        f"snapshot {i} uncertainty_c must be a number, "
+                        "not a boolean")
+                try:
+                    unc = float(u)
+                except (TypeError, ValueError):
+                    raise ValueError(
+                        f"snapshot {i} uncertainty_c {u!r} is not a number")
+                if not math.isfinite(unc) or unc < 0:
+                    raise ValueError(
+                        f"snapshot {i} uncertainty_c {unc!r} is not "
+                        "a finite >= 0 value")
+        else:
+            fair, unc = _read_fair(args)
+        mkt_bid, mkt_ask = s.get("bid_c"), s.get("ask_c")
+        # Synthetic clock: poll i is i * poll_sec seconds in (the
+        # quoter owns the age/window clocks — no caller timer state).
+        events, halt, placed = q.step(
+            fair, unc, mkt_bid, mkt_ask, args.side,
+            i * args.poll_sec, args.max_paper_loss_c,
+            trades_c=s.get("trades_c"))
+        if halt:
+            halted = True
+            events.append("halted")
+        paper_pnl = (q.paper_pnl_c(q.last_mark)
+                     if q.last_mark is not None else None)
+        row = _row_base(args, fair, mkt_bid, mkt_ask, q, events,
+                        paper_pnl, synthetic=True, poll=i)
+        _emit_row(OUT_SYNTHETIC, row)
+        n_rows += 1
+    print(f"synthetic replay done: {n_rows} polls, position "
+          f"{q.position}, paper P&L "
+          f"{(f'{paper_pnl:.2f}c' if paper_pnl is not None else 'n/a')}, "
+          f"{len(q.fills)} fills -> {OUT_SYNTHETIC}")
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
+          q.cancel_reason(50.0, 52.0, 0.0, 0.0) == "fair_move")
+    check("fair move < 2c does not cancel",
+          q.cancel_reason(50.0, 51.5, 0.0, 0.0) is None)
+    # 8. Re-peg timer at 15 min of quote age.
+    check("15-min timer cancels",
+          q.cancel_reason(50.0, 50.0, 15.0, 0.0) == "repeg_timer")
+    # 9. Max lifetime at 120 min of REVIEW-WINDOW age beats the other
+    # reasons (window clock, not quote age — see check 36).
+    check("max lifetime cancels",
+          q.cancel_reason(50.0, 52.0, 0.0, 120.0) == "max_lifetime")
+    # 10. Fill: market ask strictly through our bid fills the buy.
+    q2 = PaperQuoter(quote_size=2)
+    fills = q2.check_fills(30.0, 36.0, 29.0, 29.5)
+    check("ask through bid fills the buy",
+          len(fills) == 1 and fills[0]["side"] == "buy"
+          and q2.position == 2 and q2.cash_c == -60.0)
+    # 11. At-the-touch (ask == bid) does NOT fill — queue-dependent.
+    q3 = PaperQuoter(quote_size=2)
+    check("at-the-touch does not fill",
+          q3.check_fills(30.0, 36.0, 29.0, 30.0) == []
+          and q3.position == 0)
+    # 12. No fill while the touch stays away.
+    check("no fill while touch stays away",
+          q3.check_fills(30.0, 36.0, 29.0, 31.0) == [])
+    # 13. Sell fill: market bid strictly through our ask.
+    fills = q3.check_fills(30.0, 36.0, 36.5, 37.0)
+    check("bid through ask fills the sell",
+          len(fills) == 1 and fills[0]["side"] == "sell"
+          and q3.position == -2 and q3.cash_c == 72.0)
+    # 14. P&L marks the position at the mid.
+    check("paper P&L marks at mid",
+          q3.paper_pnl_c(35.0) == round(72.0 - 2 * 35.0, 2))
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
+    q6.our_bid, q6.our_ask, q6.placed_fair = 30, 36, 33.0
+    fills = q6.check_fills(30, 36, 37.0, None)
+    check("one-sided book (no ask) still fills the sell",
+          len(fills) == 1 and fills[0]["side"] == "sell"
+          and q6.position == -2)
+    q7 = PaperQuoter(quote_size=2)
+    q7.our_bid, q7.our_ask, q7.placed_fair = 30, 36, 33.0
+    fills = q7.check_fills(30, 36, None, 29.0)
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
+    # fill is full size.
+    q10 = PaperQuoter(quote_size=2, soft_cap=3, hard_cap=3)
+    q10.position = 2
+    f = q10._fill("buy", 50)
+    check("increasing fill clamped to the hard cap (2 -> 3, not 4)",
+          f is not None and f["count"] == 1 and q10.position == 3)
+    f = q10._fill("sell", 50)
+    check("reducing fill is full size (3 -> 1)",
+          f is not None and f["count"] == 2 and q10.position == 1)
+    # 22. Preset parsing accepts --preset=NAME and --preset NAME.
+    check("preset=H-097 parses (equals form)",
+          _preset_defaults(["--preset=H-097"]).get("side") == "sell"
+          and _preset_defaults(["--preset=H-097"]).get("poll_sec") == 300)
+    check("preset H-097 parses (space form)",
+          _preset_defaults(["--preset", "H-097"]).get("side") == "sell")
+    check("no preset gives no defaults",
+          _preset_defaults([]) == {})
+    # 23. Fair validation: missing, corrupt, out-of-range, stale.
+    import tempfile
+    from pathlib import Path as _Path
+    with tempfile.TemporaryDirectory() as td:
+        _files = {
+            "corrupt": ("{not json", 3600.0),
+            "out-of-range": (json.dumps({"fair_c": 150}), 3600.0),
+            "stale": (json.dumps({"fair_c": 50}), 0.0),
+        }
+        _cases = [("missing fair",
+                   argparse.Namespace(fair_file=None, fair_cents=None,
+                                      fair_uncertainty_c=5.0,
+                                      max_fair_age_sec=3600.0))]
+        for _label, (_content, _max_age) in _files.items():
+            _p = _Path(td) / f"{_label}.json"
+            _p.write_text(_content)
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
+    # 24. Maker fee is deducted per fill (Kalshi-style ceil).
+    q11 = PaperQuoter(quote_size=2, maker_fee_coeff=0.07)
+    f = q11._fill("buy", 50)
+    check("maker fee deducted (ceil 3.5c -> 4c)",
+          f is not None and f["fee_c"] == 4 and q11.cash_c == -104.0)
+    # 25. One-sided book still trips the paper-loss kill switch.
+    q12 = PaperQuoter()
+    q12.position = -2
+    q12.cash_c = 33.0
+    ev, halt, placed = q12.step(50.0, 5.0, 99, None, "both",
+                                0.0, 100.0)
+    check("one-sided deep-ITM book trips the loss cap",
+          halt and "cancel_all:paper_loss_cap" in ev)
+    # 26. A failed fair read skips quoting but still checks fills.
+    q13 = PaperQuoter()
+    q13.our_bid, q13.our_ask, q13.placed_fair = 30, 36, 33.0
+    ev, halt, placed = q13.step(None, 5.0, 29.0, 29.5, "both",
+                                0.0, 1000.0)
+    check("fair=None still fills the buy, places nothing",
+          any(e.startswith("fill:buy") for e in ev)
+          and q13.position == 2 and not placed and not halt)
+    # 27. A failed fair read with working quotes and no fill cancels
+    # them (a dead fair feed must not leave quotes exposed).
+    q14 = PaperQuoter()
+    q14.our_bid, q14.our_ask, q14.placed_fair = 30, 36, 33.0
+    ev, halt, placed = q14.step(None, 5.0, 29.0, 37.0, "both",
+                                0.0, 1000.0)
+    check("fair=None cancels working quotes (fair_unavailable)",
+          "cancel:fair_unavailable" in ev
+          and q14.our_bid is None and q14.our_ask is None
+          and not halt and not placed)
+    # 28. A trade print strictly through the ask fills it even when
+    # the BBO shows no cross (sweep between polls, book moved on).
+    q15 = PaperQuoter(quote_size=2)
+    q15.our_bid, q15.our_ask, q15.placed_fair = 48, 77, 75.0
+    ev, halt, placed = q15.step(75.0, 5.0, 76, 84, "both",
+                                0.0, 1000.0, trades_c=[80.0])
+    check("trade print through ask fills the sell (BBO shows nothing)",
+          any(e.startswith("fill:sell@77") for e in ev)
+          and q15.position == -2)
+    # 29. A trade print exactly at the quote price does NOT fill.
+    q16 = PaperQuoter(quote_size=2)
+    q16.our_bid, q16.our_ask, q16.placed_fair = 48, 77, 75.0
+    ev, halt, placed = q16.step(75.0, 5.0, 76, 84, "both",
+                                0.0, 1000.0, trades_c=[77.0])
+    check("trade print at the touch does not fill",
+          not any(e.startswith("fill:") for e in ev)
+          and q16.position == 0)
+    # 30. Decimal fee: an exact 7.0c fee stays 7c (float ceils to 8c).
+    q17 = PaperQuoter(quote_size=4, maker_fee_coeff=0.07)
+    f = q17._fill("buy", 50)
+    check("maker fee exact 7c is not ceiled to 8c by float dust",
+          f is not None and f["fee_c"] == 7)
+    q18 = PaperQuoter(quote_size=16, hard_cap=20, maker_fee_coeff=0.0175)
+    f = q18._fill("buy", 50)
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
+    f = q27._fill("sell", 50)
+    check("opening sell clamped to hard cap 1 (0 -> -1, not -2)",
+          f is not None and f["count"] == 1 and q27.position == -1)
+    q28 = PaperQuoter(quote_size=2, soft_cap=0, hard_cap=0)
+    check("hard_cap 0 fills nothing",
+          q28._fill("sell", 50) is None and q28.position == 0)
+    q29 = PaperQuoter(quote_size=6, soft_cap=3, hard_cap=5)
+    q29.position = 4
+    f = q29._fill("buy", 50)
+    check("increasing buy clamped at the cap (4 -> 5, not 10)",
+          f is not None and f["count"] == 1 and q29.position == 5)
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
+    fills = q32.check_fills(30, 36, 28.0, 29.0, trades_c=[40.0])
+    check("BBO buy + trade sell fills both legs (net flat, +12c)",
+          len(fills) == 2 and q32.position == 0
+          and q32.cash_c == 12.0)
+    q33 = PaperQuoter(quote_size=2)
+    fills = q33.check_fills(30, 36, 31.0, 35.0, trades_c=[25.0, 40.0])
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
+    check("exact at-the-touch BBO does not fill",
+          q34.check_fills(44, 50, 28.0, 44.0) == []
+          and q34.position == 0)
+
+    class _StubTrades:
+        def _request(self, method, path, params=None, body=None):
+            return {"trades": [
+                {"yes_price_dollars": "0.29",
+                 "created_time": "2026-11-21T10:00:00Z"},
+                {"no_price_dollars": "0.71",
+                 "created_time": "2026-11-21T10:01:00Z"}]}
+    _px, _latest = recent_trade_prices(
+        _StubTrades(), "X",
+        datetime(2026, 11, 21, 9, 0, tzinfo=timezone.utc))
+    check("Decimal trade parse: 0.29 YES / 0.71 NO -> [29.0, 29.0]",
+          _px == [29.0, 29.0]
+          and _latest == datetime(2026, 11, 21, 10, 1,
+                                  tzinfo=timezone.utc))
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
+    # .123456789) parse, and trade pagination follows the cursor.
+    check("_parse_ts .12Z -> 120000 us",
+          _parse_ts("2026-11-21T10:00:00.12Z")
+          == datetime(2026, 11, 21, 10, 0, 0, 120000,
+                      tzinfo=timezone.utc))
+    check("_parse_ts .12345Z -> 123450 us",
+          _parse_ts("2026-11-21T10:00:00.12345Z")
+          == datetime(2026, 11, 21, 10, 0, 0, 123450,
+                      tzinfo=timezone.utc))
+    check("_parse_ts .123456789Z truncates to 123456 us",
+          _parse_ts("2026-11-21T10:00:00.123456789Z")
+          == datetime(2026, 11, 21, 10, 0, 0, 123456,
+                      tzinfo=timezone.utc))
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
+    _px, _latest = recent_trade_prices(
+        _stub, "X", datetime(2026, 11, 21, 9, 30, tzinfo=timezone.utc))
+    check("paged trades follow cursor, oldest-first, all 3 prints",
+          _px == [20.0, 21.0, 22.0] and _stub.calls == 2
+          and _latest == datetime(2026, 11, 21, 10, 2,
+                                  tzinfo=timezone.utc))
+    _stub2 = _StubPagedTrades()
+    _px, _latest = recent_trade_prices(
+        _stub2, "X", datetime(2026, 11, 21, 10, 0, tzinfo=timezone.utc))
+    check("pagination stops once a page's oldest print is <= since",
+          _px == [21.0, 22.0] and _stub2.calls == 2)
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
+    # 48. Round-4 M6/M2: on the final poll no fresh quotes are placed
+    # and the lifetime is suppressed (the session is ending anyway).
+    q41 = PaperQuoter(max_age_min=1000.0, max_lifetime_min=120.0)
+    q41.step(50.0, 5.0, 48, 52, "both", 0.0, 1000.0)
+    ev, halt, placed = q41.step(50.0, 5.0, 48, 52, "both",
+                                7200.0, 1000.0, final_poll=True)
+    check("final poll suppresses max_lifetime, quotes still working",
+          not halt and q41.our_bid == 48 and q41.our_ask == 52
+          and "cancel:max_lifetime" not in ev)
+    q42 = PaperQuoter()
+    ev, halt, placed = q42.step(50.0, 5.0, 48, 52, "both",
+                                0.0, 1000.0, final_poll=True)
+    check("final poll places no fresh quotes",
+          not placed and q42.our_bid is None and q42.our_ask is None
+          and not halt)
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
+    if not 0 <= a.soft_cap <= a.hard_cap:
+        ap.error("--soft-cap must satisfy 0 <= soft_cap <= hard_cap")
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
+    if a.max_paper_loss_c <= 0 or a.maker_fee_coeff < 0:
+        ap.error("--max-paper-loss-c must be > 0, --maker-fee-coeff >= 0")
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
+    if a.ticker is None:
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

1. **`final_poll` fires one full poll interval early on virtually every multi-poll run, suppressing quoting and `max_lifetime` during the last interval (`run_live`, lines 848-856, 892-895)**
   ```python
        remaining_before = (args.duration_min * 60.0 - (now_sec - t0))
        ...
        final_poll = polls > 0 and remaining_before < args.poll_sec
   ...
        remaining = args.duration_min * 60.0 - (time.monotonic() - t0)
        if remaining <= 0:
            break
        time.sleep(min(args.poll_sec, remaining))
   ```
   Each poll incurs positive fetch latency on top of `time.sleep(poll_sec)`. Whenever `duration_min * 60` is a multiple of `poll_sec` (e.g. `--preset H-097`: `240m / 300s`, or default `30m / 60s`) — and in general whenever the penultimate poll lands with `0 < remaining_before < poll_sec` — `final_poll` evaluates to `True` on the **penultimate** poll (~290s left in H-097; ~55s left in defaults), after which the loop still sleeps `remaining` and runs one more poll:
   - Any quote canceled on that penultimate poll (`fill`, `fair_move`, `repeg_timer`) or newly uncrossed side is blocked from (re-)placing (`and not final_poll`) for the entire final interval.
   - If `max_lifetime_min` expires on that penultimate poll (e.g. `max_lifetime_min=235` in a `240m` run), `suppress_lifetime=final_poll` suppresses `cancel:max_lifetime`, leaving the expired quote resting across the final interval where it can still fill on the last poll.
   - Fix: `final_poll = polls > 0 and remaining_before <= 0` (and break after logging when `final_poll` or `remaining <= 0`).

2. **`max_lifetime` is skipped if no quote is resting on the poll the review window expires, allowing fresh quotes and fills *after* `max_lifetime_min` (`PaperQuoter.step`, lines 643-662, 679)**
   ```python
        if ((self.our_bid is not None or self.our_ask is not None)
                and self.placed_fair is not None and not halt):
            if fair_c is None:
                if window_min >= self.max_lifetime_min \
                        and not final_poll:
   ...
        if not halt and fair_c is not None and not final_poll:
   ```
   `self.window_ts` intentionally survives transient unquoted polls (`cancel:fair_unavailable`, `book_ok=False`, or cancel followed by a crossed book). However, Step 3 gates the `max_lifetime` check on `(self.our_bid is not None or self.our_ask is not None)`. If quotes were cleared at minute 115 of a 120-minute window (`fair=None` or crossed) and the feed recovers / uncrosses at minute 120 (`window_min >= max_lifetime_min`), Step 3 is skipped, `halt` stays `False`, and Step 4 places fresh quotes *past* `max_lifetime_min` that can fill on the next poll. Likewise, if `fair_c` went `None` before expiry and stays `None` across expiry, `max_lifetime` never halts the session. Check `self.window_ts is not None and window_min >= self.max_lifetime_min and not final_poll` regardless of whether a quote is currently resting.

3. **Broken mark-to-market and `paper_loss_cap` on one-sided/empty/swept books and when holding inventory without resting quotes (`observe_mark`, lines 545-562; `run_live`, lines 834-844)**
   Three bugs on the P&L / kill-switch path:
   - **(a) Stub side false-trips `paper_loss_cap` on the very next quiet poll when `last_mid is None` (`observe_mark`, lines 547-553):**
     ```python
        elif mkt_bid_c is not None or mkt_ask_c is not None:
            single = (mkt_bid_c if mkt_bid_c is not None else mkt_ask_c)
            lone_bid = mkt_bid_c is not None
            if self.last_mid is None:
                mark = (last_trade if last_trade is not None else single)
     ```
     `self.last_mid` is only set by a two-sided book. On a thin strike with a persistent stub (`None / 99`), Poll `k` with `trades_c=[30.0]` marks at `30.0` (selftest #41) while leaving `self.last_mid = None`. On Poll `k+1` with no new prints (`trades_c=[]`) and the same `None / 99` book, `last_trade` is `None` and `self.last_mid` is still `None`, so `mark` snaps to `99`, corrupting `paper_pnl_c` and false-tripping `cancel_all:paper_loss_cap` (calling `q35.step(50.0, 5.0, None, 99, "both", 60.0, 100.0, trades_c=[])` right after selftest #41 halts immediately). Similarly, after a sweep from mid `75` to trade `95` (selftest #42), `self.last_mid` stays `75`, so a later real lone ask at `85` is rejected as stub dust (`85 > 75`). Update the reference price when marking to `last_trade`.
   - **(b) Empty book after a sweep ignores `trades_c` (`observe_mark`, lines 547-558):**
     ```python
        if mkt_bid_c is not None and mkt_ask_c is not None:
            ...
        elif mkt_bid_c is not None or mkt_ask_c is not None:
            ...
     ```
     If a sweep clears the resting side leaving `mkt_bid_c is None and mkt_ask_c is None` while `trades_c` has the sweep prints that just filled our quote, neither branch runs: `observe_mark` returns `None` instead of `last_trade`, leaving `last_mark` stale/`None` and skipping `paper_loss_cap`. Add `elif last_trade is not None: mark = last_trade`.
   - **(c) `run_live` stops fetching `trades_c` when no quotes are resting, even with open inventory (`run_live`, lines 834-835):**
     ```python
        trades_c = []
        if q.our_bid is not None or q.our_ask is not None:
     ```
     In `--preset H-097` (`--side sell`), 2 fills bring `position` to `-4` (`|-4| > soft_cap = 3`), where `step()` stops quoting (`no_quote:side_filtered`); the same happens at `hard_cap`, `fair_unavailable`, or crossed quotes. With no resting quotes, `run_live` never fetches `recent_trade_prices`, so on a swept/stub book `observe_mark` gets `trades_c=[]`, `paper_pnl_c` freezes at the pre-sweep mid, and `paper_loss_cap` cannot fire at maximum inventory risk. Fetch prints whenever `q.position != 0` as well (while keeping fill checks gated on post-placement prints).

4. **Late-side placement can self-cross our own resting quote (`our_bid >= our_ask`) (`PaperQuoter.step`, lines 697-713)**
   ```python
                if self.our_bid is None and bid is not None:
                    if mkt_ask_c is not None and bid >= mkt_ask_c:
                        events.append("no_quote:crossed_bid")
                        crossed = True
                    ...
                    else:
                        self.our_bid = bid
   ```
   Paper quotes are not reflected in `mkt_bid_c` / `mkt_ask_c`. Whenever `fair_move_cancel_c > 2 * min_half_spread_c` (valid CLI args, e.g. `--min-half-spread-c 0.5` with default `--fair-move-cancel-c 2.0`, or `--fair-move-cancel-c 5.0` with default `--min-half-spread-c 2.0`), Poll 0 can rest `our_ask` while `bid` is crossed, and Poll 1 (after a sub-threshold fair move and live book shift) can place `self.our_bid >= self.our_ask` alongside the still-resting ask — an impossible book state on Kalshi that produces negative-spread whipsaw fills in `check_fills`. Guard `bid < self.our_ask` and `ask > self.our_bid` (or re-peg both sides).

---

### 2. MINORs

1. **Uncaught `decimal.InvalidOperation` / payload errors in `recent_trade_prices` (`lines 274-283`, `840-841`):** `Decimal(str(...))` raises `decimal.InvalidOperation` (an `ArithmeticError`, not `TypeError`/`ValueError`), and `run_live` calls `recent_trade_prices` outside `try/except`. Catch `InvalidOperation` (or wrap `recent_trade_prices` in `run_live` like `orderbook_bbo`) so a bad trade record cannot abort a live run.
2. **`Decimal(price_c)` without `str()` in `_fill` (`line 480`):** Safe when `price_c` is an `int` from `quotes()`, but if `_fill` / `check_fills` is called with a non-dyadic `float` `price_c`, `Decimal(price_c)` reintroduces binary float dust. Use `Decimal(str(price_c))`.
3. **Widening `uncertainty_c` in `--fair-file` does not cancel narrow working quotes (`lines 496-515`, `768-773`):** `_read_fair` reads dynamic `uncertainty_c` so the producer can widen spreads during volatility, but `cancel_reason` only checks `fair_c - placed_fair_c`, leaving narrow quotes exposed for up to `max_age_min` (15m) if uncertainty spikes without fair moving.
4. **`PRESETS["H-097"]` leaves `--max-fair-age-sec` at 3600s (`lines 154-158`, `1586`):** Quoting BTC tail strikes (`KXBTCD`) for up to an hour off a dead Deribit fair file is likely far too permissive for H-097; set a tighter `max_fair_age_sec` in the preset.
5. **Host wall clock vs. Kalshi server clock in `trades_since` (`lines 840-843`, `876-880`):** Setting `trades_since = max(trades_since, datetime.now(timezone.utc))` on `placed` mixes host clock with Kalshi `created_time`. Host lag admits pre-placement prints on fresh placement; host lead overwrites server `latest_ts` on every 15-min re-peg (and on late-side placement, blinds the already-resting other side for the clock-skew duration).

---

### 2b. PONYTAIL Pass

1. **Unused import (`line 132`):** `timedelta` in `from datetime import datetime, timedelta, timezone` is unused — delete it.
2. **Unreachable branches (`lines 701-702`, `709-710`):** `elif bid_size is not None and bid_size <= 0: pass` and `elif ask_size is not None and ask_size <= 0: pass` cannot execute (`quotes()` returns `(None, None)` when `|position| >= hard_cap` and `main` enforces `quote_size > 0`). Delete both.
3. **Unused unpacked variable (`line 963`):** `placed` in `events, halt, placed = q.step(...)` inside `run_synthetic` is unused — replace with `_`.
4. **Duplicated fair/uncertainty validation (`lines 763-786` vs. `924-958`):** `run_synthetic` copy-pastes 35 lines of bool/float/isfinite/range validation from `_read_fair`. Collapse both sites into a single ~12-line `_validate_fair(fair_raw, unc_raw, default_unc)` helper.
5. **Post-loop `session_end` duplicate row + `suppress_lifetime` (`lines 496-509`, `646-662`, `896-905`):** On the final poll, `run_live` suppresses `max_lifetime`, logs a row with quotes still working, breaks, and 0ms later logs a second row with identical book/fair values just to emit `["cancel:session_end"]`. Having `step(..., final_poll=True)` cancel remaining working quotes with `"cancel:session_end"` directly (after fills and loss-cap) deletes `suppress_lifetime` from `cancel_reason`, deletes lines 896-905, and emits one final row instead of two.
6. **In-module unit suite & PR-history comments (`lines 979-1363`, passim):** 385 lines of `selftest()` live inside the production module, and ~25 comments narrate review-round tags (`round-4 B1..B6`, `M1..M6`, `PONYTAIL 1`). Move unit tests to `tests/test_maker_quote.py` (with `--selftest` calling `pytest`/it if CLI compat is needed) and trim review-archaeology comments to the invariant itself.
7. **Duplicated client & orderbook parser (`lines 161-209`):** `read_only_client()` and `orderbook_bbo()` re-implement `live_trade.client()` and `hypothesis_reads.book()` solely because `hypothesis_reads` imports `live_trade`. Moving read-only book parsing into `kalshi_client` (or decoupling `hypothesis_reads` from `live_trade`) eliminates maintaining two `orderbook_fp` parsers.

---

### 3. Cannot Judge From the Diff Alone

1. **`kalshi_client.KalshiClient` contract:** Cannot verify `c.base` URL format (`line 171` hardcodes `"elections.kalshi" not in c.base`, which will fail if prod uses `api.kalshi.com`), `c.get_orderbook(ticker, depth=10)`, or private `c._request` retry/timeout semantics.
2. **Kalshi `/trade-api/v2/markets/trades` schema across series:** `recent_trade_prices` only reads `yes_price_dollars` / `no_price_dollars` (`lines 275-279`); cannot verify without `scanner/scan.py` / API responses that all target series populate those fields rather than integer cent fields.
3. **`scanner/quoting.md` and `hypotheses.md` alignment:** Cannot verify that `PRESETS["H-097"]` (`maker_fee_coeff=0.0` on `KXBTCD`, `--side sell` suppressing reducing buys once `position = -4`, `poll_sec=300`, `fair_move_cancel_c=2.0`) and default spread/cap parameters match the written quoting plan.
4. **Fair-file writer behavior:** `_read_fair` assumes the external producer writes `--fair-file` via atomic rename; in-place truncation will cause intermittent `cancel:fair_unavailable` cancellations.

VERDICT: BLOCKER

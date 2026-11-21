# Code review — revamp-4e-maker-quote-v4 (2026-11-21)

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
index 0000000..29ea19e
--- /dev/null
+++ b/scanner/maker_quote.py
@@ -0,0 +1,1255 @@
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
+  fill's size is clamped so |pos| never exceeds hard_cap: buy at most
+  hard_cap - position, sell at most hard_cap + position (an opening
+  sell from 0 is clamped too — it is not a reducing fill). Quote size
+  per order is --quote-size.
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
+  15-min re-peg timer would make a 4h lifetime unreachable. The
+  kill-switch file appears; or hypothetical paper loss exceeds
+  --max-paper-loss-c (default 1000c = the $10/day kill, paper form).
+  The loss mark is the mid on a two-sided book; a lone side marks
+  only when it is adverse price discovery (lone bid >= last mid, lone
+  ask <= last mid) — a lone ask above the last mid / lone bid below
+  it is stub dust and is ignored. A failed --fair-file read cancels
+  any working quotes that poll (cancel:fair_unavailable — a dead fair
+  feed must not leave quotes exposed, and age/lifetime cancels cannot
+  fire without a fair to compare against); fills + kill switch still
+  run.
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
+(a JSON file {"fair_c": ...} re-read every poll, so the hypothesis job
+can feed a live fair — e.g. the Deribit 25-delta-implied fair for H-097).
+The harness never invents a fair.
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
+from datetime import datetime, timezone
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
+# (BTC drift shows up as a fair move); cancel unfilled after 4h.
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
+    ob = c.get_orderbook(ticker, depth=10).get("orderbook_fp", {})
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
+    """ISO timestamp (Kalshi created_time, '...Z' form) -> aware datetime."""
+    return datetime.fromisoformat(str(s).replace("Z", "+00:00"))
+
+
+def recent_trade_prices(c, ticker, since, limit=1000):
+    """YES prices (float cents, oldest first) of trades after `since`.
+
+    GET /trade-api/v2/markets/trades — the endpoint scanner/scan.py
+    already uses. A trade's YES price is yes_price_dollars, or
+    1 - no_price_dollars when only the NO leg is reported. Prices are
+    parsed with Decimal (see orderbook_bbo). Returns [] on any
+    fetch/parse failure (trade prints are a fill-detection aid, never
+    a reason to kill the run). limit is 1000 so an active 300s poll
+    does not silently drop earlier through-prints; no min_ts param is
+    passed (unverified on this endpoint — an unknown param could 400
+    and empty the prints entirely).
+    """
+    try:
+        tr = c._request("GET", "/trade-api/v2/markets/trades",
+                        params={"ticker": ticker, "limit": limit})
+    except Exception as e:  # noqa: BLE001 - trades are best-effort
+        print(f"  !! trades fetch failed: {e}", file=sys.stderr)
+        return []
+    out = []
+    for t in reversed(tr.get("trades", []) or []):
+        try:
+            ts = _parse_ts(t.get("created_time"))
+            if ts <= since:
+                continue
+            if t.get("yes_price_dollars") is not None:
+                px = float(Decimal(str(t["yes_price_dollars"])) * 100)
+            elif t.get("no_price_dollars") is not None:
+                px = float((Decimal(1)
+                            - Decimal(str(t["no_price_dollars"]))) * 100)
+            else:
+                continue
+        except (TypeError, ValueError):
+            continue
+        out.append(px)
+    return out
+
+
+class PaperQuoter:
+    """Pure quoting engine: no I/O, no clock except the ages passed in.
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
+        # Working-quote state, owned by step(): the quote prices, the
+        # fair they were placed at (for the fair-move cancel), the last
+        # two-sided mid (a lone side is judged against it, so stub dust
+        # cannot false-trip the loss cap), and the last valid mark
+        # (retained across empty-book polls so a transient fetch
+        # failure never wipes end-of-session P&L reporting).
+        self.our_bid = None
+        self.our_ask = None
+        self.placed_fair = None
+        self.last_mid = None
+        self.last_mark = None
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
+        order."""
+        out = []
+        buy_filled = sell_filled = False
+        if (our_bid_c is not None and mkt_ask_c is not None
+                and mkt_ask_c < our_bid_c):
+            f = self._fill("buy", our_bid_c)
+            if f is not None:
+                out.append(f)
+                buy_filled = True
+        if (our_ask_c is not None and mkt_bid_c is not None
+                and mkt_bid_c > our_ask_c):
+            f = self._fill("sell", our_ask_c)
+            if f is not None:
+                out.append(f)
+                sell_filled = True
+        if trades_c:
+            for px in trades_c:
+                if not buy_filled and our_bid_c is not None \
+                        and px < our_bid_c:
+                    f = self._fill("buy", our_bid_c)
+                    if f is not None:
+                        out.append(f)
+                        buy_filled = True
+                elif not sell_filled and our_ask_c is not None \
+                        and px > our_ask_c:
+                    f = self._fill("sell", our_ask_c)
+                    if f is not None:
+                        out.append(f)
+                        sell_filled = True
+                if buy_filled and sell_filled:
+                    break
+        return out
+
+    def _fill(self, side, price_c):
+        # Clamp so |position| never exceeds the hard cap. A fill's size
+        # is bounded by the room to the cap on the side it moves
+        # toward: buy at most hard_cap - position, sell at most
+        # hard_cap + position. At position 0 a sell is an OPENING trade
+        # (not reducing), so it is clamped too; a zero-crossing fill is
+        # bounded the same way. A clamped size of 0 means no fill.
+        n = min(self.quote_size,
+                self.hard_cap - self.position if side == "buy"
+                else self.hard_cap + self.position)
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
+    def cancel_reason(self, placed_fair_c, fair_c, age_min, window_min):
+        """First applicable stale-quote cancel reason, or None.
+
+        Lifetime is measured on the review-window clock (window_min:
+        time since quotes were first placed, reset by a fill), NOT on
+        quote age — the 15-min re-peg timer re-places every 15 min, so
+        measuring lifetime from placement would make it unreachable.
+        """
+        if window_min >= self.max_lifetime_min:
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
+    def observe_mark(self, mkt_bid_c, mkt_ask_c):
+        """Mark for a book print; updates last_mid / last_mark.
+
+        Two-sided book: the mid. A lone side marks only when it is
+        adverse price discovery — a lone bid >= last mid, or a lone ask
+        <= last mid (or any lone side before any mid has been seen).
+        A lone bid below the last mid / lone ask above it is stub dust
+        left after the other side vanished, not a market, and is
+        ignored. last_mark is retained across empty-book polls so a
+        transient fetch failure never wipes P&L reporting.
+        Returns the mark, or None when this print carries no usable
+        mark.
+        """
+        mark = None
+        if mkt_bid_c is not None and mkt_ask_c is not None:
+            mark = (mkt_bid_c + mkt_ask_c) / 2
+            self.last_mid = mark
+        elif mkt_bid_c is not None or mkt_ask_c is not None:
+            single = (mkt_bid_c if mkt_bid_c is not None else mkt_ask_c)
+            lone_bid = mkt_bid_c is not None
+            if self.last_mid is None \
+                    or (single >= self.last_mid if lone_bid
+                        else single <= self.last_mid):
+                mark = single
+        if mark is not None:
+            self.last_mark = mark
+        return mark
+
+    def step(self, fair_c, uncertainty_c, mkt_bid_c, mkt_ask_c, side,
+             age_min, window_min, max_paper_loss_c, trades_c=None,
+             book_ok=True):
+        """One poll transition (the single state machine for run_live,
+        run_synthetic, and the selftest — PONYTAIL 1). Updates
+        self.our_bid / self.our_ask / self.placed_fair. Returns
+        (events, halt, placed): `placed` is True when quotes were
+        (re-)placed this poll (the caller resets its age timer then).
+
+        age_min is minutes since the working quote was (re-)placed
+        (re-peg / fair-move clock); window_min is minutes since the
+        review window started (first placement, reset by a fill —
+        the max_lifetime clock). The two must stay separate: the
+        re-peg timer re-places every max_age_min, so a lifetime
+        measured from placement would never fire.
+
+        fair_c may be None (the fair read failed): fills and the
+        paper-loss kill switch still run (they need only the book),
+        but working quotes are CANCELLED (cancel:fair_unavailable) —
+        a dead fair feed must not leave quotes exposed, and the
+        age/lifetime cancels cannot fire without a fair to compare
+        against. A poll with no fair never invents quotes.
+
+        book_ok=False means the orderbook fetch itself failed (not an
+        empty book): placement is skipped that poll, so a quote is
+        never placed blind past a crossed touch the fetch would have
+        shown. Fills and the kill switch still run on whatever book
+        data exists (both None on a failed fetch, so they no-op).
+        """
+        events = []
+        halt = False
+        placed = False
+        # 1. Fills (None-safe per side — check_fills guards each side,
+        # so a one-sided book still fills the side that traded through
+        # and still trips the kill switch below). Trade prints fill
+        # quotes the BBO missed (see check_fills).
+        fills = self.check_fills(self.our_bid, self.our_ask,
+                                 mkt_bid_c, mkt_ask_c, trades_c)
+        events += [f"fill:{f['side']}@{f['price_c']}x{f['count']}"
+                   for f in fills]
+        if fills:
+            self.our_bid = self.our_ask = None
+            self.placed_fair = None
+        # 2. Paper-loss kill switch, marked via observe_mark (mid on a
+        # two-sided book; a lone side only when it is adverse price
+        # discovery, never stub dust).
+        mark = self.observe_mark(mkt_bid_c, mkt_ask_c)
+        if mark is not None \
+                and self.paper_pnl_c(mark) <= -max_paper_loss_c:
+            events.append("cancel_all:paper_loss_cap")
+            self.our_bid = self.our_ask = None
+            self.placed_fair = None
+            halt = True
+        # 3. Stale-quote cancel (fair move / re-peg timer / lifetime).
+        # max_lifetime HALTS the session: the quote's review window is
+        # over, and re-placing on the same poll would turn "cancel
+        # unfilled after 4h" into a 1-poll re-peg forever.
+        if ((self.our_bid is not None or self.our_ask is not None)
+                and self.placed_fair is not None and not halt):
+            if fair_c is None:
+                events.append("cancel:fair_unavailable")
+                self.our_bid = self.our_ask = None
+                self.placed_fair = None
+            else:
+                reason = self.cancel_reason(self.placed_fair, fair_c,
+                                            age_min, window_min)
+                if reason:
+                    events.append(f"cancel:{reason}")
+                    self.our_bid = self.our_ask = None
+                    self.placed_fair = None
+                    if reason == "max_lifetime":
+                        halt = True
+        # 4. (Re-)place when nothing is working. A quote that would
+        # cross the touch (our_bid >= mkt_ask, our_ask <= mkt_bid) is
+        # REJECTED, not placed: a post_only maker order there is
+        # rejected outright, and without post_only it would execute
+        # immediately as a taker — neither is a maker quote, and
+        # logging it as one would fabricate a fill at the crossed
+        # price on the next poll.
+        if self.our_bid is None and self.our_ask is None and not halt \
+                and fair_c is not None:
+            if not book_ok:
+                events.append("no_quote:book_unavailable")
+            else:
+                raw_bid, raw_ask = self.quotes(fair_c, uncertainty_c)
+                bid, ask = raw_bid, raw_ask
+                if side == "buy":
+                    ask = None
+                elif side == "sell":
+                    bid = None
+                crossed = False
+                if bid is not None and mkt_ask_c is not None \
+                        and bid >= mkt_ask_c:
+                    events.append("no_quote:crossed_bid")
+                    bid = None
+                    crossed = True
+                if ask is not None and mkt_bid_c is not None \
+                        and ask <= mkt_bid_c:
+                    events.append("no_quote:crossed_ask")
+                    ask = None
+                    crossed = True
+                self.our_bid, self.our_ask = bid, ask
+                if bid is not None or ask is not None:
+                    self.placed_fair = fair_c
+                    placed = True
+                elif raw_bid is None and raw_ask is None:
+                    # quotes() itself returned nothing.
+                    if abs(self.position) >= self.hard_cap:
+                        events.append("no_quote:inventory_cap")
+                    else:
+                        events.append("no_quote:out_of_range")
+                elif not crossed:
+                    # A side existed but --side filtered it out (e.g.
+                    # sell-only while short, where only the buy side
+                    # reduces inventory).
+                    events.append("no_quote:side_filtered")
+        return events, halt, placed
+
+
+def _read_fair(args):
+    """Fair value in YES cents, validated (finite, 0..100).
+
+    --fair-file is re-read every poll; a non-atomic truncate-and-write
+    by the fair producer raises JSONDecodeError (the caller catches it
+    per poll — a failed fair read cancels working quotes that poll, it
+    never kills a multi-hour run). A fair file older than
+    --max-fair-age-sec is stale (the feed died) and raises too.
+    --fair-cents is a single CLI value, no staleness check.
+    """
+    if args.fair_file:
+        path = Path(args.fair_file)
+        try:
+            raw = json.loads(path.read_text())
+            age = time.time() - path.stat().st_mtime
+        except (OSError, json.JSONDecodeError) as e:
+            raise ValueError(f"cannot read fair file {path}: {e}")
+        try:
+            fair = float(raw["fair_c"])
+        except (KeyError, TypeError, ValueError) as e:
+            raise ValueError(f"fair file {path} has no numeric fair_c: {e}")
+        if age > args.max_fair_age_sec:
+            raise ValueError(f"fair file {path} is stale "
+                             f"({age:.0f}s > {args.max_fair_age_sec}s)")
+    else:
+        fair = args.fair_cents
+    if fair is None or not math.isfinite(fair) or not 0.0 <= fair <= 100.0:
+        raise ValueError(f"fair value {fair!r} is not a finite 0..100c price")
+    return fair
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
+    the final interval are observed instead of silently dropped.
+    """
+    q = PaperQuoter.from_args(args)
+    c = read_only_client()
+    t0 = time.monotonic()
+    placed_at = None
+    placed_at_wall = None
+    last_poll_wall = None
+    window_t0 = None
+    polls = 0
+    paper_pnl = None
+    while True:
+        try:
+            fair = _read_fair(args)
+        except ValueError as e:
+            # A failed fair read skips this poll's quoting (step()
+            # cancels working quotes with fair_c=None), it never kills
+            # the run.
+            print(f"  !! fair read failed: {e}", file=sys.stderr)
+            fair = None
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
+        trades_c = []
+        if q.our_bid is not None or q.our_ask is not None:
+            since = placed_at_wall or last_poll_wall
+            if since is not None:
+                trades_c = recent_trade_prices(c, args.ticker, since)
+        poll_wall = datetime.now(timezone.utc)
+        events = []
+        halt = False
+        if KILL_SWITCH.exists():
+            # Cancel-all trigger (quoting.md §4): no re-quote until
+            # reviewed — the session ends here.
+            events.append("cancel_all:kill_switch")
+            q.our_bid = q.our_ask = None
+            q.placed_fair = None
+            q.observe_mark(mkt_bid, mkt_ask)
+            halt = True
+        else:
+            age_min = ((time.monotonic() - placed_at) / 60.0
+                       if placed_at is not None else 0.0)
+            window_min = ((time.monotonic() - window_t0) / 60.0
+                          if window_t0 is not None else 0.0)
+            n_fills = len(q.fills)
+            events, halt, placed = q.step(
+                fair, args.fair_uncertainty_c, mkt_bid, mkt_ask,
+                args.side, age_min, window_min, args.max_paper_loss_c,
+                trades_c=trades_c, book_ok=book_ok)
+            if placed:
+                placed_at = time.monotonic()
+                placed_at_wall = poll_wall
+            # Review-window clock: a fill starts a fresh window for the
+            # replacement quote; a first placement starts one; no
+            # working quotes means no window. Re-peg / fair-move
+            # re-placements do NOT reset it (otherwise max_lifetime is
+            # unreachable — every 15-min re-peg would restart it).
+            if len(q.fills) > n_fills:
+                window_t0 = time.monotonic()
+            elif placed and window_t0 is None:
+                window_t0 = time.monotonic()
+            if q.our_bid is None and q.our_ask is None:
+                placed_at = None
+                placed_at_wall = None
+                window_t0 = None
+        last_poll_wall = poll_wall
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
+        q.our_bid = q.our_ask = None
+        q.placed_fair = None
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
+    placed_poll = None
+    window_poll = None
+    paper_pnl = None
+    n_rows = 0
+    halted = False
+    for i, s in enumerate(snaps):
+        if halted:
+            break
+        if s.get("fair_c") is not None:
+            fair = s["fair_c"]
+            if not math.isfinite(fair) or not 0.0 <= fair <= 100.0:
+                raise ValueError(f"snapshot {i} fair_c {fair!r} is not "
+                                 "a finite 0..100c price")
+        else:
+            fair = _read_fair(args)
+        mkt_bid, mkt_ask = s.get("bid_c"), s.get("ask_c")
+        age_min = ((i - placed_poll) * args.poll_sec / 60.0
+                   if placed_poll is not None else 0.0)
+        window_min = ((i - window_poll) * args.poll_sec / 60.0
+                      if window_poll is not None else 0.0)
+        n_fills = len(q.fills)
+        events, halt, placed = q.step(
+            fair, args.fair_uncertainty_c, mkt_bid, mkt_ask,
+            args.side, age_min, window_min, args.max_paper_loss_c,
+            trades_c=s.get("trades_c"))
+        if halt:
+            halted = True
+            events.append("halted")
+        if placed:
+            placed_poll = i
+        # Review-window clock (same rule as run_live): a fill starts a
+        # fresh window; a first placement starts one; re-pegs do not
+        # reset it; no working quotes means no window.
+        if len(q.fills) > n_fills:
+            window_poll = i
+        elif placed and window_poll is None:
+            window_poll = i
+        if q.our_bid is None and q.our_ask is None:
+            placed_poll = None
+            window_poll = None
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
+            i * 1.0, i * 1.0, 1000.0)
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
+                               0.0, 0.0, 1000.0)
+    check("crossed ask is rejected (ask 52 <= bid 60)",
+          q8.our_ask is None and "no_quote:crossed_ask" in ev
+          and q8.our_bid == 48 and not halt)
+    # 20. max_lifetime halts the session without re-quoting.
+    q9 = PaperQuoter()
+    q9.step(50.0, 5.0, 48, 52, "both", 0.0, 0.0, 1000.0)
+    check("quotes placed on poll 0",
+          q9.our_bid == 48 and q9.our_ask == 52)
+    ev, halt, placed = q9.step(50.0, 5.0, 48, 52, "both",
+                               120.0, 120.0, 1000.0)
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
+                                      max_fair_age_sec=3600.0))]
+        for _label, (_content, _max_age) in _files.items():
+            _p = _Path(td) / f"{_label}.json"
+            _p.write_text(_content)
+            _cases.append((_label,
+                           argparse.Namespace(fair_file=str(_p),
+                                              fair_cents=None,
+                                              max_fair_age_sec=_max_age)))
+        for _label, _ns in _cases:
+            try:
+                _read_fair(_ns)
+                check(f"{_label} raises", False)
+            except ValueError:
+                check(f"{_label} raises", True)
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
+                                0.0, 0.0, 100.0)
+    check("one-sided deep-ITM book trips the loss cap",
+          halt and "cancel_all:paper_loss_cap" in ev)
+    # 26. A failed fair read skips quoting but still checks fills.
+    q13 = PaperQuoter()
+    q13.our_bid, q13.our_ask, q13.placed_fair = 30, 36, 33.0
+    ev, halt, placed = q13.step(None, 5.0, 29.0, 29.5, "both",
+                                0.0, 0.0, 1000.0)
+    check("fair=None still fills the buy, places nothing",
+          any(e.startswith("fill:buy") for e in ev)
+          and q13.position == 2 and not placed and not halt)
+    # 27. A failed fair read with working quotes and no fill cancels
+    # them (a dead fair feed must not leave quotes exposed).
+    q14 = PaperQuoter()
+    q14.our_bid, q14.our_ask, q14.placed_fair = 30, 36, 33.0
+    ev, halt, placed = q14.step(None, 5.0, 29.0, 37.0, "both",
+                                0.0, 0.0, 1000.0)
+    check("fair=None cancels working quotes (fair_unavailable)",
+          "cancel:fair_unavailable" in ev
+          and q14.our_bid is None and q14.our_ask is None
+          and not halt and not placed)
+    # 28. A trade print strictly through the ask fills it even when
+    # the BBO shows no cross (sweep between polls, book moved on).
+    q15 = PaperQuoter(quote_size=2)
+    q15.our_bid, q15.our_ask, q15.placed_fair = 48, 77, 75.0
+    ev, halt, placed = q15.step(75.0, 5.0, 76, 84, "both",
+                                0.0, 0.0, 1000.0, trades_c=[80.0])
+    check("trade print through ask fills the sell (BBO shows nothing)",
+          any(e.startswith("fill:sell@77") for e in ev)
+          and q15.position == -2)
+    # 29. A trade print exactly at the quote price does NOT fill.
+    q16 = PaperQuoter(quote_size=2)
+    q16.our_bid, q16.our_ask, q16.placed_fair = 48, 77, 75.0
+    ev, halt, placed = q16.step(75.0, 5.0, 76, 84, "both",
+                                0.0, 0.0, 1000.0, trades_c=[77.0])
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
+    q20.step(50.0, 5.0, 19, 21, "both", 0.0, 0.0, 1000.0)  # last_mid = 20
+    ev, halt, placed = q20.step(50.0, 5.0, None, 99, "both",
+                                0.0, 0.0, 1000.0)
+    check("stub 99 ask above last mid 20 does not trip the cap",
+          not halt and "cancel_all:paper_loss_cap" not in ev)
+    q21 = PaperQuoter()
+    q21.position = -2
+    q21.cash_c = 150.0
+    q21.step(50.0, 5.0, 79, 81, "both", 0.0, 0.0, 1000.0)  # last_mid = 80
+    ev, halt, placed = q21.step(50.0, 5.0, 99, None, "both",
+                                0.0, 0.0, 40.0)
+    check("lone 99 bid above last mid 80 still trips the cap",
+          halt and "cancel_all:paper_loss_cap" in ev)
+    # 33. A failed orderbook fetch skips placement (no blind quote).
+    q22 = PaperQuoter()
+    ev, halt, placed = q22.step(50.0, 5.0, None, None, "both",
+                                0.0, 0.0, 1000.0, book_ok=False)
+    check("book_ok=False skips placement",
+          q22.our_bid is None and q22.our_ask is None
+          and "no_quote:book_unavailable" in ev and not placed)
+    # 34. no_quote events name the cause: inventory cap, out of range,
+    # side filtered.
+    q23 = PaperQuoter()
+    q23.position = 5
+    ev, halt, placed = q23.step(50.0, 5.0, 48, 52, "both",
+                                0.0, 0.0, 1000.0)
+    check("hard cap logs no_quote:inventory_cap",
+          "no_quote:inventory_cap" in ev)
+    q24 = PaperQuoter()
+    ev, halt, placed = q24.step(50.0, 1000.0, 48, 52, "both",
+                                0.0, 0.0, 1000.0)
+    check("both sides out of range logs no_quote:out_of_range",
+          "no_quote:out_of_range" in ev)
+    q25 = PaperQuoter()
+    q25.position = -4
+    ev, halt, placed = q25.step(50.0, 5.0, 48, 52, "sell",
+                                0.0, 0.0, 1000.0)
+    check("sell-only while short logs no_quote:side_filtered",
+          "no_quote:side_filtered" in ev)
+    # 36. A re-peg does NOT reset the review-window clock: the quote
+    # re-pegs at 15 min of age, then max_lifetime fires at 120 min of
+    # window age even though the fresh quote is 0 min old.
+    q26 = PaperQuoter()
+    q26.step(50.0, 5.0, 48, 52, "both", 0.0, 0.0, 1000.0)
+    ev, halt, placed = q26.step(50.0, 5.0, 48, 52, "both",
+                                15.0, 15.0, 1000.0)
+    check("re-peg fires at 15 min of quote age",
+          "cancel:repeg_timer" in ev and placed and not halt)
+    ev, halt, placed = q26.step(50.0, 5.0, 48, 52, "both",
+                                0.0, 120.0, 1000.0)
+    check("max_lifetime fires at 120 min of window age on a fresh quote",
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
+    _px = recent_trade_prices(
+        _StubTrades(), "X",
+        datetime(2026, 11, 21, 9, 0, tzinfo=timezone.utc))
+    check("Decimal trade parse: 0.29 YES / 0.71 NO -> [29.0, 29.0]",
+          _px == [29.0, 29.0])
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
+                            help='JSON {"fair_c": ...} re-read every poll')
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

1. **Kill switch skips `check_fills`, silently erasing fills that happened before the kill switch was pulled** (`scanner/maker_quote.py:636-652`):
   ```python
        if q.our_bid is not None or q.our_ask is not None:
            since = placed_at_wall or last_poll_wall
            if since is not None:
                trades_c = recent_trade_prices(c, args.ticker, since)
        poll_wall = datetime.now(timezone.utc)
        events = []
        halt = False
        if KILL_SWITCH.exists():
            # Cancel-all trigger (quoting.md §4): no re-quote until
            # reviewed — the session ends here.
            events.append("cancel_all:kill_switch")
            q.our_bid = q.our_ask = None
            q.placed_fair = None
            q.observe_mark(mkt_bid, mkt_ask)
            halt = True
   ```
   With `poll_sec=300` (H-097), if the market blows through a resting quote during the 5-minute interval and `~/.kalshi/kill_switch` is created before the next poll wakes up, `run_live` fetches BBO and `trades_c` and then discards both without calling `q.check_fills(...)`, logging wrong position, cash, and paper P&L in `maker_quotes.jsonl`. Run `check_fills` before canceling/halting (same order `step()` uses for `paper_loss_cap` and `max_lifetime`).

2. **`observe_mark` marks against `1c`/`99c` stub dust before any two-sided book is seen, and ignores `trades_c` prints after sweeps** (`scanner/maker_quote.py:418-427, 475-481`):
   ```python
        elif mkt_bid_c is not None or mkt_ask_c is not None:
            single = (mkt_bid_c if mkt_bid_c is not None else mkt_ask_c)
            lone_bid = mkt_bid_c is not None
            if self.last_mid is None \
                    or (single >= self.last_mid if lone_bid
                        else single <= self.last_mid):
                mark = single
   ```
   ```python
        mark = self.observe_mark(mkt_bid_c, mkt_ask_c)
        if mark is not None \
                and self.paper_pnl_c(mark) <= -max_paper_loss_c:
   ```
   Two failure modes on thin tail strikes:
   - **Initial one-sided stub (`self.last_mid is None`)**: If early polls only have a `99c` stub ask `(None, 99)` (or `1c` stub bid `(1, None)`), `self.last_mid is None` accepts `99c` (`1c`) as the mark. If our `27c` ask fills via `trades_c=[30.0]` while the book stays `(None, 99)`, `observe_mark` marks the short at `99c` (`-72c`/contract fake loss) and can false-trip `cancel_all:paper_loss_cap`. (Selftest #32 only passed because it seeded a `19/21` two-sided poll first.)
   - **Swept book (`trades_c` ignored)**: Once `last_mid=75` is set, if a buyer sweeps through our `77c` ask up to `95c` (`trades_c=[80.0, 95.0]`) leaving only `(None, 99)` on the book, `observe_mark(None, 99)` rejects `99` (`99 <= 75` is False), ignores `trades_c[-1]=95.0`, and returns `None`. `last_mark` stays stuck at `75` (reporting a `+2c`/contract profit instead of `-18c`/contract loss), `paper_loss_cap` is skipped because `mark is None`, and Step 4 can immediately re-quote `77c` into a `95c` market because `mkt_bid_c is None`.

3. **Order sizes are clamped at fill time against post-fill `self.position` instead of fixed at placement, and `check_fills` applies end-of-poll BBO before intra-poll `trades_c`** (`scanner/maker_quote.py:318-347, 356-360`):
   ```python
        if (our_bid_c is not None and mkt_ask_c is not None
                and mkt_ask_c < our_bid_c):
            f = self._fill("buy", our_bid_c)
        ...
        if trades_c:
            for px in trades_c:
   ```
   ```python
        n = min(self.quote_size,
                self.hard_cap - self.position if side == "buy"
                else self.hard_cap + self.position)
   ```
   At `position=3, soft_cap=3, hard_cap=5, quote_size=3`, a live maker can only place a 2-contract buy (`5 - 3`) and a 3-contract sell. Because size is computed lazily in `_fill`:
   - If `trades_c=[60.0, 20.0]` whipsaws sell-then-buy, `_fill("sell")` moves `position` `3 -> 0`, and `_fill("buy")` then fills **3** contracts on an order that could only have been placed for **2**.
   - If the sell happened intra-poll (`trades_c=[60.0]`) and the buy crossed by poll-end BBO (`mkt_ask < our_bid`), `check_fills` runs end-of-poll BBO *before* earlier `trades_c` (reverse chronological order), clamping the buy to **2** (`position -> 2` instead of `3`).
   Fix `our_bid_size = min(quote_size, hard_cap - position)` and `our_ask_size = min(quote_size, hard_cap + position)` at placement time; then `|position| <= hard_cap` holds regardless of fill order.

4. **`max_lifetime` review-window clock (`window_t0` / `window_poll`) resets to zero on any 1-poll transient with no working quote** (`scanner/maker_quote.py:488-501, 670-677, 759-765`):
   ```python
            if fair_c is None:
                events.append("cancel:fair_unavailable")
                self.our_bid = self.our_ask = None
                self.placed_fair = None
            else:
                reason = self.cancel_reason(self.placed_fair, fair_c,
                                            age_min, window_min)
   ```
   ```python
            if q.our_bid is None and q.our_ask is None:
                placed_at = None
                placed_at_wall = None
                window_t0 = None
   ```
   If at hour 3 of a 4-hour `H-097` session a 1-poll `--fair-file` read fails (`fair=None`, e.g. non-atomic producer write), or a `repeg_timer`/`fair_move` coincides with a 1-poll `book_ok=False` or `no_quote:crossed_ask`, `our_bid` and `our_ask` are both `None` at end of poll. `window_t0` is wiped to `None`, so the next poll's placement starts a fresh 240-minute lifetime without any fill having occurred. Also, `if fair_c is None:` bypasses `window_min >= self.max_lifetime_min` even though `window_min` does not depend on `fair_c` (contrary to the docstring).

5. **`recent_trade_prices` silently discards Go `RFC3339Nano` timestamps on Python < 3.11 and truncates active 300s windows at `limit=1000` without pagination** (`scanner/maker_quote.py:177-179, 193-215`):
   ```python
   def _parse_ts(s):
       """ISO timestamp (Kalshi created_time, '...Z' form) -> aware datetime."""
       return datetime.fromisoformat(str(s).replace("Z", "+00:00"))
   ```
   ```python
        tr = c._request("GET", "/trade-api/v2/markets/trades",
                        params={"ticker": ticker, "limit": limit})
        ...
        for t in reversed(tr.get("trades", []) or []):
            try:
                ts = _parse_ts(t.get("created_time"))
                ...
            except (TypeError, ValueError):
                continue
   ```
   - `.replace("Z", "+00:00")` is a Python `<3.11` shim, but on Python `<3.11` `datetime.fromisoformat` also raises `ValueError` whenever fractional seconds are not 3 or 6 digits (Kalshi's Go backend emits variable-length `RFC3339Nano`, stripping trailing zeros like `.12Z` or `.12345Z`). `except (TypeError, ValueError): continue` swallows that error silently, dropping most trade prints with zero log output while selftest #40 passes on whole-second `"2026-11-21T10:00:00Z"`.
   - `/markets/trades` returns individual matched fills with a `cursor`. During a 300s `KXBTCD` volatility spike (H-097's exact sweep regime), >1000 fills (>3.3/sec) drops the earlier part of the window silently without following `cursor` until `ts <= since`.

6. **`orderbook_bbo` raises `AttributeError` when Kalshi returns `"orderbook_fp": null`** (`scanner/maker_quote.py:162`):
   ```python
   ob = c.get_orderbook(ticker, depth=10).get("orderbook_fp", {})
   ```
   When `"orderbook_fp"` has JSON value `null`, `.get("orderbook_fp", {})` returns `None`, so `ob.get(side)` raises `AttributeError`. `run_live` catches `Exception`, sets `book_ok=False`, and emits `no_quote:book_unavailable`, refusing to quote empty books. Use `(c.get_orderbook(ticker, depth=10).get("orderbook_fp") or {})`.

---

### 2. MINORs

1. **Clock-skew sensitivity in trade filtering** (`scanner/maker_quote.py:203, 641, 664`): `placed_at_wall` is local `datetime.now(timezone.utc)` captured *after* `orderbook_bbo` (and `recent_trade_prices`), compared against Kalshi server `created_time` (`if ts <= since:`). If the host clock is a few seconds ahead of Kalshi's clock, prints immediately after placement are skipped.
2. **`H-097` preset sets `max_lifetime_min: 240` equal to `duration_min: 240`** (`scanner/maker_quote.py:128-131, 611, 656, 691`): `t0` is taken before Poll 0's client/orderbook I/O while `window_t0` is taken after `q.step()`. On the final poll at `t0 + 240m`, whether `window_min >= 240` (`cancel:max_lifetime` + halt) or `< 240` (`cancel:session_end`) fires depends on millisecond HTTP latency jitter.
3. **`--side both` stays one-sided until re-peg if one side was crossed at placement** (`scanner/maker_quote.py:510-531`): Step 4 requires `self.our_bid is None and self.our_ask is None`; if `our_ask` was suppressed as `no_quote:crossed_ask` on Poll 0 while `our_bid` rested, `our_ask` is not placed when the book uncrosses on Poll 1 until `our_bid` fills or ages out.
4. **`--fair-file` cannot update `fair_uncertainty_c`, and default `uncertainty_c=5.0` is dead under `min_half_spread_c=2.0`** (`scanner/maker_quote.py:128-131, 289-290, 541-570`): `0.15 * 5.0 = 0.75c < 2.0c`, so `k * uncertainty_c` never binds unless `uncertainty_c > 13.33c` is passed on the CLI; a live fair producer cannot widen uncertainty dynamically in the JSON file.
5. **Input validation edge cases** (`scanner/maker_quote.py:558, 728-731`): `_read_fair` accepts JSON booleans (`{"fair_c": true}` -> `1.0` because `bool` subclasses `int`), and `run_synthetic` calls `math.isfinite(s["fair_c"])` without `float(...)` conversion, raising unhandled `TypeError` on numeric strings or non-numbers.
6. **Final poll places fresh quotes at `remaining <= 0` and immediately cancels them** (`scanner/maker_quote.py:691-705`): When the session timer expires on the final poll, `q.step()` still places new quotes (emitting a placement row) right before `run_live` breaks out and emits `["cancel:session_end"]` 0ms later.

---

### 2b. PONYTAIL Pass

1. **Split clock/window state across `PaperQuoter`, `run_live`, and `run_synthetic` — HIDES BLOCKER #4** (`scanner/maker_quote.py:653-680, 740-768`):
   - `PaperQuoter.step` claims to be `"the single state machine"`, yet leaves `placed_at`/`placed_poll`, `window_t0`/`window_poll`, `n_fills` diffing, and `None`-resetting duplicated across `run_live` and `run_synthetic` (~35 lines), while `selftest` bypasses that glue by passing raw `(age_min, window_min)` floats (which is why selftest #36 missed BLOCKER #4).
   - **Simpler alternative**: Pass `now_sec: float` into `q.step(...)` and own `placed_ts` + `window_ts` inside `PaperQuoter` (deleting `age_min`/`window_min` args and both caller timer blocks). Treat as **BLOCKER-class** because this split state sits on the cancel/halt path and hid BLOCKER #4.

2. **Dead `last_poll_wall` variable and unreachable fallback in `run_live`** (`scanner/maker_quote.py:614, 638, 678`):
   - `since = placed_at_wall or last_poll_wall` runs only when `q.our_bid is not None or q.our_ask is not None`, where `placed_at_wall` is *always* non-`None`. `last_poll_wall` is never used.
   - **Simpler alternative**: Replace both `placed_at_wall` and `last_poll_wall` with a single `trades_since` timestamp set at placement and advanced to the latest processed trade timestamp each poll (also avoids re-fetching/re-parsing the same trades for 15 minutes).

3. **Re-implemented `read_only_client()` and `orderbook_bbo()`** (`scanner/maker_quote.py:135-174`):
   - Copies `live_trade.client()` and `hypothesis_reads.book()` (~40 lines) solely because `hypothesis_reads` imports `live_trade`, introducing the `orderbook_fp: null` bug (BLOCKER #6) in the copy.
   - **Simpler alternative**: Put the read-only client + `orderbook_fp` BBO helper on `kalshi_client` (already imported at line 113) or a read-only helper module shared by `hypothesis_reads` and `maker_quote`.

4. **`PaperQuoter.__init__` + `from_args` boilerplate + manual CLI validation loop** (`scanner/maker_quote.py:226-269, 1100-1180`):
   - 10 config fields are listed three times (`__init__`, `from_args`, `add_argument`), followed by 28 lines of manual `math.isfinite` / bound checks.
   - **Simpler alternative**: Make `PaperQuoter` a `@dataclass` (~20 fewer lines) and pass tiny `_pos_float` / `_nonneg_float` `type=` validators directly to `ap.add_argument(...)` (collapsing lines 1152-1180 into ~8 lines).

5. **320-line inline `selftest()` inside the CLI script** (`scanner/maker_quote.py:779-1098`):
   - 25% of `maker_quote.py` is a custom test harness (`q`..`q34`).
   - **Simpler alternative**: Move to `tests/test_maker_quote.py` under `pytest`/`unittest`, cutting `maker_quote.py` by ~320 lines.

---

### 3. Cannot Judge From Diff Alone

1. **`kalshi_client.py` (`KalshiClient._request` and `c.base`)**: `recent_trade_prices` calls private `c._request("GET", "/trade-api/v2/markets/trades", params=...)` and catches `Exception` returning `[]`; without `kalshi_client.py`, cannot verify that `_request` accepts `params=` and `/trade-api/v2/...` (vs a path relative to `c.base`) rather than failing every poll into `[]`, or that `"elections.kalshi" in c.base` still matches `KalshiClient(env="prod")`.
2. **`scanner/quoting.md` and `hypotheses.md` (especially `maker_fee_coeff` for H-097)**: `PRESETS["H-097"]` leaves `maker_fee_coeff` at `0.0`. H-097 appears to trade BTC strikes (`KXBTCD`); cannot verify without the thesis doc and current series fee schedule whether that series charges Kalshi's `0.0175` maker fee (which would materially change paper P&L per fill).
3. **Target series tick-size rules**: `quotes()` hardcodes 1c integer ticks in `[1, 99]`; cannot verify whether any target series uses subpenny maker ticks or allows `<1c` / `>99c` subpenny tail quotes.
4. **Deployment Python version and `--fair-file` writer**: Cannot confirm whether production runs Python `>=3.11` (mitigating `_parse_ts` fractional-second failures) or whether the `--fair-file` producer writes atomically via temp-file rename.

VERDICT: BLOCKER

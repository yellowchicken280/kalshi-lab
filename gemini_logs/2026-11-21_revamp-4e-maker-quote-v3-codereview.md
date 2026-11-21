# Code review — revamp-4e-maker-quote-v3 (2026-11-21)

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
index 0000000..301a0ac
--- /dev/null
+++ b/scanner/maker_quote.py
@@ -0,0 +1,1138 @@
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
+  settles the contradiction in its band list). An INCREASING fill is
+  clamped so |pos| never exceeds hard_cap; a reducing fill is full
+  size. Quote size per order is --quote-size.
+* Maker fee: 0 by default (most Kalshi series); pass
+  --maker-fee-coeff for a series that charges one (deducted per fill,
+  Kalshi-style ceil(coeff*C*P*(1-P)), computed with Decimal so an
+  exact 7.0c fee is never ceiled to 8c by float dust).
+* Stale-quote cancels: fair moved >= --fair-move-cancel-c since the
+  quote was placed; every --max-age-min minutes (re-peg); the quote's
+  age exceeds --max-lifetime-min (per-quote unfilled age — quoting.md
+  §4: "no quote survives past its review window" — which HALTS the
+  session, no re-quote); the kill-switch file appears; or hypothetical
+  paper loss exceeds --max-paper-loss-c (default 1000c = the $10/day
+  kill, paper form). A failed --fair-file read cancels any working
+  quotes that poll (cancel:fair_unavailable — a dead fair feed must
+  not leave quotes exposed, and age/lifetime cancels cannot fire
+  without a fair to compare against); fills + kill switch still run.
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
+  Fills update hypothetical position/cash at the quote price.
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
+# A one-sided book's mark is corroborated against the last two-sided mid:
+# a lone side further than this from it is treated as stub dust, not a
+# market (e.g. a 99c ask left on a contract heading to 0 must not halt
+# a winning short). 50c is wide enough that a genuine one-sided sweep
+# (last mid 50 -> bid 99) still trips the cap.
+SINGLE_SIDE_MAX_MOVE_C = 50.0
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
+    which this paper-only script must not touch. Prices are NOT rounded
+    to integer cents: subpenny series exist, and rounding a 70.4c ask to
+    70c would falsely reject a 70c bid as crossed.
+    """
+    ob = c.get_orderbook(ticker, depth=10).get("orderbook_fp", {})
+
+    def best(side):
+        lvls = [(float(p), float(q)) for p, q in (ob.get(side) or [])
+                if p is not None and float(q or 0) > 0]
+        if not lvls:
+            return None
+        return max(p for p, _ in lvls) * 100.0
+
+    yb = best("yes_dollars")
+    nb = best("no_dollars")
+    return yb, (100.0 - nb if nb is not None else None)
+
+
+def _parse_ts(s):
+    """ISO timestamp (Kalshi created_time, '...Z' form) -> aware datetime."""
+    return datetime.fromisoformat(str(s).replace("Z", "+00:00"))
+
+
+def recent_trade_prices(c, ticker, since, limit=50):
+    """YES prices (float cents, oldest first) of trades after `since`.
+
+    GET /trade-api/v2/markets/trades — the endpoint scanner/scan.py
+    already uses. A trade's YES price is yes_price_dollars, or
+    1 - no_price_dollars when only the NO leg is reported. Returns []
+    on any fetch/parse failure (trade prints are a fill-detection
+    aid, never a reason to kill the run).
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
+                px = float(t["yes_price_dollars"]) * 100.0
+            elif t.get("no_price_dollars") is not None:
+                px = (1.0 - float(t["no_price_dollars"])) * 100.0
+            else:
+                continue
+        except (TypeError, ValueError):
+            continue
+        out.append(px)
+    return out
+
+
+def _mark_c(mkt_bid_c, mkt_ask_c):
+    """Mark price for a book print: mid, else the available side, else None."""
+    if mkt_bid_c is not None and mkt_ask_c is not None:
+        return (mkt_bid_c + mkt_ask_c) / 2
+    if mkt_bid_c is not None:
+        return mkt_bid_c
+    if mkt_ask_c is not None:
+        return mkt_ask_c
+    return None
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
+        # fair they were placed at (for the fair-move cancel), and the
+        # last two-sided mid (single-side marks are corroborated
+        # against it, so stub dust cannot false-trip the loss cap).
+        self.our_bid = None
+        self.our_ask = None
+        self.placed_fair = None
+        self.last_mid = None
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
+    def half_spread(self, uncertainty_c):
+        return max(self.min_half_c, self.k * uncertainty_c)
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
+        hard cap there are no quotes at all.
+        """
+        half = self.half_spread(uncertainty_c)
+        # Decimal(str(...)): exact for decimal CLI inputs, so 6.6 - 2.6
+        # floors to 4, not 3 (float gives 3.9999999999999996).
+        # Multiply in Decimal: str() of a float product (0.1*3) would
+        # reintroduce the dust (0.30000000000000004).
+        skew = Decimal(str(self.skew_per_c)) * self.position
+        bid = int((Decimal(str(fair_c)) - Decimal(str(half)) - skew)
+                  .to_integral_value(rounding=ROUND_FLOOR))
+        ask = int((Decimal(str(fair_c)) + Decimal(str(half)) - skew)
+                  .to_integral_value(rounding=ROUND_CEILING))
+        if bid < 1:
+            bid = None
+        if ask > 99:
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
+        fill dicts (possibly empty). BBO fills take precedence: if the
+        BBO already filled a side this poll, trade prints are not also
+        consulted (the quote is gone — step() clears both sides on any
+        fill and re-quotes next poll)."""
+        out = []
+        if (our_bid_c is not None and mkt_ask_c is not None
+                and mkt_ask_c < our_bid_c):
+            f = self._fill("buy", our_bid_c)
+            if f is not None:
+                out.append(f)
+        if (our_ask_c is not None and mkt_bid_c is not None
+                and mkt_bid_c > our_ask_c):
+            f = self._fill("sell", our_ask_c)
+            if f is not None:
+                out.append(f)
+        if not out and trades_c:
+            for px in trades_c:
+                f = None
+                if our_bid_c is not None and px < our_bid_c:
+                    f = self._fill("buy", our_bid_c)
+                elif our_ask_c is not None and px > our_ask_c:
+                    f = self._fill("sell", our_ask_c)
+                if f is not None:
+                    out.append(f)
+                    break
+        return out
+
+    def _fill(self, side, price_c):
+        # Clamp an INCREASING fill so |position| never exceeds the hard
+        # cap (a reducing fill is always full size — it moves toward
+        # zero). Without this, quote_size 2 at pos 2 with hard_cap 3
+        # fills to 4 > hard_cap. A clamped size of 0 means no fill.
+        increasing = ((side == "buy") == (self.position >= 0))
+        if increasing:
+            n = min(self.quote_size,
+                    self.hard_cap - abs(self.position))
+        else:
+            n = self.quote_size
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
+    def cancel_reason(self, placed_fair_c, fair_c, age_min):
+        """First applicable stale-quote cancel reason, or None.
+
+        Lifetime is per-quote age (quoting.md §4: "no quote survives
+        past its review window"), NOT session elapsed time — a quote
+        placed 10 minutes into the session gets its full lifetime.
+        """
+        if age_min >= self.max_lifetime_min:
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
+    def step(self, fair_c, uncertainty_c, mkt_bid_c, mkt_ask_c, side,
+             age_min, max_paper_loss_c, trades_c=None, book_ok=True):
+        """One poll transition (the single state machine for run_live,
+        run_synthetic, and the selftest — PONYTAIL 1). Updates
+        self.our_bid / self.our_ask / self.placed_fair. Returns
+        (events, halt, placed): `placed` is True when quotes were
+        (re-)placed this poll (the caller resets its age timer then).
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
+        # 2. Paper-loss kill switch. The mark is the mid when both
+        # sides are present. A lone side is corroborated against the
+        # last two-sided mid (or used outright if no mid has ever been
+        # seen): a stub ask/bid far from the last real mid is dust,
+        # not a market, and must not halt a winning position.
+        mark = None
+        if mkt_bid_c is not None and mkt_ask_c is not None:
+            mark = (mkt_bid_c + mkt_ask_c) / 2
+            self.last_mid = mark
+        elif mkt_bid_c is not None or mkt_ask_c is not None:
+            single = (mkt_bid_c if mkt_bid_c is not None else mkt_ask_c)
+            if self.last_mid is None or abs(single - self.last_mid) \
+                    <= SINGLE_SIDE_MAX_MOVE_C:
+                mark = single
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
+                                            age_min)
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
+                bid, ask = _side_allowed(side, raw_bid, raw_ask)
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
+        except (OSError, json.JSONDecodeError) as e:
+            raise ValueError(f"cannot read fair file {path}: {e}")
+        try:
+            fair = float(raw["fair_c"])
+        except (KeyError, TypeError, ValueError) as e:
+            raise ValueError(f"fair file {path} has no numeric fair_c: {e}")
+        age = time.time() - path.stat().st_mtime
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
+def _side_allowed(side, bid, ask):
+    if side == "buy":
+        return bid, None
+    if side == "sell":
+        return None, ask
+    return bid, ask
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
+def _row_base(args, fair, mkt_bid, mkt_ask, q, events, last_mark,
+              paper_pnl, **extra):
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
+    """Poll the live book, paper-quote, log every poll to maker_quotes.jsonl."""
+    q = PaperQuoter.from_args(args)
+    c = read_only_client()
+    t0 = time.monotonic()
+    placed_at = None
+    placed_at_wall = None
+    last_poll_wall = None
+    polls = 0
+    last_mark = None
+    while True:
+        elapsed_min = (time.monotonic() - t0) / 60.0
+        if elapsed_min >= args.duration_min:
+            break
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
+            halt = True
+        else:
+            age_min = ((time.monotonic() - placed_at) / 60.0
+                       if placed_at is not None else 0.0)
+            events, halt, placed = q.step(
+                fair, args.fair_uncertainty_c, mkt_bid, mkt_ask,
+                args.side, age_min, args.max_paper_loss_c,
+                trades_c=trades_c, book_ok=book_ok)
+            if placed:
+                placed_at = time.monotonic()
+                placed_at_wall = poll_wall
+            if q.our_bid is None and q.our_ask is None:
+                placed_at = None
+                placed_at_wall = None
+        last_poll_wall = poll_wall
+        last_mark = _mark_c(mkt_bid, mkt_ask)
+        paper_pnl = (q.paper_pnl_c(last_mark) if last_mark is not None
+                     else None)
+        row = _row_base(args, fair, mkt_bid, mkt_ask, q, events,
+                        last_mark, paper_pnl)
+        _emit_row(OUT, row)
+        polls += 1
+        if halt:
+            print("paper quoting halted (cancel-all / max lifetime) — "
+                  "no re-quote until reviewed")
+            break
+        # Sleep only to the end of the session, never past it.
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
+        paper_pnl = (q.paper_pnl_c(last_mark) if last_mark is not None
+                     else None)
+        row = _row_base(args, fair, mkt_bid, mkt_ask, q,
+                        ["cancel:session_end"], last_mark, paper_pnl)
+        _emit_row(OUT, row)
+    print(f"paper quoting done: {polls} polls, position {q.position}, "
+          f"cash {q.cash_c:.2f}c, paper P&L "
+          f"{(f'{paper_pnl:.2f}c' if paper_pnl is not None else 'n/a')} "
+          f"(marked at {last_mark if last_mark is not None else 'n/a'}), "
+          f"{len(q.fills)} fills -> {OUT}")
+    return 0
+
+
+def _quote_age_min(placed_poll, i, poll_sec):
+    """Minutes since the working quote was placed (synthetic polls)."""
+    if placed_poll is None:
+        return 0.0
+    return (i - placed_poll) * poll_sec / 60.0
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
+    rows = []
+    placed_poll = None
+    last_mark = None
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
+        age_min = _quote_age_min(placed_poll, i, args.poll_sec)
+        events, halt, placed = q.step(
+            fair, args.fair_uncertainty_c, mkt_bid, mkt_ask,
+            args.side, age_min, args.max_paper_loss_c,
+            trades_c=s.get("trades_c"))
+        if halt:
+            halted = True
+            events.append("halted")
+        if placed:
+            placed_poll = i
+        elif q.our_bid is None and q.our_ask is None:
+            placed_poll = None
+        last_mark = _mark_c(mkt_bid, mkt_ask)
+        paper_pnl = (q.paper_pnl_c(last_mark) if last_mark is not None
+                     else None)
+        row = _row_base(args, fair, mkt_bid, mkt_ask, q, events,
+                        last_mark, paper_pnl, synthetic=True, poll=i)
+        rows.append(row)
+    OUT_SYNTHETIC.parent.mkdir(parents=True, exist_ok=True)
+    with open(OUT_SYNTHETIC, "a") as f:
+        for r in rows:
+            f.write(json.dumps(r) + "\n")
+    for r in rows:
+        print(json.dumps(r))
+    print(f"synthetic replay done: {len(rows)} polls, position "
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
+          q.cancel_reason(50.0, 52.0, 0.0) == "fair_move")
+    check("fair move < 2c does not cancel",
+          q.cancel_reason(50.0, 51.5, 0.0) is None)
+    # 8. Re-peg timer at 15 min.
+    check("15-min timer cancels",
+          q.cancel_reason(50.0, 50.0, 15.0) == "repeg_timer")
+    # 9. Max lifetime at 120 min beats the other reasons (lifetime is
+    # per-quote age, not session elapsed time).
+    check("max lifetime cancels",
+          q.cancel_reason(50.0, 52.0, 120.0) == "max_lifetime")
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
+            i * 1.0, 1000.0)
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
+                               120.0, 1000.0)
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
+    # 23. Fair validation: bad JSON, NaN, out-of-range, stale file.
+    import tempfile
+    from pathlib import Path as _Path
+    ns = argparse.Namespace(fair_file=None, fair_cents=None,
+                            max_fair_age_sec=3600.0)
+    try:
+        _read_fair(ns)
+        check("missing fair raises", False)
+    except ValueError:
+        check("missing fair raises", True)
+    with tempfile.TemporaryDirectory() as td:
+        bad_path = _Path(td) / "bad.json"
+        bad_path.write_text("{not json")
+        ns2 = argparse.Namespace(fair_file=str(bad_path), fair_cents=None,
+                                 max_fair_age_sec=3600.0)
+        try:
+            _read_fair(ns2)
+            check("corrupt fair file raises", False)
+        except ValueError:
+            check("corrupt fair file raises", True)
+        oor_path = _Path(td) / "oor.json"
+        oor_path.write_text(json.dumps({"fair_c": 150}))
+        ns3 = argparse.Namespace(fair_file=str(oor_path), fair_cents=None,
+                                 max_fair_age_sec=3600.0)
+        try:
+            _read_fair(ns3)
+            check("out-of-range fair raises", False)
+        except ValueError:
+            check("out-of-range fair raises", True)
+        stale_path = _Path(td) / "stale.json"
+        stale_path.write_text(json.dumps({"fair_c": 50}))
+        ns4 = argparse.Namespace(fair_file=str(stale_path), fair_cents=None,
+                                 max_fair_age_sec=0.0)
+        try:
+            _read_fair(ns4)
+            check("stale fair file raises", False)
+        except ValueError:
+            check("stale fair file raises", True)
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
+    check("stub 99 ask far from last mid 20 does not trip the cap",
+          not halt and "cancel_all:paper_loss_cap" not in ev)
+    q21 = PaperQuoter()
+    q21.position = -2
+    q21.cash_c = 150.0
+    q21.step(50.0, 5.0, 79, 81, "both", 0.0, 1000.0)  # last_mid = 80
+    ev, halt, placed = q21.step(50.0, 5.0, 99, None, "both",
+                                0.0, 40.0)
+    check("lone 99 bid near last mid 80 still trips the cap",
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
+    # 35. Synthetic quote age counts from placement, not from poll 0:
+    # placed at poll 0, poll_sec 300 -> age at poll 1 is 5 min.
+    check("synthetic age is (i - placed_poll) * poll_sec",
+          _quote_age_min(0, 1, 300.0) == 5.0
+          and _quote_age_min(0, 3, 300.0) == 15.0
+          and _quote_age_min(None, 2, 300.0) == 0.0)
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
+    ap.add_argument("--fair-cents", type=float, default=None,
+                    help="fair value in YES cents (input, not computed)")
+    ap.add_argument("--fair-file", default=None,
+                    help='JSON {"fair_c": ...} re-read every poll')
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

**B1. Float dust in `orderbook_bbo()` and `recent_trade_prices()` falsely fills at-the-touch prints and places crossed quotes**
```python
        return max(p for p, _ in lvls) * 100.0
...
    return yb, (100.0 - nb if nb is not None else None)
```
```python
            if t.get("yes_price_dollars") is not None:
                px = float(t["yes_price_dollars"]) * 100.0
            elif t.get("no_price_dollars") is not None:
                px = (1.0 - float(t["no_price_dollars"])) * 100.0
```
Kalshi's `orderbook_fp` and `trades` return decimal dollar strings, while `our_bid` / `our_ask` are `int` cents. Converting via `float * 100.0` introduces 1-ulp errors right on integer cent boundaries:
- **False at-the-touch fills**: `float("0.28") * 100.0 == 28.000000000000004 > 28` falsely fills `our_ask_c = 28` on an exact 28c BBO bid or trade print; `100.0 - float("0.56") * 100.0 == 43.99999999999999 < 44` (and `"0.28"` -> `71.99999999999999 < 72`) falsely fills `our_bid_c = 44` / `72` on an exact at-the-touch NO bid; `float("0.29") * 100.0 == 28.999999999999996 < 29` and `(1.0 - float("0.71")) * 100.0 == 29.000000000000004 > 29` falsely fill `our_bid_c = 29` / `our_ask_c = 29` on exact 29c trade prints.
- **Missed crossed-quote rejection**: When `mkt_bid` is `"0.29"` (`28.999999999999996`) and `ask == 29`, `ask <= mkt_bid_c` is `False`, so `step()` places a crossed ask at 29c (and places a crossed bid at 43c when `no_dollars` is `"0.57"` -> `mkt_ask_c = 43.00000000000001`).

Parse all API dollar strings with `Decimal(str(p)) * 100` and `Decimal(100) - nb`.

---

**B2. `_fill()` treats a `"sell"` from `position == 0` (and zero-crossing fills) as non-increasing, bypassing `hard_cap`**
```python
        increasing = ((side == "buy") == (self.position >= 0))
        if increasing:
            n = min(self.quote_size,
                    self.hard_cap - abs(self.position))
        else:
            n = self.quote_size
```
At `self.position == 0` with `side == "sell"` (always the first fill for `PRESETS["H-097"]`), `(False == True)` is `False`. `_fill` treats the opening short as a *reducing* fill and executes full `self.quote_size` without clamping to `self.hard_cap` (e.g. `--soft-cap 1 --hard-cap 1 --quote-size 2` immediately goes to `-2`, and `--soft-cap 0 --hard-cap 0` — allowed by `main()` — sells `quote_size` contracts at `hard_cap == 0`). Likewise, if `position != 0` and `quote_size > hard_cap + abs(position)`, a reducing fill flips sign past `hard_cap`.

Replace all 6 lines with:
`n = min(self.quote_size, self.hard_cap - self.position if side == "buy" else self.hard_cap + self.position)`.

---

**B3. `repeg_timer` resets `placed_at` every `max_age_min`, making `max_lifetime_min` unreachable**
```python
                reason = self.cancel_reason(self.placed_fair, fair_c,
                                            age_min)
                if reason:
                    events.append(f"cancel:{reason}")
                    self.our_bid = self.our_ask = None
                    self.placed_fair = None
                    if reason == "max_lifetime":
                        halt = True
```
```python
            if placed:
                placed_at = time.monotonic()
                placed_at_wall = poll_wall
```
With defaults (`max_age_min=15.0`, `max_lifetime_min=120.0`, `poll_sec=60.0`) and `PRESETS["H-097"]` (`max_age_min=15.0` inherited, `max_lifetime_min=240`, `poll_sec=300`), every 15 minutes `cancel_reason` fires `"repeg_timer"`, Step 4 immediately re-places the quote on the same poll (`placed = True`), and `placed_at` (or `placed_poll` in `run_synthetic`) resets to now. `age_min` never exceeds ~15–20 minutes, so `max_lifetime` ("cancel unfilled after 4h") can never fire unless `poll_sec` spans `max_lifetime_min - max_age_min` in a single jump (which is why Selftest #20 passed by jumping straight from `0.0` to `120.0`). Track unfilled review-window age separately from `repeg_timer` / `fair_move` re-placements.

---

**B4. `quotes()` only checks `bid < 1` and `ask > 99`, allowing `bid >= 100` and `ask <= 0` (and negative fees)**
```python
        if bid < 1:
            bid = None
        if ask > 99:
            ask = None
```
`_read_fair` allows `0.0 <= fair <= 100.0`. When short (`position < 0`, `-skew > 0`) near `fair_c = 99..100` (e.g. `position = -4, skew_per_c = 0.5, half = 2.0, fair_c = 100.0` -> `bid = 100`, or `skew_per_c = 1.0, fair_c = 98.0` -> `bid = 100`), `bid >= 100` is not suppressed. On a one-sided book (`mkt_ask_c is None`), `step()` places `our_bid >= 100`, fills on any `<100c` trade, and `_fill()` computes `Decimal(price_c) * (100 - Decimal(price_c)) <= 0` (zero or negative maker fee). Symmetrically, when long near `fair_c = 0..1`, `ask <= 0` is placed when `mkt_bid_c is None`. Check `1 <= bid <= 99` and `1 <= ask <= 99`.

---

**B5. Symmetric `SINGLE_SIDE_MAX_MOVE_C = 50.0` disables the paper-loss kill switch on genuine >50c binary sweeps**
```python
        elif mkt_bid_c is not None or mkt_ask_c is not None:
            single = (mkt_bid_c if mkt_bid_c is not None else mkt_ask_c)
            if self.last_mid is None or abs(single - self.last_mid) \
                    <= SINGLE_SIDE_MAX_MOVE_C:
                mark = single
```
If short YES from a low mid (e.g. `16.5c`, the docstring's own `--fair-cents 16.5` example, so `self.last_mid = 16.5`) and the contract sweeps deep ITM to `(mkt_bid = 99, mkt_ask = None)`, `abs(99 - 16.5) = 82.5 > 50.0`, so `mark` becomes `None`, `cancel_all:paper_loss_cap` fails to fire, and Step 4 keeps placing bids. Selftest #25 (`cash_c = 33, position = -2`, then `mkt_bid = 99, mkt_ask = None`) only passed because `q12.last_mid` was left `None`.
- Stub dust is directional: only a lone `mkt_ask > last_mid` (leftover high offer after bids vanish) or a lone `mkt_bid < last_mid` (leftover low bid after asks vanish) can be dust. A lone `mkt_bid >= last_mid` or lone `mkt_ask <= last_mid` is real adverse price discovery and must mark the position.
- Separately, `run_live` (line 627) and `run_synthetic` (line 708) compute logged `paper_pnl` via `_mark_c(mkt_bid, mkt_ask)` without `step()`'s dust filter, so a 99c stub ask still corrupts logged `paper_pnl_c` and the session summary.

---

**B6. `run_live()` sleeps to `duration_min` then exits without polling the final interval; `paper_pnl` can raise `UnboundLocalError`**
```python
    while True:
        elapsed_min = (time.monotonic() - t0) / 60.0
        if elapsed_min >= args.duration_min:
            break
...
        remaining = args.duration_min * 60.0 - (time.monotonic() - t0)
        if remaining <= 0:
            break
        time.sleep(min(args.poll_sec, remaining))
```
```python
    print(f"paper quoting done: {polls} polls, position {q.position}, "
          f"cash {q.cash_c:.2f}c, paper P&L "
          f"{(f'{paper_pnl:.2f}c' if paper_pnl is not None else 'n/a')} "
```
1. On the last iteration before `duration_min` (e.g. `t = 235m..240m` in H-097, or all of `[0, duration_min]` whenever `duration_min * 60 <= poll_sec`), quotes rest on the book during `time.sleep(...)`, then the loop `break`s at `elapsed_min >= args.duration_min` without polling `orderbook_bbo` or `recent_trade_prices`, logging `cancel:session_end` with stale book/mark data and missing all fills during that sleep window.
2. `paper_pnl` is uninitialized before the loops in both `run_live` (line 656) and `run_synthetic` (line 722), raising `UnboundLocalError` on `[]` synthetic input or tiny `duration_min`.

---

**B7. `check_fills()` skips `trades_c` if BBO filled one side and `break`s on the first print, fabricating net exposure on two-sided whipsaws**
```python
        if not out and trades_c:
            for px in trades_c:
                f = None
                if our_bid_c is not None and px < our_bid_c:
                    f = self._fill("buy", our_bid_c)
                elif our_ask_c is not None and px > our_ask_c:
                    f = self._fill("sell", our_ask_c)
                if f is not None:
                    out.append(f)
                    break
```
When quoting `both` across a 60–300s poll, if trades sweep one side (`px > our_ask_c`) and then reverse through the other (`mkt_ask_c < our_bid_c` at poll time, or `trades_c` contains prints through both sides), both resting orders filled on the exchange (net flat). Because `if not out` skips `trades_c` when BBO filled one side and `break` halts after the first print, `check_fills` records only one leg — turning a flat round-trip into a directional position. Check bid fill and ask fill independently, at most once per side.

---

### 2. MINORs

- **`_read_fair()` `path.stat()` outside `try ... except OSError` (line 523)**: `path.read_text()` catches `OSError` and converts to `ValueError` (which `run_live` handles per poll), but `path.stat()` on line 523 is outside the `try`; a delete/recreate race raises uncaught `FileNotFoundError` and kills `run_live`. Move `stat()` inside the `try` (or `os.fstat` the opened fd).
- **`recent_trade_prices()` `limit=50` with no `min_ts` or pagination (lines 172, 180-181)**: Over a 300s poll on active `KXBTCD` strikes, >50 individual matched fills routinely print, silently dropping earlier through-prints in the same poll. Pass `min_ts=int(since.timestamp())` and `limit=1000` (or paginate `cursor`), and advance `since` to `max(placed_at_wall, last_poll_wall)` when trade fetch succeeds instead of re-fetching up to 4 hours from `placed_at_wall` every poll.
- **`half_spread()` multiplies floats before `Decimal(str(half))` (lines 262-263, 283-290)**: `self.k * uncertainty_c` is evaluated in `float` despite line 286's warning against `str()` of a float product. E.g. `k=0.1, uncertainty_c=23.0, fair_c=52.3` gives `str(0.1 * 23.0) == '2.3000000000000003'`, flooring `bid` to `49` instead of `50`.
- **Transient book-fetch failure wipes `last_mark` (line 627)**: On an `orderbook_bbo` error (`mkt_bid = mkt_ask = None`), `last_mark` is overwritten with `None`, losing the last valid mark for end-of-session P&L reporting.
- **`--fair-cents` and `--fair-file` are not mutually exclusive (lines 513, 1054-1057)**: Passing both silently ignores `--fair-cents`; use `ap.add_mutually_exclusive_group()`.

---

### 2b. PONYTAIL Pass

- **Unused parameter `last_mark` in `_row_base` (lines 551-552, 630, 651, 711)**: Passed at all 3 call sites and never referenced in `_row_base`. Delete the parameter.
- **Duplicate mark logic (`_mark_c` at lines 204-212 vs inline `mark` in `PaperQuoter.step` at lines 427-436)** *(hides BLOCKER B5's logged P&L discrepancy)*: Compute and retain `self.last_mark` in one place inside `PaperQuoter` and delete `_mark_c`.
- **Re-implementation of `hypothesis_reads.book` and `live_trade.client` (`read_only_client` lines 127-138, `orderbook_bbo` lines 141-164)** *(money/simulation path — introduced BLOCKER B1)*: Decouple read-only `KalshiClient` construction and `orderbook_fp` BBO parsing from `live_trade` in `kalshi_client.py` / a pure read module and call that single implementation instead of duplicating it here.
- **Single-use wrappers `PaperQuoter.half_spread` (lines 262-263), `_side_allowed` (lines 535-540), and `_quote_age_min` (lines 662-666)**: Each has a single call site. Inlining `half_spread` in `Decimal` inside `quotes()` fixes the `0.1 * 23.0` tick-dust bug and removes 3 lines; `_side_allowed` collapses to 2 lines (`if side == "buy": ask = None` / `elif side == "sell": bid = None`) at line 474; `_quote_age_min` collapses to the same 1-line expression already used at lines 614-615.
- **Duplicate JSONL emission in `run_synthetic` (lines 681, 713-719)**: Buffers `rows` and re-implements `_emit_row`'s `mkdir` + `open("a")` + `print`. Call `_emit_row(OUT_SYNTHETIC, row)` inside the loop and delete lines 681 and 713-719.
- **Repetitive `_read_fair` tests in `selftest()` (lines 892-929)**: 38 lines of repeated `Namespace` + `try/except ValueError` blocks collapse into an 8-line loop over `(label, kwargs)` cases.

---

### 3. Cannot Judge From Diff Alone

- **`kalshi_client.py`**: Whether `KalshiClient` already provides a public `get_trades()` method (line 181 calls private `c._request(...)`), whether `get_orderbook(ticker, depth=10)` passes `depth` unmodified to Kalshi v2 `orderbook_fp`, and whether `c.base` in prod always contains `"elections.kalshi"` (line 136).
- **`scanner/quoting.md` & `hypotheses.md` (H-097)**:
  - Whether `max_lifetime_min` in `quoting.md §4` is measured from session start, first quote placement, or last fill, and whether `PRESETS["H-097"]` actually wants the default 15-minute `max_age_min` timer at all (lines 110-112 say "re-peg if the fair moves; cancel unfilled after 4h").
  - Whether suppressing *all* quotes at `|pos| == hard_cap` (lines 296-297) is truly desired for two-sided runs: once inventory reaches `hard_cap` (e.g. `--soft-cap 2 --hard-cap 4 --quote-size 2`), even the reducing side is suppressed forever, permanently wedging inventory at `±hard_cap`.

VERDICT: BLOCKER

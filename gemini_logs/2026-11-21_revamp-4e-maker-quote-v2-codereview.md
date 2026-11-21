# Code review — revamp-4e-maker-quote-v2 (2026-11-21)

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
index 0000000..92bc4f9
--- /dev/null
+++ b/scanner/maker_quote.py
@@ -0,0 +1,852 @@
+#!/usr/bin/env python3
+"""maker_quote.py — paper-only maker quoting harness (revamp §4E item 15).
+
+Ungates H-097's maker leg: it implements the quoting-plan mechanics from
+scanner/quoting.md — fair-value input, spread policy, per-side inventory
+cap + skew, stale-quote cancel conditions — as a PAPER engine that reads
+live books, computes where quotes WOULD sit, tracks hypothetical inventory
+and fill logic against subsequent book prints, and logs rows to
+results/maker_quotes.jsonl.
+
+PAPER ONLY. This script NEVER submits an order: it has no order-submission
+path at all — no live_trade import, no create_order call, no --live flag.
+It builds its own read-only prod client (kalshi_client.KalshiClient, the
+same construction live_trade.client() uses) and calls get_orderbook only.
+Live quoting needs a filled-in quoting_<THESIS>.md plan clearing the normal
+arming gates first (quoting.md §7); this harness is the paper-quote step
+that plan requires, not the quoting itself.
+
+Mechanics (quoting.md §2-4), in YES cents
+------------------------------------------
+* Spread: half_spread = max(min_half_spread_c, k * fair_uncertainty_c);
+  bid = fair - half - skew, ask = fair + half - skew;
+  skew = skew_per_contract_c * position (signed YES exposure).
+* Quotes are INTEGER cents (standard Kalshi ticks): the bid is
+  floored, the ask ceiled, so the placed spread is never narrower than
+  the computed one; a side whose integer quote falls outside [1, 99]
+  is suppressed, not placed at an impossible price. A quote that would
+  cross the touch (bid >= ask, ask <= bid) is REJECTED, not placed —
+  a post_only maker order there is rejected outright.
+* Inventory bands: |pos| <= soft_cap quotes both sides at full size;
+  soft_cap < |pos| < hard_cap quotes only the reducing side; |pos| =
+  hard_cap quotes nothing (flat — quoting.md §3's worked example
+  settles the contradiction in its band list). An INCREASING fill is
+  clamped so |pos| never exceeds hard_cap; a reducing fill is full
+  size. Quote size per order is --quote-size.
+* Maker fee: 0 by default (most Kalshi series); pass
+  --maker-fee-coeff for a series that charges one (deducted per fill,
+  Kalshi-style ceil(coeff*C*P*(1-P))).
+* Stale-quote cancels: fair moved >= --fair-move-cancel-c since the
+  quote was placed; every --max-age-min minutes (re-peg); the quote's
+  lifetime exceeds --max-lifetime-min (which HALTS the session — the
+  review window is over, no re-quote); the kill-switch file appears; or
+  hypothetical paper loss exceeds --max-paper-loss-c (default 1000c =
+  the $10/day kill, paper form). A failed --fair-file read skips that
+  poll's quoting (fills + kill switch still run); a fair file older
+  than --max-fair-age-sec is stale and raises.
+* Fill logic (conservative — the H-050/H-051 adverse-selection lesson):
+  a resting YES bid fills only when the market ask trades STRICTLY
+  through it (ask < our bid); a resting YES ask fills only when the
+  market bid trades strictly through it (bid > our ask). At-the-touch
+  (ask == bid) is queue-dependent and is NOT credited as a fill.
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
+from pathlib import Path
+
+sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
+from kalshi_client import KalshiClient  # noqa: E402 (read-only client)
+
+BASE = Path(__file__).resolve().parent
+OUT = BASE / "results" / "maker_quotes.jsonl"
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
+    """(best YES bid cents|None, best YES ask cents|None).
+
+    Same parse as hypothesis_reads.book (best YES bid = max yes_dollars,
+    best YES ask = 100 - max no_dollars; both sides are YES/NO BIDS sorted
+    ascending — see AGENTS.md, the orderbook_fp lesson). Re-implemented
+    here rather than imported because hypothesis_reads imports live_trade,
+    which this paper-only script must not touch.
+    """
+    ob = c.get_orderbook(ticker, depth=10).get("orderbook_fp", {})
+
+    def best(side):
+        lvls = [(float(p), float(q)) for p, q in (ob.get(side) or [])
+                if p is not None and float(q or 0) > 0]
+        if not lvls:
+            return None
+        return round(max(p for p, _ in lvls) * 100)
+
+    yb = best("yes_dollars")
+    nb = best("no_dollars")
+    return yb, (100 - nb if nb is not None else None)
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
+        # Working-quote state, owned by step(): the quote prices, and
+        # the fair they were placed at (for the fair-move cancel).
+        self.our_bid = None
+        self.our_ask = None
+        self.placed_fair = None
+
+    def half_spread(self, uncertainty_c):
+        return max(self.min_half_c, self.k * uncertainty_c)
+
+    def quotes(self, fair_c, uncertainty_c):
+        """(bid_c|None, ask_c|None) after skew + inventory bands.
+
+        Integer cents (standard Kalshi ticks): the bid is floored and
+        the ask is ceiled, so the placed spread is never narrower than
+        the computed one — a fractional quote (e.g. 14.5/18.5) is not
+        placeable and would break the strictly-through fill rule (a
+        touch at 14 < 14.5 would falsely credit a fill). A side whose
+        integer quote falls outside [1, 99] is suppressed (None), not
+        clamped into an impossible price. Bands (quoting.md §3): |pos|
+        <= soft_cap both sides; soft_cap < |pos| < hard_cap reducing
+        side only; |pos| = hard_cap flat (no quotes). The §3 text
+        contradicts itself at |pos| = hard_cap ("reducing side" vs
+        "no new quotes"); the worked example ("=5 flat") settles it:
+        at the hard cap there are no quotes at all.
+        """
+        half = self.half_spread(uncertainty_c)
+        skew = self.skew_per_c * self.position
+        bid = math.floor(fair_c - half - skew)
+        ask = math.ceil(fair_c + half - skew)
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
+    def check_fills(self, our_bid_c, our_ask_c, mkt_bid_c, mkt_ask_c):
+        """Fills from one book print. Strictly-through only (see module
+        docstring). Returns a list of fill dicts (possibly empty)."""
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
+        # (P as a fraction). Zero when maker_fee_coeff is 0.
+        fee_c = math.ceil(self.maker_fee_coeff * n * (price_c / 100.0)
+                          * (1.0 - price_c / 100.0) * 100.0) \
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
+    def cancel_reason(self, placed_fair_c, fair_c, age_min, lifetime_min):
+        """First applicable stale-quote cancel reason, or None."""
+        if lifetime_min >= self.max_lifetime_min:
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
+             age_min, elapsed_min, max_paper_loss_c):
+        """One poll transition (the single state machine for run_live,
+        run_synthetic, and the selftest — PONYTAIL 1). Updates
+        self.our_bid / self.our_ask / self.placed_fair. Returns
+        (events, halt, placed): `placed` is True when quotes were
+        (re-)placed this poll (the caller resets its age timer then).
+
+        fair_c may be None (the fair read failed): fills and the
+        paper-loss kill switch still run (they need only the book),
+        but the fair-move cancel and (re-)placement are skipped —
+        a poll with no fair never invents quotes.
+        """
+        events = []
+        halt = False
+        placed = False
+        # 1. Fills (None-safe per side — check_fills guards each side,
+        # so a one-sided book still fills the side that traded through
+        # and still trips the kill switch below).
+        fills = self.check_fills(self.our_bid, self.our_ask,
+                                 mkt_bid_c, mkt_ask_c)
+        events += [f"fill:{f['side']}@{f['price_c']}x{f['count']}"
+                   for f in fills]
+        if fills:
+            self.our_bid = self.our_ask = None
+        # 2. Paper-loss kill switch: mark from the mid when both sides
+        # are present, else the available side; skipped when the book
+        # is empty on both sides (no mark exists to judge the loss).
+        mark = None
+        if mkt_bid_c is not None and mkt_ask_c is not None:
+            mark = (mkt_bid_c + mkt_ask_c) / 2
+        elif mkt_bid_c is not None:
+            mark = mkt_bid_c
+        elif mkt_ask_c is not None:
+            mark = mkt_ask_c
+        if mark is not None \
+                and self.paper_pnl_c(mark) <= -max_paper_loss_c:
+            events.append("cancel_all:paper_loss_cap")
+            self.our_bid = self.our_ask = None
+            halt = True
+        # 3. Stale-quote cancel (fair move / re-peg timer / lifetime).
+        # max_lifetime HALTS the session: the quote's review window is
+        # over, and re-placing on the same poll would turn "cancel
+        # unfilled after 4h" into a 1-poll re-peg forever (elapsed_min
+        # never resets).
+        if ((self.our_bid is not None or self.our_ask is not None)
+                and self.placed_fair is not None and not halt
+                and fair_c is not None):
+            reason = self.cancel_reason(self.placed_fair, fair_c,
+                                        age_min, elapsed_min)
+            if reason:
+                events.append(f"cancel:{reason}")
+                self.our_bid = self.our_ask = None
+                self.placed_fair = None
+                if reason == "max_lifetime":
+                    halt = True
+        # 4. (Re-)place when nothing is working. A quote that would
+        # cross the touch (our_bid >= mkt_ask, our_ask <= mkt_bid) is
+        # REJECTED, not placed: a post_only maker order there is
+        # rejected outright, and without post_only it would execute
+        # immediately as a taker — neither is a maker quote, and
+        # logging it as one would fabricate a fill at the crossed
+        # price on the next poll.
+        if self.our_bid is None and self.our_ask is None and not halt \
+                and fair_c is not None:
+            raw_bid, raw_ask = self.quotes(fair_c, uncertainty_c)
+            bid, ask = _side_allowed(side, raw_bid, raw_ask)
+            if bid is not None and mkt_ask_c is not None \
+                    and bid >= mkt_ask_c:
+                events.append("no_quote:crossed_bid")
+                bid = None
+            if ask is not None and mkt_bid_c is not None \
+                    and ask <= mkt_bid_c:
+                events.append("no_quote:crossed_ask")
+                ask = None
+            self.our_bid, self.our_ask = bid, ask
+            if bid is not None or ask is not None:
+                self.placed_fair = fair_c
+                placed = True
+            elif raw_bid is None and raw_ask is None:
+                # quotes() itself returned nothing (inventory cap or
+                # both sides out of [1, 99]) — not a crossed quote.
+                events.append("no_quote:inventory_cap")
+        return events, halt, placed
+
+
+def _read_fair(args):
+    """Fair value in YES cents, validated (finite, 0..100).
+
+    --fair-file is re-read every poll; a non-atomic truncate-and-write
+    by the fair producer raises JSONDecodeError (the caller catches it
+    per poll — a failed fair read never kills a multi-hour run, it
+    just skips that poll's quoting). A fair file older than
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
+def run_live(args):
+    """Poll the live book, paper-quote, log every poll to maker_quotes.jsonl."""
+    q = PaperQuoter(min_half_c=args.min_half_spread_c, k=args.k,
+                    skew_per_c=args.skew_per_c, soft_cap=args.soft_cap,
+                    hard_cap=args.hard_cap, quote_size=args.quote_size,
+                    fair_move_cancel_c=args.fair_move_cancel_c,
+                    max_age_min=args.max_age_min,
+                    max_lifetime_min=args.max_lifetime_min,
+                    maker_fee_coeff=args.maker_fee_coeff)
+    c = read_only_client()
+    t0 = time.monotonic()
+    placed_at = None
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
+            # still checks fills + kill switch with fair_c=None), it
+            # never kills the run.
+            print(f"  !! fair read failed: {e}", file=sys.stderr)
+            fair = None
+        try:
+            mkt_bid, mkt_ask = orderbook_bbo(c, args.ticker)
+        except Exception as e:  # noqa: BLE001 - a failed poll logs, not dies
+            print(f"  !! orderbook fetch failed: {e}", file=sys.stderr)
+            mkt_bid, mkt_ask = None, None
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
+                args.side, age_min, elapsed_min, args.max_paper_loss_c)
+            if placed:
+                placed_at = time.monotonic()
+            if q.our_bid is None and q.our_ask is None:
+                placed_at = None
+        if mkt_bid is not None and mkt_ask is not None:
+            last_mark = (mkt_bid + mkt_ask) / 2
+        elif mkt_bid is not None:
+            last_mark = mkt_bid
+        elif mkt_ask is not None:
+            last_mark = mkt_ask
+        paper_pnl = (q.paper_pnl_c(last_mark) if last_mark is not None
+                     else None)
+        row = {"ts": datetime.now(timezone.utc).isoformat(),
+               "paper_only": True, "ticker": args.ticker,
+               "hypothesis": args.hypothesis, "preset": args.preset,
+               "fair_c": fair, "fair_source": args.fair_file or "cli",
+               "mkt_bid_c": mkt_bid, "mkt_ask_c": mkt_ask,
+               "our_bid_c": q.our_bid, "our_ask_c": q.our_ask,
+               "position": q.position, "cash_c": round(q.cash_c, 2),
+               "paper_pnl_c": paper_pnl,
+               "events": events}
+        OUT.parent.mkdir(parents=True, exist_ok=True)
+        with open(OUT, "a") as f:
+            f.write(json.dumps(row) + "\n")
+        polls += 1
+        print(json.dumps(row))
+        if halt:
+            print("paper quoting halted (cancel-all / max lifetime) — "
+                  "no re-quote until reviewed")
+            break
+        # Sleep only to the end of the session, never past it.
+        remaining = args.duration_min * 60.0 - (time.monotonic() - t0)
+        if remaining <= 0:
+            break
+        time.sleep(min(args.poll_sec, remaining))
+    print(f"paper quoting done: {polls} polls, position {q.position}, "
+          f"cash {q.cash_c:.2f}c, paper P&L "
+          f"{(f'{paper_pnl:.2f}c' if paper_pnl is not None else 'n/a')} "
+          f"(marked at {last_mark if last_mark is not None else 'n/a'}), "
+          f"{len(q.fills)} fills -> {OUT}")
+    return 0
+
+
+def run_synthetic(args):
+    """Replay a JSON list of {bid_c, ask_c, fair_c?} snapshots as polls.
+    Same engine, no network — the selftest path and the replay path.
+    A snapshot's fair_c wins; otherwise the fair comes from --fair-file
+    / --fair-cents via _read_fair (validated — a missing fair errors
+    per snapshot, it is never silently invented as None).
+    """
+    snaps = json.loads(Path(args.synthetic).read_text())
+    q = PaperQuoter(min_half_c=args.min_half_spread_c, k=args.k,
+                    skew_per_c=args.skew_per_c, soft_cap=args.soft_cap,
+                    hard_cap=args.hard_cap, quote_size=args.quote_size,
+                    fair_move_cancel_c=args.fair_move_cancel_c,
+                    max_age_min=args.max_age_min,
+                    max_lifetime_min=args.max_lifetime_min,
+                    maker_fee_coeff=args.maker_fee_coeff)
+    rows = []
+    age_min = 0.0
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
+        events, halt, placed = q.step(
+            fair, args.fair_uncertainty_c, mkt_bid, mkt_ask,
+            args.side, age_min, i * args.poll_sec / 60.0,
+            args.max_paper_loss_c)
+        if halt:
+            halted = True
+            events.append("halted")
+        if placed:
+            age_min = 0.0
+        else:
+            age_min += args.poll_sec / 60.0
+        if mkt_bid is not None and mkt_ask is not None:
+            last_mark = (mkt_bid + mkt_ask) / 2
+        elif mkt_bid is not None:
+            last_mark = mkt_bid
+        elif mkt_ask is not None:
+            last_mark = mkt_ask
+        paper_pnl = (q.paper_pnl_c(last_mark) if last_mark is not None
+                     else None)
+        row = {"ts": datetime.now(timezone.utc).isoformat(),
+               "paper_only": True, "ticker": args.ticker,
+               "hypothesis": args.hypothesis, "preset": args.preset,
+               "synthetic": True, "poll": i,
+               "fair_c": fair, "mkt_bid_c": mkt_bid, "mkt_ask_c": mkt_ask,
+               "our_bid_c": q.our_bid, "our_ask_c": q.our_ask,
+               "position": q.position, "cash_c": round(q.cash_c, 2),
+               "paper_pnl_c": paper_pnl,
+               "events": events}
+        rows.append(row)
+    OUT.parent.mkdir(parents=True, exist_ok=True)
+    with open(OUT, "a") as f:
+        for r in rows:
+            f.write(json.dumps(r) + "\n")
+    for r in rows:
+        print(json.dumps(r))
+    print(f"synthetic replay done: {len(rows)} polls, position "
+          f"{q.position}, paper P&L "
+          f"{(f'{paper_pnl:.2f}c' if paper_pnl is not None else 'n/a')}, "
+          f"{len(q.fills)} fills -> {OUT}")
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
+    # 8. Re-peg timer at 15 min.
+    check("15-min timer cancels",
+          q.cancel_reason(50.0, 50.0, 15.0, 0.0) == "repeg_timer")
+    # 9. Max lifetime at 120 min beats the other reasons.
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
+                               1.0, 120.0, 1000.0)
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
+    import os
+    ns = argparse.Namespace(fair_file=None, fair_cents=None,
+                            max_fair_age_sec=3600.0)
+    try:
+        _read_fair(ns)
+        check("missing fair raises", False)
+    except ValueError:
+        check("missing fair raises", True)
+    with tempfile.NamedTemporaryFile("w", suffix=".json",
+                                     delete=False) as tf:
+        tf.write("{not json")
+        bad_path = tf.name
+    ns2 = argparse.Namespace(fair_file=bad_path, fair_cents=None,
+                             max_fair_age_sec=3600.0)
+    try:
+        _read_fair(ns2)
+        check("corrupt fair file raises", False)
+    except ValueError:
+        check("corrupt fair file raises", True)
+    with tempfile.NamedTemporaryFile("w", suffix=".json",
+                                     delete=False) as tf:
+        tf.write(json.dumps({"fair_c": 150}))
+        oor_path = tf.name
+    ns3 = argparse.Namespace(fair_file=oor_path, fair_cents=None,
+                             max_fair_age_sec=3600.0)
+    try:
+        _read_fair(ns3)
+        check("out-of-range fair raises", False)
+    except ValueError:
+        check("out-of-range fair raises", True)
+    with tempfile.NamedTemporaryFile("w", suffix=".json",
+                                     delete=False) as tf:
+        tf.write(json.dumps({"fair_c": 50}))
+        stale_path = tf.name
+    ns4 = argparse.Namespace(fair_file=stale_path, fair_cents=None,
+                             max_fair_age_sec=0.0)
+    try:
+        _read_fair(ns4)
+        check("stale fair file raises", False)
+    except ValueError:
+        check("stale fair file raises", True)
+    for _p in (bad_path, oor_path, stale_path):
+        os.unlink(_p)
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
+    # CLI bounds (MINOR 3): nonsense caps/sizes fail fast, not mid-run.
+    if not 0 <= a.soft_cap <= a.hard_cap:
+        ap.error("--soft-cap must satisfy 0 <= soft_cap <= hard_cap")
+    if a.quote_size <= 0:
+        ap.error("--quote-size must be > 0")
+    if a.poll_sec <= 0 or a.duration_min <= 0:
+        ap.error("--poll-sec and --duration-min must be > 0")
+    if a.fair_uncertainty_c < 0 or a.min_half_spread_c < 0 or a.k < 0:
+        ap.error("spread parameters must be >= 0")
+    if a.skew_per_c < 0 or a.fair_move_cancel_c < 0:
+        ap.error("--skew-per-c and --fair-move-cancel-c must be >= 0")
+    if a.max_age_min <= 0 or a.max_lifetime_min <= 0:
+        ap.error("--max-age-min and --max-lifetime-min must be > 0")
+    if a.max_paper_loss_c <= 0 or a.maker_fee_coeff < 0:
+        ap.error("--max-paper-loss-c must be > 0, --maker-fee-coeff >= 0")
+    if a.max_fair_age_sec <= 0:
+        ap.error("--max-fair-age-sec must be > 0")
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
+    return run_live(a)
+
+
+if __name__ == "__main__":
+    sys.exit(main(sys.argv[1:]))

```


## Review

### 1. BLOCKERs

1. **Dead/stale `--fair-file` leaves resting quotes live on the book AND disables `repeg_timer` and `max_lifetime` cancels (plus silent 4h no-op on bad startup fair).**
   ```python
           age = time.time() - path.stat().st_mtime
           if age > args.max_fair_age_sec:
               raise ValueError(f"fair file {path} is stale "
                                f"({age:.0f}s > {args.max_fair_age_sec}s)")
   ```
   ```python
           try:
               fair = _read_fair(args)
           except ValueError as e:
               print(f"  !! fair read failed: {e}", file=sys.stderr)
               fair = None
   ```
   ```python
           if ((self.our_bid is not None or self.our_ask is not None)
                   and self.placed_fair is not None and not halt
                   and fair_c is not None):
               reason = self.cancel_reason(self.placed_fair, fair_c,
                                           age_min, elapsed_min)
   ```
   - When `--fair-file` goes stale (`age > max_fair_age_sec`) or corrupt while quotes are resting, `run_live` catches `ValueError` (contradicting docstring line 43: `"is stale and raises"`) and passes `fair_c=None` into `step()`. `step()` does **not** cancel `self.our_bid` / `self.our_ask`, leaving stale quotes exposed on the book against a dead fair feed.
   - Because `and fair_c is not None` gates `cancel_reason(...)`, **neither `repeg_timer` nor `max_lifetime` can fire while `fair_c is None`** — resting quotes survive past `--max-age-min` and `--max-lifetime-min` for the rest of the run.
   - Because `main()` never calls `_read_fair(a)` before entering `run_live()`, passing an invalid `--fair-cents 150` or typo'd `--fair-file /missing.json` never fails fast: `run_live` logs `"fair_c": null` rows for the entire `--duration-min` (4h on H-097) and exits `0`.

2. **Failed `orderbook_bbo()` poll places quotes blind, bypassing crossed-touch checks and fabricating fills on the next poll.**
   ```python
           try:
               mkt_bid, mkt_ask = orderbook_bbo(c, args.ticker)
           except Exception as e:  # noqa: BLE001 - a failed poll logs, not dies
               print(f"  !! orderbook fetch failed: {e}", file=sys.stderr)
               mkt_bid, mkt_ask = None, None
   ```
   ```python
           if self.our_bid is None and self.our_ask is None and not halt \
                   and fair_c is not None:
               ...
               if bid is not None and mkt_ask_c is not None \
                       and bid >= mkt_ask_c:
                   events.append("no_quote:crossed_bid")
                   bid = None
               if ask is not None and mkt_bid_c is not None \
                       and ask <= mkt_bid_c:
                   events.append("no_quote:crossed_ask")
                   ask = None
               self.our_bid, self.our_ask = bid, ask
   ```
   `run_live` conflates an orderbook fetch exception with a genuinely empty book (`None, None`). If `orderbook_bbo` fails on poll $t$, `step()` skips both `mkt_ask_c is not None` / `mkt_bid_c is not None` cross checks and places `our_bid` / `our_ask` blind. When `orderbook_bbo` recovers on poll $t+1$, if the live book was already across our quote (e.g. `our_ask = 52` while the market sat at `60/62`), `check_fills` credits a fake maker fill at `52c`. Track `book_ok` separately and skip placement when `not book_ok`.

3. **5-minute BBO-only polling (`poll_sec = 300` in `H-097`) erases adverse-selection fills on wide-spread Kalshi books and records them as clean `cancel:fair_move` cancels.**
   ```python
       def check_fills(self, our_bid_c, our_ask_c, mkt_bid_c, mkt_ask_c):
           ...
           if (our_ask_c is not None and mkt_bid_c is not None
                   and mkt_bid_c > our_ask_c):
               f = self._fill("sell", our_ask_c)
   ```
   Suppose `mkt_bid=70, mkt_ask=78`, `fair=75`, `our_ask=77`. BTC jumps (`fair -> 80`), a taker sweeps the ask side from `77c` through `83c` (`mkt_ask -> 84`), and maker bids move up to `76c` (new book `76/84`, 8c wide). In reality your `77c` ask was lifted and is 3c underwater at mid `80c`. On the next 5-minute poll, `mkt_bid_c (76) > our_ask_c (77)` is `False`, and step 3 logs `cancel:fair_move` — pretending you cancelled for free. On wide Kalshi tail books, requiring the *opposite* side's BBO (`mkt_bid`) to cross `our_ask` without checking trade prints (`get_trades` since last poll) systematically undercounts adverse fills and overstates paper P&L on the H-097 arming gate.

4. **IEEE-754 float overshoot in `math.ceil` / `math.floor` miscomputes maker fees and integer quote ticks.**
   ```python
           fee_c = math.ceil(self.maker_fee_coeff * n * (price_c / 100.0)
                             * (1.0 - price_c / 100.0) * 100.0) \
               if self.maker_fee_coeff else 0
   ```
   ```python
           bid = math.floor(fair_c - half - skew)
           ask = math.ceil(fair_c + half - skew)
   ```
   - For `maker_fee_coeff=0.07, n=4, price_c=50` (or Kalshi's standard maker coeff `0.0175, n=16, price_c=50`), exact fee is `7c`, but the float expression evaluates to `7.000000000000001` and `math.ceil` charges `8c`.
   - For `fair_c=6.6, min_half_c=2.6, position=0`, exact bid is `4`, but `6.6 - 2.6 == 3.9999999999999996` and `math.floor` returns `3`. Use `Decimal` (or round away float epsilon before `floor`/`ceil`).

5. **`age_min` is off by one poll in `run_synthetic`, and `max_lifetime` is bypassed on fill polls and unreachable in `run_live` under H-097 / defaults.**
   ```python
           events, halt, placed = q.step(
               fair, args.fair_uncertainty_c, mkt_bid, mkt_ask,
               args.side, age_min, i * args.poll_sec / 60.0,
               args.max_paper_loss_c)
           ...
           if placed:
               age_min = 0.0
           else:
               age_min += args.poll_sec / 60.0
   ```
   ```python
           if fills:
               self.our_bid = self.our_ask = None
           ...
           if ((self.our_bid is not None or self.our_ask is not None)
                   and self.placed_fair is not None and not halt
                   and fair_c is not None):
               reason = self.cancel_reason(self.placed_fair, fair_c,
                                           age_min, elapsed_min)
   ```
   - In `run_synthetic`, poll `i=0` places a quote and sets `age_min = 0.0`, so poll `i=1` (`t = poll_sec`) passes `age_min = 0.0` instead of `poll_sec / 60.0`. Every `repeg_timer` fires one full poll late (e.g. 20 min instead of 15 min at `poll_sec = 300`), disagreeing with `run_live`.
   - In `step()`, if a fill occurs on the poll where `elapsed_min >= max_lifetime_min`, step 1 clears `our_bid = our_ask = None`, skipping step 3 (`halt` stays `False`) so step 4 places a new quote *after* `max_lifetime_min` expired.
   - In `run_live`, whenever `duration_min <= max_lifetime_min` (true for CLI defaults `30 <= 120` and `H-097` `240 <= 240`), `if elapsed_min >= args.duration_min: break` exits before `step()` runs, leaving working `our_bid_c` / `our_ask_c` uncancelled in the final `maker_quotes.jsonl` row.

6. **CLI validation permits self-crossed quotes (`bid == ask`), every-poll cancel loops, and `NaN`/`inf` crashes.**
   ```python
       if a.fair_uncertainty_c < 0 or a.min_half_spread_c < 0 or a.k < 0:
           ap.error("spread parameters must be >= 0")
       if a.skew_per_c < 0 or a.fair_move_cancel_c < 0:
           ap.error("--skew-per-c and --fair-move-cancel-c must be >= 0")
   ```
   - `--min-half-spread-c 0 --fair-uncertainty-c 0` passes validation and produces `bid == ask == 50` at `fair_c=50.0` (self-crossing).
   - `--fair-move-cancel-c 0` passes validation and triggers `abs(fair_c - placed_fair_c) >= 0.0` (`cancel:fair_move`) on every poll.
   - Any `nan` or `inf` float CLI flag passes `< 0` / `<= 0` checks (`NaN < 0` is `False`) and crashes mid-run in `math.floor`/`math.ceil` with unhandled `ValueError` / `OverflowError`. Check `math.isfinite` on all float flags and require `min_half_spread_c > 0`, `fair_move_cancel_c > 0`.

---

### 2. MINORs

1. **`run_synthetic` appends to the production `results/maker_quotes.jsonl` file (lines 83, 536-539):** Synthetic replay rows land in the same JSONL file used for paper-quoting gate reviews; anything summarizing `maker_quotes.jsonl` without filtering `not r.get("synthetic")` will mix synthetic runs into live paper results.
2. **One-sided stub books can false-trip `cancel_all:paper_loss_cap` (lines 291-302):** If we are short YES at 20c (`position = -15`) and YES crashes toward 0c so `mkt_bid_c` empties out (`None`) while a stub `99c` ask remains on the book, `mark` falls back to `mkt_ask_c = 99` and halts on a phantom loss when the trade actually won.
3. **Misleading / missing `no_quote` events (lines 341-345):** When `position == 0` and both sides fall outside `[1, 99]`, `raw_bid is None and raw_ask is None` logs `"no_quote:inventory_cap"`. Conversely, under `--side sell` (`soft_cap=3, hard_cap=5, quote_size=2`), at `position = -4`, `quotes()` returns `(bid, None)` and `_side_allowed` strips `bid`, quoting nothing with no `no_quote` event logged.
4. **Sub-cent `orderbook_fp` rounding in `orderbook_bbo` (line 131):** `round(max(...) * 100)` loses sub-cent ticks on Kalshi subpenny series (e.g. a `0.2960` NO bid = `70.4c` YES ask rounds to `70c`, falsely rejecting a `70c` bid as `crossed_bid`).
5. **`self.placed_fair` not cleared on fill or `paper_loss_cap` (lines 287-288, 301):** Unlike step 3 and `kill_switch`, step 1 and step 2 set `our_bid = our_ask = None` without clearing `placed_fair`.

---

### 2b. PONYTAIL Pass

1. **Triplicated mark-price block (`step` lines 291-297, `run_live` lines 437-442, `run_synthetic` lines 518-523):** Collapse all three 6-line `if/elif/elif` blocks into one 3-line helper `_mark_c(bid, ask)` (or return `mark` from `step()`).
2. **Duplicated `PaperQuoter` construction and JSONL row emission (`run_live` lines 390-396, 443-456 vs `run_synthetic` lines 485-491, 524-540):** Add `PaperQuoter.from_args(args)` and a shared `_emit_row(...)` helper to cut ~35 duplicated lines.
3. **Redundant `--preset` and `--hypothesis` flags (lines 92-96, 446, 807-808):** `PRESETS` has one entry (`"H-097"`, a hypothesis ID), yet running `--preset H-097` logs `"hypothesis": null` unless `--hypothesis H-097` is also passed. Either key presets off `--hypothesis` (delete `--preset` and `_preset_defaults` if unnecessary, or default `a.hypothesis = a.hypothesis or a.preset`).
4. **Re-implemented `read_only_client()` and `orderbook_bbo()` (lines 99-135):** Duplicates key loading + prod-URL check from `live_trade.client()` and `orderbook_fp` parsing from `hypothesis_reads.book()`. Put the read-only client + `orderbook_fp` BBO helper in `kalshi_client.py` (which is already imported on line 80) instead of maintaining a copy of `100 - nb` parsing here.
5. **Manual `NamedTemporaryFile(delete=False)` + `os.unlink` loop in `selftest()` (lines 723-755):** Replace the three `NamedTemporaryFile` blocks + cleanup loop with one `with tempfile.TemporaryDirectory() as td:` block using `(Path(td) / ...).write_text(...)`.

---

### 3. Cannot Judge From the Diff Alone

1. **`kalshi_client.KalshiClient` behavior:**
   - Whether `KalshiClient` configures an HTTP request timeout; if not, a stalled `get_orderbook` call in `run_live` blocks indefinitely past `--max-age-min` and `--duration-min`.
   - Whether `get_orderbook(ticker, depth=10)` returns the 10 *highest* bids in `orderbook_fp` (standard Kalshi v2 behavior) vs slicing the first 10 elements of an ascending list, and whether `get_trades` is available on `KalshiClient` to fix intra-poll sweep detection.
2. **`scanner/quoting.md` and H-097 fee schedule:**
   - Whether `quoting.md §4` defines `--max-lifetime-min` as per-quote unfilled age (reset on fill) or session-wide lifetime.
   - Whether H-097's target Kalshi series charges a maker fee (`maker_fee_coeff > 0`); `PRESETS["H-097"]` leaves `maker_fee_coeff` at `0.0`.

VERDICT: BLOCKER

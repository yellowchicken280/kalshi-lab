# Code review — revamp-4e-maker-quote (2026-11-21)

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
index 0000000..7b78218
--- /dev/null
+++ b/scanner/maker_quote.py
@@ -0,0 +1,511 @@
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
+* Inventory bands: |pos| <= soft_cap quotes both sides at full size;
+  soft_cap < |pos| <= hard_cap quotes only the reducing side; |pos| =
+  hard_cap quotes nothing. Quote size per order is --quote-size.
+* Stale-quote cancels: fair moved >= --fair-move-cancel-c since the
+  quote was placed; every --max-age-min minutes (re-peg); the quote's
+  lifetime exceeds --max-lifetime-min; the kill-switch file appears; or
+  hypothetical paper loss exceeds --max-paper-loss-c (default 1000c =
+  the $10/day kill, paper form).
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
+                 max_age_min=15, max_lifetime_min=120):
+        self.min_half_c = min_half_c
+        self.k = k
+        self.skew_per_c = skew_per_c
+        self.soft_cap = soft_cap
+        self.hard_cap = hard_cap
+        self.quote_size = quote_size
+        self.fair_move_cancel_c = fair_move_cancel_c
+        self.max_age_min = max_age_min
+        self.max_lifetime_min = max_lifetime_min
+        self.position = 0
+        self.cash_c = 0.0
+        self.fills = []
+        self.cancels = []
+
+    def half_spread(self, uncertainty_c):
+        return max(self.min_half_c, self.k * uncertainty_c)
+
+    def quotes(self, fair_c, uncertainty_c):
+        """(bid_c|None, ask_c|None) after skew + inventory bands."""
+        half = self.half_spread(uncertainty_c)
+        skew = self.skew_per_c * self.position
+        bid = round(fair_c - half - skew, 2)
+        ask = round(fair_c + half - skew, 2)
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
+            out.append(self._fill("buy", our_bid_c))
+        if (our_ask_c is not None and mkt_bid_c is not None
+                and mkt_bid_c > our_ask_c):
+            out.append(self._fill("sell", our_ask_c))
+        return out
+
+    def _fill(self, side, price_c):
+        n = self.quote_size
+        if side == "buy":
+            self.position += n
+            self.cash_c -= price_c * n
+        else:
+            self.position -= n
+            self.cash_c += price_c * n
+        fill = {"side": side, "price_c": price_c, "count": n,
+                "position": self.position, "cash_c": round(self.cash_c, 2)}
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
+
+def _read_fair(args):
+    if args.fair_file:
+        return float(json.loads(Path(args.fair_file).read_text())["fair_c"])
+    return args.fair_cents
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
+                    max_lifetime_min=args.max_lifetime_min)
+    c = read_only_client()
+    t0 = time.monotonic()
+    placed_fair = None
+    placed_at = None
+    our_bid = our_ask = None
+    polls = 0
+    while True:
+        elapsed_min = (time.monotonic() - t0) / 60.0
+        if elapsed_min >= args.duration_min:
+            break
+        fair = _read_fair(args)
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
+            our_bid = our_ask = None
+            halt = True
+        elif mkt_bid is not None and mkt_ask is not None:
+            fills = q.check_fills(our_bid, our_ask, mkt_bid, mkt_ask)
+            events += [f"fill:{f['side']}@{f['price_c']}x{f['count']}"
+                       for f in fills]
+            if fills:
+                our_bid = our_ask = None  # re-quote below at new state
+            if q.paper_pnl_c((mkt_bid + mkt_ask) / 2) <= -args.max_paper_loss_c:
+                events.append("cancel_all:paper_loss_cap")
+                our_bid = our_ask = None
+                halt = True
+        # Stale-quote cancel on the working quotes (fair move / timer /
+        # lifetime); a cancel falls through to re-placement below.
+        if (our_bid is not None or our_ask is not None) \
+                and placed_fair is not None and not halt:
+            age = (time.monotonic() - placed_at) / 60.0
+            reason = q.cancel_reason(placed_fair, fair, age, elapsed_min)
+            if reason:
+                events.append(f"cancel:{reason}")
+                our_bid = our_ask = None
+                placed_fair = None
+        # (Re-)place when nothing is working (first poll, after a fill,
+        # after a cancel). Cancel-all (halt) never re-quotes.
+        if our_bid is None and our_ask is None and not halt:
+            bid, ask = _side_allowed(args.side, *q.quotes(
+                fair, args.fair_uncertainty_c))
+            our_bid, our_ask = bid, ask
+            placed_fair, placed_at = fair, time.monotonic()
+            if bid is None and ask is None:
+                events.append("no_quote:inventory_cap")
+        row = {"ts": datetime.now(timezone.utc).isoformat(),
+               "paper_only": True, "ticker": args.ticker,
+               "hypothesis": args.hypothesis, "preset": args.preset,
+               "fair_c": fair, "fair_source": args.fair_file or "cli",
+               "mkt_bid_c": mkt_bid, "mkt_ask_c": mkt_ask,
+               "our_bid_c": our_bid, "our_ask_c": our_ask,
+               "position": q.position, "cash_c": round(q.cash_c, 2),
+               "events": events}
+        OUT.parent.mkdir(parents=True, exist_ok=True)
+        with open(OUT, "a") as f:
+            f.write(json.dumps(row) + "\n")
+        polls += 1
+        print(json.dumps(row))
+        if halt:
+            print("paper quoting halted (cancel-all) — no re-quote until "
+                  "reviewed")
+            break
+        time.sleep(args.poll_sec)
+    print(f"paper quoting done: {polls} polls, position {q.position}, "
+          f"cash {q.cash_c:.2f}c, {len(q.fills)} fills -> {OUT}")
+    return 0
+
+
+def run_synthetic(args):
+    """Replay a JSON list of {bid_c, ask_c, fair_c?} snapshots as polls.
+    Same engine, no network — the selftest path and the replay path."""
+    snaps = json.loads(Path(args.synthetic).read_text())
+    q = PaperQuoter(min_half_c=args.min_half_spread_c, k=args.k,
+                    skew_per_c=args.skew_per_c, soft_cap=args.soft_cap,
+                    hard_cap=args.hard_cap, quote_size=args.quote_size,
+                    fair_move_cancel_c=args.fair_move_cancel_c,
+                    max_age_min=args.max_age_min,
+                    max_lifetime_min=args.max_lifetime_min)
+    our_bid = our_ask = None
+    placed_fair = None
+    age_min = 0.0
+    rows = []
+    for i, s in enumerate(snaps):
+        fair = float(s.get("fair_c", args.fair_cents))
+        mkt_bid, mkt_ask = s.get("bid_c"), s.get("ask_c")
+        events = []
+        fills = q.check_fills(our_bid, our_ask, mkt_bid, mkt_ask)
+        events += [f"fill:{f['side']}@{f['price_c']}x{f['count']}"
+                   for f in fills]
+        if fills:
+            our_bid = our_ask = None
+        # Stale-quote cancel on the working quotes; falls through to
+        # re-placement below in the same poll.
+        if (our_bid is not None or our_ask is not None) \
+                and placed_fair is not None:
+            reason = q.cancel_reason(placed_fair, fair, age_min,
+                                     i * args.poll_sec / 60.0)
+            if reason:
+                events.append(f"cancel:{reason}")
+                our_bid = our_ask = None
+                placed_fair = None
+        if our_bid is None and our_ask is None:
+            bid, ask = _side_allowed(args.side, *q.quotes(
+                fair, args.fair_uncertainty_c))
+            our_bid, our_ask = bid, ask
+            placed_fair = fair
+            age_min = 0.0
+            if bid is None and ask is None:
+                events.append("no_quote:inventory_cap")
+        age_min += args.poll_sec / 60.0
+        row = {"ts": datetime.now(timezone.utc).isoformat(),
+               "paper_only": True, "ticker": args.ticker,
+               "synthetic": True, "poll": i,
+               "fair_c": fair, "mkt_bid_c": mkt_bid, "mkt_ask_c": mkt_ask,
+               "our_bid_c": our_bid, "our_ask_c": our_ask,
+               "position": q.position, "cash_c": round(q.cash_c, 2),
+               "events": events}
+        rows.append(row)
+    OUT.parent.mkdir(parents=True, exist_ok=True)
+    with open(OUT, "a") as f:
+        for r in rows:
+            f.write(json.dumps(r) + "\n")
+    for r in rows:
+        print(json.dumps(r))
+    print(f"synthetic replay done: {len(rows)} polls, position "
+          f"{q.position}, {len(q.fills)} fills -> {OUT}")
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
+    bid, ask = q.quotes(50.0, 19.0)
+    check("half-spread max(2, 0.15*19)=2.85",
+          bid == 47.15 and ask == 52.85)
+    # 2. Floor binds when uncertainty is small: half = 2.
+    bid, ask = q.quotes(50.0, 5.0)
+    check("min half-spread floor 2c binds", bid == 48.0 and ask == 52.0)
+    # 3. Skew: long 3 (inside the soft cap) shifts both quotes down
+    # 1.5c (0.5 * 3).
+    q.position = 3
+    bid, ask = q.quotes(50.0, 5.0)
+    check("long 3 skews both quotes down 1.5c",
+          bid == 46.5 and ask == 50.5)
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
+    # 15. End-to-end synthetic replay: fair jumps through the ask on
+    # poll 2, so the resting bid fills and the engine re-quotes skewed.
+    q4 = PaperQuoter()
+    snaps = [{"bid_c": 48, "ask_c": 52, "fair_c": 50},
+             {"bid_c": 48, "ask_c": 52, "fair_c": 50},
+             {"bid_c": 40, "ask_c": 41, "fair_c": 42}]
+    our_bid = our_ask = None
+    filled_at = None
+    for i, s in enumerate(snaps):
+        f = q4.check_fills(our_bid, our_ask, s["bid_c"], s["ask_c"])
+        if f:
+            filled_at = i
+            our_bid = our_ask = None
+        if our_bid is None and our_ask is None:
+            our_bid, our_ask = q4.quotes(s["fair_c"], 5.0)
+    check("synthetic replay fills when the market crashes through",
+          filled_at == 2 and q4.position == 2)
+    print("selftest: " + ("ALL OK" if ok else "FAILURES — see above"))
+    return 0 if ok else 1
+
+
+def main(argv):
+    # Presets set defaults before parsing so explicit flags override them.
+    preset = None
+    if "--preset" in argv:
+        i = argv.index("--preset")
+        if i + 1 < len(argv):
+            preset = argv[i + 1]
+    defaults = dict(PRESETS.get(preset, {}))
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
+    if a.selftest:
+        return selftest()
+    if a.synthetic:
+        if a.fair_cents is None and not a.fair_file:
+            ap.error("--synthetic needs --fair-cents (or snapshots with "
+                     "fair_c on every row)")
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

1. **`run_live` skips `check_fills` and `max_paper_loss_c` whenever one side of the book is empty.**
   ```python
        elif mkt_bid is not None and mkt_ask is not None:
            fills = q.check_fills(our_bid, our_ask, mkt_bid, mkt_ask)
            ...
            if q.paper_pnl_c((mkt_bid + mkt_ask) / 2) <= -args.max_paper_loss_c:
   ```
   On Kalshi tail contracts (including H-097's +1-sigma leg) and during directional sweeps, one side of `orderbook_fp` is frequently empty (`mkt_bid is None` or `mkt_ask is None`). If we rest `our_ask = 75` and buyers sweep all asks off the book (`mkt_bid = 85, mkt_ask = None`), `our_ask` traded strictly through, yet `run_live` skips `check_fills` completely (even though `PaperQuoter.check_fills` already guards `None` per side). Worse, if we hold a losing position when the book goes one-sided deep ITM/OTM (`mkt_bid = 99, mkt_ask = None` or `mkt_bid = None, mkt_ask = 1`), the `max_paper_loss_c` kill switch never fires.

2. **Fractional-cent quotes (`round(..., 2)`) and unclamped prices outside `[1, 99]` produce false strictly-through fills and impossible prices.**
   ```python
        return round(max(p for p, _ in lvls) * 100)
   ...
        bid = round(fair_c - half - skew, 2)
        ask = round(fair_c + half - skew, 2)
   ```
   - **False fills at the touch:** Standard Kalshi contracts (`KXBTCD`, etc.) require integer-cent ticks `1..99`, and `orderbook_bbo` rounds book levels to integer cents. Leaving `bid`/`ask` at fractional cents (e.g. `fair=16.5, half=2.0 -> bid=14.5, ask=18.5` in the docstring example, or `47.15 / 52.85` with `k=0.15`) breaks the strictly-through fill rule: a conservative maker must quote `floor(bid)=14` and `ceil(ask)=19`, where `mkt_ask=14` or `mkt_bid=19` is **at-the-touch** (must not fill), yet `14 < 14.5` and `19 > 18.5` evaluate `True` and credit fills at un-placeable prices. (Conversely, on subpenny Kalshi markets, `orderbook_bbo`'s `round(... * 100)` strips subpennies from the book.)
   - **Out-of-bounds quotes:** `quotes()` never clamps/suppresses quotes outside `[1, 99]`. Near 0c/100c with skew (e.g. `fair=99, half=2, pos=-6, skew=-3 -> bid=100.0`, or `fair=1, half=2, pos=6, skew=3 -> ask=0.0`), it emits `bid >= 100` or `ask <= 0`, which fills against any valid book (`99 < 100`, `1 > 0`) at impossible prices.

3. **Quotes are placed across the live book (`our_bid >= mkt_ask` or `our_ask <= mkt_bid`) with no `post_only` rejection or clamping.**
   ```python
        if our_bid is None and our_ask is None and not halt:
            bid, ask = _side_allowed(args.side, *q.quotes(
                fair, args.fair_uncertainty_c))
            our_bid, our_ask = bid, ask
   ```
   A Kalshi `post_only` maker order at `our_bid >= mkt_ask` or `our_ask <= mkt_bid` is rejected immediately (and without `post_only` executes immediately as a taker at the touch + taker fee, not as a maker at our limit price on a later poll). Whenever `--fair-cents` is static or lags a market move — e.g. `fair=50`, book jumps to `60/62`, `our_ask=52` fills on poll `k` — the same poll immediately "rests" a new `our_ask=53` *below* `mkt_bid=60`, logging a bogus maker fill at `53c` on poll `k+1` (7c worse than the `60c` bid on an order `post_only` would reject).

4. **`max_lifetime` cancels and immediately re-quotes on the same poll (then cancels/re-quotes every poll forever) instead of halting.**
   ```python
            reason = q.cancel_reason(placed_fair, fair, age, elapsed_min)
            if reason:
                events.append(f"cancel:{reason}")
                our_bid = our_ask = None
                placed_fair = None
        if our_bid is None and our_ask is None and not halt:
            bid, ask = _side_allowed(args.side, *q.quotes(
                fair, args.fair_uncertainty_c))
            our_bid, our_ask = bid, ask
   ```
   In both `run_live` and `run_synthetic`, when `elapsed_min >= max_lifetime_min`, `cancel_reason` returns `"max_lifetime"`, clears `our_bid`/`our_ask`, does **not** set `halt = True`, and immediately falls through to re-place a fresh quote in the same poll. Because `elapsed_min` never resets, every subsequent poll still checks fills on that quote, emits `"cancel:max_lifetime"`, and re-places again — turning "cancel unfilled after 4h" into a 1-poll re-peg.

5. **Inventory cap logic can breach `hard_cap` and freezes the reducing side once `|pos| >= hard_cap`.**
   ```python
        if abs(self.position) >= self.hard_cap:
            return None, None
        if abs(self.position) <= self.soft_cap:
            return bid, ask
        # Reducing side only: long -> sell (ask) only; short -> buy only.
        return (None, ask) if self.position > 0 else (bid, None)
   ```
   - `_fill` always trades `n = self.quote_size` without clamping order size to `hard_cap - abs(position)`, so e.g. `--soft-cap 3 --hard-cap 3 --quote-size 2` fills `0 -> 2 -> 4 > hard_cap` (or `--quote-size 6 --hard-cap 5` breaches `hard_cap` on fill 1).
   - Once `abs(position) >= hard_cap` (e.g. `--soft-cap 3 --hard-cap 4 --quote-size 2` reaching `pos = 4`), `quotes()` returns `(None, None)` *before* the reducing-side branch, permanently suppressing the **reducing** quote too (`no_quote:inventory_cap` forever). Even the docstring contradicts itself (`soft_cap < |pos| <= hard_cap quotes only the reducing side; |pos| = hard_cap quotes nothing`).

6. **`--preset=H-097` silently ignores all preset parameters while stamping `"preset": "H-097"` in the output JSONL.**
   ```python
    preset = None
    if "--preset" in argv:
        i = argv.index("--preset")
        if i + 1 < len(argv):
            preset = argv[i + 1]
    defaults = dict(PRESETS.get(preset, {}))
   ```
   `argparse` accepts `--preset=H-097` and sets `a.preset = "H-097"`, but `"--preset" in argv` is `False`. The script silently runs `--side both` (quoting YES bids as well as asks!), `poll_sec=60`, `duration_min=30`, `max_lifetime_min=120` while logging `"preset": "H-097"` on every row.

7. **Unhandled `--fair-file` exceptions/NaNs in `run_live`, and broken `--synthetic` fair handling.**
   ```python
   def _read_fair(args):
       if args.fair_file:
           return float(json.loads(Path(args.fair_file).read_text())["fair_c"])
       return args.fair_cents
   ```
   ```python
        fair = float(s.get("fair_c", args.fair_cents))
   ```
   ```python
    if a.synthetic:
        if a.fair_cents is None and not a.fair_file:
            ap.error("--synthetic needs --fair-cents (or snapshots with "
                     "fair_c on every row)")
   ```
   - In `run_live`, `orderbook_bbo` is wrapped in `try/except`, but `_read_fair` is not: a non-atomic truncate-and-write by the fair producer raises `JSONDecodeError` and kills a multi-hour run. `fair` is also never checked for `math.isfinite(fair)` and `0 <= fair <= 100` (`NaN` makes cancel/fill comparisons silently `False` and writes non-standard `NaN` JSON).
   - Running the exact docstring command `python maker_quote.py --synthetic FILE.json` (with `fair_c` on every snapshot) fails `ap.error(...)` at line 496; passing `--synthetic FILE.json --fair-file f.json` passes line 495 and crashes at line 314 with `TypeError: float(None)` because `run_synthetic` ignores `_read_fair`.

---

### 2. MINORs

1. **No staleness check on `--fair-file`:** If the external fair feed dies, `run_live` keeps quoting off a frozen `fair_c` indefinitely without checking file `mtime` or a timestamp field in the JSON.
2. **Misleading end-of-run summary & missing marked P&L in logs:** Line 294 prints `position {q.position}, cash {q.cash_c:.2f}c` without marked P&L (`cash_c` alone looks like `-150c` after buying 2 @ 75c even at flat P&L), and JSONL rows omit `paper_pnl_c`.
3. **Unclamped sleep & unvalidated CLI bounds:** `time.sleep(args.poll_sec)` sleeps a full `poll_sec` (300s in H-097) past `duration_min`; CLI args are not checked for `0 <= soft_cap <= hard_cap`, `quote_size > 0`, `poll_sec > 0`, `fair_uncertainty_c >= 0`.

---

### 2b. PONYTAIL Pass

1. **Triplicated poll state machine across `run_live` (lines 240–280), `run_synthetic` (lines 316–346), and `selftest` #15 (lines 439–447) — [BLOCKER-class: sits on fill & kill-switch path].**
   - Re-implementing the per-poll transition in three places already caused `run_synthetic` to omit the `max_paper_loss_c` kill switch (`cancel_all:paper_loss_cap`) and `_read_fair`, `run_live` vs `run_synthetic` to diverge on one-sided books, and `selftest` to never exercise `run_synthetic`.
   - **Simpler alternative:** Put one poll transition in `PaperQuoter.step(fair_c, uncertainty_c, mkt_bid_c, mkt_ask_c, side, age_min, elapsed_min, max_paper_loss_c)` returning `(our_bid, our_ask, events, halt)`. Collapse `run_live`, `run_synthetic`, and `selftest` #15 to call `q.step(...)` (~45 lines removed, zero live/replay divergence).
2. **Hand-rolled `--preset` argv scan (lines 456–460) — [BLOCKER-class: causes BLOCKER 6].**
   - **Simpler alternative:** Use stdlib `argparse.ArgumentParser(add_help=False)` + `parse_known_args(argv)` for `--preset`, then `ap.set_defaults(**PRESETS.get(known.preset, {}))`.
3. **Dead attribute `self.cancels = []` (line 143).**
   - Never appended to or read anywhere. Delete line 143.

---

### 3. Cannot Judge From Diff Alone

1. **`scanner/quoting.md` & `hypotheses.md` (H-097):**
   - Whether Kalshi maker fees apply to the target series (e.g. `KXBTCD` charges maker fees `ceil(0.0175 * C * P * (1 - P))` on Kalshi; `_fill` / `paper_pnl_c` currently assume zero fees).
   - Whether `quoting.md` §3 intends `|pos| == hard_cap` to quote the reducing side or freeze completely, and whether §2 specifies rejecting vs clamping (`mkt_ask - 1` / `mkt_bid + 1`) when a computed maker quote crosses the touch.
   - Whether any target contracts use Kalshi subpenny pricing (`0.1c` ticks in `orderbook_fp`) vs standard `1c` integer ticks.
2. **`kalshi_client.py` (`KalshiClient`):**
   - Whether `KalshiClient(env="prod", ...)` still uses `"elections.kalshi"` in `c.base` (vs `api.kalshi.com`), whether `get_orderbook` sets an HTTP timeout so `run_live` cannot hang forever, and the exact schema of `orderbook_fp`.

VERDICT: BLOCKER

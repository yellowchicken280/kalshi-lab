# Code review — spr003 fomc snapshot tool v2 (2026-10-22)

- model: gemini-4-argon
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
diff --git a/scanner/spr003_fomc_snapshot.py b/scanner/spr003_fomc_snapshot.py
new file mode 100644
index 0000000..413e4b7
--- /dev/null
+++ b/scanner/spr003_fomc_snapshot.py
@@ -0,0 +1,136 @@
+#!/usr/bin/env python3
+"""SPR-003 FOMC snapshot: executable books for the October and December
+KXFEDDECISION legs plus CME FedWatch probabilities for both meetings.
+
+One JSON per run (default: results/spr003_fomc_snapshot-<UTC ts>.json):
+  {ts_utc, legs: {ticker: {event, status, yes_bid_c, yes_bid_sz,
+   yes_ask_c, yes_ask_sz, mid_c, spread_c, yes_bids_top5,
+   yes_asks_top5}}, leg_sums_c, fedwatch: {...}}
+
+leg_sums_c per event: mid_sum_c over the legs that have a mid, with
+n_mid/n_total counts (a one-sided tail leg has no mid — the sum must
+say so, not silently drop it), plus the bracket bid_sum_c (missing
+bid = 0) <= ~100 <= ask_sum_c (missing ask = 100).
+
+Legs are queried per event WITHOUT a status filter so post-decision
+reads keep the October legs (with their settled status recorded)
+instead of silently dropping them: every read in the H-033 window
+(2026-10-22 baseline, Oct 27 refresh, Oct 28/29 post-decision) has
+the identical shape. Read-only.
+"""
+import argparse
+import json
+import sys
+from datetime import datetime, timezone
+from pathlib import Path
+
+sys.path.insert(0, str(Path(__file__).resolve().parent))
+from live_trade import client  # noqa: E402
+
+EVENTS = ("KXFEDDECISION-26OCT", "KXFEDDECISION-26DEC")
+MEETINGS = ("2026-10-28", "2026-12-09")
+RESULTS = Path(__file__).resolve().parent / "results"
+
+
+def top_of_book(c, ticker):
+    """Executable top of book from orderbook_fp (lists are bids,
+    ascending; best = last). YES ask = 1 - best NO bid. Cents + sizes,
+    plus top-5 depth both sides (YES asks derived as 1 - NO bid)."""
+    ob = c.get_orderbook(ticker).get("orderbook_fp") or {}
+    yd = ob.get("yes_dollars") or []
+    nd = ob.get("no_dollars") or []
+    out = {"yes_bid_c": None, "yes_bid_sz": None,
+           "yes_ask_c": None, "yes_ask_sz": None,
+           "mid_c": None, "spread_c": None,
+           "yes_bids_top5": [], "yes_asks_top5": []}
+    if yd:
+        out["yes_bid_c"] = round(float(yd[-1][0]) * 100, 2)
+        out["yes_bid_sz"] = float(yd[-1][1])
+        out["yes_bids_top5"] = [[round(float(p) * 100, 2), float(s)]
+                                for p, s in yd[-5:]][::-1]
+    if nd:
+        out["yes_ask_c"] = round((1 - float(nd[-1][0])) * 100, 2)
+        out["yes_ask_sz"] = float(nd[-1][1])
+        out["yes_asks_top5"] = [[round((1 - float(p)) * 100, 2), float(s)]
+                                for p, s in nd[-5:]][::-1]
+    if out["yes_bid_c"] is not None and out["yes_ask_c"] is not None:
+        out["mid_c"] = round((out["yes_bid_c"] + out["yes_ask_c"]) / 2, 2)
+        out["spread_c"] = round(out["yes_ask_c"] - out["yes_bid_c"], 2)
+    return out
+
+
+def list_legs(c):
+    legs = {}
+    for event in EVENTS:
+        resp = c.list_markets(event_ticker=event, limit=200)
+        for m in resp.get("markets", []):
+            legs[m["ticker"]] = (event, m.get("status"))
+    return legs
+
+
+def fedwatch():
+    """Per-meeting isolation: a failed/expired meeting must not take
+    the other meeting's probabilities down with it. FedWatch is a
+    flaky third-party scrape (CME resets, FRED outages) — errors are
+    recorded in the snapshot, never raised."""
+    from cme_fedwatch import get_probabilities
+    meetings, errors, trade_date = {}, {}, None
+    for date in MEETINGS:
+        try:
+            probs = get_probabilities(date)
+            trade_date = probs.get("trade_date", trade_date)
+            for m in probs.get("meetings", []):
+                if m["date"] == date:
+                    meetings[date] = m["probabilities"]
+        except Exception as e:  # noqa: BLE001 - recorded in snapshot
+            errors[date] = "%s: %s" % (type(e).__name__, str(e)[:200])
+    out = {"trade_date": trade_date, "meetings": meetings}
+    if errors:
+        out["errors"] = errors
+    return out
+
+
+def leg_sums(legs):
+    sums = {}
+    for row in legs.values():
+        s = sums.setdefault(row["event"], {"mid_sum_c": 0.0, "n_mid": 0,
+                                           "n_total": 0, "bid_sum_c": 0.0,
+                                           "ask_sum_c": 0.0})
+        s["n_total"] += 1
+        s["bid_sum_c"] += row["yes_bid_c"] or 0.0
+        s["ask_sum_c"] += (row["yes_ask_c"] if row["yes_ask_c"] is not None
+                           else 100.0)
+        if row["mid_c"] is not None:
+            s["mid_sum_c"] = round(s["mid_sum_c"] + row["mid_c"], 2)
+            s["n_mid"] += 1
+    for s in sums.values():
+        s["bid_sum_c"] = round(s["bid_sum_c"], 2)
+        s["ask_sum_c"] = round(s["ask_sum_c"], 2)
+    return sums
+
+
+def main():
+    ap = argparse.ArgumentParser()
+    ap.add_argument("--out", default=None)
+    args = ap.parse_args()
+    ts = datetime.now(timezone.utc)
+    c = client()
+    legs = {}
+    for ticker, (event, status) in sorted(list_legs(c).items()):
+        row = {"event": event, "status": status}
+        row.update(top_of_book(c, ticker))
+        legs[ticker] = row
+    snap = {"ts_utc": ts.isoformat(), "legs": legs,
+            "leg_sums_c": leg_sums(legs), "fedwatch": fedwatch()}
+    out = Path(args.out) if args.out else (
+        RESULTS / ("spr003_fomc_snapshot-%s.json"
+                   % ts.strftime("%Y%m%dT%H%M%SZ")))
+    out.parent.mkdir(parents=True, exist_ok=True)
+    out.write_text(json.dumps(snap, indent=1))
+    print(json.dumps({"wrote": str(out), "legs": len(legs),
+                      "leg_sums_c": snap["leg_sums_c"],
+                      "fedwatch_trade_date": snap["fedwatch"]["trade_date"]}))
+
+
+if __name__ == "__main__":
+    main()

```


## Review

### 1. BLOCKERs
None. (Script is read-only.)

### 2. MINORs
- **Post-decision reads lose which leg won (`list_legs`, lines 62–68):** Once an event settles on Kalshi, `status` becomes `"determined"`/`"settled"`/`"finalized"` across *all* legs in the event and the orderbook is empty (`yes_dollars`/`no_dollars` = `[]`). Without recording `m.get("result")` (or `last_price_dollars`) from `list_markets`, the Oct 28/29 post-decision snapshots cannot distinguish the winning leg from losing legs.
- **Silent miss when a meeting date is absent from FedWatch response (`fedwatch`, lines 80–84):**
  ```python
  for m in probs.get("meetings", []):
      if m["date"] == date:
          meetings[date] = m["probabilities"]
  ```
  If `get_probabilities(date)` returns without raising but `date` is no longer in `probs["meetings"]` (e.g., on Oct 28/29 after CME rolls the October meeting off), `meetings[date]` is omitted with no entry in `errors`.
- **Redundant calls to `get_probabilities` (`fedwatch`, lines 78–80):** If `cme_fedwatch.get_probabilities()` already returns all upcoming meetings in `probs["meetings"]` in a single scrape, calling it inside `for date in MEETINGS:` scrapes CME/FRED twice per run.

### 2b. PONYTAIL pass
- **Duplicate top-of-book math (`top_of_book`, lines 46–55):** `yd[-1]` and `nd[-1]` are converted and rounded separately from `yd[-5:]` and `nd[-5:]`, even though `yes_bids_top5[0]` is already `[yes_bid_c, yes_bid_sz]`. Collapse lines 42–55 into:
  ```python
  bids = [[round(float(p) * 100, 2), float(s)] for p, s in yd[-5:]][::-1]
  asks = [[round((1 - float(p)) * 100, 2), float(s)] for p, s in nd[-5:]][::-1]
  yb, ybs = bids[0] if bids else (None, None)
  ya, yas = asks[0] if asks else (None, None)
  ```
- **Single-use `list_legs` helper and intermediate tuple dict (`list_legs` + `main`, lines 62–68, 118–122):** `list_legs` packs `(event, status)` tuples into a dict only for `main` to unpack them into `{"event": event, "status": status}`. Inline the `EVENTS` loop directly in `main`.
- **Inconsistent rounding pass in `leg_sums` (lines 103–108):** `mid_sum_c` is rounded on every addition while `bid_sum_c` and `ask_sum_c` are rounded in a post-loop pass. Round all three in the post-loop pass.

### 3. Missing context
- **`cme_fedwatch.get_probabilities` signature and return behavior:** Cannot verify from the diff whether passing `date` fetches a single meeting or all meetings, or whether it raises vs. returns an empty list when a meeting date has expired.
- **`live_trade.client().get_orderbook` and `list_markets` pagination:** `limit=200` is plenty for a single FOMC meeting's legs, assuming `client()` returns parsed JSON dicts directly.

VERDICT: MINOR

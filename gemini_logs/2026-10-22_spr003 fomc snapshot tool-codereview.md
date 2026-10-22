# Code review — spr003 fomc snapshot tool (2026-10-22)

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
index 0000000..15df574
--- /dev/null
+++ b/scanner/spr003_fomc_snapshot.py
@@ -0,0 +1,119 @@
+#!/usr/bin/env python3
+"""SPR-003 FOMC snapshot: executable books for the October and December
+KXFEDDECISION legs plus CME FedWatch probabilities for both meetings.
+
+One JSON per run (default: results/spr003_fomc_snapshot-<UTC ts>.json):
+  {ts_utc, legs: {ticker: {event, yes_bid_c, yes_bid_sz, yes_ask_c,
+   yes_ask_sz, mid_c, spread_c}}, leg_sums_c, fedwatch: {trade_date,
+   meetings: {date: {probabilities}}}}
+
+Read-only (public orderbook reads + cme-fetwatch: CME settlements/FRED).
+Used for the SPR-003 baseline (2026-10-22), the Oct 27 H-033 baseline
+refresh, and the Oct 28/29 post-decision reads, so every read in the
+H-033 window has the identical shape.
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
+
+
+def top_of_book(c, ticker):
+    """Executable top of book from orderbook_fp (lists are bids, ascending;
+    best = last). YES ask = 1 - best NO bid. Returns cents + sizes, plus
+    the top-5 depth on both sides (YES bids directly; YES asks derived
+    as 1 - NO bid, best-first)."""
+    ob = c.get_orderbook(ticker).get("orderbook_fp") or {}
+    yd = ob.get("yes_dollars") or []
+    nd = ob.get("no_dollars") or []
+    out = {"yes_bid_c": None, "yes_bid_sz": None,
+           "yes_ask_c": None, "yes_ask_sz": None}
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
+    cursor = None
+    while True:
+        params = {"series_ticker": "KXFEDDECISION", "status": "open",
+                  "limit": 200}
+        if cursor:
+            params["cursor"] = cursor
+        resp = c.list_markets(**params)
+        for m in resp.get("markets", []):
+            if m.get("event_ticker") in EVENTS:
+                legs[m["ticker"]] = m.get("event_ticker")
+        cursor = resp.get("cursor")
+        if not cursor:
+            return legs
+
+
+def fedwatch():
+    from cme_fedwatch import get_probabilities
+    out = {}
+    trade_date = None
+    for date in MEETINGS:
+        probs = get_probabilities(date)
+        trade_date = probs.get("trade_date", trade_date)
+        for m in probs.get("meetings", []):
+            if m["date"] == date:
+                out[date] = m["probabilities"]
+    return {"trade_date": trade_date, "meetings": out}
+
+
+def fedwatch_safe():
+    """FedWatch is a flaky third-party scrape (CME resets, FRED outages);
+    a failed pull must not kill the Kalshi baseline. Record the error."""
+    try:
+        return fedwatch()
+    except Exception as e:  # noqa: BLE001 - recorded in snapshot
+        return {"trade_date": None, "meetings": {},
+                "error": "%s: %s" % (type(e).__name__, str(e)[:200])}
+
+
+def main():
+    ap = argparse.ArgumentParser()
+    ap.add_argument("--out", default=None)
+    args = ap.parse_args()
+    ts = datetime.now(timezone.utc)
+    c = client()
+    legs = {}
+    sums = {}
+    for ticker, event in sorted(list_legs(c).items()):
+        row = {"event": event}
+        row.update(top_of_book(c, ticker))
+        legs[ticker] = row
+        if row.get("mid_c") is not None:
+            sums[event] = round(sums.get(event, 0.0) + row["mid_c"], 2)
+    snap = {"ts_utc": ts.isoformat(), "legs": legs,
+            "leg_sums_c": sums, "fedwatch": fedwatch_safe()}
+    out = args.out or ("results/spr003_fomc_snapshot-%s.json"
+                       % ts.strftime("%Y%m%dT%H%M%SZ"))
+    Path(out).write_text(json.dumps(snap, indent=1))
+    print(json.dumps({"wrote": out, "legs": len(legs),
+                      "leg_sums_c": sums,
+                      "fedwatch_trade_date": snap["fedwatch"]["trade_date"]}))
+
+
+if __name__ == "__main__":
+    main()

```


## Review

### 1. BLOCKERs

1. **Post-decision reads will silently drop October legs (`status: "open"` filter)**
```python
        params = {"series_ticker": "KXFEDDECISION", "status": "open",
                  "limit": 200}
```
The docstring states this script is used for *"the Oct 28/29 post-decision reads, so every read in the H-033 window has the identical shape."* After the Oct 28 FOMC decision, `KXFEDDECISION-26OCT` legs are no longer `"open"` (`closed` / `determined` / `settled`). Filtering by `status="open"` will silently drop all October legs on the Oct 28/29 post-decision runs.

2. **`leg_sums_c` silently drops one-sided legs, producing wrong probability sums**
```python
    if out["yes_bid_c"] is not None and out["yes_ask_c"] is not None:
        out["mid_c"] = round((out["yes_bid_c"] + out["yes_ask_c"]) / 2, 2)
...
        if row.get("mid_c") is not None:
            sums[event] = round(sums.get(event, 0.0) + row["mid_c"], 2)
```
Tail rate-decision strikes routinely have an empty bid side (`yes_bid_c = None, yes_ask_c = 1.0`) or empty ask side (deep ITM leg at `yes_bid_c = 99.0, yes_ask_c = None`). When either side is empty, `mid_c` is omitted and `sums[event]` silently excludes those legs — understating the sum by 1c per no-bid tail leg or by ~99c if the winning leg has no ask. If you want executable book sums, sum bids (`sum(yes_bid_c or 0)`) and asks (`sum(yes_ask_c)` only when all legs have asks, or treat missing ask as `100c`) separately, or record how many legs contributed.

3. **All-or-nothing `fedwatch_safe()` loses Dec data when Oct meeting expires**
```python
    for date in MEETINGS:
        probs = get_probabilities(date)
```
On the Oct 29 post-decision run, `"2026-10-28"` is in the past. If `get_probabilities("2026-10-28")` raises on an elapsed meeting date, `fedwatch_safe()` catches at the outer level and discards `"2026-12-09"` probabilities too. Catch per meeting date (or check if a single `get_probabilities()` call already returns all meetings in `probs["meetings"]`).

---

### 2. MINORs

1. **Inconsistent per-leg dict schema**
```python
    out = {"yes_bid_c": None, "yes_bid_sz": None,
           "yes_ask_c": None, "yes_ask_sz": None}
```
`mid_c`, `spread_c`, `yes_bids_top5`, and `yes_asks_top5` are only inserted conditionally (and `yes_bids_top5` / `yes_asks_top5` are omitted from the module docstring schema). Initialize all keys in `out` (`"mid_c": None, "spread_c": None, "yes_bids_top5": [], "yes_asks_top5": []`) so downstream consumers don't `KeyError`.

2. **Relative output path without directory creation**
```python
    out = args.out or ("results/spr003_fomc_snapshot-%s.json"
                       % ts.strftime("%Y%m%dT%H%M%SZ"))
    Path(out).write_text(json.dumps(snap, indent=1))
```
Fails with `FileNotFoundError` after completing all network calls if invoked outside repo root (e.g. `cd scanner && ./spr003_fomc_snapshot.py`) or if `results/` doesn't exist. Anchor default path to `Path(__file__).resolve().parent.parent / "results"` and call `Path(out).parent.mkdir(parents=True, exist_ok=True)`.

---

### 2b. PONYTAIL pass

1. **`fedwatch()` + `fedwatch_safe()` split for a single call site**
`fedwatch()` is only called by `fedwatch_safe()`. Collapse into a single `fedwatch()` with per-meeting `try/except`:
```python
def fedwatch():
    from cme_fedwatch import get_probabilities
    meetings, errors, trade_date = {}, {}, None
    for date in MEETINGS:
        try:
            probs = get_probabilities(date)
            trade_date = probs.get("trade_date", trade_date)
            for m in probs.get("meetings", []):
                if m["date"] == date:
                    meetings[date] = m["probabilities"]
        except Exception as e:  # noqa: BLE001
            errors[date] = f"{type(e).__name__}: {str(e)[:200]}"
    return {"trade_date": trade_date, "meetings": meetings, **({"errors": errors} if errors else {})}
```

2. **`list_legs(c)` paginates the whole `KXFEDDECISION` series to filter 2 events**
If `c.list_markets` accepts `event_ticker` (standard Kalshi `/markets` query param), querying `[m for ev in EVENTS for m in c.list_markets(event_ticker=ev).get("markets", [])]` replaces the 16-line cursor pagination loop with 3 lines and avoids filtering by `status="open"`.

---

### 3. Context Missing from Diff

- **`live_trade.client()` interface**: Cannot verify whether `c.list_markets` passes `event_ticker` through or whether `c.get_orderbook(ticker)` already has a top-of-book parser elsewhere in `scanner/` that is being re-implemented here.
- **`cme_fedwatch.get_probabilities` behavior**: Whether calling it once already populates all upcoming meetings in `probs["meetings"]` (making the loop over `MEETINGS` redundant network calls) and how it behaves on a meeting date that has passed (`2026-10-28` queried on `2026-10-29`).

VERDICT: BLOCKER

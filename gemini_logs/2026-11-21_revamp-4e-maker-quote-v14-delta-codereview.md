# Code review — revamp-4e-maker-quote-v14-delta (2026-11-21)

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
--- a/scanner/maker_quote.py
+++ b/scanner/maker_quote.py
@@ -317,7 +317,10 @@
         return None
     if not isinstance(m, dict):
         return None
-    market = m.get("market", {})
+    # get_market returns {"market": {...}}, but accept an unwrapped
+    # market dict too (round-14 M1): silently returning None on an
+    # unwrapped envelope would disable the status guard on every poll.
+    market = m.get("market") if "market" in m else m
     if not isinstance(market, dict):
         return None
     return market.get("status")
@@ -436,7 +439,7 @@
                 # AttributeError: a non-dict trade record has no .get
                 # (round-12 B1) — skip the record, not the run.
                 continue
-            if oldest_on_page is None:
+            if oldest_on_page is None or ts < oldest_on_page:
                 oldest_on_page = ts
             if latest_ts is None or ts > latest_ts:
                 latest_ts = ts
@@ -2196,10 +2199,11 @@
     check("fair=None at 120 min of window age dies on max_lifetime",
           halt and "cancel:max_lifetime" in ev
           and "cancel:fair_unavailable" not in ev)
-    # 45. Round-4 B5: Go RFC3339Nano fractions (.12, .12345,
-    # .123456789) parse via stdlib fromisoformat (3.11+), and trade
-    # pagination follows the cursor. A naive created_time (no
-    # timezone suffix) is skipped, not assumed UTC (round-8 M1).
+    # 45. Round-4 B5 / round-8 M1: trade timestamps parse via stdlib
+    # fromisoformat (3.11+, including RFC3339Nano fractions), and a
+    # naive created_time is skipped, not assumed UTC. (Fractional
+    # nanoseconds are covered by the _StubTrades whole-second
+    # timestamps only indirectly — the parse itself is stdlib.)
     class _StubNaiveTrades:
         def _request(self, method, path, params=None, body=None):
             return {"trades": [
@@ -2699,7 +2703,9 @@
           q65.observe_mark(49, 99) == 49.0)
     check("tight stub book (1, 2) still takes the mid",
           PaperQuoter().observe_mark(1, 2) == 1.5)
-    # 73. Round-10 M3: pagination hitting max_pages reports ok=False.
+    # 73. Round-10 M3 / round-13 B1: pagination hitting max_pages
+    # advances the anchor (ok=True) — holding it back would wedge it
+    # permanently on newest-first pagination.
     class _StubTruncTrades:
         def __init__(self):
             self.calls = 0
@@ -2727,6 +2733,27 @@
     _yb, _ya = orderbook_bbo(_StubBadQty(), "X")
     check("malformed qty level skipped (best bid 27.0)",
           _yb == 27.0 and _ya == 44.0)
+    # 81. Round-14 M1: market_closed=True cancels working quotes and
+    # halts (and market_status accepts an unwrapped market dict).
+    q69 = PaperQuoter()
+    q69.step(50.0, 5.0, 48, 52, "both", 0.0, 1000.0)
+    ev, halt, placed = q69.step(50.0, 5.0, 48, 52, "both",
+                                60.0, 1000.0, market_closed=True)
+    check("market_closed cancels quotes and halts",
+          halt and "cancel_all:market_closed" in ev
+          and q69.our_bid is None and q69.our_ask is None)
+
+    class _StubUnwrappedMarket:
+        def get_market(self, ticker):
+            return {"ticker": ticker, "status": "closed"}
+    check("market_status reads an unwrapped market dict",
+          market_status(_StubUnwrappedMarket(), "X") == "closed")
+
+    class _StubWrappedMarket:
+        def get_market(self, ticker):
+            return {"market": {"ticker": ticker, "status": "active"}}
+    check("market_status reads the wrapped envelope",
+          market_status(_StubWrappedMarket(), "X") == "active")
     # 80. Round-13 B1: re-fetched (already-consumed) prints must not
     # overwrite a newer book mark. A (72, 76) book marks 74; a later
     # poll with a widened (72, 99) book and only the stale 95c print

```


## Review

### 1. BLOCKERs
None.

### 2. MINORs
- **Unwrapped fallback in `market_status` accepts error envelopes and non-`str` statuses** (`lines 323-326`):
  ```python
  market = m.get("market") if "market" in m else m
  if not isinstance(market, dict):
      return None
  return market.get("status")
  ```
  Any dict without a `"market"` key is now treated as an unwrapped market—including parsed error payloads such as RFC 7807 `{"title": "...", "status": 503}` or `{"status": "error", ...}`, returning `503` or `"error"` where the old code returned `None`. Guard the unwrapped path on a market key (e.g. `"ticker" in m`) and ensure the return value is a non-empty `str` (`st = market.get("status"); return st if isinstance(st, str) and st else None`).
- **No regression check for the `oldest_on_page` fix** (`line 442`):
  `if oldest_on_page is None:` previously latched onto the *first* (newest) trade on a newest-first page instead of the minimum `ts`, forcing an extra page fetch whenever a page crossed the anchor. Existing stubs didn't catch this because they didn't pair a multi-trade page `[ts > anchor, ts <= anchor]` with a non-empty `cursor`.
- **Test #81 unpacks `placed` without asserting no orders were placed** (`lines 2740-2744`):
  `ev, halt, placed = q69.step(..., market_closed=True)` leaves `placed` unused; include `and not placed` in `check(...)` to verify the halt step emits no quotes.
- **Out-of-order test numbering** (`lines 2736, 2757`): `# 81.` is inserted before `# 80.`.

### 2b. PONYTAIL
- **Disclaimer comment instead of a literal timestamp** (`lines 2202-2206`): Whole-second strings do not test RFC3339Nano `"Z"` / 9-digit fractions "indirectly" (Python 3.10 parses whole-second ISO strings while raising `ValueError` on `.123456789Z`). Adding `.123456789Z` to one existing `_StubTrades` timestamp directly exercises the path in fewer lines than the 5-line comment explaining its absence.
- **Two single-use stub classes in test #81** (`lines 2746-2756`): `_StubUnwrappedMarket` and `_StubWrappedMarket` (11 lines) collapse into two `types.SimpleNamespace(get_market=lambda t: ...)` calls (4 lines) via stdlib `types`.

### 3. Cannot judge from diff alone
- **Error-handling contract of `client.get_market` and caller of `market_status`**: Missing both `get_market` (whether HTTP/API errors always raise/return `None` vs returning JSON error dicts) and the `market_status` call site (whether `market_closed` checks an explicit closed-status set like `{"closed", "settled", "finalized"}` vs `st is not None and st not in {"active", "open"}`). If `get_market` can return `{"status": "error"}` / `{"status": 503}` AND the caller treats any unknown non-`None` status as closed, Hunk 1 turns a transient API error into a permanent halt (`halt=True`).
- **Surrounding pagination loop (`lines 420-465`)**: Cannot verify from context alone that no `ts <= anchor` `continue` precedes `oldest_on_page` update or how `oldest_on_page is None` (all records on a page malformed/naive) interacts with `cursor` termination.

VERDICT: MINOR

# Code review — pmus_bbo null-bestBid guard 2026-11-01 (2026-11-01)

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
diff --git a/scanner/pmus_pairs.py b/scanner/pmus_pairs.py
index b2c3122..f6efe35 100644
--- a/scanner/pmus_pairs.py
+++ b/scanner/pmus_pairs.py
@@ -80,7 +80,16 @@ def _fetch_json(url, retries=5):
 
 
 def pmus_bbo(slug):
-    """Returns (bid, ask) in cents for the YES side of a PMUS market slug."""
+    """Returns (bid, ask) in cents for the YES side of a PMUS market slug.
+
+    Null-side guard (2026-11-01): thin PMUS legs can have bestBid (or
+    bestAsk) == None — no YES bid at all — which used to crash with
+    'NoneType' object is not subscriptable. A null bid is 0 (nobody will
+    buy YES), a null ask is 100 (nobody will sell YES); both null means
+    the book is empty and returns (None, None) so callers skip the leg.
+    This mirrors the Kalshi zero-bid path (zero YES bid -> mid 0.5c):
+    a leg with ask 1.0 and no bid returns (0, 1) -> mid 0.5c.
+    """
     url = GW + "/v1/markets/" + urllib.parse.quote(slug) + "/bbo"
     try:
         md = _fetch_json(url)["marketData"]
@@ -88,8 +97,12 @@ def pmus_bbo(slug):
         raise RuntimeError(f"bbo fetch failed after retries ({type(e).__name__})") from e
     if md.get("state") != "MARKET_STATE_OPEN":
         return None, None
-    bid = round(float(md["bestBid"]["value"]) * 100)
-    ask = round(float(md["bestAsk"]["value"]) * 100)
+    best_bid = md.get("bestBid")
+    best_ask = md.get("bestAsk")
+    if best_bid is None and best_ask is None:
+        return None, None
+    bid = round(float(best_bid["value"]) * 100) if best_bid is not None else 0
+    ask = round(float(best_ask["value"]) * 100) if best_ask is not None else 100
     return bid, ask
 
 

```


## Review

**1. BLOCKERs**
None.

**2. MINORs**
None.

**2b. PONYTAIL pass**
- **Changelog in docstring (`pmus_bbo`)**: The 7-line paragraph explaining the historical crash (`used to crash with 'NoneType' object is not subscriptable`) belongs in the commit message. Collapse the docstring to the contract:
  ```python
  """Returns (bid, ask) in cents for the YES side of a PMUS market slug,
  defaulting a missing bid to 0 and missing ask to 100, or (None, None)
  if the market is not open or the book is completely empty."""
  ```

**3. Cannot judge from the diff alone**
- **Downstream handling of synthetic `0` / `100` bounds**: A one-sided book near the boundaries (e.g., `bestBid = $0.98`, `bestAsk = None` -> `(98, 100)`) now looks like a tight 2c spread with mid 99c rather than an empty ask side. Cannot verify from this diff whether callers treat `bid == 0` and `ask == 100` as non-executable sentinel bounds or feed them directly into spread/edge/order-pricing logic.

VERDICT: MINOR

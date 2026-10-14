# Code review — h17_nba review fixes (2026-10-14)

- model: gemini-4-argon
- thinking: low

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
3. Anything you cannot judge from the diff alone (say what context is missing).

Be concrete and terse. Do not praise. If the diff is clean, say CLEAN and
stop. End with one line: VERDICT: CLEAN | MINOR | BLOCKER.

Diff:
```diff
diff --git a/scanner/hypothesis_reads.py b/scanner/hypothesis_reads.py
index 9e0187b..71bce29 100644
--- a/scanner/hypothesis_reads.py
+++ b/scanner/hypothesis_reads.py
@@ -38,6 +38,41 @@ WS26_ELIM = {"NYY": "2026-10-07", "ATL": "2026-10-07", "SD": "2026-10-07",
              "CWS": "2026-10-10"}
 
 
+def h17_nba(c):
+    """NBA champion futures adding-up read for H-017. Daily ~9am PT Oct 20-26.
+
+    Enumerates KXNBA-27 legs via the public markets endpoint and records YES
+    bid/ask on every leg. Rows -> results/h17_nba_sum.jsonl.
+    """
+    import urllib.request
+    # event_ticker= (not series_ticker=) so a large KXNBA series can never
+    # truncate the KXNBA-27 leg set off the end of a paginated series query.
+    url = ("https://api.elections.kalshi.com/trade-api/v2/markets"
+           "?event_ticker=KXNBA-27&limit=200&status=open")
+    req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab"})
+    with urllib.request.urlopen(req, timeout=20) as resp:
+        mk = json.load(resp).get("markets", [])
+    tickers = [m["ticker"] for m in mk if m["event_ticker"] == "KXNBA-27"]
+    if len(tickers) != 30:
+        print(f"H-017: WARNING expected 30 KXNBA-27 legs, got {len(tickers)}")
+    if not tickers:
+        print("H-017: no legs found for event KXNBA-27")
+        return None
+    rows = read_event(c, tickers)
+    out = [{"ts": ts, "event": "KXNBA-27", "ticker": t,
+            "bid_c": b, "ask_c": a,
+            "mid_c": None if b is None or a is None else round((b + a) / 2, 2)}
+           for ts, t, b, a in rows]
+    append("results/h17_nba_sum.jsonl", out)
+    mids = [r["mid_c"] for r in out if r["mid_c"] is not None]
+    one_sided = sum(1 for r in out if r["mid_c"] is None)
+    # Sum covers two-sided legs only; one-sided legs are excluded and
+    # counted explicitly so a thin book cannot read as a low sum.
+    print(f"H-017: {len(mids)}/{len(out)} legs two-sided"
+          f" ({one_sided} one-sided excluded), sum of mids = {sum(mids):.1f}c")
+    return out
+
+
 def h14_dead(c):
     """WS winner dead-leg reads for H-014. Daily ~9am PT Oct 12-24.
 
@@ -355,6 +390,8 @@ def main():
                     help="KXCPIYOY-26SEP ladder -> h12_yoy_reads.jsonl")
     ap.add_argument("--h14", action="store_true",
                     help="KXMLB-26 WS winner legs -> h14_ws_dead.jsonl")
+    ap.add_argument("--h17", action="store_true",
+                    help="KXNBA-27 champion futures -> h17_nba_sum.jsonl")
     args = ap.parse_args()
     c = client()
 
@@ -432,6 +469,9 @@ def main():
     if args.h14:
         h14_dead(c)
 
+    if args.h17:
+        h17_nba(c)
+
 
 if __name__ == "__main__":
     main()

```


## Review

**1. BLOCKERs**
None.

**2. MINORs**
- **Two-Stage Fetch Race / Unnecessary Double-Fetch:** `urllib.request.urlopen` fetches all open market objects (which in Kalshi's v2 `/markets` response already contain `yes_bid` and `yes_ask`), discards the quotes, and then re-queries each ticker sequentially via `read_event(c, tickers)`. Across 30 sequential HTTP calls, the book can move mid-scan (distorting an "adding-up" arbitrage sum) and you risk hitting Kalshi rate limits unnecessarily.
- **Misleading Variable/Print Naming:**
  ```python
  one_sided = sum(1 for r in out if r["mid_c"] is None)
  ```
  If both `bid_c` and `ask_c` are `None` (an empty book, or a failed fetch inside `read_event`), `mid_c` is `None` and is counted as "one-sided". Consider naming this `incomplete` or `missing_mid`.
- **Precision:** `round((b + a) / 2, 2)` is unnecessary for integer cent quotes (`(b + a) / 2` is always exact in binary floating point `.0` or `.5`), though harmless.

**3. Missing Context**
- **Definition of `read_event(c, tickers)`:** Cannot verify how `read_event` represents an empty side of the book. If Kalshi's API returns `0` for a no-bid or `100` for a no-ask and `read_event` passes those integers through rather than converting them to `None`, then `b is None or a is None` will never trigger: a missing bid (0) and a 10c ask will compute `mid_c = 5.0` instead of `None`, silently corrupting the sum.
- **Imports:** Assuming `json`, `read_event`, `append`, and `client` are already imported at the top of `scanner/hypothesis_reads.py`.

VERDICT: MINOR

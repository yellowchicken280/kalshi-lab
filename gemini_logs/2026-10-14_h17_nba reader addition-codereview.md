# Code review — h17_nba reader addition (2026-10-14)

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
index 9e0187b..8165dda 100644
--- a/scanner/hypothesis_reads.py
+++ b/scanner/hypothesis_reads.py
@@ -38,6 +38,33 @@ WS26_ELIM = {"NYY": "2026-10-07", "ATL": "2026-10-07", "SD": "2026-10-07",
              "CWS": "2026-10-10"}
 
 
+def h17_nba(c):
+    """NBA champion futures adding-up read for H-017. Daily ~9am PT Oct 20-26.
+
+    Enumerates KXNBA-27 legs via the public markets endpoint and records YES
+    bid/ask on every leg. Rows -> results/h17_nba_sum.jsonl.
+    """
+    import urllib.request
+    url = ("https://api.elections.kalshi.com/trade-api/v2/markets"
+           "?series_ticker=KXNBA&limit=200&status=open")
+    req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab"})
+    mk = json.load(urllib.request.urlopen(req, timeout=20)).get("markets", [])
+    tickers = [m["ticker"] for m in mk if m["event_ticker"] == "KXNBA-27"]
+    if not tickers:
+        print("H-017: no legs found for event KXNBA-27")
+        return None
+    rows = read_event(c, tickers)
+    out = [{"ts": ts, "event": "KXNBA-27", "ticker": t,
+            "bid_c": b, "ask_c": a,
+            "mid_c": None if b is None or a is None else round((b + a) / 2, 2)}
+           for ts, t, b, a in rows]
+    append("results/h17_nba_sum.jsonl", out)
+    total = sum(r["mid_c"] for r in out if r["mid_c"] is not None)
+    n = sum(1 for r in out if r["mid_c"] is not None)
+    print(f"H-017: {n}/{len(out)} legs two-sided, sum of mids = {total:.1f}c")
+    return out
+
+
 def h14_dead(c):
     """WS winner dead-leg reads for H-014. Daily ~9am PT Oct 12-24.
 
@@ -355,6 +382,8 @@ def main():
                     help="KXCPIYOY-26SEP ladder -> h12_yoy_reads.jsonl")
     ap.add_argument("--h14", action="store_true",
                     help="KXMLB-26 WS winner legs -> h14_ws_dead.jsonl")
+    ap.add_argument("--h17", action="store_true",
+                    help="KXNBA-27 champion futures -> h17_nba_sum.jsonl")
     args = ap.parse_args()
     c = client()
 
@@ -432,6 +461,9 @@ def main():
     if args.h14:
         h14_dead(c)
 
+    if args.h17:
+        h17_nba(c)
+
 
 if __name__ == "__main__":
     main()

```


## Review

1. BLOCKERs:
- **Unpaginated series query can drop legs (`limit=200` on `series_ticker=KXNBA`)**:
  ```python
  url = ("https://api.elections.kalshi.com/trade-api/v2/markets"
         "?series_ticker=KXNBA&limit=200&status=open")
  ...
  tickers = [m["ticker"] for m in mk if m["event_ticker"] == "KXNBA-27"]
  ```
  Kalshi's `/markets` endpoint accepts `event_ticker=KXNBA-27` directly. Querying the whole `KXNBA` series without handling `cursor` pagination risks silently truncating the 30 `KXNBA-27` legs if other open events exist in the `KXNBA` series, producing an artificially low "adding-up" sum. Use `?event_ticker=KXNBA-27&limit=200&status=open` (or paginate via `cursor`) and assert/warn if `len(tickers) != 30`.

2. MINORs:
- **Partial sum printed when legs are one-sided**:
  ```python
  total = sum(r["mid_c"] for r in out if r["mid_c"] is not None)
  ```
  If a leg has no bid or no ask (`mid_c is None`), `total` omits that leg's probability mass entirely. Even for a bottom-tier team, omitting `ask_c` (or treating `None` bid as 0c when computing mid) understates the sum.
- **Unclosed socket / raw `urllib` bypassing client `c`**:
  `urllib.request.urlopen(req, timeout=20)` is not used in a `with` context manager, and bypasses whatever base URL / retry / auth configuration `c` encapsulates.

3. Missing context:
- Definition and return signature of `read_event(c, tickers)` and `append(...)` (assumed to return `(ts, ticker, yes_bid_cents, yes_ask_cents)` and handle list-of-dicts JSONL writing).
- Whether `json` is already imported at the module top level.

VERDICT: BLOCKER

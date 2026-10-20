# Code review — s17-control-compare-v4 (2026-10-20)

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
3. Anything you cannot judge from the diff alone (say what context is missing).

Be concrete and terse. Do not praise. If the diff is clean, say CLEAN and
stop. End with one line: VERDICT: CLEAN | MINOR | BLOCKER.

Diff:
```diff
diff --git a/scanner/s17_control_compare.py b/scanner/s17_control_compare.py
new file mode 100644
index 0000000..36ea98c
--- /dev/null
+++ b/scanner/s17_control_compare.py
@@ -0,0 +1,147 @@
+#!/usr/bin/env python3
+"""S-017: Kalshi vs PMUS midterm control markets, daily comparison.
+
+Reads Kalshi CONTROLH-2026-D/R (House) and CONTROLS-2026-R/D (Senate)
+YES mids from the order books, plus PMUS public-gateway BBOs for the
+four control slugs resolved 2026-10-20:
+  paccc-usho-midterms-2026-11-03-dem / -rep   (House)
+  paccc-usse-midterms-2026-11-03-rep / -dem   (Senate)
+Appends one row per run to results/s17_control_compare.jsonl.
+Feeds H-028 (Kalshi-vs-PMUS House-control lag) and T-001 (Senate
+cross-venue check with executable quotes).
+
+Free: Kalshi public API + PMUS keyless gateway (tiny /bbo responses,
+robust to the gateway's Cloudflare flakiness that breaks big searches).
+Fail-loud: any leg that cannot produce a mid is recorded as None with a
+note; the comparison row is still written so gaps are visible.
+
+Caveats (review 2026-10-20): legs are sampled SEQUENTIALLY, so the
+per-leg `ts_leg` timestamps matter for any intraday-lag analysis
+(H-028's design is daily-cadence, where ~1 min of skew is immaterial).
+Kalshi vs PMUS settlement rules are NOT verified equivalent here —
+see pair_review for resolution-equivalence notes before trading any
+cross-venue gap.
+"""
+import json, sys, time
+from datetime import datetime, timezone
+from pathlib import Path
+
+ROOT = Path(__file__).resolve().parent
+OUT = ROOT / "results" / "s17_control_compare.jsonl"
+sys.path.insert(0, str(ROOT))
+
+from h27_control_read import yes_mid  # Kalshi orderbook YES mid (fail-loud)
+from pmus_pairs import pmus_bbo       # PMUS /bbo (bid/ask in CENTS), with retry+throttle
+
+KALSHI_LEGS = {
+    "house_d": "CONTROLH-2026-D",
+    "house_r": "CONTROLH-2026-R",
+    "senate_r": "CONTROLS-2026-R",
+    "senate_d": "CONTROLS-2026-D",
+}
+PMUS_SLUGS = {
+    "house_d": "paccc-usho-midterms-2026-11-03-dem",
+    "house_r": "paccc-usho-midterms-2026-11-03-rep",
+    "senate_r": "paccc-usse-midterms-2026-11-03-rep",
+    "senate_d": "paccc-usse-midterms-2026-11-03-dem",
+}
+
+
+def utcnow():
+    return datetime.now(timezone.utc).isoformat()
+
+
+def pmus_mid(slug, attempts=4):
+    """Return (mid_cents|None, bid, ask, note). Rejects stub/wide books."""
+    note = "no attempts made"
+    bid = ask = None
+    for i in range(attempts):
+        try:
+            bid, ask = pmus_bbo(slug)
+        except Exception as e:
+            note = f"fetch error attempt {i+1}: {type(e).__name__}"
+            time.sleep(3 * (i + 1))
+            continue
+        if bid is None or ask is None:
+            return None, None, None, "one side of book empty (illiquid or halted)"
+        if bid > ask:
+            return None, None, None, f"crossed book: bid {bid} > ask {ask}"
+        if bid <= 0 or ask >= 100:
+            # Stub walls (0/1, 0/100, 99/100) are not executable quotes.
+            return None, None, None, f"stub book: bid {bid} / ask {ask}"
+        if round(ask - bid, 2) > 10:
+            return None, None, None, f"wide spread {round(ask-bid,2)}c: bid {bid} / ask {ask}"
+        return round((bid + ask) / 2, 2), bid, ask, f"bid {bid} / ask {ask}"
+    return None, None, None, note
+
+
+def kalshi_mid(ticker):
+    """Wrap yes_mid so one bad leg can never abort the row.
+
+    Returns (mid|None, bid_c|None, ask_c|None, note). bid/ask are parsed
+    out of yes_mid's structured note format ("bid 0.90 / no-bid 0.10"
+    or the zero-YES-bid path); the zero-YES-bid path yields bid_c=0.0.
+    """
+    import re
+    try:
+        mid, note, zero_bid = yes_mid(ticker)
+    except Exception as e:  # noqa: BLE001 - fail-loud by design
+        return None, None, None, f"unexpected error: {type(e).__name__}: {e}"
+    note = note or ""
+    if zero_bid:
+        note += " [zero-YES-bid path]"
+    bid_c = ask_c = None
+    # The zero-YES-bid path is only reachable when yes_mid verified a TIGHT
+    # no-bid (>= 0.90): the YES side is a priced zero with a real NO quote,
+    # not a stub book — bid_c=0.0 is the executable state, mid <= ~5c.
+    if zero_bid:
+        m2 = re.search(r"no-bid ([\d.]+)", note)
+        bid_c = 0.0
+        if m2:
+            ask_c = round((1 - float(m2.group(1))) * 100, 2)
+    else:
+        m = re.search(r"bid ([\d.]+) / no-bid ([\d.]+)", note)
+        if m:
+            bid_c = round(float(m.group(1)) * 100, 2)
+            ask_c = round((1 - float(m.group(2))) * 100, 2)
+    # Self-consistency: the parsed bid/ask must reproduce yes_mid's mid
+    # (guards against note-format drift silently breaking the parse).
+    if mid is not None and bid_c is not None and ask_c is not None:
+        if abs(round((bid_c + ask_c) / 2, 2) - mid) > 0.51:
+            return None, None, None, f"parse/mid mismatch (mid {mid} vs bid {bid_c}/ask {ask_c})"
+    return mid, bid_c, ask_c, note
+
+
+def main():
+    OUT.parent.mkdir(parents=True, exist_ok=True)
+    row = {"ts": utcnow(), "kalshi": {}, "pmus": {}}
+    # Interleave per key so each cross-venue pair is sampled back-to-back
+    # (minimizes cross-venue timestamp skew on PMUS retries).
+    for key in KALSHI_LEGS:
+        km, kb, ka, knote = kalshi_mid(KALSHI_LEGS[key])
+        row["kalshi"][key] = {
+            "ticker": KALSHI_LEGS[key], "mid_c": km, "bid_c": kb, "ask_c": ka,
+            "note": knote, "ts_leg": utcnow(),
+        }
+        time.sleep(0.4)
+        pm, pb, pa, pnote = pmus_mid(PMUS_SLUGS[key])
+        row["pmus"][key] = {
+            "slug": PMUS_SLUGS[key], "mid_c": pm, "bid_c": pb, "ask_c": pa,
+            "note": pnote, "ts_leg": utcnow(),
+        }
+        time.sleep(0.4)
+    # cross-venue devs (Kalshi mid - PMUS mid), both D and R legs
+    for key in KALSHI_LEGS:
+        km = row["kalshi"][key]["mid_c"]
+        pm = row["pmus"][key]["mid_c"]
+        row.setdefault("dev_kalshi_minus_pmus_c", {})[key] = (
+            round(km - pm, 2) if (km is not None and pm is not None) else None
+        )
+    with open(OUT, "a") as f:
+        f.write(json.dumps(row) + "\n")
+    print(json.dumps(row["dev_kalshi_minus_pmus_c"], indent=1))
+    print("appended", OUT)
+
+
+if __name__ == "__main__":
+    main()

```


## Review

### 1. BLOCKERs

* **`kalshi_mid` bypasses its own parse-drift check and leaks non-executable quotes when `mid is None` (lines 93–112):**
  ```python
      if zero_bid:
          m2 = re.search(r"no-bid ([\d.]+)", note)
          bid_c = 0.0
          if m2:
              ask_c = round((1 - float(m2.group(1))) * 100, 2)
      else:
          m = re.search(r"bid ([\d.]+) / no-bid ([\d.]+)", note)
          if m:
              bid_c = round(float(m.group(1)) * 100, 2)
              ask_c = round((1 - float(m.group(2))) * 100, 2)
      # Self-consistency: the parsed bid/ask must reproduce yes_mid's mid
      # (guards against note-format drift silently breaking the parse).
      if mid is not None and bid_c is not None and ask_c is not None:
          if abs(round((bid_c + ask_c) / 2, 2) - mid) > 0.51:
              return None, None, None, f"parse/mid mismatch (mid {mid} vs bid {bid_c}/ask {ask_c})"
      return mid, bid_c, ask_c, note
  ```
  1. **Silent parse failure on note-format drift:** If `yes_mid` returns a valid `mid` (`mid is not None`) but its `note` format changes so `re.search` fails to match, `bid_c` and/or `ask_c` stay `None` (or `bid_c = 0.0, ask_c = None` on the `zero_bid` path). Because the guard checks `if mid is not None and bid_c is not None and ask_c is not None:`, the self-consistency check is **skipped** when the regex fails, silently writing `mid_c` with missing/partial `bid_c`/`ask_c`.
  2. **Rejected quotes written to `bid_c`/`ask_c` when `mid is None`:** When `yes_mid` rejects a book (`mid is None`) with a diagnostic note that still contains `"bid X / no-bid Y"` (e.g., wide spread), the regex still runs and populates `bid_c` and `ask_c` ( unlike `pmus_mid`, which returns `None, None, None`). Downstream consumers for T-001 ("Senate cross-venue check with executable quotes") inspecting `bid_c`/`ask_c` will see non-executable quotes on a rejected leg.

  **Fix:** Only parse `bid_c`/`ask_c` when `mid is not None`, and fail if `bid_c is None or ask_c is None` whenever `mid is not None`.

---

### 2. MINORs

* **Fragile regex float token outside `try` block (lines 98, 103):**
  ```python
  m2 = re.search(r"no-bid ([\d.]+)", note)
  ...
  m = re.search(r"bid ([\d.]+) / no-bid ([\d.]+)", note)
  ```
  `[\d.]+` matches trailing periods (e.g. `"no-bid 0.92."`), which will cause `float(...)` to raise an uncaught `ValueError` outside the `try...except` block, violating `kalshi_mid`'s contract (`"one bad leg can never abort the row"`). Use `\d+(?:\.\d+)?` and/or extend the `try` block to cover the parse.
* **Unnecessary sleep on final failed attempt in `pmus_mid` (lines 61–64):**
  ```python
          except Exception as e:
              note = f"fetch error attempt {i+1}: {type(e).__name__}"
              time.sleep(3 * (i + 1))
              continue
  ```
  On the final attempt (`i == attempts - 1`), this sleeps an extra 12 seconds before returning, increasing timestamp skew for subsequent legs.
* **Potentially wrong `OUT` path relative to repo root (lines 9, 29–30):**
  ```python
  ROOT = Path(__file__).resolve().parent
  OUT = ROOT / "results" / "s17_control_compare.jsonl"
  ```
  `__file__` is inside `scanner/`, so `OUT` resolves to `scanner/results/s17_control_compare.jsonl`, whereas the docstring says `results/s17_control_compare.jsonl`. Verify whether `ROOT` should be `.parent.parent` for `OUT` (or if `scanner/results/` is standard in this repo).

---

### 3. Cannot Judge From Diff Alone

* **`h27_control_read.yes_mid(ticker)`:** Cannot verify its return signature `(mid, note, zero_bid)`, that `mid` is in cents (`0..100`) while `note` quotes prices in dollars (`0.00..1.00`), why the tolerance is `0.51` cents instead of exact (unless `yes_mid` rounds `mid` to an integer or 1 decimal place), or why `yes_mid` doesn't return numeric `(mid, bid, ask, note)` directly instead of forcing callers to regex-parse a human-readable string.
* **`pmus_pairs.pmus_bbo(slug)` failure semantics:** If `pmus_bbo` returns `(None, None)` on transient Cloudflare/HTTP errors instead of raising an exception, `pmus_mid` (line 65) will immediately bail out on attempt 1 with `"one side of book empty"` rather than retrying.

VERDICT: BLOCKER

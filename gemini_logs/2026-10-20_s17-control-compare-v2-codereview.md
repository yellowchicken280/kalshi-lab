# Code review — s17-control-compare-v2 (2026-10-20)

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
index 0000000..a3b953c
--- /dev/null
+++ b/scanner/s17_control_compare.py
@@ -0,0 +1,116 @@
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
+    """Return (mid_cents|None, note). Sanity-guards stub/crossed books."""
+    note = "no attempts made"
+    for i in range(attempts):
+        try:
+            bid, ask = pmus_bbo(slug)
+        except Exception as e:
+            note = f"fetch error attempt {i+1}: {type(e).__name__}"
+            time.sleep(3 * (i + 1))
+            continue
+        if bid is None or ask is None:
+            return None, "one side of book empty (illiquid or halted)"
+        if bid > ask:
+            return None, f"crossed book: bid {bid} > ask {ask}"
+        mid = round((bid + ask) / 2, 2)
+        spread_note = ""
+        if ask - bid > 10:
+            spread_note = f" [WIDE SPREAD {ask-bid}c]"
+        return mid, f"bid {bid} / ask {ask}{spread_note}"
+    return None, note
+
+
+def kalshi_mid(ticker):
+    """Wrap yes_mid so one bad leg can never abort the row."""
+    try:
+        mid, note, zero_bid = yes_mid(ticker)
+    except Exception as e:  # noqa: BLE001 - fail-loud by design
+        return None, f"unexpected error: {type(e).__name__}: {e}"
+    if zero_bid:
+        note += " [zero-YES-bid path]"
+    return mid, note
+
+
+def main():
+    OUT.parent.mkdir(parents=True, exist_ok=True)
+    row = {"ts": utcnow(), "kalshi": {}, "pmus": {}}
+    for key, ticker in KALSHI_LEGS.items():
+        mid, note = kalshi_mid(ticker)
+        row["kalshi"][key] = {
+            "ticker": ticker, "mid_c": mid, "note": note, "ts_leg": utcnow(),
+        }
+        time.sleep(0.4)
+    for key, slug in PMUS_SLUGS.items():
+        mid, note = pmus_mid(slug)
+        row["pmus"][key] = {
+            "slug": slug, "mid_c": mid, "note": note, "ts_leg": utcnow(),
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

* **Stub books and unexecutable wide spreads still emit a numeric `mid_c` and `dev_kalshi_minus_pmus_c`:**
  ```python
  def pmus_mid(slug, attempts=4):
      """Return (mid_cents|None, note). Sanity-guards stub/crossed books."""
  ...
          if bid is None or ask is None:
              return None, "one side of book empty (illiquid or halted)"
          if bid > ask:
              return None, f"crossed book: bid {bid} > ask {ask}"
          mid = round((bid + ask) / 2, 2)
          spread_note = ""
          if ask - bid > 10:
              spread_note = f" [WIDE SPREAD {ask-bid}c]"
          return mid, f"bid {bid} / ask {ask}{spread_note}"
  ```
  Despite the docstring (`Sanity-guards stub/crossed books`), a stub book (e.g., `1c / 99c` or `0c / 100c`) is not rejected. It returns `mid = 50.0` (only appending a text warning to `note`) and populates a numeric `dev_kalshi_minus_pmus_c` in `main()`. Any downstream consumer reading `mid_c` or `dev_kalshi_minus_pmus_c` without regex-parsing `note` will ingest fabricated ~50c mids and false cross-venue dislocations. Additionally, if `pmus_bbo` returns `0` or `100` for an empty book side rather than `None`, `bid is None or ask is None` will not catch it.

### 2. MINORs

* **Executable quotes (`bid`/`ask`) are not persisted as structured fields:**
  ```python
  Feeds H-028 (Kalshi-vs-PMUS House-control lag) and T-001 (Senate
  cross-venue check with executable quotes).
  ```
  ```python
          row["pmus"][key] = {
              "slug": slug, "mid_c": mid, "note": note, "ts_leg": utcnow(),
          }
  ```
  `row["kalshi"][key]` and `row["pmus"][key]` only store `mid_c` and free-text `note`. If `T-001` checks executable cross-venue quotes (`kalshi_bid - pmus_ask`, etc.), store `bid_c` and `ask_c` explicitly rather than requiring downstream parsers to scrape `note`.
* **Sampling order maximizes cross-venue pair skew on PMUS retries:**
  `main()` fetches all 4 Kalshi legs before starting the 4 PMUS legs. If early PMUS legs hit the retry loop (`time.sleep(3 * (i + 1))` = up to 18s backoff per leg, plus `pmus_bbo` internal retries), later pairs suffer unnecessary cross-venue timestamp skew. Iterating over `key` and fetching `(kalshi[key], pmus[key])` back-to-back keeps each cross-venue pair tightly aligned in time.
* **Unrounded float subtraction in `spread_note`:**
  ```python
          if ask - bid > 10:
              spread_note = f" [WIDE SPREAD {ask-bid}c]"
  ```
  If `pmus_bbo` returns sub-cent floats, `ask - bid` can format as e.g. `10.700000000000003c`. Use `round(ask - bid, 2)`.

### 3. Missing Context

* **`pmus_pairs.pmus_bbo` contract:**
  * Whether empty book sides are guaranteed to return `None` vs `0` / `100`.
  * Whether `pmus_bbo` raises on transient HTTP/Cloudflare failures or catches them and returns `(None, None)`. If the latter, the retry loop in `pmus_mid` is dead code and transient gateway failures will be mislabeled `"one side of book empty (illiquid or halted)"`.
  * Whether `pmus_bbo` returns prices scaled `0..100` (cents) vs `0..1` (dollars/probabilities); the comment says `in CENTS`, which must match `yes_mid`.
* **`h27_control_read.yes_mid` contract:**
  * Whether `note` is guaranteed to be a `str` (never `None`) when `zero_bid` is truthy (`note += " [zero-YES-bid path]"` will raise `TypeError` outside the `try` block if `note is None`).
  * How `yes_mid` handles stub/wide books on Kalshi when `zero_bid` is true (e.g., whether it returns `mid = None` or `ask / 2`).
* **Resolution equivalence (`pair_review`):**
  * As noted in the docstring, whether `CONTROLH-2026-*` / `CONTROLS-2026-*` and `paccc-usho-*` / `paccc-usse-*` have identical settlement rules (e.g., 50-50 Senate tie-breaking via VP vs majority seating date).

VERDICT: BLOCKER

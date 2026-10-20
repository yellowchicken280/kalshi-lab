# Code review — s17-control-compare (2026-10-20)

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
index 0000000..8054238
--- /dev/null
+++ b/scanner/s17_control_compare.py
@@ -0,0 +1,83 @@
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
+from pmus_pairs import pmus_bbo       # PMUS /bbo with retry+throttle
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
+def pmus_mid(slug, attempts=4):
+    for i in range(attempts):
+        try:
+            bid, ask = pmus_bbo(slug)
+        except Exception as e:
+            note = f"fetch error attempt {i+1}: {type(e).__name__}"
+            time.sleep(3 * (i + 1))
+            continue
+        if bid is None or ask is None:
+            return None, "market not open"
+        return round((bid + ask) / 2, 2), f"bid {bid} / ask {ask}"
+    return None, note
+
+
+def main():
+    row = {"ts": datetime.now(timezone.utc).isoformat(), "kalshi": {}, "pmus": {}}
+    for key, ticker in KALSHI_LEGS.items():
+        mid, note, zero_bid = yes_mid(ticker)
+        if zero_bid:
+            note += " [zero-YES-bid path]"
+        row["kalshi"][key] = {"ticker": ticker, "mid_c": mid, "note": note}
+        time.sleep(0.4)
+    for key, slug in PMUS_SLUGS.items():
+        mid, note = pmus_mid(slug)
+        row["pmus"][key] = {"slug": slug, "mid_c": mid, "note": note}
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

* **Sequential sampling with retries skews cross-venue lag measurement (`H-028`):**
  ```python
  row = {"ts": datetime.now(timezone.utc).isoformat(), "kalshi": {}, "pmus": {}}
  ```
  All four Kalshi legs are fetched first (`>= 1.6s`), followed by all four PMUS legs. If `pmus_mid` hits retries (`time.sleep(3 * (i + 1))`), PMUS quotes can be sampled 5–60+ seconds after Kalshi quotes while being recorded under a single start timestamp `ts`. For a dataset feeding a cross-venue lag study (`H-028`) and executable-quote checks (`T-001`), per-leg timestamps (or concurrent fetches per pair) are needed.

* **No sanity check on zero-bid / stub / crossed books on PMUS:**
  ```python
  if bid is None or ask is None:
      return None, "market not open"
  return round((bid + ask) / 2, 2), f"bid {bid} / ask {ask}"
  ```
  Unlike the Kalshi path (which flags `zero_bid`), `pmus_mid` unconditionally averages `bid` and `ask`. If PMUS returns `bid = 0` (or a stub 1c bid / 99c ask, or a crossed book `bid > ask`), this silently records a bogus mid (e.g., ~50c) and corrupts `dev_kalshi_minus_pmus_c`.

* **Unhandled exceptions in `yes_mid(ticker)` abort the entire run:**
  ```python
  for key, ticker in KALSHI_LEGS.items():
      mid, note, zero_bid = yes_mid(ticker)
  ```
  Unlike `pmus_mid`, the Kalshi loop has no `try/except`. Unless `yes_mid` catches all network/HTTP/JSON exceptions internally, a transient Kalshi API failure on one leg will crash `main()` before any row is written, violating the docstring contract (*"any leg that cannot produce a mid is recorded as None with a note; the comparison row is still written"*).

---

### 2. MINORs

* **Missing directory creation before file append:**
  ```python
  OUT = ROOT / "results" / "s17_control_compare.jsonl"
  ...
  with open(OUT, "a") as f:
  ```
  If `scanner/results/` does not already exist, `open(OUT, "a")` raises `FileNotFoundError` after all API calls have completed. Add `OUT.parent.mkdir(parents=True, exist_ok=True)`.

* **Misleading `"market not open"` note on empty book side:**
  ```python
  if bid is None or ask is None:
      return None, "market not open"
  ```
  An open, illiquid market with no resting bids (or no asks) also yields `bid is None` or `ask is None`, which is distinct from a closed/halted market. Also, if `pmus_bbo` returns `(None, None)` on a swallowed HTTP error instead of raising, `pmus_mid` will immediately exit without retrying.

* **Potential `UnboundLocalError` if `attempts <= 0`:**
  ```python
  def pmus_mid(slug, attempts=4):
      ...
      return None, note
  ```
  `note` is only bound inside the `except` block.

---

### 3. Cannot Judge From Diff Alone

* **Unit consistency between `yes_mid` and `pmus_bbo`:** `row` labels both mids `mid_c` (cents) and computes `round(km - pm, 2)`. PMUS native API prices are in dollars/probabilities (`0.00`–`1.00`), whereas Kalshi uses cents (`0`–`100`). Cannot verify without `pmus_pairs.py` and `h27_control_read.py` that `pmus_bbo` already scales prices by `100` (if not, `round((bid + ask) / 2, 2)` both loses half-cent precision and subtracts dollars from cents).
* **`yes_mid` and `pmus_bbo` error/return contracts:** Cannot verify whether `yes_mid` catches all exceptions internally or whether `pmus_bbo` raises vs. returns `(None, None)` on Cloudflare/HTTP failures (and whether `pmus_bbo`'s internal retries compound with `pmus_mid`'s 4 attempts).
* **Contract resolution rules equivalence:** Cannot verify whether Kalshi `CONTROLH`/`CONTROLS` and PMUS `paccc-usho`/`paccc-usse` resolve identically on edge cases (e.g., 50-50 Senate split with VP tiebreaker vs. caucus control, or date of swearing-in vs. election certification).

VERDICT: BLOCKER

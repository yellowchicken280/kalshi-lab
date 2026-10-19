# Code review — watch 08:12 PT calibration+kelly batch (2026-10-19)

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
diff --git a/scanner/watch_calib_kelly_0812_20261019.py b/scanner/watch_calib_kelly_0812_20261019.py
new file mode 100644
index 0000000..670008e
--- /dev/null
+++ b/scanner/watch_calib_kelly_0812_20261019.py
@@ -0,0 +1,83 @@
+#!/usr/bin/env python3
+"""08:12 PT watch run 2026-10-19: calibration + Kelly rows from the 1514Z reads.
+Fair values computed fresh this run (1514Z reads + senate_model live/--dist,
+true-sim tails seed=7 n=40000)."""
+import subprocess, sys
+from pathlib import Path
+
+S = Path("/home/hatch/workspace/kalshi/scanner")
+PY = str(S.parent / ".venv" / "bin" / "python")
+cal = [PY, str(S / "calibration.py"), "record"]
+kel = [PY, str(S / "kelly.py"), "log"]
+NOTE = "watch 2026-10-19 08:12 PT (1514Z reads)"
+
+rows = [
+    # (thesis, ticker, event, event_date, fair, market, fair_source, kelly_side)
+    ("T-001", "CONTROLS-2026-D", "2026 Senate control", "2026-11-03",
+     0.601, 0.625, "copula rho=0.65", "no"),
+    # T-002: rho=0.65; tails = raw simulate() totals n=40000 seed=7
+    ("T-002", "RSENATESEATS-27-B45", "R seats B45", "2026-11-03",
+     0.1249, 0.075, "copula rho=0.65 + true sim tails", "yes"),
+    ("T-002", "RSENATESEATS-27-E45", "R seats E45", "2026-11-03",
+     0.0678, 0.075, "copula rho=0.65", "no"),
+    ("T-002", "RSENATESEATS-27-E46", "R seats E46", "2026-11-03",
+     0.0966, 0.095, "copula rho=0.65", "yes"),
+    ("T-002", "RSENATESEATS-27-E47", "R seats E47", "2026-11-03",
+     0.1058, 0.125, "copula rho=0.65", "no"),
+    ("T-002", "RSENATESEATS-27-E48", "R seats E48", "2026-11-03",
+     0.1070, 0.170, "copula rho=0.65", "no"),
+    ("T-002", "RSENATESEATS-27-E49", "R seats E49", "2026-11-03",
+     0.0992, 0.085, "copula rho=0.65", "yes"),
+    ("T-002", "RSENATESEATS-27-E50", "R seats E50", "2026-11-03",
+     0.0885, 0.115, "copula rho=0.65", "yes"),
+    ("T-002", "RSENATESEATS-27-E51", "R seats E51", "2026-11-03",
+     0.0777, 0.090, "copula rho=0.65", "no"),
+    ("T-002", "RSENATESEATS-27-E52", "R seats E52", "2026-11-03",
+     0.0649, 0.070, "copula rho=0.65", "no"),
+    ("T-002", "RSENATESEATS-27-E53", "R seats E53", "2026-11-03",
+     0.0510, 0.045, "copula rho=0.65", "yes"),
+    ("T-002", "RSENATESEATS-27-E54", "R seats E54", "2026-11-03",
+     0.0381, 0.025, "copula rho=0.65", "yes"),
+    ("T-002", "RSENATESEATS-27-E55", "R seats E55", "2026-11-03",
+     0.0262, 0.015, "copula rho=0.65", "yes"),
+    ("T-002", "RSENATESEATS-27-A57", "R seats A57", "2026-11-03",
+     0.0242, 0.025, "copula rho=0.65 + true sim tails", "no"),
+    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "Derrick Henry 18356 rush yds",
+     "2028-01-01", 0.08, 0.115, "comp-based upper bound 0.08", "no"),
+    # T-009: spread<=5c legs only; nowcast 0.2688 unchanged this run
+    ("T-009", "KXCPI-26OCT-T-0.1", "Oct 2026 CPI m/m", "2026-11-10",
+     0.9533, 0.985, "nowcast 0.2688 2026-10-19", "no"),
+    ("T-009", "KXCPI-26OCT-T0.0", "Oct 2026 CPI m/m", "2026-11-10",
+     0.8753, 0.965, "nowcast 0.2688 2026-10-19", "no"),
+    ("T-009", "KXCPI-26OCT-T0.1", "Oct 2026 CPI m/m", "2026-11-10",
+     0.7341, 0.865, "nowcast 0.2688 2026-10-19", "no"),
+    ("T-009", "KXCPI-26OCT-T0.2", "Oct 2026 CPI m/m", "2026-11-10",
+     0.5394, 0.620, "nowcast 0.2688 2026-10-19", "no"),
+    ("T-009", "KXCPI-26OCT-T0.5", "Oct 2026 CPI m/m", "2026-11-10",
+     0.0694, 0.020, "nowcast 0.2688 2026-10-19", "yes"),
+    ("T-009", "KXCPI-26OCT-T1.0", "Oct 2026 CPI m/m", "2026-11-10",
+     0.00002, 0.015, "nowcast 0.2688 2026-10-19", "no"),  # true tail Phi((0.2688-1.05)/0.19)~1.98e-5; never 0.0 (log-loss domain)
+]
+
+n_cal = n_kel = 0
+for thesis, ticker, event, edate, fair, market, src, side in rows:
+    r = subprocess.run(
+        cal + ["--thesis", thesis, "--ticker", ticker, "--event", event,
+               "--event-date", edate, "--fair", str(fair), "--market", str(market),
+               "--fair-source", src],
+        capture_output=True, text=True)
+    if r.returncode != 0:
+        print(f"CALIB FAIL {ticker}: {r.stderr[:200]}")
+    else:
+        n_cal += 1
+    k = subprocess.run(
+        kel + ["--thesis", thesis, "--ticker", ticker, "--side", side,
+               "--fair", str(fair), "--market", str(market),
+               "--actual-contracts", "0", "--actual-notional-cents", "0",
+               "--note", NOTE],
+        capture_output=True, text=True)
+    if k.returncode != 0:
+        print(f"KELLY FAIL {ticker}: {k.stderr[:200]}")
+    else:
+        n_kel += 1
+print(f"calibration rows upserted: {n_cal}/{len(rows)}; kelly rows logged: {n_kel}/{len(rows)}")

```


## Review

### 1. BLOCKERs

* **Inverted `kelly_side` on `RSENATESEATS-27-E50` (negative-EV side selected):**
  ```python
    ("T-002", "RSENATESEATS-27-E50", "R seats E50", "2026-11-03",
     0.0885, 0.115, "copula rho=0.65", "yes"),
  ```
  `fair` (`0.0885`) is below `market` (`0.115`), so buying YES is negative EV (-2.65c). Every other row in `rows` sets `kelly_side` to `"no"` when `fair < market` and `"yes"` when `fair > market`. This should be `"no"`.

### 2. MINORs

* **Subprocess failures exit 0 and `sys` is unused:**
  ```python
  import subprocess, sys
  ...
      if r.returncode != 0:
          print(f"CALIB FAIL {ticker}: {r.stderr[:200]}")
  ```
  `sys` is imported but never used. If any `calibration.py` or `kelly.py` call fails, the script prints to stdout and still exits with return code `0`, hiding partial failures from any calling runner. Exit non-zero if `n_cal < len(rows) or n_kel < len(rows)`.
* **Hardcoded absolute path:**
  ```python
  S = Path("/home/hatch/workspace/kalshi/scanner")
  ```
  Prefer `Path(__file__).resolve().parent` so the script is not tied to a single user/machine layout.

### 3. Cannot Judge From Diff Alone

* **`kelly.py` argument semantics:** Whether `kelly.py log` expects `--fair` and `--market` to always be YES-side probabilities (inverting internally when `--side no`) and whether it rejects or clamps negative-edge inputs.
* **Market price convention:** Whether `market` values (e.g., `0.625`, `0.075`) are midpoints or executable side asks/bids; using midpoints for Kelly sizing overstates edge by half the spread.
* **Omitted buckets:** `T-002` fair values sum to `0.9719` (`RSENATESEATS-27-E56` is absent, implied fair `~0.0281`). Cannot verify without orderbook context whether `E56` was intentionally filtered out (e.g., spread > 5c as noted for `T-009`).

VERDICT: BLOCKER

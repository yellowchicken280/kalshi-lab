# Code review — h189-ensemble-logger (2026-12-24)

- model: gemini-4-hydrogen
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
diff --git a/scanner/weather_ensemble_read.py b/scanner/weather_ensemble_read.py
new file mode 100644
index 0000000..5d4fe40
--- /dev/null
+++ b/scanner/weather_ensemble_read.py
@@ -0,0 +1,152 @@
+"""H-189 ensemble-spread modal fade read: Open-Meteo ensemble sigma vs
+Kalshi KXHIGH ladder sigma, 4 cities, D-1 15:30Z read owner = hypothesis job.
+
+Appends one row per city to results/h189_ensemble_modal_fade.jsonl.
+Keyless. Kalshi ladder via public orderbook API (direct; weather legs are
+read-only here, no orders). Qualifying trigger per H-189:
+sigma_ens >= max(3.0F, 1.4 * sigma_ladder) and modal spread <= 4c.
+"""
+import json
+import math
+import statistics
+import sys
+from datetime import datetime, timedelta, timezone
+from pathlib import Path
+
+import requests
+
+CITIES = {  # Kalshi series suffix -> (lat, lon)
+    "NY": (40.71, -74.01),
+    "CHI": (41.88, -87.63),
+    "DEN": (39.74, -104.99),
+    "AUS": (30.27, -97.74),
+}
+RESULTS = Path(__file__).parent / "results" / "h189_ensemble_modal_fade.jsonl"
+KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
+
+
+def ensemble_daily_max(lat, lon, target_date):
+    """Per-member daily max temp (F) for target_date (UTC date approx)."""
+    r = requests.get(
+        "https://ensemble-api.open-meteo.com/v1/ensemble",
+        params={"latitude": lat, "longitude": lon, "hourly": "temperature_2m",
+                "models": "gfs_seamless", "forecast_days": 4,
+                "temperature_unit": "fahrenheit", "timezone": "auto"},
+        timeout=30)
+    r.raise_for_status()
+    hourly = r.json()["hourly"]
+    times = hourly["time"]
+    idx = [i for i, t in enumerate(times) if t.startswith(target_date)]
+    if not idx:
+        raise ValueError(f"no ensemble hours for {target_date}")
+    member_max = []
+    for key, vals in hourly.items():
+        if key == "time" or not key.startswith("temperature_2m"):
+            continue
+        day = [vals[i] for i in idx if vals[i] is not None]
+        if day:
+            member_max.append(max(day))
+    if len(member_max) < 5:
+        raise ValueError(f"only {len(member_max)} ensemble members")
+    return member_max
+
+
+def ladder_books(series, date_suffix):
+    """All bucket legs for one KXHIGH event: [(ticker, bid_c, ask_c)]."""
+    r = requests.get(f"{KALSHI}/markets",
+                     params={"series_ticker": series, "status": "open",
+                             "limit": 100}, timeout=30)
+    r.raise_for_status()
+    legs = []
+    for m in r.json().get("markets", []):
+        t = m["ticker"]
+        if date_suffix not in t:
+            continue
+        ob = requests.get(f"{KALSHI}/markets/{t}/orderbook", timeout=30)
+        ob.raise_for_status()
+        fp = ob.json().get("orderbook_fp", {})
+        yes = fp.get("yes_dollars") or []
+        no = fp.get("no_dollars") or []
+        bid = float(yes[-1][0]) * 100 if yes else None
+        ask = 100 - float(no[-1][0]) * 100 if no else None
+        legs.append((t, bid, ask))
+    return legs
+
+
+def ladder_sigma(legs):
+    """Discrete sigma (F) from bucket mids; bucket center from ticker suffix
+    Bxx.x (2F bucket) / Txx (tail, center offset +-1F from strike)."""
+    pts = []
+    for t, bid, ask in legs:
+        if bid is None or ask is None:
+            continue
+        suffix = t.rsplit("-", 1)[-1]
+        try:
+            strike = float(suffix[1:])
+        except ValueError:
+            continue
+        mid = (bid + ask) / 2 / 100
+        if suffix.startswith("B"):
+            center = strike
+        elif suffix.startswith("T"):
+            center = strike  # tail bucket approx; mass is small when modal
+        else:
+            continue
+        pts.append((center, mid))
+    total = sum(p for _, p in pts)
+    if total <= 0 or len(pts) < 3:
+        return None, None, pts
+    mu = sum(c * p for c, p in pts) / total
+    var = sum(p * (c - mu) ** 2 for c, p in pts) / total
+    return mu, math.sqrt(var), pts
+
+
+def main():
+    now = datetime.now(timezone.utc)
+    target = (now + timedelta(days=1)).date()
+    date_suffix = target.strftime("%y%b%d").upper()  # e.g. 26DEC26
+    rows = []
+    for city, (lat, lon) in CITIES.items():
+        row = {"ts": now.isoformat(), "city": city,
+               "target_date": target.isoformat()}
+        try:
+            members = ensemble_daily_max(lat, lon, target.isoformat())
+            row["ens_n"] = len(members)
+            row["ens_mean_f"] = round(statistics.mean(members), 2)
+            row["sigma_ens_f"] = round(statistics.pstdev(members), 2)
+        except Exception as e:
+            row["ens_error"] = str(e)
+        try:
+            legs = ladder_books(f"KXHIGH{city}", date_suffix)
+            row["legs"] = legs
+            mu, sigma, _ = ladder_sigma(legs)
+            row["ladder_mu_f"] = round(mu, 2) if mu else None
+            row["sigma_ladder_f"] = round(sigma, 2) if sigma else None
+            two_sided = [(t, b, a) for t, b, a in legs
+                         if b is not None and a is not None]
+            if two_sided:
+                modal = max(two_sided, key=lambda x: (x[1] + x[2]) / 2)
+                row["modal_leg"] = modal[0]
+                row["modal_bid_c"], row["modal_ask_c"] = modal[1], modal[2]
+                row["modal_spread_c"] = modal[2] - modal[1]
+        except Exception as e:
+            row["ladder_error"] = str(e)
+        se, sl = row.get("sigma_ens_f"), row.get("sigma_ladder_f")
+        row["qualifying"] = bool(
+            se and sl and se >= max(3.0, 1.4 * sl)
+            and (row.get("modal_spread_c") or 99) <= 4)
+        rows.append(row)
+        print(city, row.get("ens_mean_f"), "sigma_ens", se,
+              "sigma_ladder", sl, "modal", row.get("modal_leg"),
+              row.get("modal_bid_c"), "/", row.get("modal_ask_c"),
+              "qualifying", row["qualifying"],
+              row.get("ens_error", ""), row.get("ladder_error", ""))
+    RESULTS.parent.mkdir(exist_ok=True)
+    with RESULTS.open("a") as f:
+        for row in rows:
+            f.write(json.dumps(row) + "\n")
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main())

```


## Review

1. **BLOCKERs**:
   - Falsy-zero bug on `modal_spread_c`:
     ```python
     and (row.get("modal_spread_c") or 99) <= 4)
     ```
     If `modal_spread_c == 0` (locked market), `0 or 99` evaluates to `99`, falsely marking `qualifying = False`. Use `row.get("modal_spread_c", 99) <= 4` (or `is not None`).
   - Falsy-zero bug on `mu` and `sigma`:
     ```python
     row["ladder_mu_f"] = round(mu, 2) if mu else None
     row["sigma_ladder_f"] = round(sigma, 2) if sigma else None
     ```
     `0.0°F` is a plausible winter temperature in DEN/CHI; `if mu else None` silently drops `0.0` to `None`. Same for `se and sl` if `sl == 0.0`. Use `is not None`.

2. **MINORs**:
   - `bid` / `ask` / `modal_spread_c` use unrounded `float(...) * 100` arithmetic, which can introduce float representation noise (e.g. `2.000000000000014`) in the JSONL output.
   - `ladder_sigma` docstring says `Txx (tail, center offset +-1F from strike)` while the code sets `center = strike`.

2b. **PONYTAIL**:
   - `ladder_sigma` returns `(mu, math.sqrt(var), pts)`, but `pts` is discarded at its only call site (`mu, sigma, _ = ladder_sigma(legs)`). Return `(mu, math.sqrt(var))` (and `(None, None)`).

3. **Cannot judge from diff alone**:
   - Whether Kalshi's `orderbook_fp.yes_dollars` / `no_dollars` arrays are guaranteed sorted ascending so `[-1]` is always the best level.

VERDICT: BLOCKER

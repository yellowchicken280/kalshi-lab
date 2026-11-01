# Code review — fedwatch-fallback (2026-11-01)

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
diff --git a/scanner/fedwatch_fallback.py b/scanner/fedwatch_fallback.py
new file mode 100644
index 0000000..59301d8
--- /dev/null
+++ b/scanner/fedwatch_fallback.py
@@ -0,0 +1,310 @@
+#!/usr/bin/env python3
+"""FedWatch benchmark FALLBACK (SPR-003 section 3) — Dec probabilities without CME.
+
+Why this exists
+---------------
+The cme-fedwatch package fetches 30-day fed funds settlements from
+https://www.cmegroup.com/CmeWS/mvc/Settlements/Futures/Settlements/305/FUT
+via curl_cffi (Chrome impersonation, HTTP/2). It has failed for days with
+curl 92 (HTTP/2 stream reset). Diagnosis (2026-11-01):
+
+* System curl (HTTP/1.1) to cmegroup.com: connection timeout, even the homepage.
+* curl_cffi with other impersonations (chrome131, safari): same curl 92 reset.
+* Python requests (urllib3, HTTP/1.1) to the settlements endpoint: HTTP 403
+  with an Akamai JSON body: "This IP address is blocked due to suspected web
+  scraping activity associated with it on this CMEgroup.com page."
+* Same 403 via the GCP kalshi-egress-1 SOCKS tunnel (exit 34.102.110.135,
+  verified live) — so the block is IP-based and hits every egress this lab
+  has, not a protocol/client issue. Forcing HTTP/1.1 does NOT fix it.
+
+Alternate route
+---------------
+Yahoo Finance chart API (query1.finance.yahoo.com, keyless) daily closes for
+the CBOT 30-day fed funds strip (ZQ<month-code><yy>.CBT). Yahoo's close for a
+ZQ contract IS the CME settlement price:
+
+    Validation 2026-11-01: Yahoo closes for 2026-10-29 fed through
+    cme_fedwatch.calc.calculate reproduce the last good CME FedWatch row
+    EXACTLY — Dec 9 hold 20.1 / hike 79.9 (fedwatch_daily.jsonl, trade_date
+    2026-10-29). Run with --self-check to re-run that comparison live.
+
+Math is identical to the package: same cme_fedwatch.calc.calculate, same FOMC
+schedule, same FRED EFFR / target-range inputs (fredgraph.csv, keyless). Only
+the settlement source differs, so a fallback row is directly comparable to
+fedwatch_daily.jsonl rows.
+
+Output
+------
+Appends one row to results/fedwatch_fallback.jsonl:
+  {ts, trade_date, meeting, fedwatch_hold, fedwatch_hike, jan27,
+   source, fallback: true, stale: false, effr, current_target,
+   target_source, settlements, validation}
+On a fresh settle (trade_date newer than fedwatch_status.json's
+last_good_trade_date) it also refreshes that file's last_good_* fields and
+adds last_good_source="fedwatch_fallback (yahoo-finance ZQ closes)".
+It NEVER touches consecutive_failures / last_failure_ts — the package's
+failure cache is only cleared by a successful package run.
+
+Exit code: 0 on a fresh row, 1 if no settlement source works (nothing is
+written and no probability is fabricated).
+"""
+import json
+import sys
+import urllib.request
+from datetime import date, datetime, timedelta, timezone
+from pathlib import Path
+
+sys.path.insert(0, str(Path(__file__).resolve().parent))
+
+BASE = Path(__file__).resolve().parent
+RESULTS = BASE / "results"
+FALLBACK_LOG = RESULTS / "fedwatch_fallback.jsonl"
+STATUS_PATH = RESULTS / "fedwatch_status.json"
+
+MEETING = date(2026, 12, 9)
+MEETING2 = date(2027, 1, 27)  # needed: its month anchors Dec's end rate
+# Contracts the Dec+Jan calc needs: Nov 26 (anchor) .. Feb 27 (anchor).
+CONTRACTS = [(2026, 11), (2026, 12), (2027, 1), (2027, 2)]
+_MONTH_CODES = {1: "F", 2: "G", 3: "H", 4: "J", 5: "K", 6: "M",
+                7: "N", 8: "Q", 9: "U", 10: "V", 11: "X", 12: "Z"}
+_MONTH_NAMES = {1: "JAN", 2: "FEB", 3: "MAR", 4: "APR", 5: "MAY", 6: "JUN",
+                7: "JUL", 8: "AUG", 9: "SEP", 10: "OCT", 11: "NOV", 12: "DEC"}
+
+UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
+                    "(KHTML, like Gecko) Chrome/130.0 Safari/537.36"}
+# Pinned validation: Yahoo closes for this trade date must reproduce the last
+# good CME FedWatch row (fedwatch_daily.jsonl, trade_date 2026-10-29).
+SELF_CHECK_DATE = date(2026, 10, 29)
+SELF_CHECK_DEC = {"3.75%-4.00%": 20.1, "4.00%-4.25%": 79.9}
+
+_YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
+_FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv"
+
+
+def _get_json(url, tries=3):
+    last = None
+    for _ in range(tries):
+        try:
+            req = urllib.request.Request(url, headers=UA)
+            with urllib.request.urlopen(req, timeout=20) as resp:
+                return json.load(resp)
+        except Exception as e:  # noqa: BLE001 - retry then report
+            last = e
+    raise RuntimeError(f"GET {url} failed after {tries} tries: {last}")
+
+
+def _get_text(url, tries=3):
+    """GET text via curl_cffi (Chrome impersonation).
+
+    FRED stalls Python's stdlib/urllib3 TLS clients on this VM (read
+    timeouts on every try, 2026-11-01) while system curl and curl_cffi
+    both return 200 in <1s — the same client the cme-fedwatch package
+    itself uses for FRED. Do NOT "simplify" this back to urllib.
+    """
+    from curl_cffi import requests as creq
+    last = None
+    for _ in range(tries):
+        try:
+            session = creq.Session(impersonate="chrome")
+            resp = session.get(url, timeout=20)
+            resp.raise_for_status()
+            return resp.text
+        except Exception as e:  # noqa: BLE001 - retry then report
+            last = e
+    raise RuntimeError(f"GET {url} failed after {tries} tries: {last}")
+
+
+def _yahoo_symbol(year, month):
+    return f"ZQ{_MONTH_CODES[month]}{year % 100:02d}.CBT"
+
+
+def _month_label(year, month):
+    return f"{_MONTH_NAMES[month]} {year % 100:02d}"
+
+
+def fetch_yahoo_bars(year, month, start, end):
+    """Daily closes for one ZQ contract: {date: close}."""
+    p1 = int(datetime(start.year, start.month, start.day,
+                      tzinfo=timezone.utc).timestamp())
+    p2 = int(datetime(end.year, end.month, end.day,
+                      tzinfo=timezone.utc).timestamp())
+    url = (_YAHOO.format(sym=_yahoo_symbol(year, month))
+           + f"?period1={p1}&period2={p2}&interval=1d")
+    data = _get_json(url)
+    result = (data.get("chart") or {}).get("result")
+    if not result:
+        raise RuntimeError(f"Yahoo returned no result for "
+                           f"{_yahoo_symbol(year, month)}: "
+                           f"{(data.get('chart') or {}).get('error')}")
+    quote = result[0]["indicators"]["quote"][0]
+    out = {}
+    for ts, close in zip(result[0]["timestamp"], quote["close"]):
+        if close is None:
+            continue
+        out[datetime.fromtimestamp(ts, tz=timezone.utc).date()] = float(close)
+    return out
+
+
+def newest_settle_day(lookback=14):
+    """Newest date with a close for every contract in the strip.
+
+    Weekends/holidays have no bars, so walk back from today. Returns
+    (trade_date, {month label: settle}).
+    """
+    today = date.today()
+    start, end = today - timedelta(days=lookback), today + timedelta(days=1)
+    bars = {ym: fetch_yahoo_bars(*ym, start, end) for ym in CONTRACTS}
+    candidates = sorted(set.intersection(*[set(b) for b in bars.values()]),
+                        reverse=True)
+    for day in candidates:
+        if day.weekday() >= 5:
+            continue
+        return day, {_month_label(*ym): bars[ym][day] for ym in CONTRACTS}
+    raise RuntimeError("No common trading day in Yahoo ZQ strip "
+                       f"over the last {lookback} days")
+
+
+def fetch_fred_series(series_id, start, end):
+    """{date: value} from fredgraph.csv (keyless, same feed the package uses)."""
+    url = (_FRED + f"?id={series_id}&cosd={start.isoformat()}"
+           f"&coed={end.isoformat()}")
+    out = {}
+    for line in _get_text(url).strip().split("\n")[1:]:
+        parts = line.split(",")
+        if len(parts) == 2 and parts[1] not in (".", ""):
+            out[date.fromisoformat(parts[0])] = float(parts[1])
+    return out
+
+
+def fred_context(trade_date):
+    """EFFR + target range in effect on trade_date, mirroring the package.
+
+    Returns (effr, (lower, upper), target_source). FRED publishes EFFR with
+    a ~1-day lag; the range series is daily, so a lagging read still pins
+    the range that was in effect on the trade date.
+    """
+    effr_hist = fetch_fred_series("EFFR", trade_date - timedelta(days=30),
+                                  trade_date)
+    if not effr_hist:
+        raise RuntimeError("FRED EFFR fetch returned no rows")
+    effr = effr_hist[max(effr_hist)]
+    lo = fetch_fred_series("DFEDTARL", trade_date - timedelta(days=14),
+                           trade_date)
+    hi = fetch_fred_series("DFEDTARU", trade_date - timedelta(days=14),
+                           trade_date)
+    common = sorted(set(lo) & set(hi))
+    if common:
+        day = max(d for d in common if d <= trade_date)
+        return effr, (lo[day], hi[day]), "fred"
+    # FRED range unavailable: floor the EFFR into its 25bp band (package's
+    # own fallback; labelled as an estimate, never as published data).
+    from cme_fedwatch.calc import current_target_range
+    return effr, current_target_range(effr), "estimated"
+
+
+def compute(trade_date, settlements):
+    """Dec 9 (+ Jan 27 anchor) probabilities from settlement rows."""
+    from cme_fedwatch.calc import calculate
+    from cme_fedwatch.fomc import schedule_horizon, schedule_status
+    effr, current_range, target_source = fred_context(trade_date)
+    rows = [{"month": m, "settle": s, "volume": 0, "open_interest": 0}
+            for m, s in settlements.items()]
+    meetings = calculate(rows, [MEETING, MEETING2], current_range,
+                         schedule_horizon())
+    dec = next((m for m in meetings if m["date"] == MEETING.isoformat()), None)
+    if dec is None:
+        raise RuntimeError("calc could not bootstrap the Dec 9 meeting "
+                           f"from settlements {settlements}")
+    jan = next((m for m in meetings if m["date"] == MEETING2.isoformat()),
+               None)
+    return {
+        "effr": effr,
+        "current_target": f"{current_range[0]:.2f}%-{current_range[1]:.2f}%",
+        "target_source": target_source,
+        "trade_date": trade_date.isoformat(),
+        "schedule_status": schedule_status(),
+        "meetings": meetings,
+        "dec": dec,
+        "jan": jan,
+    }
+
+
+def self_check():
+    """Recompute the pinned 2026-10-29 row from Yahoo and compare to CME."""
+    start, end = SELF_CHECK_DATE - timedelta(days=7), SELF_CHECK_DATE + timedelta(days=1)
+    bars = {ym: fetch_yahoo_bars(*ym, start, end) for ym in CONTRACTS}
+    settlements = {_month_label(*ym): bars[ym][SELF_CHECK_DATE]
+                   for ym in CONTRACTS}
+    out = compute(SELF_CHECK_DATE, settlements)
+    got = out["dec"]["probabilities"]
+    ok = all(abs(got.get(k, 0) - v) < 0.05 for k, v in SELF_CHECK_DEC.items())
+    print(json.dumps({"self_check_date": SELF_CHECK_DATE.isoformat(),
+                      "yahoo_implied": got, "cme_actual": SELF_CHECK_DEC,
+                      "match": ok}))
+    return ok
+
+
+def update_status(computed):
+    """Refresh last_good_* in fedwatch_status.json on a fresh settle only.
+
+    consecutive_failures / last_failure_ts are left untouched: only a
+    successful cme-fedwatch package run clears the failure cache.
+    """
+    status = json.loads(STATUS_PATH.read_text()) if STATUS_PATH.exists() else {}
+    last_good = status.get("last_good_trade_date")
+    if last_good and computed["trade_date"] <= last_good:
+        return False
+    meetings = {
+        m["date"]: {
+            "effr": computed["effr"],
+            "current_target": computed["current_target"],
+            "target_source": computed["target_source"],
+            "trade_date": computed["trade_date"],
+            "schedule_status": computed["schedule_status"],
+            "meetings": [m],
+        }
+        for m in computed["meetings"]
+    }
+    status["last_good_trade_date"] = computed["trade_date"]
+    status["last_good_meetings"] = {**status.get("last_good_meetings", {}),
+                                    **meetings}
+    status["last_good_source"] = "fedwatch_fallback (yahoo-finance ZQ closes)"
+    STATUS_PATH.write_text(json.dumps(status, indent=1) + "\n")
+    return True
+
+
+def main(argv):
+    if "--self-check" in argv:
+        return 0 if self_check() else 1
+    trade_date, settlements = newest_settle_day()
+    computed = compute(trade_date, settlements)
+    probs = computed["dec"]["probabilities"]
+    row = {
+        "ts": datetime.now(timezone.utc).isoformat(),
+        "trade_date": trade_date.isoformat(),
+        "meeting": MEETING.isoformat(),
+        "fedwatch_hold": probs.get("3.75%-4.00%"),
+        "fedwatch_hike": probs.get("4.00%-4.25%"),
+        "jan27": (computed["jan"] or {}).get("probabilities"),
+        "source": "yahoo-finance ZQ closes (settlement proxy)",
+        "fallback": True,
+        "stale": False,
+        "effr": computed["effr"],
+        "current_target": computed["current_target"],
+        "target_source": computed["target_source"],
+        "settlements": settlements,
+        "validation": ("Yahoo closes for 2026-10-29 reproduce CME "
+                       "20.1/79.9 exactly; re-run with --self-check"),
+    }
+    if row["fedwatch_hold"] is None or row["fedwatch_hike"] is None:
+        raise RuntimeError(f"Dec probabilities missing from {probs}")
+    RESULTS.mkdir(exist_ok=True)
+    with open(FALLBACK_LOG, "a") as f:
+        f.write(json.dumps(row) + "\n")
+    refreshed = update_status(computed)
+    print(json.dumps({**row, "status_refreshed": refreshed}))
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main(sys.argv[1:]))

```


## Review

### 1. BLOCKERs

* **Intraday last-trade prices are ingested as official CME settlements and permanently lock out the real settlement for that `trade_date`.**
  ```python
  def fetch_yahoo_bars(year, month, start, end):
      ...
      for ts, close in zip(result[0]["timestamp"], quote["close"]):
          if close is None:
              continue
          out[datetime.fromtimestamp(ts, tz=timezone.utc).date()] = float(close)
  ```
  ```python
  def newest_settle_day(lookback=14):
      today = date.today()
      start, end = today - timedelta(days=lookback), today + timedelta(days=1)
  ```
  ```python
  def update_status(computed):
      ...
      last_good = status.get("last_good_trade_date")
      if last_good and computed["trade_date"] <= last_good:
          return False
  ```
  1. Yahoo's `/v8/finance/chart` with `interval=1d` appends an in-progress bar for the active session whose `close` is `regularMarketPrice` (last trade), not the CME daily settlement. Even after the 14:00 CT settlement window, Yahoo's daily bar holds the last trade price until overnight reconciliation.
  2. For the live bar, `timestamp` is `regularMarketTime`. Once Globex reopens at 17:00 CT (22:00/23:00 UTC) or trades past 00:00 UTC, `datetime.fromtimestamp(ts, tz=timezone.utc).date()` maps evening US prints onto the next UTC date, while `date.today()` uses local time.
  3. Because `update_status()` refuses to overwrite when `computed["trade_date"] <= last_good`, running this script once during the day (before official settlement is posted on Yahoo) writes intraday prices to `fedwatch_status.json` for `today` and blocks the actual settlement from updating `fedwatch_status.json` later that day.

* **Stale settlements (up to 14 days old) are silently emitted with `"stale": False`.**
  ```python
  def newest_settle_day(lookback=14):
      ...
      for day in candidates:
          if day.weekday() >= 5:
              continue
          return day, {_month_label(*ym): bars[ym][day] for ym in CONTRACTS}
  ```
  ```python
      row = {
          ...
          "stale": False,
  ```
  Once November begins, `ZQX26.CBT` (spot-month Nov 2026) frequently has zero-volume sessions where Yahoo emits `close: None`. `set.intersection` across all 4 contracts drops any day where even one contract didn't print, walking back up to 14 days and reporting an old `trade_date` as `"stale": False` with exit code `0`.

* **Hardcoded rate buckets silently drop third-bucket probabilities or crash if implied rates shift.**
  ```python
          "fedwatch_hold": probs.get("3.75%-4.00%"),
          "fedwatch_hike": probs.get("4.00%-4.25%"),
  ...
      if row["fedwatch_hold"] is None or row["fedwatch_hike"] is None:
          raise RuntimeError(f"Dec probabilities missing from {probs}")
  ```
  - `hold` and `hike` are hardcoded to `"3.75%-4.00%"` and `"4.00%-4.25%"` rather than derived from `current_range` returned by `fred_context()`.
  - If `cme_fedwatch.calc.calculate` assigns any probability to an adjacent bucket (e.g. `"3.50%-3.75%"` or `"4.25%-4.50%"`), it is silently omitted and `fedwatch_hold + fedwatch_hike < 100`. If one of the two hardcoded buckets hits 0% and is omitted from `probs`, the script crashes with `RuntimeError`.

* **Non-atomic write to `fedwatch_status.json` and mixed-date meeting state.**
  ```python
      status["last_good_trade_date"] = computed["trade_date"]
      status["last_good_meetings"] = {**status.get("last_good_meetings", {}),
                                      **meetings}
      status["last_good_source"] = "fedwatch_fallback (yahoo-finance ZQ closes)"
      STATUS_PATH.write_text(json.dumps(status, indent=1) + "\n")
  ```
  - `STATUS_PATH.write_text(...)` overwrites `fedwatch_status.json` in place; a concurrent reader in the scanner can read a partial/empty JSON file. Write to a `.tmp` file in `RESULTS` and `os.replace()`.
  - Merging `{**status.get("last_good_meetings", {}), **meetings}` leaves any other FOMC meetings previously written by `cme-fedwatch` in `last_good_meetings` with stale probabilities while advancing top-level `last_good_trade_date`.

---

### 2. MINORs

* **Unhandled `KeyError` when Yahoo returns an empty chart window:**
  ```python
  quote = result[0]["indicators"]["quote"][0]
  for ts, close in zip(result[0]["timestamp"], quote["close"]):
  ```
  When a contract has no trades in `[period1, period2]`, Yahoo returns `result[0]` without `"timestamp"` or `"close"`, raising an unhandled `KeyError`.
* **Unconditional append to `FALLBACK_LOG` on repeated runs:**
  `main()` appends to `results/fedwatch_fallback.jsonl` on every invocation even when `update_status()` returns `False` (`trade_date <= last_good_trade_date`), contradicting the docstring (`Exit code: 0 on a fresh row`).

---

### 2b. PONYTAIL Pass

* **Re-implementing `cme_fedwatch`'s FRED fetcher (`_FRED`, `_get_text`, `fetch_fred_series`, `fred_context`, lines 81, 96–115, 167–203):**
  `cme_fedwatch` is already imported in this script (`from cme_fedwatch.calc import ...`) and, as the docstring notes, already fetches EFFR and target range from `fredgraph.csv` via `curl_cffi`. Call `cme_fedwatch`'s existing FRED helpers instead of duplicating ~55 lines of HTTP/CSV parsing logic.
* **Two different HTTP clients (`_get_json` via `urllib.request` vs `_get_text` via `curl_cffi`, lines 84–115):**
  `curl_cffi` is already used in `_get_text`. Using `creq.get(url, impersonate="chrome", timeout=20)` for both JSON and text eliminates `urllib.request`, `UA`, and `_get_json`, and avoids leaking an unclosed `creq.Session()` on every retry.
* **Dead `sys.path` manipulation (line 57):**
  ```python
  sys.path.insert(0, str(Path(__file__).resolve().parent))
  ```
  Nothing from `scanner/` is imported. Delete.
* **`_MONTH_NAMES` lookup table (lines 70–71, 121–122):**
  `date(year, month, 1).strftime("%b %y").upper()` is stdlib; `_MONTH_NAMES` and `_month_label` can be deleted.

---

### 3. Missing Context

* **`cme_fedwatch` internals & FOMC schedule:** Cannot see `cme_fedwatch/fomc.py` or `cme_fedwatch/calc.py` to verify whether a November 2026 FOMC meeting exists in `schedule_horizon()` and how `calculate()` behaves when only `[2026-12-09, 2027-01-27]` are passed, or whether `calculate()` omits 0%-probability buckets.
* **Downstream consumers of `fedwatch_status.json` and `fedwatch_fallback.jsonl`:** Cannot see how the scanner/strategy consumes `last_good_meetings` or `fedwatch_hold` / `fedwatch_hike` for order sizing or edge calculation.
* **Cron / invocation schedule:** Cannot see at what time of day `fedwatch_fallback.py` is scheduled to run relative to CME's 14:00 CT settlement and Yahoo's overnight settlement update.

VERDICT: BLOCKER

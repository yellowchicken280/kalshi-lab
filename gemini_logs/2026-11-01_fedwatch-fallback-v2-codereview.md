# Code review — fedwatch-fallback-v2 (2026-11-01)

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
index 0000000..0a43909
--- /dev/null
+++ b/scanner/fedwatch_fallback.py
@@ -0,0 +1,342 @@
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
+schedule, same FRED EFFR / target-range inputs (the package's own helpers).
+Only the settlement source differs, so a fallback row is directly comparable
+to fedwatch_daily.jsonl rows.
+
+Session rules (Argon BLOCKER fixes, 2026-11-01)
+-----------------------------------------------
+* COMPLETED SESSIONS ONLY: Yahoo's 1d bar for the active session is the last
+  trade, not the settlement, and is not reconciled until overnight. Only a
+  trade_date strictly before today (America/New_York) is ever used, so a
+  morning run can never lock an intraday price into fedwatch_status.json.
+* FRESHNESS CAP: the newest common strip day must be within 4 calendar days
+  of today ET (covers Fri -> Mon). Older than that, the script fails loudly
+  (exit 1, nothing written) instead of emitting a stale settle as fresh.
+* DERIVED BUCKETS: hold/hike labels come from the FRED target range in
+  effect on the trade date, not hardcoded strings; the full probability dict
+  is recorded, and a 0% bucket reads as 0.0 (calc omits it) rather than a
+  crash. Any probability outside hold/hike is reported as other_buckets_pct.
+* ATOMIC STATUS WRITE: fedwatch_status.json is written via tmp + os.replace
+  (same pattern as shared_snapshot.atomic_write) so a concurrent reader never
+  sees a truncated file. last_good_meetings is REPLACED wholesale with the
+  fallback's meetings (no merge with older package meetings).
+* IDEMPOTENT: a rerun for an already-recorded trade_date appends nothing.
+
+Limits
+------
+* The strip is valid while the Nov 2026 contract is listed (last trades
+  Nov 30). If a contract disappears (expiry, Yahoo delisting) the script
+  fails loudly; a December re-strip needs re-derivation, not a silent walk.
+* FRED stalls Python's stdlib/urllib3 TLS clients on this VM (read timeouts,
+  2026-11-01) while curl_cffi returns 200 in <1s — so ALL HTTP here goes
+  through curl_cffi, the same client the package uses. Do NOT "simplify"
+  this back to urllib/requests.
+
+Output
+------
+Appends one row to results/fedwatch_fallback.jsonl (idempotent per
+trade_date). On a fresh settle it also refreshes fedwatch_status.json's
+last_good_* fields and adds last_good_source="fedwatch_fallback
+(yahoo-finance ZQ closes)". It NEVER touches consecutive_failures /
+last_failure_ts — the package's failure cache is only cleared by a
+successful cme-fedwatch package run.
+
+Exit 0 when a fresh row is written or the settle is already recorded;
+exit 1 when no fresh settle can be produced (nothing written, no
+probability fabricated).
+"""
+import json
+import os
+import sys
+from datetime import date, datetime, timedelta, timezone
+from pathlib import Path
+from zoneinfo import ZoneInfo
+
+from cme_fedwatch import _range_for, fetch_effr
+from cme_fedwatch.calc import _month_key, calculate
+from cme_fedwatch.fomc import schedule_horizon, schedule_status
+from curl_cffi import requests as creq
+
+BASE = Path(__file__).resolve().parent
+RESULTS = BASE / "results"
+FALLBACK_LOG = RESULTS / "fedwatch_fallback.jsonl"
+STATUS_PATH = RESULTS / "fedwatch_status.json"
+
+ET = ZoneInfo("America/New_York")
+MEETING = date(2026, 12, 9)
+MEETING2 = date(2027, 1, 27)  # needed: its month anchors Dec's end rate
+# Contracts the Dec+Jan calc needs: Nov 26 (anchor) .. Feb 27 (anchor).
+CONTRACTS = [(2026, 11), (2026, 12), (2027, 1), (2027, 2)]
+_MONTH_CODES = {1: "F", 2: "G", 3: "H", 4: "J", 5: "K", 6: "M",
+                7: "N", 8: "Q", 9: "U", 10: "V", 11: "X", 12: "Z"}
+# Newest common strip day must be this fresh (calendar days vs today ET);
+# 4 covers Fri -> Mon. Older means the source is broken: fail, don't emit.
+MAX_AGE_DAYS = 4
+# Pinned validation: Yahoo closes for this trade date must reproduce the last
+# good CME FedWatch row (fedwatch_daily.jsonl, trade_date 2026-10-29).
+SELF_CHECK_DATE = date(2026, 10, 29)
+SELF_CHECK_DEC = {"3.75%-4.00%": 20.1, "4.00%-4.25%": 79.9}
+
+_YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
+
+
+def _get_json(url, tries=3):
+    last = None
+    for _ in range(tries):
+        try:
+            resp = creq.get(url, impersonate="chrome", timeout=20)
+            resp.raise_for_status()
+            return resp.json()
+        except Exception as e:  # noqa: BLE001 - retry then report
+            last = e
+    raise RuntimeError(f"GET {url} failed after {tries} tries: {last}")
+
+
+def _yahoo_symbol(year, month):
+    return f"ZQ{_MONTH_CODES[month]}{year % 100:02d}.CBT"
+
+
+def fetch_yahoo_bars(year, month, start, end):
+    """Daily closes for one ZQ contract: {date (ET): close}.
+
+    A contract with no trades in the window returns an empty dict (Yahoo
+    omits timestamp/close); that is a missing source, not an error here —
+    the caller decides whether the strip is complete.
+    """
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
+    bar = result[0]
+    timestamps = bar.get("timestamp") or []
+    quote = (bar.get("indicators") or {}).get("quote") or [{}]
+    closes = quote[0].get("close") or []
+    out = {}
+    for ts, close in zip(timestamps, closes):
+        if close is None:
+            continue
+        # Yahoo daily timestamps are midnight ET; date them in ET, never UTC.
+        out[datetime.fromtimestamp(ts, tz=ET).date()] = float(close)
+    return out
+
+
+def newest_settle_day(lookback=14):
+    """Newest COMPLETED session with a close for every contract in the strip.
+
+    Completed = strictly before today ET (today's bar is an intraday last
+    trade, not a settlement). Fails loudly if the newest such day is older
+    than MAX_AGE_DAYS. Returns (trade_date, {month label: settle}).
+    """
+    today_et = datetime.now(ET).date()
+    start, end = today_et - timedelta(days=lookback), today_et + timedelta(days=1)
+    bars = {ym: fetch_yahoo_bars(*ym, start, end) for ym in CONTRACTS}
+    common = set.intersection(*[set(b) for b in bars.values()]) if bars else set()
+    candidates = sorted((d for d in common if d < today_et), reverse=True)
+    if not candidates:
+        raise RuntimeError("No completed trading day in Yahoo ZQ strip "
+                           f"over the last {lookback} days")
+    day = candidates[0]
+    age = (today_et - day).days
+    if age > MAX_AGE_DAYS:
+        raise RuntimeError(
+            f"Newest common ZQ strip day {day} is {age}d old "
+            f"(cap {MAX_AGE_DAYS}d); source looks broken, refusing to emit "
+            "a stale settle as fresh")
+    return day, {_month_key(*ym): bars[ym][day] for ym in CONTRACTS}
+
+
+def fred_context(trade_date):
+    """EFFR + target range in effect on trade_date, via the package helpers.
+
+    Returns (effr, (lower, upper), target_source). _range_for fetches the
+    DFEDTARL/DFEDTARU history and falls back to an EFFR-derived estimate
+    (labelled "estimated") when FRED's range series is unavailable.
+    """
+    effr = fetch_effr()
+    (lower, upper), target_source = _range_for(trade_date)
+    return effr, (lower, upper), target_source
+
+
+def compute(trade_date, settlements):
+    """Dec 9 (+ Jan 27 anchor) probabilities from settlement rows."""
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
+        "current_range": current_range,
+        "target_source": target_source,
+        "trade_date": trade_date.isoformat(),
+        "schedule_status": schedule_status(),
+        "meetings": meetings,
+        "dec": dec,
+        "jan": jan,
+    }
+
+
+def _range_label(lower, upper):
+    return f"{lower:.2f}%-{upper:.2f}%"
+
+
+def build_row(trade_date, settlements, computed):
+    """One fallback row. Buckets derive from the FRED range in effect."""
+    probs = computed["dec"]["probabilities"]
+    lo, hi = computed["current_range"]
+    hold = _range_label(lo, hi)
+    hike = _range_label(hi, hi + 0.25)
+    # calc omits 0% buckets, so .get(..., 0.0): a missing bucket is 0%, not
+    # a crash. Anything outside hold/hike is reported, never dropped.
+    hold_p = probs.get(hold, 0.0)
+    hike_p = probs.get(hike, 0.0)
+    return {
+        "ts": datetime.now(timezone.utc).isoformat(),
+        "trade_date": trade_date.isoformat(),
+        "meeting": MEETING.isoformat(),
+        "fedwatch_hold": hold_p,
+        "fedwatch_hike": hike_p,
+        "probabilities": probs,
+        "other_buckets_pct": round(100.0 - hold_p - hike_p, 1),
+        "jan27": (computed["jan"] or {}).get("probabilities"),
+        "source": "yahoo-finance ZQ closes (settlement proxy)",
+        "fallback": True,
+        "stale": False,
+        "age_days": (datetime.now(ET).date() - trade_date).days,
+        "effr": computed["effr"],
+        "current_target": computed["current_target"],
+        "target_source": computed["target_source"],
+        "settlements": settlements,
+        "validation": ("Yahoo closes for 2026-10-29 reproduce CME "
+                       "20.1/79.9 exactly; re-run with --self-check"),
+    }
+
+
+def self_check():
+    """Recompute the pinned 2026-10-29 row from Yahoo and compare to CME."""
+    start = SELF_CHECK_DATE - timedelta(days=7)
+    end = SELF_CHECK_DATE + timedelta(days=1)
+    bars = {ym: fetch_yahoo_bars(*ym, start, end) for ym in CONTRACTS}
+    settlements = {_month_key(*ym): bars[ym][SELF_CHECK_DATE]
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
+def _last_logged_trade_date():
+    if not FALLBACK_LOG.exists():
+        return None
+    for line in reversed(FALLBACK_LOG.read_text().strip().split("\n")):
+        if line.strip():
+            return json.loads(line).get("trade_date")
+    return None
+
+
+def _atomic_write(path, text):
+    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
+    tmp.write_text(text)
+    os.replace(tmp, path)
+
+
+def update_status(computed):
+    """Refresh last_good_* in fedwatch_status.json on a fresh settle only.
+
+    consecutive_failures / last_failure_ts are left untouched: only a
+    successful cme-fedwatch package run clears the failure cache.
+    last_good_meetings is replaced wholesale with this run's meetings —
+    no merge with older package meetings, so the file always describes
+    exactly last_good_trade_date. Returns True when refreshed.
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
+    status["last_good_meetings"] = meetings
+    status["last_good_source"] = "fedwatch_fallback (yahoo-finance ZQ closes)"
+    _atomic_write(STATUS_PATH, json.dumps(status, indent=1) + "\n")
+    return True
+
+
+def main(argv):
+    if "--self-check" in argv:
+        return 0 if self_check() else 1
+    trade_date, settlements = newest_settle_day()
+    if _last_logged_trade_date() == trade_date.isoformat():
+        print(json.dumps({"trade_date": trade_date.isoformat(),
+                          "status": "already_recorded",
+                          "action": "no append, no status refresh"}))
+        return 0
+    computed = compute(trade_date, settlements)
+    row = build_row(trade_date, settlements, computed)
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

**B1. `newest_settle_day()` + `main()` silently masks incomplete strips, contract expiry, and multi-day weekday outages with `exit 0`**
```python
    bars = {ym: fetch_yahoo_bars(*ym, start, end) for ym in CONTRACTS}
    common = set.intersection(*[set(b) for b in bars.values()]) if bars else set()
    candidates = sorted((d for d in common if d < today_et), reverse=True)
...
    day = candidates[0]
    age = (today_et - day).days
    if age > MAX_AGE_DAYS:
        raise RuntimeError(...)
```
and in `main()`:
```python
    trade_date, settlements = newest_settle_day()
    if _last_logged_trade_date() == trade_date.isoformat():
        print(json.dumps({"trade_date": trade_date.isoformat(),
                          "status": "already_recorded",
                          "action": "no append, no status refresh"}))
        return 0
```
Two failure modes violate the documented contract (*"If a contract disappears (expiry, Yahoo delisting) the script fails loudly; a December re-strip needs re-derivation, not a silent walk"* and *"exit 1 when no fresh settle can be produced"*):
1. **Silent intersection walk-back on partial strip / Nov 30 expiry:** If 3 contracts have yesterday's close (e.g., `2026-11-03`, or `2026-12-01` after `ZQX26` expires on Nov 30) but 1 contract is missing yesterday's bar (zero volume, delayed Yahoo bar, or `ZQX26` expiry), `set.intersection` silently drops the newest trading day and falls back to the last date all 4 contracts shared. If that older date was already recorded, `main()` sees `_last_logged_trade_date() == trade_date.isoformat()` and **exits 0 (`already_recorded`)** instead of failing loudly (this will happen on Dec 1–4 after `ZQX26` expires on Nov 30). If that older date was not yet recorded, it logs an older session as `"stale": False` even though a newer completed session exists in the strip.
   - **Fix:** Compute `newest_any = max((d for b in bars.values() for d in b if d < today_et), default=None)` across the union of contracts, and raise `RuntimeError` if any contract in `CONTRACTS` is missing `newest_any`.
2. **Multi-day weekday outages exit 0:** Because `MAX_AGE_DAYS = 4` (sized for Fri $\to$ Mon/Tue) is checked without considering whether a newer trading day should exist, if Monday's settle is logged on Tuesday and Yahoo then fails to publish Tuesday, Wednesday, and Thursday settles, runs on Wednesday (`age=2`), Thursday (`age=3`), and Friday (`age=4`) will all return Monday's date, match `_last_logged_trade_date()`, and **exit 0 (`already_recorded`)** for three consecutive days.

**B2. `fetch_yahoo_bars()` allows evening Globex / unreconciled `regularMarketTime` bars to overwrite a completed day's settlement**
```python
    for ts, close in zip(timestamps, closes):
        if close is None:
            continue
        # Yahoo daily timestamps are midnight ET; date them in ET, never UTC.
        out[datetime.fromtimestamp(ts, tz=ET).date()] = float(close)
```
When querying Yahoo `/v8/finance/chart` with `interval=1d` and `period2` in the future (`today_et + 1 day`), reconciled daily bars have timestamps at `00:00:00` `America/New_York`, while the final entry in `timestamp` is the live quote at `meta.regularMarketTime`.
- CME Globex for trade date $D$ (e.g., Tuesday) opens at **18:00 ET on $D-1$ (Monday evening)**.
- If a less-liquid contract (`ZQG27.CBT` or expiring `ZQX26.CBT`) trades between 18:00 ET and 23:59 ET on $D-1$ (which belongs to session $D$, not $D-1$'s settlement) and does not trade after 00:00 ET on $D$ before the morning run, its appended `regularMarketTime` bar has timestamp $D-1\text{ 18:xx–23:xx ET}$.
- `datetime.fromtimestamp(ts, tz=ET).date()` maps that live Globex bar to $D-1$, and because it is last in `timestamps`, it **overwrites** `out[D-1]` (the `00:00:00 ET` settlement bar) with an intraday trade from the next session.
- Similarly, if the script runs early on morning $D$ before Yahoo's overnight settlement reconciliation finishes, $D-1$'s bar has a non-midnight `regularMarketTime` timestamp (~16:59 ET) carrying the last trade rather than settlement.
- **Fix:** Check `dt = datetime.fromtimestamp(ts, tz=ET)` and only accept reconciled daily bars stamped at midnight ET (`dt.hour == 0 and dt.minute == 0`).

---

### 2. MINORs

- **`compute()` / `fred_context()` uses live `fetch_effr()` regardless of `trade_date`:**
  ```python
  def fred_context(trade_date):
      effr = fetch_effr()
      (lower, upper), target_source = _range_for(trade_date)
      return effr, (lower, upper), target_source
  ```
  `fetch_effr()` returns the latest EFFR, not EFFR as of `trade_date`. More importantly, if FRED's `DFEDTARL`/`DFEDTARU` series fails and `_range_for(trade_date)` falls back to `"estimated"`, `cme_fedwatch` estimates the target range from current EFFR rather than historical EFFR on `trade_date` (which breaks `--self-check` if rates change and FRED range series is down).
- **Order of operations in `main()`:** `FALLBACK_LOG` is appended before `update_status(computed)` runs. If `update_status` raises (e.g., malformed `fedwatch_status.json`), a subsequent retry will hit `_last_logged_trade_date() == trade_date.isoformat()` and return early without ever refreshing `fedwatch_status.json`.

---

### 2b. PONYTAIL Pass

- **Duplicate `_atomic_write` helper (lines 285–288):** The docstring notes this is the `"same pattern as shared_snapshot.atomic_write"`. If `shared_snapshot.atomic_write` is importable from `scanner`, call it instead of re-implementing `_atomic_write`.
- **Single-use wrapper `fred_context(trade_date)` (lines 186–195):** Called only once at line 200 and only wraps two lines (`fetch_effr()` and `_range_for(trade_date)`). Inline into `compute()`.
- **Duplicate target range formatting (lines 213 vs 224–225):** `_range_label(lower, upper)` is defined on line 224 (`f"{lower:.2f}%-{upper:.2f}%"`), while line 213 formats `f"{current_range[0]:.2f}%-{current_range[1]:.2f}%"` inline. Reuse `_range_label(*current_range)`.

---

### 3. Missing Context

- **Downstream consumers of `fedwatch_status.json`:** `update_status()` replaces `last_good_meetings` with only `2026-12-09` and `2027-01-27`. Cannot verify from this diff alone whether any downstream scanner/sizing consumer expects full-horizon FOMC meetings in `last_good_meetings` or if only `2026-12-09` is read.
- **Cron/scheduler invocation time:** Cannot see when `fedwatch_fallback.py` is scheduled relative to Yahoo's overnight CME settlement reconciliation window.

VERDICT: BLOCKER

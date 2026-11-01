# Code review — fedwatch-fallback-v3 (2026-11-01)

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
index 0000000..3ff1ad9
--- /dev/null
+++ b/scanner/fedwatch_fallback.py
@@ -0,0 +1,375 @@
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
+* MIDNIGHT BARS ONLY: reconciled Yahoo daily bars are stamped exactly
+  00:00:00 ET (verified 2026-11-01 across the strip). Any bar stamped at
+  another time is a live Globex / unreconciled regularMarketTime quote and
+  is dropped — it must never overwrite a settlement.
+* COMPLETED SESSIONS ONLY: only a trade_date strictly before today
+  (America/New_York) is ever used; today's bar is an intraday last trade.
+* NEWEST-DAY COMPLETENESS: the trade date is the newest day ANY contract
+  printed, and EVERY contract must have a bar that day. A partial strip
+  (zero-volume contract, delayed Yahoo bar, Nov contract expiry after
+  Nov 30) fails loudly naming the missing contract — never a silent
+  walk-back to an older shared day.
+* EXPECTED-WEEKDAY RULE: the trade date must equal the latest weekday
+  before today ET. A run whose newest strip day is older fails loudly
+  (exit 1, nothing written) instead of exiting 0 on an already-recorded
+  row while Yahoo is behind. Caveat: the day after a US market holiday
+  this also fails loudly — the message names the expected date, so it is
+  diagnosable, and the benchmark simply stays one day staler.
+* DERIVED BUCKETS: hold/hike labels come from the FRED target range in
+  effect on the trade date, not hardcoded strings; the full probability dict
+  is recorded, and a 0% bucket reads as 0.0 (calc omits it) rather than a
+  crash. Any probability outside hold/hike is reported as other_buckets_pct.
+* EFFR AS OF trade_date (not live): the EFFR and any estimated range are
+  taken from FRED history on the trade date, so --self-check stays valid
+  even if rates move later.
+* ATOMIC STATUS WRITE via shared_snapshot.atomic_write (tmp + os.replace),
+  so a concurrent reader never sees a truncated file. last_good_meetings is
+  REPLACED wholesale with this run's meetings — no merge with older package
+  meetings. Downstream check (2026-11-01): shared_snapshot.py passes
+  last_good_meetings through wholesale and never looks up a specific
+  meeting key; T-010/T-013 read only the Dec 9 meeting.
+* IDEMPOTENT + STATUS-FIRST: update_status runs before the log append, so
+  a retry after a failed status write still refreshes it; a rerun for an
+  already-recorded trade_date appends nothing.
+
+Limits
+------
+* The strip is valid while the Nov 2026 contract is listed (last trades
+  Nov 30). If a contract disappears the script fails loudly; a December
+  re-strip needs re-derivation, not a silent walk.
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
+import sys
+from datetime import date, datetime, timedelta, timezone
+from pathlib import Path
+from zoneinfo import ZoneInfo
+
+from cme_fedwatch import _range_for, fetch_effr
+from cme_fedwatch.api import _fetch_fred_history
+from cme_fedwatch.calc import _month_key, calculate, current_target_range
+from cme_fedwatch.fomc import schedule_horizon, schedule_status
+from curl_cffi import requests as creq
+from shared_snapshot import atomic_write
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
+def _latest_weekday_before(day):
+    d = day - timedelta(days=1)
+    while d.weekday() >= 5:
+        d -= timedelta(days=1)
+    return d
+
+
+def fetch_yahoo_bars(year, month, start, end):
+    """Reconciled daily closes for one ZQ contract: {date (ET): close}.
+
+    Only bars stamped exactly midnight ET are accepted: those are the
+    reconciled daily bars (verified across the strip 2026-11-01). A bar
+    stamped at any other time is a live Globex / unreconciled quote and is
+    dropped. A contract with no trades in the window returns an empty dict;
+    that is a missing source, not an error here — the caller decides
+    whether the strip is complete.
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
+        dt = datetime.fromtimestamp(ts, tz=ET)
+        if (dt.hour, dt.minute, dt.second) != (0, 0, 0):
+            continue  # live / unreconciled bar, not a settlement
+        out[dt.date()] = float(close)
+    return out
+
+
+def newest_settle_day(lookback=14):
+    """Newest completed session with a reconciled bar for EVERY contract.
+
+    The trade date is the newest day any contract printed (< today ET),
+    and it must equal the latest weekday before today ET; every contract
+    must have a bar that day. Anything else fails loudly (partial strip,
+    expired contract, Yahoo behind) instead of walking back to an older
+    shared day. Returns (trade_date, {month label: settle}).
+    """
+    today_et = datetime.now(ET).date()
+    expected = _latest_weekday_before(today_et)
+    start, end = today_et - timedelta(days=lookback), today_et + timedelta(days=1)
+    bars = {ym: fetch_yahoo_bars(*ym, start, end) for ym in CONTRACTS}
+    completed = [d for b in bars.values() for d in b if d < today_et]
+    if not completed:
+        raise RuntimeError("No completed trading day in Yahoo ZQ strip "
+                           f"over the last {lookback} days")
+    day = max(completed)
+    if day != expected:
+        raise RuntimeError(
+            f"Newest ZQ strip day is {day}, expected latest weekday "
+            f"{expected}: Yahoo has not published the settle yet, or a "
+            "contract is missing (may be a US market holiday — if so, "
+            "ignore until tomorrow)")
+    missing = [ym for ym in CONTRACTS if day not in bars[ym]]
+    if missing:
+        raise RuntimeError(
+            f"Partial ZQ strip for {day}: no reconciled bar for "
+            + ", ".join(_yahoo_symbol(*ym) for ym in missing)
+            + " (zero volume, delayed Yahoo bar, or contract expired)")
+    return day, {_month_key(*ym): bars[ym][day] for ym in CONTRACTS}
+
+
+def _range_label(lower, upper):
+    return f"{lower:.2f}%-{upper:.2f}%"
+
+
+def compute(trade_date, settlements):
+    """Dec 9 (+ Jan 27 anchor) probabilities from settlement rows.
+
+    EFFR and target range are as of trade_date: EFFR from FRED history, the
+    range from the package's _range_for (FRED history); if the range series
+    is down and the range is estimated, it is estimated from the as-of
+    EFFR, never from live EFFR.
+    """
+    effr_hist = _fetch_fred_history("EFFR", trade_date - timedelta(days=30),
+                                    trade_date)
+    past = [d for d in effr_hist if d <= trade_date]
+    effr = effr_hist[max(past)] if past else fetch_effr()
+    (lower, upper), target_source = _range_for(trade_date)
+    if target_source == "estimated":
+        lower, upper = current_target_range(effr)
+    current_range = (lower, upper)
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
+        "current_target": _range_label(*current_range),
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
+    atomic_write(STATUS_PATH, json.dumps(status, indent=1) + "\n")
+    return True
+
+
+def main(argv):
+    if "--self-check" in argv:
+        return 0 if self_check() else 1
+    trade_date, settlements = newest_settle_day()
+    computed = compute(trade_date, settlements)
+    # Status first: if it raises, the log is NOT yet appended, so a retry
+    # still refreshes it instead of hitting already_recorded.
+    refreshed = update_status(computed)
+    if _last_logged_trade_date() == trade_date.isoformat():
+        print(json.dumps({"trade_date": trade_date.isoformat(),
+                          "status": "already_recorded",
+                          "status_refreshed": refreshed,
+                          "action": "no append"}))
+        return 0
+    row = build_row(trade_date, settlements, computed)
+    RESULTS.mkdir(exist_ok=True)
+    with open(FALLBACK_LOG, "a") as f:
+        f.write(json.dumps(row) + "\n")
+    print(json.dumps({**row, "status_refreshed": refreshed}))
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main(sys.argv[1:]))

```


## Review

### 1. BLOCKERs

None.

### 2. MINORs

* **Silent fallback to live EFFR contradicts "as-of `trade_date`" invariant** (`scanner/fedwatch_fallback.py:234-240`):
  ```python
  effr_hist = _fetch_fred_history("EFFR", trade_date - timedelta(days=30),
                                  trade_date)
  past = [d for d in effr_hist if d <= trade_date]
  effr = effr_hist[max(past)] if past else fetch_effr()
  (lower, upper), target_source = _range_for(trade_date)
  if target_source == "estimated":
      lower, upper = current_target_range(effr)
  ```
  The docstring states EFFR and any estimated target range are taken *never from live EFFR*. If `_fetch_fred_history` returns an empty dict (e.g. if it swallows a FRED error the way `_range_for` does when returning `"estimated"`), `past` is empty and `fetch_effr()` pulls live EFFR. On `--self-check` (or any run after a rate change), this will silently use today's EFFR/target range for a past `trade_date`. Raise `RuntimeError` when `not past` instead of falling back to `fetch_effr()`.

* **`RESULTS.mkdir(exist_ok=True)` runs after `update_status()`** (`scanner/fedwatch_fallback.py:358-366`):
  ```python
  refreshed = update_status(computed)
  ...
  RESULTS.mkdir(exist_ok=True)
  ```
  `update_status` writes `RESULTS / "fedwatch_status.json"` before `RESULTS.mkdir(exist_ok=True)` is called. Unless `shared_snapshot.atomic_write` creates parent directories internally, a first run on a clean checkout without `results/` will raise `FileNotFoundError`. Move `RESULTS.mkdir(exist_ok=True)` before `update_status(computed)`.

### 2b. PONYTAIL pass

* **`_get_json(url, tries=3)` and `newest_settle_day(lookback=14)`** (`scanner/fedwatch_fallback.py:128, 188`):
  Single-call-site helpers with default parameters that are never overridden. `_get_json` is only called once inside `fetch_yahoo_bars`; inlining the 7-line retry loop into `fetch_yahoo_bars` and dropping the unused parameter defaults removes a single-use wrapper.
* **`_last_logged_trade_date()`** (`scanner/fedwatch_fallback.py:312-318`):
  ```python
  for line in reversed(FALLBACK_LOG.read_text().strip().split("\n")):
      if line.strip():
          return json.loads(line).get("trade_date")
  ```
  Can use stdlib `.splitlines()` and collapse to:
  ```python
  lines = FALLBACK_LOG.read_text().splitlines() if FALLBACK_LOG.exists() else []
  return json.loads(lines[-1]).get("trade_date") if lines else None
  ```

### 3. Cannot judge from the diff alone

* **Private `cme_fedwatch` internals** (`_range_for`, `_fetch_fred_history`, `_month_key`): cannot verify from the diff whether `_fetch_fred_history` and `_range_for` use `curl_cffi` under the hood (per the docstring's note that stdlib/urllib3 TLS clients stall against FRED on this VM) or how they behave on network failure.
* **`shared_snapshot.atomic_write` signature and behavior**: cannot verify whether it accepts a `Path` object and `str` payload in that order, or whether it creates parent directories.
* **Downstream consumers of `fedwatch_status.json`**: the docstring notes `last_good_meetings` is replaced wholesale with only the Dec 9 and Jan 27 meetings; cannot verify from this diff alone that no other consumer reads meetings beyond Jan 2027 from `fedwatch_status.json`.

VERDICT: MINOR

# Code review — revamp-4e-fedwatch-fallback-mar-strip (2026-11-21)

- model: gemini-4-carbon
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
index 5590bbb..4f87bf5 100644
--- a/scanner/fedwatch_fallback.py
+++ b/scanner/fedwatch_fallback.py
@@ -71,9 +71,26 @@ Session rules (Argon BLOCKER fixes, 2026-11-01)
 
 Limits
 ------
+* Yahoo retired the 1-digit-year ZQ symbols (ZQZ6.CBT) ~2026-11-19 — the
+  old form now 404s ("symbol may be delisted"), which is why the fallback
+  logged 6 consecutive failures Nov 19-20. Symbols are now 2-digit-year
+  (ZQZ26.CBT); the pinned self-check reproduces 20.1/79.9 exactly on the
+  new form (verified 2026-11-20).
 * The strip is valid while the Nov 2026 contract is listed (last trades
-  Nov 30). If a contract disappears the script fails loudly; a December
-  re-strip needs re-derivation, not a silent walk.
+  Nov 30). After expiry its FINAL settlement (Nov 30) is carried as a
+  frozen anchor — November had no FOMC meeting, so the month's average
+  rate IS the flat November rate that pins Dec's start rate. The frozen
+  anchor is labeled in every row (anchor_frozen + anchor_date) and is
+  valid through Dec 9 14:00 ET (intraday) / Dec 8 EOD (daily);
+  after the Dec 9 decision it sunsets — Dec 10/11 need the
+  post-Dec-9 strip (drop Dec, re-anchor Jan on DEC 26), not a pin.
+* The Mar strip (S-047 extension, 2026-11-20): Mar 2027 meeting
+  (2027-03-17) + Mar/Apr contracts (ZQH27/ZQJ27). Mar hike % is defined
+  as P(Mar terminal rate >= Jan modal bucket + 25bp) — the same
+  modal-conditioned definition the family already uses for Jan
+  (H-096: Jan hike = P(Jan terminal >= Dec modal + 25bp)). The full Mar
+  distribution is recorded alongside, so the number can be recomputed
+  under a different definition.
 * FRED stalls Python's stdlib/urllib3 TLS clients on this VM (read timeouts,
   2026-11-01) while curl_cffi returns 200 in <1s — so ALL HTTP here goes
   through curl_cffi, the same client the package uses. Do NOT "simplify"
@@ -92,8 +109,10 @@ Exit 0 when a fresh row is written or the settle is already recorded;
 exit 1 when no fresh settle can be produced (nothing written, no
 probability fabricated).
 """
+import calendar
 import json
 import sys
+from functools import lru_cache
 from datetime import date, datetime, timedelta, timezone
 from pathlib import Path
 from zoneinfo import ZoneInfo
@@ -112,22 +131,94 @@ STATUS_PATH = RESULTS / "fedwatch_status.json"
 
 ET = ZoneInfo("America/New_York")
 MEETING = date(2026, 12, 9)
+# The Dec 9 FOMC decision is announced 14:00 ET. The strip sunsets
+# there: after the decision the Dec 9 step is realized, not random,
+# and keeping MEETING in the solve with a pinned range fabricates
+# phantom probability on an impossible Dec bucket that convolves
+# into jan/mar/apr LEVELS and leaks ~1bp into the Jan incremental
+# on Dec 10/11 prints (v-fallback BLOCKER, round 6). Dec 10/11 need
+# the post-Dec-9 strip (meetings Jan/Mar/Apr, DEC 26 anchor) — a
+# separate re-derivation, not a pin.
+DECISION_ET = datetime(2026, 12, 9, 14, 0, tzinfo=ET)
 MEETING2 = date(2027, 1, 27)  # needed: its month anchors Dec's end rate
-# Contracts the Dec+Jan calc needs: Nov 26 (anchor) .. Feb 27 (anchor).
-CONTRACTS = [(2026, 11), (2026, 12), (2027, 1), (2027, 2)]
+MEETING3 = date(2027, 3, 17)  # Mar strip (S-047 extension, 2026-11-20)
+MEETING4 = date(2027, 4, 28)  # Apr 28, 2027 FOMC meeting (cme_fedwatch
+# fomc calendar) — REQUIRED to solve Mar 17 correctly: APR 27 is a
+# meeting month, not an anchor, so MAR 27 alone cannot pin Mar's end
+# rate; the Apr 28 solve (from APR 27 + MAY 27) pins it. Omitting it
+# silently miscomputed mar27/mar27_hike (v-fallback BLOCKER, 2026-11-21:
+# the 3-meeting Mar was {9.8/41.8/45.6/2.8} on Nov 19 vs the correct
+# 4-meeting {10.5/42.6/44.2/2.7}).
+# The meeting set is a module constant, not a parameter: CONTRACTS,
+# ANCHOR_CONTRACT, INERT, the range pin, and the dec/jan/mar output keys
+# are all hardcoded to this strip, and INERT is only true for exactly
+# this tuple (a caller passing meetings=(MEETING,) would make DEC 26
+# price-determining while INERT still suppressed it — v-fallback B3.2).
+# A post-Dec-9 re-derivation is a new strip (new constants), not a
+# meetings override.
+MEETINGS = (MEETING, MEETING2, MEETING3, MEETING4)
+# Contracts the Dec+Jan+Mar+Apr calc needs: Nov 26 (anchor) .. May 27
+# (anchor). MAY 27 is the anchor for the Apr 28 meeting (April is a
+# meeting month, so APR 27 cannot anchor it).
+# Nov 26 is the Dec meeting's start-rate anchor; it stops trading Nov 30,
+# after which its final settlement is carried frozen (see newest_settle_day).
+# Only the live contracts must print every session.
+ANCHOR_CONTRACT = (2026, 11)
+CONTRACTS = [(2026, 11), (2026, 12), (2027, 1), (2027, 2), (2027, 3),
+             (2027, 4), (2027, 5)]
+LIVE_CONTRACTS = [ym for ym in CONTRACTS if ym != ANCHOR_CONTRACT]
 _MONTH_CODES = {1: "F", 2: "G", 3: "H", 4: "J", 5: "K", 6: "M",
                 7: "N", 8: "Q", 9: "U", 10: "V", 11: "X", 12: "Z"}
 # Pinned validation: Yahoo closes for this trade date must reproduce the last
 # good CME FedWatch row (fedwatch_daily.jsonl, trade_date 2026-10-29).
 SELF_CHECK_DATE = date(2026, 10, 29)
 SELF_CHECK_DEC = {"3.75%-4.00%": 20.1, "4.00%-4.25%": 79.9}
+# Oct 29 2026 settlements, pinned 2026-11-21 while the symbols were
+# live (verified to reproduce CME 20.1/79.9): Yahoo 404s a delisted ZQ
+# symbol, so each contract is live-fetched first and falls back to its
+# pinned close when Yahoo no longer serves it (ZQX26 after Nov 30,
+# ZQZ26 after Dec 31, and so on — the self-check must never break on
+# a delisting).
+SELF_CHECK_SETTLEMENTS = {
+    "NOV 26": 96.12000274658203,
+    "DEC 26": 95.9800033569336,
+    "JAN 27": 95.91000366210938,
+    "FEB 27": 95.83999633789062,
+    "MAR 27": 95.7750015258789,
+    "APR 27": 95.68499755859375,
+    "MAY 27": 95.61499786376953,
+}
+SELF_CHECK_MAR = {"3.75%-4.00%": 5.5, "4.00%-4.25%": 32.5,
+                  "4.25%-4.50%": 46.7, "4.50%-4.75%": 15.4}
 # How far back the Yahoo window reaches when looking for the newest strip day.
 LOOKBACK_DAYS = 14
+# Contracts whose price enters no distribution in this configuration
+# (verified by perturbation with the 4-meeting set, 2026-11-21: +-50bp
+# on DEC 26 / MAR 27 moves nothing; NOV 26, JAN 27, FEB 27 move all four
+# meetings, APR 27 + MAY 27 move Mar and Apr): a stale bar from one must
+# never kill the strip. They are still passed to calculate() because
+# the bootstrap needs their rows present (their prices are unused).
+# NOTE the correction: APR 27 was inert under the 3-meeting set only
+# because Apr 28 was omitted — with Apr 28 included, APR 27 is
+# price-determining (for Mar and Apr) and MAR 27 is inert.
+INERT = frozenset({(2026, 12), (2027, 3)})
+# Placeholder price for INERT contracts in intraday reads (P1): their
+# prices enter no distribution (verified by perturbation at base/+100bp/
+# -100bp regimes, and by passing 50.0 through calculate() with identical
+# distributions), so intraday_probs skips their Yahoo fetches entirely
+# (2 fewer HTTP calls per read) and passes this constant. It never
+# leaves this function (compute()'s output carries distributions, not
+# settlements), and the daily job still fetches + carries their real
+# prices in the JSONL row.
+INERT_PLACEHOLDER = 95.0
+
 
 _YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
 
 
 def _yahoo_symbol(year, month):
+    # 2-digit year: Yahoo retired the 1-digit form (ZQZ6.CBT) ~2026-11-19;
+    # it now 404s ("symbol may be delisted"). Verified 2026-11-20.
     return f"ZQ{_MONTH_CODES[month]}{year % 100:02d}.CBT"
 
 
@@ -138,22 +229,12 @@ def _latest_weekday_before(day):
     return d
 
 
-def fetch_yahoo_bars(year, month, start, end):
-    """Reconciled daily closes for one ZQ contract: {date (ET): close}.
-
-    Only bars stamped exactly midnight ET are accepted: those are the
-    reconciled daily bars (verified across the strip 2026-11-01). A bar
-    stamped at any other time is a live Globex / unreconciled quote and is
-    dropped. A contract with no trades in the window returns an empty dict;
-    that is a missing source, not an error here — the caller decides
-    whether the strip is complete.
-    """
-    p1 = int(datetime(start.year, start.month, start.day,
-                      tzinfo=timezone.utc).timestamp())
-    p2 = int(datetime(end.year, end.month, end.day,
-                      tzinfo=timezone.utc).timestamp())
-    url = (_YAHOO.format(sym=_yahoo_symbol(year, month))
-           + f"?period1={p1}&period2={p2}&interval=1d")
+def _yahoo_chart(symbol, p1, p2, interval):
+    """One Yahoo /v8/finance/chart call with 3 retries: returns the
+    [(unix_ts, close)] pairs (None closes dropped). Raises RuntimeError
+    after 3 failed tries or when Yahoo returns no result."""
+    url = (_YAHOO.format(sym=symbol)
+           + f"?period1={p1}&period2={p2}&interval={interval}")
     last = None
     for _ in range(3):
         try:
@@ -167,106 +248,591 @@ def fetch_yahoo_bars(year, month, start, end):
         raise RuntimeError(f"GET {url} failed after 3 tries: {last}")
     result = (data.get("chart") or {}).get("result")
     if not result:
-        raise RuntimeError(f"Yahoo returned no result for "
-                           f"{_yahoo_symbol(year, month)}: "
+        raise RuntimeError(f"Yahoo returned no result for {symbol}: "
                            f"{(data.get('chart') or {}).get('error')}")
     bar = result[0]
     timestamps = bar.get("timestamp") or []
     quote = (bar.get("indicators") or {}).get("quote") or [{}]
     closes = quote[0].get("close") or []
+    return [(ts, float(c)) for ts, c in zip(timestamps, closes)
+            if c is not None]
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
     out = {}
-    for ts, close in zip(timestamps, closes):
-        if close is None:
-            continue
+    for ts, close in _yahoo_chart(_yahoo_symbol(year, month), p1, p2, "1d"):
         dt = datetime.fromtimestamp(ts, tz=ET)
         if (dt.hour, dt.minute, dt.second) != (0, 0, 0):
             continue  # live / unreconciled bar, not a settlement
-        out[dt.date()] = float(close)
+        out[dt.date()] = close
     return out
 
 
 def newest_settle_day():
-    """Newest completed session with a reconciled bar for EVERY contract.
+    """Newest completed session with a reconciled bar for EVERY live contract.
+
+    The trade date is the newest day any LIVE contract printed (< today ET),
+    and it must equal the latest weekday before today ET; every live
+    contract must have a bar that day. Anything else fails loudly (partial
+    strip, expired contract, Yahoo behind) instead of walking back to an
+    older shared day. Returns (trade_date, {month label: settle},
+    anchor_info, carried) — a 4-tuple (carried lists inert contracts
+    whose price was carried stale or omitted, see below).
 
-    The trade date is the newest day any contract printed (< today ET),
-    and it must equal the latest weekday before today ET; every contract
-    must have a bar that day. Anything else fails loudly (partial strip,
-    expired contract, Yahoo behind) instead of walking back to an older
-    shared day. Returns (trade_date, {month label: settle}).
+    The expired Nov anchor contract is the one exception: from Nov 30
+    inclusive its price is the FRED-derived final settlement
+    (_anchor_price, CME Rule 45203.A) — Yahoo is NOT fetched for it at
+    all (its Nov 30 1d close is a Globex last trade, not the CME cash
+    settlement, and Yahoo 404s the delisted symbol after Nov 30). That
+    is not a walk-back — November's rate was flat all month (no Nov
+    FOMC), so the final settle IS the rate that pins Dec's start rate,
+    and it never changes again. anchor_info records {"anchor_frozen":
+    bool, "anchor_date": "YYYY-MM-DD"|None, "anchor_derived": bool}.
+    The strip sunsets at the Dec 9 decision: day >= MEETING raises.
     """
     today_et = datetime.now(ET).date()
     expected = _latest_weekday_before(today_et)
     start = today_et - timedelta(days=LOOKBACK_DAYS)
     end = today_et + timedelta(days=1)
-    bars = {ym: fetch_yahoo_bars(*ym, start, end) for ym in CONTRACTS}
-    completed = [d for b in bars.values() for d in b if d < today_et]
+    bars = {}
+    for ym in LIVE_CONTRACTS:
+        try:
+            bars[ym] = fetch_yahoo_bars(*ym, start, end)
+        except Exception:
+            # An inert contract's Yahoo failure must not kill the strip
+            # (M1): its price is unused by calculate(), and the loop
+            # below carries it stale (or omits it). A non-inert failure
+            # stays loud.
+            if ym not in INERT:
+                raise
+            bars[ym] = {}
+    # The settlement day comes from the LIVE contracts only (the anchor
+    # is excluded from LIVE_CONTRACTS), so it is known before the anchor
+    # is fetched — and the anchor's live/expired gate keys on `day`,
+    # not `today_et` (v-fallback B1b): the Nov 30 row is written on
+    # Dec 1, when today_et is already Dec 1.
+    completed = [d for ym in LIVE_CONTRACTS for d in bars[ym]
+                 if d < today_et]
     if not completed:
         raise RuntimeError("No completed trading day in Yahoo ZQ strip "
                            f"over the last {LOOKBACK_DAYS} days")
     day = max(completed)
+    if day >= MEETING:
+        # Sunset (v-fallback BLOCKER, round 6): the Dec 9 EOD settle is
+        # post-decision — writing it through the 4-meeting solve would
+        # fabricate phantom Dec probability. No Dec 9+ daily row.
+        raise RuntimeError(
+            f"ZQ strip sunset: newest strip day is {day}, on or after "
+            "the Dec 9, 2026 FOMC decision — Dec 10/11 need the "
+            "post-Dec-9 strip (drop Dec, re-anchor Jan on DEC 26)")
     if day != expected:
         raise RuntimeError(
             f"Newest ZQ strip day is {day}, expected latest weekday "
             f"{expected}: Yahoo has not published the settle yet, or a "
             "contract is missing (may be a US market holiday — if so, "
             "ignore until tomorrow)")
-    missing = [ym for ym in CONTRACTS if day not in bars[ym]]
+    # The anchor is fetched from Yahoo ONLY while it is live (the
+    # settlement day is before Nov 30). From Nov 30 on, its price is
+    # the FRED-derived final settlement (_anchor_price) — never Yahoo's
+    # Nov 30 bar, whose 1d close is a Globex last trade / preliminary
+    # close, not the CME cash settlement. Skipping the fetch also means
+    # no 404 once Yahoo delists the symbol (P3). A live-anchor fetch
+    # failure is LOUD — a silent freeze would lock a stale price into
+    # the log and block retry via already_recorded.
+    nov30 = date(2026, 11, 30)
+    if day < nov30:
+        # day is at most 3 days before today_et, inside the 14-day
+        # window (start, end); the `day in bars` check below subsumes
+        # the empty-bars check, and a fetch failure is loud by default.
+        bars[ANCHOR_CONTRACT] = fetch_yahoo_bars(*ANCHOR_CONTRACT,
+                                                 start, end)
+    else:
+        bars[ANCHOR_CONTRACT] = {}
+    # Inert contracts' prices enter no distribution, so a zero-volume
+    # day on one must not kill the strip (M2) — they are excluded
+    # from the completeness check and carried stale below.
+    missing = [ym for ym in LIVE_CONTRACTS
+               if ym not in INERT and day not in bars[ym]]
     if missing:
         raise RuntimeError(
             f"Partial ZQ strip for {day}: no reconciled bar for "
             + ", ".join(_yahoo_symbol(*ym) for ym in missing)
             + " (zero volume, delayed Yahoo bar, or contract expired)")
-    return day, {_month_key(*ym): bars[ym][day] for ym in CONTRACTS}
+    settlements = {}
+    carried = []
+    for ym in LIVE_CONTRACTS:
+        if day in bars[ym]:
+            settlements[_month_key(*ym)] = bars[ym][day]
+        else:  # inert only — the missing check above raised for the rest
+            # The price is carried (stale bar), not `day`'s settlement
+            # — flag it so the row does not present a prior-day price
+            # as fresh under trade_date=day. With no bar at all the
+            # contract is OMITTED from settlements (flagged in carried)
+            # rather than invented: compute() fills the placeholder
+            # for the calculate() call only, and no fake 95.0 is ever
+            # written to the log (M5 / PONYTAIL 1).
+            carried.append(_month_key(*ym))
+            past = [d for d in bars[ym] if d <= day]
+            if past:
+                settlements[_month_key(*ym)] = bars[ym][max(past)]
+    anchor_info = {"anchor_frozen": False, "anchor_date": None}
+    if day < nov30:
+        # LIVE anchor: require a bar ON `day`. The old code walked back
+        # to the newest older bar and froze it (anchor_frozen True on a
+        # live contract) — silently poisoning the log (v-fallback B1a).
+        if day not in bars[ANCHOR_CONTRACT]:
+            raise RuntimeError(
+                f"Live NOV 26 anchor has no bar for {day} (delayed or "
+                "zero-volume day) — refusing to freeze an older bar")
+        settlements[_month_key(*ANCHOR_CONTRACT)] = bars[ANCHOR_CONTRACT][day]
+    else:
+        # Nov 30 final settlement: ONE canonical rule — the FRED
+        # derivation (_anchor_price, CME Rule 45203.A). Yahoo's Nov 30
+        # bar is deliberately NOT consulted: its 1d close is a Globex
+        # last trade / preliminary close, not the CME cash settlement
+        # (v-fallback B2). The derivation is authoritative and
+        # identical on Dec 1 and Dec 5.
+        settlements[_month_key(*ANCHOR_CONTRACT)] = _anchor_price()
+        anchor_info = {"anchor_frozen": True, "anchor_date": nov30.isoformat(),
+                       "anchor_derived": True}
+    return day, settlements, anchor_info, sorted(carried)
+
+
+def fetch_yahoo_intraday(year, month, start, end, at_et=None):
+    """Intraday 5m bars for one ZQ contract: {datetime (ET, tz-aware): close}.
+
+    Last-trade prices, NOT settlements — an intraday snapshot of the
+    market's current expectation of the month's average rate, valid only
+    as a same-moment benchmark (print_time_read.py). Yahoo serves 5m bars
+    ~60 days back; the bar timestamp is the bar START, so a read "at" a
+    time uses the last bar at or before it. Empty dict if the contract did
+    not trade in the window (the caller decides whether that is fatal).
+    The interval is hardcoded 5m: the ts%300 filter below is only
+    correct for 5m bars (it would drop 80% of 1m bars).
+    """
+    if start.tzinfo is None or end.tzinfo is None:
+        raise ValueError("fetch_yahoo_intraday needs tz-aware datetimes")
+    # Yahoo serves 5m bars ~60 days back: for a --refresh of an old
+    # window, start = at_et - 7d can fall past retention even when
+    # at_et itself is still retrievable (day 53-60). Clamp the lookback
+    # to the retention window (59d of margin); the bars around at_et
+    # are what the caller needs.
+    start = max(start, datetime.now(ET) - timedelta(days=59))
+    if start >= end:
+        # The clamp emptied the window (at_et >62 days old): no bar can
+        # exist in it. Return {} instead of retrying a guaranteed
+        # HTTP 400 three times (M3); the caller decides the consequence.
+        return {}
+    if at_et is not None and start > at_et:
+        # 59-62 days old: the clamp moved start past at_et, so the
+        # window [start, end] is strictly AFTER at_et — no bar in it
+        # can be at or before at_et. Return {} instead of fetching
+        # across 5 contracts and raising "no trade in the window".
+        # (at_et is passed by intraday_probs, the only caller.)
+        return {}
+    p1 = int(start.timestamp())
+    p2 = int(end.timestamp())
+    if p1 >= p2:
+        # Sub-second truncation gap (M4): 0 < end-start < 1s passes
+        # the start >= end check above but truncates to equal ints —
+        # Yahoo would 400 and retry 3x. Return {} instead.
+        return {}
+    out = {}
+    for ts, close in _yahoo_chart(_yahoo_symbol(year, month), p1, p2, "5m"):
+        # Drop non-5m-aligned timestamps: when period2 is in the
+        # future (the +3d fetch end) during an open session, Yahoo
+        # appends a final element at meta.regularMarketTime (ts % 300
+        # != 0, close = regularMarketPrice) — a live quote, not a 5m
+        # bar. Letting it through would advance feed_head_ts past the
+        # floor bar's start before that bar closes (spoofing the
+        # caller's bar-completion checks) and let _last_bar_at select
+        # an ephemeral tick (v-fallback B4). All real 5m bars start on
+        # 5-min boundaries, which are epoch-divisible by 300 in both
+        # EST and EDT (whole-hour offsets). The 23:59 trailing point
+        # seen in the 2026-11-21 probe is this pseudo-bar, not a bar.
+        if ts % 300 != 0:
+            continue
+        out[datetime.fromtimestamp(ts, tz=ET)] = close  # already float
+        # (_yahoo_chart converts)
+    return out
+
+
+def _last_bar_at(bars, at_et):
+    """Last bar starting at or before at_et, or None. Bar timestamps
+    are bar STARTS ([t, t+5m)), and close is the last trade before
+    t+5m — so the returned close may include trades up to 5 min after
+    at_et. That is the design for t2m (no post-print bar has closed
+    yet; the in-progress bar's last trade is the best available
+    post-print price — the protocol documents the ~3-min look-ahead
+    there). Callers that need a CLOSED bar anchor at_et to a bar
+    boundary (the protocol's _bench_at does). NO staleness cap here:
+    a stale bar is market data (a quiet contract), not a fetch
+    failure — staleness is the caller's job (print_time_read
+    _freshness / _stale_legs / the skew bound), never this helper's."""
+    t = max((t for t in bars if t <= at_et), default=None)
+    return (t, bars[t]) if t is not None else None
+
+
+def _contract_settled(year, month, at_et):
+    """True when a ZQ contract's price is frozen/decided, so its last bar
+    stands no matter how old it is: the contract's month has ended, or
+    its FOMC meeting has already happened. A settled contract's terminal
+    rate cannot move — a stale bar is the decided rate, not a dead feed.
+    Live contracts return False. (The intraday fetch no longer caps
+    live contracts' staleness at all — staleness is the caller's job;
+    see intraday_probs.)"""
+    at_et = at_et.astimezone(ET)
+    day = at_et.date()
+    last_day = date(year, month, calendar.monthrange(year, month)[1])
+    if day > last_day:
+        return True
+    meeting = next((m for m in MEETINGS
+                    if (m.year, m.month) == (year, month)), None)
+    return meeting is not None and day > meeting
+
+
+@lru_cache(maxsize=1)
+def _anchor_price():
+    """The NOV 26 final (Nov 30) settlement — ONE canonical rule: the
+    FRED derivation (CME Rule 45203.A: 100 minus the arithmetic average
+    of the daily EFFR over the contract month — calendar days, a
+    non-business day carrying the preceding business day's rate — the
+    monthly average rounded to 0.001). Used by the daily job and every
+    intraday read alike, so the Nov 30 price can never mutate across
+    refreshes. Cached: the value is immutable once Nov 30 EFFR is
+    published, and lru_cache does not cache raised exceptions, so
+    pre-publication failures still retry. Raises if FRED lacks Nov 30
+    EFFR (unpublished before ~09:00 ET Dec 1) — the price is genuinely
+    unknowable then, never estimated from an older close."""
+    # Start Oct 26 (not Oct 30) so the Nov 1 rate never depends on a
+    # single business day's fetch.
+    hist = _fetch_fred_history("EFFR", date(2026, 10, 26),
+                               date(2026, 11, 30))
+    nov30 = date(2026, 11, 30)
+    if nov30 not in hist:
+        raise RuntimeError("Nov 30 EFFR not yet published by FRED: "
+                           "cannot derive the Nov final settlement")
+    total = 0.0
+    for i in range(30):
+        d = date(2026, 11, 1) + timedelta(days=i)
+        past = [x for x in hist if x <= d]
+        if not past:
+            raise RuntimeError(f"No EFFR on or before {d}: cannot derive "
+                               "the Nov final settlement")
+        total += hist[max(past)]
+    return round(100.0 - total / 30.0, 3)
+
+
+def intraday_probs(at_et, range_date=None):
+    """Implied meeting probabilities from the ZQ strip at one moment.
+
+    Pseudo-settlements are the last 5m-bar close per contract at or before
+    at_et, at ANY age: a stale bar is market data (a quiet contract), not
+    a fetch failure, and the caller (print_time_read._freshness) judges
+    staleness — its quiet escape rescues a genuinely quiet contract.
+    Capping here bricked any window whose contract had not traded in
+    120 min before at_et, since at_et is frozen and no --refresh could
+    ever create the missing bar. Only a live contract with NO bar at or
+    before at_et raises. INERT contracts (DEC 26, MAR 27 — prices unused
+    by calculate(), verified to a 50.0 placeholder) are not fetched at
+    all: they get a constant placeholder, bar_ts None, feed_head_ts None
+    (the caller must not demand a bar from an inert leg). A SETTLED
+    non-inert contract with no bar at or before at_et (month ended, or
+    its meeting already happened) has no fallback in this strip — it
+    raises (the settled fallback was deleted as unreachable through the
+    Dec 11 sunset; re-add it if the strip is extended past Dec 11).
+    The NOV 26 anchor uses the single canonical Nov 30 final settlement
+    (_anchor_price, FRED derivation) from Dec 1 onward — never an
+    intraday tick, never a pre-expiry close. On Nov 30 itself the live
+    Yahoo tick is used while the symbol serves it (the derivation is
+    unavailable until Nov 30 EFFR publishes Dec 1 ~09:00 ET); a
+    post-delisting --refresh of a Nov 30 read with no usable bar
+    RAISES (the final settlement cannot be derived on Nov 30 itself,
+    and falling back to it after delisting would mutate the read
+    across refreshes — round-5 MINOR 1). The anchor is then listed in
+    settled_legs and its feed_head_ts is set to its bar_ts, so the
+    caller treats it as a decided leg, not a dead feed. The bars are strictly Yahoo's historical 5m
+    bars (timestamp + close arrays) — no live/delayed quote or
+    regularMarketTime pseudo-bar is mixed in, so feed_head_ts is the
+    newest real bar Yahoo served. EFFR and the target range are as of
+    at_et's date, the same inputs compute() uses for a daily settle —
+    except `range_date`, which pins the RANGE to an earlier date: a
+    pre-decision window (Dec 9 13:59) must use the range in effect
+    before the decision, not whatever FRED attributes to Dec 9 when a
+    later --refresh re-fetches it. Returns the compute() dict plus
+    "kind", "at_et", per-contract "bar_ts" (ISO) so a reader can see
+    exactly which bars the snapshot rests on, "settled_legs" (contracts
+    whose price is frozen/decided at at_et — a caller must not demand a
+    fresh bar from them), "inert_legs" (contracts whose price enters no
+    distribution — DEC 26, MAR 27 — a caller must not demand a fresh bar
+    from them either, and must not let their staleness block a score),
+    and "feed_head_ts" (newest bar Yahoo served per
+    contract inside the fetched window, up to at_et + 3 days — the feed
+    head, which a caller uses to tell a quiet window from a delayed feed).
+    """
+    if at_et.tzinfo is None:
+        raise ValueError("intraday_probs needs a tz-aware datetime")
+    # Normalize to ET immediately: at_et.date() must be the ET calendar
+    # date — a UTC input >= 19:00 ET would otherwise pass tomorrow's
+    # date to compute() (1-day look-ahead on effr/range, _contract_
+    # settled flipping a day early, the sunset guard firing a day
+    # early), and out["at_et"] would carry +00:00 while bar_ts carries
+    # -05:00 (v-fallback B1). Both runtime callers already pass ET,
+    # so this is defense, not a behavior change.
+    at_et = at_et.astimezone(ET)
+    if at_et >= DECISION_ET:
+        # Sunset (v-fallback BLOCKER, round 6): the Dec 9 decision has
+        # happened — the Dec 9 step is realized, and the 4-meeting
+        # solve would fabricate phantom Dec probability. Dec 10/11
+        # need the post-Dec-9 strip.
+        raise RuntimeError(
+            f"ZQ strip sunset: at_et {at_et.isoformat()} is on or after "
+            "the Dec 9, 2026 14:00 ET FOMC decision — Dec 10/11 need "
+            "the post-Dec-9 strip (drop Dec, re-anchor Jan on DEC 26)")
+    # The fetch end exists ONLY so feed_head_ts can advance past the
+    # window's bar floor (the bar that closes the floor bar proves
+    # the floor bar is complete). It used to be at_et + 10 min, which
+    # permanently wedged any window whose contracts did not trade in
+    # the 10 min after it: a 16:00 ET t120m window's next trade can
+    # fall after the 17:00-18:00 ET CME daily halt, and a Friday
+    # window's next trade is Sunday 18:00 ET (verified 2026-11-21:
+    # JAN 27 5m bars Nov 20 run 00:00-16:55 ET, none on Sat Nov 21) —
+    # and every --refresh re-fetched the same [.., at_et+10min]
+    # window, so the head could never advance. +3 days covers the
+    # weekend plus a Monday holiday. Live reads are unaffected (Yahoo
+    # cannot serve future bars); settlements still use bars at or
+    # before at_et only, so the wider end changes no price — only
+    # feed_head_ts gains headroom.
+    end = at_et + timedelta(days=3)
+    # ONE loop per contract: fetch, select the last bar at or before
+    # at_et. There is NO frozen fallback here: the expired anchor skips
+    # the fetch entirely (settled branch below), and any other contract
+    # with no bar at or before at_et raises. With end = at_et + 3d,
+    # bars[ym] is non-empty whenever the contract trades at all AFTER
+    # at_et.
+    settlements, bar_ts, feed_head_ts = {}, {}, {}
+    for ym in CONTRACTS:
+        label = _month_key(*ym)
+        if ym in INERT:
+            # No fetch at all (P1): the price enters no distribution
+            # (INERT_PLACEHOLDER), and bar_ts/feed_head_ts are None —
+            # the caller must not demand a bar from an inert leg (its
+            # _freshness filters None heads, _stale_legs and the skew
+            # bound judge ACTIVE_MONTHS only). This also deletes the
+            # buggy inert fallback paths (v-fallback B1): an inert
+            # contract with no bars, or bars only after at_et, can no
+            # longer kill the strip or stamp a future bar_ts.
+            settlements[label] = INERT_PLACEHOLDER
+            bar_ts[label] = None
+            feed_head_ts[label] = None
+            continue
+        settled = _contract_settled(*ym, at_et)
+        # The anchor's price is the Nov 30 final settlement from Dec 1
+        # onward (the settled branch below). On Nov 30 itself the live
+        # tick is used while Yahoo serves it; a post-delisting --refresh
+        # with no usable bar RAISES (the final settlement cannot be
+        # derived on Nov 30 itself — Nov 30 EFFR publishes Dec 1 — and
+        # falling back to it after delisting would mutate the read
+        # across refreshes). No Nov 30 release exists in the table, so
+        # this only ever fires on a refresh.
+        if settled and ym == ANCHOR_CONTRACT:
+            # EXPIRED anchor: the price IS the Nov 30 final settlement —
+            # never an intraday tick. A Nov 29 Globex tick is not the
+            # final settle, and using it while the symbol still resolves
+            # then switching to the daily settle once Yahoo delists it
+            # would mutate historical benchmark reads across refreshes
+            # (v-fallback B3b). Skip the fetch entirely; _anchor_price
+            # is the single canonical Nov 30 rule (FRED derivation).
+            settlements[label] = _anchor_price()
+            bar_ts[label] = datetime(2026, 11, 30, 16,
+                                     tzinfo=ET).isoformat()
+            feed_head_ts[label] = bar_ts[label]
+            continue
+        start = at_et - timedelta(days=7)
+        fetched = fetch_yahoo_intraday(*ym, start, end, at_et=at_et)
+        got = _last_bar_at(fetched, at_et)
+        if got is not None:
+            # NO staleness cap here: a stale bar is market data (a quiet
+            # contract), not a fetch failure, and the caller
+            # (print_time_read._freshness) is the layer that judges it.
+            t, close = got
+            settlements[label] = close
+            bar_ts[label] = t.isoformat()
+        else:
+            # No bar at or before at_et for a live contract: a data
+            # problem, never a quiet market (a settled contract's
+            # frozen fallback was deleted as unreachable through the
+            # Dec 9 sunset — re-add it if the strip is ever extended
+            # past Dec 9).
+            raise RuntimeError(
+                f"No ZQ bar for {_yahoo_symbol(*ym)} at or before "
+                f"{at_et.isoformat()} (no trade in the fetched window)")
+        # got is not None, so fetched is non-empty; the INERT and
+        # settled branches continued above, so label is not yet set.
+        feed_head_ts[label] = max(fetched).isoformat()
+    settled_legs = sorted(_month_key(*ym) for ym in CONTRACTS
+                          if _contract_settled(*ym, at_et))
+    inert_legs = sorted(_month_key(*ym) for ym in CONTRACTS if ym in INERT)
+    out = compute(at_et.date(), settlements, range_date=range_date,
+                  pre_decision=at_et < DECISION_ET)
+    out["kind"] = "zq_intraday_5m"
+    out["at_et"] = at_et.isoformat()
+    out["bar_ts"] = bar_ts
+    out["feed_head_ts"] = feed_head_ts
+    out["settled_legs"] = settled_legs
+    out["inert_legs"] = inert_legs
+    return out
 
 
 def _range_label(lower, upper):
     return f"{lower:.2f}%-{upper:.2f}%"
 
 
-def compute(trade_date, settlements):
-    """Dec 9 (+ Jan 27 anchor) probabilities from settlement rows.
+def compute(trade_date, settlements, range_date=None, pre_decision=False):
+    """Dec 9 (+ Jan 27, Mar 17 anchors) probabilities from settlement rows.
 
     EFFR and target range are as of trade_date: EFFR from FRED history, the
     range from the package's _range_for (FRED history); if the range series
     is down and the range is estimated, it is estimated from the as-of
-    EFFR, never from live EFFR.
+    EFFR, never from live EFFR. `range_date` (default trade_date) pins the
+    RANGE to an earlier date without moving the recorded EFFR: a window
+    before a decision must use the range in effect before it, even when a
+    later re-fetch would see FRED attribute the new range to the decision
+    date itself.
+    The strip SUNSETS at the Dec 9 14:00 ET decision (v-fallback
+    BLOCKER, round 6): once Dec 9 is decided, calculate() still models
+    it as a live meeting, and any Jan/Nov EFFR basis (year-end funding,
+    within-band drift, an IORB technical adjustment) fabricates phantom
+    probability on an impossible Dec bucket that convolves into the
+    jan/mar/apr LEVELS and leaks ~1bp into the Jan incremental on
+    Dec 10/11 prints. Pinning the range to Dec 8 does NOT fix it (the
+    phantom comes from the IMPLIED step, not the range) — so there is
+    no pin anymore: trade_date Dec 10+ always raises, and trade_date
+    Dec 9 raises unless pre_decision (an intraday read before 14:00
+    ET — the fomc-dec pre window; the Dec 9 EOD daily row is
+    post-decision and must not be written). Dec 10/11 need the
+    post-Dec-9 strip (meetings Jan/Mar/Apr, DEC 26 anchor), a separate
+    re-derivation. pre_decision is meaningful only for trade_date ==
+    MEETING (intraday); for earlier dates it is ignored.
     """
-    effr_hist = _fetch_fred_history("EFFR", trade_date - timedelta(days=30),
-                                    trade_date)
+    if trade_date > MEETING:
+        raise RuntimeError(
+            f"ZQ strip sunset: trade_date {trade_date} is past the "
+            "Dec 9, 2026 FOMC decision — the Dec 9 step is realized, "
+            "not random. Dec 10/11 need the post-Dec-9 strip (drop Dec, "
+            "re-anchor Jan on DEC 26) instead of running this one")
+    if trade_date == MEETING and not pre_decision:
+        raise RuntimeError(
+            "ZQ strip sunset: trade_date is the Dec 9, 2026 decision "
+            "day and this is not a pre-decision read — the Dec 9 EOD "
+            "settle is post-decision. Pass pre_decision=True only for "
+            "an intraday read before 14:00 ET")
+    if range_date is not None and (type(range_date) is not date
+                                  or range_date > trade_date):
+        # M3: a future range_date would silently pull a future date's
+        # target range (look-ahead), and a datetime would raise
+        # TypeError inside _range_for (isinstance(datetime, date) is
+        # True, but d <= range_date then compares date to datetime).
+        raise ValueError(
+            f"range_date {range_date!r} must be a date on or before "
+            f"trade_date {trade_date}")
+    range_date = range_date or trade_date
+    if trade_date == MEETING and pre_decision:
+        # MINOR 1: a Dec 9 pre-decision read must use the range in
+        # effect BEFORE the decision, not whatever FRED attributes to
+        # Dec 9 when a later --refresh re-fetches it. Force Dec 8
+        # (an explicit earlier range_date is preserved by the min()).
+        range_date = min(range_date, MEETING - timedelta(days=1))
+    range_pinned = None
+    if range_date != trade_date:
+        # An explicitly pinned range before the meeting (M4): record it
+        # too, so a reader can see the range is pinned, not current.
+        range_pinned = range_date
+    # M2: fetch EFFR from the EARLIER of trade_date/range_date so
+    # an estimated range never uses a post-decision EFFR for a
+    # pre-decision range.
+    effr_start = min(trade_date, range_date) - timedelta(days=30)
+    effr_hist = _fetch_fred_history("EFFR", effr_start, trade_date)
     past = [d for d in effr_hist if d <= trade_date]
     if not past:
         # No EFFR on or before the trade date: fail, never silently use
         # live EFFR for a past date.
         raise RuntimeError(f"FRED EFFR history empty through {trade_date}")
     effr = effr_hist[max(past)]
-    (lower, upper), target_source = _range_for(trade_date)
+    (lower, upper), target_source = _range_for(range_date)
     if target_source == "estimated":
-        lower, upper = current_target_range(effr)
+        # The estimate uses the EFFR as of the RANGE date, not the trade
+        # date: a pre-decision window's estimated range must come from
+        # the pre-decision EFFR.
+        past_range = [d for d in effr_hist if d <= range_date]
+        if not past_range:
+            raise RuntimeError(
+                f"No EFFR on or before {range_date}: cannot estimate "
+                "a range for it")
+        effr_est = effr_hist[max(past_range)]
+        lower, upper = current_target_range(effr_est)
     current_range = (lower, upper)
+    # An inert contract missing from settlements (the daily path
+    # omits one with no bar and no prior row rather than inventing a
+    # price — PONYTAIL 1) is filled with the placeholder HERE, for the
+    # calculate() call only: calculate() ignores inert prices, but it
+    # needs the rows present. The caller's settlements dict (and the
+    # row build_row records) are NOT mutated — no fake 95.0 is ever
+    # written to the log.
+    full = {**{_month_key(*ym): INERT_PLACEHOLDER for ym in INERT},
+            **settlements}
     rows = [{"month": m, "settle": s, "volume": 0, "open_interest": 0}
-            for m, s in settlements.items()]
-    meetings = calculate(rows, [MEETING, MEETING2], current_range,
-                         schedule_horizon())
-    dec = next((m for m in meetings if m["date"] == MEETING.isoformat()), None)
-    if dec is None:
-        raise RuntimeError("calc could not bootstrap the Dec 9 meeting "
-                           f"from settlements {settlements}")
-    jan = next((m for m in meetings if m["date"] == MEETING2.isoformat()),
-               None)
+            for m, s in full.items()]
+    meetings_out = calculate(rows, list(MEETINGS), current_range,
+                             schedule_horizon())
+    # A missing meeting must fail loudly, not write nulls: a null
+    # jan27/mar27/mar27_hike would be locked into the log by
+    # already_recorded.
+    by_date = {m["date"]: m for m in meetings_out}
+    found = {}
+    for key, meeting, label in (("dec", MEETING, "Dec 9"),
+                                ("jan", MEETING2, "Jan 27"),
+                                ("mar", MEETING3, "Mar 17"),
+                                ("apr", MEETING4, "Apr 28")):
+        m = by_date.get(meeting.isoformat())
+        if m is None:
+            raise RuntimeError(
+                f"calc could not bootstrap the {label} meeting from "
+                f"settlements {settlements}")
+        found[key] = m
+    dec, jan, mar, apr = (found["dec"], found["jan"], found["mar"],
+                          found["apr"])
     return {
         "effr": effr,
         "current_target": _range_label(*current_range),
         "current_range": current_range,
+        "range_pinned": range_pinned.isoformat() if range_pinned else None,
         "target_source": target_source,
         "trade_date": trade_date.isoformat(),
         "schedule_status": schedule_status(),
-        "meetings": meetings,
+        "meetings": meetings_out,
         "dec": dec,
         "jan": jan,
+        "mar": mar,
+        "apr": apr,
     }
 
 
-def build_row(trade_date, settlements, computed):
+def build_row(trade_date, settlements, computed, anchor_info=None,
+              carried=()):
     """One fallback row. Buckets derive from the FRED range in effect."""
     probs = computed["dec"]["probabilities"]
     lo, hi = computed["current_range"]
@@ -276,6 +842,10 @@ def build_row(trade_date, settlements, computed):
     # a crash. Anything outside hold/hike is reported, never dropped.
     hold_p = probs.get(hold, 0.0)
     hike_p = probs.get(hike, 0.0)
+    jan_probs = computed["jan"]["probabilities"]
+    mar_probs = computed["mar"]["probabilities"]
+    apr_probs = computed["apr"]["probabilities"]
+    mar_hike, mar_hike_basis = _mar_hike(jan_probs, mar_probs)
     return {
         "ts": datetime.now(timezone.utc).isoformat(),
         "trade_date": trade_date.isoformat(),
@@ -284,7 +854,21 @@ def build_row(trade_date, settlements, computed):
         "fedwatch_hike": hike_p,
         "probabilities": probs,
         "other_buckets_pct": round(100.0 - hold_p - hike_p, 1),
-        "jan27": (computed["jan"] or {}).get("probabilities"),
+        "jan27": jan_probs,
+        "mar27": mar_probs,
+        "apr28": apr_probs,
+        "mar27_hike": mar_hike,
+        "mar27_hike_basis": mar_hike_basis,
+        "anchor_frozen": (anchor_info or {}).get("anchor_frozen", False),
+        "anchor_date": (anchor_info or {}).get("anchor_date"),
+        "anchor_derived": (anchor_info or {}).get("anchor_derived", False),
+        "range_pinned": computed.get("range_pinned"),
+        # An inert leg with no bar at all is listed here but OMITTED
+        # from "settlements" (compute() fills the placeholder for the
+        # calc only) — carried means "carried stale OR omitted", and a
+        # reader must not expect every carried label to be in settlements.
+        # (newest_settle_day already returns carried sorted.)
+        "carried_settlements": list(carried),
         "source": "yahoo-finance ZQ closes (settlement proxy)",
         "fallback": True,
         "stale": False,
@@ -298,20 +882,92 @@ def build_row(trade_date, settlements, computed):
     }
 
 
+def _bucket_lower(label):
+    """Lower bound of a '4.25%-4.50%' bucket label, or None if unparseable."""
+    try:
+        return float(label.split("%")[0])
+    except (ValueError, AttributeError, IndexError):
+        return None
+
+
+def _mar_hike(jan_probs, mar_probs):
+    """P(Mar terminal rate >= Jan modal bucket + 25bp), in percent.
+
+    The family's modal-conditioned definition of a "hike at the next
+    meeting": H-096 reads the Jan hike prob as P(Jan terminal >= Dec modal
+    + 25bp); Mar is the same construction one meeting out. It conditions
+    on Jan landing on its modal bucket, so it is an approximation of the
+    true P(hike at Mar) — the full Mar distribution is recorded alongside
+    (mar27) so the number can be recomputed under a different definition.
+    The threshold FLIPS by 25bp when the Jan modal flips, so mar27_hike
+    jumps ~40pp across a 50/50 Jan split: a Δmar27_hike is only
+    meaningful when mar27_hike_basis is EQUAL at both timestamps —
+    consumers (H-090/H-098) must gate on the basis before differencing.
+    Returns (hike_pct|None, basis_label|None).
+    """
+    if not jan_probs or not mar_probs:
+        return None, None
+    # Deterministic tie-break: lowest bucket on an exact tie (matches
+    # print_time_read._modal_lower — dict insertion order would flip
+    # discontinuously around a 50/50 Jan split). Unparseable labels
+    # lose ties; the None check below still catches a picked one.
+    def _key(k):
+        lo = _bucket_lower(k)
+        return (jan_probs[k], -(lo if lo is not None else float("inf")))
+    jan_modal = max(jan_probs, key=_key)
+    lo = _bucket_lower(jan_modal)
+    if lo is None:
+        return None, None
+    thresh = round(lo + 0.25, 2)
+    # `total` sums calculate()'s 0.1pp-rounded probabilities, so it
+    # can drift 0.1-0.2pp from 100% — inherent to the 0.1pp output, not
+    # recoverable here (the unrounded values are not exposed).
+    total = sum(p for label, p in mar_probs.items()
+                if (_bucket_lower(label) is not None
+                    and _bucket_lower(label) >= thresh - 1e-9))
+    return round(total, 1), f"Jan modal {jan_modal} +25bp (>= {thresh:.2f}%)"
+
+
 def self_check():
-    """Recompute the pinned 2026-10-29 row from Yahoo and compare to CME."""
+    """Recompute the pinned 2026-10-29 row from Yahoo and compare to CME.
+    Each contract is live-fetched first; a delisted symbol falls back to
+    its pinned Oct 29 close (SELF_CHECK_SETTLEMENTS) — but ONLY once its
+    month has ended. A live contract's fetch failure raises: falling back
+    for all six would let a total Yahoo outage (or another symbol-format
+    retirement) pass silently (M1).
+    """
     start = SELF_CHECK_DATE - timedelta(days=7)
     end = SELF_CHECK_DATE + timedelta(days=1)
-    bars = {ym: fetch_yahoo_bars(*ym, start, end) for ym in CONTRACTS}
-    settlements = {_month_key(*ym): bars[ym][SELF_CHECK_DATE]
-                   for ym in CONTRACTS}
+    today_et = datetime.now(ET).date()
+    settlements = {}
+    for ym in CONTRACTS:
+        label = _month_key(*ym)
+        try:
+            bars = fetch_yahoo_bars(*ym, start, end)
+            settlements[label] = bars[SELF_CHECK_DATE]
+        except Exception:
+            last_day = date(ym[0], ym[1], calendar.monthrange(*ym)[1])
+            if today_et <= last_day:
+                raise
+            settlements[label] = SELF_CHECK_SETTLEMENTS[label]
     out = compute(SELF_CHECK_DATE, settlements)
     got = out["dec"]["probabilities"]
     ok = all(abs(got.get(k, 0) - v) < 0.05 for k, v in SELF_CHECK_DEC.items())
+    # Mar regression pin (4-meeting solve, Apr 28 included): the Dec-only
+    # check did NOT catch the omitted Apr 28 meeting (v-fallback BLOCKER),
+    # so Mar is asserted too. The Mar values are a regression pin (not
+    # CME-verified like Dec) — they guard against the meeting set or the
+    # solver changing, and were verified against the 4-meeting
+    # perturbation structure (MAR 27 inert, APR/MAY 27 determining).
+    mar_got = out["mar"]["probabilities"]
+    mar_ok = all(abs(mar_got.get(k, 0) - v) < 0.05
+                 for k, v in SELF_CHECK_MAR.items())
     print(json.dumps({"self_check_date": SELF_CHECK_DATE.isoformat(),
                       "yahoo_implied": got, "cme_actual": SELF_CHECK_DEC,
-                      "match": ok}))
-    return ok
+                      "match": ok,
+                      "mar_implied": mar_got, "mar_expected": SELF_CHECK_MAR,
+                      "mar_match": mar_ok}))
+    return ok and mar_ok
 
 
 def _last_logged_trade_date():
@@ -354,7 +1010,7 @@ def main(argv):
     if "--self-check" in argv:
         return 0 if self_check() else 1
     RESULTS.mkdir(exist_ok=True)
-    trade_date, settlements = newest_settle_day()
+    trade_date, settlements, anchor_info, carried = newest_settle_day()
     computed = compute(trade_date, settlements)
     # Status first: if it raises, the log is NOT yet appended, so a retry
     # still refreshes it instead of hitting already_recorded.
@@ -365,7 +1021,8 @@ def main(argv):
                           "status_refreshed": refreshed,
                           "action": "no append"}))
         return 0
-    row = build_row(trade_date, settlements, computed)
+    row = build_row(trade_date, settlements, computed, anchor_info,
+                    carried=carried)
     with open(FALLBACK_LOG, "a") as f:
         f.write(json.dumps(row) + "\n")
     print(json.dumps({**row, "status_refreshed": refreshed}))
diff --git a/scanner/sources.md b/scanner/sources.md
index c72175a..a36b41e 100644
--- a/scanner/sources.md
+++ b/scanner/sources.md
@@ screen in methodology §1.
 - **Feeds:** H-073 (FedWatch move correlation) — the test cannot score new observations while the FedWatch scrape is broken (0 of 3 sign agreement, trending REJECT, and the Nov 8 read was NULL for exactly this reason); a direct ZQ read restores the benchmark. Also feeds H-067/H-053 (the Dec leg vs benchmark) and H-070/H-071 (the print/minutes response measured against the futures-implied move). Genuinely novel supply: a direct futures quote (the underlying contract), not another scrape of the same webpage — the lab has no CME data anywhere.
 - **Trial bar:** within 7 days, pull the ZQ-implied hike % on 3 days, show it matching the FedWatch fallback values within 0.5pp on the overlapping days, and show it consumed by ≥1 H-073 evaluation (a sign-agreement observation scored against the ZQ-implied move).
 - **Viability:** the profitable edge is benchmark repair: H-073's verdict (Nov 14) is currently unscoreable — the test's next observation (the Nov 18 minutes) needs a working benchmark, and a ZQ read is the only path if the FedWatch scrape stays broken. The edge survives because the ZQ quote and the Kalshi leg live on different systems and nobody wires the futures-implied probability into a Kalshi screen; the benchmark is the input, not the trade. (Honest: a delayed quote is a noisier benchmark than the FedWatch tool's own calculation — the trial adjudicates whether the ZQ-implied move tracks the FedWatch move closely enough to score H-073.)
-- **Result:** 2026-11-09 — TRIAL day-1 attempt: fedwatch_fallback.py ran cleanly (exit 0) but produced NO fresh row — the ZQ strip's latest completed session is Fri Nov 6 (weekend Nov 7–8; the Nov 9 session is incomplete) and that Nov 6 row (Dec hike 76.3%) is already recorded, so no results/s47_zq_fed.jsonl was created and none was invented. Trial day-1 yields no new data point; the first fresh pull lands Nov 10 (Nov 9 session completes overnight). 2026-11-10 — TRIAL day-2: the Nov 9 ZQ-strip row landed (Dec hike 84.0% / hold 16.0%, Jan-27 12.3/68.4/19.3; results/fedwatch_fallback.jsonl) — the ZQ strip IS the fallback source, so the trial bar's 'match the FedWatch fallback within 0.5pp' leg is trivially exact; the honest check is against the CME FedWatch tool's own published value, which is unavailable while the scrape is broken (3 consecutive failures, last Nov 9 16:02Z). CONSUMPTION (H-073 obs #4): the Nov 9 row supplies the FedWatch leg of the +7.7pp move — the first same-sign observation in the panel. Trial bar: 3 days of pulls (2 of 3) + ≥1 H-073 consumption (met); window to Nov 15. 2026-11-11 — TRIAL day-3: the Nov 10 ZQ-strip row landed (Dec hike 92.0% / hold 0.0%, Jan-27 35.0/60.1/5.0; results/fedwatch_fallback.jsonl) — the third pull in 3 days. CONSUMPTION: the row scores the H-070 print-response observation (ΔFedWatch +8.0pp vs ΔKalshi +6.5c/+6.0c) and the H-080 gate (hold 0.0% < 8% → REJECTED at the gate). Trial bar met (3 pulls + ≥1 H-073/H-070 consumption) — PROMOTED to ACTIVE.
+- **Result:** 2026-11-09 — TRIAL day-1 attempt: fedwatch_fallback.py ran cleanly (exit 0) but produced NO fresh row — the ZQ strip's latest completed session is Fri Nov 6 (weekend Nov 7–8; the Nov 9 session is incomplete) and that Nov 6 row (Dec hike 76.3%) is already recorded, so no results/s47_zq_fed.jsonl was created and none was invented. Trial day-1 yields no new data point; the first fresh pull lands Nov 10 (Nov 9 session completes overnight). 2026-11-10 — TRIAL day-2: the Nov 9 ZQ-strip row landed (Dec hike 84.0% / hold 16.0%, Jan-27 12.3/68.4/19.3; results/fedwatch_fallback.jsonl) — the ZQ strip IS the fallback source, so the trial bar's 'match the FedWatch fallback within 0.5pp' leg is trivially exact; the honest check is against the CME FedWatch tool's own published value, which is unavailable while the scrape is broken (3 consecutive failures, last Nov 9 16:02Z). CONSUMPTION (H-073 obs #4): the Nov 9 row supplies the FedWatch leg of the +7.7pp move — the first same-sign observation in the panel. Trial bar: 3 days of pulls (2 of 3) + ≥1 H-073 consumption (met); window to Nov 15. 2026-11-11 — TRIAL day-3: the Nov 10 ZQ-strip row landed (Dec hike 92.0% / hold 0.0%, Jan-27 35.0/60.1/5.0; results/fedwatch_fallback.jsonl) — the third pull in 3 days. CONSUMPTION: the row scores the H-070 print-response observation (ΔFedWatch +8.0pp vs ΔKalshi +6.5c/+6.0c) and the H-080 gate (hold 0.0% < 8% → REJECTED at the gate). Trial bar met (3 pulls + ≥1 H-073/H-070 consumption) — PROMOTED to ACTIVE. 2026-11-20 — MAR STRIP EXTENSION (revamp §4E item 16, S-047 extension): the fallback now fetches the Mar/Apr contracts (ZQH27/ZQJ27, new 2-digit-year Yahoo symbols) alongside Nov–Feb and computes the Mar 17 meeting — first live row trade_date Nov 19 (Dec hike 93.9%, Jan {29.2/66.6/4.2}, Mar {9.8/41.8/45.6/2.8}, mar27_hike 48.4% = P(Mar terminal ≥ Jan modal 4.25-4.50% + 25bp); settlements MAR 27: 95.605, APR 27: 95.515; results/fedwatch_fallback.jsonl). Two repairs rode along because the Mar strip could not verify live without them: (1) Yahoo retired the 1-digit-year ZQ symbols (ZQZ6.CBT) ~Nov 19 — the old form now 404s, which is why the fallback logged 6 consecutive failures Nov 19–20; symbols are now 2-digit-year (ZQZ26.CBT) and the pinned self-check still reproduces CME 20.1/79.9 exactly on the new form; (2) the Nov anchor contract expires Nov 30, so after expiry its final settlement is carried frozen (labeled anchor_frozen + anchor_date in every row) — November had no FOMC meeting, so the final settle IS the flat November rate that pins Dec's start rate; valid through the Dec 9 meeting, after which the strip needs re-derivation. The Dec/Jan computation is unchanged by the extension (verified: new code reproduces the Nov 9 and Nov 10 daily rows exactly). The Mar strip also feeds the print-time protocol (scanner/print_time_read.py, intraday 5m-bar benchmark) — H-098's Dec 1 confirmation (payrolls date + Mar strip live) is unblocked, as is H-090's (same strip). 2026-11-21 — CORRECTION (revamp review round 5 BLOCKER): the Mar strip as first built omitted the April 28, 2027 FOMC meeting, so APR 27 was wrongly treated as a meeting-free anchor and MAR 27 as price-determining; the package's own FOMC calendar lists Apr 28, 2027. With Apr 28 + MAY 27 (ZQK27.CBT) added, MAR 27 is inert and APR 27 + MAY 27 determine Mar/Apr (verified by perturbation: ±50bp moves nothing on DEC 26/MAR 27, moves Mar+Apr on APR/MAY 27). Corrected Nov 19 row: Mar {10.5/42.6/44.2/2.7}, mar27_hike 46.9% (was 48.4%), Apr {7.6/33.7/43.8/14.3/0.8}; Dec/Jan unchanged. The self-check now also asserts Mar (Oct 29 pin {5.5/32.5/46.7/15.4}) because the Dec-only check did not catch the omission. The print-time protocol's Mar required set is APR/MAY 27 (not MAR 27). 2026-11-21 — SUNSET (revamp review round 6 BLOCKER): the strip SUNSETS at the Dec 9 14:00 ET decision — the range pin did NOT make Dec 10/11 correct (any Jan/Nov EFFR basis fabricates phantom Dec probability that convolves into the jan/mar/apr LEVELS and leaks ~1bp into the Jan incremental), so the pin is deleted and compute()/intraday_probs()/newest_settle_day() all raise on/after Dec 9 14:00 ET (Dec 9 pre-decision intraday reads still work). Dec 10/11 (cpi-nov, ppi-nov) and fomc-dec t2m/t120m have NO benchmark until the post-Dec-9 strip (meetings Jan/Mar/Apr, DEC 26 anchor) is built — a separate re-derivation. Only the Nov 25 / Dec 4 releases and the fomc-dec pre window are scorable on this strip.
 
 ---
 

```


## Review

### 1. BLOCKERs

None.

### 2. MINORs

1. **Post-delisting `--refresh` fails for *all* November windows (including the scorable Nov 25 release), not only Nov 30** (`scanner/fedwatch_fallback.py:632-656`):
   ```python
   settled = _contract_settled(*ym, at_et)
   # ... On Nov 30 itself the live
   # tick is used while Yahoo serves it; a post-delisting --refresh
   # with no usable bar RAISES ... No Nov 30 release exists in the table, so
   # this only ever fires on a refresh.
   if settled and ym == ANCHOR_CONTRACT:
   ```
   `_contract_settled(2026, 11, at_et)` checks `at_et.date() > 2026-11-30`, not `today > 2026-11-30`. Once Yahoo 404s delisted `ZQX26.CBT` after Nov 30, `--refresh` on **any** `at_et <= 2026-11-30` — including the Nov 25 release listed in `sources.md` as scorable on this strip — falls through to `fetch_yahoo_intraday(2026, 11, ...)` and raises `RuntimeError` (HTTP 404). Raising rather than substituting `_anchor_price()` avoids mutating Nov 25's read, so the behavior is defensible, but the comment is wrong and batch `--refresh` callers must isolate per-window errors.

2. **Dec 1 daily run timing trap can permanently skip the `2026-11-30` row** (`scanner/fedwatch_fallback.py:339-344, 522-526`):
   ```python
   if nov30 not in hist:
       raise RuntimeError("Nov 30 EFFR not yet published by FRED: "
                          "cannot derive the Nov final settlement")
   ```
   For `day < 2026-11-30`, an overnight/early-morning daily run succeeded because `compute()` accepts the prior business day's EFFR (`d <= trade_date`). Only on Dec 1 (`day == 2026-11-30`) does `_anchor_price()` require same-day `2026-11-30` EFFR, which FRED publishes ~09:00 ET Dec 1. If cron runs once daily before ~09:00 ET, Dec 1 exits 1 and on Dec 2 `expected` advances to `2026-12-01`, permanently dropping the `2026-11-30` daily row.

3. **`anchor_info` omits `"anchor_derived"` when `day < nov30`, violating `newest_settle_day()`'s docstring** (`scanner/fedwatch_fallback.py:302-303, 392`):
   Docstring promises `{"anchor_frozen": bool, "anchor_date": "YYYY-MM-DD"|None, "anchor_derived": bool}`, but line 392 sets `{"anchor_frozen": False, "anchor_date": None}`. `build_row()` masks this via `.get("anchor_derived", False)`, but direct callers of `newest_settle_day()` get `KeyError`.

4. **`ts % 300 != 0` pseudo-bar filter has a 1-in-300 timestamp collision** (`scanner/fedwatch_fallback.py:452-462`):
   If Yahoo's trailing `meta.regularMarketTime` quote element lands on an exact `:00`/`:05` second (`ts % 300 == 0`) before a real trade occurs in that 5m bucket, it passes the modulo check and advances `feed_head_ts` prematurely. Filtering against `meta.regularMarketTime` / zero-volume trailing duplicates is tighter than modulo alignment alone.

5. **`out["effr"]` mutates on `--refresh` for intraday reads** (`scanner/fedwatch_fallback.py:771-776`):
   Live on day `D` (including Dec 9 `< 14:00 ET`), `D`'s EFFR is unpublished so `out["effr"]` records `D-1`'s EFFR; a `--refresh` on `D+1` pulls `D`'s EFFR into `out["effr"]` (1-day look-ahead in recorded metadata; probabilities are unaffected because `calculate()` does not take `effr` and Dec 9's `range_date` is clamped to Dec 8).

6. **Stale contract count in `self_check()` docstring** (`scanner/fedwatch_fallback.py:935`):
   Says `"falling back for all six"` — `CONTRACTS` has seven contracts.

### 2b. PONYTAIL pass

1. **Delete `_contract_settled()` — half of it is unreachable and conceptually wrong, and the rest tests one date on one contract** (`scanner/fedwatch_fallback.py:489-505, 632, 641, 686-687`):
   `intraday_probs` raises on `at_et >= DECISION_ET` (`2026-12-09 14:00 ET`), so `day <= 2026-12-09` always and `meeting = next(...)` / `return meeting is not None and day > meeting` (lines 502-504) is **100% unreachable** (and would be wrong post-sunset anyway: a monthly average ZQ contract still moves on post-meeting EFFR drift). Across `CONTRACTS` before Dec 9, `day > last_day` is only ever true for `ANCHOR_CONTRACT` after Nov 30.
   *Simpler*: Delete `_contract_settled()` (17 lines); in `intraday_probs`, compute `anchor_expired = at_et.date() > date(2026, 11, 30)`, branch on `if ym == ANCHOR_CONTRACT and anchor_expired:`, and set `settled_legs = ["NOV 26"] if anchor_expired else []`.

2. **Delete leftover `range_date` plumbing and always-`None` `"range_pinned"` log field** (`scanner/fedwatch_fallback.py:539, 690, 698, 744-770, 782-789, 816, 865`):
   Per `compute()`'s own docstring (`"so there is no pin anymore"`), the post-Dec-9 pin was removed for sunset. No other FOMC meeting occurs before Dec 9, and Dec 9 `< 14:00 ET` is already auto-clamped inside `compute()` via `pre_decision=True`. In `build_row()`, `"range_pinned"` (line 865) is unreachable dead output (`always None`).
   *Simpler*: Drop `"range_pinned"` from `build_row()`; once confirmed unused by `print_time_read.py`, drop `range_date` from `intraday_probs()`/`compute()` and collapse lines 744-770 into `range_date = date(2026, 12, 8) if (trade_date == MEETING and pre_decision) else trade_date`.

3. **Collapse `anchor_info` tuple plumbing and duplicate `anchor_frozen` / `anchor_derived` flags** (`scanner/fedwatch_fallback.py:392, 409-412, 830, 862-864, 1013, 1024`):
   `anchor_frozen` and `anchor_derived` are identical booleans on every reachable path (leftover from when Yahoo's Nov 30 bar was an alternative to FRED derivation), and all three `anchor_info` fields are a pure function of `trade_date >= date(2026, 11, 30)`.
   *Simpler*: Return a 3-tuple `(day, settlements, sorted(carried))` from `newest_settle_day()`, drop `anchor_info` from `build_row()`, and compute `frozen = trade_date >= date(2026, 11, 30)` directly in `build_row()`.

4. **Drop `at_et=None` and the 59-day retention clamp from `fetch_yahoo_intraday()`** (`scanner/fedwatch_fallback.py:415, 430-448`):
   `at_et=None` exists only for its single caller (`intraday_probs`) to undo an edge case of the 59-day clamp. On this strip, pre-Dec-1 windows 404 on `ZQX26.CBT` right after Nov 30 and `ZQF27.CBT` (`JAN 27`) expires Jan 29, 2027 (~51–56 days after Dec 4–9), making day 53–59 refreshes nearly vacuous.
   *Simpler*: Either delete lines 430-448 and `at_et=None`, or clamp `start` at the single call site in `intraday_probs` (`start = max(at_et - timedelta(days=7), datetime.now(ET) - timedelta(days=59))`) so `fetch_yahoo_intraday(year, month, start, end)` stays a plain range fetch.

5. **Stop copying stale prior-day inert bars into `settlements`** (`scanner/fedwatch_fallback.py:389-391`):
   When an `INERT` leg has no bar on `day`, lines 389-391 copy `max(past)` into `settlements` if available and omit it otherwise — stamping a prior day's price under `trade_date=day` for a price `compute()` ignores anyway, and overloading `"carried_settlements"` to mean `"carried stale OR omitted"`.
   *Simpler*: Delete lines 389-391 so any missing inert bar on `day` is uniformly omitted from `settlements` (with `compute()` supplying `INERT_PLACEHOLDER` internally).

6. **De-duplicate modal bucket / hike helper with `print_time_read.py`** (`scanner/fedwatch_fallback.py:885-929`):
   Line 911 notes `_mar_hike`'s tie-breaker `(matches print_time_read._modal_lower ...)`. Export one modal/hike helper here and import it in `print_time_read.py` instead of maintaining parallel tie-break implementations.

### 3. Cannot judge from diff alone

1. **`scanner/print_time_read.py` interaction with `intraday_probs()`**:
   - Confirm `_freshness` excludes `settled_legs` (not just `None` entries in `feed_head_ts`): on Dec 1–9, `feed_head_ts["NOV 26"]` is `"2026-11-30T16:00:00-05:00"` (non-`None` and days behind `at_et`), which will trip anybar-completion check that only filters `None`.
   - Confirm `--refresh` catches `RuntimeError` per window so a post-Nov-30 404 on `ZQX26.CBT` (Nov 25 window) or post-Dec-9 sunset error does not abort the batch or clobber saved reads.
   - Confirm whether `print_time_read.py` passes `range_date=...` before removing that parameter.
2. **Daily cron schedule**: Confirm the daily job runs (or retries) after ~09:30 ET on Dec 1 so `_anchor_price()` sees `2026-11-30` EFFR on FRED before Dec 2 advances `expected`.
3. **Imported `cme_fedwatch` internals (`calculate`, `_fetch_fred_history`, `_range_for`, `schedule_horizon`)**: Not shown in diff; relies on `_fetch_fred_history` stripping FRED `"."` holiday rows (Nov 11, Nov 26) and `schedule_horizon()` covering through Apr/May 2027.

VERDICT: MINOR

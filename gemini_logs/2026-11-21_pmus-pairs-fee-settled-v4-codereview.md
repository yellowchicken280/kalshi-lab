# Code review — pmus-pairs-fee-settled-v4 (2026-11-21)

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
```diff
diff --git a/scanner/pmus_pairs.py b/scanner/pmus_pairs.py
index b6c398f..ed513ff 100644
--- a/scanner/pmus_pairs.py
+++ b/scanner/pmus_pairs.py
@@ -13,8 +13,39 @@ edge_cents = 100 - (leg1 + leg2 + fee_K + fee_P).
 
 Fees (taker, per 1 contract/share):
   Kalshi: ceil(0.07 * p * (1-p) * 100)          [live_trade.taker_fee_cents]
-  PMUS:   ceil(0.0695 * p * (1-p) * 100)        [docs.polymarket.us/fees;
-           empirically confirmed 2026-10-08: 1c on 90c buy and 89.9c sell]
+  PMUS:   ceil(coef * p * (1-p) * 100), coef date-dependent (see below):
+          gross 0.0695 outside the rebate window; net 0.02085
+          (= 0.0695 * 0.30) while Polymarket US rebates 70% of the
+          taker fee on API trades on straights, 12:01 AM ET Nov 21
+          2026 through Dec 31, 2026 (email 2026-11-20, "API Trades Now
+          Earn 70% Taker Fee Rebates on Polymarket US"; Polymarket
+          intends to extend). "Straights" = single-leg trades (combos
+          not yet eligible) — the whole registry qualifies. Rebates
+          are paid weekly on Thursdays, moving to daily — so the net
+          fee is realized with a lag, and the 1c floor in
+          pmus_fee_cents makes the screen's net fee conservative vs
+          the 0.30x gross actually paid. The code picks net vs gross
+          from the timestamp (ET), never a manual flag. Edges assume
+          API execution — the rebate is API-only, so a manual UI fill
+          pays gross and the screen edge overstates it by ~1c/share.
+          [docs.polymarket.us/fees; gross empirically confirmed
+          2026-10-08: 1c on 90c buy and 89.9c sell]
+
+Settled legs: every registry pair's Kalshi leg settled in Nov 2026
+(the Nov 3 midterm election settled 11 politics legs Nov 4, AK last
+on Nov 18; the Oct FOMC legs settled Oct 28). A settled leg has an
+empty book, which used to print as the misleading error "kalshi book
+one-sided" and looked like a broken writer. When the book comes back
+one-sided, check_pair now reads the market status to disambiguate:
+only a terminal status (closed/settled/finalized/determined) reports
+a CLOSED row (no error) — any other non-active status, a missing
+status, or a live-but-thin book stays an error, so an API/schema
+problem can never silently mark a live pair closed. A CLOSED row
+carries no edges, so the 24h freshness guard in anomaly_screen.py
+neither counts it as a good row nor as a failed run. The screen can
+only FLAG again once the registry holds live pairs (S-067 refresh).
+The status read costs one extra Kalshi call, but only on the
+one-sided path — live pairs cost nothing extra.
 
 No mids anywhere in the trigger math — you cross the spread or you have
 nothing (Gemini Pro review 2026-10-08).
@@ -33,8 +64,9 @@ import sys
 import time
 import urllib.parse
 import urllib.request
-from datetime import datetime, timezone
+from datetime import date, datetime, timedelta, timezone
 from pathlib import Path
+from zoneinfo import ZoneInfo
 
 BASE = Path(__file__).resolve().parent
 sys.path.insert(0, str(BASE))
@@ -47,12 +79,67 @@ JOURNAL = BASE / "results" / "pmus_pairs.jsonl"
 GW = "https://gateway.polymarket.us"
 FLAG_CENTS = 5.0
 NOTE_CENTS = 2.0
+ET = ZoneInfo("America/New_York")
+
+# PMUS taker-fee regime (Polymarket US email 2026-11-20, 15:41 PT,
+# verified verbatim from Gmail id 1a1fb55e4630b157): 70% of the taker
+# fee rebated on every API trade on straights (single-leg trades;
+# combos not yet eligible) 12:01 AM ET Sat 2026-11-21 through Dec 31,
+# 2026; Polymarket intends to extend. Gross coefficient 0.0695 for all
+# API trades; net 0.0695 * (1 - 0.70) = 0.02085. The window is decided
+# from the timestamp (ET) — never a manual flag — so the screen falls
+# back to gross fees automatically if the window lapses. Kalshi's
+# 0.07 (live_trade.taker_fee_cents) is unchanged. Cash timing: PMUS
+# still debits the GROSS fee at execution and pays the rebate later
+# (weekly Thursdays, moving to daily), so the net fee is the expected
+# economic fee. The only consumers of pmus_fee_cents are edge math
+# (here, pair_trade.py, pair_watch.py) — none of them uses it for
+# cash/buying-power checks (verified 2026-11-20).
+PMUS_FEE_GROSS_COEF = 0.0695
+PMUS_FEE_NET_COEF = 0.02085
+PMUS_REBATE_START = datetime(2026, 11, 21, 0, 1, tzinfo=ET)  # 12:01 AM ET
+PMUS_REBATE_END = datetime(2027, 1, 1, 0, 0, tzinfo=ET)      # exclusive
+# Date-granularity bounds, derived from the datetimes above (no
+# parallel source of truth to drift when the window is extended).
+# The microsecond keeps the final active day when END is midnight.
+PMUS_REBATE_START_DATE = PMUS_REBATE_START.date()
+PMUS_REBATE_END_DATE = (PMUS_REBATE_END - timedelta(microseconds=1)).date()
+
+
+def pmus_fee_coefficient(when=None):
+    """PMUS taker-fee coefficient for a moment or a date (default: now).
+
+    Net 0.02085 inside the rebate window, gross 0.0695 outside it.
+    A datetime is compared exactly against the window bounds
+    (12:01 AM ET Nov 21, 2026 through Dec 31, 2026 — so 00:00 ET on
+    Nov 21 is still gross); a bare date means that whole ET calendar
+    day. A naive datetime raises instead of guessing a timezone."""
+    if when is None:
+        t = datetime.now(ET)
+        return PMUS_FEE_NET_COEF if PMUS_REBATE_START <= t < PMUS_REBATE_END else PMUS_FEE_GROSS_COEF
+    if isinstance(when, datetime):
+        if when.tzinfo is None or when.tzinfo.utcoffset(when) is None:
+            raise ValueError("pmus_fee_coefficient: naive datetime — pass an aware datetime or a date")
+        t = when.astimezone(ET)
+        return PMUS_FEE_NET_COEF if PMUS_REBATE_START <= t < PMUS_REBATE_END else PMUS_FEE_GROSS_COEF
+    if isinstance(when, date):
+        return PMUS_FEE_NET_COEF if PMUS_REBATE_START_DATE <= when <= PMUS_REBATE_END_DATE else PMUS_FEE_GROSS_COEF
+    raise TypeError(f"pmus_fee_coefficient: bad `when` type {type(when).__name__}")
 
 
-def pmus_fee_cents(price_dollars):
-    """PMUS taker fee per share, ceil'd to the cent (min 1c in practice)."""
+def pmus_fee_cents(price_dollars, when=None):
+    """PMUS taker fee per share, ceil'd to the cent (min 1c in practice).
+
+    `when` (date/aware-datetime, default now) selects the net vs gross
+    coefficient via pmus_fee_coefficient; callers that omit it get
+    the fee for today. Signature kept backward-compatible: existing
+    callers (pair_trade.py, pair_watch.py) pass one positional arg.
+    `price_dollars` is a dollar price in [0, 1] — cents passed by
+    mistake raise instead of silently returning 1c."""
     p = price_dollars
-    return max(1, math.ceil(0.0695 * p * (1 - p) * 100))
+    if not 0.0 <= p <= 1.0:
+        raise ValueError(f"pmus_fee_cents: price {p!r} not in dollars [0, 1]")
+    return max(1, math.ceil(pmus_fee_coefficient(when) * p * (1 - p) * 100))
 
 
 def _fetch_json(url, retries=5):
@@ -101,11 +188,37 @@ def pmus_bbo(slug):
 
 def check_pair(kc, pair):
     t = pair["kalshi_ticker"]
+    now = datetime.now(ET)  # one timestamp for this pair's fee math —
+    # the coefficient is captured once, so a window-transition
+    # midnight cannot tear the edges vs the logged coefficient.
     try:
         yb_k, ya_k, _, _ = top_of_book(kc, t)
     except Exception as e:
         return {"pair": pair["name"], "error": f"kalshi book: {e}"}
     if yb_k is None or ya_k is None:
+        # One-sided book: disambiguate a settled leg (legitimately
+        # empty — every registry pair settled Nov 2026) from a thin
+        # live book. Only a fully empty book can be settled, so the
+        # status read runs only when BOTH sides are empty — a live
+        # thin book with one side populated costs no extra call.
+        # Only a terminal status closes the pair; any other
+        # non-active status (None, initialized, paused) is an error,
+        # never "closed", so an API/schema problem cannot silently
+        # mark a live pair exhausted.
+        if yb_k is None and ya_k is None:
+            try:
+                mkt = kc.get_market(t).get("market") or {}
+            except Exception as e:
+                return {"pair": pair["name"], "error": f"kalshi market: {e}"}
+            status = mkt.get("status")
+            if status in ("closed", "settled", "finalized", "determined"):
+                return {"pair": pair["name"], "status": "closed",
+                        "kalshi_status": status,
+                        "kalshi_result": mkt.get("result"),
+                        "kalshi_ticker": t}
+            if status != "active":
+                return {"pair": pair["name"],
+                        "error": f"kalshi status: {status!r}"}
         return {"pair": pair["name"], "error": "kalshi book one-sided"}
     try:
         bid_p, ask_p = pmus_bbo(pair["pmus_yes_slug"])
@@ -129,17 +242,24 @@ def check_pair(kc, pair):
         no_desc = pair["pmus_yes_slug"] + " (NO side)"
 
     # dir A: buy X on Kalshi @ ask, buy not-X on PMUS @ complementary ask
-    cost_a = ya_k + ask_pc
-    fee_a = taker_fee_cents(1, ya_k) + pmus_fee_cents(ask_pc / 100)
-    edge_a = round(100 - cost_a - fee_a, 2)
     # dir B: buy X on PMUS @ ask, buy not-X on Kalshi @ (100 - yes_bid)
-    no_k_ask = 100 - yb_k
-    cost_b = ask_p + no_k_ask
-    fee_b = pmus_fee_cents(ask_p / 100) + taker_fee_cents(1, no_k_ask)
-    edge_b = round(100 - cost_b - fee_b, 2)
+    # The fee guard raises ValueError on an out-of-range PMUS price
+    # (anomalous gateway read) — that is an error row for this pair,
+    # never a crash mid-scan.
+    try:
+        cost_a = ya_k + ask_pc
+        fee_a = taker_fee_cents(1, ya_k) + pmus_fee_cents(ask_pc / 100, when=now)
+        edge_a = round(100 - cost_a - fee_a, 2)
+        no_k_ask = 100 - yb_k
+        cost_b = ask_p + no_k_ask
+        fee_b = pmus_fee_cents(ask_p / 100, when=now) + taker_fee_cents(1, no_k_ask)
+        edge_b = round(100 - cost_b - fee_b, 2)
+    except ValueError as e:
+        return {"pair": pair["name"], "error": f"pmus fee: {e}"}
 
     return {
         "pair": pair["name"],
+        "pmus_fee_coef": pmus_fee_coefficient(now),
         "kalshi": {"ticker": t, "yes_bid": yb_k, "yes_ask": ya_k},
         "pmus": {"yes_slug": pair["pmus_yes_slug"],
                  "yes_bid": bid_p, "yes_ask": ask_p,
@@ -149,7 +269,73 @@ def check_pair(kc, pair):
     }
 
 
-def main():
+def selftest():
+    """Unit check for the net-vs-gross fee date logic (no network).
+
+    In-window dates (2026-11-21..2026-12-31 ET) must use the net
+    coefficient 0.02085; dates outside it must use gross 0.0695.
+    p=0.5 separates them: net ceil(0.02085*25)=1c, gross ceil(0.0695*25)=2c.
+    Datetimes are compared exactly: the window opens 12:01 AM ET Nov 21,
+    so 00:00 ET that day is still gross. A naive datetime must raise.
+    """
+    failures = []
+
+    def check(label, got, want):
+        if got != want:
+            failures.append(f"{label}: got {got!r}, want {want!r}")
+
+    def check_raises(label, fn, exc):
+        try:
+            fn()
+        except exc:
+            return
+        except Exception as e:
+            failures.append(f"{label}: raised {type(e).__name__}, want {exc.__name__}")
+            return
+        failures.append(f"{label}: no raise, want {exc.__name__}")
+
+    check("coef 2026-11-21", pmus_fee_coefficient(date(2026, 11, 21)), 0.02085)
+    check("coef 2026-12-31", pmus_fee_coefficient(date(2026, 12, 31)), 0.02085)
+    check("coef 2026-11-20", pmus_fee_coefficient(date(2026, 11, 20)), 0.0695)
+    check("coef 2027-01-01", pmus_fee_coefficient(date(2027, 1, 1)), 0.0695)
+    check("coef aware dt 2026-11-21 00:30 ET",
+          pmus_fee_coefficient(datetime(2026, 11, 21, 0, 30, tzinfo=ET)), 0.02085)
+    check("coef aware dt 2026-11-21 00:00:30 ET (before 12:01 AM open)",
+          pmus_fee_coefficient(datetime(2026, 11, 21, 0, 0, 30, tzinfo=ET)), 0.0695)
+    check("coef aware dt 2026-11-21 00:01 ET (window opens)",
+          pmus_fee_coefficient(datetime(2026, 11, 21, 0, 1, tzinfo=ET)), 0.02085)
+    check("coef aware dt 2026-12-31 23:59 ET",
+          pmus_fee_coefficient(datetime(2026, 12, 31, 23, 59, tzinfo=ET)), 0.02085)
+    check("coef aware dt 2027-01-01 00:00 ET",
+          pmus_fee_coefficient(datetime(2027, 1, 1, 0, 0, tzinfo=ET)), 0.0695)
+    check("coef aware dt 2026-11-21 04:30 UTC (= 2026-11-20 23:30 ET)",
+          pmus_fee_coefficient(datetime(2026, 11, 21, 4, 30, tzinfo=timezone.utc)), 0.0695)
+    check_raises("coef naive datetime raises",
+                  lambda: pmus_fee_coefficient(datetime(2026, 11, 21, 12, 0)), ValueError)
+    check("fee p=0.5 in-window", pmus_fee_cents(0.5, date(2026, 11, 21)), 1)
+    check("fee p=0.5 post-window", pmus_fee_cents(0.5, date(2027, 1, 1)), 2)
+    check("fee p=0.5 pre-window", pmus_fee_cents(0.5, date(2026, 11, 20)), 2)
+    check("fee p=0.2 in-window", pmus_fee_cents(0.2, date(2026, 12, 15)), 1)
+    check("fee p=0.2 post-window", pmus_fee_cents(0.2, date(2027, 1, 1)), 2)
+    check("fee p=0.9 floor", pmus_fee_cents(0.9, date(2026, 11, 21)), 1)
+    check_raises("fee p=50 (cents, not dollars) raises",
+                  lambda: pmus_fee_cents(50), ValueError)
+    if failures:
+        print("SELFTEST FAIL:")
+        for f in failures:
+            print(f"  {f}")
+        return 1
+    print("SELFTEST PASS: net 0.02085 in-window (12:01 AM ET 2026-11-21 "
+          "through Dec 31, 2026), gross 0.0695 outside; naive datetimes "
+          "raise; fee floor 1c holds")
+    return 0
+
+
+def main(argv=None):
+    if argv and "--selftest" in argv:
+        return selftest()
+    if argv:
+        sys.exit(f"unknown args: {argv} (only --selftest is supported)")
     if not PAIRS_FILE.exists():
         sys.exit(f"no pairs file at {PAIRS_FILE}")
     pairs = json.loads(PAIRS_FILE.read_text())
@@ -168,6 +354,10 @@ def main():
         if "error" in r:
             print(f"SKIP {r['pair']}: {r['error']}")
             continue
+        if r.get("status") == "closed":
+            print(f"CLOSED {r['pair']}: kalshi {r.get('kalshi_status')} "
+                  f"(result {r.get('kalshi_result')}) — no book, pair exhausted")
+            continue
         ea = r["dir_A_buyK_buyNotP"]["edge"]
         eb = r["dir_B_buyP_buyNotK"]["edge"]
         tag = "FLAG" if max(ea, eb) >= FLAG_CENTS else ("NOTE" if max(ea, eb) >= NOTE_CENTS else "ok")
@@ -178,4 +368,4 @@ def main():
 
 
 if __name__ == "__main__":
-    sys.exit(main())
+    sys.exit(main(sys.argv[1:]))

```
```


## Review

### 1. BLOCKERs

None.

### 2. MINORs

1. **Schema-error guard in `check_pair` leaves `.get()` calls outside `try`:**
   ```python
   try:
       mkt = kc.get_market(t).get("market") or {}
   except Exception as e:
       return {"pair": pair["name"], "error": f"kalshi market: {e}"}
   status = mkt.get("status")
   ```
   If `kc.get_market(t)` returns a malformed payload where `"market"` is truthy but not a `dict` (e.g. list/str), `mkt.get("status")` raises `AttributeError` uncaught and aborts the scan, contradicting the comment that an API/schema problem stays a per-pair error. Read `status` and `result` inside the `try` block.

2. **Permissive CLI arg check in `main`:**
   ```python
   if argv and "--selftest" in argv:
       return selftest()
   if argv:
       sys.exit(f"unknown args: {argv} (only --selftest is supported)")
   ```
   `--selftest --bogus` silently runs `selftest()` instead of failing on unknown args. Use `if argv == ["--selftest"]:`.

3. **`pmus_fee_cents` is identically `1` across `[0, 1]` in the rebate window:**
   Since $\max_{p \in [0,1]} 0.02085 \cdot p(1-p) \cdot 100 = 0.52125 < 1$, `max(1, math.ceil(...))` returns `1` for every valid price during the rebate window. That is safe (conservative) for 1-share screening, but overstates multi-share PMUS fees by ~2x near $p=0.5$ (`100c` vs `~52c` on 100 shares) if any caller computes `count * pmus_fee_cents(p)`.

4. **Misleading error string when an active Kalshi book is completely empty:**
   When `yb_k is None and ya_k is None` and `status == "active"`, execution falls through to `return {"pair": pair["name"], "error": "kalshi book one-sided"}` even though both sides are empty.

### 2b. PONYTAIL pass

1. **Speculative `datetime.date` support in `pmus_fee_coefficient` (lines 67, 102–127):**
   Zero production callers pass a `date`: `check_pair` passes `datetime.now(ET)` and `pair_trade.py` / `pair_watch.py` pass `when=None`; only `selftest()` calls the `date` path. Supporting bare `date` adds `date`/`timedelta` imports, `PMUS_REBATE_START_DATE`, `PMUS_REBATE_END_DATE` (with the `- timedelta(microseconds=1)` trick), and a 1-minute semantic disagreement with `datetime` on `2026-11-21 00:00–00:01 ET`. Also, `when.astimezone(ET)` is redundant because Python stdlib compares aware `datetime` objects by UTC instant across any `tzinfo`, and `t.utcoffset() is None` handles both naive cases.
   - **Simpler alternative:** Drop `date`, `timedelta`, `PMUS_REBATE_START_DATE`, and `PMUS_REBATE_END_DATE`, and collapse lines 102–127 into:
     ```python
     def pmus_fee_coefficient(when=None):
         t = datetime.now(ET) if when is None else when
         if not isinstance(t, datetime) or t.utcoffset() is None:
             raise ValueError(f"pmus_fee_coefficient: expected aware datetime, got {t!r}")
         return PMUS_FEE_NET_COEF if PMUS_REBATE_START <= t < PMUS_REBATE_END else PMUS_FEE_GROSS_COEF
     ```

2. **Hand-rolled test runner inside the production scanner (lines 272–333):**
   `selftest()` re-implements `unittest.TestCase.assertEqual` (`check`) and `assertRaises` (`check_raises`) in 62 lines inside `scanner/pmus_pairs.py`, helping more than double the file size (+189 net lines on a 181-line script).
   - **Simpler alternative:** Move these unit checks to `tests/` under `pytest` / stdlib `unittest`; or if `--selftest` is required by a repo runner, replace `failures` / `check` / `check_raises` (lines 281–332) with ~10 lines of plain `assert`s and `unittest.TestCase().assertRaises`.

3. **5x duplicated rebate-window prose (lines 16–32, 84–97, 109–116, 272–280, 328–330):**
   The window dates (`12:01 AM ET Nov 21, 2026 through Dec 31, 2026`) and coefficients appear in five places in one file. Because Polymarket intends to extend the window, updating `PMUS_REBATE_END` will leave stale docstrings/output unless all five are edited. Keep one authoritative comment block at `PMUS_REBATE_START` / `PMUS_REBATE_END` and trim the rest.

### 3. Cannot judge from the diff alone

1. **`pair_trade.py` and `pair_watch.py`:**
   - Whether every call site passes `price_dollars` in `[0.0, 1.0]` to `pmus_fee_cents` (previously out-of-range/cent inputs silently returned `1`; now they raise `ValueError`, which could crash an unguarded caller).
   - Whether either file multiplies `pmus_fee_cents(p)` by share count `N` for multi-contract sizing/P&L, or calls `check_pair()` directly and assumes `if "error" not in r:` implies `r["dir_A_buyK_buyNotP"]` exists (which would now `KeyError` on `"status": "closed"`).
2. **`anomaly_screen.py` and lines 153–167 of `main()`:**
   - Whether all consumers of `results/pmus_pairs.jsonl` guard against rows containing neither `"error"` nor `"dir_A_buyK_buyNotP"` / `"dir_B_buyP_buyNotK"`.
   - Whether `anomaly_screen.py`'s 24h freshness guard actually treats an all-`CLOSED` JSONL stream (0 good rows, 0 error rows) as healthy rather than stale.
3. **CI / ops runner:** Whether an external script invokes `scanner/pmus_pairs.py --selftest`.

VERDICT: MINOR

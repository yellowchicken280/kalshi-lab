# Code review — pmus-pairs-fee-settled-v3 (2026-11-21)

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
index b6c398f..ab1da31 100644
--- a/scanner/pmus_pairs.py
+++ b/scanner/pmus_pairs.py
@@ -13,8 +13,37 @@ edge_cents = 100 - (leg1 + leg2 + fee_K + fee_P).
 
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
+          from the timestamp (ET), never a manual flag.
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
@@ -33,8 +62,9 @@ import sys
 import time
 import urllib.parse
 import urllib.request
-from datetime import datetime, timezone
+from datetime import date, datetime, timedelta, timezone
 from pathlib import Path
+from zoneinfo import ZoneInfo
 
 BASE = Path(__file__).resolve().parent
 sys.path.insert(0, str(BASE))
@@ -47,12 +77,66 @@ JOURNAL = BASE / "results" / "pmus_pairs.jsonl"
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
+PMUS_REBATE_START_DATE = PMUS_REBATE_START.date()
+PMUS_REBATE_END_DATE = (PMUS_REBATE_END - timedelta(days=1)).date()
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
+        if when.tzinfo is None:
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
@@ -101,11 +185,37 @@ def pmus_bbo(slug):
 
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
@@ -130,16 +240,17 @@ def check_pair(kc, pair):
 
     # dir A: buy X on Kalshi @ ask, buy not-X on PMUS @ complementary ask
     cost_a = ya_k + ask_pc
-    fee_a = taker_fee_cents(1, ya_k) + pmus_fee_cents(ask_pc / 100)
+    fee_a = taker_fee_cents(1, ya_k) + pmus_fee_cents(ask_pc / 100, when=now)
     edge_a = round(100 - cost_a - fee_a, 2)
     # dir B: buy X on PMUS @ ask, buy not-X on Kalshi @ (100 - yes_bid)
     no_k_ask = 100 - yb_k
     cost_b = ask_p + no_k_ask
-    fee_b = pmus_fee_cents(ask_p / 100) + taker_fee_cents(1, no_k_ask)
+    fee_b = pmus_fee_cents(ask_p / 100, when=now) + taker_fee_cents(1, no_k_ask)
     edge_b = round(100 - cost_b - fee_b, 2)
 
     return {
         "pair": pair["name"],
+        "pmus_fee_coef": pmus_fee_coefficient(now),
         "kalshi": {"ticker": t, "yes_bid": yb_k, "yes_ask": ya_k},
         "pmus": {"yes_slug": pair["pmus_yes_slug"],
                  "yes_bid": bid_p, "yes_ask": ask_p,
@@ -149,7 +260,71 @@ def check_pair(kc, pair):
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
     if not PAIRS_FILE.exists():
         sys.exit(f"no pairs file at {PAIRS_FILE}")
     pairs = json.loads(PAIRS_FILE.read_text())
@@ -168,6 +343,10 @@ def main():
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
@@ -178,4 +357,4 @@ def main():
 
 
 if __name__ == "__main__":
-    sys.exit(main())
+    sys.exit(main(sys.argv[1:]))

```
```


## Review

### 1. BLOCKERs
None.

### 2. MINORs
- **Unknown CLI flags silently run a live scan and append to `JOURNAL`** (`lines 325–327`):
  ```python
  def main(argv=None):
      if argv and "--selftest" in argv:
          return selftest()
  ```
  A typoed flag (`--self-test`, `--selftset`) or `--help` is silently ignored, hitting live Kalshi/PMUS APIs and writing to `results/pmus_pairs.jsonl`. Reject any other non-empty `argv` (`if argv: sys.exit(f"unknown args: {argv}")`).

- **Incomplete naive-datetime check** (`lines 118–120`):
  ```python
  if when.tzinfo is None:
      raise ValueError("pmus_fee_coefficient: naive datetime — pass an aware datetime or a date")
  t = when.astimezone(ET)
  ```
  Per Python's `datetime` spec, a `datetime` with a non-`None` `tzinfo` whose `utcoffset(when)` returns `None` is still naive; `.astimezone(ET)` then silently assumes host-local timezone instead of raising. Check `when.tzinfo is None or when.tzinfo.utcoffset(when) is None`.

- **`PMUS_REBATE_END_DATE` breaks if an extended window does not end at `00:00`** (`line 103`):
  ```python
  PMUS_REBATE_END_DATE = (PMUS_REBATE_END - timedelta(days=1)).date()
  ```
  If `PMUS_REBATE_END` is updated to a non-midnight timestamp when extended (e.g. `23:59` ET or `00:01` ET like `PMUS_REBATE_START`), subtracting `timedelta(days=1)` drops the final active day (`timedelta(microseconds=1)` avoids this, or delete the `date` path per PONYTAIL below).

- **Uncaught `ValueError` in `check_pair` on anomalous PMUS BBO** (`lines 138–139, 243, 248`):
  ```python
  if not 0.0 <= p <= 1.0:
      raise ValueError(f"pmus_fee_cents: price {p!r} not in dollars [0, 1]")
  ```
  `pmus_fee_cents` is called outside `try/except` in `check_pair`. If the PMUS gateway ever returns an anomalous price outside `[0, 100]` cents, `main()` crashes mid-scan instead of returning `{"pair": ..., "error": ...}`.

- **Manual UI vs API execution**: The 70% rebate applies only to API trades. If an operator manually acts on a `pmus_pairs.py` `FLAG`/`NOTE` in the PMUS web/app UI, they pay gross `0.0695` (`2c` vs `1c` per share for `p in (0.175, 0.825)`), overstating per-share edge by `1c`.

### 2b. PONYTAIL pass
- **Speculative `datetime.date` overload + `PMUS_REBATE_*_DATE` constants** (`lines 65, 100–125`):
  Zero production callers pass a `date` (`check_pair` passes `datetime.now(ET)`; `pair_trade.py` and `pair_watch.py` omit `when`). Supporting bare `date` adds parallel constants, an extra type branch, conflicting semantics on `2026-11-21` (`date(2026, 11, 21)` returns net for `00:00–00:01 ET` while `datetime` returns gross), and the `PMUS_REBATE_END_DATE` wart above. Also, Python's `datetime` already compares aware datetimes across timezones directly via `utcoffset()` without `.astimezone(ET)`. Delete `date`, `timedelta`, `PMUS_REBATE_START_DATE`, and `PMUS_REBATE_END_DATE`, collapsing lines 100–125 into:
  ```python
  def pmus_fee_coefficient(when=None):
      t = datetime.now(ET) if when is None else when
      if not isinstance(t, datetime) or t.tzinfo is None or t.tzinfo.utcoffset(t) is None:
          raise ValueError(f"pmus_fee_coefficient: expected aware datetime, got {when!r}")
      return PMUS_FEE_NET_COEF if PMUS_REBATE_START <= t < PMUS_REBATE_END else PMUS_FEE_GROSS_COEF
  ```

- **Hand-rolled 65-line test runner inside production `scanner/pmus_pairs.py`** (`lines 263–327, 360`):
  `selftest()` re-implements `assertEqual` / `assertRaises` (`check`, `check_raises`, `failures` list, and `--selftest` CLI plumbing) inside a 180-line scanner. Move these assertions to a `pytest` / stdlib `unittest` test file (removing `selftest()` and `argv` plumbing from `pmus_pairs.py` entirely), or if inline `--selftest` is repo convention, use plain `assert` statements (~15 lines instead of 65).

### 3. Cannot judge from the diff alone
- **Readers of `results/pmus_pairs.jsonl` (`anomaly_screen.py`, `pair_watch.py`, etc.)**: `check_pair` introduces a third row shape (`{"status": "closed", ...}` with neither `"error"` nor `"dir_A_buyK_buyNotP"` / `"kalshi"` / `"pmus"`). Need all JSONL consumers to confirm:
  1. None assume `if "error" not in r:` implies `r["dir_A_buyK_buyNotP"]` exists (which `main()` itself assumed prior to line 346, and would raise `KeyError`).
  2. `anomaly_screen.py`'s 24h freshness guard does not trigger a false stale-scanner alert when 100% of registry pairs emit `CLOSED` rows (0 good rows and 0 error rows over 24h).
- **Other callers of `pmus_fee_cents` (`pair_trade.py`, `pair_watch.py`)**: Need both files to confirm:
  1. Neither passes cents or unclamped slippage-padded prices slightly outside `[0.0, 1.0]` (previously returned `1` silently; now raises `ValueError`).
  2. Neither uses `pmus_fee_cents` for pre-trade cash/buying-power checks (PMUS debits gross at fill and rebates weekly/daily).
  3. Multi-contract fee estimation in `pair_trade.py` is intended to keep the `1c`/share floor (`100 * pmus_fee_cents(0.90) = 100c` vs `~19c` actual net on 100 shares).

VERDICT: MINOR

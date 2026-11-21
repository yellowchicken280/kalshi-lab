# Code review — pmus-pairs-fee-settled-v2 (2026-11-21)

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
index b6c398f..0490fa8 100644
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
+from datetime import date, datetime, timezone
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
+# verified verbatim from Gmail id 1a1fb55e4630b157):
+# 70% of the taker fee rebated on every API trade on straights,
+# 12:01 AM ET Sat 2026-11-21 through Dec 31, 2026; Polymarket intends
+# to extend based on performance. "Straights" = single-leg trades
+# (combos are NOT yet eligible, "coming ~1 week") — every registry
+# pair is a single-leg binary, so the rebate covers the whole
+# registry; a future pair type that is not a straight needs a
+# per-pair flag, not a silent net fee. Standard (gross) coefficient
+# 0.0695 for all API trades; net coefficient 0.0695 * (1 - 0.70) =
+# 0.02085. The window is decided from the timestamp (ET) — never a
+# manual flag — so the screen falls back to gross fees automatically
+# if the window lapses without an extension. Kalshi's 0.07
+# (live_trade.taker_fee_cents) is unchanged.
+# Cash timing: PMUS still debits the GROSS fee at execution and pays
+# the rebate later (weekly Thursdays, moving to daily), so the net
+# fee is the expected economic fee, not cash at fill. That is the
+# right input for edge math — and the only use: pair_trade.py and
+# pair_watch.py call pmus_fee_cents solely for net-edge decisions,
+# never for cash/buying-power checks (verified 2026-11-20).
+PMUS_FEE_GROSS_COEF = 0.0695
+PMUS_FEE_NET_COEF = 0.02085
+PMUS_REBATE_START = datetime(2026, 11, 21, 0, 1, tzinfo=ET)  # 12:01 AM ET
+PMUS_REBATE_END = datetime(2027, 1, 1, 0, 0, tzinfo=ET)      # exclusive
+PMUS_REBATE_START_DATE = date(2026, 11, 21)  # ET calendar dates
+PMUS_REBATE_END_DATE = date(2026, 12, 31)    # inclusive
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
+    callers (pair_trade.py, pair_watch.py) pass one positional arg."""
     p = price_dollars
-    return max(1, math.ceil(0.0695 * p * (1 - p) * 100))
+    return max(1, math.ceil(pmus_fee_coefficient(when) * p * (1 - p) * 100))
 
 
 def _fetch_json(url, retries=5):
@@ -101,11 +185,33 @@ def pmus_bbo(slug):
 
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
+        # live book. Only a terminal status closes the pair; any
+        # other non-active status (None, initialized, paused) is an
+        # error, never "closed", so an API/schema problem cannot
+        # silently mark a live pair exhausted.
+        try:
+            mkt = kc.get_market(t).get("market") or {}
+        except Exception as e:
+            return {"pair": pair["name"], "error": f"kalshi market: {e}"}
+        status = mkt.get("status")
+        if status in ("closed", "settled", "finalized", "determined"):
+            return {"pair": pair["name"], "status": "closed",
+                    "kalshi_status": status,
+                    "kalshi_result": mkt.get("result"),
+                    "kalshi_ticker": t}
+        if status != "active":
+            return {"pair": pair["name"],
+                    "error": f"kalshi status: {status!r}"}
         return {"pair": pair["name"], "error": "kalshi book one-sided"}
     try:
         bid_p, ask_p = pmus_bbo(pair["pmus_yes_slug"])
@@ -130,16 +236,17 @@ def check_pair(kc, pair):
 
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
@@ -149,7 +256,69 @@ def check_pair(kc, pair):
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
@@ -168,6 +337,10 @@ def main():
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
@@ -178,4 +351,4 @@ def main():
 
 
 if __name__ == "__main__":
-    sys.exit(main())
+    sys.exit(main(sys.argv[1:]))

```
```


## Review

### 1. BLOCKERs
None in the diff itself (see §3 for cross-file contract checks).

### 2. MINORs
- **Conflicting Nov 21 boundary + duplicate window constants (`PMUS_REBATE_START*` vs `PMUS_REBATE_START_DATE*`, lines 104–128):** `pmus_fee_coefficient(datetime(2026, 11, 21, 0, 0, 30, tzinfo=ET))` returns gross `0.0695`, whereas `pmus_fee_coefficient(date(2026, 11, 21))` returns net `0.02085`. Keeping two parallel definitions of the promo window (`datetime` half-open vs `date` inclusive) also creates a drift hazard when Polymarket extends the rebate past Dec 31, 2026.
- **Unnecessary `get_market` call on live one-sided books & Kalshi-only settled handling (lines 195–215):** `if yb_k is None or ya_k is None:` calls `kc.get_market(t)` even when one side of the book is populated (e.g. `yb_k` present, `ya_k is None`), which cannot be a closed/settled market (settled books have `yb_k is None and ya_k is None`) and adds an extra HTTP call on thin live books. Conversely, if a PMUS leg settles/closes before its Kalshi leg closes, `check_pair` still hits `pmus_bbo` and emits the misleading `pmus book one-sided` error.
- **`pmus_fee_cents` masks cents-vs-dollars unit mistakes (lines 133–142, 239, 244):** `check_pair` calls `taker_fee_cents(1, ya_k)` in **cents** (`[1, 99]`) alongside `pmus_fee_cents(ask_pc / 100)` in **dollars** (`[0, 1]`). Passing cents (e.g. `pmus_fee_cents(50)`) makes `p * (1 - p)` negative and `max(1, ...)` silently returns `1` instead of raising. Guard `0.0 <= p <= 1.0` alongside the new `when` validation.
- **In-window `pmus_fee_cents` is identically `1c` for all `p in [0, 1]` (line 142):** Since $\max_{p \in [0,1]} 0.02085 \cdot p(1-p) \cdot 100 = 0.52125 \le 1$, `math.ceil` forces `pmus_fee_cents` to `1c` at every price during the rebate window. That is conservative for 1-share screening, but for multi-share orders near $p = 0.50$ (`pair_trade.py` / `pair_watch.py`) it overstates the net PMUS fee by nearly 2x (`1.00c` vs `0.521c`/share), hiding ~`0.48c`/share of edge.

### 2b. PONYTAIL pass
- **Speculative `date` polymorphism in `pmus_fee_coefficient` (lines 65, 106–128):** Zero production callers pass a `date` (`check_pair` passes `datetime.now(ET)`; `pair_trade.py` and `pair_watch.py` pass nothing). Only `selftest()` uses `date(...)`. Delete `date` from the import (line 65), delete `PMUS_REBATE_START_DATE` / `PMUS_REBATE_END_DATE` (lines 106–107), and collapse lines 110–128 into:
  ```python
  def pmus_fee_coefficient(when=None):
      t = datetime.now(ET) if when is None else when
      if not isinstance(t, datetime) or t.tzinfo is None or t.tzinfo.utcoffset(t) is None:
          raise ValueError(f"pmus_fee_coefficient: expected aware datetime, got {when!r}")
      return PMUS_FEE_NET_COEF if PMUS_REBATE_START <= t < PMUS_REBATE_END else PMUS_FEE_GROSS_COEF
  ```
  (Python's aware `datetime` `<` / `<=` already compares instants across timezones in UTC.)
- **Embedded 65-line custom test runner in a production scanner (lines 259–321, 354):** `selftest()` re-implements `unittest` / `pytest` (`check`, `check_raises`) and adds `--selftest` CLI plumbing (`main(argv=None)`) inside a 180-line live script to test a 1-line range check. Move ~15 lines of standard `unittest` / `pytest` assertions (`assert` / `pytest.raises`) into the test suite and restore `def main():` / `sys.exit(main())`.
- **Repeated 20-line prose block (lines 16–46 vs 82–102):** Lines 82–102 repeat almost verbatim the email details, rebate math, window, payout lag, and fallback behavior already documented in the module docstring (lines 16–30). Collapse lines 82–102 to 2 lines keeping only the non-duplicated provenance (`Gmail id 1a1fb55e4630b157`; `pair_trade.py`/`pair_watch.py` cash-check audit). Together with the two items above, the +182-line diff drops to ~+45 lines with identical runtime behavior.

### 3. Cannot judge from the diff alone
- **Downstream consumers of `check_pair()` and `results/pmus_pairs.jsonl` (`pair_watch.py`, `pair_trade.py`, `anomaly_screen.py`):** `check_pair` previously had a two-state return contract (`"error" in r` vs full quote dict containing `"dir_A_buyK_buyNotP"` / `"dir_B_buyP_buyNotK"`). It now emits a third shape (`{"status": "closed", ...}`) with neither `"error"` nor edge keys. Need those files to confirm no caller does `if "error" not in r: r["dir_A_buyK_buyNotP"]` (`KeyError` when a watched leg closes), and that in a mixed registry (`closed` + live pairs), `CLOSED` rows in `pmus_pairs.jsonl` cannot mask a run where all *live* pairs returned `"error"`.
- **`kc.get_market(t)` return envelope (`KalshiClient`):** Line 203 (`kc.get_market(t).get("market") or {}`) assumes `get_market` returns the raw `{"market": {...}}` wrapper. If `KalshiClient.get_market` already unwraps `"market"`, `mkt` becomes `{}` and every closed leg reports `error: "kalshi status: None"`.
- **`pair_trade.py` / `pair_watch.py` execution & cash path:** Cannot verify from this diff that neither file uses `pmus_fee_cents` for upfront cash/buying-power checks (where PMUS still debits `0.0695` gross at fill), or that flagged opportunities are never executed manually in the PMUS UI (the 70% rebate applies only to API trades on single-leg straights).

VERDICT: MINOR

# Code review — pmus-pairs-fee-settled-v1 (2026-11-21)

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
index b6c398f..f825c6c 100644
--- a/scanner/pmus_pairs.py
+++ b/scanner/pmus_pairs.py
@@ -13,8 +13,30 @@ edge_cents = 100 - (leg1 + leg2 + fee_K + fee_P).
 
 Fees (taker, per 1 contract/share):
   Kalshi: ceil(0.07 * p * (1-p) * 100)          [live_trade.taker_fee_cents]
-  PMUS:   ceil(0.0695 * p * (1-p) * 100)        [docs.polymarket.us/fees;
-           empirically confirmed 2026-10-08: 1c on 90c buy and 89.9c sell]
+  PMUS:   ceil(coef * p * (1-p) * 100), coef date-dependent (see below):
+          gross 0.0695 outside the rebate window; net 0.02085
+          (= 0.0695 * 0.30) while Polymarket US rebates 70% of the
+          taker fee on API trades on straights, 2026-11-21 00:01 ET
+          through 2026-12-31 (email 2026-11-20, "API Trades Now Earn
+          70% Taker Fee Rebates on Polymarket US"; Polymarket intends
+          to extend). Rebates are paid weekly on Thursdays, moving to
+          daily — so the net fee is realized with a lag, and the 1c
+          floor in pmus_fee_cents makes the screen's net fee
+          conservative vs the 0.30x gross actually paid. The code picks
+          net vs gross from the calendar date (ET), never a manual flag.
+          [docs.polymarket.us/fees; gross empirically confirmed
+          2026-10-08: 1c on 90c buy and 89.9c sell]
+
+Settled legs: every registry pair's Kalshi leg settled in Nov 2026
+(the Nov 3 midterm election settled 11 politics legs Nov 4, AK last
+on Nov 18; the Oct FOMC legs settled Oct 28). A settled leg has an
+empty book, which used to print as the misleading error "kalshi book
+one-sided" and looked like a broken writer. check_pair now reads the
+market status first and reports a settled leg as a distinct CLOSED
+row (no error) — the 24h freshness guard in anomaly_screen.py only
+counts rows carrying edges, so a CLOSED row neither overwrites the
+pair's last good row nor counts as a failed run. The screen can only
+FLAG again once the registry holds live pairs (S-067 refresh).
 
 No mids anywhere in the trigger math — you cross the spread or you have
 nothing (Gemini Pro review 2026-10-08).
@@ -33,8 +55,9 @@ import sys
 import time
 import urllib.parse
 import urllib.request
-from datetime import datetime, timezone
+from datetime import date, datetime, timezone
 from pathlib import Path
+from zoneinfo import ZoneInfo
 
 BASE = Path(__file__).resolve().parent
 sys.path.insert(0, str(BASE))
@@ -47,12 +70,47 @@ JOURNAL = BASE / "results" / "pmus_pairs.jsonl"
 GW = "https://gateway.polymarket.us"
 FLAG_CENTS = 5.0
 NOTE_CENTS = 2.0
+ET = ZoneInfo("America/New_York")
+
+# PMUS taker-fee regime (Polymarket US email 2026-11-20, 15:41 PT):
+# 70% of the taker fee rebated on every API trade on straights,
+# 2026-11-21 00:01 ET through 2026-12-31; Polymarket intends to extend
+# based on performance. Standard (gross) coefficient 0.0695 for all API
+# trades; net coefficient 0.0695 * (1 - 0.70) = 0.02085. The window is
+# decided from the calendar date (ET) — never a manual flag — so the
+# screen falls back to gross fees automatically if the window lapses
+# without an extension. Kalshi's 0.07 (live_trade.taker_fee_cents) is
+# unchanged.
+PMUS_FEE_GROSS_COEF = 0.0695
+PMUS_FEE_NET_COEF = 0.02085
+PMUS_REBATE_START = date(2026, 11, 21)  # ET
+PMUS_REBATE_END = date(2026, 12, 31)    # ET, inclusive
+
 
+def pmus_fee_coefficient(when=None):
+    """PMUS taker-fee coefficient for a date/datetime (default: now).
+
+    Net 0.02085 inside the 2026-11-21..2026-12-31 rebate window (ET
+    calendar dates), gross 0.0695 outside it. A naive datetime is read
+    as ET wall time; an aware one is converted to ET first."""
+    if when is None:
+        d = datetime.now(ET).date()
+    elif isinstance(when, datetime):
+        d = when.astimezone(ET).date() if when.tzinfo is not None else when.date()
+    else:
+        d = when
+    return PMUS_FEE_NET_COEF if PMUS_REBATE_START <= d <= PMUS_REBATE_END else PMUS_FEE_GROSS_COEF
 
-def pmus_fee_cents(price_dollars):
-    """PMUS taker fee per share, ceil'd to the cent (min 1c in practice)."""
+
+def pmus_fee_cents(price_dollars, when=None):
+    """PMUS taker fee per share, ceil'd to the cent (min 1c in practice).
+
+    `when` (date/datetime, default now) selects the net vs gross
+    coefficient via pmus_fee_coefficient; callers that omit it get
+    the fee for today. Signature kept backward-compatible: existing
+    callers (pair_trade.py, pair_watch.py) pass one positional arg."""
     p = price_dollars
-    return max(1, math.ceil(0.0695 * p * (1 - p) * 100))
+    return max(1, math.ceil(pmus_fee_coefficient(when) * p * (1 - p) * 100))
 
 
 def _fetch_json(url, retries=5):
@@ -101,6 +159,21 @@ def pmus_bbo(slug):
 
 def check_pair(kc, pair):
     t = pair["kalshi_ticker"]
+    # Settled first: a finalized/closed leg has an empty book, which
+    # reads as "one-sided" below and looks like a broken writer. A
+    # CLOSED row is not an error — it is the pair's terminal state
+    # (see module docstring; anomaly_screen's 24h freshness guard
+    # only counts rows carrying edges).
+    try:
+        mkt = kc.get_market(t).get("market", {})
+    except Exception as e:
+        return {"pair": pair["name"], "error": f"kalshi market: {e}"}
+    status = mkt.get("status")
+    if status != "active":
+        return {"pair": pair["name"], "status": "closed",
+                "kalshi_status": status,
+                "kalshi_result": mkt.get("result"),
+                "kalshi_ticker": t}
     try:
         yb_k, ya_k, _, _ = top_of_book(kc, t)
     except Exception as e:
@@ -140,6 +213,7 @@ def check_pair(kc, pair):
 
     return {
         "pair": pair["name"],
+        "pmus_fee_coef": pmus_fee_coefficient(),
         "kalshi": {"ticker": t, "yes_bid": yb_k, "yes_ask": ya_k},
         "pmus": {"yes_slug": pair["pmus_yes_slug"],
                  "yes_bid": bid_p, "yes_ask": ask_p,
@@ -149,7 +223,46 @@ def check_pair(kc, pair):
     }
 
 
-def main():
+def selftest():
+    """Unit check for the net-vs-gross fee date logic (no network).
+
+    In-window dates (2026-11-21..2026-12-31 ET) must use the net
+    coefficient 0.02085; dates outside it must use gross 0.0695.
+    p=0.5 separates them: net ceil(0.02085*25)=1c, gross ceil(0.0695*25)=2c.
+    """
+    failures = []
+
+    def check(label, got, want):
+        if got != want:
+            failures.append(f"{label}: got {got!r}, want {want!r}")
+
+    check("coef 2026-11-21", pmus_fee_coefficient(date(2026, 11, 21)), 0.02085)
+    check("coef 2026-12-31", pmus_fee_coefficient(date(2026, 12, 31)), 0.02085)
+    check("coef 2026-11-20", pmus_fee_coefficient(date(2026, 11, 20)), 0.0695)
+    check("coef 2027-01-01", pmus_fee_coefficient(date(2027, 1, 1)), 0.0695)
+    check("coef aware dt 2026-11-21 00:30 ET",
+          pmus_fee_coefficient(datetime(2026, 11, 21, 0, 30, tzinfo=ET)), 0.02085)
+    check("coef aware dt 2026-11-21 04:30 UTC (= 2026-11-20 23:30 ET)",
+          pmus_fee_coefficient(datetime(2026, 11, 21, 4, 30, tzinfo=timezone.utc)), 0.0695)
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
+    print("SELFTEST PASS: net 0.02085 in-window (2026-11-21..2026-12-31 ET), "
+          "gross 0.0695 outside; fee floor 1c holds")
+    return 0
+
+
+def main(argv=None):
+    if argv and "--selftest" in argv:
+        return selftest()
     if not PAIRS_FILE.exists():
         sys.exit(f"no pairs file at {PAIRS_FILE}")
     pairs = json.loads(PAIRS_FILE.read_text())
@@ -168,6 +281,10 @@ def main():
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
@@ -178,4 +295,4 @@ def main():
 
 
 if __name__ == "__main__":
-    sys.exit(main())
+    sys.exit(main(sys.argv[1:]))

```
```


## Review

### 1. BLOCKERs

1. **`check_pair` silently classifies API failures, schema changes, pre-open markets, and halts as terminal `"closed"` rows, plus unguarded `None` dereference** (`scanner/pmus_pairs.py`, lines 167–176):
   ```python
       try:
           mkt = kc.get_market(t).get("market", {})
       except Exception as e:
           return {"pair": pair["name"], "error": f"kalshi market: {e}"}
       status = mkt.get("status")
       if status != "active":
           return {"pair": pair["name"], "status": "closed",
                   "kalshi_status": status,
                   "kalshi_result": mkt.get("result"),
                   "kalshi_ticker": t}
   ```
   - **Unhandled exception**: If `kc.get_market(t)` returns `{"market": None}`, `mkt` is `None` (`.get("market", {})` only substitutes `{}` when the key is missing) and `mkt.get("status")` raises `AttributeError` outside `try/except`, aborting the scan loop for all remaining pairs.
   - **Silent monitoring blindness**: If `kc.get_market(t)` returns `{}` or an error dict without raising (`status is None`), if Kalshi aligns `market.status` with its `"open"` query filter, or if a market is `"initialized"` (pre-open) or `"inactive"`/`"paused"` (maintenance or live trading halt), `status != "active"` emits `"status": "closed"` (`"pair exhausted"`) with **no `"error"` key**. Per the docstring, `"closed"` rows do not count as failed runs in `anomaly_screen.py`, so an API/schema issue silently marks live pairs `"closed"` with zero alerts.
   - **Fix**: Put `mkt = kc.get_market(t).get("market") or {}` inside `try`; return `"status": "closed"` only when `status in {"closed", "determined", "finalized", "settled"}`; return `{"pair": pair["name"], "error": f"kalshi status: {status!r}"}` for any other non-`"active"` value.

2. **`pmus_fee_cents` applies the `"on straights"` rebate unconditionally across all markets and mutates the fee helper shared with `pair_trade.py`** (`scanner/pmus_pairs.py`, lines 18–23, 76, 105–113):
   ```python
   # 70% of the taker fee rebated on every API trade on straights,
   # 2026-11-21 00:01 ET through 2026-12-31
   ...
   def pmus_fee_cents(price_dollars, when=None):
       ...
       return max(1, math.ceil(pmus_fee_coefficient(when) * p * (1 - p) * 100))
   ```
   - **Unchecked market eligibility**: The quoted promo applies to `"API trades on straights"`, whereas this registry has held politics and FOMC pairs (and `S-067` may add futures/macro/politics). `pmus_fee_cents` has no market-type check or per-pair flag; on any non-eligible market with `p in (0.175, 0.825)`, it returns `1c` instead of `2c`, overstating edge by `1c/share` in both the scanner and `pair_trade.py`.
   - **Upfront cash debit vs. lagged rebate on the money path**: PMUS still debits the **gross** fee (`2c/share` near 50c) at execution and pays the 70% rebate weekly on Thursdays. Mutating `pmus_fee_cents` in place silently changes `pair_trade.py`: if `pair_trade.py` uses `pmus_fee_cents` for available-cash sizing (risking PMUS leg rejection for insufficient funds *after* the Kalshi leg fills) or post-fill fee reconciliation, `1c` vs. `2c` breaks live execution. Keep gross fee as the execution default or expose a distinct `pmus_net_fee_cents` / explicit flag.

3. **Off-by-one minute at rebate window start (`00:00 ET` vs. `00:01 ET`)** (`scanner/pmus_pairs.py`, lines 18, 77, 86, 95–100):
   ```python
   PMUS_REBATE_START = date(2026, 11, 21)  # ET
   ...
   return PMUS_FEE_NET_COEF if PMUS_REBATE_START <= d <= PMUS_REBATE_END else PMUS_FEE_GROSS_COEF
   ```
   - The promo starts `2026-11-21 00:01 ET`. During `2026-11-21 00:00:00..00:00:59 ET` — the exact minute a `:00` cron job runs — `d == date(2026, 11, 21)` returns `0.02085` (`1c` fee) while PMUS is still charging `2c` with zero rebate, overstating edge by `1c/share`. Compare an aware `datetime` against `datetime(2026, 11, 21, 0, 1, tzinfo=ET)`.

---

### 2. MINORs

1. **Naive `datetime` silently interpreted as ET wall time** (`pmus_fee_coefficient`, line 99: `when.astimezone(ET).date() if when.tzinfo is not None else when.date()`): On UTC servers, naive datetimes (e.g. `datetime.utcnow()`) are UTC, shifting the `2026-12-31` cutoff 5 hours early (`19:00 ET`). Raise `ValueError` on naive `datetime` instead of guessing.
2. **Midnight boundary tear in `check_pair`** (line 216: `"pmus_fee_coef": pmus_fee_coefficient()`): `pmus_fee_cents()` reads `datetime.now(ET)` while computing `dir_A` and `dir_B`, and `check_pair` calls `pmus_fee_coefficient()` again when building the output dict. Across the window transition, the logged `"pmus_fee_coef"` can disagree with the fee used in the edges. Capture `now` (or `coef`) once per `check_pair`.
3. **Extra Kalshi HTTP round-trip on every active pair**: Calling `kc.get_market(t)` before `top_of_book(kc, t)` doubles Kalshi requests per scan and widens leg-quote skew between Kalshi and `pmus_bbo` (unless catching halted markets with resting orders is explicitly intended).

---

### 2b. PONYTAIL pass

1. **Unused `when` polymorphism (`None | date | naive datetime | aware datetime`) across `pmus_fee_coefficient` and `pmus_fee_cents`** (lines 58, 84–113):
   - Zero production callers pass `when`; the 3-way type dispatch exists only to feed `selftest()`.
   - Collapse lines 84–103 into 5 lines taking only an optional aware `datetime` (also fixing the `00:01 ET` start boundary and dropping the `date` import):
     ```python
     def pmus_fee_coefficient(now=None):
         t = now or datetime.now(ET)
         if datetime(2026, 11, 21, 0, 1, tzinfo=ET) <= t < datetime(2027, 1, 1, tzinfo=ET):
             return 0.02085
         return 0.0695
     ```
2. **Embedded 38-line `selftest()` runner and `--selftest` CLI plumbing** (lines 226–265, 298):
   - Custom assertion framework (`failures`, `check()`, `argv` parsing in `main`) inside a production scanner to test a date range and `math.ceil`.
   - Delete `selftest()` and `argv` plumbing (~42 lines); move 6 lines of `assert` into a `pytest` test file.

---

### 3. Cannot judge from the diff alone

1. **`pair_trade.py` and `pair_watch.py`**: Missing how they use `pmus_fee_cents` — whether strictly for net-edge signal gating, or also for upfront PMUS cash/buying-power checks, order sizing, and fill-fee reconciliation.
2. **2026-11-20 PMUS email / fee docs**: Missing PMUS's exact definition of `"straights"` (all single-leg non-parlay binary markets vs. sports straight markets only, excluding politics/FOMC/futures) and whether `through 2026-12-31` ends at `23:59:59 ET` or `23:59:59 UTC`.
3. **Consumers of `results/pmus_pairs.jsonl` (`anomaly_screen.py`, `pair_watch.py`, dashboards)**: `"status": "closed"` adds a third JSONL row shape with neither `"error"` nor `"dir_A_buyK_buyNotP"`/`"kalshi"`/`"pmus"`. Cannot verify whether any reader assumes `"error" not in row` implies edge keys exist (`KeyError`), or whether `anomaly_screen.py`'s 24h freshness guard fires an alert when *all* rows in a 24h window are `"closed"` and zero rows carry edges.

VERDICT: BLOCKER

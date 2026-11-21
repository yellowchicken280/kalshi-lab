# Code review — pmus-pairs-fee-settled-final (2026-11-21)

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
diff --git a/scanner/learnings.md b/scanner/learnings.md
index 5abb771..b086ae2 100644
--- a/scanner/learnings.md
+++ b/scanner/learnings.md
@@ -384,3 +384,5 @@ lesson, and what it constrains going forward.*
 - **Friday 5-day-ladder slot (2026-11-20, Method):** the Friday 17:00 ET event slot is occupied by the 5-day ladder — KXBTCD-26NOV2017 has 50 markets, $500 steps, closes 2026-11-20T22:00Z; the non-Friday daily ladders have 80 markets, $250 steps (Nov 12/18/19 settled events confirmed), and the fine-step daily ladder on a Friday is the NOON close KXBTCD-26NOV2012 (188 markets, $100 steps). ETH is the same shape: KXETHD-26NOV2017 is 50 markets, $40 steps (same step as the daily ETH ladder), and the noon-close KXETHD-26NOV2012 is 200 markets, $5 steps. The daily-fit driver fits whatever {today}17 lists, so on a Friday the "daily" fit is a coarse-grid fit on the 5-day ladder's legs (H-089's Nov 20 sigma $1,225 is that fit). Constrains: check the market count and step size before fitting a daily ladder — a Friday daily read on $500-step legs is a coarse-grid fit, not the daily ladder; fit the noon-close ladder for the fine-step Friday read, and label the 5-day-ladder fit as such in the row.
 
 - **S-063 tape: the lag has flow behind it (2026-11-20, Method):** the first Kalshi trade-tape pull (Nov 18 FOMC minutes, ±30min around 14:00 ET) shows the Dec H25 leg traded 38 times in the window and Jan H25 7 times — the Dec leg DID trade through the release, so the print-response "lag" is a price fact with flow behind it, not quote withdrawal. Constrains: a quote lag with 38 trades in the window is a price fact, not an execution artifact — check the tape before calling a lag untradeable, and the next tape pull should record the size at the ask in the window (the executability question for H-096's gated forward leg), not just the trade count. The tape endpoint is /markets/trades?ticker=..&min_ts=..&max_ts=.. (epoch seconds; the /markets/{ticker}/trades path form 404s — the S-052 lesson).
+
+- **PMUS 70% taker-fee rebate regime + the exhausted pair registry (2026-11-20, Pricing/Method):** Polymarket US rebates 70% of the taker fee on API trades on straights, Nov 21–Dec 31 2026 (email Nov 20; intends to extend; rebates weekly Thursdays, moving to daily) — net PMUS taker coefficient 0.02085 vs Kalshi 0.07, reversing the Oct 11 finding that PMUS taker was NOT cheaper. The pair screen's fee floor drops roughly a third (the Kalshi leg still pays 0.07), so the FLAG bar (≥5c net, unchanged) now recomputes on cheaper inputs — but a cheaper fee is not an edge: the Oct 29-30 edges (−7c to −2c gross) would have been roughly −5c to 0c net, still no FLAG. Constrains: a fee-regime change is recorded as a regime (dates + net coefficient + date-decided code, S-069), not as a manual flag, and the screen must print the coefficient it used (`pmus_fee_coef` on every row) so a lapsed window can never silently pass as net. H-050 stays REJECTED — its verdict was on maker-rebate quoting economics (adverse selection swamping the ~0.3c maker rebate on liquid control books), not on this taker-fee regime, so the rebate does not revive it; a fresh PMUS-fee test is a new hypothesis for the daily job, not a resurrection. Second lesson, same run: the "stale writer" (12/13 pairs "kalshi book one-sided" since Nov 4) was not a writer bug at all — every registry pair's Kalshi leg had SETTLED (Nov 3 election settled 11 politics legs Nov 4, AK last Nov 18; Oct FOMC legs Oct 28), and a settled market's book is legitimately empty. The fix is a status check before the orderbook read so a settled pair prints CLOSED, not an error — an error string that really means "market resolved" will be misdiagnosed as broken infrastructure for as long as it keeps printing. A screen with zero live pairs reports "no live pairs," not a failure.
diff --git a/scanner/pmus_pairs.py b/scanner/pmus_pairs.py
index b6c398f..82a4da2 100644
--- a/scanner/pmus_pairs.py
+++ b/scanner/pmus_pairs.py
@@ -13,8 +13,41 @@ edge_cents = 100 - (leg1 + leg2 + fee_K + fee_P).
 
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
+status, or a live market whose book is empty stays an error, so an
+API/schema problem can never silently mark a live pair closed. A
+book with one side populated is reported one-sided directly, with
+no status read. A CLOSED row
+carries no edges, so the 24h freshness guard in anomaly_screen.py
+neither counts it as a good row nor as a failed run. The screen can
+only FLAG again once the registry holds live pairs (S-067 refresh).
+The status read costs one extra Kalshi call, but only on the
+one-sided path — live pairs cost nothing extra.
 
 No mids anywhere in the trigger math — you cross the spread or you have
 nothing (Gemini Pro review 2026-10-08).
@@ -33,8 +66,9 @@ import sys
 import time
 import urllib.parse
 import urllib.request
-from datetime import datetime, timezone
+from datetime import date, datetime, timedelta, timezone
 from pathlib import Path
+from zoneinfo import ZoneInfo
 
 BASE = Path(__file__).resolve().parent
 sys.path.insert(0, str(BASE))
@@ -47,12 +81,67 @@ JOURNAL = BASE / "results" / "pmus_pairs.jsonl"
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
@@ -101,11 +190,39 @@ def pmus_bbo(slug):
 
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
+                status = mkt.get("status")
+                result = mkt.get("result")
+            except Exception as e:
+                return {"pair": pair["name"], "error": f"kalshi market: {e}"}
+            if status in ("closed", "settled", "finalized", "determined"):
+                return {"pair": pair["name"], "status": "closed",
+                        "kalshi_status": status,
+                        "kalshi_result": result,
+                        "kalshi_ticker": t}
+            if status != "active":
+                return {"pair": pair["name"],
+                        "error": f"kalshi status: {status!r}"}
+            return {"pair": pair["name"], "error": "kalshi book empty"}
         return {"pair": pair["name"], "error": "kalshi book one-sided"}
     try:
         bid_p, ask_p = pmus_bbo(pair["pmus_yes_slug"])
@@ -129,17 +246,24 @@ def check_pair(kc, pair):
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
+        return {"pair": pair["name"], "error": f"edge math: {e}"}
 
     return {
         "pair": pair["name"],
+        "pmus_fee_coef": pmus_fee_coefficient(now),
         "kalshi": {"ticker": t, "yes_bid": yb_k, "yes_ask": ya_k},
         "pmus": {"yes_slug": pair["pmus_yes_slug"],
                  "yes_bid": bid_p, "yes_ask": ask_p,
@@ -149,7 +273,75 @@ def check_pair(kc, pair):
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
+    check("fee p=0.0 floor (ceil(0)=0 -> 1c)", pmus_fee_cents(0.0, date(2026, 11, 21)), 1)
+    check("fee p=1.0 floor (ceil(0)=0 -> 1c)", pmus_fee_cents(1.0, date(2026, 11, 21)), 1)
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
+    if argv == ["--selftest"]:
+        return selftest()
+    if argv:
+        sys.exit(f"unknown args: {argv} (only --selftest is supported)")
     if not PAIRS_FILE.exists():
         sys.exit(f"no pairs file at {PAIRS_FILE}")
     pairs = json.loads(PAIRS_FILE.read_text())
@@ -168,6 +360,10 @@ def main():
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
@@ -178,4 +374,4 @@ def main():
 
 
 if __name__ == "__main__":
-    sys.exit(main())
+    sys.exit(main(sys.argv[1:]))
diff --git a/scanner/theses.md b/scanner/theses.md
index 53a5b5b..e93d069 100644
--- a/scanner/theses.md
+++ b/scanner/theses.md
@@ -323,6 +323,7 @@ T-003 guard) — an arming bullet must not use that word.
 ## T-003 — Kalshi↔Polymarket politics pairs
 - **Status:** research (auto-arm on FLAG, Vinny 2026-10-29: arming is autonomous, not Vinny-only; never leg alone, paired harness only)
 - **Note 2026-10-29 (judged, not armed):** evaluated Oct 29-30 against its own bar (executable edge >=5c full-size, >=3c probationary net at execution with the conditions in Entry trigger, both sides quotable, resolution equivalent). Latest pair rows Oct 29 22:15 PT show edges -7c to -2c, no FLAG and no NOTE, consistent with weeks of no FLAG and with the literature note that retail cross-venue arb is fee-negative (fee floor 2-3.5c > natural spreads). So T-003 is NOT armed because it fails its own bar, not because permission is missing. Screen continues, and on a future FLAG >=5c with settlement equivalence confirmed and the paired harness, it arms autonomously under the normal gates, without asking Vinny. If no FLAG appears, it stays research, it is not killed for being quiet.
+- **Note 2026-11-20 (fee regime + registry exhausted):** (1) PMUS taker fee regime changed: Polymarket US rebates 70% of the taker fee on API trades on straights, Nov 21–Dec 31 2026 (email Nov 20; intends to extend) — net PMUS taker coefficient 0.02085 vs Kalshi 0.07, so PMUS taker is now ~70% cheaper than Kalshi's, reversing the Oct 11 finding. `pmus_pairs.py` picks net vs gross from the date (ET), never a manual flag; rows carry `pmus_fee_coef`. The FLAG bar is UNCHANGED at >=5c net and the probationary bar at >=3c net — but both now recompute with net fees, so the fee floor drops roughly a third (Kalshi leg still pays 0.07). The Oct 29-30 edges (-7c to -2c gross) would have been roughly -5c to 0c net: still no FLAG. (2) The registry is EXHAUSTED, not broken: all 13 pairs' Kalshi legs settled (Nov 3 election settled 11 politics legs Nov 4, AK last Nov 18; Oct FOMC legs Oct 28), so the screen prints CLOSED, not "kalshi book one-sided" (writer fix Nov 20 — status check before the orderbook read; the 24h freshness guard still only counts rows carrying edges). The screen cannot FLAG again until S-067 refreshes the registry with live, settlement-equivalent pairs. H-050 stays REJECTED — its verdict was on maker quoting economics, not this taker-fee regime.
 - **Hypothesis:** the same political event priced on Kalshi and Polymarket can
   diverge beyond resolution-language differences; Polymarket is the deeper
   book, Kalshi the thinner one.
@@ -336,7 +337,9 @@ T-003 guard) — an arming bullet must not use that word.
   dir A = buy X on Kalshi @ yes_ask + buy not-X on PMUS @ comp ask;
   dir B = buy X on PMUS @ ask + buy not-X on Kalshi @ (100 − yes_bid);
   edge = 100 − legs − fees. Fees: Kalshi ceil(0.07·p·(1−p)), PMUS
-  ceil(0.0695·p·(1−p)) per contract/share — near-identical; PMUS maker
+  ceil(coef·p·(1−p)) with coef 0.02085 net inside the Nov 21–Dec 31
+  2026 70%-rebate window, 0.0695 gross outside it (date-decided in
+  pmus_pairs.py; S-069) — PMUS maker
   rebate is −0.0125·p·(1−p) (paid to rest). Paper log:
   results/pmus_pairs.jsonl; FLAG ≥ 5¢, NOTE ≥ 2¢. Runs inside the 2h watch.
 - **Entry trigger:** executable edge ≥ 5¢ on a verified pair, both sides

```


## Review

### 1. BLOCKERs
None.

### 2. MINORs
1. **In-window `pmus_fee_cents` is identically `1c` for all `p in [0, 1]`; doc math (`-7c to -2c` -> `-5c to 0c`) is off by 1c, and 1-share ceil hides the rebate at tail prices:**
   - `scanner/pmus_pairs.py`:
     ```python
     return max(1, math.ceil(pmus_fee_coefficient(when) * p * (1 - p) * 100))
     ```
   - `scanner/learnings.md` / `scanner/theses.md`:
     ```markdown
     the Oct 29-30 edges (−7c to −2c gross) would have been roughly −5c to 0c net
     ```
   - Because `0.02085 * p * (1 - p) * 100 <= 0.52125` for all `p in [0, 1]`, `pmus_fee_cents` now returns `1` everywhere in-window. Gross `0.0695 * p * (1 - p) * 100 <= 1.7375` returned `2` for `p in (0.175, 0.825)` and `1` outside it. Thus `pmus_fee_cents` drops by **at most 1c** (shifting `-7c to -2c` to at best `-6c to -1c`, never `-5c to 0c`), and drops by **0c** whenever the PMUS leg is `<=17c` or `>=83c` — even though on a 100-share clip at `p = 0.15`, the actual PMUS fee per share drops from `0.89c` gross to `0.27c` net (a ~0.7c conservative bias against flagging tail-price pairs).

2. **Comments/docs contradict the code on when `kc.get_market` runs:**
   - `scanner/learnings.md` and `scanner/theses.md` both state `"status check before the orderbook read"`, whereas `check_pair` calls `top_of_book(kc, t)` first and only calls `kc.get_market(t)` afterward.
   - `scanner/pmus_pairs.py` docstring states `"When the book comes back one-sided, check_pair now reads the market status"` / `"only on the one-sided path"`, whereas line 210 (`if yb_k is None and ya_k is None:`) only queries status when **both** sides are `None` (a one-sided book skips the status call).

### 2b. PONYTAIL pass
1. **Speculative `date` polymorphism in `pmus_fee_coefficient` (`scanner/pmus_pairs.py` lines 69, 104–130):**
   - Zero production callers pass a `date` (`check_pair` passes `datetime.now(ET)`; `pair_trade.py` and `pair_watch.py` omit `when`). Supporting `date` exists only for `selftest()`, introduces an artificial `00:00`–`00:01 ET` discrepancy on `2026-11-21` between `date` and `datetime`, and manually checks `when.tzinfo is None or when.tzinfo.utcoffset(when) is None` instead of calling stdlib `when.utcoffset() is None` (and stdlib `<`/`<=` on aware `datetime`s already compares UTC instants across timezones without `.astimezone(ET)`).
   - Simpler alternative: drop `date` and `timedelta` imports, delete `PMUS_REBATE_START_DATE` and `PMUS_REBATE_END_DATE`, and collapse lines 104–130 (27 lines) into 7 lines:
     ```python
     def pmus_fee_coefficient(when=None):
         if when is None:
             when = datetime.now(ET)
         elif not isinstance(when, datetime) or when.utcoffset() is None:
             raise ValueError(f"pmus_fee_coefficient: expected aware datetime, got {when!r}")
         return PMUS_FEE_NET_COEF if PMUS_REBATE_START <= when < PMUS_REBATE_END else PMUS_FEE_GROSS_COEF
     ```

2. **Re-implemented test framework inside production module (`scanner/pmus_pairs.py` lines 276–345):**
   - 70 lines (`selftest`, custom `check` / `check_raises` helpers, `argv` plumbing in `main`) inside `pmus_pairs.py` re-implement stdlib `unittest` / `pytest` to test one range comparison and one formula.
   - Simpler alternative: move unit tests to the test suite under `pytest`/`unittest` (removing `selftest` and `argv` handling from `pmus_pairs.py`), or if `--selftest` is a required repo convention, replace `failures`/`check`/`check_raises` with ~10 plain `assert` statements (collapsing lines 276–340 from 65 lines to ~15).

3. **Triplicated narrative comments in `scanner/pmus_pairs.py` (lines 16–50, 86–99, 201–209):**
   - The Nov 2026 election settlement postmortem and rebate email details are repeated three times inside `pmus_pairs.py` on top of `learnings.md` and `theses.md`, doubling the file size (181 -> 377 lines) and already drifting out of sync with the code (MINOR 2). Collapse to one brief comment at `PMUS_REBATE_START` and one line at the empty-book check.

### 3. Cannot judge from the diff alone
1. **Consumers of `results/pmus_pairs.jsonl` (`anomaly_screen.py`, `pair_watch.py`, etc.) and hidden lines 348–359 of `main()`:** `check_pair` introduces a third row shape (`{"status": "closed", ...}`) with neither `"error"` nor `"dir_A_buyK_buyNotP"`/`"dir_B_buyP_buyNotK"`. Any reader filtering with `if "error" not in r:` (as `main()` itself previously did) will hit `KeyError: 'dir_A_buyK_buyNotP'`. Also cannot verify how `anomaly_screen.py`'s 24h freshness guard behaves when 100% of rows are `"closed"`.
2. **`pair_trade.py` and `pair_watch.py` (money path):**
   - Cannot confirm both pass dollar prices in `[0, 1]` (not cents) or handle the newly added `ValueError` in `pmus_fee_cents`.
   - Cannot confirm that no post-fill reconciliation or cash-drift kill switch compares immediate PMUS cash balance against `pmus_fee_cents`-netted P&L (PMUS debits gross `0.0695` at fill and pays the 70% rebate days later).
3. **`kc.get_market(t)` return shape:** Line 212 (`kc.get_market(t).get("market") or {}`) assumes `KalshiClient.get_market` returns the raw `{"market": {...}}` envelope rather than an already-unwrapped market dict (if unwrapped, `status` evaluates to `None` and reports `kalshi status: None` instead of `CLOSED`).

VERDICT: MINOR

# Code review — pair-trade-harness-v5-fix4-codereview (2026-11-22)

- model: gemini-4-carbon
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
--- pair_trade_v5_fix3.py	2026-11-22 06:52:03.468797903 +0000
+++ /home/hatch/workspace/kalshi/scanner/pair_trade.py	2026-11-22 06:51:37.504797401 +0000
@@ -1222,14 +1222,15 @@
     pid = (f"{pair['name']}|dir{plan['direction']}|{count}x|{run_id}")
 
     def _safe_journal(fn, *args, **kwargs):
-        """Run a terminal journal write that must never crash the
-        return (abort / manual / post-fill paths). A disk failure
-        still warns loudly on stderr — a silently missing row on a
-        live fill would be worse than the crash it replaces — but
-        the outcome print and the (ok, status) return always happen.
-        Pre-capital writes (plan / dry-preflight) deliberately do
-        NOT use this: a broken audit trail before any capital
-        commits fails loud instead of trading blind."""
+        """Run a journal write that must never crash the trade path
+        (abort / manual / any write after leg 1 has filled, and all
+        post-fill terminal writes). A disk failure still warns
+        loudly on stderr — a silently missing row on a live fill
+        would be worse than the crash it replaces — but the outcome
+        print and the (ok, status) return always happen. Pre-capital
+        writes (plan / dry-preflight) deliberately do NOT use this:
+        a broken audit trail before any capital commits fails loud
+        instead of trading blind."""
         try:
             fn(*args, **kwargs)
         except OSError as e:
@@ -1238,6 +1239,9 @@
                   f"be missing from the journal", file=sys.stderr)
 
     def abort(stage, reason):
+        # Print FIRST, like manual(): a journal-write failure must
+        # never suppress the outcome line.
+        print(f"PAIR ABORTED [{stage}]: {reason}")
         _safe_journal(journal_pair, {"etype": "abort", "pair_id": pid,
                                      "stage": stage, "reason": reason})
         # executed_count=0: aborts happen before any placement (or
@@ -1247,7 +1251,6 @@
         _safe_journal(_live_note_fields, pair, plan, count,
                       f"aborted:{stage}", live, {"reason": reason},
                       executed_count=0, run_id=run_id)
-        print(f"PAIR ABORTED [{stage}]: {reason}")
         return False, "aborted"
 
     def manual(reason):
@@ -1404,12 +1407,13 @@
         return manual(f"leg 1 ambiguous ({reason}) with 0 fill: order may "
                       f"be resting GTC unfilled -- MANUAL CHECK REQUIRED")
     if ambig:
-        journal_pair({"etype": "note", "pair_id": pid,
-                      "note": f"leg 1 placement ambiguous ({reason}) but "
-                              f"positions show {pmus_filled:g} filled; "
-                              f"proceeding"})
-    journal_pair({"etype": "leg1_fill", "pair_id": pid,
-                  "filled_qty": round(pmus_filled, 4)})
+        _safe_journal(journal_pair, {"etype": "note", "pair_id": pid,
+                                     "note": f"leg 1 placement ambiguous "
+                                             f"({reason}) but positions "
+                                             f"show {pmus_filled:g} filled; "
+                                             f"proceeding"})
+    _safe_journal(journal_pair, {"etype": "leg1_fill", "pair_id": pid,
+                                 "filled_qty": round(pmus_filled, 4)})
 
     # Scale leg 2 to the VERIFIED leg-1 fill. Never over-hedge.
     # Floor (not round): consistent with unwind_pmus; +1e-9 recovers
@@ -1428,8 +1432,10 @@
                f"{pl['slug']} and invisible to position limits -- verify "
                f"and cancel manually")
         print(msg)
-        journal_pair({"etype": "leg2_scaled", "pair_id": pid,
-                      "from": count, "to": leg2_count, "note": msg})
+        _safe_journal(journal_pair, {"etype": "leg2_scaled",
+                                     "pair_id": pid,
+                                     "from": count, "to": leg2_count,
+                                     "note": msg})
 
     # ---- leg 2: Kalshi ----
     def _place_leg2(price_c):
@@ -1454,25 +1460,30 @@
             c, kl["ticker"], plan["direction"], leg2_count,
             pl["price_c"])
         if edge_now is not None and edge_now >= RETRY_MIN_EDGE_C:
-            journal_pair({"etype": "retry", "pair_id": pid,
-                          "stage": "leg2", "reason": reason2,
-                          "fresh_price_c": fresh_px,
-                          "fresh_edge_c": edge_now,
-                          "note": "leg-2 refusal: re-attempting once "
-                                  "at the fresh executable price"})
+            _safe_journal(journal_pair, {"etype": "retry", "pair_id": pid,
+                                         "stage": "leg2", "reason": reason2,
+                                         "fresh_price_c": fresh_px,
+                                         "fresh_edge_c": edge_now,
+                                         "note": "leg-2 refusal: "
+                                                 "re-attempting once at the "
+                                                 "fresh executable price"})
             kl = dict(kl, price_c=fresh_px)
             plan = dict(plan, kalshi_leg=kl, edge_c=edge_now)
             ok2, ambig2, reason2 = _place_leg2(fresh_px)
         else:
-            journal_pair({"etype": "retry_declined", "pair_id": pid,
-                          "stage": "leg2", "reason": reason2,
-                          "fresh_edge_c": edge_now,
-                          "note": "leg-2 refusal: no retryable Kalshi "
-                                  "leg-2 price/depth at size, or fresh "
-                                  f"edge below {RETRY_MIN_EDGE_C}c — "
-                                  "unwinding leg 1"})
-    journal_pair({"etype": "leg2", "pair_id": pid, "venue": "kalshi",
-                  "ok": ok2, "ambiguous": ambig2, "reason": reason2})
+            _safe_journal(journal_pair, {"etype": "retry_declined",
+                                         "pair_id": pid, "stage": "leg2",
+                                         "reason": reason2,
+                                         "fresh_edge_c": edge_now,
+                                         "note": "leg-2 refusal: no retryable "
+                                                 "Kalshi leg-2 price/depth at "
+                                                 "size, or fresh edge below "
+                                                 f"{RETRY_MIN_EDGE_C}c — "
+                                                 "unwinding leg 1"})
+    _safe_journal(journal_pair, {"etype": "leg2", "pair_id": pid,
+                                 "venue": "kalshi",
+                                 "ok": ok2, "ambiguous": ambig2,
+                                 "reason": reason2})
     # Unified completion: whatever happened on leg 2 (clean, refused,
     # ambiguous), verify what Kalshi actually shows via poll, then tidy
     # any unhedged PMUS excess. End state is fully hedged, fully unwound,
@@ -1487,9 +1498,11 @@
     if err:
         return manual(f"leg 2 fill unverifiable ({reason2}): {err}")
     if ambig2 and signed >= leg2_count - 0.01:
-        journal_pair({"etype": "note", "pair_id": pid,
-                      "note": f"leg 2 placement ambiguous ({reason2}) but "
-                              f"positions show {signed:g} filled; pair stands"})
+        _safe_journal(journal_pair, {"etype": "note", "pair_id": pid,
+                                     "note": f"leg 2 placement ambiguous "
+                                             f"({reason2}) but positions "
+                                             f"show {signed:g} filled; pair "
+                                             f"stands"})
     # Re-read PMUS fresh: a GTC remainder may have filled during leg 2,
     # so never unwind a stale quantity.
     pmus_now, err = _read_or_abort(
@@ -1507,17 +1520,19 @@
                f"shares may be resting GTC on {pl['slug']} -- verify and "
                f"cancel manually")
         print(msg)
-        journal_pair({"etype": "resting_remainder_risk", "pair_id": pid,
-                      "note": msg})
+        _safe_journal(journal_pair, {"etype": "resting_remainder_risk",
+                                     "pair_id": pid, "note": msg})
     # Note: kalshi.place() auto-cancels resting marketable orders, so a
     # shortfall normally means partial fill (remainder canceled). If the
     # auto-cancel failed, a Kalshi remainder may be resting; the journal
     # flags it for verification.
     if signed < leg2_count - 0.01:
-        journal_pair({"etype": "note", "pair_id": pid,
-                      "note": f"kalshi leg filled {signed:g} of {leg2_count}; "
-                              f"place() auto-cancels resting orders -- "
-                              f"verify no Kalshi remainder is live"})
+        _safe_journal(journal_pair, {"etype": "note", "pair_id": pid,
+                                     "note": f"kalshi leg filled {signed:g} "
+                                             f"of {leg2_count}; place() "
+                                             f"auto-cancels resting orders -- "
+                                             f"verify no Kalshi remainder is "
+                                             f"live"})
     if excess <= -0.5:
         # Kalshi shows more fill than PMUS: lag, concurrent change, or
         # sign error. Do not declare complete with unhedged Kalshi.
@@ -1539,6 +1554,10 @@
             outcome = ("aborted:leg2-failed-partial-fill"
                        if excess >= 0.01
                        else "aborted:leg2-failed-no-fill")
+            # Print FIRST, like manual(): the outcome line must
+            # appear even if a journal write fails oddly.
+            print(f"PAIR ABORTED: leg 2 failed, leg-1 fill {excess:g}x "
+                  f"(< 1 share, not unwindable); 0x hedged")
             _safe_journal(journal_pair, {"etype": "abort", "pair_id": pid,
                                          "stage": "leg2",
                                          "reason": f"leg 2 failed; leg-1 "
@@ -1553,8 +1572,6 @@
                                                      f"{excess:g}x unhedged "
                                                      f"(< 1 share, "
                                                      f"no action)"})
-            print(f"PAIR ABORTED: leg 2 failed, leg-1 fill {excess:g}x "
-                  f"(< 1 share, not unwindable); 0x hedged")
             _safe_journal(_live_note_fields, pair, plan, count, outcome,
                           live, executed_count=0, run_id=run_id,
                           extra_fees_c=pmus_fee_cents(
@@ -1562,6 +1579,7 @@
             return False, "aborted"
         # Fractional dust < 0.5 share is not unwindable (orders are
         # whole shares); noted, not acted on.
+        print(f"PAIR COMPLETE: {pid} ({signed:g}x hedged)")
         if excess >= 0.01:
             _safe_journal(journal_pair, {"etype": "note", "pair_id": pid,
                                          "note": f"fractional residual "
@@ -1574,7 +1592,6 @@
                                      "leg2_count": leg2_count,
                                      "leg2_filled": round(signed, 4),
                                      "pmus_excess": round(excess, 4)})
-        print(f"PAIR COMPLETE: {pid} ({signed:g}x hedged)")
         _safe_journal(_live_note_fields, pair, plan, count, "complete",
                       live,
                       {"leg2_filled": round(signed, 4),
@@ -1586,9 +1603,10 @@
     # Floor, not round, everywhere: banker's rounding (round(2.5) == 2)
     # would under-count a fill and misstate the fee basis.
     uw_ok, uw_reason, uw_px, uw_qty = unwind_pmus(pl["slug"], excess)
-    journal_pair({"etype": "unwind_done" if uw_ok else "UNWIND_FAILED",
-                  "pair_id": pid, "ok": uw_ok, "reason": uw_reason,
-                  "unwound_qty": uw_qty if uw_ok else 0})
+    _safe_journal(journal_pair,
+                  {"etype": "unwind_done" if uw_ok else "UNWIND_FAILED",
+                   "pair_id": pid, "ok": uw_ok, "reason": uw_reason,
+                   "unwound_qty": uw_qty if uw_ok else 0})
     if not uw_ok:
         return manual(f"unhedged {excess:g}x on {pl['slug']}: {uw_reason}")
     # Fees actually paid on the unwound part: the leg-1 PMUS buy fees
@@ -1601,12 +1619,12 @@
     # 0x hedged (leg 2 failed entirely) is an abort, not a
     # "complete-after-unwind" — the pair never hedged.
     if signed < 0.5:
+        print("PAIR ABORTED: leg 2 failed, leg 1 unwound; 0x hedged")
         _safe_journal(journal_pair, {"etype": "abort", "pair_id": pid,
                                      "stage": "leg2",
                                      "reason": "leg 2 failed; leg 1 "
                                                "unwound, 0x hedged",
                                      "pmus_excess": round(excess, 4)})
-        print("PAIR ABORTED: leg 2 failed, leg 1 unwound; 0x hedged")
         _safe_journal(_live_note_fields, pair, plan, count,
                       "aborted:leg2-failed-unwound", live,
                       {"unwound_qty": uw_qty,
@@ -1617,6 +1635,8 @@
     # The unwind sells whole shares only: a fractional remainder
     # (excess - unwound_qty) stays unhedged as dust — logged, and
     # the print names the whole shares actually unwound.
+    print(f"PAIR TIDY: unwound {uw_qty}x PMUS excess, "
+          f"{signed:g}x remain hedged")
     _residual = excess - uw_qty
     if _residual >= 0.01:
         _safe_journal(journal_pair, {"etype": "note", "pair_id": pid,
@@ -1624,8 +1644,6 @@
                                              f"{_residual:g}x unhedged "
                                              f"after unwind (< 1 share, "
                                              f"no action)"})
-    print(f"PAIR TIDY: unwound {uw_qty}x PMUS excess, "
-          f"{signed:g}x remain hedged")
     _safe_journal(_live_note_fields, pair, plan, count,
                   "complete-after-unwind", live,
                   {"leg2_filled": round(signed, 4),

```


## Review

1. BLOCKERs:
None.

2. MINORs:
None.

2b. PONYTAIL pass:
- **Verbose call-site repetition (`_safe_journal(journal_pair, ...)`).** Defining `def safe_jp(row): _safe_journal(journal_pair, row)` inside the outer function avoids wrapping 15+ call sites in `_safe_journal(journal_pair, ...)` and drops ~20 lines of multi-line indentation churn from this diff.

3. Missing context:
- **Lines ~1350–1406 (between leg 1 placement and `if ambig:`):** Cannot verify if there is a raw `journal_pair({"etype": "leg1", ...})` call immediately after leg-1 order placement. If leg 1 filled (or is resting/ambiguous) and that journal write is NOT wrapped in `_safe_journal`, a disk `OSError` there will crash before polling/hedging/unwinding, violating the invariant stated in the new docstring ("any write after leg 1 has filled").
- **`journal_pair` and `_live_note_fields` implementations:** `_safe_journal` only catches `OSError`. Notice the new comment at line 1558 says *"even if a journal write fails oddly"*. If either helper can raise non-`OSError` exceptions (e.g., `TypeError` in `json.dumps` on an unexpected type, or SQLite `DatabaseError` which inherits from `Exception`, not `OSError`), `_safe_journal` will not catch it—meaning mid-trade calls after leg 1 fills would still crash before leg 2 / unwind.

VERDICT: MINOR

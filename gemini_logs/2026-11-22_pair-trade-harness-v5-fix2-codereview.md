# Code review — pair-trade-harness-v5-fix2-codereview (2026-11-22)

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
--- pair_trade_v5_fix1.py	2026-11-22 06:42:02.954786309 +0000
+++ /home/hatch/workspace/kalshi/scanner/pair_trade.py	2026-11-22 06:41:35.382785776 +0000
@@ -128,10 +128,6 @@
 RETRY_MIN_EDGE_C = 2.0
 MAX_PAIR_PREMIUM_CENTS = 1000  # pair-level sanity: total premium <= $10
 
-# One nonce per process run, stamped into every pair_id so repeated
-# runs of the same pair/direction/size never collide in the journal.
-_RUN_ID = uuid.uuid4().hex[:8]
-
 
 def _px(v):
     """Sanitized price: a finite number in (0, 100), else None.
@@ -232,6 +228,15 @@
     return v.lower() if v else None
 
 
+def _slug_norm(s):
+    """Normalized PMUS slug for identity matching (strip + lower),
+    or None when absent/blank/non-string. Slugs are case-insensitive
+    identifiers: a REJECTED row differing only by case must still
+    supersede the VERIFIED row."""
+    v = _norm_str(s)
+    return v.lower() if v else None
+
+
 def _slugs_conflict(a, b):
     """True when two rows' PMUS slugs prove they are different pairs.
 
@@ -240,13 +245,15 @@
     promotion-schema single slug) must equal one of the other row's
     slugs when that row carries any — a candidate naming a third
     contract must not merge its status/verdict onto the registry
-    row's slugs. Slugs are normalized, so a whitespace-only slug
-    counts as absent, never as evidence. A row carrying no slugs at
-    all never conflicts on slugs (it matches on ticker/name alone).
+    row's slugs. Slugs are normalized (strip + lower), so a
+    whitespace-only slug counts as absent, never as evidence, and
+    case differences never block a supersession. A row carrying no
+    slugs at all never conflicts on slugs (it matches on
+    ticker/name alone).
     """
-    sa = {k: _norm_str(a.get(k)) for k in
+    sa = {k: _slug_norm(a.get(k)) for k in
           ("pmus_slug", "pmus_yes_slug", "pmus_no_slug")}
-    sb = {k: _norm_str(b.get(k)) for k in
+    sb = {k: _slug_norm(b.get(k)) for k in
           ("pmus_slug", "pmus_yes_slug", "pmus_no_slug")}
     for key in ("pmus_slug", "pmus_yes_slug", "pmus_no_slug"):
         va, vb = sa[key], sb[key]
@@ -313,10 +320,7 @@
         if isinstance(v, str) and not v.strip():
             continue
         merged[k] = v
-    if "settlement_equivalence" in new \
-            and _norm_str(new.get("settlement_equivalence")) is None:
-        merged.pop("settlement_equivalence", None)
-    elif wording_changed \
+    if ("settlement_equivalence" in new or wording_changed) \
             and _norm_str(new.get("settlement_equivalence")) is None:
         merged.pop("settlement_equivalence", None)
     return merged
@@ -480,7 +484,16 @@
     # Divergence / non-equivalence wording anywhere fails closed —
     # compiled once here because the dict-supersession check below
     # scans pool records with the same pattern before step (c)
-    # scans the dict's own text.
+    # scans the dict's own text. `diverg\w*` is deliberately broad
+    # (divergence / diverge / diverges / diverged / divergent):
+    # the documented invariant is that ANY divergence wording fails
+    # closed, and a bare `divergent`-only pattern let a "material
+    # divergence on recount" note PASS. Fail-closed direction: a
+    # rules text that legitimately uses the word fails verify with
+    # an explicit reason (a missed trade, not a bad one). Checked
+    # 2026-11-22: no pair record in pmus_pairs.json or
+    # pair_candidates.jsonl contains any diverg* word, so the
+    # widening changes no verdict on current data.
     neg = re.compile(r"\b(diverg\w*|non[\s\-]?equivalent"
                      r"|inequivalent|not\s+\w+\s+equivalent"
                      r"|not\s+equivalent|never\s+equivalent"
@@ -1024,7 +1037,7 @@
 
 def _live_note_fields(pair, plan, count, outcome, live, extra=None,
                       fee_count=None, extra_fees_c=0.0,
-                      executed_count=None, run_id=None):
+                      executed_count=None, *, run_id):
     """Structured fields for a live-journal note row (price, size,
     fees per leg, net edge at execution), mirrored into the shared
     live journal (results/live_trades.jsonl, existing schema) as a
@@ -1058,8 +1071,8 @@
     the leg-1 PMUS buy fees on unwound shares plus the unwind sell
     fees — so unwound trades never hide fees paid.
     `run_id` is the per-attempt nonce (execute_pair mints one per
-    call); it defaults to the per-process _RUN_ID. Fees use
-    today's regime (the live trade date)."""
+    call, required — there is no process-wide fallback).
+    Fees use today's regime (the live trade date)."""
     kl, pl = plan["kalshi_leg"], plan["pmus_leg"]
     fc = fee_count if fee_count is not None else count
     if not isinstance(fc, (int, float)) or isinstance(fc, bool) or fc < 1:
@@ -1079,7 +1092,7 @@
     fees_total = round((k_fee + p_fee) * executed + extra_fees_c, 2)
     row = {
         "pair_id": f"{pair['name']}|dir{plan['direction']}|{count}x"
-                   f"|{run_id or _RUN_ID}",
+                   f"|{run_id}",
         "pair": pair["name"], "direction": plan["direction"],
         "outcome": outcome,
         "kalshi_leg": {"ticker": kl["ticker"], "side": kl["side"],
@@ -1554,16 +1567,27 @@
             journal_pair({"etype": "note", "pair_id": pid,
                           "note": f"fractional residual {excess:g}x "
                                   f"unhedged (< 1 share, no action)"})
-        journal_pair({"etype": "complete", "pair_id": pid,
-                      "leg2_count": leg2_count,
-                      "leg2_filled": round(signed, 4),
-                      "pmus_excess": round(excess, 4)})
+        # Post-fill terminal writes never crash the return (same
+        # OSError guard as abort()/manual()): both legs have filled
+        # live, so the outcome is printed and returned even if a
+        # journal write fails.
+        try:
+            journal_pair({"etype": "complete", "pair_id": pid,
+                          "leg2_count": leg2_count,
+                          "leg2_filled": round(signed, 4),
+                          "pmus_excess": round(excess, 4)})
+        except OSError:
+            pass
         print(f"PAIR COMPLETE: {pid} ({signed:g}x hedged)")
-        _live_note_fields(pair, plan, count, "complete", live,
-                          {"leg2_filled": round(signed, 4),
-                           "hedged_qty": round(signed, 4)},
-                          fee_count=max(1, int(math.floor(signed + 1e-9))),
-                          run_id=run_id)
+        try:
+            _live_note_fields(pair, plan, count, "complete", live,
+                              {"leg2_filled": round(signed, 4),
+                               "hedged_qty": round(signed, 4)},
+                              fee_count=max(1, int(math.floor(
+                                  signed + 1e-9))),
+                              run_id=run_id)
+        except OSError:
+            pass
         return True, "complete"
     # Unwind the unhedged PMUS excess (keeps the hedged `signed` shares).
     # Floor, not round, everywhere: banker's rounding (round(2.5) == 2)
@@ -1584,34 +1608,49 @@
     # 0x hedged (leg 2 failed entirely) is an abort, not a
     # "complete-after-unwind" — the pair never hedged.
     if signed < 0.5:
-        journal_pair({"etype": "abort", "pair_id": pid, "stage": "leg2",
-                      "reason": "leg 2 failed; leg 1 unwound, 0x hedged",
-                      "pmus_excess": round(excess, 4)})
+        try:
+            journal_pair({"etype": "abort", "pair_id": pid, "stage": "leg2",
+                          "reason": "leg 2 failed; leg 1 unwound, "
+                                    "0x hedged",
+                          "pmus_excess": round(excess, 4)})
+        except OSError:
+            pass
         print("PAIR ABORTED: leg 2 failed, leg 1 unwound; 0x hedged")
-        _live_note_fields(pair, plan, count,
-                          "aborted:leg2-failed-unwound", live,
-                          {"unwound_qty": uw_qty,
-                           "unwind_price_c": uw_px},
-                          executed_count=0, run_id=run_id,
-                          extra_fees_c=_uw_fees)
+        try:
+            _live_note_fields(pair, plan, count,
+                              "aborted:leg2-failed-unwound", live,
+                              {"unwound_qty": uw_qty,
+                               "unwind_price_c": uw_px},
+                              executed_count=0, run_id=run_id,
+                              extra_fees_c=_uw_fees)
+        except OSError:
+            pass
         return False, "aborted"
     # The unwind sells whole shares only: a fractional remainder
     # (excess - unwound_qty) stays unhedged as dust — logged, and
     # the print names the whole shares actually unwound.
     _residual = excess - uw_qty
     if _residual >= 0.01:
-        journal_pair({"etype": "note", "pair_id": pid,
-                      "note": f"fractional residual {_residual:g}x "
-                              f"unhedged after unwind (< 1 share, "
-                              f"no action)"})
+        try:
+            journal_pair({"etype": "note", "pair_id": pid,
+                          "note": f"fractional residual {_residual:g}x "
+                                  f"unhedged after unwind (< 1 share, "
+                                  f"no action)"})
+        except OSError:
+            pass
     print(f"PAIR TIDY: unwound {uw_qty}x PMUS excess, "
           f"{signed:g}x remain hedged")
-    _live_note_fields(pair, plan, count, "complete-after-unwind", live,
-                      {"leg2_filled": round(signed, 4),
-                       "unwound_qty": uw_qty,
-                       "unwind_price_c": uw_px},
-                      fee_count=max(1, int(math.floor(signed + 1e-9))),
-                      run_id=run_id, extra_fees_c=_uw_fees)
+    try:
+        _live_note_fields(pair, plan, count, "complete-after-unwind",
+                          live,
+                          {"leg2_filled": round(signed, 4),
+                           "unwound_qty": uw_qty,
+                           "unwind_price_c": uw_px},
+                          fee_count=max(1, int(math.floor(
+                              signed + 1e-9))),
+                          run_id=run_id, extra_fees_c=_uw_fees)
+    except OSError:
+        pass
     return True, "complete-after-unwind"
 
 
@@ -1625,7 +1664,9 @@
     expected execution price (the order itself is limited 1c under
     it, so the fill takes the best available price, normally the
     bid); returning the limit price would misstate the journaled
-    unwind price and its price-dependent fee by a tick. Returns
+    unwind price and its price-dependent fee by a tick. (For an
+    unwind larger than the top-of-book bid size the fill may sweep
+    toward the limit, so px is an estimate, not a receipt.) Returns
     (False, reason, None, 0) otherwise: partial unwinds,
     unverifiable unwinds, and refusals all need eyes, never a
     silent ok.
@@ -2118,6 +2159,15 @@
           _same_identity(_reg_row, {"kalshi_ticker": "KX-SYNTH",
                                     "pmus_yes_slug": "   ",
                                     "status": "REJECTED"}))
+    # Slugs are case-insensitive: a REJECTED row differing only by
+    # case must still match and supersede the VERIFIED row.
+    check("_same_identity: slug case does not block a match",
+          _same_identity(_reg_row, {"kalshi_ticker": "KX-SYNTH",
+                                    "pmus_slug": "PY"}))
+    check("_same_identity: uppercase yes_slug matches lowercase",
+          _same_identity(_reg_row, {"kalshi_ticker": "KX-SYNTH",
+                                    "pmus_yes_slug": "PY",
+                                    "pmus_no_slug": "PN"}))
     # _merge_records: a stale EQUIVALENT verdict does not survive a
     # wording change that fails to re-assert it.
     _m_old = {"resolution": "Kalshi: X. PMUS: X. Equivalent.",

```


## Review

**BLOCKERs**
None.

**MINORs**
1. **Missed `OSError` guard on post-fill fractional residual note (lines 1567–1569)**
   ```python
   journal_pair({"etype": "note", "pair_id": pid,
                 "note": f"fractional residual {excess:g}x "
                         f"unhedged (< 1 share, no action)"})
   ```
   Every other post-fill `journal_pair(...)` and `_live_note_fields(...)` call in this block (including the identical fractional residual note after unwind at lines 1634–1640) was wrapped in `try ... except OSError: pass` so a disk/journal error after live fills cannot crash `execute_pair` before returning `"complete"`. If this unguarded write raises `OSError`, the function still crashes after both legs have filled live, contradicting the comment right below it.

2. **Silent journal write failure** (lines 1579–1580, 1589–1590, 1616–1617, 1626–1627, 1639–1640, 1652–1653): `except OSError: pass` silently drops journal failures on live trades. Printing a warning to stderr/stdout preserves the non-crashing return while alerting the operator that `live_trades.jsonl` / pair journal missed a live fill or unwind.

**PONYTAIL pass**
1. **Duplicate helper `_slug_norm` (lines 231–237)**
   ```python
   def _slug_norm(s):
       ...
       v = _norm_str(s)
       return v.lower() if v else None
   ```
   Lines 227–228 directly above already end with the exact same two lines (`return v.lower() if v else None` — likely `_name_norm` or `_ticker_norm`). Either reuse that existing helper in `_slugs_conflict`, or inline `(s.strip().lower() or None) if isinstance(s, str) else None` directly in the two 1-line dict comprehensions at lines 254–257 instead of adding a single-callsite function.

2. **6× repeated `try ... except OSError: pass` boilerplate (lines 1574–1653)**
   Instead of wrapping 6 individual calls across 40 lines (and missing the 7th at line 1567), catch `OSError` inside `journal_pair` / `_live_note_fields` (or a tiny `_safe_journal(fn, *a, **kw)` helper), keeping the execution flow flat and making missed guards impossible.

**Cannot judge from diff alone**
1. **All callers of `_live_note_fields` and `uuid` import**: `run_id` was changed from optional (`run_id=None`) to required keyword-only (`*, run_id`), and `_RUN_ID` was deleted. Cannot verify from the diff that every call site in the file/repo passes `run_id=...` (including tests or `abort()`/`manual()` helpers), nor whether `import uuid` is now unused if `execute_pair` doesn't use it.
2. **Other slug consumers**: `_slugs_conflict` now lowercases slugs, so `_merge_records` may merge two rows with differently-cased slugs. Cannot see if downstream PMUS API calls are case-sensitive on slug strings or if `_merge_records` could overwrite a valid lowercase slug with an uppercase one from a candidate row.

VERDICT: MINOR

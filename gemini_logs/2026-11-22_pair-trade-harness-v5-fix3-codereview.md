# Code review — pair-trade-harness-v5-fix3-codereview (2026-11-22)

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
--- pair_trade_v5_fix2.py	2026-11-22 06:49:31.690251211 +0000
+++ /home/hatch/workspace/kalshi/scanner/pair_trade.py	2026-11-22 06:49:07.985794515 +0000
@@ -228,15 +228,6 @@
     return v.lower() if v else None
 
 
-def _slug_norm(s):
-    """Normalized PMUS slug for identity matching (strip + lower),
-    or None when absent/blank/non-string. Slugs are case-insensitive
-    identifiers: a REJECTED row differing only by case must still
-    supersede the VERIFIED row."""
-    v = _norm_str(s)
-    return v.lower() if v else None
-
-
 def _slugs_conflict(a, b):
     """True when two rows' PMUS slugs prove they are different pairs.
 
@@ -245,15 +236,15 @@
     promotion-schema single slug) must equal one of the other row's
     slugs when that row carries any — a candidate naming a third
     contract must not merge its status/verdict onto the registry
-    row's slugs. Slugs are normalized (strip + lower), so a
-    whitespace-only slug counts as absent, never as evidence, and
-    case differences never block a supersession. A row carrying no
-    slugs at all never conflicts on slugs (it matches on
+    row's slugs. Slugs normalize like names (strip + lower via
+    _norm_name): a whitespace-only slug counts as absent, never as
+    evidence, and case differences never block a supersession. A row
+    carrying no slugs at all never conflicts on slugs (it matches on
     ticker/name alone).
     """
-    sa = {k: _slug_norm(a.get(k)) for k in
+    sa = {k: _norm_name(a.get(k)) for k in
           ("pmus_slug", "pmus_yes_slug", "pmus_no_slug")}
-    sb = {k: _slug_norm(b.get(k)) for k in
+    sb = {k: _norm_name(b.get(k)) for k in
           ("pmus_slug", "pmus_yes_slug", "pmus_no_slug")}
     for key in ("pmus_slug", "pmus_yes_slug", "pmus_no_slug"):
         va, vb = sa[key], sb[key]
@@ -1230,22 +1221,32 @@
     run_id = uuid.uuid4().hex[:8]
     pid = (f"{pair['name']}|dir{plan['direction']}|{count}x|{run_id}")
 
-    def abort(stage, reason):
+    def _safe_journal(fn, *args, **kwargs):
+        """Run a terminal journal write that must never crash the
+        return (abort / manual / post-fill paths). A disk failure
+        still warns loudly on stderr — a silently missing row on a
+        live fill would be worse than the crash it replaces — but
+        the outcome print and the (ok, status) return always happen.
+        Pre-capital writes (plan / dry-preflight) deliberately do
+        NOT use this: a broken audit trail before any capital
+        commits fails loud instead of trading blind."""
         try:
-            journal_pair({"etype": "abort", "pair_id": pid,
-                          "stage": stage, "reason": reason})
-        except OSError:
-            pass
+            fn(*args, **kwargs)
+        except OSError as e:
+            print(f"WARNING: journal write failed "
+                  f"({type(e).__name__}: {e}) — a live-trade row may "
+                  f"be missing from the journal", file=sys.stderr)
+
+    def abort(stage, reason):
+        _safe_journal(journal_pair, {"etype": "abort", "pair_id": pid,
+                                     "stage": stage, "reason": reason})
         # executed_count=0: aborts happen before any placement (or
         # with no fill), so no fees were paid on this attempt. The
         # per-pair fee/edge basis stays at the plan count, so the
         # row's fees_c_per_pair and net_edge_c still agree.
-        try:
-            _live_note_fields(pair, plan, count, f"aborted:{stage}",
-                              live, {"reason": reason},
-                              executed_count=0, run_id=run_id)
-        except OSError:
-            pass
+        _safe_journal(_live_note_fields, pair, plan, count,
+                      f"aborted:{stage}", live, {"reason": reason},
+                      executed_count=0, run_id=run_id)
         print(f"PAIR ABORTED [{stage}]: {reason}")
         return False, "aborted"
 
@@ -1253,21 +1254,15 @@
         # Print FIRST: a journal-write OSError must never suppress
         # the operator alert.
         print(f"MANUAL INTERVENTION REQUIRED: {reason}")
-        try:
-            journal_pair({"etype": "UNWIND_FAILED", "pair_id": pid,
-                          "reason": reason})
-        except OSError:
-            pass
+        _safe_journal(journal_pair, {"etype": "UNWIND_FAILED",
+                                     "pair_id": pid, "reason": reason})
         # executed_count=0: a manual case is unverifiable by
         # definition, so no fee total is claimed — the pair journal
         # holds the ambiguity, not a made-up number.
-        try:
-            _live_note_fields(pair, plan, count,
-                              "MANUAL_INTERVENTION", live,
-                              {"reason": reason}, executed_count=0,
-                              run_id=run_id)
-        except OSError:
-            pass
+        _safe_journal(_live_note_fields, pair, plan, count,
+                      "MANUAL_INTERVENTION", live,
+                      {"reason": reason}, executed_count=0,
+                      run_id=run_id)
         return False, "manual"
 
     journal_pair({"etype": "plan", "pair_id": pid,
@@ -1544,50 +1539,48 @@
             outcome = ("aborted:leg2-failed-partial-fill"
                        if excess >= 0.01
                        else "aborted:leg2-failed-no-fill")
-            journal_pair({"etype": "abort", "pair_id": pid,
-                          "stage": "leg2",
-                          "reason": f"leg 2 failed; leg-1 fill "
-                                    f"{excess:g}x (< 1 share, not "
-                                    f"unwindable as whole shares)",
-                          "pmus_excess": round(excess, 4)})
+            _safe_journal(journal_pair, {"etype": "abort", "pair_id": pid,
+                                         "stage": "leg2",
+                                         "reason": f"leg 2 failed; leg-1 "
+                                                   f"fill {excess:g}x (< 1 "
+                                                   f"share, not unwindable "
+                                                   f"as whole shares)",
+                                         "pmus_excess": round(excess, 4)})
             if excess >= 0.01:
-                journal_pair({"etype": "note", "pair_id": pid,
-                              "note": f"fractional residual {excess:g}x "
-                                      f"unhedged (< 1 share, no action)"})
+                _safe_journal(journal_pair, {"etype": "note",
+                                             "pair_id": pid,
+                                             "note": f"fractional residual "
+                                                     f"{excess:g}x unhedged "
+                                                     f"(< 1 share, "
+                                                     f"no action)"})
             print(f"PAIR ABORTED: leg 2 failed, leg-1 fill {excess:g}x "
                   f"(< 1 share, not unwindable); 0x hedged")
-            _live_note_fields(pair, plan, count, outcome, live,
-                              executed_count=0, run_id=run_id,
-                              extra_fees_c=pmus_fee_cents(
-                                  pl["price_c"] / 100) * excess)
+            _safe_journal(_live_note_fields, pair, plan, count, outcome,
+                          live, executed_count=0, run_id=run_id,
+                          extra_fees_c=pmus_fee_cents(
+                              pl["price_c"] / 100) * excess)
             return False, "aborted"
         # Fractional dust < 0.5 share is not unwindable (orders are
         # whole shares); noted, not acted on.
         if excess >= 0.01:
-            journal_pair({"etype": "note", "pair_id": pid,
-                          "note": f"fractional residual {excess:g}x "
-                                  f"unhedged (< 1 share, no action)"})
-        # Post-fill terminal writes never crash the return (same
-        # OSError guard as abort()/manual()): both legs have filled
-        # live, so the outcome is printed and returned even if a
-        # journal write fails.
-        try:
-            journal_pair({"etype": "complete", "pair_id": pid,
-                          "leg2_count": leg2_count,
-                          "leg2_filled": round(signed, 4),
-                          "pmus_excess": round(excess, 4)})
-        except OSError:
-            pass
+            _safe_journal(journal_pair, {"etype": "note", "pair_id": pid,
+                                         "note": f"fractional residual "
+                                                 f"{excess:g}x unhedged "
+                                                 f"(< 1 share, no action)"})
+        # Post-fill terminal writes use _safe_journal (never crash
+        # the return after fills, but warn loudly on failure).
+        _safe_journal(journal_pair, {"etype": "complete",
+                                     "pair_id": pid,
+                                     "leg2_count": leg2_count,
+                                     "leg2_filled": round(signed, 4),
+                                     "pmus_excess": round(excess, 4)})
         print(f"PAIR COMPLETE: {pid} ({signed:g}x hedged)")
-        try:
-            _live_note_fields(pair, plan, count, "complete", live,
-                              {"leg2_filled": round(signed, 4),
-                               "hedged_qty": round(signed, 4)},
-                              fee_count=max(1, int(math.floor(
-                                  signed + 1e-9))),
-                              run_id=run_id)
-        except OSError:
-            pass
+        _safe_journal(_live_note_fields, pair, plan, count, "complete",
+                      live,
+                      {"leg2_filled": round(signed, 4),
+                       "hedged_qty": round(signed, 4)},
+                      fee_count=max(1, int(math.floor(signed + 1e-9))),
+                      run_id=run_id)
         return True, "complete"
     # Unwind the unhedged PMUS excess (keeps the hedged `signed` shares).
     # Floor, not round, everywhere: banker's rounding (round(2.5) == 2)
@@ -1608,49 +1601,38 @@
     # 0x hedged (leg 2 failed entirely) is an abort, not a
     # "complete-after-unwind" — the pair never hedged.
     if signed < 0.5:
-        try:
-            journal_pair({"etype": "abort", "pair_id": pid, "stage": "leg2",
-                          "reason": "leg 2 failed; leg 1 unwound, "
-                                    "0x hedged",
-                          "pmus_excess": round(excess, 4)})
-        except OSError:
-            pass
+        _safe_journal(journal_pair, {"etype": "abort", "pair_id": pid,
+                                     "stage": "leg2",
+                                     "reason": "leg 2 failed; leg 1 "
+                                               "unwound, 0x hedged",
+                                     "pmus_excess": round(excess, 4)})
         print("PAIR ABORTED: leg 2 failed, leg 1 unwound; 0x hedged")
-        try:
-            _live_note_fields(pair, plan, count,
-                              "aborted:leg2-failed-unwound", live,
-                              {"unwound_qty": uw_qty,
-                               "unwind_price_c": uw_px},
-                              executed_count=0, run_id=run_id,
-                              extra_fees_c=_uw_fees)
-        except OSError:
-            pass
+        _safe_journal(_live_note_fields, pair, plan, count,
+                      "aborted:leg2-failed-unwound", live,
+                      {"unwound_qty": uw_qty,
+                       "unwind_price_c": uw_px},
+                      executed_count=0, run_id=run_id,
+                      extra_fees_c=_uw_fees)
         return False, "aborted"
     # The unwind sells whole shares only: a fractional remainder
     # (excess - unwound_qty) stays unhedged as dust — logged, and
     # the print names the whole shares actually unwound.
     _residual = excess - uw_qty
     if _residual >= 0.01:
-        try:
-            journal_pair({"etype": "note", "pair_id": pid,
-                          "note": f"fractional residual {_residual:g}x "
-                                  f"unhedged after unwind (< 1 share, "
-                                  f"no action)"})
-        except OSError:
-            pass
+        _safe_journal(journal_pair, {"etype": "note", "pair_id": pid,
+                                     "note": f"fractional residual "
+                                             f"{_residual:g}x unhedged "
+                                             f"after unwind (< 1 share, "
+                                             f"no action)"})
     print(f"PAIR TIDY: unwound {uw_qty}x PMUS excess, "
           f"{signed:g}x remain hedged")
-    try:
-        _live_note_fields(pair, plan, count, "complete-after-unwind",
-                          live,
-                          {"leg2_filled": round(signed, 4),
-                           "unwound_qty": uw_qty,
-                           "unwind_price_c": uw_px},
-                          fee_count=max(1, int(math.floor(
-                              signed + 1e-9))),
-                          run_id=run_id, extra_fees_c=_uw_fees)
-    except OSError:
-        pass
+    _safe_journal(_live_note_fields, pair, plan, count,
+                  "complete-after-unwind", live,
+                  {"leg2_filled": round(signed, 4),
+                   "unwound_qty": uw_qty,
+                   "unwind_price_c": uw_px},
+                  fee_count=max(1, int(math.floor(signed + 1e-9))),
+                  run_id=run_id, extra_fees_c=_uw_fees)
     return True, "complete-after-unwind"
 
 

```


## Review

### 1. BLOCKERs
None.

### 2. MINORs
* **Print/journal ordering inconsistency across terminal paths (`abort` / post-fill vs. `manual`)**:
  In `manual()`, `print(...)` happens *before* `_safe_journal(...)` with the explicit comment `# Print FIRST: a journal-write OSError must never suppress the operator alert`. In `abort()` (lines 1241–1250) and the post-fill paths (lines 1542–1562, 1572–1583, 1604–1615, 1622–1635), `_safe_journal(...)` runs *before* `print(f"PAIR ABORTED...")` / `print(f"PAIR COMPLETE...")`. If `journal_pair` or `_live_note_fields` raises a non-`OSError` (e.g., `TypeError` during `json.dumps` on a non-serializable value) or if `sys.stderr` itself raises an `OSError` inside `_safe_journal`'s `except` block (broken pipe / redirected full disk), the stdout outcome line is never printed. Printing stdout first (as `manual` does) makes all terminal paths equally resilient.

### 2b. PONYTAIL pass
None. Deleting the duplicate `_slug_norm` in favor of `_norm_name` and collapsing 11 repeated `try ... except OSError` blocks (plus 4 unguarded post-fill journal calls) into `_safe_journal` is a net reduction in code and bug surface.

### 3. Cannot judge from diff alone
* **`_norm_name` implementation**: Line 228 shows its final line (`return v.lower() if v else None`), which matches the deleted `_slug_norm`, UX/behavior is identical *provided* `_norm_name` doesn't do extra transformations above line 228 (e.g., collapsing internal whitespace, stripping punctuation, or unicode normalization that could alter slugs differently from `_norm_str`).
* **`sys` import**: `_safe_journal` references `sys.stderr` (line 1238); cannot verify from the hunk that `import sys` is present at module top-level.
* **Intermediate journal writes (lines 1266–1538)**: Any `journal_pair` calls *between* leg-1 order placement and line 1539 are outside the diff context; if those exist and are unguarded, an `OSError` mid-execution (after leg 1 fills, before leg 2 or unwind) would crash while holding live unhedged inventory.

VERDICT: MINOR

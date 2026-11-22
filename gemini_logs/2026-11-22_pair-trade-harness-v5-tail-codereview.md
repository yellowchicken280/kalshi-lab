# Code review — pair-trade-harness-v5-tail-codereview (2026-11-22)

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
@@ -396,10 +1306,45 @@ def execute_pair(pair, plan, count, live):
                       "from": count, "to": leg2_count, "note": msg})
 
     # ---- leg 2: Kalshi ----
-    ok2, ambig2, reason2 = _attempt(
-        "kalshi leg",
-        lambda: kalshi.place(c, kl["ticker"], kl["side"], kl["action"],
-                             leg2_count, kl["price_c"], THESIS, True, True))
+    def _place_leg2(price_c, n):
+        return _attempt(
+            "kalshi leg",
+            lambda: kalshi.place(c, kl["ticker"], kl["side"], kl["action"],
+                                 n, price_c, THESIS, True, True))
+
+    ok2, ambig2, reason2 = _place_leg2(kl["price_c"], leg2_count)
+    if not ok2 and not ambig2:
+        # Clean refusal of leg 2 with leg 1 filled (Nov 4 rule):
+        # retry ONCE at the fresh Kalshi leg-2 price in the SAME
+        # direction, gated by _fresh_kalshi_leg2 on the Kalshi leg
+        # alone (price + depth at size) and the recomputed pair edge
+        # (filled leg-1 price + fresh leg-2 price + fees) still
+        # clearing RETRY_MIN_EDGE_C. The fresh quote is a direct
+        # Kalshi top-of-book read — no PMUS calls while holding
+        # unhedged leg-1 exposure (a PMUS outage must not veto a
+        # Kalshi hedge). Otherwise fall through to the unified
+        # completion, which unwinds leg 1.
+        fresh_px, edge_now = _fresh_kalshi_leg2(
+            c, kl["ticker"], plan["direction"], leg2_count,
+            pl["price_c"])
+        if edge_now is not None and edge_now >= RETRY_MIN_EDGE_C:
+            journal_pair({"etype": "retry", "pair_id": pid,
+                          "stage": "leg2", "reason": reason2,
+                          "fresh_price_c": fresh_px,
+                          "fresh_edge_c": edge_now,
+                          "note": "leg-2 refusal: re-attempting once "
+                                  "at the fresh executable price"})
+            kl = dict(kl, price_c=fresh_px)
+            plan = dict(plan, kalshi_leg=kl, edge_c=edge_now)
+            ok2, ambig2, reason2 = _place_leg2(fresh_px, leg2_count)
+        else:
+            journal_pair({"etype": "retry_declined", "pair_id": pid,
+                          "stage": "leg2", "reason": reason2,
+                          "fresh_edge_c": edge_now,
+                          "note": "leg-2 refusal: no retryable Kalshi "
+                                  "leg-2 price/depth at size, or fresh "
+                                  f"edge below {RETRY_MIN_EDGE_C}c — "
+                                  "unwinding leg 1"})
     journal_pair({"etype": "leg2", "pair_id": pid, "venue": "kalshi",
                   "ok": ok2, "ambiguous": ambig2, "reason": reason2})
     # Unified completion: whatever happened on leg 2 (clean, refused,
@@ -454,8 +1399,39 @@ def execute_pair(pair, plan, count, live):
                       f"{signed:g} but PMUS shows "
                       f"{pmus_now - pmus_before:g} -- investigate")
     if excess < 0.5:
-        # Fully hedged (within rounding). Fractional dust < 0.5 share is
-        # not unwindable (orders are whole shares); noted, not acted on.
+        # Fully hedged (within rounding) OR leg 2 failed with a
+        # sub-whole-share leg-1 fill (signed < 0.5 with excess < 0.5
+        # means the PMUS fill itself is < 1.0 share — fractional
+        # dust, not unwindable as whole-share orders). Branch the
+        # outcome on signed: the leg-2-failed case must journal an
+        # abort, never "complete" — and must not claim "leg 1
+        # unwound" when no unwind ran. A non-zero fractional fill
+        # IS unhedged exposure with PMUS buy fees paid, so it is
+        # logged as a partial fill (never "no-fill") with its
+        # residual note and pmus_excess.
+        if signed < 0.5:
+            outcome = ("aborted:leg2-failed-partial-fill"
+                       if excess >= 0.01
+                       else "aborted:leg2-failed-no-fill")
+            journal_pair({"etype": "abort", "pair_id": pid,
+                          "stage": "leg2",
+                          "reason": f"leg 2 failed; leg-1 fill "
+                                    f"{excess:g}x (< 1 share, not "
+                                    f"unwindable as whole shares)",
+                          "pmus_excess": round(excess, 4)})
+            if excess >= 0.01:
+                journal_pair({"etype": "note", "pair_id": pid,
+                              "note": f"fractional residual {excess:g}x "
+                                      f"unhedged (< 1 share, no action)"})
+            print(f"PAIR ABORTED: leg 2 failed, leg-1 fill {excess:g}x "
+                  f"(< 1 share, not unwindable); 0x hedged")
+            _live_note_fields(pair, plan, count, outcome, live,
+                              fee_count=0,
+                              extra_fees_c=pmus_fee_cents(
+                                  pl["price_c"] / 100) * excess)
+            return False, "aborted"
+        # Fractional dust < 0.5 share is not unwindable (orders are
+        # whole shares); noted, not acted on.
         if excess >= 0.01:
             journal_pair({"etype": "note", "pair_id": pid,
                           "note": f"fractional residual {excess:g}x "
@@ -464,33 +1440,70 @@ def execute_pair(pair, plan, count, live):
                       "leg2_count": leg2_count,
                       "leg2_filled": round(signed, 4),
                       "pmus_excess": round(excess, 4)})
-        # BLOCKER 5: only report success when something is actually hedged.
-        if signed < 0.5:
-            print(f"PAIR ABORTED: leg 2 failed, leg 1 unwound; "
-                  f"0x hedged")
-            return False
         print(f"PAIR COMPLETE: {pid} ({signed:g}x hedged)")
-        return True
+        _live_note_fields(pair, plan, count, "complete", live,
+                          {"leg2_filled": round(signed, 4),
+                           "hedged_qty": round(signed, 4)},
+                          fee_count=max(1, int(math.floor(signed + 1e-9))))
+        return True, "complete"
     # Unwind the unhedged PMUS excess (keeps the hedged `signed` shares).
-    uw_ok, uw_reason = unwind_pmus(pl["slug"], excess)
+    # Floor, not round, everywhere: banker's rounding (round(2.5) == 2)
+    # would under-count a fill and misstate the fee basis.
+    uw_ok, uw_reason, uw_px, uw_qty = unwind_pmus(pl["slug"], excess)
     journal_pair({"etype": "unwind_done" if uw_ok else "UNWIND_FAILED",
                   "pair_id": pid, "ok": uw_ok, "reason": uw_reason,
-                  "unwound_qty": (int(math.floor(excess + 1e-9))
-                                   if uw_ok else 0)})
+                  "unwound_qty": uw_qty if uw_ok else 0})
     if not uw_ok:
         return manual(f"unhedged {excess:g}x on {pl['slug']}: {uw_reason}")
-    print(f"PAIR TIDY: unwound {excess:g}x PMUS excess, "
+    # Fees actually paid on the unwound part: the leg-1 PMUS buy fees
+    # on the excess shares (the per-pair figure covers only the
+    # hedged pairs) plus the unwind sell fees. Recorded on every
+    # post-unwind note so unwound trades never hide fees paid.
+    _uw_fees = (pmus_fee_cents(pl["price_c"] / 100) * excess
+                + pmus_fee_cents(uw_px / 100) * uw_qty)
+    # Branch on signed AFTER the unwind: a successful unwind with
+    # 0x hedged (leg 2 failed entirely) is an abort, not a
+    # "complete-after-unwind" — the pair never hedged.
+    if signed < 0.5:
+        journal_pair({"etype": "abort", "pair_id": pid, "stage": "leg2",
+                      "reason": "leg 2 failed; leg 1 unwound, 0x hedged",
+                      "pmus_excess": round(excess, 4)})
+        print("PAIR ABORTED: leg 2 failed, leg 1 unwound; 0x hedged")
+        _live_note_fields(pair, plan, count,
+                          "aborted:leg2-failed-unwound", live,
+                          {"unwound_qty": uw_qty,
+                           "unwind_price_c": uw_px},
+                          fee_count=0, extra_fees_c=_uw_fees)
+        return False, "aborted"
+    # The unwind sells whole shares only: a fractional remainder
+    # (excess - unwound_qty) stays unhedged as dust — logged, and
+    # the print names the whole shares actually unwound.
+    _residual = excess - uw_qty
+    if _residual >= 0.01:
+        journal_pair({"etype": "note", "pair_id": pid,
+                      "note": f"fractional residual {_residual:g}x "
+                              f"unhedged after unwind (< 1 share, "
+                              f"no action)"})
+    print(f"PAIR TIDY: unwound {uw_qty}x PMUS excess, "
           f"{signed:g}x remain hedged")
-    return signed >= 0.5
+    _live_note_fields(pair, plan, count, "complete-after-unwind", live,
+                      {"leg2_filled": round(signed, 4),
+                       "unwound_qty": uw_qty,
+                       "unwind_price_c": uw_px},
+                      fee_count=max(1, int(math.floor(signed + 1e-9))),
+                      extra_fees_c=_uw_fees)
+    return True, "complete-after-unwind"
 
 
 def unwind_pmus(slug, filled_qty):
     """Sell the filled PMUS qty back into the bid, marketable.
 
-    Returns (True, ...) only when the unwind verifiably reduced the
-    position by the full qty. Returns (False, reason) otherwise: partial
-    unwinds, unverifiable unwinds, and refusals all need eyes, never a
-    silent ok.
+    Returns (ok, reason, px, qty): (True, ...) only when the unwind
+    verifiably reduced the position by the full qty — px/qty are the
+    unwind price and whole-share qty, so the caller can journal the
+    unwind's fees. Returns (False, reason, None, 0) otherwise:
+    partial unwinds, unverifiable unwinds, and refusals all need
+    eyes, never a silent ok.
     """
     # Floor, not round: never attempt to sell more than held (an
     # over-size unwind would be rejected, leaving the leg open).
@@ -499,17 +1512,17 @@ def unwind_pmus(slug, filled_qty):
     if qty < 1:
         return False, (f"filled qty ~{filled_qty:g} < 1 share: the leg-1 "
                        f"order may be resting GTC unfilled (no PMUS cancel "
-                       f"command exists) -- MANUAL CHECK REQUIRED")
+                       f"command exists) -- MANUAL CHECK REQUIRED"), None, 0
     pos_before, err = _read_or_abort(
         "unwind pre-read", lambda: pmus_position(slug))
     if err:
-        return False, f"cannot verify position before unwind: {err}"
+        return False, f"cannot verify position before unwind: {err}", None, 0
     try:
         bid, _, _, _ = pmus.bbo(slug)
     except (Exception, SystemExit) as e:
-        return False, f"bbo read failed: {type(e).__name__}: {e}"
+        return False, f"bbo read failed: {type(e).__name__}: {e}", None, 0
     if bid is None:
-        return False, "no PMUS bid -- cannot unwind cleanly"
+        return False, "no PMUS bid -- cannot unwind cleanly", None, 0
     # Limit 1c under the observed bid: tolerates a 1-tick adverse move
     # between our read and the venue's marketability check. Execution
     # still takes the best available price; max(1, ...) keeps the price
@@ -520,7 +1533,7 @@ def unwind_pmus(slug, filled_qty):
         lambda: pmus.cmd_trade(slug, "sell", qty, px, THESIS, True, True,
                                verify_fill=False, strict_size=False))
     if not ok and not ambig:
-        return False, reason
+        return False, reason, None, 0
     # Verify the unwind actually reduced the position (also resolves
     # ambiguity). Poll: an ambiguous unwind skips cmd_trade's sleep.
     # A partial unwind is a failure: the remainder may be resting GTC.
@@ -528,15 +1541,17 @@ def unwind_pmus(slug, filled_qty):
         lambda: pos_before - pmus_position(slug), qty)
     if err:
         return False, (f"unwind {'placed' if ok else 'ambiguous'} but "
-                       f"unverifiable: {err} -- MANUAL CHECK REQUIRED")
+                       f"unverifiable: {err} -- MANUAL CHECK REQUIRED"), \
+            None, 0
     if reduced < qty - 0.01:
         return False, (f"partial unwind: reduced {reduced:g} of {qty} -- "
-                       f"remainder may be resting GTC, MANUAL CHECK REQUIRED")
-    return True, f"unwound {qty}x"
+                       f"remainder may be resting GTC, MANUAL CHECK "
+                       f"REQUIRED"), None, 0
+    return True, f"unwound {qty}x", px, qty
 
 
 
-def cmd_selftest():
+def cmd_selftest(_a=None):
     """Synthetic checks of pair logic: no network, no orders."""
     fails = []
 
@@ -545,12 +1560,30 @@ def cmd_selftest():
         if not cond:
             fails.append(name)
 
+    # The S-039-dependent checks below read the runtime dataset.
+    # In a clean checkout without it, point S39_FILE at a minimal
+    # fallback (Senate control DIVERGENT, matching the real
+    # dataset's verdict) so the suite still runs; restored at the
+    # end. The real file, when present, is used as-is.
+    _old_s39_self = S39_FILE
+    _s39_tmp = None
+    if not S39_FILE.exists():
+        import tempfile
+        _s39_tmp = Path(tempfile.mkdtemp(prefix="pair_trade_s39_"))
+        (_s39_tmp / "s39.json").write_text(json.dumps({
+            "pairs": [{"kalshi_ticker": "CONTROLS-2026-D",
+                       "verdict": "DIVERGENT",
+                       "divergence": "fallback (selftest fallback "
+                                     "dataset)"}]}))
+        globals()["S39_FILE"] = _s39_tmp / "s39.json"
+
     # direction mapping
     pair = {"name": "TEST", "kalshi_ticker": "KX",
             "pmus_yes_slug": "py", "pmus_no_slug": "pn"}
     edge = {"yb_k": 40, "ya_k": 42, "yb_sz": 100, "ya_sz": 100,
             "bid_p": 55, "ask_p": 57, "bid_no": 43, "ask_no": 44,
-            "edge_a": 8.0, "edge_b": 3.0, "fee_a": 2, "fee_b": 2}
+            "edge_a": 8.0, "edge_b": 3.0, "fee_a": 2, "fee_b": 2,
+            "dir_a_ok": True, "dir_b_ok": True}
     plan = plan_legs(pair, edge, 5)
     check("dir A chosen on higher edge", plan["direction"] == "A")
     check("A: kalshi buys YES @ ask",
@@ -598,44 +1631,897 @@ def cmd_selftest():
     check("leg2 floors 4.6 -> 4",
           int(math.floor(4.6 + 1e-9)) == 4)
 
+    # ---- verify_pair ----
+    equiv = {"name": "SYNTH", "kalshi_ticker": "KX-SYNTH",
+             "pmus_yes_slug": "py", "pmus_no_slug": "pn",
+             "status": "VERIFIED", "verified": "2026-11-21",
+             "resolution": "Kalshi: X happens. PMUS: X happens. "
+                           "Equivalent."}
+    v = verify_pair(equiv)
+    check("verify PASS on documented-equivalent record",
+          v["verdict"] == "PASS")
+    v_noeq = verify_pair(dict(equiv, resolution="Kalshi: X happens. "
+                              "PMUS: X happens."))
+    check("verify FAIL with no explicit equivalence verdict",
+          v_noeq["verdict"] == "FAIL"
+          and any("no explicit equivalence" in r
+                  for r in v_noeq["reasons"]))
+    v_div = verify_pair(dict(equiv, resolution="Kalshi: X happens. "
+                             "PMUS: X happens. Divergent fallback."))
+    check("verify FAIL when record states divergence",
+          v_div["verdict"] == "FAIL")
+    v_unver = verify_pair(dict(equiv, status="PROPOSED"))
+    check("verify FAIL when status is not VERIFIED",
+          v_unver["verdict"] == "FAIL")
+    v_missing = verify_pair("no such pair at all")
+    check("verify FAIL on unknown pair", v_missing["verdict"] == "FAIL")
+    # Real registry pairs (read-only): Senate control was overturned
+    # by S-039 (DIVERGENT on the actual contract text). The PASS case
+    # is chosen DYNAMICALLY — the first registry pair whose ticker
+    # the S-039 dataset never screened — so the selftest does not
+    # break if the dataset later screens that pair DIVERGENT.
+    v_sc = verify_pair("US Senate control 2026 — Democrats")
+    check("verify FAIL on S-039-divergent Senate control pair",
+          v_sc["verdict"] == "FAIL"
+          and any("S-039" in r for r in v_sc["reasons"]))
+    _s39map, _s39st = _load_s39()
+    _unscreened = [r for r in _load_registry()
+                   if r.get("status") == "VERIFIED"
+                   and r.get("pmus_yes_slug") and r.get("pmus_no_slug")
+                   and _s39st == "ok"
+                   and (r.get("kalshi_ticker") or "").strip().upper()
+                   not in _s39map]
+    if _unscreened:
+        check("verify PASS on a registry pair outside S-039",
+              verify_pair(_unscreened[0])["verdict"] == "PASS")
+    else:
+        # Every registry pair screened (or the dataset unreadable):
+        # the PASS case cannot be built from the registry, so the
+        # check is skipped rather than failing the suite — the
+        # synthetic PASS case above still covers the path.
+        print("SKIP verify-PASS-on-unscreened: no unscreened "
+              "registry pair")
+    # Candidate-format record (kalshi_rules + pmus_description) with
+    # an explicit equivalence resolution passes.
+    cand = {"name": "CAND", "kalshi_ticker": "KX-CAND",
+            "pmus_yes_slug": "py", "pmus_no_slug": "pn",
+            "status": "VERIFIED", "verified": "2026-11-21",
+            "kalshi_rules": "If X, Yes.",
+            "pmus_description": "Settles Yes if X.",
+            "resolution": "Kalshi: X. PMUS: X. Equivalent."}
+    check("verify PASS on candidate-format record",
+          verify_pair(cand)["verdict"] == "PASS")
+
+    # ---- quote_both on the Oct 18 smoke-test fixture ----
+    # Recorded books reproduce the recorded screen row exactly at
+    # gross Oct-18 fees: dir A -6c, dir B -3c. Depth was not recorded,
+    # so quotable is False on depth — the honest result for that day.
+    q18 = quote_both(
+        {"name": OCT18_FIXTURE_PAIR, "kalshi_ticker": "CONTROLS-2026-D",
+         "pmus_yes_slug": "paccc-usse-midterms-2026-11-03-dem",
+         "pmus_no_slug": "paccc-usse-midterms-2026-11-03-rep"},
+        1, books=OCT18_FIXTURE_BOOKS, when=OCT18_FIXTURE_DATE)
+    check("Oct 18 fixture dir A edge reproduces recorded -6c",
+          q18["edge_a"] == -6)
+    check("Oct 18 fixture dir B edge reproduces recorded -3c",
+          q18["edge_b"] == -3)
+    check("Oct 18 fixture not quotable (depth unrecorded)",
+          not q18["quotable"]
+          and any("depth" in r for r in q18["reasons"]))
+    # The smoke fill is anchored to the RECORDED journal row, not to
+    # the constant's own literals: the constant must match what
+    # actually filled on Oct 18 (pmus_trades.jsonl line 1). A clean
+    # checkout without that journal skips the check; blank lines are
+    # skipped, never fatal.
+    _smoke_file = (Path(__file__).parent / "results"
+                   / "pmus_trades.jsonl")
+    _smoke_rows = []
+    if _smoke_file.exists():
+        for _line in _smoke_file.read_text().splitlines():
+            if _line.strip():
+                _smoke_rows.append(json.loads(_line))
+    if _smoke_rows:
+        check("smoke fill matches recorded Oct 18 journal row",
+              any(r.get("slug") == OCT18_SMOKE_FILL["slug"]
+                  and r.get("count") == OCT18_SMOKE_FILL["count"]
+                  and r.get("price_c") == OCT18_SMOKE_FILL["price_c"]
+                  and r.get("thesis") == OCT18_SMOKE_FILL["thesis"]
+                  for r in _smoke_rows))
+    else:
+        print("SKIP smoke-fill journal check: no pmus_trades.jsonl")
+
+    # ---- quote_both depth + edge math on synthetic books ----
+    # Synthetic dislocated books (labeled synthetic, depths stated):
+    # Kalshi 50/52, PMUS yes 60/62, PMUS no 36/38, depth 10 each.
+    # At net Nov-21 fees dir A = 100 - (52+38) - (2+1) = +7c.
+    syn_books = {
+        "kalshi": {"yes_bid": 50, "yes_ask": 52,
+                   "yes_bid_size": 10, "yes_ask_size": 10},
+        "pmus_yes": {"bid": 60, "ask": 62,
+                     "bid_size": 10, "ask_size": 10},
+        "pmus_no": {"bid": 36, "ask": 38,
+                    "bid_size": 10, "ask_size": 10},
+    }
+    syn_pair = {"name": "SYNTH", "kalshi_ticker": "KX-SYNTH",
+                "pmus_yes_slug": "py", "pmus_no_slug": "pn",
+                "status": "VERIFIED", "verified": "2026-11-21",
+                "resolution": "Kalshi: X. PMUS: X. Equivalent."}
+    qsyn = quote_both(syn_pair, 1, books=syn_books,
+                      when=date(2026, 11, 21))
+    check("synthetic dir A edge +7c at net fees", qsyn["edge_a"] == 7.0)
+    check("synthetic quotable at size 1", qsyn["quotable"])
+    qthin = quote_both(syn_pair, 50, books=syn_books,
+                       when=date(2026, 11, 21))
+    check("quote FAILs when size exceeds contra depth",
+          not qthin["quotable"])
+    qnod = quote_both(syn_pair, 1, books={
+        "kalshi": {"yes_bid": 50, "yes_ask": 52,
+                   "yes_bid_size": 10, "yes_ask_size": None},
+        "pmus_yes": {"bid": 60, "ask": 62,
+                     "bid_size": 10, "ask_size": 10},
+        "pmus_no": {"bid": 36, "ask": 38,
+                    "bid_size": 10, "ask_size": 10},
+    }, when=date(2026, 11, 21))
+    check("unknown depth kills only its direction (A dead, B alive)",
+          not qnod["dir_a_ok"] and qnod["dir_b_ok"] and qnod["quotable"])
+    qnod2 = quote_both(syn_pair, 1, books={
+        "kalshi": {"yes_bid": 50, "yes_ask": 52,
+                   "yes_bid_size": 10, "yes_ask_size": None},
+        "pmus_yes": {"bid": 60, "ask": 62,
+                     "bid_size": 10, "ask_size": None},
+        "pmus_no": {"bid": 36, "ask": 38,
+                    "bid_size": 10, "ask_size": 10},
+    }, when=date(2026, 11, 21))
+    check("quote FAILs when both directions lose a depth",
+          not qnod2["quotable"])
+
+    # plan_legs respects quotability + FLAG direction.
+    plan_syn = plan_legs(syn_pair, qsyn, 1)
+    check("plan picks dir A on synthetic books",
+          plan_syn["direction"] == "A" and plan_syn["edge_c"] == 7.0)
+    plan_b = plan_legs(syn_pair, qsyn, 1, direction="B")
+    check("FLAG direction B is honored when quotable",
+          plan_b["direction"] == "B")
+    ok_bad, _, _ = _attempt(
+        "bad direction",
+        lambda: plan_legs(syn_pair, qsyn, 1, direction="C"))
+    check("FLAG direction C is refused", not ok_bad)
+
+    # _retry_edge_now: leg1 38c + fresh leg2 52c, count 1.
+    exp_fee = (kalshi.taker_fee_cents(1, 52)
+               + pmus_fee_cents(0.38))
+    check("_retry_edge_now recomputes 100 - legs - fees",
+          _retry_edge_now(38, 52, 1)
+          == round(100 - 90 - exp_fee, 2))
+
+    # ---- BLOCKER-fix checks (Carbon review 2026-11-21) ----
+    # "non-equivalent" must not pass as "equivalent".
+    v_non = verify_pair(dict(equiv, resolution="Kalshi: X happens. "
+                             "PMUS: X happens. Non-equivalent."))
+    check("verify FAIL on 'non-equivalent' wording",
+          v_non["verdict"] == "FAIL")
+    # Missing/corrupt S-039 dataset fails closed (registry claims were
+    # already overturned once; an unavailable cross-check is not a pass).
+    _old_s39 = S39_FILE
+    _missing_s39 = None
+    try:
+        # Point at a nonexistent path inside a temp dir (never a
+        # hardcoded /tmp path, which could exist on a shared host).
+        import tempfile as _tf2
+        _missing_s39 = _tf2.TemporaryDirectory(
+            prefix="pair_trade_s39_missing_")
+        globals()["S39_FILE"] = (Path(_missing_s39.name)
+                                 / "definitely-not-there-s39.json")
+        v_nofile = verify_pair(equiv)
+        check("verify FAIL when S-039 dataset is missing",
+              v_nofile["verdict"] == "FAIL"
+              and any("cross-check unavailable" in r
+                      for r in v_nofile["reasons"]))
+    finally:
+        globals()["S39_FILE"] = _old_s39
+        if _missing_s39 is not None:
+            _missing_s39.cleanup()
+    # size <= 0 never divides by zero or manufactures edge.
+    for bad_size in (0, -3):
+        qbad = quote_both(syn_pair, bad_size, books=syn_books,
+                          when=date(2026, 11, 21))
+        check(f"quote_both size {bad_size} fails closed, no exception",
+              not qbad["quotable"])
+    # plan_legs defaults to NOT quotable (a quote dict that never
+    # judged a direction must not plan it).
+    bare = {"yb_k": 40, "ya_k": 42, "bid_p": 55, "ask_p": 57,
+            "bid_no": 43, "ask_no": 44,
+            "edge_a": 8.0, "edge_b": 3.0, "fee_a": 2, "fee_b": 2}
+    ok_bare, _, _ = _attempt(
+        "bare quote", lambda: plan_legs(syn_pair, bare, 1))
+    check("plan_legs refuses a quote without quotability flags",
+          not ok_bare)
+
+    # ---- round-3 fixes (Carbon review #2, 2026-11-21) ----
+    # Prose modifiers must not pass as equivalence.
+    v_almost = verify_pair(dict(equiv, resolution="Kalshi: X happens. "
+                                "PMUS: X happens. Almost equivalent."))
+    check("verify FAIL on 'almost equivalent' wording",
+          v_almost["verdict"] == "FAIL")
+    v_neq = verify_pair(dict(equiv, resolution="Kalshi: X happens. "
+                             "PMUS: X happens. Not fully equivalent."))
+    check("verify FAIL on 'not fully equivalent' wording",
+          v_neq["verdict"] == "FAIL")
+    v_divf = verify_pair(dict(equiv, divergence="fallback differs"))
+    check("verify FAIL when record carries a divergence field",
+          v_divf["verdict"] == "FAIL")
+    v_struct = verify_pair(dict(equiv,
+                                settlement_equivalence="DIVERGENT"))
+    check("verify FAIL on structured DIVERGENT field",
+          v_struct["verdict"] == "FAIL")
+
+    # ---- round-4 fixes (Carbon review #3, 2026-11-21) ----
+    # Parenthetical qualifications must not be stripped into a pass.
+    v_paren = verify_pair(dict(equiv, resolution="Kalshi: X happens. "
+                               "PMUS: X happens. Equivalent "
+                               "(divergent fallback)."))
+    check("verify FAIL on 'Equivalent (divergent fallback).'",
+          v_paren["verdict"] == "FAIL")
+    v_paren2 = verify_pair(dict(equiv, resolution="Kalshi: X happens. "
+                                "PMUS: X happens. Equivalent (not "
+                                "equivalent on tiebreak)."))
+    check("verify FAIL on 'Equivalent (not equivalent on tiebreak).'",
+          v_paren2["verdict"] == "FAIL")
+    v_struct_neg = verify_pair(dict(
+        equiv, settlement_equivalence="EQUIVALENT",
+        resolution="Kalshi: X happens. PMUS: X happens. Equivalent "
+                   "(divergent fallback)."))
+    check("verify FAIL when structured EQUIVALENT contradicts a "
+          "divergent resolution",
+          v_struct_neg["verdict"] == "FAIL")
+    v_bool = verify_pair(dict(equiv, settlement_equivalence=False))
+    check("verify FAIL on boolean False equivalence field",
+          v_bool["verdict"] == "FAIL")
+    v_struct_eq = verify_pair(dict(
+        equiv, settlement_equivalence="EQUIVALENT"))
+    check("verify PASS on structured EQUIVALENT field",
+          v_struct_eq["verdict"] == "PASS")
+    # quote_both never dies on malformed pair records / books.
+    check("quote_both FAILs closed on a pair missing its name",
+          not quote_both({k: v for k, v in syn_pair.items()
+                          if k != "name"}, 1, books=syn_books,
+                         when=date(2026, 11, 21))["quotable"])
+    check("quote_both FAILs closed on a non-dict pair",
+          not quote_both("not a dict", 1, books=syn_books,
+                         when=date(2026, 11, 21))["quotable"])
+    check("quote_both FAILs closed on out-of-bounds Kalshi prices",
+          not quote_both(syn_pair, 1, books={
+              "kalshi": {"yes_bid": 100, "yes_ask": 100,
+                         "yes_bid_size": 10, "yes_ask_size": 10},
+              "pmus_yes": {"bid": 60, "ask": 62,
+                           "bid_size": 10, "ask_size": 10},
+              "pmus_no": {"bid": 36, "ask": 38,
+                          "bid_size": 10, "ask_size": 10},
+          }, when=date(2026, 11, 21))["quotable"])
+    # Count > 1: Kalshi fee is per-ORDER ceil'd, amortized over the
+    # count — count 5 edge must be 7.2c, not 7.0c (per-contract
+    # ceil) and not 0.0c (unamortized total). PMUS fee 1c/share.
+    qsyn5 = quote_both(syn_pair, 5, books=syn_books,
+                       when=date(2026, 11, 21))
+    check("count-5 edge amortizes the per-order Kalshi fee (7.2c)",
+          qsyn5["edge_a"] == 7.2)
+    # ---- round-5 fixes (Carbon review #4, 2026-11-21) ----
+    # _fresh_kalshi_leg2 reads top_of_book directly (no PMUS calls
+    # while holding leg 1) and never raises: a 0c ask, NaN depth, a
+    # read failure, or a leg2_count < 1 all return (None, None).
+    # The selftest patches kalshi.top_of_book with synthetic books.
+    _saved_top = kalshi.top_of_book
+    try:
+        kalshi.top_of_book = lambda c, t: (50, 0, 10, 10)
+        check("_fresh_kalshi_leg2 refuses a 0c Kalshi ask",
+              _fresh_kalshi_leg2(None, "KX-SYNTH", "A", 1, 38)
+              == (None, None))
+        kalshi.top_of_book = lambda c, t: (50, 52, 10, 1)
+        check("_fresh_kalshi_leg2 refuses thin Kalshi depth",
+              _fresh_kalshi_leg2(None, "KX-SYNTH", "A", 5, 38)
+              == (None, None))
+        kalshi.top_of_book = lambda c, t: (50, 52, 10, 10)
+        check("_fresh_kalshi_leg2 returns price+edge at depth",
+              _fresh_kalshi_leg2(None, "KX-SYNTH", "A", 1, 38)[0] == 52)
+        kalshi.top_of_book = lambda c, t: (50, 52, 10, float("nan"))
+        check("_fresh_kalshi_leg2 refuses NaN Kalshi depth",
+              _fresh_kalshi_leg2(None, "KX-SYNTH", "A", 1, 38)
+              == (None, None))
+
+        def _boom_top(c, t):
+            raise RuntimeError("book down")
+
+        kalshi.top_of_book = _boom_top
+        check("_fresh_kalshi_leg2 refuses a failed book read",
+              _fresh_kalshi_leg2(None, "KX-SYNTH", "A", 1, 38)
+              == (None, None))
+    finally:
+        kalshi.top_of_book = _saved_top
+    # verify FAILs a record missing its PMUS no_slug (unquotable).
+    v_noslug = verify_pair(dict(equiv, pmus_no_slug=None))
+    check("verify FAIL on a record missing pmus_no_slug",
+          v_noslug["verdict"] == "FAIL")
+    # verify FAILs a dict whose identity was later REJECTED in the
+    # candidate pool, even though the dict itself says VERIFIED.
+    import tempfile as _tf
+    _old_cand = CANDIDATES_FILE
+    with _tf.TemporaryDirectory(prefix="pair_trade_cand_") as _cd:
+        _cand_file = Path(_cd) / "pair_candidates.jsonl"
+        _cand_file.write_text(json.dumps({
+            "name": "SYNTH", "kalshi_ticker": "kx-synth",
+            "status": "REJECTED"}) + "\n")
+        globals()["CANDIDATES_FILE"] = _cand_file
+        try:
+            v_sup = verify_pair(dict(equiv))
+            check("verify FAIL on a dict superseded by a later "
+                  "REJECTED row",
+                  v_sup["verdict"] == "FAIL")
+            check("_lookup_pair finds the REJECTED row by ticker",
+                  (_lookup_pair("kx-synth") or {}).get("status")
+                  == "REJECTED")
+        finally:
+            globals()["CANDIDATES_FILE"] = _old_cand
+    # Merge-on-supersede: a sparse later candidate row (promotion
+    # schema: pmus_slug only, no name/resolution/slugs) must not
+    # erase the registry row's identity fields. Hermetic: both files
+    # are synthetic temp files, so this does not depend on live repo
+    # data (this exact erasure hit 6 of 13 real registry pairs:
+    # FOMC H25/H0, OH/GA/MN/NH Senate).
+    _old_pairs = PAIRS_FILE
+    with _tf.TemporaryDirectory(prefix="pair_trade_merge_") as _md:
+        _reg_file = Path(_md) / "pmus_pairs.json"
+        _reg_file.write_text(json.dumps([{
+            "name": "SYNTH MERGE", "kalshi_ticker": "KX-MERGE",
+            "pmus_yes_slug": "py", "pmus_no_slug": "pn",
+            "status": "VERIFIED", "verified": "2026-11-21",
+            "resolution": "Kalshi: X happens. PMUS: X happens. "
+                          "Equivalent."}]))
+        _mrg_cand = Path(_md) / "pair_candidates.jsonl"
+        _mrg_cand.write_text(json.dumps({
+            "kalshi_ticker": "KX-MERGE", "status": "VERIFIED",
+            "pmus_slug": "py"}) + "\n")
+        globals()["PAIRS_FILE"] = _reg_file
+        globals()["CANDIDATES_FILE"] = _mrg_cand
+        try:
+            _mrg = _lookup_pair("SYNTH MERGE")
+            check("sparse later row keeps the registry name",
+                  (_mrg or {}).get("name") == "SYNTH MERGE")
+            check("sparse later row keeps the registry slugs",
+                  (_mrg or {}).get("pmus_no_slug") == "pn"
+                  and (_mrg or {}).get("pmus_yes_slug") == "py")
+            check("sparse later row keeps the resolution wording",
+                  "Equivalent." in (_mrg or {}).get("resolution", ""))
+            check("sparse later row still verifies PASS",
+                  verify_pair("SYNTH MERGE")["verdict"] == "PASS")
+            # The later row's status still wins on merge: a sparse
+            # REJECTED row blocks the pair but keeps its name.
+            _mrg_cand.write_text(json.dumps({
+                "kalshi_ticker": "KX-MERGE",
+                "status": "REJECTED"}) + "\n")
+            _mrg_rej = _lookup_pair("SYNTH MERGE")
+            check("merged REJECTED row keeps the name",
+                  (_mrg_rej or {}).get("name") == "SYNTH MERGE"
+                  and (_mrg_rej or {}).get("status") == "REJECTED")
+            check("merged REJECTED row still fails verify",
+                  verify_pair("SYNTH MERGE")["verdict"] == "FAIL")
+        finally:
+            globals()["PAIRS_FILE"] = _old_pairs
+            globals()["CANDIDATES_FILE"] = _old_cand
+    # _lookup_pair fails closed on ambiguity: "FOMC" matches two
+    # registry names; "Senate" matches ten.
+    check("_lookup_pair returns None on an ambiguous substring",
+          _lookup_pair("FOMC") is None)
+    check("_lookup_pair returns None on a broad substring",
+          _lookup_pair("Senate") is None)
+    # plan_legs never lets a NaN edge poison max(): with edge_a NaN
+    # and edge_b finite, the finite direction wins (the old code
+    # picked A on the NaN and died at preflight).
+    _plan_nan = plan_legs(syn_pair, dict(qsyn, edge_a=float("nan")), 1)
+    check("plan_legs picks the finite direction over a NaN edge",
+          _plan_nan["direction"] == "B")
+    # _fresh_kalshi_leg2 gates on the Kalshi leg alone: depth < size
+    # is not retryable even when the other direction is quotable.
+    # (Direct top_of_book tests live in the round-4 block below.)
+    # load_flag strict validation: NaN, count 0, fractional count,
+    # bad direction all die (SystemExit) instead of truncating or
+    # failing open. Unknown keys and a missing count die too — a
+    # misspelled payload must never silently size to 5 at 5c.
+    import tempfile
+    with tempfile.TemporaryDirectory(prefix="pair_trade_flag_") as _ftd:
+        _flag_tmp = Path(_ftd)
+
+        def _bad_flag(payload):
+            p = _flag_tmp / "f.json"
+            p.write_text(payload)
+            ok_f, _, _ = _attempt("bad flag", lambda: load_flag(p))
+            return not ok_f
+
+        check("load_flag rejects NaN min_edge",
+              _bad_flag('{"pair": "x", "min_edge": NaN}'))
+        check("load_flag rejects count 0",
+              _bad_flag('{"pair": "x", "count": 0}'))
+        check("load_flag rejects fractional count 2.9",
+              _bad_flag('{"pair": "x", "count": 2.9}'))
+        check("load_flag rejects direction C",
+              _bad_flag('{"pair": "x", "direction": "C"}'))
+        check("load_flag rejects null count",
+              _bad_flag('{"pair": "x", "count": null}'))
+        check("load_flag rejects unknown keys",
+              _bad_flag('{"pair": "x", "count": 1, "size": 1}'))
+        check("load_flag rejects a missing count",
+              _bad_flag('{"pair": "x", "min_edge": 5}'))
+        p_ok = _flag_tmp / "ok.json"
+        p_ok.write_text('{"pair": "US Senate control 2026 — Democrats",'
+                        ' "count": 2, "direction": "A", "min_edge": 5}')
+        f_ok = load_flag(p_ok)
+        check("load_flag accepts a well-formed flag",
+              f_ok["count"] == 2 and f_ok["direction"] == "A"
+              and f_ok["min_edge"] == 5.0)
+
+    # ---- execute_pair on fakes (the REAL money path, no network) ----
+    # simulate_pair is deleted: its scenario machinery shadowed
+    # execute_pair while testing a different state machine. These
+    # tests monkeypatch the venue functions and run execute_pair
+    # itself (live=True) through fill / leg-2-refuse-retry /
+    # leg-2-refuse-unwind, plus the dry-preflight retry at live=False.
+    # Journals go to a temp dir; every patch is restored in finally.
+    import tempfile
+    with tempfile.TemporaryDirectory(prefix="pair_trade_selftest_") as _td:
+        _tmp = Path(_td)
+        _old_pair_j, _old_live_j = PAIR_JOURNAL, LIVE_JOURNAL
+        globals()["PAIR_JOURNAL"] = _tmp / "pair_trades.jsonl"
+        globals()["LIVE_JOURNAL"] = _tmp / "live_trades.jsonl"
+        _saved = {}
+        _state = {"pmus": 0.0, "kalshi": 0.0,
+                  "place_calls": 0, "dry_pmus_calls": 0,
+                  "leg2_mode": "ok", "top": (50, 52, 10, 10),
+                  "dry_refuse_once": False}
+
+        def _fake_client():
+            return "fake-client"
+
+        def _fake_cmd_trade(slug, action, count, price_c, thesis,
+                            live, marketable, verify_fill=True,
+                            strict_size=True):
+            if not live:
+                # Dry check: no position change. The dry-retry test
+                # refuses the first dry PMUS call once.
+                _state["dry_pmus_calls"] += 1
+                if (_state["dry_refuse_once"]
+                        and _state["dry_pmus_calls"] == 1):
+                    raise SystemExit(2)
+                return True
+            if action == "buy":
+                _state["pmus"] += count
+            else:
+                _state["pmus"] -= count
+            return True
+
+        def _fake_place(c, ticker, side, action, n, price_c, thesis,
+                        live, marketable):
+            if not live:
+                return True  # dry check, no fill
+            _state["place_calls"] += 1
+            mode = _state["leg2_mode"]
+            if mode == "refuse_once" and _state["place_calls"] == 1:
+                raise SystemExit(2)
+            if mode == "refuse_always":
+                raise SystemExit(2)
+            if mode == "partial":
+                # Leg 2 fills n-1 of n: exercises the
+                # complete-after-unwind path (signed < leg2_count).
+                n = max(0, n - 1)
+            if side == "yes":
+                _state["kalshi"] += n
+            else:
+                _state["kalshi"] -= n
+            return True
+
+        def _fake_top(c, ticker):
+            yb, ya, yb_sz, ya_sz = _state["top"]
+            return yb, ya, yb_sz, ya_sz
+
+        def _fake_bbo(slug):
+            if slug == "pn":
+                return 36, 38, 10, 10
+            return 60, 62, 10, 10
+
+        def _patch():
+            _saved["kalshi_client"] = kalshi.client
+            _saved["kalshi_place"] = kalshi.place
+            _saved["kalshi_top"] = kalshi.top_of_book
+            _saved["kalshi_thesis"] = kalshi.check_thesis
+            _saved["pmus_cmd"] = pmus.cmd_trade
+            _saved["pmus_bbo"] = pmus.bbo
+            _saved["pmus_pnl"] = pmus.day_realized_pnl_cents
+            _saved["pmus_position"] = globals()["pmus_position"]
+            _saved["kalshi_position"] = globals()["kalshi_position"]
+            _saved["quote_both"] = globals()["quote_both"]
+            kalshi.client = _fake_client
+            kalshi.place = _fake_place
+            kalshi.top_of_book = _fake_top
+            # Test-only gate bypass: the arming gate is cmd_pair's
+            # job, not execute_pair's — patching it here lets the
+            # preflight edge-bar check be exercised on its own.
+            kalshi.check_thesis = lambda tid: None
+            pmus.cmd_trade = _fake_cmd_trade
+            pmus.bbo = _fake_bbo
+            pmus.day_realized_pnl_cents = lambda: 0
+            globals()["pmus_position"] = lambda slug: _state["pmus"]
+            globals()["kalshi_position"] = lambda c, t: _state["kalshi"]
+
+        def _unpatch():
+            # Defensive: if _patch() raised partway, only the saved
+            # attrs exist — restore those, and ALWAYS restore the
+            # journals (a partial cleanup must never leave the
+            # journals redirected at a temp dir).
+            try:
+                if "kalshi_client" in _saved:
+                    kalshi.client = _saved["kalshi_client"]
+                if "kalshi_place" in _saved:
+                    kalshi.place = _saved["kalshi_place"]
+                if "kalshi_top" in _saved:
+                    kalshi.top_of_book = _saved["kalshi_top"]
+                if "kalshi_thesis" in _saved:
+                    kalshi.check_thesis = _saved["kalshi_thesis"]
+                if "pmus_cmd" in _saved:
+                    pmus.cmd_trade = _saved["pmus_cmd"]
+                if "pmus_bbo" in _saved:
+                    pmus.bbo = _saved["pmus_bbo"]
+                if "pmus_pnl" in _saved:
+                    pmus.day_realized_pnl_cents = _saved["pmus_pnl"]
+                if "pmus_position" in _saved:
+                    globals()["pmus_position"] = _saved["pmus_position"]
+                if "kalshi_position" in _saved:
+                    globals()["kalshi_position"] = \
+                        _saved["kalshi_position"]
+                if "quote_both" in _saved:
+                    globals()["quote_both"] = _saved["quote_both"]
+            finally:
+                globals()["PAIR_JOURNAL"] = _old_pair_j
+                globals()["LIVE_JOURNAL"] = _old_live_j
+
+        def _reset(mode="ok", top=(50, 52, 10, 10)):
+            _state.update({"pmus": 0.0, "kalshi": 0.0,
+                           "place_calls": 0, "dry_pmus_calls": 0,
+                           "leg2_mode": mode, "top": top,
+                           "dry_refuse_once": False})
+
+        try:
+            _patch()
+            _plan = plan_legs(syn_pair, qsyn, 1)
+            ok_e, _, _ = _attempt(
+                "preflight edge",
+                lambda: preflight(syn_pair, _plan, 1, 8.0))
+            check("preflight refuses an edge below min-edge",
+                  not ok_e)
+            _reset("ok")
+            ok, st = execute_pair(syn_pair, _plan, 1, True,
+                                  min_edge=5.0)
+            check("execute_pair fill completes",
+                  ok is True and st == "complete"
+                  and _state["pmus"] == 1 and _state["kalshi"] == 1)
+            _reset("refuse_once")
+            ok, st = execute_pair(syn_pair, _plan, 1, True,
+                                  min_edge=5.0)
+            check("execute_pair leg-2 refuse retries and completes",
+                  ok is True and st == "complete"
+                  and _state["place_calls"] == 2)
+            _reset("refuse_always", top=(58, 60, 10, 10))
+            ok, st = execute_pair(syn_pair, _plan, 1, True,
+                                  min_edge=5.0)
+            check("execute_pair leg-2 refuse with edge gone unwinds "
+                  "and aborts",
+                  ok is False and st == "aborted"
+                  and _state["pmus"] == 0 and _state["kalshi"] == 0)
+            # Partial leg-2 fill (1 of 2) -> unwind 1 -> complete
+            # after unwind, with the unwind's fees on the note.
+            # (The leg-2 poll waits out its 8 tries on the shortfall,
+            # ~7s — the only slow check in the suite.)
+            _reset("partial")
+            _plan2 = plan_legs(syn_pair, qsyn, 2)
+            ok, st = execute_pair(syn_pair, _plan2, 2, True,
+                                  min_edge=5.0)
+            check("execute_pair partial leg-2 completes after unwind",
+                  ok is True and st == "complete-after-unwind"
+                  and _state["pmus"] == 1 and _state["kalshi"] == 1)
+            # Fractional leg-1 fill (0.4 shares at completion) with
+            # leg 2 failed: the partial-fill abort names the fill,
+            # logs pmus_excess, and records the PMUS buy fees —
+            # never "no-fill" with zero fees.
+            _reset("refuse_always", top=(58, 60, 10, 10))
+            _pmus_script = iter([0.0, 1.0, 0.4])
+            globals()["pmus_position"] = (
+                lambda slug: next(_pmus_script, 0.4))
+            ok, st = execute_pair(syn_pair, _plan, 1, True,
+                                  min_edge=5.0)
+            globals()["pmus_position"] = lambda slug: _state["pmus"]
+            check("execute_pair fractional leg-1 aborts as "
+                  "partial-fill, not no-fill",
+                  ok is False and st == "aborted")
+            # Dry-preflight retry: the first dry PMUS check refuses,
+            # then re-quote (patched to the synthetic quote) +
+            # re-plan at the full 5c bar + re-check, and the dry run
+            # succeeds.
+            _reset("ok")
+            _state["dry_refuse_once"] = True
+            globals()["quote_both"] = (
+                lambda pair, size, books=None, when=None: qsyn)
+            ok, st = execute_pair(syn_pair, _plan, 1, False,
+                                  min_edge=5.0)
+            check("execute_pair dry-preflight refusal retries once "
+                  "and dry-runs ok",
+                  ok is True and st == "dry-run-ok")
+            # Both journals got rows, and the live-journal rows are notes.
+            live_rows = [json.loads(l) for l in
+                         (_tmp / "live_trades.jsonl").read_text()
+                         .splitlines() if l.strip()]
+            check("live journal rows are kind=note with edge + fees",
+                  live_rows and all(
+                      r.get("kind") == "note"
+                      and "net_edge_c" in r and "fees_c_per_pair" in r
+                      for r in live_rows))
+
+            def _row(outcome):
+                return next((r for r in live_rows
+                             if r.get("outcome") == outcome), None)
+
+            _uw = _row("aborted:leg2-failed-unwound")
+            check("unwound abort records the fees actually paid "
+                  "(leg-1 buy + unwind sell)",
+                  _uw is not None and _uw.get("extra_fees_c", 0) > 0
+                  and _uw.get("fees_c_total", 0)
+                  == _uw.get("extra_fees_c"))
+            _cau = _row("complete-after-unwind")
+            check("complete-after-unwind records unwind fees and qty",
+                  _cau is not None and _cau.get("extra_fees_c", 0) > 0
+                  and _cau.get("unwound_qty") == 1)
+            _pf = _row("aborted:leg2-failed-partial-fill")
+            check("partial-fill abort records pmus buy fees, not zero",
+                  _pf is not None and _pf.get("fees_c_total", 0) > 0)
+            pair_rows = [json.loads(l) for l in
+                         (_tmp / "pair_trades.jsonl").read_text()
+                         .splitlines() if l.strip()]
+            check("pair journal got executed rows",
+                  pair_rows and any(
+                      r.get("kind") == "pair_complete" for r in pair_rows)
+                  and any(r.get("kind") == "pair_abort"
+                          for r in pair_rows))
+            check("pair journal abort carries pmus_excess on the "
+                  "partial fill",
+                  any(r.get("kind") == "pair_abort"
+                      and r.get("pmus_excess") == 0.4
+                      for r in pair_rows))
+        finally:
+            _unpatch()
+
+    # Restore the S-039 path if the selftest used the fallback.
+    globals()["S39_FILE"] = _old_s39_self
+    if _s39_tmp is not None:
+        import shutil
+        shutil.rmtree(_s39_tmp, ignore_errors=True)
+
     print(f"{len(fails)} failures" if fails else "selftest: all pass")
     sys.exit(1 if fails else 0)
 
 
+
+def _validate_sizing(count, min_edge, where):
+    """Shared count/min-edge validation (load_flag + cmd_pair).
+    count must be an int (not a bool) in 1..10; min_edge a finite
+    number in 0..100. Dies with a `where`-prefixed message on any
+    violation — a bad size must never silently become a default."""
+    if isinstance(count, bool) or not isinstance(count, int) \
+            or not (1 <= count <= 10):
+        die(f"{where}: 'count' must be an integer in 1..10, "
+            f"got {count!r}")
+    if isinstance(min_edge, bool) \
+            or not isinstance(min_edge, (int, float)) \
+            or not math.isfinite(min_edge) \
+            or not (0 <= min_edge <= 100):
+        die(f"{where}: 'min_edge' must be a finite number in 0..100, "
+            f"got {min_edge!r}")
+
+
+def load_flag(path):
+    """Read a FLAG record (pair, legs, sizes, net edge) from JSON.
+
+    Required keys: "pair" (name or ticker), "count" (no silent
+    default — a missing count must never size a trade to 5).
+    Optional keys: "direction" ("A"/"B" — otherwise best quotable),
+    "min_edge" (default 5.0, the full FLAG bar). No other keys are
+    accepted: a misspelled key ("size", "min-edge") dies instead of
+    silently falling back to defaults. The harness never discovers
+    pairs; a FLAG record is the input contract from the
+    screen/discovery feed.
+
+    Strict validation — a malformed flag fails CLOSED, never
+    truncates silently: NaN/Infinity are rejected (json parses them
+    by default, and NaN fails OPEN on a `<` edge test); count must be
+    an int (not a bool, not a float like 2.9 that would truncate to
+    2); min_edge must be a finite number; direction must be "A"/"B"
+    or absent; pair must be a non-empty string.
+    """
+    def _reject_nan(x):
+        die(f"flag file {path} contains a non-finite number ({x!r})")
+
+    try:
+        d = json.loads(Path(path).read_text(),
+                       parse_constant=_reject_nan)
+    except SystemExit:
+        raise
+    except Exception as e:
+        die(f"cannot read flag file {path}: {e}")
+    if not isinstance(d, dict):
+        die(f"flag file {path} must be a JSON object")
+    extra = set(d) - {"pair", "count", "direction", "min_edge"}
+    if extra:
+        die(f"flag file {path}: unknown keys {sorted(extra)} — "
+            f"expected only pair/count/direction/min_edge")
+    pair = d.get("pair")
+    if not isinstance(pair, str) or not pair.strip():
+        die(f"flag file {path} needs a non-empty string 'pair' key")
+    if "count" not in d:
+        die(f"flag file {path}: 'count' is required — a missing "
+            f"count must never silently size a trade")
+    count = d["count"]
+    direction = d.get("direction")
+    if direction is not None and direction not in ("A", "B"):
+        die(f"flag file {path}: 'direction' must be 'A' or 'B', "
+            f"got {direction!r}")
+    min_edge = d.get("min_edge", DEFAULT_MIN_EDGE_C)
+    _validate_sizing(count, min_edge, f"flag file {path}")
+    return {"pair": pair.strip(), "count": count,
+            "direction": direction, "min_edge": float(min_edge)}
+
+
+def cmd_verify(a):
+    v = verify_pair(a.name)
+    print(f"verify {v['pair']}: {v['verdict']}")
+    for r in v["reasons"]:
+        print(f"  - {r}")
+    if v.get("evidence"):
+        print(f"  evidence: {json.dumps(v['evidence'])}")
+    return v["verdict"] == "PASS"
+
+
+def cmd_journal(a):
+    """Print the last 20 pair-journal rows. Returns True (a read-only
+    listing is never a trade failure)."""
+    if not PAIR_JOURNAL.exists():
+        print("(empty)")
+        return True
+    for line in PAIR_JOURNAL.read_text().splitlines()[-20:]:
+        print(line[:220])
+    return True
+
+
 def main():
     ap = argparse.ArgumentParser(description="T-003 atomic pair execution")
     sub = ap.add_subparsers(dest="cmd", required=True)
+    pv = sub.add_parser("verify")
+    pv.add_argument("name", help="pair name or Kalshi ticker")
+    pv.set_defaults(fn=cmd_verify)
     p = sub.add_parser("pair")
-    p.add_argument("name", help="pair name (substring match)")
-    p.add_argument("--count", type=int, default=5)
+    p.add_argument("name", nargs="?", default=None,
+                   help="pair name (substring match); or use --flag-file")
+    p.add_argument("--count", type=int, default=None,
+                   help="contracts per leg (1..10; overrides --flag-file)")
     p.add_argument("--live", action="store_true")
-    p.add_argument("--min-edge", type=float, default=DEFAULT_MIN_EDGE_C)
-    p.set_defaults(fn=lambda a: cmd_pair(a))
-    sub.add_parser("selftest").set_defaults(fn=lambda a: cmd_selftest())
-    sub.add_parser("journal").set_defaults(
-        fn=lambda a: [print(l[:220]) for l in
-                      PAIR_JOURNAL.read_text().splitlines()[-20:]
-                      ] if PAIR_JOURNAL.exists() else print("(empty)"))
+    p.add_argument("--min-edge", type=float, default=None,
+                   help="minimum net edge in cents (overrides "
+                        "--flag-file)")
+    p.add_argument("--dry-run", action="store_true",
+                   help="paper mode: verify + quote + preflight + dry "
+                        "execution; never places an order (same as "
+                        "omitting --live, stated explicitly)")
+    p.add_argument("--flag-file", default=None,
+                   help="FLAG record JSON (pair, count, direction, "
+                        "min_edge)")
+    p.set_defaults(fn=cmd_pair)
+    sub.add_parser("selftest").set_defaults(fn=cmd_selftest)
+    sub.add_parser("journal").set_defaults(fn=cmd_journal)
     a = ap.parse_args()
-    # Propagate failure: aborts and manual-intervention runs must exit
-    # nonzero so automation never mistakes them for success.
+    # Propagate failure: aborts and manual-intervention runs (both
+    # ok=False) must exit nonzero so automation never mistakes them
+    # for success. Only an explicit True is success.
     ok = a.fn(a)
-    return 0 if ok is not False else 1
+    return 0 if ok is True else 1
 
 
 def cmd_pair(a):
-    # Validate count before fresh_edge (which divides by it for fees).
-    if not (1 <= a.count <= 10):
-        die(f"count {a.count} outside 1..10")
-    pairs = load_pairs()
-    pair = find_pair(pairs, a.name)
-    edge = fresh_edge(pair, a.count)
-    print(f"edge: dir A {edge['edge_a']}c (K {edge['ya_k']}c + "
-          f"P-no {edge['ask_no']}c), dir B {edge['edge_b']}c "
-          f"(P {edge['ask_p']}c + K-no {100-edge['yb_k']}c)")
-    plan = plan_legs(pair, edge, a.count)
-    preflight(pair, plan, a.count, a.min_edge)
-    return execute_pair(pair, plan, a.count, a.live)
+    """`pair` subcommand: verify -> quote -> plan -> preflight ->
+    execute_pair, with --live and --dry-run mutually exclusive.
+    There is ONE execution path: preflight always runs (only the
+    thesis arming gate is live-only, so a dry/paper run still
+    enforces kill switch, min-edge, premium, and count), then
+    execute_pair with live=a.live. --dry-run is an explicit alias
+    for omitting --live (paper mode, no orders).
+
+    The recorded Oct 18 books live ONLY in the selftest
+    (OCT18_FIXTURE_BOOKS via quote_both): a --fixture CLI flag
+    would be dead code — the fixture pair is S-039 DIVERGENT, so
+    Gate 1 refuses it before any recorded book could be used.
+
+    Resolution order for count/min_edge: the FLAG file (if given)
+    supplies the base values; explicit --count/--min-edge override
+    the flag file; built-in defaults apply last. Direction comes
+    ONLY from the flag file (there is no --direction CLI flag).
+    The pair itself comes from EITHER the positional name OR the
+    flag file, never both: supplying both dies, since the flag's
+    direction/count would otherwise silently apply to a different
+    pair than the one named. Validation runs AFTER resolution, so a
+    flag file can never clobber an explicit CLI value or bypass the
+    count/min-edge bounds.
+    """
+    if a.live and a.dry_run:
+        die("--live and --dry-run are mutually exclusive")
+    if a.name is not None and a.flag_file is not None:
+        die("pair name and --flag-file both given — the flag's "
+            "direction/count apply to the flag's pair, not to a "
+            "separately named pair; give one or the other")
+    direction = None
+    count = a.count  # CLI default None = not given
+    min_edge = a.min_edge
+    if a.flag_file:
+        flag = load_flag(a.flag_file)
+        a.name = flag["pair"]
+        if count is None:
+            count = flag["count"]
+        if min_edge is None:
+            min_edge = flag["min_edge"]
+        direction = flag["direction"]
+    if count is None:
+        count = 5
+    if min_edge is None:
+        min_edge = DEFAULT_MIN_EDGE_C
+    _validate_sizing(count, min_edge, "pair command")
+    if not a.name:
+        die("pair name required (or --flag-file)")
+    pair = find_pair(a.name)
+    # Gate 1: settlement equivalence documented for THIS pair.
+    v = verify_pair(pair)
+    print(f"verify {v['pair']}: {v['verdict']}")
+    for r in v["reasons"]:
+        print(f"  - {r}")
+    if v["verdict"] != "PASS":
+        journal_pair({"etype": "abort", "pair_id": pair["name"],
+                      "stage": "verify",
+                      "reason": "; ".join(v["reasons"]),
+                      "simulated": not a.live})
+        print("REFUSED: settlement equivalence not documented — no "
+              "quote, no trade")
+        return False
+    # Gate 2: quotable at size on both venues, net edge at execution.
+    # Live books in every mode (the recorded Oct 18 books are a
+    # selftest fixture only): the quote is current, the execution
+    # is paper unless --live.
+    q = quote_both(pair, count)
+    print(f"quote: dir A {q['edge_a']}c, dir B {q['edge_b']}c; "
+          f"quotable={q['quotable']}")
+    for r in q["reasons"]:
+        print(f"  - {r}")
+    if q.get("wide_spread"):
+        print(f"  wide spread warning: {q['wide_spread']}")
+        journal_pair({"etype": "note", "pair_id": pair["name"],
+                      "note": f"wide spread warning: {q['wide_spread']}",
+                      "simulated": not a.live})
+    if not q["quotable"]:
+        journal_pair({"etype": "abort", "pair_id": pair["name"],
+                      "stage": "quote",
+                      "reason": "; ".join(q["reasons"]),
+                      "simulated": not a.live})
+        print("REFUSED: not quotable at size — no trade")
+        return False
+    plan = plan_legs(pair, q, count, direction=direction)
+    # One path: preflight always runs; only the thesis arming gate
+    # is live-only (check_thesis=a.live), so a dry/paper run still
+    # enforces kill switch, min-edge, premium, and count — a dry
+    # run must not exit 0 on a negative-edge plan.
+    preflight(pair, plan, count, min_edge, check_thesis=a.live)
+    ok, _status = execute_pair(pair, plan, count, a.live,
+                               direction=direction, min_edge=min_edge)
+    return ok
 
 
 if __name__ == "__main__":

```


## Review

### 1. BLOCKERs

* **`execute_pair` return type mismatch breaks `main()` exit code (silent exit-code 1 on successful live trades):**
  `execute_pair` was changed from returning `bool` (`return True` / `return False`) to returning a 2-tuple `(bool, str)`:
  ```python
  return False, "aborted"
  ...
  return True, "complete"
  ...
  return True, "complete-after-unwind"
  ```
  Wait — `cmd_pair` unpacks `ok, _status = execute_pair(...)` and returns `ok`. **Check `manual(...)`!**
  ```python
  if not uw_ok:
      return manual(f"unhedged {excess:g}x on {pl['slug']}: {uw_reason}")
  ```
  Previously `execute_pair` returned `bool`, so `manual(...)` almost certainly returns `False` (a single `bool`, not a `(bool, str)` tuple). Now every caller of `execute_pair` (`cmd_pair`: `ok, _status = execute_pair(...)`, and `cmd_selftest`: `ok, st = execute_pair(...)`) unconditionally unpacks two values! If `unwind_pmus` fails in live trading (`not uw_ok`), `return manual(...)` returns `False`, and `ok, _status = execute_pair(...)` will crash with `TypeError: cannot unpack non-iterable bool object` unless `manual()` was also updated to return a 2-tuple above the diff hunk. (Verify `manual()` signature/return in lines 1–1305; if it still returns `False`, this is a crash on the emergency manual-intervention path.)

* **Unwind limit price vs. actual fill price in fee accounting (`unwind_pmus` / `execute_pair`):**
  ```python
  px = max(1, bid - 1)
  ...
  return True, f"unwound {qty}x", px, qty
  ```
  and in `execute_pair`:
  ```python
  _uw_fees = (pmus_fee_cents(pl["price_c"] / 100) * excess
              + pmus_fee_cents(uw_px / 100) * uw_qty)
  ```
  `uw_px` is `max(1, bid - 1)` (the marketable limit price sent 1c through the bid), **not** the actual execution price (which the comment notes *"takes the best available price"*, typically `bid`). If `pmus_fee_cents` is price-dependent (e.g., proportional to notional or min(p, 1-p)), computing fees and journaling `"unwind_price_c": uw_px` records the worst-case limit price rather than the fill price, silently misstating `unwind_price_c` and `fees_c_total` by 1 tick's worth of price/fee. (Same applies to `pl["price_c"]` if leg 1 improved on its limit.)

* **Leg-2 retry ignores caller's `min_edge` and uses global `RETRY_MIN_EDGE_C`:**
  ```python
  if edge_now is not None and edge_now >= RETRY_MIN_EDGE_C:
      ...
      kl = dict(kl, price_c=fresh_px)
      plan = dict(plan, kalshi_leg=kl, edge_c=edge_now)
      ok2, ambig2, reason2 = _place_leg2(fresh_px, leg2_count)
  ```
  This may be intentional (hedging already-filled leg-1 exposure at a lower bar than entry `min_edge` to avoid paying unwind spread + double fees), **unless** `RETRY_MIN_EDGE_C` is worse than unwinding leg 1, OR if the operator passed a high `--min-edge` expecting hard enforcement. However, look at what happens when `kl` and `plan` are mutated on retry:
  `plan = dict(plan, kalshi_leg=kl, edge_c=edge_now)` updates `edge_c`, **but does NOT update `plan["fee_c"]` (or whatever fee field `_live_note_fields` reads from `plan`)!**
  Look at the selftest assertion:
  `r.get("kind") == "note" and "net_edge_c" in r and "fees_c_per_pair" in r`
  When leg 2 retries at `fresh_px != old_price_c`, Kalshi's taker fee changes (since `kalshi.taker_fee_cents(leg2_count, fresh_px)` depends on `fresh_px`), and `leg2_count` may also be `< count` (partial leg-1 fill). Updating `plan` with `kalshi_leg` and `edge_c` without updating `plan`'s fee field means `_live_note_fields` will journal stale `fees_c_per_pair` from the original `plan` while journaling the new `edge_c`!

* **Fee basis mismatch on partial fills (`fee_count` vs amortized per-order Kalshi fee):**
  In `execute_pair`:
  ```python
  _live_note_fields(pair, plan, count, "complete", live,
                    {"leg2_filled": round(signed, 4),
                     "hedged_qty": round(signed, 4)},
                    fee_count=max(1, int(math.floor(signed + 1e-9))))
  ```
  Notice `signed >= 0.5` enters this branch. If `0.5 <= signed < 1.0` (impossible on Kalshi whole contracts, though `signed` is float from position delta), `max(1, 0)` would be `1`. More importantly: as the selftest notes (`count-5 edge amortizes the per-order Kalshi fee`), Kalshi fees are ceil'd **per order**, not per contract. If `count == 5` (`plan` amortized `ceil(5 * fee) / 5`), and only `signed == 1` contract filled, multiplying `fees_c_per_pair * fee_count` understates the actual Kalshi fee paid (because 1 contract pays `ceil(1 * fee)`, not `ceil(5 * fee) / 5`).

---

### 2. MINORs

* **Temp directory leak if selftest crashes mid-run:**
  In `cmd_selftest`:
  ```python
  if not S39_FILE.exists():
      import tempfile
      _s39_tmp = Path(tempfile.mkdtemp(prefix="pair_trade_s39_"))
      ...
      globals()["S39_FILE"] = _s39_tmp / "s39.json"
  ```
  Unlike the `TemporaryDirectory` context managers used later in `cmd_selftest`, `_s39_tmp` is not wrapped in a `try ... finally:` block—if an unhandled exception occurs before the end of `cmd_selftest`, `_s39_tmp` is leaked on disk and `S39_FILE` stays mutated (if `cmd_selftest` is ever called in-process).

* **Misleading error message when `--name ""` (empty string) is passed on CLI:**
  ```python
  if a.name is not None and a.flag_file is not None:
      die(...)
  ...
  if not a.name:
      die("pair name required (or --flag-file)")
  ```
  Fine in practice, though `pair ""` says `"pair name required"` rather than `"empty pair name"`.

* **Argparse mutual exclusion:**
  `--live` and `--dry-run` could use `ap.add_mutually_exclusive_group()` directly in `main()` instead of manual `if a.live and a.dry_run: die(...)` in `cmd_pair`.

---

### 2b. PONYTAIL pass

* **`--dry-run` CLI flag is a no-op alias for the default:**
  ```python
  p.add_argument("--dry-run", action="store_true",
                 help="paper mode: verify + quote + preflight + dry "
                      "execution; never places an order (same as "
                      "omitting --live, stated explicitly)")
  ```
  Adding a flag that does nothing except conflict with `--live` adds CLI surface, docstring bulk, and a manual mutual-exclusion branch in `cmd_pair` for zero behavior change. Delete `--dry-run` and `if a.live and a.dry_run:`.

* **`_place_leg2(price_c, n)` inner helper:**
  `n` is always `leg2_count` at both call sites (`_place_leg2(kl["price_c"], leg2_count)` and `_place_leg2(fresh_px, leg2_count)`). Drop the `n` parameter: `def _place_leg2(price_c):`.

* **`cmd_pair` docstring is 31 lines of prose repeating the 20 lines of code right below it:**
  Trim to 3–4 lines stating the pipeline and override precedence.

---

### 3. Cannot judge from the diff alone (missing context: lines 1–1305)

Because the diff starts at line 1306 (`@@ -396,10 +1306,45 @@`), ~910 added lines above `execute_pair` are missing from the diff:
1. **`manual(...)` return value:** Does `manual()` return `(False, "manual")` now, or still `False`? If `False`, `ok, _status = execute_pair(...)` crashes with `TypeError` on failed unwinds.
2. **`execute_pair` signature and preflight/leg-1/dry-retry logic (lines ~1200–1305):** `execute_pair` is now called with `(pair, plan, count, a.live, direction=direction, min_edge=min_edge)` and returns `(ok, status)`, including a new dry-preflight retry path tested in `cmd_selftest`—none of that code is visible in this diff.
3. **`_fresh_kalshi_leg2` and `_retry_edge_now`:** Cannot verify sign/direction handling for Direction B (`side == "no"`, `100 - yb_k` vs `ya_k`, and whether Kalshi taker fee uses `yb_k` or `100 - yb_k`) or `RETRY_MIN_EDGE_C`'s value.
4. **`_live_note_fields`:** Cannot verify how `plan`, `fee_count`, and `extra_fees_c` compute `fees_c_per_pair` and `fees_c_total` (and whether mutating `plan` on leg-2 retry leaves stale fee fields).
5. **`verify_pair`, `_load_s39`, `_lookup_pair`, `quote_both`, `plan_legs`, `pmus_fee_cents`:** Tested extensively in `cmd_selftest`, but their implementations are outside the diff.

VERDICT: BLOCKER

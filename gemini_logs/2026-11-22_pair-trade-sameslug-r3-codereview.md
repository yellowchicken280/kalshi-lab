# Code review — pair-trade-sameslug-r3 (2026-11-22)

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
diff --git a/scanner/pair_trade.py b/scanner/pair_trade.py
index 4441995..37eeeb3 100644
--- a/scanner/pair_trade.py
+++ b/scanner/pair_trade.py
@@ -18,12 +18,17 @@ touching Kalshi), then Kalshi.
 
 Both legs are BUYs (buy X on one venue, buy not-X on the other), so no
 shorting and no pre-existing position is ever needed. Pairs without a
-pmus_no_slug are refused: the PMUS leg would require selling YES shares
-we don't hold.
+pmus_no_slug are refused unless same_slug_no is set: then the PMUS
+no leg is a BUY of NO shares on the yes_slug market (buy NO @
+100 - yes_bid, the model pmus_pairs.check_pair screens on) — not a
+sale of YES shares we don't hold.
 
 Directions (same math as pmus_pairs.check_pair):
   Dir A: buy Kalshi YES @ ask  +  buy PMUS YES on no_slug @ ask
   Dir B: buy PMUS YES on yes_slug @ ask  +  buy Kalshi NO @ (100 - yes_bid)
+Same-slug-no pairs (no pmus_no_slug): Dir A would buy PMUS NO on
+yes_slug @ (100 - yes_bid), but pmus_trade buys YES shares only, so
+quote_both offers direction B only until NO-side execution exists.
 
 Gates, in order, before any order (all fail closed):
   1. verify_pair(): settlement equivalence must be DOCUMENTED on the
@@ -420,6 +425,31 @@ def _load_s39():
     return out, "ok"
 
 
+def _pmus_no_form(pair):
+    """Classify a record's PMUS no-leg form.
+
+    Returns ("two-slug", None) when a separate pmus_no_slug names
+    the complementary market, ("same-slug", None) when same_slug_no
+    says the NO side lives on the yes_slug market, or (None, reason)
+    when the form is malformed: same_slug_no is not a bool, both
+    forms are set, or neither is. Callers fail closed on (None,
+    reason). One definition shared by verify_pair and quote_both.
+    """
+    same = pair.get("same_slug_no")
+    if same is not None and not isinstance(same, bool):
+        return None, (f"same_slug_no is {same!r}, not a bool — "
+                      "malformed record")
+    has_no = bool(pair.get("pmus_no_slug"))
+    if has_no and same is True:
+        return None, ("pmus_no_slug and same_slug_no both set — "
+                      "contradictory record")
+    if has_no:
+        return "two-slug", None
+    if same is True:
+        return "same-slug", None
+    return None, "no PMUS no leg: need pmus_no_slug or same_slug_no"
+
+
 def verify_pair(pair_id):
     """Settlement-equivalence gate for one pair. Returns a dict with
     "verdict" PASS/FAIL, "reasons" (every check, pass or fail), and
@@ -439,9 +469,11 @@ def verify_pair(pair_id):
           registry's "Equivalent" was written before the contract
           text was actually compared, and S-039 found 0 EQUIVALENT
           of 5 on that comparison;
-      (e) both PMUS slugs are present — without a complementary
-          no_slug the pair is unquotable (quote_both fails it
-          closed), so verify must not PASS it either.
+      (e) a quotable PMUS no leg exists (see _pmus_no_form):
+          two-slug or same-slug-no, never both, never neither;
+          without one the pair is unquotable (quote_both fails it
+          closed), so verify must not PASS it either. A same-slug
+          pair quotes direction B only.
     Overlap (same event, same slug family) is never equivalence: a
     record with matching tickers but no equivalence documentation
     FAILs. `pair_id` may be a pair name, a Kalshi ticker, or a pair
@@ -627,16 +659,26 @@ def verify_pair(pair_id):
         reasons.append("record states equivalence explicitly "
                        "(standalone verdict sentence)")
 
-    # (e) Both PMUS slugs present: without a complementary no_slug
-    # the PMUS leg would require shorting YES, so the pair is
-    # unquotable at any size — verify must not PASS it.
-    if not pair.get("pmus_yes_slug") or not pair.get("pmus_no_slug"):
-        reasons.append("FAIL: pair record is missing a PMUS slug "
-                       "(need pmus_yes_slug + pmus_no_slug) — "
+    # (e) A quotable PMUS no leg (see _pmus_no_form): either a
+    # separate complementary no_slug, or same_slug_no — the NO side
+    # of the yes_slug market (buy NO @ 100 - yes_bid, the same model
+    # pmus_pairs.check_pair screens on). Without a valid form the
+    # pair is unquotable at any size — verify must not PASS it.
+    # A same-slug pair quotes direction B only (see quote_both).
+    form, form_err = _pmus_no_form(pair)
+    if form is None:
+        reasons.append(f"FAIL: {form_err} — unquotable, never trades")
+        return {"pair": label, "verdict": "FAIL", "reasons": reasons,
+                "evidence": evidence}
+    if not pair.get("pmus_yes_slug"):
+        reasons.append("FAIL: pair record is missing pmus_yes_slug — "
                        "unquotable, never trades")
         return {"pair": label, "verdict": "FAIL", "reasons": reasons,
                 "evidence": evidence}
-    reasons.append("both PMUS slugs present")
+    reasons.append("both PMUS slugs present" if form == "two-slug"
+                   else "same-slug NO: PMUS no leg is the NO side of "
+                   "the yes_slug market (buy NO @ 100 - yes_bid; "
+                   "direction B only — see quote_both)")
 
     # (d) S-039 cross-check: a DIVERGENT verdict on the actual
     # contract text overturns the registry claim. Fail closed: a
@@ -743,6 +785,11 @@ def quote_both(pair, size, books=None, when=None):
     needs PMUS yes-ask depth + Kalshi NO-ask depth (size behind the
     best YES bid). At least one direction must be fully quotable.
 
+    Same-slug-no pairs (same_slug_no, no pmus_no_slug) quote
+    direction B only: direction A needs a PMUS NO buy, which
+    pmus_trade cannot place (YES shares only), so dir A is refused
+    and the no-leg prices stay None (edge_a -inf).
+
     The edge is computed from EXECUTABLE asks only, so spread cost is
     already inside it — there is no separate mid-based spread test.
     A leg spread wider than MAX_SPREAD_WARN_C is reported in
@@ -767,11 +814,15 @@ def quote_both(pair, size, books=None, when=None):
     if not isinstance(pair, dict):
         return _fail(f"pair record is not a dict "
                      f"({type(pair).__name__}) — cannot quote")
-    for _key in ("name", "kalshi_ticker", "pmus_yes_slug",
-                 "pmus_no_slug"):
+    for _key in ("name", "kalshi_ticker", "pmus_yes_slug"):
         if not pair.get(_key):
             return _fail(f"pair record is missing {_key!r} — cannot "
                          f"quote")
+    # No-leg form is one shared definition (see _pmus_no_form).
+    _form, _form_err = _pmus_no_form(pair)
+    if _form is None:
+        return _fail(_form_err)
+    same_no = _form == "same-slug"
     if isinstance(size, bool) or not isinstance(size, (int, float)) \
             or not math.isfinite(size) or size < 1:
         return _fail(f"size {size!r} is not a tradeable count "
@@ -781,7 +832,10 @@ def quote_both(pair, size, books=None, when=None):
     if books is not None:
         k = books.get("kalshi") or {}
         py = books.get("pmus_yes") or {}
-        pn = books.get("pmus_no") or {}
+        # Same-slug: ignore any injected no-leg book — there is no
+        # separate no-leg market, and its prices must stay None so
+        # edge_a stays -inf and direction A can never be picked.
+        pn = {} if same_no else (books.get("pmus_no") or {})
         yb_k, ya_k = k.get("yes_bid"), k.get("yes_ask")
         yb_sz, ya_sz = k.get("yes_bid_size"), k.get("yes_ask_size")
         bid_p, ask_p = py.get("bid"), py.get("ask")
@@ -798,12 +852,18 @@ def quote_both(pair, size, books=None, when=None):
             bid_p, ask_p, bsz_p, asz_p = pmus.bbo(pair["pmus_yes_slug"])
         except (Exception, SystemExit) as e:
             return _fail(f"pmus bbo read failed: {type(e).__name__}: {e}")
-        no_slug = pair["pmus_no_slug"]
-        try:
-            bid_no, ask_no, bsz_no, asz_no = pmus.bbo(no_slug)
-        except (Exception, SystemExit) as e:
-            return _fail(f"pmus no-leg bbo read failed: "
-                         f"{type(e).__name__}: {e}")
+        if same_no:
+            # No separate no-leg market; direction A is refused
+            # below (PMUS NO buys unsupported), so the no-leg
+            # prices stay None and direction B is judged alone.
+            bid_no, ask_no, bsz_no, asz_no = None, None, None, None
+        else:
+            no_slug = pair["pmus_no_slug"]
+            try:
+                bid_no, ask_no, bsz_no, asz_no = pmus.bbo(no_slug)
+            except (Exception, SystemExit) as e:
+                return _fail(f"pmus no-leg bbo read failed: "
+                             f"{type(e).__name__}: {e}")
 
     # Sanitize with the module-level _px/_sz: only finite numbers
     # in (0, 100) are prices; only finite numbers >= 0 are sizes.
@@ -835,12 +895,20 @@ def quote_both(pair, size, books=None, when=None):
         return True, ""
 
     dir_a_ok, dir_b_ok = True, True
-    for _ok, _why in (
-            _contra_ok(ya_k, ya_sz, "dir A: Kalshi YES ask"),
-            _contra_ok(ask_no, asz_no, "dir A: PMUS no-leg ask")):
-        if not _ok:
-            dir_a_ok = False
-            reasons.append(_why)
+    if same_no:
+        # Direction A needs a PMUS NO buy (unsupported — see module
+        # docstring). The no-leg prices stay None, so edge_a stays
+        # -inf and plan_legs can never pick A.
+        dir_a_ok = False
+        reasons.append("dir A: same-slug NO — PMUS NO buys "
+                       "unsupported; direction B only")
+    else:
+        for _ok, _why in (
+                _contra_ok(ya_k, ya_sz, "dir A: Kalshi YES ask"),
+                _contra_ok(ask_no, asz_no, "dir A: PMUS no-leg ask")):
+            if not _ok:
+                dir_a_ok = False
+                reasons.append(_why)
     for _ok, _why in (
             _contra_ok(ask_p, asz_p, "dir B: PMUS yes-leg ask"),
             _contra_ok(yb_k, yb_sz, "dir B: Kalshi NO ask")):
@@ -1943,6 +2011,55 @@ def cmd_selftest(_a=None):
     check("quote FAILs when both directions lose a depth",
           not qnod2["quotable"])
 
+    # ---- same-slug NO quoting (pair [13], FOMC Dec 2026 H25) ----
+    # A same-slug pair quotes direction B only: direction A needs a
+    # PMUS NO buy, which pmus_trade cannot place (YES shares only).
+    # Synthetic books: Kalshi 50/52, PMUS yes 40/42, depth 10.
+    # Dir B = 100 - (42 + (100-50)) - fees.
+    ss_pair = {"name": "SYNTH-SS", "kalshi_ticker": "KX-SS",
+               "pmus_yes_slug": "py", "same_slug_no": True}
+    ss_books = {
+        "kalshi": {"yes_bid": 50, "yes_ask": 52,
+                   "yes_bid_size": 10, "yes_ask_size": 10},
+        "pmus_yes": {"bid": 40, "ask": 42,
+                     "bid_size": 10, "ask_size": 10},
+    }
+    qss = quote_both(ss_pair, 1, books=ss_books,
+                     when=date(2026, 11, 21))
+    check("same-slug quote: direction A refused (NO buys unsupported)",
+          not qss["dir_a_ok"] and qss["edge_a"] == float("-inf"))
+    check("same-slug quote: direction B quotable on the yes book",
+          qss["dir_b_ok"] and qss["quotable"])
+    _fee_b = (pmus_fee_cents(0.42, when=date(2026, 11, 21))
+              + kalshi.taker_fee_cents(1, 50))
+    check("same-slug quote: dir B edge = 100 - (42+50) - fees",
+          qss["edge_b"] == round(100 - 92 - _fee_b, 2))
+    plan_ss = plan_legs(ss_pair, qss, 1)
+    check("same-slug plan picks dir B, PMUS YES on yes_slug",
+          plan_ss["direction"] == "B"
+          and plan_ss["pmus_leg"] == {"venue": "pmus", "slug": "py",
+                                      "action": "buy", "price_c": 42}
+          and plan_ss["kalshi_leg"]["side"] == "no")
+    ok_ssa, _, _ = _attempt(
+        "same-slug dir A forced",
+        lambda: plan_legs(ss_pair, qss, 1, direction="A"))
+    check("same-slug FLAG direction A is refused", not ok_ssa)
+    # A record carrying BOTH a no_slug and same_slug_no fails closed
+    # at quote time too (verify refuses it as contradictory data).
+    q_conf = quote_both(dict(ss_pair, pmus_no_slug="pn"), 1,
+                        books=dict(ss_books,
+                                   pmus_no={"bid": 36, "ask": 38,
+                                            "bid_size": 10,
+                                            "ask_size": 10}),
+                        when=date(2026, 11, 21))
+    check("quote_both FAILs closed on no_slug + same_slug_no",
+          not q_conf["quotable"])
+    # A non-bool same_slug_no is malformed data and fails closed.
+    q_badflag = quote_both(dict(ss_pair, same_slug_no="true"), 1,
+                           books=ss_books, when=date(2026, 11, 21))
+    check("quote_both FAILs closed on non-bool same_slug_no",
+          not q_badflag["quotable"])
+
     # plan_legs respects quotability + FLAG direction.
     plan_syn = plan_legs(syn_pair, qsyn, 1)
     check("plan picks dir A on synthetic books",
@@ -2140,6 +2257,31 @@ def cmd_selftest(_a=None):
     v_noslug = verify_pair(dict(equiv, pmus_no_slug=None))
     check("verify FAIL on a record missing pmus_no_slug",
           v_noslug["verdict"] == "FAIL")
+    # Same-slug NO (pair [13], FOMC Dec 2026 H25): a record with
+    # pmus_yes_slug + same_slug_no=True and no pmus_no_slug passes
+    # verify — the NO leg is the NO side of the yes_slug market.
+    v_sameslug = verify_pair(dict(equiv, pmus_no_slug=None,
+                                  same_slug_no=True))
+    check("verify PASS on same-slug-no record",
+          v_sameslug["verdict"] == "PASS")
+    # Same-slug NO still needs its yes_slug: no slug at all is
+    # unquotable even with the flag set.
+    v_sameslug_noyes = verify_pair(dict(equiv, pmus_yes_slug=None,
+                                        pmus_no_slug=None,
+                                        same_slug_no=True))
+    check("verify FAIL on same-slug-no record missing pmus_yes_slug",
+          v_sameslug_noyes["verdict"] == "FAIL")
+    # A record carrying BOTH a no_slug and same_slug_no is
+    # contradictory data and fails closed.
+    v_both = verify_pair(dict(equiv, same_slug_no=True))
+    check("verify FAIL when no_slug and same_slug_no both set",
+          v_both["verdict"] == "FAIL")
+    # A non-bool same_slug_no (e.g. the string "true" from a
+    # hand-edited record) is malformed data and fails closed,
+    # never silently reinterpreted as either form.
+    v_badflag = verify_pair(dict(equiv, same_slug_no="true"))
+    check("verify FAIL on non-bool same_slug_no",
+          v_badflag["verdict"] == "FAIL")
     # verify FAILs a dict whose identity was later REJECTED in the
     # candidate pool, even though the dict itself says VERIFIED.
     # ---- round-6 fixes (Carbon review #5, 2026-11-22) ----

```


## Review

**1. BLOCKERs**
None.

**2. MINORs**
- **Misleading comments / docstrings**:
  Lines 21–24 (`then the PMUS no leg is a BUY of NO shares on the yes_slug market (buy NO @ 100 - yes_bid...)`), 662–667, and 679–681 describe pricing and buying PMUS NO shares at `100 - yes_bid`, only to contradict themselves a sentence later because `pmus_trade` cannot buy NO shares and Direction A is unconditionally refused. What `same_slug_no=True` actually means in `pair_trade.py` is "allow Direction B without requiring `pmus_no_slug`". State that directly instead of documenting unimplemented NO-leg math.
- **Type validation asymmetry**:
  `_pmus_no_form` strictly checks `isinstance(same, bool)`, while `has_no = bool(pair.get("pmus_no_slug"))` accepts any truthy type (e.g., `pmus_no_slug=True` or `123`) as `"two-slug"` during `verify_pair` (which wouldn't crash until `pmus.bbo()` in `quote_both`). Check `isinstance(no_slug, str)` if strict schema validation is the goal.
- **Check order in `verify_pair`**:
  Lines 668–677 check `_pmus_no_form(pair)` before `pair.get("pmus_yes_slug")`. If a record is missing both `pmus_yes_slug` and `pmus_no_slug`, the failure message complains only about the missing NO leg (`no PMUS no leg: need pmus_no_slug or same_slug_no`) rather than `pmus_yes_slug`. Check `pmus_yes_slug` first (matching `quote_both`).

**2b. PONYTAIL pass**
- **PONYTAIL: `"two-slug"` / `"same-slug"` string enum in `_pmus_no_form`**
  `_pmus_no_form` invents a 3-way string/None return (`"two-slug"`, `"same-slug"`, `None`) just so callers can immediately convert it back to a boolean (`same_no = _form == "same-slug"` or `if form == "two-slug"`). Have it return `(same_no: bool | None, err: str | None)` directly: `(False, None)` for two-slug, `(True, None)` for same-slug, `(None, reason)` on error.

**3. Unjudgable from diff alone**
- **Downstream consumers of `pair["pmus_no_slug"]` and `quote_both` output**: Cannot see the rest of `quote_both` (specifically how `bid_no, ask_no = None, None` flows into spread warnings, `edge_a` calculation, and return dict formatting), `plan_legs`, order execution / kill-switch / logging paths, or S-039 lookup (`_load_s39` / check `(d)` in `verify_pair`). Assuming none of those index `pair["pmus_no_slug"]` unconditionally or crash on `None` no-leg prices when `dir_b` is chosen.

VERDICT: MINOR

# Code review — pair-trade-harness-v5-fix-codereview (2026-11-22)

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
--- pair_trade_v5_prefix.py	2026-11-22 06:33:24.227566175 +0000
+++ /home/hatch/workspace/kalshi/scanner/pair_trade.py	2026-11-22 06:37:17.904780805 +0000
@@ -191,33 +191,6 @@
         f.write(json.dumps(event) + "\n")
 
 
-def journal_live_note(event, live):
-    """Mirror a pair attempt into the shared live journal
-    (results/live_trades.jsonl, existing schema) as a kind="note" row.
-
-    Note rows are ignored by the P&L reconstruction in live_trade.py
-    (only kind="order"/"close_pnl" move lots), so pair-level rows can
-    never corrupt the Kalshi book — venue order rows stay in their own
-    journals. Every attempt (success, refusal, halt) gets TWO rows:
-    "planned" at the start plus the terminal outcome, with price,
-    size, fees per leg, and net edge at execution. `live`
-    selects the env tag: "prod" for real orders, "paper" otherwise.
-    """
-    # One literal: the caller's event can never clobber the
-    # lot-safety fields (only kind="order"/"close_pnl" move lots in
-    # live_trade.py's reconstruction; these rows are kind="note").
-    row = {**event,
-           "ts": datetime.now(timezone.utc).isoformat(),
-           "kind": "note", "thesis": THESIS,
-           "env": "prod" if live else "paper"}
-    if "note" not in row:
-        row["note"] = (f"pair {row.get('pair_id', '?')}: "
-                       f"{row.get('outcome', '?')}")
-    LIVE_JOURNAL.parent.mkdir(parents=True, exist_ok=True)
-    with open(LIVE_JOURNAL, "a") as f:
-        f.write(json.dumps(row) + "\n")
-
-
 def _load_registry():
     if not PAIRS_FILE.exists():
         return []
@@ -259,28 +232,55 @@
     return v.lower() if v else None
 
 
+def _slugs_conflict(a, b):
+    """True when two rows' PMUS slugs prove they are different pairs.
+
+    Same-field slugs must agree when both rows carry them (yes-vs-yes,
+    no-vs-no, pmus_slug-vs-pmus_slug). A bare `pmus_slug` (the
+    promotion-schema single slug) must equal one of the other row's
+    slugs when that row carries any — a candidate naming a third
+    contract must not merge its status/verdict onto the registry
+    row's slugs. Slugs are normalized, so a whitespace-only slug
+    counts as absent, never as evidence. A row carrying no slugs at
+    all never conflicts on slugs (it matches on ticker/name alone).
+    """
+    sa = {k: _norm_str(a.get(k)) for k in
+          ("pmus_slug", "pmus_yes_slug", "pmus_no_slug")}
+    sb = {k: _norm_str(b.get(k)) for k in
+          ("pmus_slug", "pmus_yes_slug", "pmus_no_slug")}
+    for key in ("pmus_slug", "pmus_yes_slug", "pmus_no_slug"):
+        va, vb = sa[key], sb[key]
+        if va and vb and va != vb:
+            return True
+    for x, y in ((sa, sb), (sb, sa)):
+        px = x["pmus_slug"]
+        if px and not y["pmus_slug"]:
+            other = {y["pmus_yes_slug"], y["pmus_no_slug"]} - {None}
+            if other and px not in other:
+                return True
+    return False
+
+
 def _same_identity(a, b):
     """True when two pair records are the same pair (a later row
     supersedes the earlier one). Tickers are the strong identity:
-    when both rows carry one, they must agree — and each PMUS slug
-    field is compared against ITSELF (yes-vs-yes, no-vs-no), so a
-    REJECTED row carrying only a no_slug still matches the VERIFIED
+    when both rows carry one, they must agree — and the PMUS slugs
+    must not conflict (each slug field compared against ITSELF, plus
+    a bare `pmus_slug` must match one of the other row's slugs), so
+    a REJECTED row carrying only a no_slug still matches the VERIFIED
     row, while two distinct pairs sharing a ticker but differing on
     either slug stay distinct. When at most one row carries a
-    ticker, equal names match. A row missing a field never blocks a
-    match on the field it does carry."""
+    ticker, equal names match (again, unless the slugs conflict).
+    A row missing a field never blocks a match on the field it does
+    carry."""
     ta, tb = _norm_ticker(a.get("kalshi_ticker")), _norm_ticker(b.get("kalshi_ticker"))
     if ta and tb:
         if ta != tb:
             return False
-        for key in ("pmus_yes_slug", "pmus_no_slug"):
-            va, vb = a.get(key), b.get(key)
-            if va and vb and va != vb:
-                return False
-        return True
+        return not _slugs_conflict(a, b)
     na, nb = _norm_name(a.get("name")), _norm_name(b.get("name"))
     if na and nb and na == nb:
-        return True
+        return not _slugs_conflict(a, b)
     return False
 
 
@@ -292,14 +292,33 @@
     `name`, `resolution`, or yes/no slugs — must not erase the
     registry row's identity fields: wholesale replacement made 6 of
     13 registry pairs unfindable by name (FOMC H25/H0, OH/GA/MN/NH
-    Senate) and degraded their verify record to the sparse row."""
+    Senate) and degraded their verify record to the sparse row.
+
+    One exception: `settlement_equivalence` is a verdict on the
+    wording, not an identity field. A later row that CHANGES any
+    wording field (resolution / kalshi_rules / pmus_description)
+    without re-asserting the verdict drops the old one — the verdict
+    was about the old wording, and keeping it would let a stale
+    EQUIVALENT survive a rewrite. An explicit None/blank verdict on
+    the later row withdraws it outright. (A `divergence` note is
+    never cleared by merge: fail-closed.)"""
     merged = dict(old)
+    wording_changed = any(
+        _norm_str(new.get(k)) is not None
+        and _norm_str(new.get(k)) != _norm_str(old.get(k))
+        for k in ("resolution", "kalshi_rules", "pmus_description"))
     for k, v in new.items():
         if v is None:
             continue
         if isinstance(v, str) and not v.strip():
             continue
         merged[k] = v
+    if "settlement_equivalence" in new \
+            and _norm_str(new.get("settlement_equivalence")) is None:
+        merged.pop("settlement_equivalence", None)
+    elif wording_changed \
+            and _norm_str(new.get("settlement_equivalence")) is None:
+        merged.pop("settlement_equivalence", None)
     return merged
 
 
@@ -361,7 +380,8 @@
         return exact_ticker[0]
     if len(exact_ticker) > 1:
         return None
-    subs = [p for p in records if k in (p.get("name") or "").lower()]
+    subs = [p for p in records
+            if k in (_norm_name(p.get("name")) or "")]
     if len(subs) == 1:
         return subs[0]
     return None
@@ -457,12 +477,32 @@
     if pair.get("verified"):
         evidence["verified"] = pair.get("verified")
         reasons.append(f"verified {pair.get('verified')}")
+    # Divergence / non-equivalence wording anywhere fails closed —
+    # compiled once here because the dict-supersession check below
+    # scans pool records with the same pattern before step (c)
+    # scans the dict's own text.
+    neg = re.compile(r"\b(diverg\w*|non[\s\-]?equivalent"
+                     r"|inequivalent|not\s+\w+\s+equivalent"
+                     r"|not\s+equivalent|never\s+equivalent"
+                     r"|no\s+equivalence|almost\s+equivalent"
+                     r"|nearly\s+equivalent|hardly\s+equivalent"
+                     r"|barely\s+equivalent|partially\s+equivalent"
+                     r"|whether\s+equivalent|unverified\s+whether"
+                     r")\b")
     # A dict input carries its own docs — cross-check it against
-    # the deduped record pool: a later REJECTED row for the same
-    # pair (same identity, different object) supersedes the dict's
-    # claim even if the dict itself still says VERIFIED. (For
-    # name/ticker inputs the pair IS the deduped record, so the
-    # `is not pair` guard skips this.)
+    # the deduped record pool: a later row for the same pair (same
+    # identity, different object) supersedes the dict's claim even
+    # if the dict itself still says VERIFIED. (For name/ticker
+    # inputs the pair IS a deduped record, so the `is not pair`
+    # guard skips the identical object — the loop still runs
+    # against the pool's other matches, if any.) EVERY matching
+    # pool record is checked — no early break: the dedup can hold
+    # two records for one identity, and the first match being
+    # VERIFIED must not hide a second REJECTED one. A matching pool
+    # record also vetoes on its own fail-closed signals (a
+    # divergence note, a non-EQUIVALENT structured verdict, or
+    # divergence wording in its text), even when its status is
+    # still VERIFIED.
     for _known in _deduped_records():
         if _known is not pair and _same_identity(_known, pair):
             if _known.get("status") != "VERIFIED":
@@ -472,18 +512,42 @@
                     f"claim is superseded")
                 return {"pair": label, "verdict": "FAIL",
                         "reasons": reasons, "evidence": evidence}
-            break
+            if _known.get("divergence"):
+                reasons.append(
+                    "FAIL: a later record for this pair carries a "
+                    "divergence note: "
+                    f"{str(_known.get('divergence'))[:160]}")
+                return {"pair": label, "verdict": "FAIL",
+                        "reasons": reasons, "evidence": evidence}
+            _sev = _known.get("settlement_equivalence")
+            if _sev is not None and (not isinstance(_sev, str)
+                                     or _sev.strip().upper()
+                                     != "EQUIVALENT"):
+                reasons.append(
+                    "FAIL: a later record for this pair has "
+                    f"settlement_equivalence {_sev!r} — not an "
+                    f"EQUIVALENT verdict")
+                return {"pair": label, "verdict": "FAIL",
+                        "reasons": reasons, "evidence": evidence}
+            _known_raw = " ".join(
+                _norm_str(_known.get(k)) or ""
+                for k in ("resolution", "kalshi_rules",
+                          "pmus_description", "notes")).lower()
+            if neg.search(_known_raw):
+                reasons.append(
+                    "FAIL: a later record for this pair states "
+                    "divergence / non-equivalence")
+                return {"pair": label, "verdict": "FAIL",
+                        "reasons": reasons, "evidence": evidence}
 
     # (b) Both resolution wordings attached. Non-string values
-    # (e.g. a JSON number) are treated as absent, never .lower()'d.
-    def _str_field(key):
-        v = pair.get(key)
-        return v if isinstance(v, str) else ""
-
-    resolution = _str_field("resolution")
-    kalshi_rules = _str_field("kalshi_rules")
-    pmus_desc = _str_field("pmus_description")
-    notes = _str_field("notes")
+    # (e.g. a JSON number) and whitespace-only strings are treated
+    # as absent, never .lower()'d — a blank wording must not pass
+    # step (b) on truthiness alone.
+    resolution = _norm_str(pair.get("resolution")) or ""
+    kalshi_rules = _norm_str(pair.get("kalshi_rules")) or ""
+    pmus_desc = _norm_str(pair.get("pmus_description")) or ""
+    notes = _norm_str(pair.get("notes")) or ""
     if kalshi_rules and pmus_desc:
         evidence["wordings"] = "kalshi_rules + pmus_description"
         reasons.append("both resolution wordings attached "
@@ -528,14 +592,6 @@
                 "evidence": evidence}
     raw = " ".join([resolution, kalshi_rules, pmus_desc,
                      notes]).lower()
-    neg = re.compile(r"\b(divergent|non[\s\-]?equivalent"
-                     r"|inequivalent|not\s+\w+\s+equivalent"
-                     r"|not\s+equivalent|never\s+equivalent"
-                     r"|no\s+equivalence|almost\s+equivalent"
-                     r"|nearly\s+equivalent|hardly\s+equivalent"
-                     r"|barely\s+equivalent|partially\s+equivalent"
-                     r"|whether\s+equivalent|unverified\s+whether"
-                     r")\b")
     if neg.search(raw):
         reasons.append("FAIL: record states divergence / "
                        "non-equivalence")
@@ -967,25 +1023,43 @@
 
 
 def _live_note_fields(pair, plan, count, outcome, live, extra=None,
-                      fee_count=None, extra_fees_c=0.0):
+                      fee_count=None, extra_fees_c=0.0,
+                      executed_count=None, run_id=None):
     """Structured fields for a live-journal note row (price, size,
-    fees per leg, net edge at execution). `fee_count` is the contract
-    count the per-order Kalshi fee was ceil'd on (the FILLED leg
-    count on partial fills, not the requested count — Kalshi charges
-    on filled contracts). A fee_count below 1 logs a 0.0 Kalshi fee
-    instead of dividing by zero (an aborted/zero-fill row has no
-    Kalshi fee to report).
+    fees per leg, net edge at execution), mirrored into the shared
+    live journal (results/live_trades.jsonl, existing schema) as a
+    kind="note" row. Note rows are ignored by the P&L reconstruction
+    in live_trade.py (only kind="order"/"close_pnl" move lots), so
+    pair-level rows can never corrupt the Kalshi book — venue order
+    rows stay in their own journals.
+
+    Two counts, kept apart on purpose:
+    - `fee_count` is the contract count the per-order Kalshi fee
+      was ceil'd on (the FILLED leg count on partial fills, not
+      the requested count — Kalshi charges on filled contracts).
+      It sets the per-pair fee/edge basis: `fees_c_per_pair` and
+      `net_edge_c` on one row always describe the same quantity.
+      A fee_count below 1 logs a 0.0 Kalshi fee instead of
+      dividing by zero.
+    - `executed_count` is the contracts actually executed, and is
+      the ONLY basis for `fees_c_total`: per-pair fees x
+      executed_count, plus extra_fees_c (0.0 when nothing
+      executed). It defaults to the fee_count basis (the filled
+      count) — callers MUST pass 0 for rows where nothing
+      executed (planned / dry-run-ok / abort / manual), or the
+      row would claim full-fill fees for zero fills.
     `net_edge_c` is recomputed at the logged fee_count whenever it
     differs from the requested count, so the edge and the fees on
     the same row always describe the same fill (the plan edge was
-    computed at the requested count). `fee_count` is logged on the
-    row so the basis is auditable.
+    computed at the requested count). `fee_count` and
+    `executed_count` are both logged on the row so the basis is
+    auditable.
     `extra_fees_c` records fees paid beyond the per-pair figure —
     the leg-1 PMUS buy fees on unwound shares plus the unwind sell
-    fees — so unwound trades never hide fees paid. `fees_c_total`
-    is the total fees actually paid on the executed quantity:
-    per-pair fees x fee_count, plus extra_fees_c (0.0 when nothing
-    executed). Fees use today's regime (the live trade date)."""
+    fees — so unwound trades never hide fees paid.
+    `run_id` is the per-attempt nonce (execute_pair mints one per
+    call); it defaults to the per-process _RUN_ID. Fees use
+    today's regime (the live trade date)."""
     kl, pl = plan["kalshi_leg"], plan["pmus_leg"]
     fc = fee_count if fee_count is not None else count
     if not isinstance(fc, (int, float)) or isinstance(fc, bool) or fc < 1:
@@ -1001,10 +1075,11 @@
                        - (k_fee + p_fee), 2)
     else:
         edge_c = plan["edge_c"]
-    fees_total = round((k_fee + p_fee) * fc_paid + extra_fees_c, 2)
+    executed = executed_count if executed_count is not None else fc_paid
+    fees_total = round((k_fee + p_fee) * executed + extra_fees_c, 2)
     row = {
         "pair_id": f"{pair['name']}|dir{plan['direction']}|{count}x"
-                   f"|{_RUN_ID}",
+                   f"|{run_id or _RUN_ID}",
         "pair": pair["name"], "direction": plan["direction"],
         "outcome": outcome,
         "kalshi_leg": {"ticker": kl["ticker"], "side": kl["side"],
@@ -1013,7 +1088,8 @@
         "pmus_leg": {"slug": pl["slug"], "action": pl["action"],
                      "price_c": pl["price_c"],
                      "fee_c_per_share": p_fee},
-        "count": count, "fee_count": fc, "net_edge_c": edge_c,
+        "count": count, "fee_count": fc, "executed_count": executed,
+        "net_edge_c": edge_c,
         "fees_c_per_pair": round(k_fee + p_fee, 2),
         "extra_fees_c": round(extra_fees_c, 2),
         "fees_c_total": fees_total,
@@ -1025,7 +1101,20 @@
     }
     if extra:
         row.update(extra)
-    journal_live_note(row, live)
+    # Mirror into the shared live journal as a kind="note" row.
+    # One literal: the event can never clobber the lot-safety
+    # fields (only kind="order"/"close_pnl" move lots in
+    # live_trade.py's reconstruction; these rows are kind="note").
+    note_row = {**row,
+                "ts": datetime.now(timezone.utc).isoformat(),
+                "kind": "note", "thesis": THESIS,
+                "env": "prod" if live else "paper"}
+    if "note" not in note_row:
+        note_row["note"] = (f"pair {note_row.get('pair_id', '?')}: "
+                            f"{note_row.get('outcome', '?')}")
+    LIVE_JOURNAL.parent.mkdir(parents=True, exist_ok=True)
+    with open(LIVE_JOURNAL, "a") as f:
+        f.write(json.dumps(note_row) + "\n")
     return row
 
 
@@ -1059,6 +1148,12 @@
     Returns (price_c, edge_c), or (None, None) when the Kalshi leg
     is not retryable at size.
     """
+    # leg1_price_c is the fixed input to the edge recompute: a
+    # None/NaN/bool/string here would raise inside _retry_edge_now
+    # while leg 1 is open, breaking the NEVER-raises contract.
+    leg1_price_c = _px(leg1_price_c)
+    if leg1_price_c is None:
+        return None, None
     if not isinstance(leg2_count, (int, float)) \
             or isinstance(leg2_count, bool) \
             or not math.isfinite(leg2_count) or leg2_count < 1:
@@ -1070,12 +1165,11 @@
     if direction == "A":
         px, depth = _px(ya), _sz(ya_sz)
     else:
-        # 100 - yb only after confirming yb is a real number: a
-        # string/bool/NaN must never reach the subtraction.
-        yb_num = yb if (isinstance(yb, (int, float))
-                        and not isinstance(yb, bool)
-                        and math.isfinite(yb)) else None
-        px = _px(100 - yb_num) if yb_num is not None else None
+        # _px rejects non-numbers/bools/NaN/out-of-bounds first, so
+        # 100 - yb can never see a bad value; for yb in (0, 100)
+        # the NO ask 100 - yb is already in (0, 100).
+        yb_c = _px(yb)
+        px = (100 - yb_c) if yb_c is not None else None
         depth = _sz(yb_sz)
     if px is None or depth is None or depth < leg2_count:
         return None, None
@@ -1117,15 +1211,28 @@
     """
     kl, pl = plan["kalshi_leg"], plan["pmus_leg"]
     c = kalshi.client()
-    pid = (f"{pair['name']}|dir{plan['direction']}|{count}x|{_RUN_ID}")
+    # One nonce per ATTEMPT (not per process): repeated
+    # execute_pair calls in one process with the same
+    # pair/direction/count must never collide on pair_id.
+    run_id = uuid.uuid4().hex[:8]
+    pid = (f"{pair['name']}|dir{plan['direction']}|{count}x|{run_id}")
 
     def abort(stage, reason):
-        journal_pair({"etype": "abort", "pair_id": pid,
-                      "stage": stage, "reason": reason})
-        # fee_count=0: aborts happen before any placement (or with
-        # no fill), so no fees were paid on this attempt.
-        _live_note_fields(pair, plan, count, f"aborted:{stage}", live,
-                          {"reason": reason}, fee_count=0)
+        try:
+            journal_pair({"etype": "abort", "pair_id": pid,
+                          "stage": stage, "reason": reason})
+        except OSError:
+            pass
+        # executed_count=0: aborts happen before any placement (or
+        # with no fill), so no fees were paid on this attempt. The
+        # per-pair fee/edge basis stays at the plan count, so the
+        # row's fees_c_per_pair and net_edge_c still agree.
+        try:
+            _live_note_fields(pair, plan, count, f"aborted:{stage}",
+                              live, {"reason": reason},
+                              executed_count=0, run_id=run_id)
+        except OSError:
+            pass
         print(f"PAIR ABORTED [{stage}]: {reason}")
         return False, "aborted"
 
@@ -1133,13 +1240,21 @@
         # Print FIRST: a journal-write OSError must never suppress
         # the operator alert.
         print(f"MANUAL INTERVENTION REQUIRED: {reason}")
-        journal_pair({"etype": "UNWIND_FAILED", "pair_id": pid,
-                      "reason": reason})
-        # fee_count=0: a manual case is unverifiable by definition,
-        # so no fee total is claimed — the pair journal holds the
-        # ambiguity, not a made-up number.
-        _live_note_fields(pair, plan, count, "MANUAL_INTERVENTION", live,
-                          {"reason": reason}, fee_count=0)
+        try:
+            journal_pair({"etype": "UNWIND_FAILED", "pair_id": pid,
+                          "reason": reason})
+        except OSError:
+            pass
+        # executed_count=0: a manual case is unverifiable by
+        # definition, so no fee total is claimed — the pair journal
+        # holds the ambiguity, not a made-up number.
+        try:
+            _live_note_fields(pair, plan, count,
+                              "MANUAL_INTERVENTION", live,
+                              {"reason": reason}, executed_count=0,
+                              run_id=run_id)
+        except OSError:
+            pass
         return False, "manual"
 
     journal_pair({"etype": "plan", "pair_id": pid,
@@ -1147,7 +1262,8 @@
                   "edge_c": plan["edge_c"],
                   "kalshi_leg": kl, "pmus_leg": pl,
                   "live": live})
-    _live_note_fields(pair, plan, count, "planned", live)
+    _live_note_fields(pair, plan, count, "planned", live,
+                      executed_count=0, run_id=run_id)
 
     # Dry preflight both legs: catches refusals before capital commits.
     # Runs in dry-run mode too (these are dry checks). On a clean
@@ -1224,6 +1340,7 @@
                       "stage": dry_stage, "reason": dry_reason,
                       "fresh_edge_c": plan["edge_c"],
                       "direction": plan["direction"],
+                      "kalshi_leg": kl, "pmus_leg": pl,
                       "note": "re-attempting dry preflight at fresh "
                               "executable prices"})
         dry_ok, dry_stage, dry_reason = _dry_preflight()
@@ -1236,7 +1353,8 @@
               f"{kl['side'].upper()} @ {kl['price_c']}c + "
               f"pmus {pl['action']} {count}x {pl['slug']} "
               f"@ {pl['price_c']}c")
-        _live_note_fields(pair, plan, count, "dry-run-ok", live)
+        _live_note_fields(pair, plan, count, "dry-run-ok", live,
+                          executed_count=0, run_id=run_id)
         return True, "dry-run-ok"
 
     # Unwind headroom: the unwind is a fresh order subject to the
@@ -1306,13 +1424,13 @@
                       "from": count, "to": leg2_count, "note": msg})
 
     # ---- leg 2: Kalshi ----
-    def _place_leg2(price_c, n):
+    def _place_leg2(price_c):
         return _attempt(
             "kalshi leg",
             lambda: kalshi.place(c, kl["ticker"], kl["side"], kl["action"],
-                                 n, price_c, THESIS, True, True))
+                                 leg2_count, price_c, THESIS, True, True))
 
-    ok2, ambig2, reason2 = _place_leg2(kl["price_c"], leg2_count)
+    ok2, ambig2, reason2 = _place_leg2(kl["price_c"])
     if not ok2 and not ambig2:
         # Clean refusal of leg 2 with leg 1 filled (Nov 4 rule):
         # retry ONCE at the fresh Kalshi leg-2 price in the SAME
@@ -1336,7 +1454,7 @@
                                   "at the fresh executable price"})
             kl = dict(kl, price_c=fresh_px)
             plan = dict(plan, kalshi_leg=kl, edge_c=edge_now)
-            ok2, ambig2, reason2 = _place_leg2(fresh_px, leg2_count)
+            ok2, ambig2, reason2 = _place_leg2(fresh_px)
         else:
             journal_pair({"etype": "retry_declined", "pair_id": pid,
                           "stage": "leg2", "reason": reason2,
@@ -1426,7 +1544,7 @@
             print(f"PAIR ABORTED: leg 2 failed, leg-1 fill {excess:g}x "
                   f"(< 1 share, not unwindable); 0x hedged")
             _live_note_fields(pair, plan, count, outcome, live,
-                              fee_count=0,
+                              executed_count=0, run_id=run_id,
                               extra_fees_c=pmus_fee_cents(
                                   pl["price_c"] / 100) * excess)
             return False, "aborted"
@@ -1444,7 +1562,8 @@
         _live_note_fields(pair, plan, count, "complete", live,
                           {"leg2_filled": round(signed, 4),
                            "hedged_qty": round(signed, 4)},
-                          fee_count=max(1, int(math.floor(signed + 1e-9))))
+                          fee_count=max(1, int(math.floor(signed + 1e-9))),
+                          run_id=run_id)
         return True, "complete"
     # Unwind the unhedged PMUS excess (keeps the hedged `signed` shares).
     # Floor, not round, everywhere: banker's rounding (round(2.5) == 2)
@@ -1473,7 +1592,8 @@
                           "aborted:leg2-failed-unwound", live,
                           {"unwound_qty": uw_qty,
                            "unwind_price_c": uw_px},
-                          fee_count=0, extra_fees_c=_uw_fees)
+                          executed_count=0, run_id=run_id,
+                          extra_fees_c=_uw_fees)
         return False, "aborted"
     # The unwind sells whole shares only: a fractional remainder
     # (excess - unwound_qty) stays unhedged as dust — logged, and
@@ -1491,7 +1611,7 @@
                        "unwound_qty": uw_qty,
                        "unwind_price_c": uw_px},
                       fee_count=max(1, int(math.floor(signed + 1e-9))),
-                      extra_fees_c=_uw_fees)
+                      run_id=run_id, extra_fees_c=_uw_fees)
     return True, "complete-after-unwind"
 
 
@@ -1501,9 +1621,14 @@
     Returns (ok, reason, px, qty): (True, ...) only when the unwind
     verifiably reduced the position by the full qty — px/qty are the
     unwind price and whole-share qty, so the caller can journal the
-    unwind's fees. Returns (False, reason, None, 0) otherwise:
-    partial unwinds, unverifiable unwinds, and refusals all need
-    eyes, never a silent ok.
+    unwind's fees. px is the OBSERVED bid at unwind time — the
+    expected execution price (the order itself is limited 1c under
+    it, so the fill takes the best available price, normally the
+    bid); returning the limit price would misstate the journaled
+    unwind price and its price-dependent fee by a tick. Returns
+    (False, reason, None, 0) otherwise: partial unwinds,
+    unverifiable unwinds, and refusals all need eyes, never a
+    silent ok.
     """
     # Floor, not round: never attempt to sell more than held (an
     # over-size unwind would be rejected, leaving the leg open).
@@ -1547,7 +1672,9 @@
         return False, (f"partial unwind: reduced {reduced:g} of {qty} -- "
                        f"remainder may be resting GTC, MANUAL CHECK "
                        f"REQUIRED"), None, 0
-    return True, f"unwound {qty}x", px, qty
+    # px returned is the observed bid (expected fill), not the
+    # limit sent (bid - 1): the fill takes the best available price.
+    return True, f"unwound {qty}x", bid, qty
 
 
 
@@ -1800,6 +1927,29 @@
                              "PMUS: X happens. Non-equivalent."))
     check("verify FAIL on 'non-equivalent' wording",
           v_non["verdict"] == "FAIL")
+    # ---- round-6 fixes (Carbon review #5, 2026-11-22) ----
+    # "divergence" / "diverge" wording anywhere fails closed — the
+    # neg regex used to match only "divergent".
+    v_divg = verify_pair(dict(
+        equiv, notes="material divergence on recount"))
+    check("verify FAIL on 'divergence' wording in notes",
+          v_divg["verdict"] == "FAIL")
+    v_divg2 = verify_pair(dict(
+        equiv, resolution="Kalshi: X. PMUS: X. Equivalent. "
+                          "Rules diverge on settlement."))
+    check("verify FAIL on 'diverge' wording in resolution",
+          v_divg2["verdict"] == "FAIL")
+    # Whitespace-only wordings are absent, not attached: a record
+    # relying on kalshi_rules + pmus_description with blank values
+    # (and no both-venues `resolution`) must fail at step (b), not
+    # sail through on truthiness and fail later at step (c).
+    v_blank = verify_pair(dict(equiv, resolution="Kalshi: X happens.",
+                               kalshi_rules="   ",
+                               pmus_description="   "))
+    check("verify FAIL at step (b) on whitespace-only wordings",
+          v_blank["verdict"] == "FAIL"
+          and any("resolution wordings not attached" in r
+                  for r in v_blank["reasons"]))
     # Missing/corrupt S-039 dataset fails closed (registry claims were
     # already overturned once; an unavailable cross-check is not a pass).
     _old_s39 = S39_FILE
@@ -1935,6 +2085,14 @@
         check("_fresh_kalshi_leg2 refuses a failed book read",
               _fresh_kalshi_leg2(None, "KX-SYNTH", "A", 1, 38)
               == (None, None))
+        # A bad leg-1 price must not raise mid-retry while leg 1 is
+        # open: _retry_edge_now does arithmetic on it unchecked.
+        kalshi.top_of_book = lambda c, t: (50, 52, 10, 10)
+        for _bad_leg1 in (None, float("nan"), "38", True):
+            check(f"_fresh_kalshi_leg2 refuses leg-1 price "
+                  f"{_bad_leg1!r}",
+                  _fresh_kalshi_leg2(None, "KX-SYNTH", "A", 1,
+                                     _bad_leg1) == (None, None))
     finally:
         kalshi.top_of_book = _saved_top
     # verify FAILs a record missing its PMUS no_slug (unquotable).
@@ -1943,6 +2101,44 @@
           v_noslug["verdict"] == "FAIL")
     # verify FAILs a dict whose identity was later REJECTED in the
     # candidate pool, even though the dict itself says VERIFIED.
+    # ---- round-6 fixes (Carbon review #5, 2026-11-22) ----
+    # _same_identity must look at `pmus_slug`: a bare promotion
+    # slug naming a third contract is a different pair, and a
+    # whitespace-only slug is absent, never evidence.
+    _reg_row = {"kalshi_ticker": "KX-SYNTH", "pmus_yes_slug": "py",
+                "pmus_no_slug": "pn"}
+    check("_same_identity: bare pmus_slug equal to yes_slug matches",
+          _same_identity(_reg_row, {"kalshi_ticker": "KX-SYNTH",
+                                    "pmus_slug": "py"}))
+    check("_same_identity: bare pmus_slug naming a third contract "
+          "does not match",
+          not _same_identity(_reg_row, {"kalshi_ticker": "KX-SYNTH",
+                                        "pmus_slug": "other"}))
+    check("_same_identity: whitespace-only slug is absent",
+          _same_identity(_reg_row, {"kalshi_ticker": "KX-SYNTH",
+                                    "pmus_yes_slug": "   ",
+                                    "status": "REJECTED"}))
+    # _merge_records: a stale EQUIVALENT verdict does not survive a
+    # wording change that fails to re-assert it.
+    _m_old = {"resolution": "Kalshi: X. PMUS: X. Equivalent.",
+              "settlement_equivalence": "EQUIVALENT",
+              "status": "VERIFIED"}
+    check("_merge_records drops a stale verdict on changed wording",
+          "settlement_equivalence" not in _merge_records(
+              _m_old, {"resolution": "Kalshi: Y. PMUS: Y."}))
+    check("_merge_records keeps a re-asserted verdict",
+          _merge_records(
+              _m_old, {"resolution": "Kalshi: Y. PMUS: Y.",
+                       "settlement_equivalence": "EQUIVALENT"}
+              ).get("settlement_equivalence") == "EQUIVALENT")
+    check("_merge_records keeps the verdict on unchanged wording",
+          _merge_records(
+              _m_old, {"resolution": "Kalshi: X. PMUS: X. "
+                                    "Equivalent."}
+              ).get("settlement_equivalence") == "EQUIVALENT")
+    check("_merge_records drops an explicitly withdrawn verdict",
+          "settlement_equivalence" not in _merge_records(
+              _m_old, {"settlement_equivalence": None}))
     import tempfile as _tf
     _old_cand = CANDIDATES_FILE
     with _tf.TemporaryDirectory(prefix="pair_trade_cand_") as _cd:
@@ -1961,6 +2157,52 @@
                   == "REJECTED")
         finally:
             globals()["CANDIDATES_FILE"] = _old_cand
+    # Dict supersession checks EVERY matching pool record (no early
+    # break) and honors the pool's own fail-closed signals: a second
+    # matching REJECTED row vetoes even when the first match is
+    # VERIFIED, and a VERIFIED pool record carrying a divergence
+    # note vetoes the dict's clean claim.
+    with _tf.TemporaryDirectory(prefix="pair_trade_sup2_") as _sd:
+        _reg2 = Path(_sd) / "pmus_pairs.json"
+        _reg2.write_text(json.dumps([
+            {"name": "DUP A", "kalshi_ticker": "KX-DUP",
+             "pmus_yes_slug": "pa", "pmus_no_slug": "qa",
+             "status": "VERIFIED",
+             "resolution": "Kalshi: X. PMUS: X. Equivalent."},
+            {"name": "DUP B", "kalshi_ticker": "KX-DUP",
+             "pmus_yes_slug": "pb", "pmus_no_slug": "qb",
+             "status": "REJECTED",
+             "resolution": "Kalshi: X. PMUS: X. Equivalent."}]))
+        _cand2 = Path(_sd) / "pair_candidates.jsonl"
+        _cand2.write_text("")
+        _old_pairs2 = PAIRS_FILE
+        globals()["PAIRS_FILE"] = _reg2
+        globals()["CANDIDATES_FILE"] = _cand2
+        try:
+            _dup = {"name": "DUP", "kalshi_ticker": "KX-DUP",
+                    "status": "VERIFIED",
+                    "resolution": "Kalshi: X. PMUS: X. Equivalent."}
+            v_dup = verify_pair(dict(_dup))
+            check("verify FAIL when a second matching pool record "
+                  "is REJECTED (no early break)",
+                  v_dup["verdict"] == "FAIL"
+                  and any("superseded" in r for r in v_dup["reasons"]))
+            _reg2.write_text(json.dumps([
+                {"name": "DUP A", "kalshi_ticker": "KX-DUP",
+                 "pmus_yes_slug": "pa", "pmus_no_slug": "qa",
+                 "status": "VERIFIED",
+                 "divergence": "rules diverge on recount",
+                 "resolution": "Kalshi: X. PMUS: X. Equivalent."}]))
+            v_div_known = verify_pair(dict(_dup, pmus_yes_slug="pa",
+                                           pmus_no_slug="qa"))
+            check("verify FAIL when a matching pool record carries "
+                  "a divergence note",
+                  v_div_known["verdict"] == "FAIL"
+                  and any("divergence note" in r
+                          for r in v_div_known["reasons"]))
+        finally:
+            globals()["PAIRS_FILE"] = _old_pairs2
+            globals()["CANDIDATES_FILE"] = _old_cand
     # Merge-on-supersede: a sparse later candidate row (promotion
     # schema: pmus_slug only, no name/resolution/slugs) must not
     # erase the registry row's identity fields. Hermetic: both files
@@ -2004,6 +2246,26 @@
                   and (_mrg_rej or {}).get("status") == "REJECTED")
             check("merged REJECTED row still fails verify",
                   verify_pair("SYNTH MERGE")["verdict"] == "FAIL")
+            # A later candidate naming a THIRD PMUS contract (bare
+            # pmus_slug equal to neither registry slug) must not
+            # merge its verdict onto the registry row's slugs: it
+            # stays a separate record.
+            _mrg_cand.write_text(json.dumps({
+                "kalshi_ticker": "KX-MERGE", "status": "VERIFIED",
+                "pmus_slug": "foreign-slug",
+                "settlement_equivalence": "EQUIVALENT",
+                "kalshi_rules": "Kalshi: Y.",
+                "pmus_description": "PMUS: Y."}) + "\n")
+            _mrg_rows = [r for r in _deduped_records()
+                         if _norm_ticker(r.get("kalshi_ticker"))
+                         == "KX-MERGE"]
+            check("foreign pmus_slug candidate stays a separate "
+                  "record",
+                  len(_mrg_rows) == 2)
+            check("foreign pmus_slug candidate does not touch the "
+                  "registry slugs",
+                  (_lookup_pair("SYNTH MERGE") or {}).get(
+                      "pmus_yes_slug") == "py")
         finally:
             globals()["PAIRS_FILE"] = _old_pairs
             globals()["CANDIDATES_FILE"] = _old_cand
@@ -2279,6 +2541,41 @@
             _pf = _row("aborted:leg2-failed-partial-fill")
             check("partial-fill abort records pmus buy fees, not zero",
                   _pf is not None and _pf.get("fees_c_total", 0) > 0)
+            # ---- round-6 fixes (Carbon review #5, 2026-11-22) ----
+            # Rows where nothing executed claim zero total fees
+            # (executed_count 0), while keeping the plan's per-pair
+            # fee/edge basis — previously "planned" logged full-fill
+            # fees and aborts zeroed the Kalshi leg fee.
+            _planned = [r for r in live_rows
+                        if r.get("outcome") == "planned"]
+            check("planned rows claim zero total fees (nothing "
+                  "executed)",
+                  len(_planned) >= 1 and all(
+                      r.get("fees_c_total") == 0.0
+                      and r.get("executed_count") == 0
+                      for r in _planned))
+            _dro = _row("dry-run-ok")
+            check("dry-run-ok row claims zero total fees",
+                  _dro is not None
+                  and _dro.get("fees_c_total") == 0.0
+                  and _dro.get("executed_count") == 0)
+            check("unwound abort keeps the plan Kalshi fee per "
+                  "contract (not 0.0) with the plan edge",
+                  _uw is not None
+                  and _uw.get("kalshi_leg", {}).get(
+                      "fee_c_per_contract", 0) > 0
+                  and _uw.get("net_edge_c") == 7.0)
+            # The unwind journals the observed bid (expected fill),
+            # not the limit sent 1c under it (fake bbo bid is 36).
+            check("unwind journals the observed bid, not the limit",
+                  _cau is not None
+                  and _cau.get("unwind_price_c") == 36)
+            # Repeated execute_pair calls in one process mint
+            # distinct pair_ids (per-attempt nonce, not per-process).
+            check("repeated execute_pair calls mint distinct "
+                  "pair_ids",
+                  len({r.get("pair_id") for r in _planned})
+                  == len(_planned) and len(_planned) >= 2)
             pair_rows = [json.loads(l) for l in
                          (_tmp / "pair_trades.jsonl").read_text()
                          .splitlines() if l.strip()]

```


## Review

### 1. BLOCKERs

* **Case-sensitive slug comparison breaks cross-schema matching on uppercase slugs:**
  ```python
  +    sa = {k: _norm_str(a.get(k)) for k in
  +          ("pmus_slug", "pmus_yes_slug", "pmus_no_slug")}
  ```
  Unless `_norm_str` lowercases (unlike `_norm_ticker` and `_norm_name`, which explicitly `.lower()`), `_slugs_conflict` does case-sensitive comparisons. If a candidate record writes mixed/upper-case slugs while the registry has lowercase, `va != vb` evaluates True, `_same_identity` returns False, and a `REJECTED` candidate fails to supersede a `VERIFIED` registry pair—allowing a rejected/divergent pair to pass `verify_pair` and trade.

* **Overbroad regex `\bdiverg\w*\b` false-positives on standard contract boilerplate:**
  ```python
  +    neg = re.compile(r"\b(diverg\w*|non[\s\-]?equivalent"
  ```
  Matching `diverg\w*` across full `kalshi_rules` and `pmus_description` will trigger a hard `FAIL` on any market whose underlying resolution criteria mention "divergence" (e.g., macro/Fed projections, technical indicators, poll divergence) even when both venues have identical rules and `settlement_equivalence == "EQUIVALENT"`.

---

### 2. MINORs

* **Case-sensitivity mismatch on `k` in `_lookup_pair`:**
  ```python
  -    subs = [p for p in records if k in (p.get("name") or "").lower()]
  +    subs = [p for p in records
  +            if k in (_norm_name(p.get("name")) or "")]
  ```
  Verify `k` is already normalized via `_norm_name` (whitespace-collapsed and lowercased) earlier in `_lookup_pair`; if `k` was only `.lower().strip()`'d, internal multi-space queries will no longer match `_norm_name(...)`.

* **Unwind price assumes zero slippage past top-of-book bid:**
  ```python
  +    return True, f"unwound {qty}x", bid, qty
  ```
  If `qty` exceeds top-of-book bid size and sweeps 1c deeper to `bid - 1` (the limit price), logging `bid` instead of actual fill VWAP (or conservative `px`) slightly misstates unwind price and fees by up to 1 tick.

* **Swallowing `OSError` on `plan` / `complete` journals is inconsistent with `abort` / `manual`:**
  `abort()` and `manual()` wrap `journal_pair` and `_live_note_fields` in `try ... except OSError: pass`, whereas line 1562 (`complete`), line 1592 (`aborted:leg2-failed-unwound`), and line 1611 (`complete-after-unwind`) are bare. A disk-full `OSError` at line 1562 will crash `execute_pair` with an unhandled exception *after* both legs have filled live.

---

### 2b. PONYTAIL pass

* **Redundant `if / elif` branch in `_merge_records` (lines 306–312):**
  ```python
  +    if "settlement_equivalence" in new \
  +            and _norm_str(new.get("settlement_equivalence")) is None:
  +        merged.pop("settlement_equivalence", None)
  +    elif wording_changed \
  +            and _norm_str(new.get("settlement_equivalence")) is None:
  +        merged.pop("settlement_equivalence", None)
  ```
  Both branches test `_norm_str(new.get("settlement_equivalence")) is None` and perform the exact same `.pop()`. Collapse into:
  ```python
  if ("settlement_equivalence" in new or wording_changed) \
          and _norm_str(new.get("settlement_equivalence")) is None:
      merged.pop("settlement_equivalence", None)
  ```

* **Dead module-level `_RUN_ID`:**
  `execute_pair` now mints `run_id = uuid.uuid4().hex[:8]` per call and passes it to every `_live_note_fields` call; `journal_live_note` was deleted. Unless `_RUN_ID` has another caller outside the diff, delete module-level `_RUN_ID` and make `run_id` a required arg (or `pid` passed directly) to `_live_note_fields` instead of maintaining a fallback `run_id or _RUN_ID`.

* **Duplicated validation logic in `verify_pair` (lines 515–541):**
  The loop over `_deduped_records()` re-implements the `divergence`, `settlement_equivalence`, and `neg.search(...)` checks that `verify_pair` already runs on `pair` 40 lines later. Extract a 10-line `_veto_reason(rec)` helper and call it on both `_known` and `pair`.

---

### 3. Missing context

* **External callers of `journal_live_note`:** Removed from `pair_trade.py` (lines 194–219). Cannot verify from this diff whether external scripts, CLI wrappers, or tests import `journal_live_note` from `pair_trade`.
* **Definitions of `_norm_str`, `_norm_name`, `_px`:** Needed to confirm whether `_norm_str` preserves case, how `_norm_name` handles internal whitespace, and whether `_px` accepts floats or strictly ints in `(0, 100)`.
* **`_RUN_ID` usage elsewhere in `pair_trade.py`:** Needed to confirm if `_RUN_ID` is now completely dead code.

VERDICT: BLOCKER

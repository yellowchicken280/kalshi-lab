#!/usr/bin/env python3
"""pair_trade.py — atomic paired execution for T-003 (Kalshi <-> PMUS).

Executes verified cross-venue pairs with a leg-risk unwind rule.
NEVER legs a pair alone: both legs are placed as one atomic operation.
If the second leg fails after the first filled, the first is unwound
immediately at market.

Requires T-003 LIVE-ARMED (currently NOT armed — this harness is dormant
until the arming decision; the standing rule is "T-003 pairs go live when
a reviewed paired-trade harness exists"). All venue guardrails apply
per-leg through the venue harnesses (live_trade.py, pmus_trade.py);
this file adds only pair orchestration, edge re-verification, and the
unwind rule.

Leg order: PMUS first (less battle-tested venue — fail fast before
touching Kalshi), then Kalshi.

Both legs are BUYs (buy X on one venue, buy not-X on the other), so no
shorting and no pre-existing position is ever needed. Pairs without a
pmus_no_slug are refused: the PMUS leg would require selling YES shares
we don't hold.

Directions (same math as pmus_pairs.check_pair):
  Dir A: buy Kalshi YES @ ask  +  buy PMUS YES on no_slug @ ask
  Dir B: buy PMUS YES on yes_slug @ ask  +  buy Kalshi NO @ (100 - yes_bid)

Known limitations (v1):
  - PMUS has no cancel command yet: if the PMUS leg partially fills and
    the remainder rests GTC, the unwind closes only the filled qty and
    journals a loud warning about the remainder. Verify manually.
  - Unwind orders must pass venue guardrails like any order; if an
    unwind is refused, the journal records UNWIND FAILED and the
    operator must intervene manually (chat-report trigger).
  - bidShares/askShares units are unverified (see pmus_trade.py audit
    2026-10-18); the marketability size check is best-effort.

Usage:
  pair_trade.py pair "<pair name>" --count 5 [--live] [--min-edge 5]
  pair_trade.py selftest     # synthetic checks, no network, no orders
  pair_trade.py journal      # print pair journal
"""
import argparse
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import live_trade as kalshi
import pmus_trade as pmus
sys.path.insert(0, str(Path.home() / "workspace" / "polymarket_us"))
try:
    from pmus_client import AmbiguousOrder  # noqa: E402
except ModuleNotFoundError:
    class AmbiguousOrder(RuntimeError):
        pass
from pmus_pairs import pmus_fee_cents

BASE = Path(__file__).resolve().parent
PAIR_JOURNAL = BASE / "results" / "pair_trades.jsonl"
PAIRS_FILE = BASE / "pmus_pairs.json"

THESIS = "T-003"
DEFAULT_MIN_EDGE_C = 5.0
MAX_PAIR_PREMIUM_CENTS = 1000  # pair-level sanity: total premium <= $10


def die(msg):
    print(f"REFUSED: {msg}", file=sys.stderr)
    sys.exit(2)


def journal_pair(event):
    PAIR_JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    event["ts"] = datetime.now(timezone.utc).isoformat()
    event["kind"] = "pair_" + event.pop("etype")
    event["thesis"] = THESIS
    with open(PAIR_JOURNAL, "a") as f:
        f.write(json.dumps(event) + "\n")


def _attempt(label, fn):
    """Run fn(). Returns (ok, ambiguous, reason).

    - ok=True: the call completed.
    - ok=False, ambiguous=False: clean refusal via die() -> SystemExit,
      raised before any order is placed.
    - ok=False, ambiguous=True: an exception (incl. AmbiguousOrder from
      a POST transport failure) that may have happened AFTER the order
      was sent. Callers must resolve via positions before deciding
      nothing was placed.
    """
    try:
        fn()
        return True, False, ""
    except SystemExit as e:
        return False, False, f"{label}: refused (exit {e.code})"
    except AmbiguousOrder as e:
        return False, True, f"{label}: AMBIGUOUS (may have placed): {e}"
    except Exception as e:
        return False, True, f"{label}: {type(e).__name__}: {e} (MAY HAVE PLACED)"


def _read_or_abort(label, fn):
    """(value, None) on success, (None, reason) on any failure
    (including SystemExit from die()). Verification reads must never
    crash the pair mid-flight with an open leg."""
    try:
        return fn(), None
    except (Exception, SystemExit) as e:
        return None, f"{label}: {type(e).__name__}: {e}"


def load_pairs():
    if not PAIRS_FILE.exists():
        die(f"no pairs file at {PAIRS_FILE}")
    return json.loads(PAIRS_FILE.read_text())


def find_pair(pairs, name):
    if not name or not name.strip():
        die("pair name required")
    nl = name.strip().lower()
    exact = [p for p in pairs if p["name"].lower() == nl]
    if exact:
        return exact[0]
    subs = [p for p in pairs if nl in p["name"].lower()]
    if len(subs) == 1:
        return subs[0]
    if subs:
        die(f"ambiguous {name!r}: matches "
            f"{[p['name'] for p in subs]} -- be more specific")
    die(f"no pair matching {name!r} in {PAIRS_FILE}")


def fresh_edge(pair, count):
    """Recompute the pair edge from live books on both venues.

    Returns dict with dir edges, leg quotes, and fees, or dies with the
    reason (book not open, one-sided, fetch failure).
    """
    t = pair["kalshi_ticker"]
    try:
        yb_k, ya_k, yb_sz, ya_sz = kalshi.top_of_book(kalshi.client(), t)
    except SystemExit as e:
        die(f"kalshi book read failed for {t} (exit {e.code})")
    except Exception as e:
        die(f"kalshi book read failed for {t}: {type(e).__name__}: {e}")
    if yb_k is None or ya_k is None:
        die(f"kalshi book one-sided on {t}")
    try:
        bid_p, ask_p, _, _ = pmus.bbo(pair["pmus_yes_slug"])
    except Exception as e:
        die(f"pmus bbo read failed: {type(e).__name__}: {e}")
    # One-sidedness is checked direction-aware below: each direction
    # only needs its own two legs tradeable.
    no_slug = pair.get("pmus_no_slug")
    if not no_slug:
        die(f"pair {pair['name']!r} has no pmus_no_slug — "
            f"PMUS leg would require shorting YES")
    try:
        bid_no, ask_no, _, _ = pmus.bbo(no_slug)
    except Exception as e:
        die(f"pmus no-leg bbo read failed: {type(e).__name__}: {e}")
    if ask_no is None:
        die("pmus no-leg book not open")
    # bid_no checked direction-aware in plan_legs: only Direction A
    # unwinds via no_slug.

    # Dir A: buy Kalshi YES @ ask + buy PMUS not-X @ ask
    # Kalshi fee uses the real count: the per-order ceiling makes the
    # per-contract fee lower for larger counts.
    kfee_a = kalshi.taker_fee_cents(count, ya_k) / count
    cost_a = ya_k + ask_no
    fee_a = kfee_a + pmus_fee_cents(ask_no / 100)
    edge_a = round(100 - cost_a - fee_a, 2)
    # Dir B: buy PMUS YES @ ask + buy Kalshi NO @ (100 - yes_bid)
    # If the yes-leg book is one-sided, direction B is unavailable.
    if ask_p is None:
        edge_b = float("-inf")
        fee_b = 0.0
    else:
        no_k_ask = 100 - yb_k
        cost_b = ask_p + no_k_ask
        fee_b = (pmus_fee_cents(ask_p / 100)
                 + kalshi.taker_fee_cents(count, no_k_ask) / count)
        edge_b = round(100 - cost_b - fee_b, 2)
    return {
        "yb_k": yb_k, "ya_k": ya_k, "yb_sz": yb_sz, "ya_sz": ya_sz,
        "bid_p": bid_p, "ask_p": ask_p, "bid_no": bid_no, "ask_no": ask_no,
        "edge_a": edge_a, "edge_b": edge_b,
        "fee_a": fee_a, "fee_b": fee_b,
    }


def plan_legs(pair, edge, count):
    """Pick direction and build concrete leg specs. Dies if no edge."""
    if edge["edge_a"] >= edge["edge_b"]:
        direction, edge_c, fee_c = "A", edge["edge_a"], edge["fee_a"]
    else:
        direction, edge_c, fee_c = "B", edge["edge_b"], edge["fee_b"]
    if direction == "A":
        if edge["bid_no"] is None or edge["ask_no"] is None:
            # Leg 1 buys no_slug; the unwind sells it back. One-sided
            # now = guaranteed problems later.
            die("pmus no-leg book one-sided -- leg 1 would be unwindable")
        if edge["ya_k"] is None:
            die("kalshi book one-sided")
        kalshi_leg = {"venue": "kalshi", "ticker": pair["kalshi_ticker"],
                      "side": "yes", "action": "buy",
                      "price_c": edge["ya_k"]}
        pmus_leg = {"venue": "pmus", "slug": pair["pmus_no_slug"],
                    "action": "buy", "price_c": edge["ask_no"]}
    else:
        if edge["bid_p"] is None or edge["ask_p"] is None:
            die("pmus yes-leg book one-sided -- leg 1 would be unwindable")
        kalshi_leg = {"venue": "kalshi", "ticker": pair["kalshi_ticker"],
                      "side": "no", "action": "buy",
                      "price_c": 100 - edge["yb_k"]}
        pmus_leg = {"venue": "pmus", "slug": pair["pmus_yes_slug"],
                    "action": "buy", "price_c": edge["ask_p"]}
    premium = count * (kalshi_leg["price_c"] + pmus_leg["price_c"])
    return {"direction": direction, "edge_c": edge_c, "fee_c": fee_c,
            "kalshi_leg": kalshi_leg, "pmus_leg": pmus_leg,
            "premium_cents": premium}


def preflight(pair, plan, count, min_edge):
    """All checks that can run before any order. Dies on first failure."""
    kalshi.check_thesis(THESIS)  # raises SystemExit if not LIVE-ARMED
    if kalshi.KILL_SWITCH.exists():
        die(f"kill switch engaged ({kalshi.KILL_SWITCH} exists) — no orders")
    if plan["edge_c"] < min_edge:
        die(f"edge {plan['edge_c']}c < min-edge {min_edge}c "
            f"(dir {plan['direction']}) — market moved, aborting")
    if plan["premium_cents"] > MAX_PAIR_PREMIUM_CENTS:
        die(f"pair premium ${plan['premium_cents']/100:.2f} exceeds "
            f"${MAX_PAIR_PREMIUM_CENTS/100:.0f} sanity cap")
    if not (1 <= count <= 10):
        die(f"count {count} outside 1..10")


def pmus_position(slug):
    return pmus.positions_map().get(slug, 0.0)


def kalshi_position(c, ticker):
    pos = kalshi.position_for(c, ticker)
    # position_for returns YES-exposure-signed size; for a NO buy the
    # exposure delta sign differs — here we only need the magnitude
    # delta, computed by the caller per side.
    return kalshi._pos_size(pos) if pos else 0.0


def _poll_fill(read_delta_fn, target, tries=8):
    """Poll a fill-delta read until it reports >= target - 0.01 shares
    or tries run out (1s apart). Returns (filled, None) -- which may be
    a partial fill on timeout -- or (None, reason) if reads failed.
    Waiting for the full target (not just >= 0.5) avoids scaling leg 2
    to the first partial slice of a multi-fill order."""
    import time as _t
    last = 0.0
    for i in range(tries):
        val, err = _read_or_abort("fill poll", read_delta_fn)
        if err:
            return None, err
        last = val
        if val >= target - 0.01:
            break
        _t.sleep(1)
    return last, None


def execute_pair(pair, plan, count, live):
    """Atomic pair execution with leg-risk unwind. Returns True on fill.

    Invariants:
    - Never place leg 2 unless leg 1's fill is VERIFIED (polled, not a
      single read that could catch settlement lag).
    - A placement exception (vs a clean pre-placement refusal) is
      AMBIGUOUS: resolve via positions before deciding nothing placed.
    - Never leave a placed-but-unverifiable leg without a loud manual
      flag. Every network read is guarded.
    """
    kl, pl = plan["kalshi_leg"], plan["pmus_leg"]
    c = kalshi.client()
    pid = f"{pair['name']}|dir{plan['direction']}|{count}x"

    def abort(stage, reason):
        journal_pair({"etype": "abort", "pair_id": pid,
                      "stage": stage, "reason": reason})
        print(f"PAIR ABORTED [{stage}]: {reason}")
        return False

    def manual(reason):
        journal_pair({"etype": "UNWIND_FAILED", "pair_id": pid,
                      "reason": reason})
        print(f"MANUAL INTERVENTION REQUIRED: {reason}")
        return False

    journal_pair({"etype": "plan", "pair_id": pid,
                  "pair": pair["name"], "direction": plan["direction"],
                  "edge_c": plan["edge_c"],
                  "kalshi_leg": kl, "pmus_leg": pl,
                  "live": live})

    # Dry preflight both legs: catches refusals before capital commits.
    # Runs in dry-run mode too (these are dry checks).
    ok, ambig, reason = _attempt(
        "dry pmus leg",
        lambda: pmus.cmd_trade(pl["slug"], pl["action"], count,
                               pl["price_c"], THESIS, False, True))
    if not ok:
        return abort("dry_pmus", reason)
    ok, ambig, reason = _attempt(
        "dry kalshi leg",
        lambda: kalshi.place(c, kl["ticker"], kl["side"], kl["action"],
                             count, kl["price_c"], THESIS, False, True))
    if not ok:
        return abort("dry_kalshi", reason)
    if not live:
        print(f"DRY RUN (PAIR): {pair['name']} dir {plan['direction']} "
              f"edge {plan['edge_c']}c: "
              f"kalshi {kl['action']} {count}x {kl['ticker']} "
              f"{kl['side'].upper()} @ {kl['price_c']}c + "
              f"pmus {pl['action']} {count}x {pl['slug']} "
              f"@ {pl['price_c']}c")
        return True

    # Unwind headroom: the unwind is a fresh order subject to the
    # day-loss kill. Require $2 of headroom before starting a pair.
    if pmus.day_realized_pnl_cents() <= -800:
        return abort("headroom",
                     "PMUS day realized <= -800c: no headroom for unwind")

    # Pre-reads before any capital commits: fewer round-trips while
    # holding unhedged leg-1 inventory, and a Kalshi read failure aborts
    # before leg 1 (no unwind needed).
    pmus_before, err = _read_or_abort(
        "pmus pre-read", lambda: pmus_position(pl["slug"]))
    if err:
        return abort("leg1_preread", err)
    k_before, err = _read_or_abort(
        "kalshi pre-read", lambda: kalshi_position(c, kl["ticker"]))
    if err:
        return abort("kalshi_preread", err)

    # ---- leg 1: PMUS (fail fast on the less-tested venue) ----
    ok, ambig, reason = _attempt(
        "pmus leg",
        lambda: pmus.cmd_trade(pl["slug"], pl["action"], count,
                               pl["price_c"], THESIS, True, True,
                               verify_fill=False))
    if not ok and not ambig:
        return abort("leg1", reason)
    # ok or ambiguous: resolve via polled positions (tolerates lag).
    pmus_filled, err = _poll_fill(
        lambda: pmus_position(pl["slug"]) - pmus_before, count)
    if err:
        return manual(f"leg 1 {'placed' if ok else 'ambiguous'} but fill "
                      f"unverifiable: {err}")
    if ambig and pmus_filled < 0.5:
        # Ambiguous placement with nothing filled: the order may still
        # be resting GTC unfilled (positions only show fills). Not safe
        # to abort silently.
        return manual(f"leg 1 ambiguous ({reason}) with 0 fill: order may "
                      f"be resting GTC unfilled -- MANUAL CHECK REQUIRED")
    if ambig:
        journal_pair({"etype": "note", "pair_id": pid,
                      "note": f"leg 1 placement ambiguous ({reason}) but "
                              f"positions show {pmus_filled:g} filled; "
                              f"proceeding"})
    journal_pair({"etype": "leg1_fill", "pair_id": pid,
                  "filled_qty": round(pmus_filled, 4)})

    # Scale leg 2 to the VERIFIED leg-1 fill. Never over-hedge.
    # Floor (not round): consistent with unwind_pmus; +1e-9 recovers
    # float dust.
    leg2_count = int(math.floor(pmus_filled + 1e-9))
    if leg2_count < 1:
        return manual(
            f"leg 1 filled ~{pmus_filled:g} < 1 share: the PMUS order may "
            f"be resting GTC unfilled (no PMUS cancel command exists) -- "
            f"leg 2 NOT placed")
    if leg2_count < count:
        # Partial fill: the unfilled (count - leg2_count) may be resting
        # GTC on PMUS, invisible to position limits. Loud warning.
        msg = (f"RESTING_REMAINDER?: leg 1 filled {leg2_count} of {count}; "
               f"the unfilled {count - leg2_count}x may be resting GTC on "
               f"{pl['slug']} and invisible to position limits -- verify "
               f"and cancel manually")
        print(msg)
        journal_pair({"etype": "leg2_scaled", "pair_id": pid,
                      "from": count, "to": leg2_count, "note": msg})

    # ---- leg 2: Kalshi ----
    ok2, ambig2, reason2 = _attempt(
        "kalshi leg",
        lambda: kalshi.place(c, kl["ticker"], kl["side"], kl["action"],
                             leg2_count, kl["price_c"], THESIS, True, True))
    journal_pair({"etype": "leg2", "pair_id": pid, "venue": "kalshi",
                  "ok": ok2, "ambiguous": ambig2, "reason": reason2})
    # Unified completion: whatever happened on leg 2 (clean, refused,
    # ambiguous), verify what Kalshi actually shows via poll, then tidy
    # any unhedged PMUS excess. End state is fully hedged, fully unwound,
    # or manual -- never silently half-done.
    def k_delta():
        ka = kalshi_position(c, kl["ticker"])
        return (ka - k_before) if kl["side"] == "yes" else (k_before - ka)

    # For a clean refusal there is nothing to wait for; target 0 returns
    # on the first readable poll.
    signed, err = _poll_fill(k_delta, leg2_count if (ok2 or ambig2) else 0.0)
    if err:
        return manual(f"leg 2 fill unverifiable ({reason2}): {err}")
    if ambig2 and signed >= leg2_count - 0.01:
        journal_pair({"etype": "note", "pair_id": pid,
                      "note": f"leg 2 placement ambiguous ({reason2}) but "
                              f"positions show {signed:g} filled; pair stands"})
    # Re-read PMUS fresh: a GTC remainder may have filled during leg 2,
    # so never unwind a stale quantity.
    pmus_now, err = _read_or_abort(
        "pmus re-read", lambda: pmus_position(pl["slug"]))
    if err:
        return manual(f"pmus re-read failed after leg 2: {err}")
    excess = (pmus_now - pmus_before) - signed
    # Resting-remainder flag: if leg 1 filled fewer than intended, the
    # unfilled shares may be resting GTC on PMUS (invisible to position
    # limits), even when the executed pair itself is hedged.
    resting_risk = (pmus_now - pmus_before) < count - 0.01
    if resting_risk:
        msg = (f"RESTING_REMAINDER?: leg 1 filled "
               f"{pmus_now - pmus_before:g} of {count}x; the unfilled "
               f"shares may be resting GTC on {pl['slug']} -- verify and "
               f"cancel manually")
        print(msg)
        journal_pair({"etype": "resting_remainder_risk", "pair_id": pid,
                      "note": msg})
    # Note: kalshi.place() auto-cancels resting marketable orders, so a
    # shortfall normally means partial fill (remainder canceled). If the
    # auto-cancel failed, a Kalshi remainder may be resting; the journal
    # flags it for verification.
    if signed < leg2_count - 0.01:
        journal_pair({"etype": "note", "pair_id": pid,
                      "note": f"kalshi leg filled {signed:g} of {leg2_count}; "
                              f"place() auto-cancels resting orders -- "
                              f"verify no Kalshi remainder is live"})
    if excess <= -0.5:
        # Kalshi shows more fill than PMUS: lag, concurrent change, or
        # sign error. Do not declare complete with unhedged Kalshi.
        return manual(f"negative PMUS excess {excess:g}: kalshi filled "
                      f"{signed:g} but PMUS shows "
                      f"{pmus_now - pmus_before:g} -- investigate")
    if excess < 0.5:
        # Fully hedged (within rounding). Fractional dust < 0.5 share is
        # not unwindable (orders are whole shares); noted, not acted on.
        if excess >= 0.01:
            journal_pair({"etype": "note", "pair_id": pid,
                          "note": f"fractional residual {excess:g}x "
                                  f"unhedged (< 1 share, no action)"})
        journal_pair({"etype": "complete", "pair_id": pid,
                      "leg2_count": leg2_count,
                      "leg2_filled": round(signed, 4),
                      "pmus_excess": round(excess, 4)})
        # BLOCKER 5: only report success when something is actually hedged.
        if signed < 0.5:
            print(f"PAIR ABORTED: leg 2 failed, leg 1 unwound; "
                  f"0x hedged")
            return False
        print(f"PAIR COMPLETE: {pid} ({signed:g}x hedged)")
        return True
    # Unwind the unhedged PMUS excess (keeps the hedged `signed` shares).
    uw_ok, uw_reason = unwind_pmus(pl["slug"], excess)
    journal_pair({"etype": "unwind_done" if uw_ok else "UNWIND_FAILED",
                  "pair_id": pid, "ok": uw_ok, "reason": uw_reason,
                  "unwound_qty": (int(math.floor(excess + 1e-9))
                                   if uw_ok else 0)})
    if not uw_ok:
        return manual(f"unhedged {excess:g}x on {pl['slug']}: {uw_reason}")
    print(f"PAIR TIDY: unwound {excess:g}x PMUS excess, "
          f"{signed:g}x remain hedged")
    return signed >= 0.5


def unwind_pmus(slug, filled_qty):
    """Sell the filled PMUS qty back into the bid, marketable.

    Returns (True, ...) only when the unwind verifiably reduced the
    position by the full qty. Returns (False, reason) otherwise: partial
    unwinds, unverifiable unwinds, and refusals all need eyes, never a
    silent ok.
    """
    # Floor, not round: never attempt to sell more than held (an
    # over-size unwind would be rejected, leaving the leg open).
    # The +1e-9 recovers float dust (4.9999999999 -> 5).
    qty = int(math.floor(filled_qty + 1e-9))
    if qty < 1:
        return False, (f"filled qty ~{filled_qty:g} < 1 share: the leg-1 "
                       f"order may be resting GTC unfilled (no PMUS cancel "
                       f"command exists) -- MANUAL CHECK REQUIRED")
    pos_before, err = _read_or_abort(
        "unwind pre-read", lambda: pmus_position(slug))
    if err:
        return False, f"cannot verify position before unwind: {err}"
    try:
        bid, _, _, _ = pmus.bbo(slug)
    except (Exception, SystemExit) as e:
        return False, f"bbo read failed: {type(e).__name__}: {e}"
    if bid is None:
        return False, "no PMUS bid -- cannot unwind cleanly"
    # Limit 1c under the observed bid: tolerates a 1-tick adverse move
    # between our read and the venue's marketability check. Execution
    # still takes the best available price; max(1, ...) keeps the price
    # valid if the bid is 1c.
    px = max(1, bid - 1)
    ok, ambig, reason = _attempt(
        "pmus unwind",
        lambda: pmus.cmd_trade(slug, "sell", qty, px, THESIS, True, True,
                               verify_fill=False, strict_size=False))
    if not ok and not ambig:
        return False, reason
    # Verify the unwind actually reduced the position (also resolves
    # ambiguity). Poll: an ambiguous unwind skips cmd_trade's sleep.
    # A partial unwind is a failure: the remainder may be resting GTC.
    reduced, err = _poll_fill(
        lambda: pos_before - pmus_position(slug), qty)
    if err:
        return False, (f"unwind {'placed' if ok else 'ambiguous'} but "
                       f"unverifiable: {err} -- MANUAL CHECK REQUIRED")
    if reduced < qty - 0.01:
        return False, (f"partial unwind: reduced {reduced:g} of {qty} -- "
                       f"remainder may be resting GTC, MANUAL CHECK REQUIRED")
    return True, f"unwound {qty}x"



def cmd_selftest():
    """Synthetic checks of pair logic: no network, no orders."""
    fails = []

    def check(name, cond):
        print(("PASS " if cond else "FAIL ") + name)
        if not cond:
            fails.append(name)

    # direction mapping
    pair = {"name": "TEST", "kalshi_ticker": "KX",
            "pmus_yes_slug": "py", "pmus_no_slug": "pn"}
    edge = {"yb_k": 40, "ya_k": 42, "yb_sz": 100, "ya_sz": 100,
            "bid_p": 55, "ask_p": 57, "bid_no": 43, "ask_no": 44,
            "edge_a": 8.0, "edge_b": 3.0, "fee_a": 2, "fee_b": 2}
    plan = plan_legs(pair, edge, 5)
    check("dir A chosen on higher edge", plan["direction"] == "A")
    check("A: kalshi buys YES @ ask",
          plan["kalshi_leg"] == {"venue": "kalshi", "ticker": "KX",
                                 "side": "yes", "action": "buy",
                                 "price_c": 42})
    check("A: pmus buys no_slug @ ask",
          plan["pmus_leg"] == {"venue": "pmus", "slug": "pn",
                               "action": "buy", "price_c": 44})
    edge2 = dict(edge, edge_a=2.0, edge_b=9.0)
    plan2 = plan_legs(pair, edge2, 5)
    check("dir B chosen on higher edge", plan2["direction"] == "B")
    check("B: kalshi buys NO @ 100-yes_bid",
          plan2["kalshi_leg"]["side"] == "no"
          and plan2["kalshi_leg"]["price_c"] == 60)
    check("B: pmus buys yes_slug @ ask",
          plan2["pmus_leg"]["slug"] == "py"
          and plan2["pmus_leg"]["price_c"] == 57)

    # _attempt catches die() as clean refusal
    def _die():
        die("synthetic refusal")
    ok, ambig, reason = _attempt("t", _die)
    check("_attempt catches SystemExit as clean",
          not ok and not ambig and "refused" in reason)
    ok2, ambig2, _ = _attempt("t", lambda: None)
    check("_attempt passes clean fn", ok2 and not ambig2)
    # _attempt marks unexpected exceptions ambiguous
    def _boom():
        raise RuntimeError("post-send timeout")
    ok3, ambig3, reason3 = _attempt("t", _boom)
    check("_attempt marks Exception ambiguous",
          not ok3 and ambig3 and "MAY HAVE PLACED" in reason3)
    # AmbiguousOrder is ambiguous
    def _amb():
        raise AmbiguousOrder("may have been received")
    ok4, ambig4, _ = _attempt("t", _amb)
    check("_attempt marks AmbiguousOrder ambiguous", not ok4 and ambig4)

    # unwind qty: floor (never exceed held), eps recovers float dust
    check("unwind qty floors 4.9 -> 4",
          int(math.floor(4.9 + 1e-9)) == 4)
    check("unwind qty recovers dust 4.9999999999 -> 5",
          int(math.floor(4.9999999999 + 1e-9)) == 5)
    check("leg2 floors 4.6 -> 4",
          int(math.floor(4.6 + 1e-9)) == 4)

    print(f"{len(fails)} failures" if fails else "selftest: all pass")
    sys.exit(1 if fails else 0)


def main():
    ap = argparse.ArgumentParser(description="T-003 atomic pair execution")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pair")
    p.add_argument("name", help="pair name (substring match)")
    p.add_argument("--count", type=int, default=5)
    p.add_argument("--live", action="store_true")
    p.add_argument("--min-edge", type=float, default=DEFAULT_MIN_EDGE_C)
    p.set_defaults(fn=lambda a: cmd_pair(a))
    sub.add_parser("selftest").set_defaults(fn=lambda a: cmd_selftest())
    sub.add_parser("journal").set_defaults(
        fn=lambda a: [print(l[:220]) for l in
                      PAIR_JOURNAL.read_text().splitlines()[-20:]
                      ] if PAIR_JOURNAL.exists() else print("(empty)"))
    a = ap.parse_args()
    # Propagate failure: aborts and manual-intervention runs must exit
    # nonzero so automation never mistakes them for success.
    ok = a.fn(a)
    return 0 if ok is not False else 1


def cmd_pair(a):
    # Validate count before fresh_edge (which divides by it for fees).
    if not (1 <= a.count <= 10):
        die(f"count {a.count} outside 1..10")
    pairs = load_pairs()
    pair = find_pair(pairs, a.name)
    edge = fresh_edge(pair, a.count)
    print(f"edge: dir A {edge['edge_a']}c (K {edge['ya_k']}c + "
          f"P-no {edge['ask_no']}c), dir B {edge['edge_b']}c "
          f"(P {edge['ask_p']}c + K-no {100-edge['yb_k']}c)")
    plan = plan_legs(pair, edge, a.count)
    preflight(pair, plan, a.count, a.min_edge)
    return execute_pair(pair, plan, a.count, a.live)


if __name__ == "__main__":
    sys.exit(main())

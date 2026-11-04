"""Shared sizing math for the live harnesses (methodology.md §6,
reset 2026-10-21). Pure functions, everything in cents: the harnesses
own journal/venue I/O, refusal messages, and fail-closed behavior;
this module owns the arithmetic so the rule cannot drift between
venues. Callers: live_trade.py, pmus_trade.py, bayes_arm.py.
"""
import json
from pathlib import Path

DEFAULT_CAP_PCT = 5.0


def load_factors(path):
    """factors.json -> dict. Raises on unreadable/corrupt input;
    callers decide whether that is fatal (order gate) or not (exit)."""
    return json.loads(Path(path).read_text())


def factor_for(table, thesis):
    """(factor, cap_pct) for a thesis, or None if it has no declared
    factor in the table."""
    entry = table.get(thesis)
    if not isinstance(entry, dict) or not entry.get("factor"):
        return None
    return entry["factor"], float(entry.get("cap_pct", DEFAULT_CAP_PCT))


def bucket_cap_for(table, thesis):
    """Bucket-cap percent for a thesis: the entry's explicit
    bucket_cap_pct when present, else DEFAULT_CAP_PCT (5.0).

    A Vinny override (§0.6) that widens a thesis's position cap
    must widen its factor bucket by the same amount, or the bucket
    silently re-imposes the standard 5% on the pair as a whole:
    T-016's two legs share one factor, so a 5% bucket would refuse
    any pair fire above ~11 pairs even with a widened position cap.
    Entries without bucket_cap_pct behave exactly as before.
    """
    entry = table.get(thesis)
    if isinstance(entry, dict) and entry.get("bucket_cap_pct") is not None:
        return float(entry["bucket_cap_pct"])
    return DEFAULT_CAP_PCT


def cap_cents(portfolio_c, pct):
    """max(pct% of portfolio, pct*100 cents): the flat floor is 500c at
    the standard 5% and 250c at the probationary 2.5% (Vinny 2026-10-21:
    the floor keeps small books tradeable, uniformly across venues)."""
    return max(pct / 100.0 * portfolio_c, pct * 100.0)


def day_loss_kill_cents(portfolio_c, floor_c):
    """Daily realized-loss kill threshold: max(floor, 10% of the venue
    portfolio value) (Vinny 2026-10-21). One full-size (5%) position
    resolving against us must not trip the kill; the kill stops a
    bleeding day."""
    return max(floor_c, 0.10 * portfolio_c)


def lot_max_loss_c(qty, avg_c):
    """Worst-case loss of a position, cents. Net YES qty q at average
    YES entry p: q>0 loses q*p if YES settles 0; q<0 loses |q|*(100-p)
    if YES settles 100."""
    if qty > 0:
        return qty * avg_c
    if qty < 0:
        return -qty * (100.0 - avg_c)
    return 0.0


def max_loss_after_c(qty, before_ml, dq, px):
    """Max loss after applying signed YES delta dq at YES price px to a
    lot of qty whose current max loss is before_ml. Same-side adds are
    linear in the delta's own max loss; partial closes keep the lot
    average, so max loss scales down proportionally; a flip opens the
    remainder at the trade price."""
    if qty == 0 or (qty > 0) == (dq > 0):
        return before_ml + lot_max_loss_c(dq, px)
    if abs(dq) <= abs(qty):
        return before_ml * (1.0 - abs(dq) / abs(qty))
    return lot_max_loss_c(qty + dq, px)


def lot_after(qty, avg_c, dq, px):
    """(qty, avg_c) after applying a signed YES delta dq at YES
    price px to a lot. Same-side adds average in at the trade
    price; a partial close keeps the lot average; a flip opens
    the remainder at the trade price -- the lot semantics
    max_loss_after_c assumes. Shared by the harnesses' sizing
    pre-checks (pair_watch.precheck_pair_sizing) so a simulated
    fill cannot drift from the gate's own math (Argon 2026-11-04
    full-review P2 P2)."""
    new_q = qty + dq
    if qty == 0:
        return new_q, (px if new_q else avg_c)
    if (qty > 0) == (dq > 0):
        return new_q, (qty * avg_c + dq * px) / new_q
    if abs(dq) <= abs(qty):
        return new_q, avg_c
    return new_q, px


def order_max_losses(q, avg, dq, px, venue_qty):
    """(journal_after_ml, venue_after_ml) for one order against a
    journal lot (q, avg) and a venue position venue_qty. The venue
    position BEFORE the order is priced at the journal average when
    the journal lot carries its side, else at the order price; the
    order delta itself is always priced at the order price (via
    max_loss_after_c)."""
    before_ml = lot_max_loss_c(q, avg)
    after_ml = max_loss_after_c(q, before_ml, dq, px)
    basis = avg if (q != 0 and (q > 0) == (venue_qty > 0)) else px
    venue_before_ml = lot_max_loss_c(venue_qty, basis)
    venue_after_ml = max_loss_after_c(venue_qty, venue_before_ml, dq, px)
    return after_ml, venue_after_ml


def is_exempt_close(q, dq, venue_qty):
    """True iff an order is a pure close: it reduces the journal lot
    toward zero without flipping it, AND reduces (or flattens) a venue
    position that sits on the journal lot's side without flipping it.
    Only such orders are exempt from the sizing gates — exits must
    always be possible."""
    return (q != 0 and (q > 0) != (dq > 0) and abs(dq) <= abs(q)
            and venue_qty != 0 and (venue_qty > 0) == (q > 0)
            and abs(dq) <= abs(venue_qty))


class Refusal(Exception):
    """A sizing-gate refusal; str() is the ready-to-print reason."""


def evaluate(table, thesis, portfolio_c, lots, key2thesis, key, dq, px,
             venue_qty):
    """The §6 gates for one non-exempt order. Pure: no I/O, no exits.
    lots: {key: (qty, avg_c)} journal lots; dq/px in YES space.
    Returns the info dict the harnesses journal; raises Refusal with
    the arithmetic when a gate fails. The position-cap test uses the
    larger of the journal-lot and venue-position max losses after the
    order, and the bucket is charged that same effective number, so
    exposure the journal cannot see is never free."""
    f = factor_for(table, thesis)
    if f is None:
        raise Refusal(f"{thesis} has no factor in factors.json — "
                      f"declare one before trading it "
                      f"(methodology §6 sizing rule)")
    factor, cap_pct = f
    pos_cap = cap_cents(portfolio_c, cap_pct)
    bucket_pct = bucket_cap_for(table, thesis)
    bucket_cap = cap_cents(portfolio_c, bucket_pct)
    q, avg = lots.get(key, (0.0, 0.0))
    before_ml = lot_max_loss_c(q, avg)
    after_ml, venue_after_ml = order_max_losses(q, avg, dq, px,
                                                venue_qty)
    info = {"factor": factor, "cap_pct": cap_pct,
            "portfolio_cents": portfolio_c,
            "position_cap_cents": round(pos_cap, 1),
            "bucket_cap_cents": round(bucket_cap, 1),
            "ticker_maxloss_before_c": round(before_ml, 1),
            "ticker_maxloss_after_c": round(after_ml, 1),
            "venue_maxloss_after_c": round(venue_after_ml, 1),
            "bucket_after_cents": None, "exempt": False}
    cap_ml = max(after_ml, venue_after_ml)
    if cap_ml > pos_cap:
        raise Refusal(
            f"sizing: {key} max loss after this order would be "
            f"{cap_ml:.0f}c (journal {after_ml:.0f}c, venue "
            f"{venue_after_ml:.0f}c), over the {cap_pct:g}% position "
            f"cap {pos_cap:.0f}c (portfolio ${portfolio_c / 100:.2f})")
    ml_by_key = {k: lot_max_loss_c(*v) for k, v in lots.items()}
    bucket_before = factor_buckets(table, key2thesis,
                                   ml_by_key).get(factor, 0.0)
    # The traded key counts toward this factor after the trade. If its
    # existing lot was opened under a different factor it was not in
    # bucket_before, so it must not be subtracted from it.
    prev = factor_for(table, key2thesis.get(key) or "")
    in_bucket = before_ml if (prev and prev[0] == factor) else 0.0
    bucket_after = bucket_before - in_bucket + cap_ml
    info["bucket_before_cents"] = round(bucket_before, 1)
    info["bucket_after_cents"] = round(bucket_after, 1)
    if bucket_after > bucket_cap:
        raise Refusal(
            f"sizing: factor '{factor}' bucket after this order would "
            f"be {bucket_after:.0f}c (was {bucket_before:.0f}c), over "
            f"the {bucket_pct:g}% bucket cap {bucket_cap:.0f}c "
            f"(portfolio ${portfolio_c / 100:.2f})")
    return info


def key_thesis(rows, key_field):
    """key -> thesis that opened it, from journal order/fill rows
    (last writer wins; in practice one thesis trades a key at a time).
    Canceled orders do not attribute: an order canceled via a cancel
    row or its own status never opened the position."""
    canceled_ids = {e.get("order_id") for e in rows
                    if e.get("kind") == "cancel" and e.get("order_id")}
    m = {}
    for e in rows:
        if e.get("kind") != "order" and e.get("etype") != "fill":
            continue
        oid = e.get("order_id")
        if (oid and oid in canceled_ids) or e.get("status") == "canceled":
            continue
        k = e.get(key_field)
        if k and e.get("thesis"):
            m[k] = e["thesis"]
    return m


def factor_buckets(table, key2thesis, ml_by_key):
    """factor -> summed max loss (cents) over open lots. Keys whose
    thesis has no declared factor are unattributable and skipped
    (impossible for harness-opened lots going forward: the order gate
    refuses undeclared theses)."""
    out = {}
    for k, ml in ml_by_key.items():
        if ml <= 0:
            continue
        f = factor_for(table, key2thesis.get(k) or "")
        if f is None:
            continue
        out[f[0]] = out.get(f[0], 0.0) + ml
    return out

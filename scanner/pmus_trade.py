#!/usr/bin/env python3
"""pmus_trade.py — REAL-MONEY Polymarket US trading harness.

PRODUCTION ONLY. Every order moves real dollars on Vinny's funded
Polymarket US account (QCX LLC, CFTC DCM — a separate exchange from
polymarket.com with its own books, USD settlement).

This is the PMUS counterpart to live_trade.py: same guardrails, same
thesis gate, same kill switch, separate journal. Venues are treated at
the same level (methodology.md section 6).

Key material (NEVER in the repo, NEVER in chat):
  ~/.polymarket_us/key_id     (API key id, chmod 600)
  ~/.polymarket_us/secret.key (Ed25519 secret, base64, chmod 600)
Revoke/rotate from Polymarket US account settings at any time.

KEY-ROTATION INTERLOCK: --live refuses unless
  ~/.polymarket_us/key_rotated exists. The Oct-2026 key was exposed in a
tool log, so live orders stay disabled until Vinny confirms rotation and
the file is touched (after re-testing auth).

Limits (change only with Vinny's explicit approval):
  Sizing rule (methodology.md §6, reset by Vinny 2026-10-21): a
  position's max loss <= max(5% of PMUS portfolio value, 500c),
  marked at order time (probationary theses: max(2.5%, 250c) via
  "cap_pct" in factors.json). Positions sharing a factor (factors.json)
  aggregate into ONE bucket capped at max(5%, 500c), rho=1 within the
  factor. These replaced the founding static caps ($5/order,
  10 contracts/order, 15/slug).
  Daily realized-loss kill (PMUS journal, position-based; threshold
  reset by Vinny 2026-10-21): trips at max($10, 10% of PMUS portfolio
  value), evaluated at order time.
  Kill switch: the SAME ~/.kalshi/kill_switch file gates PMUS too —
  one switch halts every venue.

Fees: PMUS taker = ceil_cents(0.0695 * C * P * (1-P)) per order
(near-identical to Kalshi's 0.07). Maker rebate -0.0125*C*P*(1-P)
is NOT modeled — this harness only crosses the spread (taker).

Each binary outcome is its own market slug on PMUS
(e.g. ewc-usse-tx-2026-11-03-dem). This harness trades YES shares per
slug; "buy NO on X" = buy YES on X's complementary slug.

Safety rules:
  - Dry-run by default; pass --live to submit a real order.
  - EVERY order needs --thesis T-NNN, listed under LIVE-ARMED in
    theses.md. Bullets mentioning PAIR do not arm (paired execution
    needs its own harness; never leg a pair alone).
  - --marketable (used by automation): refuse unless the public BBO
    shows a contra price at-or-better than the limit right now on a
    non-empty book. (Size check is best-effort: book size units are
    unverified against order quantity units; see the UNIT CAVEAT at the
    marketability check.) No blind resting orders
    in auto mode.
  - If the positions endpoint can't be parsed, --live refuses: position
    limits must be verifiable.
  - KNOWN LIMITATION (audit 2026-10-18): orders are GTC with
    synchronousExecution, so an unfilled remainder may rest as a live
    order. The journal records the placed order; the operator must
    verify fill qty vs count and cancel any remainder. Partial fills
    are not yet tracked in P&L (same class of limitation as the
    Kalshi harness's resting-order assumption).

Audit history:
  - 2026-10-18: full audit (Muse). Fixed: bbo() parsed the wrong
    response shape (read top level, real shape is {"marketData": ...}
    — every marketability check before this was vacuous); removed
    unguarded buy1/sell1 from pmus_client.py; added retry to reads
    (POSTs attempt once, never blind-retried); positions_map now
    refuses when a non-empty response parses to zero positions;
    marketability requires contra size >= count; journal extracts
    order_id/fill status to top-level fields.
  - 2026-10-18 (continued, 3 Argon passes): sub-cent rounding made
    marketability fail-open (ceil/floor now); positions_map hardened
    (no double-count across positions/availablePositions, NaN/inf/empty
    rejected, dict-keyed slugs recovered, netPosition fallback);
    post-placement fill verification journals RESTING_REMAINDER
    warnings (GTC remainders are invisible to position limits);
    TIF enum value flagged unverified (docs show ..._CANCEL, code
    sends ..._CANCELLED -- first live order confirms).

Usage:
  pmus_trade.py balance
  pmus_trade.py positions
  pmus_trade.py bbo SLUG
  pmus_trade.py buy SLUG 5 42 --thesis T-003 [--live] [--marketable]
  pmus_trade.py sell SLUG 5 42 --thesis T-003 [--live] [--marketable]
  pmus_trade.py journal [--pnl]
"""
import argparse
import json
import math
import re
import sys
import time
import urllib.request
import urllib.error
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path.home() / "workspace" / "polymarket_us"))
try:
    from pmus_client import _signed_request, _public  # noqa: E402
except ModuleNotFoundError as _pmus_imp_err:
    def _signed_request(*_a, **_kw):
        raise RuntimeError("pmus_client not found in ~/workspace/polymarket_us") from _pmus_imp_err

    def _public(*_a, **_kw):
        raise RuntimeError("pmus_client not found in ~/workspace/polymarket_us") from _pmus_imp_err

MAX_DAY_REALIZED_LOSS_CENTS = 1000  # floor of the dynamic kill (below)
DEFAULT_CAP_PCT = 5.0  # §6 sizing: per-position + per-factor cap, % of
                       # PMUS portfolio value (probationary: 2.5 via
                       # factors.json "cap_pct")
KILL_SWITCH = Path.home() / ".kalshi" / "kill_switch"  # global: all venues
KEY_ROTATED = Path.home() / ".polymarket_us" / "key_rotated"

BASE = Path(__file__).resolve().parent
JOURNAL = BASE / "results" / "pmus_trades.jsonl"
THESES = BASE / "theses.md"
FACTORS = BASE / "factors.json"
THESIS_RE = re.compile(r"^T-\d{3}$")


def taker_fee_cents(count, price_c):
    """PMUS taker fee, ceil'd to the cent PER ORDER:
    ceil(0.0695 * C * P * (1-P)) with P in dollars."""
    p = price_c / 100
    return math.ceil(0.0695 * count * p * (1 - p) * 100)


def die(msg):
    print(f"REFUSED: {msg}", file=sys.stderr)
    sys.exit(2)


def journal_append(entry):
    JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    entry["ts"] = datetime.now(timezone.utc).isoformat()
    entry["venue"] = "pmus"
    with open(JOURNAL, "a") as f:
        f.write(json.dumps(entry) + "\n")


def journal_read():
    if not JOURNAL.exists():
        return []
    return [json.loads(l) for l in JOURNAL.read_text().splitlines() if l.strip()]


def live_armed():
    """Thesis ids under LIVE-ARMED in theses.md; PAIR bullets don't arm."""
    if not THESES.exists():
        return set()
    txt = THESES.read_text()
    m = re.search(r"^#+\s*LIVE-ARMED.*?$", txt, re.MULTILINE | re.IGNORECASE)
    if not m:
        return set()
    rest = txt[m.end():]
    end = re.search(r"^(?:#+\s|\s*---\s*$)", rest, re.MULTILINE)
    section = rest[:end.start()] if end else rest
    armed = set()
    for line in section.splitlines():
        if re.match(r"\s*[-*]\s", line) and "pair" not in line.lower():
            armed.update(re.findall(r"T-\d{3}", line))
    return armed


def check_thesis(tid):
    if not tid or not THESIS_RE.match(tid):
        die(f"thesis {tid!r} must look like T-NNN")
    if tid not in live_armed():
        die(f"thesis {tid} is not LIVE-ARMED (see theses.md)")


NY = ZoneInfo("America/New_York")


def trading_today():
    # Trading day in US Eastern: UTC midnight is 7-8pm ET, mid-session.
    return datetime.now(NY).date().isoformat()


def _et_date(ts_str):
    """ET calendar date for a journal timestamp (the trading day)."""
    if not ts_str:
        return ""
    try:
        dt = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(NY).date().isoformat()
    except Exception:
        return ts_str[:10]


def _compute_journal_pnl_events(rows=None):
    """Realized P&L events from the PMUS journal only.

    PMUS orders are all YES shares (no side field): buys add exposure,
    sells reduce it. Average-cost lots per slug from 'order' rows —
    manually journaled fill rows (etype == "fill", e.g. the 2026-10-18
    smoke-test fill whose POST errored after filling) count as orders:
    a confirmed fill is an executed order for lot purposes.
    An event per lot close/reduction. Explicit 'close_pnl' rows are
    honored once — linked by order_id, or unlinked rows suppress
    auto-computed events for the same slug+day (historical closes and
    settlements written without an order_id).
    Returns (events, lots); each event is (et_date, slug, pnl_cents, note).
    """
    if rows is None:
        rows = journal_read()
    canceled_ids = {
        e.get("order_id") for e in rows
        if e.get("kind") == "cancel" and e.get("order_id")
    }
    explicit_oids = {
        e.get("order_id") for e in rows
        if e.get("kind") == "close_pnl" and e.get("order_id")
    }
    explicit_unlinked = {
        (e.get("slug", ""), _et_date(e.get("ts", "")))
        for e in rows
        if e.get("kind") == "close_pnl" and not e.get("order_id")
    }
    lots = {}
    events = []
    for e in rows:
        kind = e.get("kind")
        if kind == "close_pnl":
            events.append((
                _et_date(e.get("ts", "")),
                e.get("slug", ""),
                float(e.get("pnl_cents", 0.0)),
                e.get("note", ""),
            ))
            continue
        if kind != "order" and e.get("etype") != "fill":
            continue
        oid = e.get("order_id")
        if (oid and oid in canceled_ids) or e.get("status") == "canceled":
            continue
        slug = e.get("slug")
        count = float(e.get("count") or 0)
        price_c = float(e.get("price_c") or 0)
        if not slug or count <= 0 or price_c <= 0:
            continue
        dq = count if e.get("action") == "buy" else -count
        fee_c = float(
            e.get("est_fee_cents")
            if e.get("est_fee_cents") is not None
            else taker_fee_cents(count, price_c)
        )
        fee_per_c = fee_c / count
        st = lots.setdefault(
            slug, {"qty": 0.0, "avg_px_c": 0.0, "fee_per_c": 0.0})
        if st["qty"] != 0.0 and (st["qty"] > 0) != (dq > 0):
            closed = min(abs(st["qty"]), abs(dq))
            gross_per_c = (
                (price_c - st["avg_px_c"])
                if st["qty"] > 0
                else (st["avg_px_c"] - price_c)
            )
            net_pnl = closed * (gross_per_c - st["fee_per_c"] - fee_per_c)
            day = _et_date(e.get("ts", ""))
            if not (oid and oid in explicit_oids) and \
                    (slug, day) not in explicit_unlinked:
                events.append((
                    day, slug, round(net_pnl, 2),
                    f"auto: closed {closed:g}x {slug}",
                ))
            rem_open = abs(st["qty"]) - closed
            rem_new = abs(dq) - closed
            if rem_open > 0:
                st["qty"] = rem_open if st["qty"] > 0 else -rem_open
            elif rem_new > 0:
                st["qty"] = rem_new if dq > 0 else -rem_new
                st["avg_px_c"] = price_c
                st["fee_per_c"] = fee_per_c
            else:
                st["qty"] = 0.0
                st["avg_px_c"] = 0.0
                st["fee_per_c"] = 0.0
        else:
            old_q = abs(st["qty"])
            new_q = old_q + abs(dq)
            st["avg_px_c"] = \
                (old_q * st["avg_px_c"] + abs(dq) * price_c) / new_q
            st["fee_per_c"] = \
                (old_q * st["fee_per_c"] + abs(dq) * fee_per_c) / new_q
            st["qty"] += dq
    return events, lots


def day_realized_pnl_cents():
    """Realized PMUS harness P&L today (ET) in cents, position-based.

    From the PMUS journal only — personal trades on the account never
    affect the $10/day gate. (Previously UTC-date + explicit-rows-only,
    which silently returned 0 since place() never wrote close_pnl rows.)
    """
    today = trading_today()
    events, _ = _compute_journal_pnl_events()
    return sum(pnl for dt, _, pnl, _ in events if dt == today)


# ---------------- sizing rule (methodology §6, reset 2026-10-21) -------
# Per-venue by design: this harness enforces caps from ITS OWN journal
# lots, denominated on the PMUS portfolio value. Kalshi exposure is
# capped by live_trade.py against the Kalshi book the same way; there
# is no cross-venue position sync. Max loss comes from average-cost
# journal lots — the same book view as the daily realized-loss kill.

def _factors_table():
    try:
        return json.loads(FACTORS.read_text())
    except Exception as e:
        die(f"cannot read {FACTORS}: {e}")


def thesis_factor(thesis):
    """(factor, cap_pct) for a thesis from factors.json. FAILS CLOSED:
    an order whose thesis has no declared factor is refused."""
    entry = _factors_table().get(thesis)
    if not isinstance(entry, dict) or not entry.get("factor"):
        die(f"{thesis} has no factor in factors.json — declare one "
            f"before trading it (methodology §6 sizing rule)")
    return entry["factor"], float(entry.get("cap_pct", DEFAULT_CAP_PCT))


def _cap_cents(portfolio_c, pct):
    """max(pct% of portfolio, pct*100 cents): the flat floor is 500c at
    the standard 5% and 250c at the probationary 2.5% (Vinny 2026-10-21:
    the floor keeps small books tradeable, uniformly across venues)."""
    return max(pct / 100.0 * portfolio_c, pct * 100.0)


def day_loss_kill_cents(portfolio_c):
    """Daily realized-loss kill threshold in cents (Vinny 2026-10-21):
    max($10, 10% of the venue portfolio value). One full-size (5%)
    position resolving against us must not trip the kill; the kill
    stops a bleeding day."""
    return max(MAX_DAY_REALIZED_LOSS_CENTS, 0.10 * portfolio_c)


def portfolio_cents():
    """PMUS portfolio value in cents: cash (currentBalance) plus open
    positions' cashValue, from the account endpoints. Refuses if the
    balance read fails (caps would be unverifiable). If the positions
    value read fails, falls back to cash only — that understates the
    value and tightens every cap (conservative); the fallback is
    printed, never silent."""
    try:
        d = _signed_request("GET", "/v1/account/balances")
    except Exception as e:
        die(f"cannot read PMUS balance for sizing: {e}")
    bals = d.get("balances", d) if isinstance(d, dict) else d
    cash = 0.0
    for b in (bals if isinstance(bals, list) else []):
        if isinstance(b, dict) and b.get("currency") in (None, "USD"):
            v = b.get("currentBalance")
            if v is not None:
                cash += float(v)
    pos_val = 0.0
    try:
        pd_ = _signed_request("GET", "/v1/portfolio/positions")
        poss = pd_.get("positions") if isinstance(pd_, dict) else None
        items = (list(poss.values()) if isinstance(poss, dict)
                 else poss if isinstance(poss, list) else [])
        for p in items:
            if not isinstance(p, dict):
                continue
            cv = p.get("cashValue")
            if isinstance(cv, dict):
                cv = cv.get("value")
            if cv is not None:
                pos_val += float(cv)
    except Exception as e:
        print(f"note: PMUS positions value read failed ({e}); sizing "
              f"denominator is cash only (${cash:.2f}) — caps tighten")
    return int(round((cash + pos_val) * 100))


def _lot_max_loss_c(lot):
    """Worst-case loss of a journal lot, in cents. Net YES shares q at
    average entry p: q>0 loses q*p if YES settles 0; q<0 loses
    |q|*(100-p) if YES settles 100."""
    q, p = lot["qty"], lot["avg_px_c"]
    if q > 0:
        return q * p
    if q < 0:
        return -q * (100.0 - p)
    return 0.0


def _lot_after(lot, dq, px):
    """The lot after applying signed share delta dq at price px.
    Mirrors the average-cost rules in _compute_journal_pnl_events:
    partial closes keep the lot average; a flip opens the remainder at
    the trade price."""
    q = lot["qty"]
    if q == 0.0 or dq == 0 or (q > 0) == (dq > 0):
        nq = q + dq
        if nq == 0:
            return {"qty": 0.0, "avg_px_c": 0.0, "fee_per_c": 0.0}
        avg = (abs(q) * lot["avg_px_c"] + abs(dq) * px) / abs(nq)
        return {"qty": nq, "avg_px_c": avg,
                "fee_per_c": lot.get("fee_per_c", 0.0)}
    closed = min(abs(q), abs(dq))
    if abs(q) - closed > 0:
        return {"qty": q - math.copysign(closed, q),
                "avg_px_c": lot["avg_px_c"],
                "fee_per_c": lot.get("fee_per_c", 0.0)}
    if abs(dq) - closed > 0:
        return {"qty": dq - math.copysign(closed, dq),
                "avg_px_c": px, "fee_per_c": 0.0}
    return {"qty": 0.0, "avg_px_c": 0.0, "fee_per_c": 0.0}


def _slug_thesis(rows):
    """slug -> thesis that opened it, from journal order/fill rows
    (last writer wins; in practice one thesis trades a slug)."""
    m = {}
    for e in rows:
        if (e.get("kind") == "order" or e.get("etype") == "fill") \
                and e.get("slug") and e.get("thesis"):
            m[e["slug"]] = e["thesis"]
    return m


def factor_buckets(rows=None, lots=None):
    """factor -> current max-loss usage (cents), from journal lots.
    Lots whose thesis is missing from factors.json cannot be attributed
    and are skipped (impossible going forward: the order gate refuses
    undeclared theses)."""
    if rows is None:
        rows = journal_read()
    if lots is None:
        _, lots = _compute_journal_pnl_events(rows)
    table = _factors_table()
    s2t = _slug_thesis(rows)
    out = {}
    for s, lot in lots.items():
        ml = _lot_max_loss_c(lot)
        if ml <= 0:
            continue
        entry = table.get(s2t.get(s) or "")
        if not isinstance(entry, dict) or not entry.get("factor"):
            continue
        f = entry["factor"]
        out[f] = out.get(f, 0.0) + ml
    return out


def check_sizing(slug, action, count, price_c, thesis):
    """Enforce the §6 sizing rule for one order; returns the numbers
    (order description + journal). Refuses via die() with the arithmetic
    shown. An order that does not increase the slug's max loss (a
    close / de-risking) is never refused by sizing — exits must always
    be possible."""
    factor, cap_pct = thesis_factor(thesis)
    portfolio_c = portfolio_cents()
    pos_cap = _cap_cents(portfolio_c, cap_pct)
    bucket_cap = _cap_cents(portfolio_c, DEFAULT_CAP_PCT)
    rows = journal_read()
    _, lots = _compute_journal_pnl_events(rows)
    lot = lots.get(slug) or {"qty": 0.0, "avg_px_c": 0.0, "fee_per_c": 0.0}
    before_ml = _lot_max_loss_c(lot)
    dq = count if action == "buy" else -count
    after_ml = _lot_max_loss_c(_lot_after(lot, dq, price_c))
    info = {"factor": factor, "cap_pct": cap_pct,
            "portfolio_cents": portfolio_c,
            "position_cap_cents": round(pos_cap, 1),
            "bucket_cap_cents": round(bucket_cap, 1),
            "ticker_maxloss_before_c": round(before_ml, 1),
            "ticker_maxloss_after_c": round(after_ml, 1),
            "bucket_after_cents": None}
    if after_ml <= before_ml:
        return info  # de-risking: no cap test, exits always possible
    bucket_before = factor_buckets(rows, lots).get(factor, 0.0)
    # The traded slug counts toward this factor after the trade. If its
    # existing lot was opened under a different factor it was not in
    # bucket_before, so it must not be subtracted from it.
    prev = _factors_table().get(_slug_thesis(rows).get(slug) or "")
    prev_factor = prev.get("factor") if isinstance(prev, dict) else None
    in_bucket = before_ml if prev_factor == factor else 0.0
    bucket_after = bucket_before - in_bucket + after_ml
    info["bucket_before_cents"] = round(bucket_before, 1)
    info["bucket_after_cents"] = round(bucket_after, 1)
    if after_ml > pos_cap:
        die(f"sizing: {slug} max loss after this order would be "
            f"{after_ml:.0f}c, over the {cap_pct:g}% position cap "
            f"{pos_cap:.0f}c (portfolio ${portfolio_c / 100:.2f})")
    if bucket_after > bucket_cap:
        die(f"sizing: factor '{factor}' bucket after this order would "
            f"be {bucket_after:.0f}c (was {bucket_before:.0f}c), over "
            f"the 5% bucket cap {bucket_cap:.0f}c "
            f"(portfolio ${portfolio_c / 100:.2f})")
    return info


def positions_map():
    """slug -> signed share count. Dies on unparseable (safe default).

    Fails closed throughout: dies when the response has no recognized
    position list, when a non-empty list parses to zero positions, or
    when any position dict fails to parse (silently dropping one would
    understate exposure and vacate the limit check).
    """
    try:
        d = _signed_request("GET", "/v1/portfolio/positions")
    except Exception as e:
        die(f"cannot read positions: {e}")
    if not isinstance(d, dict):
        die(f"positions response unparseable, refusing: {json.dumps(d)[:200]}")
    candidates = []
    for key in ("positions", "availablePositions"):
        v = d.get(key)
        if isinstance(v, dict):
            # Dict keyed by slug: keep keys as fallback slugs in case
            # the inner dicts don't repeat the slug.
            candidates.append([(k, val) for k, val in v.items()])
        elif isinstance(v, list):
            candidates.append([(None, val) for val in v])
    if not candidates:
        if d:
            die("positions response has no recognized position list "
                "('positions'/'availablePositions'), refusing: "
                f"{json.dumps(d)[:200]}")
        return {}
    # First non-empty candidate wins; "positions" is primary. The two
    # views may overlap, so never merge (would double-count exposure).
    items = next((c for c in candidates if c), [])
    out = {}
    skipped = 0
    for fallback_slug, p in items:
        if not isinstance(p, dict):
            skipped += 1
            continue
        slug = p.get("marketSlug") or p.get("slug") or fallback_slug
        qty_raw = p.get("quantity")
        if qty_raw is None:
            qty_raw = p.get("size")
        if qty_raw is None:
            qty_raw = p.get("shares")
        if qty_raw is None:
            # PMUS documents netPosition on position objects; unverified
            # live (this account has never held a position).
            qty_raw = p.get("netPosition")
        if isinstance(qty_raw, dict):
            qty_raw = qty_raw.get("value")
        try:
            if not isinstance(slug, str) or not slug:
                raise ValueError("missing slug")
            if qty_raw is None:
                raise ValueError("missing qty")
            qty = float(qty_raw)
            if not math.isfinite(qty):
                raise ValueError("non-finite qty")
            # Zero-qty (closed) positions parse as 0.0 — real, not missing.
            out[slug] = out.get(slug, 0) + qty
        except (TypeError, ValueError, OverflowError):
            skipped += 1
    if items and (not out or skipped):
        die(f"positions response shape unrecognized ({len(items)} items, "
            f"{len(out)} slugs parsed, {skipped} skipped) — cannot verify "
            f"position limits, refusing: {json.dumps(d)[:200]}")
    return out


def bbo(slug):
    """(bid_c, ask_c, bid_sz, ask_sz) in cents.

    Real response shape (verified 2026-10-18):
      {"marketData": {"state": "MARKET_STATE_OPEN",
                      "bestBid": {"value": "0.55", "currency": "USD"},
                      "bestAsk": {"value": "0.56", "currency": "USD"},
                      "bidShares": "690000", "askShares": "160000", ...}}
    Sizes are top-of-book share counts (may be None when unknown).
    Returns (None, None, None, None) when the market is not open —
    callers must treat that as "no quotable book", never as 0c.
    """
    d = _public(f"/v1/markets/{slug}/bbo")
    md = d.get("marketData") or {}
    if md.get("state") != "MARKET_STATE_OPEN":
        return None, None, None, None

    def ask_cents(v):
        # Ceiling: a buy passes marketability only if the TRUE ask is
        # at-or-better than the limit. round() could round a 56.4c ask
        # down to 56c and let a non-crossing GTC order through.
        if v is None:
            return None
        try:
            c = math.ceil(float(v) * 100 - 1e-9)
            return c if c > 0 else None
        except (TypeError, ValueError, OverflowError):
            return None

    def bid_cents(v):
        # Floor, symmetric to ask_cents.
        if v is None:
            return None
        try:
            c = math.floor(float(v) * 100 + 1e-9)
            return c if c > 0 else None
        except (TypeError, ValueError, OverflowError):
            return None

    def pxval(o):
        return o.get("value") if isinstance(o, dict) else o

    def shares(v):
        if isinstance(v, dict):
            v = v.get("value")
        try:
            n = int(float(v))
            return n if n > 0 else None
        except (TypeError, ValueError, OverflowError):
            return None

    return (bid_cents(pxval(md.get("bestBid"))),
            ask_cents(pxval(md.get("bestAsk"))),
            shares(md.get("bidShares")),
            shares(md.get("askShares")))


def place_order(slug, action, count, price_c):
    # NOTE (audit 2026-10-18): "tif" uses TIME_IN_FORCE_GOOD_TILL_CANCELLED
    # but the public docs show TIME_IN_FORCE_GOOD_TILL_CANCEL -- the enum
    # value is UNVERIFIED (no real order has ever been placed). If wrong,
    # the API will reject loudly; the first live order confirms it.
    # No IOC/FOK variant is documented; remainders may rest GTC (see the
    # fill verification in cmd_trade).
    body = {
        "marketSlug": slug,
        "type": "ORDER_TYPE_LIMIT",
        "price": {"value": f"{price_c / 100:.2f}", "currency": "USD"},
        "quantity": count,
        "intent": ("ORDER_INTENT_BUY_LONG" if action == "buy"
                   else "ORDER_INTENT_SELL_LONG"),
        "tif": "TIME_IN_FORCE_GOOD_TILL_CANCELLED",
        "synchronousExecution": True,
        "maxBlockTime": "5",
        "manualOrderIndicator": "MANUAL_ORDER_INDICATOR_MANUAL",
    }
    return _signed_request("POST", "/v1/orders", body)


def cmd_balance():
    d = _signed_request("GET", "/v1/account/balances")
    print(json.dumps(d.get("balances", d), indent=1))


def cmd_positions():
    d = _signed_request("GET", "/v1/portfolio/positions")
    print(json.dumps(d, indent=1))


def cmd_bbo(slug):
    bid, ask, bsz, asz = bbo(slug)
    print(f"{slug}: YES bid {bid} x{bsz} / ask {ask} x{asz} (cents)")


def cmd_trade(slug, action, count, price_c, thesis, live, marketable,
              verify_fill=True, strict_size=True):
    """verify_fill=False skips the post-placement positions check
    (used by pair_trade.py, which does its own verification).
    strict_size=False relaxes the marketability size check to price-
    crossing on a non-empty book (used by pair_trade.py unwinds: for
    exits, reducing exposure matters more than guaranteeing a full
    immediate fill; the caller verifies the result). Hard limits
    (thesis, kill switch, §6 sizing caps, day-loss kill) always
    apply."""
    check_thesis(thesis)
    if KILL_SWITCH.exists():
        die(f"kill switch engaged ({KILL_SWITCH} exists) — no orders")
    if live and not KEY_ROTATED.exists():
        die("key rotation not confirmed: create "
            f"{KEY_ROTATED} after Vinny rotates the PMUS API key "
            "(Oct-2026 key was exposed in a tool log)")
    if count < 1:
        die(f"count {count} < 1")
    if not (1 <= price_c <= 99):
        die(f"price {price_c}c outside 1..99")
    # §6 sizing rule (2026-10-21): per-position max-loss cap + factor
    # bucket cap, both %-of-portfolio with a flat floor. Replaces the
    # founding $5/order + 10/order + 15/slug static caps.
    sizing = check_sizing(slug, action, count, price_c, thesis)
    pos_before = float(positions_map().get(slug, 0))
    # Risk-based notional (premium at risk on THIS order), kept as a
    # journal field for continuity; the caps above are the gate now.
    risk_c = price_c if action == "buy" else (100 - price_c)
    notional = count * risk_c
    day_pnl = day_realized_pnl_cents()
    kill_c = day_loss_kill_cents(sizing["portfolio_cents"])
    if day_pnl < -kill_c:
        die(f"daily realized loss kill hit ({day_pnl:.0f}c < "
            f"-{kill_c:.0f}c = max($10, 10% of portfolio "
            f"${sizing['portfolio_cents'] / 100:.2f}))")
    contra = None
    if marketable:
        bid, ask, bsz, asz = bbo(slug)
        # Size check: contra size must cover the full count (same bar as
        # live_trade.py). UNIT CAVEAT: bidShares/askShares units are
        # unverified against place_order's quantity units. If 1:1 this is
        # exact; if scaled, it may fail open (like a price-only check) or
        # false-refuse -- either way no weaker than price-only, so the
        # comparison stays. Partial fills are contained by the
        # post-placement fill verification in cmd_trade.
        if action == "buy":
            ok = (ask is not None and ask <= price_c and asz and
                  (asz >= count if strict_size else True))
            contra = ask
        else:
            ok = (bid is not None and bid >= price_c and bsz and
                  (bsz >= count if strict_size else True))
            contra = bid
        if not ok:
            die(f"not marketable: {action} {count}x {slug} @ {price_c}c "
                f"vs BBO {bid}x{bsz}/{ask}x{asz}")
    fee = taker_fee_cents(count, price_c)
    desc = (f"{action} {count}x {slug} YES @ {price_c}c "
            f"[thesis {thesis}] max-loss after "
            f"${sizing['ticker_maxloss_after_c'] / 100:.2f} "
            f"(cap ${sizing['position_cap_cents'] / 100:.2f}, factor "
            f"{sizing['factor']}) est fee {fee}c"
            + (f" vs contra {contra}c" if contra is not None else ""))
    if not live:
        print(f"DRY RUN (PMUS PROD): {desc}")
        return
    resp = place_order(slug, action, count, price_c)
    print(f"PLACED REAL ORDER (PMUS): {desc} -> {json.dumps(resp)[:300]}")
    # Best-effort extraction into RAW fields: the exact response shape is
    # unverified (no real order has ever been placed through this harness),
    # and PMUS prices are USD strings/Money dicts, not integer cents — so
    # no unit conversion is attempted here. The full blob is preserved so
    # the first real fill can confirm shapes and units.
    r = resp if isinstance(resp, dict) else {}

    def _raw(*keys):
        # Check one level of wrapping first, then top level (the /bbo
        # endpoint wraps under "marketData"; order responses may wrap
        # similarly). Inner-first so a generic top-level "id" never
        # shadows r["order"]["orderId"].
        scopes = [r]
        inner = r.get("order")
        if isinstance(inner, dict):
            scopes.append(inner)
        for scope in reversed(scopes):
            for k in keys:
                v = scope.get(k)
                if v is not None:
                    return v
        return None

    journal_oid = _raw("orderId", "order_id", "id")
    journal_append({"kind": "order", "slug": slug, "action": action,
                    "count": count, "price_c": price_c, "thesis": thesis,
                    "notional_cents": notional, "est_fee_cents": fee,
                    "sizing": sizing,
                    "marketable": marketable,
                    "pre_trade_contra_cents": contra,
                    "order_id": journal_oid,
                    "fill_qty_raw": _raw("filledQuantity", "filled_quantity",
                                         "filledQty"),
                    "avg_fill_px_raw": _raw("avgFillPrice", "avg_fill_price",
                                            "avgFillPx"),
                    "order_status": _raw("status", "orderStatus"),
                    "note": ("Response shape unverified; raw fill fields "
                             "need unit/shape confirmation on first fill. "
                             "GTC remainder may rest if not fully filled; "
                             "verify fill qty vs count and cancel remainder"),
                    "response": json.dumps(resp)[:2000]})

    # Fill verification (v5 audit): GTC orders may partially fill and rest.
    # positions_map() reads filled positions only, so a resting remainder
    # is invisible to the limit check above -- a subsequent run could stack
    # past position limits. Compare filled delta vs intended count and
    # journal a loud warning on any shortfall.
    if not verify_fill:
        return
    import time as _time
    _time.sleep(2)
    try:
        filled_delta = positions_map().get(slug, 0.0) - pos_before
    except SystemExit:
        filled_delta = None  # order already placed; don't mask it
    if filled_delta is not None:
        expected = count if action == "buy" else -count
        # Sign-aware: a buy should increase exposure, a sell decrease it.
        got = filled_delta if expected > 0 else -filled_delta
        if got < count:
            msg = (f"RESTING_REMAINDER?: intended {count}x {action} on "
                   f"{slug}, positions moved {filled_delta:+g}. Unfilled "
                   f"remainder may be resting GTC and invisible to "
                   f"position limits -- verify and cancel manually.")
            print(msg)
            journal_append({"kind": "note", "slug": slug, "note": msg,
                            "order_id": journal_oid})


def cmd_journal(pnl=False):
    rows = journal_read()
    if pnl:
        total = sum(e.get("pnl_cents", 0) for e in rows
                    if e.get("kind") == "close_pnl")
        print(f"PMUS realized total: {total:+d}c over "
              f"{sum(1 for e in rows if e.get('kind')=='close_pnl')} closes")
        return
    for e in rows[-20:]:
        print(json.dumps(e)[:220])


def main():
    ap = argparse.ArgumentParser(description="Polymarket US live harness")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("balance").set_defaults(fn=lambda a: cmd_balance())
    sub.add_parser("positions").set_defaults(fn=lambda a: cmd_positions())
    p = sub.add_parser("bbo")
    p.add_argument("slug")
    p.set_defaults(fn=lambda a: cmd_bbo(a.slug))
    for name in ("buy", "sell"):
        p = sub.add_parser(name)
        p.add_argument("slug")
        p.add_argument("count", type=int)
        p.add_argument("price_c", type=int, help="limit price in cents")
        p.add_argument("--thesis", required=True)
        p.add_argument("--live", action="store_true")
        p.add_argument("--marketable", action="store_true")
        p.set_defaults(fn=lambda a, n=name: cmd_trade(
            a.slug, n, a.count, a.price_c, a.thesis, a.live, a.marketable))
    p = sub.add_parser("journal")
    p.add_argument("--pnl", action="store_true")
    p.set_defaults(fn=lambda a: cmd_journal(a.pnl))
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    sys.exit(main())

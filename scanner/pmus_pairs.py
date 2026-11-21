#!/usr/bin/env python3
"""pmus_pairs.py — T-003 Kalshi <-> Polymarket US pair screener. READ-ONLY.

For each curated pair in pmus_pairs.json (resolution wording hand-verified
before a pair is added): fetch the Kalshi prod top-of-book and the PMUS BBO
for the outcome slug AND the complementary slug, then compute the two
executable cross-venue directions for 1 contract/share:

  dir A: buy X on Kalshi @ yes_ask_K  + buy not-X on PMUS @ ask_P_comp
  dir B: buy X on PMUS @ ask_P        + buy not-X on Kalshi @ (100 - yes_bid_K)

edge_cents = 100 - (leg1 + leg2 + fee_K + fee_P).

Fees (taker, per 1 contract/share):
  Kalshi: ceil(0.07 * p * (1-p) * 100)          [live_trade.taker_fee_cents]
  PMUS:   ceil(coef * p * (1-p) * 100), coef date-dependent (see below):
          gross 0.0695 outside the rebate window; net 0.02085
          (= 0.0695 * 0.30) while Polymarket US rebates 70% of the
          taker fee on API trades on straights, 12:01 AM ET Nov 21
          2026 through Dec 31, 2026 (email 2026-11-20, "API Trades Now
          Earn 70% Taker Fee Rebates on Polymarket US"; Polymarket
          intends to extend). "Straights" = single-leg trades (combos
          not yet eligible) — the whole registry qualifies. Rebates
          are paid weekly on Thursdays, moving to daily — so the net
          fee is realized with a lag, and the 1c floor in
          pmus_fee_cents makes the screen's net fee conservative vs
          the 0.30x gross actually paid. The code picks net vs gross
          from the timestamp (ET), never a manual flag. Edges assume
          API execution — the rebate is API-only, so a manual UI fill
          pays gross and the screen edge overstates it by ~1c/share.
          [docs.polymarket.us/fees; gross empirically confirmed
          2026-10-08: 1c on 90c buy and 89.9c sell]

Settled legs: every registry pair's Kalshi leg settled in Nov 2026
(the Nov 3 midterm election settled 11 politics legs Nov 4, AK last
on Nov 18; the Oct FOMC legs settled Oct 28). A settled leg has an
empty book, which used to print as the misleading error "kalshi book
one-sided" and looked like a broken writer. When the book comes back
one-sided, check_pair now reads the market status to disambiguate:
only a terminal status (closed/settled/finalized/determined) reports
a CLOSED row (no error) — any other non-active status, a missing
status, or a live market whose book is empty stays an error, so an
API/schema problem can never silently mark a live pair closed. A
book with one side populated is reported one-sided directly, with
no status read. A CLOSED row
carries no edges, so the 24h freshness guard in anomaly_screen.py
neither counts it as a good row nor as a failed run. The screen can
only FLAG again once the registry holds live pairs (S-067 refresh).
The status read costs one extra Kalshi call, but only on the
one-sided path — live pairs cost nothing extra.

No mids anywhere in the trigger math — you cross the spread or you have
nothing (Gemini Pro review 2026-10-08).

Paper log: results/pmus_pairs.jsonl gets one row per pair per run.
Console:  FLAG if edge >= 5.0c (the T-003 trade trigger)
          NOTE if edge >= 2.0c (worth watching)

This script NEVER places orders. T-003 stays research / paper-only; any
execution is manual paired execution per theses.md.
"""
import json
import math
import random
import sys
import time
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(BASE.parent))
from live_trade import client, top_of_book, taker_fee_cents  # noqa: E402

PAIRS_FILE = BASE / "pmus_pairs.json"
JOURNAL = BASE / "results" / "pmus_pairs.jsonl"

GW = "https://gateway.polymarket.us"
FLAG_CENTS = 5.0
NOTE_CENTS = 2.0
ET = ZoneInfo("America/New_York")

# PMUS taker-fee regime (Polymarket US email 2026-11-20, 15:41 PT,
# verified verbatim from Gmail id 1a1fb55e4630b157): 70% of the taker
# fee rebated on every API trade on straights (single-leg trades;
# combos not yet eligible) 12:01 AM ET Sat 2026-11-21 through Dec 31,
# 2026; Polymarket intends to extend. Gross coefficient 0.0695 for all
# API trades; net 0.0695 * (1 - 0.70) = 0.02085. The window is decided
# from the timestamp (ET) — never a manual flag — so the screen falls
# back to gross fees automatically if the window lapses. Kalshi's
# 0.07 (live_trade.taker_fee_cents) is unchanged. Cash timing: PMUS
# still debits the GROSS fee at execution and pays the rebate later
# (weekly Thursdays, moving to daily), so the net fee is the expected
# economic fee. The only consumers of pmus_fee_cents are edge math
# (here, pair_trade.py, pair_watch.py) — none of them uses it for
# cash/buying-power checks (verified 2026-11-20).
PMUS_FEE_GROSS_COEF = 0.0695
PMUS_FEE_NET_COEF = 0.02085
PMUS_REBATE_START = datetime(2026, 11, 21, 0, 1, tzinfo=ET)  # 12:01 AM ET
PMUS_REBATE_END = datetime(2027, 1, 1, 0, 0, tzinfo=ET)      # exclusive
# Date-granularity bounds, derived from the datetimes above (no
# parallel source of truth to drift when the window is extended).
# The microsecond keeps the final active day when END is midnight.
PMUS_REBATE_START_DATE = PMUS_REBATE_START.date()
PMUS_REBATE_END_DATE = (PMUS_REBATE_END - timedelta(microseconds=1)).date()


def pmus_fee_coefficient(when=None):
    """PMUS taker-fee coefficient for a moment or a date (default: now).

    Net 0.02085 inside the rebate window, gross 0.0695 outside it.
    A datetime is compared exactly against the window bounds
    (12:01 AM ET Nov 21, 2026 through Dec 31, 2026 — so 00:00 ET on
    Nov 21 is still gross); a bare date means that whole ET calendar
    day. A naive datetime raises instead of guessing a timezone."""
    if when is None:
        t = datetime.now(ET)
        return PMUS_FEE_NET_COEF if PMUS_REBATE_START <= t < PMUS_REBATE_END else PMUS_FEE_GROSS_COEF
    if isinstance(when, datetime):
        if when.tzinfo is None or when.tzinfo.utcoffset(when) is None:
            raise ValueError("pmus_fee_coefficient: naive datetime — pass an aware datetime or a date")
        t = when.astimezone(ET)
        return PMUS_FEE_NET_COEF if PMUS_REBATE_START <= t < PMUS_REBATE_END else PMUS_FEE_GROSS_COEF
    if isinstance(when, date):
        return PMUS_FEE_NET_COEF if PMUS_REBATE_START_DATE <= when <= PMUS_REBATE_END_DATE else PMUS_FEE_GROSS_COEF
    raise TypeError(f"pmus_fee_coefficient: bad `when` type {type(when).__name__}")


def pmus_fee_cents(price_dollars, when=None):
    """PMUS taker fee per share, ceil'd to the cent (min 1c in practice).

    `when` (date/aware-datetime, default now) selects the net vs gross
    coefficient via pmus_fee_coefficient; callers that omit it get
    the fee for today. Signature kept backward-compatible: existing
    callers (pair_trade.py, pair_watch.py) pass one positional arg.
    `price_dollars` is a dollar price in [0, 1] — cents passed by
    mistake raise instead of silently returning 1c."""
    p = price_dollars
    if not 0.0 <= p <= 1.0:
        raise ValueError(f"pmus_fee_cents: price {p!r} not in dollars [0, 1]")
    return max(1, math.ceil(pmus_fee_coefficient(when) * p * (1 - p) * 100))


def _fetch_json(url, retries=5):
    """GET with exponential backoff + jitter.

    The PMUS gateway (behind Cloudflare) intermittently drops connections
    (RemoteDisconnected / IncompleteRead, low-single-digit % of requests,
    bursty) even at gentle request rates — verified 2026-10-13: curl and
    single Python requests succeed while bursts fail, then recover on
    their own. Retries make the effective failure rate ~0.
    """
    last = None
    for i in range(retries):
        req = urllib.request.Request(url, headers={
            "Accept": "application/json",
            "User-Agent": "kalshi-lab-pmus/1 (research)",
        })
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            last = e
            time.sleep(min(8.0, 0.8 * 2 ** i) + random.uniform(0, 0.5))
    raise last


def pmus_bbo(slug):
    """Returns (bid, ask) in cents for the YES side of a PMUS market slug,
    defaulting a missing bid to 0 and a missing ask to 100, or (None, None)
    if the market is not open or the book is completely empty."""
    url = GW + "/v1/markets/" + urllib.parse.quote(slug) + "/bbo"
    try:
        md = _fetch_json(url)["marketData"]
    except Exception as e:
        raise RuntimeError(f"bbo fetch failed after retries ({type(e).__name__})") from e
    if md.get("state") != "MARKET_STATE_OPEN":
        return None, None
    best_bid = md.get("bestBid")
    best_ask = md.get("bestAsk")
    if best_bid is None and best_ask is None:
        return None, None
    bid = round(float(best_bid["value"]) * 100) if best_bid is not None else 0
    ask = round(float(best_ask["value"]) * 100) if best_ask is not None else 100
    return bid, ask


def check_pair(kc, pair):
    t = pair["kalshi_ticker"]
    now = datetime.now(ET)  # one timestamp for this pair's fee math —
    # the coefficient is captured once, so a window-transition
    # midnight cannot tear the edges vs the logged coefficient.
    try:
        yb_k, ya_k, _, _ = top_of_book(kc, t)
    except Exception as e:
        return {"pair": pair["name"], "error": f"kalshi book: {e}"}
    if yb_k is None or ya_k is None:
        # One-sided book: disambiguate a settled leg (legitimately
        # empty — every registry pair settled Nov 2026) from a thin
        # live book. Only a fully empty book can be settled, so the
        # status read runs only when BOTH sides are empty — a live
        # thin book with one side populated costs no extra call.
        # Only a terminal status closes the pair; any other
        # non-active status (None, initialized, paused) is an error,
        # never "closed", so an API/schema problem cannot silently
        # mark a live pair exhausted.
        if yb_k is None and ya_k is None:
            try:
                mkt = kc.get_market(t).get("market") or {}
                status = mkt.get("status")
                result = mkt.get("result")
            except Exception as e:
                return {"pair": pair["name"], "error": f"kalshi market: {e}"}
            if status in ("closed", "settled", "finalized", "determined"):
                return {"pair": pair["name"], "status": "closed",
                        "kalshi_status": status,
                        "kalshi_result": result,
                        "kalshi_ticker": t}
            if status != "active":
                return {"pair": pair["name"],
                        "error": f"kalshi status: {status!r}"}
            return {"pair": pair["name"], "error": "kalshi book empty"}
        return {"pair": pair["name"], "error": "kalshi book one-sided"}
    try:
        bid_p, ask_p = pmus_bbo(pair["pmus_yes_slug"])
    except Exception as e:
        return {"pair": pair["name"], "error": f"pmus bbo: {e}"}
    if ask_p is None:
        return {"pair": pair["name"], "error": "pmus book not open"}
    if pair.get("pmus_no_slug"):
        # complementary outcome is its own PMUS binary market
        try:
            _, ask_pc = pmus_bbo(pair["pmus_no_slug"])
        except Exception as e:
            return {"pair": pair["name"], "error": f"pmus bbo (no leg): {e}"}
        if ask_pc is None:
            return {"pair": pair["name"], "error": "pmus no-leg book not open"}
        no_desc = pair["pmus_no_slug"]
    else:
        # same-slug NO: buying NO @ q == selling YES @ (100-q), so the
        # executable buy-NO price is 100 - yes_bid.
        ask_pc = 100 - bid_p
        no_desc = pair["pmus_yes_slug"] + " (NO side)"

    # dir A: buy X on Kalshi @ ask, buy not-X on PMUS @ complementary ask
    # dir B: buy X on PMUS @ ask, buy not-X on Kalshi @ (100 - yes_bid)
    # The fee guard raises ValueError on an out-of-range PMUS price
    # (anomalous gateway read) — that is an error row for this pair,
    # never a crash mid-scan.
    try:
        cost_a = ya_k + ask_pc
        fee_a = taker_fee_cents(1, ya_k) + pmus_fee_cents(ask_pc / 100, when=now)
        edge_a = round(100 - cost_a - fee_a, 2)
        no_k_ask = 100 - yb_k
        cost_b = ask_p + no_k_ask
        fee_b = pmus_fee_cents(ask_p / 100, when=now) + taker_fee_cents(1, no_k_ask)
        edge_b = round(100 - cost_b - fee_b, 2)
    except ValueError as e:
        return {"pair": pair["name"], "error": f"edge math: {e}"}

    return {
        "pair": pair["name"],
        "pmus_fee_coef": pmus_fee_coefficient(now),
        "kalshi": {"ticker": t, "yes_bid": yb_k, "yes_ask": ya_k},
        "pmus": {"yes_slug": pair["pmus_yes_slug"],
                 "yes_bid": bid_p, "yes_ask": ask_p,
                 "no_ask": ask_pc, "no_via": no_desc},
        "dir_A_buyK_buyNotP": {"cost": cost_a, "fees": fee_a, "edge": edge_a},
        "dir_B_buyP_buyNotK": {"cost": cost_b, "fees": fee_b, "edge": edge_b},
    }


def selftest():
    """Unit check for the net-vs-gross fee date logic (no network).

    In-window dates (2026-11-21..2026-12-31 ET) must use the net
    coefficient 0.02085; dates outside it must use gross 0.0695.
    p=0.5 separates them: net ceil(0.02085*25)=1c, gross ceil(0.0695*25)=2c.
    Datetimes are compared exactly: the window opens 12:01 AM ET Nov 21,
    so 00:00 ET that day is still gross. A naive datetime must raise.
    """
    failures = []

    def check(label, got, want):
        if got != want:
            failures.append(f"{label}: got {got!r}, want {want!r}")

    def check_raises(label, fn, exc):
        try:
            fn()
        except exc:
            return
        except Exception as e:
            failures.append(f"{label}: raised {type(e).__name__}, want {exc.__name__}")
            return
        failures.append(f"{label}: no raise, want {exc.__name__}")

    check("coef 2026-11-21", pmus_fee_coefficient(date(2026, 11, 21)), 0.02085)
    check("coef 2026-12-31", pmus_fee_coefficient(date(2026, 12, 31)), 0.02085)
    check("coef 2026-11-20", pmus_fee_coefficient(date(2026, 11, 20)), 0.0695)
    check("coef 2027-01-01", pmus_fee_coefficient(date(2027, 1, 1)), 0.0695)
    check("coef aware dt 2026-11-21 00:30 ET",
          pmus_fee_coefficient(datetime(2026, 11, 21, 0, 30, tzinfo=ET)), 0.02085)
    check("coef aware dt 2026-11-21 00:00:30 ET (before 12:01 AM open)",
          pmus_fee_coefficient(datetime(2026, 11, 21, 0, 0, 30, tzinfo=ET)), 0.0695)
    check("coef aware dt 2026-11-21 00:01 ET (window opens)",
          pmus_fee_coefficient(datetime(2026, 11, 21, 0, 1, tzinfo=ET)), 0.02085)
    check("coef aware dt 2026-12-31 23:59 ET",
          pmus_fee_coefficient(datetime(2026, 12, 31, 23, 59, tzinfo=ET)), 0.02085)
    check("coef aware dt 2027-01-01 00:00 ET",
          pmus_fee_coefficient(datetime(2027, 1, 1, 0, 0, tzinfo=ET)), 0.0695)
    check("coef aware dt 2026-11-21 04:30 UTC (= 2026-11-20 23:30 ET)",
          pmus_fee_coefficient(datetime(2026, 11, 21, 4, 30, tzinfo=timezone.utc)), 0.0695)
    check_raises("coef naive datetime raises",
                  lambda: pmus_fee_coefficient(datetime(2026, 11, 21, 12, 0)), ValueError)
    check("fee p=0.5 in-window", pmus_fee_cents(0.5, date(2026, 11, 21)), 1)
    check("fee p=0.5 post-window", pmus_fee_cents(0.5, date(2027, 1, 1)), 2)
    check("fee p=0.5 pre-window", pmus_fee_cents(0.5, date(2026, 11, 20)), 2)
    check("fee p=0.2 in-window", pmus_fee_cents(0.2, date(2026, 12, 15)), 1)
    check("fee p=0.2 post-window", pmus_fee_cents(0.2, date(2027, 1, 1)), 2)
    check("fee p=0.9 floor", pmus_fee_cents(0.9, date(2026, 11, 21)), 1)
    check("fee p=0.0 floor (ceil(0)=0 -> 1c)", pmus_fee_cents(0.0, date(2026, 11, 21)), 1)
    check("fee p=1.0 floor (ceil(0)=0 -> 1c)", pmus_fee_cents(1.0, date(2026, 11, 21)), 1)
    check_raises("fee p=50 (cents, not dollars) raises",
                  lambda: pmus_fee_cents(50), ValueError)
    if failures:
        print("SELFTEST FAIL:")
        for f in failures:
            print(f"  {f}")
        return 1
    print("SELFTEST PASS: net 0.02085 in-window (12:01 AM ET 2026-11-21 "
          "through Dec 31, 2026), gross 0.0695 outside; naive datetimes "
          "raise; fee floor 1c holds")
    return 0


def main(argv=None):
    if argv == ["--selftest"]:
        return selftest()
    if argv:
        sys.exit(f"unknown args: {argv} (only --selftest is supported)")
    if not PAIRS_FILE.exists():
        sys.exit(f"no pairs file at {PAIRS_FILE}")
    pairs = json.loads(PAIRS_FILE.read_text())
    kc = client()  # prod read; dies loudly if the key is missing
    ts = datetime.now(timezone.utc).isoformat()
    JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    results = []
    with open(JOURNAL, "a") as f:
        for p in pairs:
            r = check_pair(kc, p)
            r["ts"] = ts
            f.write(json.dumps(r) + "\n")
            results.append(r)
            time.sleep(0.4)  # don't burst-trip the gateway between reads
    for r in results:
        if "error" in r:
            print(f"SKIP {r['pair']}: {r['error']}")
            continue
        if r.get("status") == "closed":
            print(f"CLOSED {r['pair']}: kalshi {r.get('kalshi_status')} "
                  f"(result {r.get('kalshi_result')}) — no book, pair exhausted")
            continue
        ea = r["dir_A_buyK_buyNotP"]["edge"]
        eb = r["dir_B_buyP_buyNotK"]["edge"]
        tag = "FLAG" if max(ea, eb) >= FLAG_CENTS else ("NOTE" if max(ea, eb) >= NOTE_CENTS else "ok")
        print(f"[{tag}] {r['pair']}: edgeA={ea}c edgeB={eb}c "
              f"(K {r['kalshi']['yes_bid']}/{r['kalshi']['yes_ask']}, "
              f"P {r['pmus']['yes_bid']}/{r['pmus']['yes_ask']}, P-no-ask {r['pmus']['no_ask']})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

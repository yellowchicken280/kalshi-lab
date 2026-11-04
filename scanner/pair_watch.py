#!/usr/bin/env python3
"""pair_watch.py -- tonight-only pair-trade monitor for T-016 (DRY-RUN ONLY).

Watches the Vinny pair (YES Hyde-Smith SENATEMS-26-R + YES Below-45
RSENATESEATS-27-B45), triangulates the Senate seat count against the
Alaska + Mississippi race markets, and screens cross-venue (PMUS) legs.
NEVER places an order: it prints what it WOULD execute and appends rows
to results/pair_watch.jsonl. Live execution is a separate, parent-owned
decision; this script has no --live flag.

TRIANGULATION (primary structure, added 2026-11-03 ~23:30 PT).
AP lists FIVE Senate races still uncalled (AK, MI, MS, MT, NE), but the
race markets show only TWO are genuinely live (verified live
2026-11-03 ~23:27 PT via the orderbook endpoint):
  AK: SENATEAK-26-R bid/ask 14/15c (Peltola leads 54.1-42.8, 54% in)
  MS: SENATEMS-26-R bid/ask 27/28c (28-vote tie, affidavits out)
  MI: SENATEMI-26-R ask 0.1c -- market-decided D (El-Sayed projected)
  MT: SENATEMT-26-R bid 99.9c -- market-decided R
  NE: SENATENE-26-R bid/ask 99.4/99.8c -- market-decided R
So R total = N + (AK red ? 1 : 0) + (MS red ? 1 : 0) with N = 44
(31 seats not up this year held by R + 13 R-won among decided /
leading 2026 races excluding AK/MS: 8 called + 5 leading-R per
AP/NBC projections as of 23:20 PT Nov 3; R total = 44 + AK + MS).
N = 44 is MARKET-IMPLIED and verified by joint consistency, not a
headcount: the ladder distribution (B45 63.5 / E45 31.5 / E46 4.0c
at 23:40 PT) matches the race-implied distribution at N = 44
(A~0.20, M~0.255 -> P(0 reds)=0.596, P(1)=0.353, P(2)=0.051
independence) at two separate times (21:12 and 23:40 PT). N = 45
would make B45 (R<=44) impossible (0c, but it trades at 63c) and
N = 40 would make it certain (100c) -- both contradicted by the
ladder. MI/MT/NE are re-checked on EVERY core read: if any of them
goes live again (mid in 2-98c) or becomes unreadable, the
triangulation gate closes (fair_ok=False, flags suppressed) -- see
core_read(). A third live race makes P(R<=44) != P(both blue), so
the pair fair is wrong and nothing may fire until a human re-bases N.
CORRECTION (Argon v3, 2026-11-04): under N = 44, MS-red and B45
are MUTUALLY EXCLUSIVE -- MS red means R >= 45, so B45 loses.
Both-win = 0 (not ~3% as an earlier draft said); both-lose =
P(MS blue AND AK red) ~15%; exactly one wins ~85%. The EV formula
is unchanged (EV = P(MS red) + P(B45) - sum - fees, which does not
depend on the joint structure), but the pair is NOT a hedge: it pays
$1 with probability ~90% and $0 with probability ~10%.

Fair value is LIVE, not fixed: fair_ms = mid(MS race book),
fair_b45 = race-implied P(R <= 44) at rho=0.3 from the live AK/MS
mids, fair_sum = fair_ms + fair_b45. A fixed fair would go stale the
moment a race resolves; the live fair re-bases itself every poll.
The fair is UNCOMPUTABLE (and nothing fires) when either race book
is one-sided or dead -- that is the B1 guard: a dead MS book can never
produce a phantom trigger. senate_model --dist is INVALID tonight
(run 2026-11-03 ~23:05 PT: 2/35 Kalshi quotes, modal R=51 -- a stale
pre-election prior). Do not use the model fair for this pair tonight.

Why sum<100c is NOT the trigger (2026-11-03 lesson): the legs are
not complementary. Under N = 44, MS-red and B45 are mutually
exclusive (MS red -> R >= 45 -> B45 loses), so both-win = 0;
both-lose (MS blue AND AK red) is ~15%. EV per pair = fair_sum -
sum_asks - fees; the "sum<100 locks profit" reading assumes exactly
one leg always wins, which is false here (and the pair is not a
hedge: it pays $1 with probability ~90% and $0 with probability
~10%). The trigger is on the fair-sum edge, not sum<100.

Books are read from the public Kalshi API (no auth, no egress tunnel
needed for quotes). Orderbook parse per AGENTS.md: orderbook_fp
yes_dollars/no_dollars are YES/NO BIDS sorted ascending; best bid is
the LAST element; YES ask = 1 - best NO bid; the size at the YES ask
is proxied by the best NO bid size.

Kalshi 429 hard stop: any bulk pull returning 429 stops ALL further
Kalshi API calls this run, logs the blocker, and exits 2. In loop
mode a 429 pauses polling with backoff (60s, doubling to 300s cap)
and never trades on stale data.

LOOP MODE (--loop, added 2026-11-03 ~23:16 PT per Vinny: no 30-min
cron, constant monitoring because the volatile moments are fast).
Polls every --interval seconds (default 30). Per poll: the T-016
core read + B45 triangulation. Full screens (ladder sum, control vs
seats, PMUS) every 10th poll. On a trigger: RE-VERIFY on a fresh
read immediately before any (simulated) order, never trade on a
stale poll. Idempotency: max 100 pairs TOTAL across the night
(state file results/pair_watch_state.json), plus a re-arm rule --
after a fire the sum must rise back above trigger+5c before the
next fire. Guards: the kill-switch file and the daily realized-loss
kill are evaluated at fire time; a present kill switch disables
firing outright. Logging in loop mode: rows only for fires,
near-misses (net >= 0 or sum within 5c of the trigger), errors,
fills, and a heartbeat every --heartbeat-min (default 30) -- NOT a
row per poll. Stdout gets one compact line per poll (service journal).

Other-pair screens (same run, same log):
  - Ladder sum: sum of YES asks across all 15 RSENATESEATS-27 legs
    vs 100c (buy-all-legs arb; fees ~1c/leg). Log if net edge >= 3c.
  - Triangulation legs: each ladder leg (B45/E45/E46) vs the
    race-implied probability at rho in {0, 0.3, 0.5}. Edges are
    computed on EXECUTABLE prices (buy YES @ ask for the cheap
    direction, buy NO @ 100-bid for the rich direction), never
    mids. Flag only if the executable edge is >= 3c after fees at
    ALL three rhos. A deviation inside the correlation band is
    uncertainty, not a dislocation. Legs beyond N+2 (E47+) have
    implied prob 0 with no executable hedge (no third live race to
    buy), so they are never flagged. Flags are suppressed entirely
    when the triangulation gate is closed (a third race live or
    unreadable).
  - Control vs seats: CONTROLS-2026-D vs ladder-implied P(Dem
    control) = P(R <= 49) = B45+E45+E46+E47+E48+E49 mids.
  - PMUS cross-venue: (a) the T-003 pmus_pairs.py screen as a
    subprocess (best effort; needs prod keys + egress tunnel);
    (b) PMUS AK/MS race BBOs vs Kalshi race mids, as cross-venue
    race pairs (buy R cheap venue + buy D other venue); (c) PMUS
    seats-ladder legs (slugs from the Nov 3 market index:
    senate-gop-2026-11-03-lte45/-46/.../-56/-gte57) vs the
    race-implied distribution. PMUS live execution goes ONLY through
    pair_trade.py + the T-003 bars (FLAG >=5c net full-size, >=3c
    net probationary at execution, settlement equivalence, depth at
    size, clean red-team, probationary size). Never live-trade a
    PMUS leg alone; this script invents no PMUS execution path.

Usage:
  pair_watch.py [--trigger-sum 85] [--pairs 100] [--rho 0.3]
                [--min-net-edge 2.0] [--skip-pmus] [--selftest]
  pair_watch.py --loop [--interval 30] [--max-polls N]
                [--heartbeat-min 30]
"""
import argparse
import json
import math
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
# Direct imports, no silent fallbacks (Argon v4 B4): if live_trade
# or pmus_pairs cannot be imported, this script must die loudly at
# startup -- a fallback day_realized_pnl_cents() returning 0.0 would
# silently disable the daily realized-loss kill.
from live_trade import (taker_fee_cents as _kalshi_fee,
                        day_realized_pnl_cents,
                        day_loss_kill_cents)
from pmus_pairs import pmus_fee_cents as _pmus_fee

LOG = BASE / "results" / "pair_watch.jsonl"
STATE_FILE = BASE / "results" / "pair_watch_state.json"
API = "https://api.elections.kalshi.com/trade-api/v2"
PMUS_GW = "https://gateway.polymarket.us"
KILL_SWITCH = Path.home() / ".kalshi" / "kill_switch"

MS_TICKER = "SENATEMS-26-R"
AK_TICKER = "SENATEAK-26-R"
B45_TICKER = "RSENATESEATS-27-B45"
# Races AP lists as uncalled; the market decides which are live.
RACE_TICKERS = {"AK": AK_TICKER, "MS": MS_TICKER, "MI": "SENATEMI-26-R",
                "MT": "SENATEMT-26-R", "NE": "SENATENE-26-R"}
LADDER_LEGS = ["RSENATESEATS-27-B45"] + [
    f"RSENATESEATS-27-E{k}" for k in range(45, 58)
] + ["RSENATESEATS-27-A57"]
CONTROL_TICKER = "CONTROLS-2026-D"
# R seats from decided races: 31 not up + 13 R-won ex-AK/MS
# (8 called + 5 leading-R, AP/NBC ~23:20 PT Nov 3). The ladder-leg
# mapping below (B45 <-> P(0 reds), E45 <-> P(1), E46 <-> P(2))
# holds ONLY for N_BASE = 44: R = 44 + AK + MS, so R<=44 iff both
# races go blue. Verified by joint consistency at 21:12 and 23:40 PT
# (see module docstring); if N is ever re-based, the mapping must
# change with it (N=43 -> B45 = P(0)+P(1)).
N_BASE = 44
# PMUS race slugs, verified in results/market_index.json (Nov 3 refresh).
PMUS_RACE = {"AK": ("ewc-usse-ak-2026-11-03-rep",
                    "ewc-usse-ak-2026-11-03-dem"),
             "MS": ("ewc-usse-ms-2026-11-03-rep",
                    "ewc-usse-ms-2026-11-03-dem")}
# PMUS ladder legs: lte45 = R<=45, -46 = R=46, ..., gte57 = R>=57.
PMUS_LADDER = {"lte45": "senate-gop-2026-11-03-lte45",
               **{str(k): f"senate-gop-2026-11-03-{k}"
                  for k in range(46, 57)},
               "gte57": "senate-gop-2026-11-03-gte57"}

DEFAULT_TRIGGER_SUM_C = 85.0
DEFAULT_PAIRS = 100
DEFAULT_RHO = 0.3
DEFAULT_MIN_NET_EDGE_C = 2.0
# Maximum bid-ask spread (cents) a core book may carry for the
# fair to be trusted (Argon v6 B1): a 0.1c stub bid under a 35c ask
# makes mid_c() a phantom mid and manufactures ~13c of false fair.
# Election-night core books run 1-3c; 10c blocks stubs without
# blocking normal volatility.
DEFAULT_MAX_SPREAD_C = 10.0
OTHER_MIN_NET_EDGE_C = 3.0
DEFAULT_INTERVAL_S = 30
DEFAULT_HEARTBEAT_MIN = 30
FULL_SCREEN_EVERY = 10  # polls between full screens in loop mode


class Kalshi429(Exception):
    """A bulk pull returned 429: hard stop, no further Kalshi calls.

    Deliberately inherits from Exception, NOT RuntimeError: the
    screen functions catch (Unquotable, RuntimeError) for skippable
    failures, and a 429 must never be swallowed into a "skip and
    continue" -- it must propagate to the hard-stop handler.
    """


class Unquotable(RuntimeError):
    """A book is empty/one-sided/settled: no executable quote.

    Carries the partial book (book=) when one side is still
    quotable, so a caller need not re-fetch the orderbook to read
    the surviving side (Argon v5 MINOR 1 / ponytail 1).
    """
    def __init__(self, message, book=None):
        super().__init__(message)
        self.book = book


def fetch_json(url, timeout=15):
    """GET a JSON URL. Raises Kalshi429 on HTTP 429.

    NOTE (Argon v7 MINOR 2): the 429 exception is named for Kalshi
    but fetch_json is also used for the PMUS gateway
    (pmus_bbo_strict), which catches Kalshi429 itself and retries.
    A future non-Kalshi caller must catch Kalshi429 explicitly and
    NOT treat it as the Kalshi hard stop.
    """
    req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab pair_watch/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code == 429:
            raise Kalshi429(f"HTTP 429 from {url}")
        try:
            body = e.read()[:200]
        except Exception:
            body = b"<unreadable>"
        raise RuntimeError(f"HTTP {e.code} from {url}: {body!r}")
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise RuntimeError(f"URL error for {url}: {e}")


def pmus_bbo_strict(slug, retries=3):
    """(bid, ask) in cents for a PMUS market slug via the public gateway.

    STRICT, unlike pmus_pairs.pmus_bbo: a missing bestBid or bestAsk
    returns (None, None) instead of coercing to 0/100. A one-sided
    PMUS book has no executable price on the missing side, and
    coercing it would manufacture phantom mids and phantom flags
    (Argon v3 B6). Returns (None, None) if the market is not open
    or the book is completely empty. Raises RuntimeError after
    retries on gateway failure (the caller decides whether that is
    fatal). The gateway's own error body (e.g. code 5 on a halted /
    delisted slug) is surfaced verbatim so it reads as a gateway
    failure, not a closed market.
    """
    url = PMUS_GW + "/v1/markets/" + urllib.parse.quote(slug) + "/bbo"
    last = None
    payload = None
    for i in range(retries):
        try:
            payload = fetch_json(url, timeout=25)
            break
        except Kalshi429 as e:
            # PMUS gateway 429: transient, worth a retry.
            last = e
            time.sleep(min(8.0, 0.8 * 2 ** i))
        except RuntimeError as e:
            # fetch_json raises RuntimeError for both transport
            # errors ("URL error ...") and HTTP errors ("HTTP 404
            # ..."). Only transport errors are transient: an HTTP
            # response (e.g. 404 on a halted/delisted slug) is
            # permanent, so fail fast instead of sleeping 5.6s per
            # closed slug inside the 30s poll loop (Argon v5
            # MINOR 2). The next poll retries it anyway.
            if str(e).startswith("URL error"):
                last = e
                time.sleep(min(8.0, 0.8 * 2 ** i))
            else:
                raise
    else:
        raise RuntimeError(f"pmus bbo {slug} failed after retries "
                           f"({type(last).__name__}: {last})")
    if "marketData" not in payload:
        # Gateway error body, e.g. {"code": 5, "message": ...}: the
        # slug exists in the index but /bbo cannot serve it (market
        # halted/settled/delisted, or a gateway fault). Permanent --
        # never retried. Surface the gateway's own message so the
        # caller can tell it apart from a closed market.
        raise RuntimeError(
            f"gateway code {payload.get('code')}: "
            f"{payload.get('message')}")
    md = payload["marketData"]
    if md.get("state") != "MARKET_STATE_OPEN":
        return None, None
    return _pmus_bbo_parse(md)


def _pmus_bbo_parse(md):
    """Pure parse of a PMUS marketData dict -> (bid, ask) in cents.

    A missing "value" (empty side) is unquotable, not a 0/100
    coercion (Argon v3 B6). Prices keep 0.1c precision like
    parse_orderbook; a crossed book (bid >= ask) is stale data.
    """
    best_bid = md.get("bestBid") or {}
    best_ask = md.get("bestAsk") or {}
    if best_bid.get("value") is None or best_ask.get("value") is None:
        return None, None
    bid = round(float(best_bid["value"]) * 100, 1)
    ask = round(float(best_ask["value"]) * 100, 1)
    if bid >= ask:
        return None, None
    return bid, ask


def parse_orderbook(d, ticker):
    """Parse an orderbook_fp payload into executable YES bid/ask.

    Pure function (no network) so the selftest can cover it. YES ask is
    implied by the best NO bid; the YES bid side may be absent.
    Prices are float cents to 1 decimal: the books tick in 0.1c steps
    near 0/100 (tapered_deci_cent), and int-rounding a 0.5c ask to 0c
    would understate the pair sum. A crossed book (bid >= ask) is
    flagged, not silently accepted: crossed quotes are stale data.
    """
    ob = d.get("orderbook_fp") or {}
    yd = ob.get("yes_dollars") or []
    nd = ob.get("no_dollars") or []
    if not nd:
        # No NO bids: no executable YES ask. The YES-bid side may
        # still be quotable (MT tonight: YES bid 99.9c, no NO bids)
        # -- carry it on the exception so the caller can decide
        # from it without a second /orderbook fetch (Argon v5
        # MINOR 1).
        partial = {"ticker": ticker,
                   "yes_bid_c": (round(float(yd[-1][0]) * 100, 1)
                                 if yd else None),
                   "yes_ask_c": None, "ask_depth": None,
                   "crossed": False}
        raise Unquotable(
            f"{ticker}: no NO bids -- no executable YES ask",
            book=partial)
    no_bid_c = round(float(nd[-1][0]) * 100, 1)
    yes_ask_c = round(100 - no_bid_c, 1)
    ask_depth = float(nd[-1][1])
    yes_bid_c = round(float(yd[-1][0]) * 100, 1) if yd else None
    crossed = yes_bid_c is not None and yes_bid_c >= yes_ask_c
    return {"ticker": ticker, "yes_bid_c": yes_bid_c,
            "yes_ask_c": yes_ask_c, "ask_depth": ask_depth,
            "crossed": crossed}


def mid_c(book):
    """Executable mid in cents. With no YES bids the effective bid is
    0c (not the ask): a vanished bid side must drag the mid down, never
    leave it at the ask, or a dead book would look fairly priced."""
    if book["yes_bid_c"] is None:
        return book["yes_ask_c"] / 2
    return (book["yes_bid_c"] + book["yes_ask_c"]) / 2


def spread_c(book):
    """Bid-ask spread in cents, or None if one-sided (no YES bid)."""
    if book["yes_bid_c"] is None:
        return None
    return round(book["yes_ask_c"] - book["yes_bid_c"], 1)


def spread_ok(book, cap):
    """A book is tight enough to trust: two-sided, not crossed,
    spread <= cap. A 0.1c stub bid under a 35c ask passes a naive
    'bid is not None' check but makes mid_c() a phantom mid --
    the spread gate is what catches it (Argon v6 B1)."""
    s = spread_c(book)
    return (s is not None and s <= cap and not book["crossed"])


def get_orderbook(ticker):
    """Return executable YES bid/ask (cents) + ask-side depth for a ticker.

    A YES buy only needs the ask side: YES ask = 1 - best NO bid, and
    the depth at the ask is proxied by the best NO bid size (the contra
    side a YES buyer lifts). The YES bid side may be absent (one-sided
    book) without blocking a buy; yes_bid_c is None then. Raises
    Unquotable only when there is no NO bid at all, i.e. no executable
    YES ask exists.
    """
    d = fetch_json(f"{API}/markets/{ticker}/orderbook")
    return parse_orderbook(d, ticker)


def race_implied(probs, rho=0.0):
    """Race-implied distribution of the number of red wins among the
    live races: {0: P(0 reds), 1: P(1 red), ...}.

    Base case is independence (convolution of the binary probs).
    With exactly two live races and rho != 0, a binary-correlation
    adjustment is applied: Cov = rho*sqrt(p1(1-p1)p2(1-p2)),
    P(0) += Cov, P(1) -= 2*Cov, P(2) += Cov (AK/MS are positively
    correlated through the national environment; rho=0.3 is the
    base case, 0-0.5 the sensitivity range). The covariance is
    CLAMPED to the Frechet-Hoeffding bounds -- an unclamped Cov can
    exceed the maximum mathematically possible correlation when the
    two marginals diverge (e.g. p1=0.05, p2=0.40, rho=0.5 gives a
    negative P(AK red, MS blue) and fair_sum > 100c, Argon v3 B2).
    After adjustment every entry is clamped to [0, 1] and the
    distribution is renormalized to sum to 1. With 1 or 3+ live
    races no correlation adjustment exists in this form -- the
    caller must use rho=0 and flag the correlation uncertainty as
    unmodeled.
    """
    dist = {0: 1.0}
    for p in probs:
        nxt = {}
        for k, v in dist.items():
            nxt[k] = nxt.get(k, 0.0) + v * (1 - p)
            nxt[k + 1] = nxt.get(k + 1, 0.0) + v * p
        dist = nxt
    if rho != 0.0:
        if len(probs) != 2:
            raise ValueError("correlation adjustment needs exactly "
                             "2 live races")
        p1, p2 = probs
        cov = rho * math.sqrt(p1 * (1 - p1) * p2 * (1 - p2))
        cov_max = min(p1 * (1 - p2), (1 - p1) * p2)
        cov_min = -min(p1 * p2, (1 - p1) * (1 - p2))
        cov = max(cov_min, min(cov_max, cov))
        dist[0] = dist.get(0, 0.0) + cov
        dist[1] = dist.get(1, 0.0) - 2 * cov
        dist[2] = dist.get(2, 0.0) + cov
    dist = {k: max(0.0, min(1.0, v)) for k, v in dist.items()}
    total = sum(dist.values())
    return {k: round(v / total if total > 0 else v, 4)
            for k, v in sorted(dist.items())}


def pair_fees_cents(pairs, ms_ask_c, b45_ask_c):
    """Exact Kalshi taker fees per pair, both legs (live_trade formula)."""
    f_ms = _kalshi_fee(pairs, ms_ask_c) / pairs
    f_b45 = _kalshi_fee(pairs, b45_ask_c) / pairs
    return round(f_ms + f_b45, 2)


def decide(sum_asks_c, net_edge_c, depth_ok, two_sided, fair_ok,
           guards_ok, tri_ok, trigger_sum, min_net_edge):
    """The T-016 entry decision, as a pure function so the selftest can
    cover it. ALL gates must hold: sum, net edge, depth, two-sided
    books, a computable live fair, the pre-order guards, AND the
    triangulation gate (tri_ok: MI/MT/NE all still market-decided --
    a third live race, or an unreadable third-race book, makes the
    2-variable fair wrong, so nothing may fire). A collapsed book or
    a dead race market (fair_ok False) must NOT fire even when the
    sum is far below the trigger -- that print is the fair breaking,
    not an edge appearing."""
    return (net_edge_c is not None
            and sum_asks_c <= trigger_sum
            and net_edge_c >= min_net_edge and depth_ok
            and two_sided and fair_ok and guards_ok and tri_ok)


def pre_order_guards(portfolio_dollars=260.01):
    """Kill-switch + daily realized-loss kill, evaluated at fire time.

    Kill switch: ~/.kalshi/kill_switch present -> firing disabled.
    Daily loss kill: the lab's canonical helpers from live_trade --
    day_realized_pnl_cents() (position-based, harness journal only;
    personal trades never trip or mask it) against
    day_loss_kill_cents() (max $10 / 10% of portfolio). The day is
    the lab's trading day (US Eastern, via live_trade.trading_today);
    hand-rolling the journal scan here once compared a PT date
    against UTC journal timestamps and silently skipped every
    close_pnl row after 16:00 PT (Argon v3 B5). The portfolio value
    is a parameter defaulting to the last verified live read
    ($260.01, Oct 29) -- pass --portfolio-dollars to override.
    Returns (ok, details). An exception (unreadable journal, etc.)
    blocks firing (fail closed).
    """
    details = {"kill_switch_present": KILL_SWITCH.exists(),
               "portfolio_dollars": portfolio_dollars}
    if details["kill_switch_present"]:
        return False, details
    try:
        realized_c = float(day_realized_pnl_cents())
        kill_c = float(day_loss_kill_cents(
            int(round(portfolio_dollars * 100))))
        details["day_realized_cents"] = round(realized_c, 2)
        details["kill_threshold_cents"] = round(kill_c, 2)
        if realized_c <= -kill_c:
            return False, details
        return True, details
    except Exception as e:  # unreadable journal: fail closed
        details["error"] = f"{type(e).__name__}: {e}"
        return False, details


def load_state():
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text())
        except Exception:
            # Corrupt/unreadable state must NEVER reset to 0 pairs
            # committed (that would allow re-buying a dip already
            # bought). Back the corrupt file up and start CAPPED:
            # pairs_committed = cap, rearmed False, so the loop can
            # observe but never fire until a human clears it.
            # (Argon v4 MINOR 5.)
            ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            backup = STATE_FILE.with_suffix(f".corrupt-{ts}.json")
            try:
                STATE_FILE.rename(backup)
            except Exception:
                pass
            print(f"WARNING: state file corrupt, backed up to {backup}; "
                  f"starting CAPPED (no firing) until cleared.")
            return {"pairs_committed": 10 ** 9, "last_fire_ts": None,
                    "last_fire_sum_c": None, "rearmed": False, "polls": 0,
                    "started_ts": datetime.now(timezone.utc).isoformat(),
                    "last_heartbeat_ts": None, "state_corrupt": True}
    return {"pairs_committed": 0, "last_fire_ts": None,
            "last_fire_sum_c": None, "rearmed": True, "polls": 0,
            "started_ts": datetime.now(timezone.utc).isoformat(),
            "last_heartbeat_ts": None}


def save_state(state):
    # Atomic write: a partial write (SIGINT/SIGTERM mid-write)
    # would trip the corrupt-state lockout on the next run and
    # cap the loop out of firing (Argon v7 MINOR 1). Write to a
    # temp sibling and os.replace() onto the state file.
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE_FILE.with_suffix(".tmp.json")
    tmp.write_text(json.dumps(state, indent=1))
    os.replace(tmp, STATE_FILE)


def log_row(row):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    row["ts"] = datetime.now(timezone.utc).isoformat()
    row["kind"] = row.get("kind", "pair_watch")
    with open(LOG, "a") as f:
        f.write(json.dumps(row) + "\n")

def screen_ladder_sum(pairs, seed_books=None):
    """Sum of YES asks across all 15 ladder legs vs 100c.

    Fetches each leg's book ONCE and returns (result, books) so the
    control-vs-seats screen can reuse the same books instead of
    re-fetching them. seed_books pre-seeds legs already read (e.g. B45
    from the core read) and is populated IN PLACE: an unquotable or
    crossed tail leg must not discard the legs already fetched --
    the triangulation screen only needs B45/E45/E46, and a dead
    E47 must not silently kill it (Argon v6 B3). A 429 aborts the
    whole run via Kalshi429. If any leg fails, the sum itself is
    unquotable (its "errors" map says which legs), but the fetched
    books are still returned for the other screens.
    """
    books = seed_books if seed_books is not None else {}
    asks = {}
    errors = {}
    for t in LADDER_LEGS:
        if t not in books:
            try:
                books[t] = get_orderbook(t)
            except Kalshi429:
                raise
            except (Unquotable, RuntimeError) as e:
                errors[t] = str(e)
                continue
            time.sleep(0.1)
        if books[t]["crossed"]:
            # A crossed leg's ask is stale data: exclude it from
            # the sum, but keep the book for the other screens
            # (Argon v6 MINOR 2).
            errors[t] = "crossed book"
            continue
        asks[t] = books[t]["yes_ask_c"]
    if errors:
        return ({"quotable": False, "errors": errors,
                 "legs": asks}, books)
    total = round(sum(asks.values()), 1)
    fees = sum(_kalshi_fee(pairs, a) / pairs for a in asks.values())
    net = round(100 - total - fees, 2)
    return ({"quotable": True, "legs": asks, "sum_asks_c": total,
             "fees_c": round(fees, 2), "net_edge_c": net}, books)


def screen_control_vs_seats(books):
    """CONTROLS-2026-D mid vs ladder-implied P(Dem control).

    Ladder-implied P(Dem control) = P(R <= 49) = B45 + E45 + E46 + E47
    + E48 + E49 mids, taken from the books map fetched by
    screen_ladder_sum (no extra ladder reads). Returns quotable=False
    when the books map is incomplete (a leg failed to read -- never
    KeyError on a missing leg) or the control book is unquotable
    (expected on election night once resolved). One-sided legs
    contribute ask/2 (mid_c) -- an approximation, flagged by the
    quotable legs' spreads in the log.
    """
    if any(t not in books for t in LADDER_LEGS[:6]):
        return {"quotable": False,
                "reason": "ladder books incomplete for R<=49"}
    if any(books[t]["crossed"] for t in LADDER_LEGS[:6]):
        return {"quotable": False,
                "reason": "crossed ladder leg book"}
    try:
        c = get_orderbook(CONTROL_TICKER)
    except (Unquotable, RuntimeError) as e:
        return {"quotable": False, "reason": str(e)}
    if c["crossed"]:
        return {"quotable": False, "reason": "crossed control book"}
    mids = {t: mid_c(books[t]) for t in LADDER_LEGS[:6]}
    implied = round(sum(mids.values()), 1)
    control_mid = mid_c(c)
    return {"quotable": True, "control_mid_c": control_mid,
            "ladder_implied_dem_c": implied,
            "gap_c": round(control_mid - implied, 1)}


def screen_pmus(timeout=240):
    """Run the T-003 pmus_pairs.py screen as a subprocess (best effort).

    Returns parsed [FLAG]/[NOTE]/[ok]/SKIP lines. A non-zero exit
    code is a failure, not a clean "0 FLAG/NOTE" -- the subprocess
    result is never trusted without its return code. Any failure is
    returned as an error string; it never fails the monitor.
    """
    try:
        r = subprocess.run(
            [sys.executable, "pmus_pairs.py"], cwd=str(BASE),
            capture_output=True, text=True, timeout=timeout)
        if r.returncode != 0:
            return {"ok": False,
                    "error": f"pmus_pairs.py exit {r.returncode}: "
                             f"{r.stderr.strip()[-200:]}"}
        lines = [l for l in r.stdout.splitlines()
                 if l.startswith(("[FLAG]", "[NOTE]", "[ok]", "SKIP"))]
        return {"ok": True, "lines": lines,
                "stderr_tail": r.stderr.strip()[-300:] if r.stderr else ""}
    except Exception as e:
        return {"ok": False, "error": f"{type(e).__name__}: {e}"}


def screen_pmus_races(ms_book, ak_book, pairs=100):
    """PMUS AK/MS race BBOs vs the Kalshi race books, as cross-venue
    race pairs: buy R on the cheap venue + buy D on the other venue.

    The Kalshi books are the ones core_read() already fetched -- no
    re-fetch (a second read would be a different timestamp and a
    second 429 surface). For each race: dir1 = buy R on Kalshi @ ask
    + buy D on PMUS @ Dem-slug ask; dir2 = buy R on PMUS @ Rep ask
    + buy D on Kalshi @ (100 - Kalshi R yes_bid). Edge after BOTH
    venues' taker fees. Flags net edge >= 3c. PMUS BBO is
    top-of-book only; depth is unverified, so a flag is a paper
    lead, never an order. Kalshi fees are the per-contract fee at
    the intended size (pairs), not the 1-lot ceil: _kalshi_fee(1,
    4c) charges 1.00c/contract while the true fee at 100 contracts
    is 0.27c -- the 1-lot fee understates edges by up to ~1c/leg
    (Argon v5 B3). The PMUS fee stays the 1-lot per-share ceil
    (pmus_fee_cents has no count parameter, same as the T-003
    screen) -- conservative by <1c/leg.
    """
    out = {}
    for name, kbook in (("AK", ak_book), ("MS", ms_book)):
        rep_slug, dem_slug = PMUS_RACE[name]
        try:
            rep_bid, rep_ask = pmus_bbo_strict(rep_slug)
            dem_bid, dem_ask = pmus_bbo_strict(dem_slug)
        except Exception as e:
            out[name] = {"ok": False, "error": str(e)}
            continue
        if rep_ask is None or dem_ask is None:
            out[name] = {"ok": False, "error": "pmus race book not open"}
            continue
        if kbook["yes_bid_c"] is None or kbook["crossed"]:
            out[name] = {"ok": False,
                         "error": "kalshi race one-sided or crossed"}
            continue
        k_ask = kbook["yes_ask_c"]
        k_no_ask = round(100 - kbook["yes_bid_c"], 1)  # buy D on Kalshi
        f1 = (_kalshi_fee(pairs, k_ask) / pairs
              + _pmus_fee(dem_ask / 100))
        f2 = (_pmus_fee(rep_ask / 100)
              + _kalshi_fee(pairs, k_no_ask) / pairs)
        e1 = round(100 - k_ask - dem_ask - f1, 2)
        e2 = round(100 - rep_ask - k_no_ask - f2, 2)
        out[name] = {"ok": True,
                     "kalshi_mid_c": mid_c(kbook),
                     "pmus_rep_bid_ask": [rep_bid, rep_ask],
                     "pmus_dem_bid_ask": [dem_bid, dem_ask],
                     "dir_K_R_plus_P_D_edge_c": e1,
                     "dir_P_R_plus_K_D_edge_c": e2,
                     "flag": max(e1, e2) >= OTHER_MIN_NET_EDGE_C}
    return out


def screen_pmus_ladder(race_dist_by_rho, base_rho=0.3):
    """PMUS seats-ladder legs vs the race-implied distribution.

    Mapping (PMUS event senate-gop-2026-11-03): lte45 = P(R<=45),
    -46 = P(R=46); gte57 and legs above N+2 have implied prob 0 with
    no executable hedge, so they are read for context only, never
    flagged. race_dist_by_rho is {rho: {0: P(0 reds), 1: P(1 red),
    2: P(2 reds)}} over the live races, so P(R<=45) = P(0)+P(1)
    and P(R=46) = P(2). Like triangulation_flags, a leg is flagged
    only if its executable edge clears the bar at ALL rhos in
    {0, 0.3, 0.5} -- a deviation inside the correlation band is
    uncertainty, not a dislocation (Argon v5 MINOR 4; the old code
    tested only rho=0.3). base_rho is the rho used for the single
    displayed implied value; it must be a key of race_dist_by_rho
    (the old code hardcoded 0.3 and raised KeyError whenever
    --rho != 0.3, Argon v6 B2). Flags are computed on EXECUTABLE
    prices, never mids (Argon v3 B6): cheap = buy the leg YES @ ask,
    edge = implied - ask - fee(ask); rich = buy the leg NO @
    (100 - bid), edge = bid - implied - fee(100 - bid). A one-sided
    leg is unflaggable (strict BBO returns None, None then).
    """
    out = {}
    implied_by_rho = {}
    for rho, race_dist in race_dist_by_rho.items():
        implied_by_rho[rho] = {
            "lte45": round((race_dist.get(0, 0.0)
                            + race_dist.get(1, 0.0)) * 100, 1),
            "46": round(race_dist.get(2, 0.0) * 100, 1)}
    for key, slug in PMUS_LADDER.items():
        try:
            bid, ask = pmus_bbo_strict(slug)
        except Exception as e:
            out[key] = {"ok": False, "error": str(e)}
            continue
        if bid is None:
            out[key] = {"ok": False, "error": "book not open"}
            continue
        row = {"ok": True, "bid_c": bid, "ask_c": ask}
        if key in implied_by_rho[base_rho]:
            edge_ask = {}
            edge_bid = {}
            for rho, implied in implied_by_rho.items():
                imp = implied[key]
                edge_ask[rho] = round(
                    imp - ask - _pmus_fee(ask / 100), 2)
                edge_bid[rho] = round(
                    bid - imp - _pmus_fee((100 - bid) / 100), 2)
            row["implied_c"] = implied_by_rho[base_rho][key]
            row["implied_by_rho_c"] = {r: v[key]
                                       for r, v in implied_by_rho.items()}
            row["edge_ask_by_rho_c"] = edge_ask
            row["edge_bid_by_rho_c"] = edge_bid
            cheap = all(e >= OTHER_MIN_NET_EDGE_C
                        for e in edge_ask.values())
            rich = all(e >= OTHER_MIN_NET_EDGE_C
                       for e in edge_bid.values())
            row["flag"] = cheap or rich
            row["direction"] = ("buy ladder leg" if cheap
                                else "buy ladder NO" if rich
                                else None)
        out[key] = row
    return out


def triangulation_flags(ladder_books, race_dist_by_rho, pairs=100):
    """Flag ladder legs whose EXECUTABLE price deviates from the
    race-implied probability by at least the net-edge bar after
    fees, in either direction -- at ALL rhos in {0, 0.3, 0.5}.

    Edges are computed on executable prices, never mids (Argon v3
    B6): cheap = buy the leg YES @ ask, edge_ask = implied - ask -
    fee(ask); rich = buy the leg NO @ (100 - bid), edge_bid = bid -
    implied - fee(100 - bid). Fees are the per-contract fee at the
    intended size (pairs), not the 1-lot ceil (Argon v5 B3). A
    one-sided book (no YES bid) has no rich direction. A leg is
    flagged only if its executable edge clears the bar at ALL three
    rhos. Only B45 (R<=44 -> P(0 reds)), E45 (P(1 red)) and E46
    (P(2 reds)) are flaggable: legs beyond N+2 have implied prob 0
    and no executable hedge. A deviation inside the correlation
    band is uncertainty, not a dislocation, and is reported as
    context, not a flag. A crossed book is skipped, never flagged
    (Argon v4 MINOR 1).
    """
    leg_to_k = {"RSENATESEATS-27-B45": 0,
                "RSENATESEATS-27-E45": 1,
                "RSENATESEATS-27-E46": 2}
    out = {}
    for ticker, k in leg_to_k.items():
        if ticker not in ladder_books:
            continue
        book = ladder_books[ticker]
        # A crossed book is stale data: never flag it (Argon v4
        # MINOR 1). Record it as crossed and move on.
        if book["crossed"]:
            out[ticker] = {"ask_c": book["yes_ask_c"],
                           "bid_c": book["yes_bid_c"],
                           "edge_ask_by_rho_c": {},
                           "edge_bid_by_rho_c": {},
                           "fee_c": None, "flag": False,
                           "direction": None,
                           "note": "crossed book, skipped"}
            continue
        ask = book["yes_ask_c"]
        bid = book["yes_bid_c"]
        fee_ask = _kalshi_fee(pairs, ask) / pairs
        fee_bid = (_kalshi_fee(pairs, round(100 - bid, 1)) / pairs
                   if bid is not None else None)
        edge_ask = {}
        edge_bid = {}
        for rho, dist in race_dist_by_rho.items():
            imp = round(dist.get(k, 0.0) * 100, 1)
            edge_ask[rho] = round(imp - ask - fee_ask, 2)
            edge_bid[rho] = (round(bid - imp - fee_bid, 2)
                             if bid is not None else None)
        cheap = all(e >= OTHER_MIN_NET_EDGE_C
                    for e in edge_ask.values())
        rich = (bid is not None
                and all(e is not None and e >= OTHER_MIN_NET_EDGE_C
                        for e in edge_bid.values()))
        flag = cheap or rich
        out[ticker] = {"ask_c": ask, "bid_c": bid,
                       "edge_ask_by_rho_c": edge_ask,
                       "edge_bid_by_rho_c": edge_bid,
                       # fee_c is the fee of the flagged direction
                       # (buy-NO pays fee_bid, not fee_ask --
                       # Argon v5 B3); both legs are recorded too.
                       "fee_c": round(fee_bid if rich and not cheap
                                      else fee_ask, 2),
                       "fee_ask_c": round(fee_ask, 2),
                       "fee_bid_c": (round(fee_bid, 2)
                                     if fee_bid is not None else None),
                       "flag": flag,
                       "direction": ("buy ladder leg" if cheap
                                     else "buy ladder NO" if rich
                                     else None)}
    return out


# Market statuses that mean the outcome is decided, with a yes/no
# result on the record. Kalshi's lifecycle runs active ->
# determined (result set) -> finalized (settled and paid): MI was
# "determined" at 00:34 PT Nov 4 and "finalized" by 08:04Z the same
# morning, so "finalized" must be accepted or a settled race reads
# as unknown forever after it pays out (caught live by the v7
# dry-run: MI went unknown when it finalized).
DECIDED_STATUSES = ("determined", "settled", "finalized")


def _market_decided(m):
    """Direction ("R"/"D") of a market record whose outcome is
    decided, or None. Pure function for the selftest."""
    if m.get("status") in DECIDED_STATUSES \
            and m.get("result") in ("yes", "no"):
        return "R" if m["result"] == "yes" else "D"
    return None


# Expected winners for the three folded-in races, on which N_BASE = 44
# rests: MI D (El-Sayed), MT R, NE R. A race is "decided" only in
# the EXPECTED direction (Argon v4 B1): MI decided iff R is dead
# (executable YES ask <= 2c, or settled result "no"); MT/NE decided
# iff R is certain (executable YES bid >= 98c and not crossed, or
# settled result "yes"). An extreme in the OPPOSITE direction is
# decided but direction_ok=False -- N_BASE is then wrong and the
# triangulation gate must close, not stay open.
EXPECTED_DIR = {"MI": "D", "MT": "R", "NE": "R"}
# Settled markets never change: cache them so a determined market
# (MI tonight) is not re-fetched on every poll and re-verify
# (Argon v4 ponytail 1).
_SETTLED_CACHE = {}


def check_other_races():
    """Re-verify MI/MT/NE are still market-decided in the EXPECTED
    direction (not live, not flipped).

    Returns {state: {"mid_c", "decided", "direction", "direction_ok",
    "bid_c", "ask_c", ...}}. The decision uses EXECUTABLE prices
    (yes_ask_c / yes_bid_c), never mid_c: on a one-sided book
    mid_c() returns ask/2 and can mark a live book decided (Argon
    v4 B1). A DETERMINED market (status determined/settled with a
    yes/no result) counts as decided from the market itself -- a
    settled market's empty book is a decision, not an unknown. If
    any race comes live (executable prices in 2-98c), flips
    (direction != expected), or is unreadable (decided None), the
    caller must treat the 2-variable triangulation as invalid.
    """
    out = {}
    for name in ("MI", "MT", "NE"):
        t = RACE_TICKERS[name]
        if t in _SETTLED_CACHE:
            out[name] = dict(_SETTLED_CACHE[t])
            continue
        expected = EXPECTED_DIR[name]
        try:
            b = get_orderbook(t)
            out[name] = _decide_race(name, expected, b)
        except Kalshi429:
            raise  # hard stop: never swallow a 429 into an error dict
        except Unquotable as e:
            # The book has no NO bids. Two distinct cases:
            # (a) the market is DETERMINED (settled): the outcome is
            # known from the market itself -- status "determined" +
            # result "yes"/"no". MI tonight: status determined,
            # result "no" (El-Sayed won), closed 2026-11-04 07:34Z.
            # A determined market is decided, not unknown: treating
            # it as unknown would block firing forever after a race
            # settles. (b) the market is still active but one-sided:
            # the surviving YES bid comes from the exception itself
            # (e.book) -- do NOT re-fetch /orderbook a second time
            # to read it (Argon v5 MINOR 1). A YES bid >= 98c with
            # no NO bids means the market will not take the other
            # side at any price (MT tonight). Note the /markets
            # fetch below still runs for case (b): it is the
            # authority that distinguishes settled from active, and
            # one extra call per poll is the price of not trusting
            # a stub bid after a settlement. The old raw-/orderbook
            # re-fetch and the ya<=2 branch are deleted: Unquotable
            # only fires when the NO side is empty, so ya is always
            # None on this path (that branch was dead code).
            decided_via = None
            try:
                mkt = fetch_json(f"{API}/markets/{t}")
                m = mkt.get("market", {})
                direction = _market_decided(m)
                if direction is not None:
                    decided_via = {"mid_c": 100.0 if direction == "R"
                                   else 0.0, "decided": True,
                                   "direction": direction,
                                   "direction_ok":
                                       direction == expected,
                                   "bid_c": None, "ask_c": None,
                                   "note": "market " + m.get("status", "")
                                           + ": result=" + m["result"]}
            except Kalshi429:
                raise
            except Exception:
                decided_via = None
            if decided_via is not None:
                _SETTLED_CACHE[t] = dict(decided_via)
                out[name] = decided_via
                continue
            yb = (getattr(e, "book", None) or {}).get("yes_bid_c")
            if yb is not None and yb >= 98:
                decided_via = {"mid_c": yb, "decided": True,
                               "direction": "R",
                               "direction_ok": expected == "R",
                               "bid_c": yb, "ask_c": None,
                               "note": "no NO bids; YES bid >= 98c"}
            if decided_via is not None:
                out[name] = decided_via
            else:
                out[name] = {"mid_c": None, "decided": None,
                             "direction": None, "direction_ok": False,
                             "error": str(e)}
        except Exception as e:
            out[name] = {"mid_c": None, "decided": None,
                         "direction": None, "direction_ok": False,
                         "error": str(e)}
    return out


def _decide_race(name, expected, b):
    """Decide one race from a live book, using executable prices
    only (Argon v4 B1)."""
    bid = b["yes_bid_c"]
    ask = b["yes_ask_c"]
    m = mid_c(b)
    if b["crossed"]:
        # A crossed book is stale data: the gate closes (unknown),
        # never decides on a crossed extreme. The ask<=2 branch
        # below would otherwise mark a crossed MI book (bid 99,
        # ask 1) as decided D (Argon v5 B2).
        return {"mid_c": m, "decided": None, "direction": None,
                "direction_ok": False, "bid_c": bid, "ask_c": ask,
                "note": "crossed book"}
    if expected == "D":
        if ask is not None and ask <= 2:
            return {"mid_c": m, "decided": True, "direction": "D",
                    "direction_ok": True, "bid_c": bid, "ask_c": ask}
        if bid is not None and bid >= 98:
            # R certain -- the race is decided the WRONG way.
            return {"mid_c": m, "decided": True, "direction": "R",
                    "direction_ok": False, "bid_c": bid, "ask_c": ask,
                    "note": "R decided; N_BASE=44 assumption flipped"}
    else:  # expected R
        if bid is not None and bid >= 98:
            return {"mid_c": m, "decided": True, "direction": "R",
                    "direction_ok": True, "bid_c": bid, "ask_c": ask}
        if ask is not None and ask <= 2:
            # D certain -- decided the WRONG way.
            return {"mid_c": m, "decided": True, "direction": "D",
                    "direction_ok": False, "bid_c": bid, "ask_c": ask,
                    "note": "D decided; N_BASE=44 assumption flipped"}
    return {"mid_c": m, "decided": False, "direction": None,
            "direction_ok": False, "bid_c": bid, "ask_c": ask}


def core_read(a):
    """The T-016 core read: MS + B45 + AK books, live fair, decision.

    Also re-verifies MI/MT/NE are still market-decided on EVERY
    core read (including light loop polls and the pre-fire re-verify):
    a third live race -- or an unreadable third-race book -- closes
    the triangulation gate (tri_ok=False), which blocks firing and
    suppresses the triangulation flags, because P(R<=44) is no
    longer P(both AK+MS blue) (Argon v3 B3). An unknown third-race
    state is treated as NOT decided, never as decided.

    Returns (row_dict, would_execute, extra). Raises Kalshi429 on a
    429 (hard stop) -- the caller handles it. An Unquotable on any
    of the three core books is a NO TRADE with a reason, not a crash.
    """
    ms = get_orderbook(MS_TICKER)
    b45 = get_orderbook(B45_TICKER)
    ak = get_orderbook(AK_TICKER)
    # Third-race gate (B3): MI/MT/NE must ALL be market-decided IN
    # THE EXPECTED DIRECTION. Runs on every core read so light polls
    # and the re-verify read carry the same gate as full-screen
    # polls. A race decided the WRONG way (direction_ok False) is a
    # flipped N_BASE, not a pass (Argon v4 B1).
    others = check_other_races()
    third_live = [n for n, v in others.items()
                  if v.get("decided") is False]
    third_unknown = [n for n, v in others.items()
                     if v.get("decided") is None]
    third_flipped = [n for n, v in others.items()
                     if v.get("decided") is True
                     and not v.get("direction_ok")]
    tri_ok = not third_live and not third_unknown and not third_flipped
    # Live fair: needs BOTH race books two-sided (a YES bid present),
    # tight (spread <= cap -- a stub bid under a wide ask makes the
    # mid a phantom, Argon v6 B1), no crossed core book, AND a valid
    # 2-variable triangulation. tri_ok is part of fair_ok from the
    # start (Argon v5 ponytail 2): the fair is only meaningful under
    # N=44, so there is no compute-then-wipe. A one-sided or dead
    # race book makes the fair uncomputable -- the B1 guard: a phantom
    # low MS ask can never fire the trigger. When fair_ok is False,
    # every derived value stays None: leaving a stale fair_sum_c /
    # net_edge_c / dist populated would let the PMUS ladder screen
    # flag trades on an invalid distribution (Argon v4 B3).
    fair_ok = (tri_ok
               and ms["yes_bid_c"] is not None
               and ak["yes_bid_c"] is not None
               and spread_ok(ms, a.max_spread)
               and spread_ok(ak, a.max_spread)
               and not ms["crossed"] and not ak["crossed"]
               and not b45["crossed"])
    if fair_ok:
        p_ms = mid_c(ms) / 100
        p_ak = mid_c(ak) / 100
        dist = race_implied([p_ak, p_ms], rho=a.rho)
        fair_b45 = dist.get(0, 0.0)
        fair_ms = p_ms
        fair_sum_c = round(100 * (fair_ms + fair_b45), 1)
        dist_lo = race_implied([p_ak, p_ms], rho=0.0)
        dist_hi = race_implied([p_ak, p_ms], rho=0.5)
        fair_range = (round(100 * (fair_ms + dist_lo.get(0, 0.0)), 1),
                      round(100 * (fair_ms + dist_hi.get(0, 0.0)), 1))
        # Sanity band: the fair is a sum of two probabilities, so
        # it is bounded by construction in [0, 100] (the Frechet
        # clamp in race_implied enforces it). The band only catches
        # a corrupted computation / misread, never a genuine market
        # move: if AK rallies while MS stays blue the fair can
        # legitimately fall to ~52c (Argon v4 MINOR 3 -- the old
        # 70c floor would have wrongly invalidated that). A band
        # failure clears the derived values, same as fair_ok False.
        if not (0.0 <= fair_sum_c <= 100.0):
            fair_ok = False
            fair_sum_c = None
            fair_range = None
            dist = dist_lo = dist_hi = None
            fair_ms = fair_b45 = None
    else:
        fair_sum_c = None
        fair_range = None
        dist = dist_lo = dist_hi = None
        fair_ms = fair_b45 = None
    sum_asks_c = round(ms["yes_ask_c"] + b45["yes_ask_c"], 1)
    fees_c = pair_fees_cents(a.pairs, ms["yes_ask_c"], b45["yes_ask_c"])
    net_edge_c = (round(fair_sum_c - sum_asks_c - fees_c, 2)
                  if fair_sum_c is not None else None)
    depth_ok = (ms["ask_depth"] >= a.pairs
                and b45["ask_depth"] >= a.pairs)
    two_sided = (ms["yes_bid_c"] is not None
                 and b45["yes_bid_c"] is not None
                 and spread_ok(ms, a.max_spread)
                 and spread_ok(b45, a.max_spread)
                 and not ms["crossed"] and not b45["crossed"])
    guards_ok, guard_detail = pre_order_guards(a.portfolio_dollars)
    # decide() is the single entry decision (Argon v6 ponytail 3):
    # it short-circuits on net_edge_c None, so no pre-check is
    # needed here. fair_ok already includes tri_ok.
    would = decide(sum_asks_c, net_edge_c, depth_ok, two_sided,
                   fair_ok, guards_ok, tri_ok, a.trigger_sum,
                   a.min_net_edge)
    row = {"thesis": "T-016", "pairs": a.pairs,
           "trigger_sum_c": a.trigger_sum, "rho": a.rho,
           "n_base": N_BASE, "dry_run": True,
           "ms": ms, "b45": b45, "ak": ak,
           "other_races": others, "tri_ok": tri_ok,
           "third_live": third_live, "third_unknown": third_unknown,
           "third_flipped": third_flipped,
           "sum_asks_c": sum_asks_c, "fees_c": fees_c,
           "net_edge_c": net_edge_c,
           "fair_ms_red_c": (round(fair_ms * 100, 1)
                             if fair_ms is not None else None),
           "fair_r_le_44_c": (round(fair_b45 * 100, 1)
                              if fair_b45 is not None else None),
           "fair_sum_c": fair_sum_c, "fair_range_c": fair_range,
           "fair_ok": fair_ok, "depth_ok": depth_ok,
           "ms_spread_c": spread_c(ms), "ak_spread_c": spread_c(ak),
           "b45_spread_c": spread_c(b45),
           "max_spread_c": a.max_spread,
           "two_sided": two_sided, "guards": guard_detail,
           "guards_ok": guards_ok, "would_execute": would}
    extra = {"dist": dist, "dist_lo": dist_lo, "dist_hi": dist_hi}
    return row, would, extra

def check_core(a, verbose=True):
    """The T-016 core check: MS + B45 + AK books, live fair, decision.

    Returns (row, would_execute, near_miss, extra). Raises Kalshi429
    on a 429 (the caller hard-stops). An Unquotable core book is a
    NO TRADE with a reason, not a crash. Screens NEVER run here:
    the trigger decision must return to the caller before any slow
    screen runs (Argon v3 B4) -- run_screens() does the screens
    after the fire decision.
    """
    try:
        row, would, extra = core_read(a)
    except Kalshi429:
        raise
    except Unquotable as e:
        row = {"thesis": "T-016", "pairs": a.pairs,
               "trigger_sum_c": a.trigger_sum, "rho": a.rho,
               "dry_run": True, "error": f"unquotable: {e}",
               "would_execute": False}
        if verbose:
            print(f"NO TRADE: {e}")
        return row, False, False, None
    except RuntimeError as e:
        row = {"thesis": "T-016", "pairs": a.pairs,
               "trigger_sum_c": a.trigger_sum, "rho": a.rho,
               "dry_run": True, "error": str(e), "would_execute": False}
        if verbose:
            print(f"ERROR: {e}")
        return row, False, False, None

    ms, b45, ak = row["ms"], row["b45"], row["ak"]
    if verbose:
        print(f"T-016 pair: MS {MS_TICKER} YES ask {ms['yes_ask_c']}c "
              f"(bid {ms['yes_bid_c']}c, ask-depth {ms['ask_depth']:g}) + "
              f"B45 {B45_TICKER} YES ask {b45['yes_ask_c']}c "
              f"(bid {b45['yes_bid_c']}c, ask-depth {b45['ask_depth']:g})")
        print(f"  AK {AK_TICKER} mid {mid_c(ak)}c "
              f"(bid {ak['yes_bid_c']}c, ask {ak['yes_ask_c']}c); "
              f"sum of asks {row['sum_asks_c']}c vs trigger "
              f"<={a.trigger_sum}c; live fair sum "
              f"{row['fair_sum_c'] if row['fair_sum_c'] is not None else 'n/a'}c "
              f"(range {row['fair_range_c'] if row['fair_range_c'] is not None else 'n/a'}c at rho 0-0.5); "
              f"fees {row['fees_c']}c/pair; net edge "
              f"{row['net_edge_c'] if row['net_edge_c'] is not None else 'n/a'}c/pair (bar >={a.min_net_edge}c); "
              f"depth_ok={row['depth_ok']} two_sided={row['two_sided']} "
              f"fair_ok={row['fair_ok']} guards_ok={row['guards_ok']} "
              f"tri_ok={row['tri_ok']}")
        if not row["tri_ok"]:
            print(f"  TRIANGULATION GATE CLOSED: live={row['third_live']} "
                  f"unknown={row['third_unknown']} "
                  f"flipped={row['third_flipped']} -- fair invalid, "
                  f"no fire, flags suppressed")
        if would:
            print(f"  WOULD EXECUTE (dry-run only, no order placed): buy "
                  f"{a.pairs}x {MS_TICKER} YES @ {ms['yes_ask_c']}c + "
                  f"{a.pairs}x {B45_TICKER} YES @ {b45['yes_ask_c']}c")
        else:
            why = []
            if row["sum_asks_c"] > a.trigger_sum:
                why.append(f"sum {row['sum_asks_c']}c > trigger "
                           f"{a.trigger_sum}c")
            if row["net_edge_c"] is not None and \
                    row["net_edge_c"] < a.min_net_edge:
                why.append(f"net edge {row['net_edge_c']}c < bar "
                           f"{a.min_net_edge}c")
            if not row["depth_ok"]:
                why.append("ask-side depth < pairs on a leg")
            if not row["two_sided"]:
                why.append("a leg is one-sided or crossed")
            if not row["fair_ok"]:
                if not row["tri_ok"]:
                    why.append("fair invalid: triangulation gate closed "
                               "(third race live, flipped, or unreadable)")
                else:
                    why.append("fair uncomputable (a race book is "
                               "one-sided/crossed, or fair outside "
                               "[0, 100]c)")
            if not row["guards_ok"]:
                why.append(f"pre-order guards failed: {row['guards']}")
            if (row.get("ms_spread_c") is None
                    or row.get("ak_spread_c") is None
                    or row.get("b45_spread_c") is None
                    or row["ms_spread_c"] > row["max_spread_c"]
                    or row["ak_spread_c"] > row["max_spread_c"]
                    or row["b45_spread_c"] > row["max_spread_c"]):
                why.append("core book spread too wide/one-sided "
                           f"(MS {row.get('ms_spread_c')}c, AK "
                           f"{row.get('ak_spread_c')}c, B45 "
                           f"{row.get('b45_spread_c')}c vs cap "
                           f"{row['max_spread_c']}c)")
            print(f"  NO TRADE: {'; '.join(why)}")

    # A near-miss is only meaningful when the fair is valid: with
    # fair_ok/tri_ok False the net edge is None (cleared in
    # core_read), and a raw sum near the trigger says nothing about
    # the edge (Argon v4 B3).
    near_miss = (row["fair_ok"] and row["tri_ok"]
                 and row["net_edge_c"] is not None
                 and (row["net_edge_c"] >= 0
                      or row["sum_asks_c"] <= a.trigger_sum + 5))
    return row, would, near_miss, extra


def run_screens(a, row, extra, poll_n=0, full_screens=True,
                verbose=True):
    """All other-pair screens, AFTER the trigger decision.

    Mutates row in place (adds ladder_sum / triangulation /
    control_vs_seats / pmus_*). A 429 inside a screen is caught and
    logged here -- it must NEVER discard the core result or delay
    the fire decision (Argon v3 B4): the core read already returned
    before this runs. Triangulation flags are suppressed unless
    row['tri_ok'] (B3). Light polls (loop mode) run only the B45
    triangulation; full screens run every 10th poll.
    """
    if extra is None:
        return
    b45 = row["b45"]
    books = {B45_TICKER: b45}
    dists = None
    if extra["dist"] is not None:
        dists = {0.0: extra["dist_lo"], a.rho: extra["dist"],
                 0.5: extra["dist_hi"]}
    if not full_screens:
        # Light poll: B45 triangulation only (E45/E46 need the
        # ladder screen, which runs on full-screen polls).
        if dists is not None and row.get("tri_ok"):
            row["triangulation"] = triangulation_flags(
                books, dists, pairs=a.pairs)
        elif dists is not None:
            row["triangulation"] = {"suppressed":
                                    "triangulation gate closed"}
        return
    try:
        lad, books = screen_ladder_sum(a.pairs, seed_books=books)
        row["ladder_sum"] = lad
        if verbose:
            if lad.get("quotable"):
                print(f"Ladder sum: asks sum {lad['sum_asks_c']}c, fees "
                      f"{lad['fees_c']}c, net edge {lad['net_edge_c']}c "
                      f"(log bar >={OTHER_MIN_NET_EDGE_C}c)")
                if lad["net_edge_c"] >= OTHER_MIN_NET_EDGE_C:
                    print("  CANDIDATE: ladder buy-all net edge "
                          f"{lad['net_edge_c']}c -- paper-logged, needs "
                          f"a thesis before any trade")
            else:
                print(f"Ladder sum unquotable (legs kept for other "
                      f"screens): {lad.get('errors')}")
    except Kalshi429 as e:
        # A 429 inside a screen stops ALL further screens (the
        # control screen and the T-003 subprocess also hit Kalshi).
        # The core result is already safe; this is not a retry.
        # (Argon v4 B2.)
        row["ladder_sum_error"] = f"kalshi_429: {e}"
        if verbose:
            print(f"Ladder sum screen skipped (429, core result kept; "
                  f"no further screens this poll): {e}")
        return
    except (Unquotable, RuntimeError) as e:
        row["ladder_sum_error"] = str(e)
        if verbose:
            print(f"Ladder sum screen skipped: {e}")

    if dists is not None:
        if row.get("tri_ok"):
            tri = triangulation_flags(books, dists, pairs=a.pairs)
            row["triangulation"] = tri
            if verbose:
                for t, r in tri.items():
                    print(f"Triangulation {t}: ask {r['ask_c']}c "
                          f"bid {r['bid_c']}c, "
                          f"edge_ask by rho {r['edge_ask_by_rho_c']}c, "
                          f"edge_bid by rho {r['edge_bid_by_rho_c']}c, "
                          f"flag={r['flag']}"
                          + (f" -> {r['direction']}" if r["flag"] else ""))
        else:
            row["triangulation"] = {"suppressed":
                                    "triangulation gate closed"}

    try:
        ctl = screen_control_vs_seats(books)
        row["control_vs_seats"] = ctl
        if verbose:
            if ctl.get("quotable"):
                print(f"Control vs seats: CONTROLS mid "
                      f"{ctl['control_mid_c']}c vs ladder-implied "
                      f"Dem {ctl['ladder_implied_dem_c']}c "
                      f"(gap {ctl['gap_c']}c)")
            else:
                print(f"Control vs seats: unquotable "
                      f"({ctl.get('reason')})")
    except Kalshi429 as e:
        # Same hard-stop rule as the ladder screen: no further
        # Kalshi calls this poll (Argon v4 B2).
        row["control_error"] = f"kalshi_429: {e}"
        if verbose:
            print(f"Control screen skipped (429, core result kept; "
                  f"no further screens this poll): {e}")
        return
    except (Unquotable, RuntimeError) as e:
        row["control_error"] = str(e)
        if verbose:
            print(f"Control vs seats screen skipped: {e}")

    if not a.skip_pmus:
        pm = screen_pmus(timeout=90 if poll_n else 240)
        row["pmus_screen"] = pm
        if verbose:
            if pm.get("ok"):
                flags = [l for l in pm["lines"]
                         if l.startswith(("[FLAG]", "[NOTE]"))]
                print(f"T-003 PMUS screen: {len(pm['lines'])} pairs, "
                      f"{len(flags)} FLAG/NOTE")
                for l in flags:
                    print(f"  {l}")
            else:
                print(f"T-003 PMUS screen failed (logged, "
                      f"non-fatal): {pm.get('error')}")
        try:
            praces = screen_pmus_races(row["ms"], row["ak"],
                                        pairs=a.pairs)
            row["pmus_races"] = praces
            if verbose:
                for n, v in praces.items():
                    if v.get("ok"):
                        print(f"PMUS {n} race pair: Kalshi mid "
                              f"{v['kalshi_mid_c']}c, PMUS rep "
                              f"{v['pmus_rep_bid_ask']}, dem "
                              f"{v['pmus_dem_bid_ask']}, edges "
                              f"K+R/P+D {v['dir_K_R_plus_P_D_edge_c']}c, "
                              f"P+R/K+D "
                              f"{v['dir_P_R_plus_K_D_edge_c']}c, "
                              f"flag={v['flag']}")
                    else:
                        print(f"PMUS {n} race pair skipped: "
                              f"{v.get('error')}")
        except Exception as e:
            row["pmus_races_error"] = str(e)
        # PMUS ladder screen needs a VALID distribution: gate it on
        # tri_ok AND fair_ok, not just dist being non-None (Argon
        # v4 B3). (core_read already clears dist when the fair is
        # invalid; this is belt and braces.)
        if (extra["dist"] is not None and row.get("tri_ok")
                and row.get("fair_ok")):
            try:
                plad = screen_pmus_ladder(dists, base_rho=a.rho)
                row["pmus_ladder"] = plad
                if verbose:
                    for k, v in plad.items():
                        if v.get("ok") and "edge_ask_by_rho_c" in v:
                            print(f"PMUS ladder {k}: ask {v['ask_c']}c "
                                  f"bid {v['bid_c']}c vs implied "
                                  f"{v['implied_c']}c (rho {a.rho}), "
                                  f"edge_ask by rho "
                                  f"{v['edge_ask_by_rho_c']}c, "
                                  f"edge_bid by rho "
                                  f"{v['edge_bid_by_rho_c']}c, "
                                  f"flag={v['flag']}"
                                  + (f" -> {v['direction']}"
                                     if v["flag"] else ""))
            except Exception as e:
                row["pmus_ladder_error"] = str(e)


def cmd_loop(a):
    """Persistent loop mode: poll every --interval seconds, fire only
    on a re-verified trigger, never re-buy the same dip, max 100
    pairs total across the night. Dry-run only: a 'fill' here is a
    SIMULATED fill recorded in the state file, never an order."""
    state = load_state()
    state["started_ts"] = state.get("started_ts") or \
        datetime.now(timezone.utc).isoformat()
    consecutive_429 = 0
    last_heartbeat = time.time()
    poll_n = 0
    print(f"LOOP START (dry-run): interval {a.interval}s, trigger "
          f"sum <={a.trigger_sum}c, {a.pairs} pairs per fire, "
          f"max {a.max_pairs_night} pairs total across the night, "
          f"already committed {state['pairs_committed']} (simulated), "
          f"heartbeat every {a.heartbeat_min} min. Ctrl-C to stop.")
    try:
        while a.max_polls is None or poll_n < a.max_polls:
            poll_n += 1
            state["polls"] += 1
            t0 = time.time()
            full = (poll_n % FULL_SCREEN_EVERY == 1)
            kill_present = KILL_SWITCH.exists()
            try:
                # Core FIRST: the trigger decision returns before
                # any slow screen runs (B4). Screens run after the
                # fire logic below, never before it.
                row, would, near, extra = check_core(a, verbose=full)
            except Kalshi429 as e:
                consecutive_429 += 1
                backoff = min(300, 60 * 2 ** (consecutive_429 - 1))
                log_row({"kind": "loop_429", "thesis": "T-016",
                         "poll": poll_n, "error": str(e),
                         "backoff_s": backoff, "dry_run": True})
                print(f"[{poll_n}] 429 hard stop -- pausing {backoff}s "
                      f"(no verdict, no stale trade)")
                time.sleep(backoff)
                continue
            consecutive_429 = 0
            # Re-arm: the sum must rise back above trigger+5c after a
            # fire before the next fire can occur (never re-buy the
            # same dip twice, even if the state file is lost).
            if row.get("sum_asks_c") is not None and \
                    row["sum_asks_c"] > a.trigger_sum + 5:
                state["rearmed"] = True
            remaining = a.max_pairs_night - state["pairs_committed"]
            fired = False
            fire_suppressed = False
            if would and kill_present:
                print(f"[{poll_n}] trigger hit but KILL SWITCH present "
                      f"-- firing disabled")
                would = False
                fire_suppressed = True
            if would and not state["rearmed"]:
                print(f"[{poll_n}] trigger hit but not re-armed "
                      f"(same dip) -- no fire")
                would = False
                fire_suppressed = True
            if would and remaining <= 0:
                print(f"[{poll_n}] trigger hit but cap reached "
                      f"({state['pairs_committed']}/"
                      f"{a.max_pairs_night} pairs) -- no fire")
                would = False
                fire_suppressed = True
            if would:
                # (a) Re-verify on a FRESH read immediately before
                # ordering -- never trade on a stale poll.
                try:
                    row2, would2, _, _ = check_core(a, verbose=False)
                except Kalshi429 as e:
                    # A 429 on the re-verify is a HARD STOP, not a
                    # failed re-verify: back off and skip the rest
                    # of this poll (no screens, no more Kalshi
                    # calls) instead of falling through to
                    # run_screens() (Argon v4 B2).
                    consecutive_429 += 1
                    backoff = min(300, 60 * 2 ** (consecutive_429 - 1))
                    log_row({"kind": "loop_429", "thesis": "T-016",
                             "poll": poll_n, "error": str(e),
                             "backoff_s": backoff, "dry_run": True})
                    print(f"[{poll_n}] re-verify hit 429 -- backing "
                          f"off {backoff}s (no fire, no screens)")
                    save_state(state)
                    time.sleep(backoff)
                    continue
                except (Unquotable, RuntimeError) as e:
                    print(f"[{poll_n}] re-verify failed ({e}) -- no fire")
                    would2 = False
                    row2 = None
                if would2:
                    commit = min(remaining, a.pairs)
                    state["pairs_committed"] += commit
                    state["last_fire_ts"] = datetime.now(
                        timezone.utc).isoformat()
                    state["last_fire_sum_c"] = row2["sum_asks_c"]
                    state["rearmed"] = False
                    save_state(state)
                    fired = True
                    log_row({"kind": "fill", "thesis": "T-016",
                             "poll": poll_n, "pairs": commit,
                             "sum_asks_c": row2["sum_asks_c"],
                             "net_edge_c": row2["net_edge_c"],
                             "dry_run": True,
                             "note": "SIMULATED fill -- no order placed"})
                    # The re-verified row is the evidence for the
                    # fire -- log it in full, not just the minimal
                    # fill event (Argon v4 MINOR 2).
                    log_row(row2)
                    print(f"[{poll_n}] WOULD EXECUTE (simulated fill): "
                          f"{commit} pairs @ sum {row2['sum_asks_c']}c, "
                          f"net {row2['net_edge_c']}c/pair; "
                          f"committed {state['pairs_committed']}/"
                          f"{a.max_pairs_night} total")
                else:
                    log_row({"kind": "reverify_fail", "thesis": "T-016",
                             "poll": poll_n,
                             "first_sum_c": row.get("sum_asks_c"),
                             "dry_run": True})
                    print(f"[{poll_n}] fire NOT confirmed on fresh "
                          f"re-read -- no fire")
            # Screens run AFTER the fire decision, never before it
            # (B4): a slow screen or a screen 429 must not delay or
            # discard a trigger. run_screens() catches its own 429s.
            run_screens(a, row, extra, poll_n=poll_n,
                        full_screens=full, verbose=full)
            # Log the full row on errors, on near-misses, and on a
            # fire (the row carries the screens; the re-verify row
            # was logged above). A trigger that stays hot while
            # firing is suppressed (not re-armed / cap reached /
            # kill switch) would otherwise log a full row on every
            # poll until the sum rises -- suppress those (the
            # heartbeat still records last_sum/last_net).
            # (Argon v4 MINOR 2.)
            if row.get("error") or fired or (near and not fire_suppressed):
                log_row(row)
            # Heartbeat every --heartbeat-min (a row, not per poll).
            if time.time() - last_heartbeat >= a.heartbeat_min * 60:
                last_heartbeat = time.time()
                state["last_heartbeat_ts"] = datetime.now(
                    timezone.utc).isoformat()
                save_state(state)
                log_row({"kind": "heartbeat", "thesis": "T-016",
                         "poll": poll_n,
                         "pairs_committed": state["pairs_committed"],
                         "last_sum_c": row.get("sum_asks_c"),
                         "last_net_c": row.get("net_edge_c"),
                         "dry_run": True})
                print(f"[{poll_n}] heartbeat: {state['pairs_committed']}/"
                      f"{a.max_pairs_night} pairs committed, last sum "
                      f"{row.get('sum_asks_c')}c, net "
                      f"{row.get('net_edge_c')}c")
            else:
                print(f"[{poll_n}] sum {row.get('sum_asks_c')}c "
                      f"fair {row.get('fair_sum_c')}c "
                      f"net {row.get('net_edge_c')}c "
                      f"would={would} fired={fired} "
                      f"committed={state['pairs_committed']}/{a.max_pairs_night}"
                      + (" KILL" if kill_present else ""))
            save_state(state)
            elapsed = time.time() - t0
            time.sleep(max(0.0, a.interval - elapsed))
    except KeyboardInterrupt:
        print("LOOP STOPPED by user.")
    finally:
        save_state(state)
    print(f"LOOP END: {poll_n} polls, "
          f"{state['pairs_committed']}/{a.max_pairs_night} pairs committed "
          f"(simulated, dry-run).")
    return 0


def cmd_selftest():
    fails = []

    def check(name, cond):
        print(("PASS " if cond else "FAIL ") + name)
        if not cond:
            fails.append(name)

    # orderbook parse via the real function: bids ascending, best = last;
    # ask = 1 - best NO bid
    parsed = parse_orderbook(
        {"orderbook_fp": {
            "yes_dollars": [["0.10", "500"], ["0.74", "1393.59"]],
            "no_dollars": [["0.05", "100"], ["0.24", "800"]]}},
        "T-TEST")
    check("best YES bid is last yes_dollars",
          parsed["yes_bid_c"] == 74.0)
    check("YES ask = 1 - best NO bid",
          parsed["yes_ask_c"] == 76.0)
    check("ask depth is best NO bid size",
          parsed["ask_depth"] == 800.0)
    check("book not crossed", parsed["crossed"] is False)
    # crossed book is flagged, not silently accepted
    not_crossed = parse_orderbook(
        {"orderbook_fp": {"yes_dollars": [["0.80", "10"]],
                          "no_dollars": [["0.15", "10"]]}},
        "T-TEST")
    check("book with bid 80 < ask 85 is not crossed",
          not_crossed["crossed"] is False)
    crossed2 = parse_orderbook(
        {"orderbook_fp": {"yes_dollars": [["0.90", "10"]],
                          "no_dollars": [["0.15", "10"]]}},
        "T-TEST")
    check("crossed book (bid 90 >= ask 85) flagged",
          crossed2["crossed"] is True)
    # null orderbook_fp (settled/halted market) parses to Unquotable,
    # never an AttributeError
    try:
        parse_orderbook({"orderbook_fp": None}, "T-TEST")
        check("null orderbook_fp raises Unquotable", False)
    except Unquotable:
        check("null orderbook_fp raises Unquotable", True)
    # one-sided book: no YES bids, but a NO bid still implies an ask
    one_sided = parse_orderbook(
        {"orderbook_fp": {"yes_dollars": [],
                          "no_dollars": [["0.30", "61"], ["0.80", "40"]]}},
        "T-TEST")
    check("one-sided book still yields YES ask from NO bid",
          one_sided["yes_ask_c"] == 20.0
          and one_sided["yes_bid_c"] is None
          and one_sided["ask_depth"] == 40.0)
    try:
        parse_orderbook({"orderbook_fp": {"yes_dollars": [["0.50", "10"]],
                                          "no_dollars": []}}, "T-TEST")
        check("empty NO side raises Unquotable", False)
    except Unquotable:
        check("empty NO side raises Unquotable", True)
    # mid with no YES bids: effective bid is 0, so mid is ask/2 -- a
    # vanished bid side must drag the mid down, never leave it at ask
    check("mid_c is ask/2 on one-sided book",
          mid_c(one_sided) == 10.0)
    # sub-cent tick: a 0.5c ask stays 0.5c, never rounds to 0c
    sub = parse_orderbook(
        {"orderbook_fp": {"yes_dollars": [["0.004", "10"]],
                          "no_dollars": [["0.995", "10"]]}},
        "T-TEST")
    check("sub-cent ask keeps 0.5c precision",
          sub["yes_ask_c"] == 0.5 and sub["yes_bid_c"] == 0.4)
    # race_implied: independence base case (A=0.145, M=0.275)
    d0 = race_implied([0.145, 0.275], rho=0.0)
    check("race_implied indep P(0 reds) ~0.620",
          abs(d0.get(0, 0) - 0.6199) < 0.001)
    check("race_implied indep P(1 red) ~0.340",
          abs(d0.get(1, 0) - 0.3402) < 0.001)
    check("race_implied indep P(2 reds) ~0.040",
          abs(d0.get(2, 0) - 0.0399) < 0.001)
    check("race_implied sums to 1", abs(sum(d0.values()) - 1) < 0.002)
    # correlation adjustment moves mass to the tails (rho=0.3)
    d3 = race_implied([0.145, 0.275], rho=0.3)
    check("race_implied rho=0.3 P(0 reds) ~0.667",
          abs(d3.get(0, 0) - 0.6671) < 0.001)
    check("race_implied rho=0.3 P(1 red) ~0.246",
          abs(d3.get(1, 0) - 0.2459) < 0.001)
    check("race_implied rho=0.3 P(2 reds) ~0.087",
          abs(d3.get(2, 0) - 0.0871) < 0.001)
    try:
        race_implied([0.1, 0.2, 0.3], rho=0.3)
        check("3-race correlation raises ValueError", False)
    except ValueError:
        check("3-race correlation raises ValueError", True)
    # Kalshi429 must NOT be a RuntimeError (screens catch
    # (Unquotable, RuntimeError) for skips; a 429 must propagate)
    check("Kalshi429 is an Exception, not a RuntimeError",
          issubclass(Kalshi429, Exception)
          and not issubclass(Kalshi429, RuntimeError))
    # control screen on incomplete books: quotable False, no KeyError,
    # and no network call (the completeness check precedes the fetch)
    ctl = screen_control_vs_seats({})
    check("control screen guards missing ladder legs",
          ctl.get("quotable") is False
          and "incomplete" in str(ctl.get("reason", "")))
    # gate logic via the real decide(): a collapsed B45 (sum 20c, net
    # +68c, but one-sided) must NOT fire -- that print is the fair
    # breaking, not an edge appearing
    check("collapsed book (one-sided) does not fire",
          not decide(20.0, 68.0, True, False, True, True, True,
                     DEFAULT_TRIGGER_SUM_C, DEFAULT_MIN_NET_EDGE_C))
    check("uncomputable fair alone blocks an otherwise clean print",
          not decide(80.0, 8.0, True, True, False, True, True,
                     DEFAULT_TRIGGER_SUM_C, DEFAULT_MIN_NET_EDGE_C))
    check("failed guards alone block an otherwise clean print",
          not decide(80.0, 8.0, True, True, True, False, True,
                     DEFAULT_TRIGGER_SUM_C, DEFAULT_MIN_NET_EDGE_C))
    check("closed triangulation gate alone blocks a clean print",
          not decide(80.0, 8.0, True, True, True, True, False,
                     DEFAULT_TRIGGER_SUM_C, DEFAULT_MIN_NET_EDGE_C))
    check("net-edge gate blocks fee-eaten prints (decide, not raw math)",
          not decide(84.0, 1.0, True, True, True, True, True,
                     DEFAULT_TRIGGER_SUM_C, DEFAULT_MIN_NET_EDGE_C))
    check("clean print fires (sum, edge, depth, two-sided, fair, "
          "guards, tri)",
          decide(84.0, 3.0, True, True, True, True, True,
                 DEFAULT_TRIGGER_SUM_C, DEFAULT_MIN_NET_EDGE_C))
    # Frechet clamp (Argon v3 B2): divergent marginals must never
    # produce a negative joint probability or a fair > 100c
    ddiv = race_implied([0.05, 0.40], rho=0.5)
    check("clamped race_implied has no negative entries",
          all(v >= 0 for v in ddiv.values()))
    check("clamped race_implied sums to 1",
          abs(sum(ddiv.values()) - 1) < 0.01)
    check("clamped race_implied P(0 reds) <= 1 - p_ms",
          ddiv.get(0, 0) <= 1 - 0.40 + 0.01)
    # triangulation flags use EXECUTABLE prices (Argon v3 B6): a
    # one-sided book (ask 80, no bid) with implied 66.7 must NOT
    # flag "buy ladder leg" -- the mid is 40c but the ask is 80c
    dists = {0.0: {0: 0.667, 1: 0.283, 2: 0.05},
             0.3: {0: 0.667, 1: 0.283, 2: 0.05},
             0.5: {0: 0.667, 1: 0.283, 2: 0.05}}
    one_sided_book = {"ticker": "RSENATESEATS-27-B45",
                      "yes_bid_c": None, "yes_ask_c": 80.0,
                      "ask_depth": 100.0, "crossed": False}
    tri1 = triangulation_flags(
        {"RSENATESEATS-27-B45": one_sided_book}, dists)
    check("one-sided book never flags on a mid (ask 80 > imp 66.7)",
          tri1["RSENATESEATS-27-B45"]["flag"] is False)
    cheap_book = {"ticker": "RSENATESEATS-27-B45",
                  "yes_bid_c": 59.0, "yes_ask_c": 60.0,
                  "ask_depth": 100.0, "crossed": False}
    tri2 = triangulation_flags(
        {"RSENATESEATS-27-B45": cheap_book}, dists)
    check("cheap leg at the ask flags (imp 66.7 - ask 60 - fee >= 3)",
          tri2["RSENATESEATS-27-B45"]["flag"] is True
          and tri2["RSENATESEATS-27-B45"]["direction"] == "buy ladder leg")
    rich_book = {"ticker": "RSENATESEATS-27-B45",
                 "yes_bid_c": 80.0, "yes_ask_c": 81.0,
                 "ask_depth": 100.0, "crossed": False}
    tri3 = triangulation_flags(
        {"RSENATESEATS-27-B45": rich_book}, dists)
    check("rich leg at the bid flags (bid 80 - imp 66.7 - fee >= 3)",
          tri3["RSENATESEATS-27-B45"]["flag"] is True
          and tri3["RSENATESEATS-27-B45"]["direction"] == "buy ladder NO")
    # fee math matches live_trade (ceil per order, /count per contract)
    check("fee 100x @15c is 0.90c/contract",
          abs(_kalshi_fee(100, 15) / 100 - 0.90) < 0.01)
    check("fee 100x @76c is 1.28c/contract",
          abs(_kalshi_fee(100, 76) / 100 - 1.28) < 0.01)
    check("pair fees @15c+76c ~2.18c",
          abs(pair_fees_cents(100, 15, 76) - 2.18) < 0.01)
    # pre-order guards: a present kill switch blocks firing
    import tempfile
    global KILL_SWITCH
    old_kill = KILL_SWITCH
    with tempfile.TemporaryDirectory() as td:
        fake = Path(td) / "kill_switch"
        fake.write_text("test")
        KILL_SWITCH = fake
        ok, det = pre_order_guards()
        check("kill switch present blocks guards",
              ok is False and det["kill_switch_present"] is True)
        KILL_SWITCH = old_kill
    # ... and with no kill switch the canonical live_trade helpers
    # (day realized P&L vs the kill threshold) pass tonight: no
    # realized loss today, threshold max($10, 10% of $260.01) = $26
    ok2, det2 = pre_order_guards()
    check("guards pass with no kill switch and no day loss",
          ok2 is True and det2["day_realized_cents"] == 0.0
          and abs(det2["kill_threshold_cents"] - 2600.1) < 0.01)
    # Argon v4 B1: _decide_race is direction-aware and uses
    # executable prices, never mid_c
    mi_d = {"yes_bid_c": 0.1, "yes_ask_c": 0.2, "ask_depth": 10.0,
            "crossed": False}
    d = _decide_race("MI", "D", mi_d)
    check("MI ask 0.2c decides D (direction ok)",
          d["decided"] is True and d["direction"] == "D"
          and d["direction_ok"] is True)
    mi_r = {"yes_bid_c": 99.0, "yes_ask_c": 99.5, "ask_depth": 10.0,
            "crossed": False}
    d = _decide_race("MI", "D", mi_r)
    check("MI bid 99c decides R -- wrong direction, not a pass",
          d["decided"] is True and d["direction"] == "R"
          and d["direction_ok"] is False)
    mt_r = {"yes_bid_c": 99.9, "yes_ask_c": 100.0, "ask_depth": 10.0,
            "crossed": False}
    d = _decide_race("MT", "R", mt_r)
    check("MT bid 99.9c decides R (direction ok)",
          d["decided"] is True and d["direction"] == "R"
          and d["direction_ok"] is True)
    mt_d = {"yes_bid_c": 0.5, "yes_ask_c": 1.0, "ask_depth": 10.0,
            "crossed": False}
    d = _decide_race("MT", "R", mt_d)
    check("MT ask 1.0c decides D -- wrong direction, not a pass",
          d["decided"] is True and d["direction"] == "D"
          and d["direction_ok"] is False)
    # one-sided book: mid_c would be ask/2 = 1.9c and falsely decide
    mi_one = {"yes_bid_c": None, "yes_ask_c": 3.8, "ask_depth": 10.0,
              "crossed": False}
    d = _decide_race("MI", "D", mi_one)
    check("MI ask 3.8c one-sided is NOT decided (mid would say 1.9c)",
          d["decided"] is False)
    # Argon v4 MINOR 5: a corrupt state file starts CAPPED, never
    # reset to 0 pairs committed
    global STATE_FILE
    old_state = STATE_FILE
    with tempfile.TemporaryDirectory() as td:
        STATE_FILE = Path(td) / "pair_watch_state.json"
        STATE_FILE.write_text("{not json")
        st = load_state()
        check("corrupt state file starts capped, never fires",
              st["pairs_committed"] > 10 ** 8
              and st["rearmed"] is False
              and st.get("state_corrupt") is True)
        STATE_FILE = old_state
    # Argon v5 B2: a crossed book never decides a third race
    crossed_race = {"yes_bid_c": 99.0, "yes_ask_c": 1.0,
                    "ask_depth": 10.0, "crossed": True}
    d = _decide_race("MI", "D", crossed_race)
    check("crossed MI book (bid 99, ask 1) is unknown, not decided D",
          d["decided"] is None and d["direction_ok"] is False)
    # Argon v5 MINOR 1: Unquotable carries the surviving YES bid,
    # so a one-sided MT book needs no second /orderbook fetch
    try:
        parse_orderbook({"orderbook_fp": {
            "yes_dollars": [["0.999", "50"]], "no_dollars": []}},
            "SENATEMT-26-R")
        check("no-NO-bid book raises Unquotable with the YES bid",
              False)
    except Unquotable as e:
        check("no-NO-bid book raises Unquotable with the YES bid",
              e.book is not None and e.book.get("yes_bid_c") == 99.9)
    # Argon v5 B3: screen fees are per-contract at size, not 1-lot
    # (E46 at 4c: true fee at 100 contracts is 0.27c, not 1.00c)
    check("per-contract fee at 100x E46 4c is 0.27c, not 1c",
          abs(_kalshi_fee(100, 4) / 100 - 0.27) < 0.01)
    e46_book = {"ticker": "RSENATESEATS-27-E46",
                "yes_bid_c": 3.0, "yes_ask_c": 4.0,
                "ask_depth": 100.0, "crossed": False}
    tri46 = triangulation_flags(
        {"RSENATESEATS-27-E46": e46_book},
        {0.0: {0: 0.6, 1: 0.35, 2: 0.05},
         0.3: {0: 0.6, 1: 0.35, 2: 0.05},
         0.5: {0: 0.6, 1: 0.35, 2: 0.05}}, pairs=100)
    check("E46 edge uses the size fee (imp 5 - ask 4 - 0.27 = 0.73)",
          abs(tri46["RSENATESEATS-27-E46"]["edge_ask_by_rho_c"][0.3]
              - 0.73) < 0.01)
    # Argon v5 MINOR 4: PMUS ladder flags only if the edge clears
    # at ALL rhos (monkeypatched BBO, no network)
    _real_bbo = pmus_bbo_strict
    globals()["pmus_bbo_strict"] = lambda slug: (80.0, 81.0)
    try:
        dists_band = {0.0: {0: 0.5, 1: 0.2, 2: 0.3},
                      0.3: {0: 0.7, 1: 0.2, 2: 0.1},
                      0.5: {0: 0.9, 1: 0.05, 2: 0.05}}
        plad = screen_pmus_ladder(dists_band)
        check("PMUS lte45 edge clearing only at rho 0.3 does not flag",
              plad["lte45"]["flag"] is False)
        globals()["pmus_bbo_strict"] = lambda slug: (59.0, 60.0)
        plad2 = screen_pmus_ladder(dists_band)
        check("PMUS lte45 edge clearing at all rhos flags",
              plad2["lte45"]["flag"] is True
              and plad2["lte45"]["direction"] == "buy ladder leg")
    finally:
        globals()["pmus_bbo_strict"] = _real_bbo
    # Live catch (v7 dry-run): MI went unknown when it moved from
    # "determined" to "finalized" -- the status set must include
    # finalized or a settled race reads as unknown forever.
    check("_market_decided: finalized + result no -> D",
          _market_decided({"status": "finalized",
                           "result": "no"}) == "D")
    check("_market_decided: determined + result yes -> R",
          _market_decided({"status": "determined",
                           "result": "yes"}) == "R")
    check("_market_decided: active market -> None",
          _market_decided({"status": "active",
                           "result": "no"}) is None)
    check("_market_decided: closed without a result -> None",
          _market_decided({"status": "closed"}) is None)
    # Argon v6 B1: the spread gate catches stub bids; a 0.1c stub
    # under a 35c ask is not a two-sided market
    check("spread_ok: tight book (23/24) passes",
          spread_ok({"yes_bid_c": 23.0, "yes_ask_c": 24.0,
                     "crossed": False}, 10.0) is True)
    check("spread_ok: stub bid (0.1/35) fails",
          spread_ok({"yes_bid_c": 0.1, "yes_ask_c": 35.0,
                     "crossed": False}, 10.0) is False)
    check("spread_ok: one-sided book fails",
          spread_ok({"yes_bid_c": None, "yes_ask_c": 20.0,
                     "crossed": False}, 10.0) is False)
    check("spread_ok: crossed book fails",
          spread_ok({"yes_bid_c": 99.0, "yes_ask_c": 1.0,
                     "crossed": True}, 10.0) is False)
    # Argon v6 ponytail 3: decide() with a None net edge is False,
    # never a TypeError (a sum under the trigger with an invalid
    # fair must not crash the loop)
    check("decide() with net_edge None is False, no TypeError",
          decide(80.0, None, True, True, False, True, False,
                 85.0, 2.0) is False)
    # Argon v6 B2: screen_pmus_ladder with --rho 0.0 (no 0.3 key)
    # must not raise KeyError (monkeypatched BBO, no network)
    _real_bbo2 = pmus_bbo_strict
    globals()["pmus_bbo_strict"] = lambda slug: (59.0, 60.0)
    try:
        dists_no03 = {0.0: {0: 0.5, 1: 0.2, 2: 0.3},
                      0.5: {0: 0.9, 1: 0.05, 2: 0.05}}
        plad3 = screen_pmus_ladder(dists_no03, base_rho=0.0)
        check("PMUS ladder with rho 0.0 (no 0.3 key) does not raise",
              plad3["lte45"]["ok"] is True
              and plad3["lte45"]["implied_c"] == 70.0)
    finally:
        globals()["pmus_bbo_strict"] = _real_bbo2
    # Argon v6 B3: an unquotable tail leg must not discard the
    # legs already fetched (monkeypatched get_orderbook, no network)
    _real_get = get_orderbook

    def _fake_get(ticker):
        books = {
            "RSENATESEATS-27-B45": {"ticker": ticker, "yes_bid_c": 64.0,
                                    "yes_ask_c": 67.0, "ask_depth": 100.0,
                                    "crossed": False},
            "RSENATESEATS-27-E45": {"ticker": ticker, "yes_bid_c": 28.0,
                                    "yes_ask_c": 29.0, "ask_depth": 100.0,
                                    "crossed": False},
            "RSENATESEATS-27-E46": {"ticker": ticker, "yes_bid_c": 5.0,
                                    "yes_ask_c": 6.0, "ask_depth": 100.0,
                                    "crossed": False}}
        if ticker in books:
            return books[ticker]
        raise Unquotable(f"{ticker}: no NO bids")
    globals()["get_orderbook"] = _fake_get
    try:
        lad3, books3 = screen_ladder_sum(
            100, seed_books={"RSENATESEATS-27-B45": _fake_get(
                "RSENATESEATS-27-B45")})
        check("ladder sum unquotable on a dead tail leg",
              lad3.get("quotable") is False)
        check("dead tail leg does not discard E45/E46 books",
              "RSENATESEATS-27-E45" in books3
              and "RSENATESEATS-27-E46" in books3)
    finally:
        globals()["get_orderbook"] = _real_get
    # Argon v7 MINOR 1: save_state is atomic (temp file + replace),
    # so an interrupted write never leaves a partial state file
    # (STATE_FILE is already declared global above in this function)
    old_state = STATE_FILE
    with tempfile.TemporaryDirectory() as td:
        STATE_FILE = Path(td) / "pair_watch_state.json"
        save_state({"pairs_committed": 3, "rearmed": True})
        check("atomic save_state round-trips",
              load_state().get("pairs_committed") == 3)
        check("atomic save_state leaves no temp file",
              not (Path(td) / "pair_watch_state.tmp.json").exists())
        STATE_FILE = old_state
    print(f"{len(fails)} failures" if fails else "selftest: all pass")
    return 0 if not fails else 1


def main(a):
    try:
        row, _would, _near, extra = check_core(a, verbose=True)
    except Kalshi429 as e:
        log_row({"thesis": "T-016", "pairs": a.pairs,
                 "trigger_sum_c": a.trigger_sum, "rho": a.rho,
                 "dry_run": True, "error": f"kalshi_429: {e}"})
        print(f"BLOCKED: {e} -- hard stop, no further Kalshi calls.")
        return 2
    # Screens run AFTER the core decision (B4); a screen 429 is
    # caught inside run_screens and never discards the core row.
    run_screens(a, row, extra, poll_n=0, full_screens=True,
                verbose=True)
    log_row(row)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--trigger-sum", type=float, default=DEFAULT_TRIGGER_SUM_C,
                    help="fire when sum of YES asks <= this (cents)")
    ap.add_argument("--pairs", type=int, default=DEFAULT_PAIRS,
                    help="pairs per fire (contracts per leg). The "
                         "night cap is --max-pairs-night; a fire "
                         "commits min(remaining, --pairs).")
    ap.add_argument("--max-pairs-night", type=int, default=DEFAULT_PAIRS,
                    help="TOTAL pairs across the night (default 100, "
                         "Vinny-confirmed). The loop never commits "
                         "more than this in aggregate; --pairs is the "
                         "per-fire size, so the re-arm rule is live "
                         "when --pairs < --max-pairs-night.")
    ap.add_argument("--rho", type=float, default=DEFAULT_RHO,
                    help="AK/MS outcome correlation for the race-implied "
                         "fair (base 0.3, sensitivity 0-0.5)")
    ap.add_argument("--min-net-edge", type=float, default=DEFAULT_MIN_NET_EDGE_C,
                    help="minimum net edge after fees to fire (cents/pair)")
    ap.add_argument("--max-spread", type=float, default=DEFAULT_MAX_SPREAD_C,
                    help="maximum bid-ask spread (cents) on a core book "
                         "for the fair to be trusted (default 10; a stub "
                         "bid under a wide ask makes the mid a phantom)")
    ap.add_argument("--portfolio-dollars", type=float, default=260.01,
                    help="venue portfolio value for the daily-loss kill "
                         "threshold (default: last verified live read "
                         "$260.01, Oct 29)")
    ap.add_argument("--skip-pmus", action="store_true",
                    help="skip the T-003 pmus_pairs.py screen")
    ap.add_argument("--loop", action="store_true",
                    help="persistent loop mode: poll every --interval "
                         "seconds until stopped or --max-polls")
    ap.add_argument("--interval", type=float, default=DEFAULT_INTERVAL_S,
                    help="loop poll interval in seconds (default 30)")
    ap.add_argument("--max-polls", type=int, default=None,
                    help="loop: stop after this many polls (default: run "
                         "until stopped)")
    ap.add_argument("--heartbeat-min", type=float,
                    default=DEFAULT_HEARTBEAT_MIN,
                    help="loop: heartbeat log row every N minutes "
                         "(default 30)")
    ap.add_argument("--selftest", action="store_true",
                    help="synthetic checks, no network, no log writes")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(cmd_selftest())
    if a.loop:
        sys.exit(cmd_loop(a))
    sys.exit(main(a))

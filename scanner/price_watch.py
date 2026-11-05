#!/usr/bin/env python3
"""price_watch.py -- hibernation-mode price-move watcher for H-069/H-070/H-071.

Vinny, 2026-11-05: the 2h thesis watch is too passive. The volatile
moments are fast, and that is when mispricings emerge. This watcher
hibernates (60s polls, nothing logged when nothing moves) and
ACTIVATES the moment a watched leg moves: it wakes, logs the move,
and runs the full evaluation for the affected hypothesis. It is the
generalization of the T-016 pair_watch_loop pattern to the three
component-to-aggregate hypotheses -- same supervision shape (systemd
service + watchdog cron + state file + JSONL logging + fail-closed
guards), but READ-ONLY: it never places, modifies, or cancels any
order. Any trade goes through the existing live_trade harness if a
thesis is armed; this script invents no execution path.

WATCHLIST (price_watch_config.json, 15 legs):
  H-069 race -> seats: SENATEMS-26-R/D, SENATEAK-26-R/D,
    RSENATESEATS-27-B45/E45/E46.
  H-070 CPI print -> Dec hike: KXCPI-26OCT-T0.1..T0.4,
    KXFEDDECISION-26DEC-H25/H0.
  H-071 Fed term structure: KXFEDDECISION-26DEC-H25,
    -27JAN-H25, -27MAR-H25.
WAKE: a leg's mid moves >= its wake_c (default 2c) from its
last-seen mid. On a wake the affected hypothesis is evaluated and
the row is appended to that hypothesis's results file
(results/h69_race_seats.jsonl, results/h70_cpi_fed_baseline.jsonl,
results/h71_fed_term.jsonl). If nothing moves, only a 30-min
heartbeat row is logged. No chat output from the watcher itself.

EVALUATIONS (pure functions where possible, so --selftest covers
them):
  H-069: race-implied joint from the live MS/AK R mids
    (independence baseline; rho=0.3 sensitivity, Frechet-clamped)
    vs the B45/E45/E46 ladder mids. Metric: ladder mid minus
    race-implied joint, in cents. CONFIRM bar |B45 dev| >= 5c.
  H-070: Delta Kalshi (Dec H25 mid minus the Nov 5 baseline 66.5c)
    vs Delta FedWatch (latest fallback-row hike % minus the Nov 5
    baseline 82.7%). The benchmark is the LAST line of
    results/fedwatch_fallback.jsonl -- read, never re-pulled: the
    watcher does NOT run fedwatch_fallback.py and never retries a
    direct CME pull. The row's trade_date is recorded so staleness
    is explicit. CONFIRM bar: |dKalshi| < 50% of |dFedWatch| while
    |dFedWatch| >= 5c, or opposite signs.
  H-071: Jan-on-Dec beta (dJan / dDec) and Mar-on-Dec beta from the
    Nov 5 baseline (Dec 66.5, Jan 23.5, Mar 48.5). CONFIRM bar:
    Jan beta < 0.3 on a release while Dec moves >= 5c.

FAIL-CLOSED (the watcher never acts on bad data):
  - Kill switch (~/.kalshi/kill_switch) present: skip reads,
    hibernate (log once per state change), keep looping so removing
    the switch resumes watching without a restart.
  - Egress tunnel down: log ERROR, back off (60s doubling to 300s),
    do not read, do not evaluate. egress_ensure.sh is re-run
    whenever a poll's reads all fail (self-heal after a VM
    replacement wipes /etc).
  - One-sided / crossed / empty book: that leg is UNCOMPUTABLE
    (logged on transition, with a RECOVERED row when it comes
    back). A hypothesis whose required legs are uncomputable is
    skipped, never computed on a phantom mid.
  - Kalshi 429: log, back off, stop the poll. Never hammer.
  - Any exception in a poll: log ERROR, continue to the next poll.
    Only a startup failure (no config, no keys) exits nonzero.
  - The watcher NEVER places orders: it imports live_trade only
    for client() (the prod Kalshi client). There is no order code
    in this file.

TRANSPORT (polling, not WebSocket -- see price_watch.md):
Kalshi DOES offer a native WebSocket feed
(wss://api.elections.kalshi.com/trade-api/ws/v2, channels
orderbook_delta / ticker / trade / fill, docs.kalshi.com
2026-09-23), but v1 polls REST every 60s: the WS handshake needs
the same RSA-PSS signature plus SOCKS-tunnel routing plus
reconnect / sequence-gap handling, which is a separate build with
new failure modes; the watchlist books move on news/event
timescales, and 60s polling already beats every verdict bar in
H-069/70/71 (all 2h-scale) by 120x. The WS feed is the documented
follow-up transport if a future hypothesis needs sub-minute
latency.

Books are read from the Kalshi API via KalshiClient (prod, CA SOCKS
tunnel -- the platform proxy credential rotates per invocation, so
urllib + env-proxy 407s in a long-lived service). Orderbook parse
per AGENTS.md: orderbook_fp yes_dollars/no_dollars are YES/NO BIDS
sorted ascending; best bid is the LAST element; YES ask = 1 - best
NO bid; mid = (best YES bid + YES ask) / 2.

DIRECT MODE (GCP deployment): when KALSHI_EGRESS_OFF=1, the
watcher runs on the GCP kalshi-egress-1 VM itself (Los Angeles,
static IP 34.102.110.135), so the host IP IS the CA egress and no
SOCKS tunnel is needed: ensure_egress() returns True immediately
and the Kalshi client goes direct. The tunnel path is unchanged
when the var is unset. See price_watch.md for the GCP deployment.

Usage:
  price_watch.py --selftest          # pure-function tests, no network
  price_watch.py --once [--config ...]  # one poll + force-evaluate all
  price_watch.py --loop [--interval 60] [--heartbeat-min 30]
                [--max-polls N]      # hibernate loop (service mode)
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
# Direct imports, no silent fallbacks (pair_watch Argon v4 B4): if
# live_trade cannot be imported, this script must die loudly at
# startup -- a fallback client returning demo data would silently
# watch the wrong book.
from live_trade import client as _kalshi_client

CONFIG_DEFAULT = BASE / "price_watch_config.json"
LOG = BASE / "results" / "price_watch.jsonl"
STATE_FILE = BASE / "results" / "price_watch_state.json"
FEDWATCH_LOG = BASE / "results" / "fedwatch_fallback.jsonl"
EGRESS_ENSURE = BASE / "egress_ensure.sh"
KILL_SWITCH = Path.home() / ".kalshi" / "kill_switch"

H69_FILE = BASE / "results" / "h69_race_seats.jsonl"
H70_FILE = BASE / "results" / "h70_cpi_fed_baseline.jsonl"
H71_FILE = BASE / "results" / "h71_fed_term.jsonl"

DEFAULT_INTERVAL_S = 60
DEFAULT_HEARTBEAT_MIN = 30
DEFAULT_WAKE_C = 2.0
DEFAULT_CONFIRM_C = 5.0
BACKOFF_START_S = 60
BACKOFF_CAP_S = 300


class Kalshi429(Exception):
    """A Kalshi call returned 429: hard stop for this poll."""


class Unquotable(RuntimeError):
    """A book is empty/one-sided/crossed: no executable quote."""


def parse_orderbook(d, ticker):
    """Parse an orderbook_fp payload into executable YES bid/ask.

    Pure function (no network) so the selftest can cover it. Raises
    Unquotable when EITHER side is absent (a YES ask needs a NO
    bid; a mid needs a YES bid) or when the book is crossed
    (bid >= ask -- stale data). A one-sided book (no YES bids)
    has NO executable mid -- the watcher must NOT invent one by
    treating the missing bid as 0c (that would collapse the mid
    to ask/2 and fire a fake wake). This differs from pair_watch,
    which only needs the ask side to buy and tolerates a missing
    YES bid; the watcher needs a mid, so both sides are required.
    Prices are float cents to 1 decimal: the books tick in 0.1c
    steps near 0/100, and int-rounding a 0.5c ask to 0c would
    understate a move.
    """
    ob = d.get("orderbook_fp") or {}
    yd = ob.get("yes_dollars") or []
    nd = ob.get("no_dollars") or []
    if not yd or not nd:
        raise Unquotable(
            f"{ticker}: one-sided book -- no executable YES bid/ask "
            f"(yes_bids={len(yd)}, no_bids={len(nd)})")
    no_bid_c = round(float(nd[-1][0]) * 100, 1)
    yes_ask_c = round(100 - no_bid_c, 1)
    yes_bid_c = round(float(yd[-1][0]) * 100, 1)
    if yes_bid_c >= yes_ask_c:
        raise Unquotable(
            f"{ticker}: crossed book ({yes_bid_c} >= {yes_ask_c})")
    return {"ticker": ticker, "yes_bid_c": yes_bid_c,
            "yes_ask_c": yes_ask_c}


def mid_c(book):
    """Executable mid in cents, rounded to 2 decimals.
    parse_orderbook guarantees both a YES bid and a YES ask (and
    an uncrossed book), so the mid is always (bid + ask) / 2.
    The rounding matters: binary floats make (65.1 - 63.1) ==
    1.9999999999999929, so an exact 2.0c move would fail a
    >= 2.0 wake check without it. A book with a missing side
    never reaches here (Unquotable)."""
    return round((book["yes_bid_c"] + book["yes_ask_c"]) / 2, 2)


_KALSHI_PROD_CLIENT = None


def _kalshi_prod_client():
    """Prod KalshiClient via the CA SOCKS tunnel (cached).

    Built via live_trade.client() -- the ONLY sanctioned way to get
    a prod client: KalshiClient(env='prod') alone fails with
    KeyError 'prod' (it cannot find the key id on its own).
    Created lazily and cached; if init fails (tunnel down, keys
    missing) the failure is NOT cached, so the next poll retries.
    """
    global _KALSHI_PROD_CLIENT
    if _KALSHI_PROD_CLIENT is None:
        _KALSHI_PROD_CLIENT = _kalshi_client()
    return _KALSHI_PROD_CLIENT


def get_orderbook(ticker):
    """Return executable YES bid/ask (cents) for one leg.

    Reads go through KalshiClient (prod, CA SOCKS tunnel), NOT
    urllib: the platform proxy credential rotates per invocation,
    so urllib + env-proxy 407s inside a long-lived service.
    The client raises RuntimeError for every HTTP >= 400, so an
    HTTP 429 is mapped to Kalshi429 (the loop backs off) and any
    other client/network error is re-raised as RuntimeError (the
    caller's poll-level handler). Raises Unquotable when either
    side is absent or the book is crossed (see parse_orderbook).
    A malformed API payload (ValueError/TypeError/KeyError from
    the parse) is NOT caught here -- the caller's per-leg handler
    treats it as an uncomputable leg.
    """
    try:
        d = _kalshi_prod_client().get_orderbook(ticker)
    except Kalshi429:
        raise
    except RuntimeError as e:
        if re.search(r"\b429\b", str(e)):
            raise Kalshi429(str(e))
        raise
    except Exception as e:
        raise RuntimeError(str(e))
    return parse_orderbook(d, ticker)


def ensure_egress(timeout=60):
    """CA-egress route up before any prod read. Runs the watch's
    egress_ensure.sh; False on nonzero exit, timeout, or spawn
    failure -- the poll aborts, it never reads down a dead tunnel.

    DIRECT MODE: KALSHI_EGRESS_OFF=1 means the watcher runs on
    the GCP kalshi-egress-1 VM itself (Los Angeles, static IP
    34.102.110.135), so the host IP IS the CA egress -- there is
    no SOCKS tunnel on that host and none is needed. Returns True
    immediately without running egress_ensure.sh (which does not
    exist there). The same var makes the Kalshi client go direct,
    so the two cannot split-brain. The fail-closed tunnel
    behavior is unchanged when the var is unset."""
    if os.environ.get("KALSHI_EGRESS_OFF") == "1":
        return True
    if not EGRESS_ENSURE.exists():
        return False
    try:
        r = subprocess.run(["bash", str(EGRESS_ENSURE)],
                           capture_output=True, text=True, timeout=timeout)
        return r.returncode == 0
    except Exception:
        return False


def load_config(path):
    """Load the watchlist config. Dies loudly on a missing,
    malformed, or invalid config -- a watcher with no watchlist,
    an unknown hypothesis, or a non-positive threshold must not
    run silently. Validates: every leg has a ticker and a
    hypotheses list; every hypothesis is one this watcher knows
    (H-069/H-070/H-071); wake_c / wake_threshold_c /
    confirm_bar_c are positive; baselines exist for H-070 and
    H-071 (H-069 needs no level baseline -- its dev is computed
    fresh each poll from the live race legs)."""
    if not Path(path).exists():
        raise SystemExit(f"no config at {path}")
    cfg = json.loads(Path(path).read_text())
    legs = cfg.get("legs") or []
    if not legs:
        raise SystemExit(f"config {path} has no legs")
    for leg in legs:
        if "ticker" not in leg or "hypotheses" not in leg:
            raise SystemExit(f"config leg missing ticker/hypotheses: {leg}")
        for hyp in leg["hypotheses"]:
            if hyp not in EVALS:
                raise SystemExit(
                    f"config leg {leg['ticker']}: unknown hypothesis "
                    f"{hyp} (known: {sorted(EVALS)})")
        wake_c = leg.get("wake_c", cfg.get("wake_threshold_c",
                                           DEFAULT_WAKE_C))
        if not isinstance(wake_c, (int, float)) or wake_c <= 0:
            raise SystemExit(
                f"config leg {leg['ticker']}: wake_c must be positive, "
                f"got {wake_c}")
    if "baselines" not in cfg:
        raise SystemExit(f"config {path} has no baselines")
    # Required numeric baseline keys per hypothesis (checked at
    # startup, not at the first wake -- a missing key must not
    # surface as a runtime KeyError mid-poll).
    _need_baseline = {
        "H-070": ("dec_h25_c", "dec_h0_c", "fedwatch_hike_pct",
                  "cpi_t01_c", "cpi_t02_c", "cpi_t03_c", "cpi_t04_c"),
        "H-071": ("dec_h25_c", "jan_h25_c", "mar_h25_c"),
    }
    for hyp, keys in _need_baseline.items():
        if hyp not in cfg["baselines"]:
            raise SystemExit(f"config {path} has no baselines for {hyp}")
        for key in keys:
            v = cfg["baselines"][hyp].get(key)
            if not isinstance(v, (int, float)):
                raise SystemExit(
                    f"config baselines[{hyp}][{key}] must be a "
                    f"number, got {v!r}")
    wake_threshold = cfg.get("wake_threshold_c", DEFAULT_WAKE_C)
    if not isinstance(wake_threshold, (int, float)) or wake_threshold <= 0:
        raise SystemExit(
            f"config wake_threshold_c must be positive, got "
            f"{wake_threshold}")
    confirm_c = cfg.get("confirm_bar_c", DEFAULT_CONFIRM_C)
    if not isinstance(confirm_c, (int, float)) or confirm_c <= 0:
        raise SystemExit(
            f"config confirm_bar_c must be positive, got {confirm_c}")
    # Poll cadence must be positive: a zero/negative interval
    # would spin the loop without sleeping.
    for key, default in (("interval_s", DEFAULT_INTERVAL_S),
                         ("heartbeat_min", DEFAULT_HEARTBEAT_MIN)):
        v = cfg.get(key, default)
        if not isinstance(v, (int, float)) or v <= 0:
            raise SystemExit(
                f"config {key} must be a positive number, got {v!r}")
    return cfg


def load_state():
    if STATE_FILE.exists():
        try:
            st = json.loads(STATE_FILE.read_text())
            if isinstance(st, dict):
                st.setdefault("last_seen", {})
                st.setdefault("uncomputable", [])
                st.setdefault("pending", [])
                st.setdefault("polls", 0)
                st.setdefault("last_heartbeat_ts", None)
                st.setdefault("kill_logged", False)
                st.setdefault("started_ts",
                              datetime.now(timezone.utc).isoformat())
                return st
        except Exception:
            pass
        # Corrupt/unreadable state: back it up and start fresh.
        # A reset is SAFE here (unlike pair_watch): there is no
        # firing and no cap, so a fresh start only means the first
        # poll sets baselines without waking -- it can never
        # re-trigger an action.
        ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        backup = STATE_FILE.with_suffix(f".corrupt-{ts}.json")
        try:
            STATE_FILE.rename(backup)
        except Exception:
            pass
        print(f"WARNING: state file corrupt, backed up to {backup}; "
              f"starting fresh (first poll sets baselines, no wake).")
    return {"last_seen": {}, "uncomputable": [], "pending": [],
            "polls": 0, "last_heartbeat_ts": None, "kill_logged": False,
            "started_ts": datetime.now(timezone.utc).isoformat()}


def save_state(state):
    # Atomic write: a partial write (SIGINT/SIGTERM mid-write)
    # would trip the corrupt-state handling on the next run.
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE_FILE.with_suffix(".tmp.json")
    tmp.write_text(json.dumps(state, indent=1))
    tmp.replace(STATE_FILE)


def log_row(row, log_path=None):
    """Append one JSONL row. Defaults to the watcher log
    (results/price_watch.jsonl); pass log_path for a hypothesis
    results file. The watcher log gets kind="price_watch";
    hypothesis rows do not (they are hypothesis results, not
    watcher logs). The default is resolved at CALL time (not
    definition time) so a rebound LOG -- e.g. the selftest's
    scratch log -- actually redirects it."""
    if log_path is None:
        log_path = LOG
    log_path.parent.mkdir(parents=True, exist_ok=True)
    row["ts"] = datetime.now(timezone.utc).isoformat()
    if log_path == LOG:
        row["kind"] = row.get("kind", "price_watch")
    with open(log_path, "a") as f:
        f.write(json.dumps(row) + "\n")


def latest_fedwatch_row():
    """Latest FedWatch fallback row with a NUMERIC hike % (H-070).

    Reads results/fedwatch_fallback.jsonl from the end backwards
    and returns the first row whose "fedwatch_hike" is a number
    -- never re-pulls, never retries a direct CME pull. Returns
    None when the file is missing, empty, or has no row with a
    numeric hike %. Skipping non-numeric rows matters: the file
    can end with a fallback-failure/status row whose
    "fedwatch_hike" is null or missing, and float(None) would
    raise TypeError inside eval_h070. The row carries its
    trade_date, so staleness is explicit in every H-070 eval.
    """
    if not FEDWATCH_LOG.exists():
        return None
    try:
        lines = FEDWATCH_LOG.read_text().splitlines()
    except Exception:
        return None
    for line in reversed(lines):
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
        except Exception:
            continue
        if isinstance(row, dict) and isinstance(
                row.get("fedwatch_hike"), (int, float)):
            return row
    return None


def eval_h069(books, baseline=None, confirm_c=DEFAULT_CONFIRM_C):
    """H-069 evaluation from live books.

    books: {ticker: parsed orderbook dict}. Requires both race R
    legs and all three ladder legs; raises Unquotable when any
    required leg is missing. baseline is ignored (H-069 needs no
    level baseline -- its dev is computed fresh each poll from
    the live race legs); it exists only so all three evals share
    one call signature. Returns the row to append
    to results/h69_race_seats.jsonl.
    """
    need = ["SENATEMS-26-R", "SENATEMS-26-D", "SENATEAK-26-R",
            "SENATEAK-26-D", "RSENATESEATS-27-B45",
            "RSENATESEATS-27-E45", "RSENATESEATS-27-E46"]
    missing = [t for t in need if t not in books]
    if missing:
        raise Unquotable(f"H-069 missing legs: {missing}")
    ms_r = mid_c(books["SENATEMS-26-R"]) / 100.0
    ms_d = mid_c(books["SENATEMS-26-D"]) / 100.0
    ak_r = mid_c(books["SENATEAK-26-R"]) / 100.0
    ak_d = mid_c(books["SENATEAK-26-D"]) / 100.0
    b45 = mid_c(books["RSENATESEATS-27-B45"])
    e45 = mid_c(books["RSENATESEATS-27-E45"])
    e46 = mid_c(books["RSENATESEATS-27-E46"])
    # Race-leg consistency: R + D should be ~100c on each race.
    # The joint is computed DIRECTLY from each leg's own mid
    # (P(red) from the R leg, P(blue) from the D leg), matching
    # the H-069 day-1 read: P(0) = ak_blue * ms_blue, P(2) =
    # ak_red * ms_red, P(1) = the two mixed terms. Using
    # race_implied([ms_r, ak_r]) instead would force P(blue) =
    # 1 - P(red) and understate P(0) by the R+D over-round
    # (~0.3c: AK R+D = 100.2c, MS R+D = 100.1c on the Nov 5 read).
    # Implied joint directly in cents (one rounding, not a
    # probability-space round followed by a cents round).
    implied = {0: round(ak_d * ms_d * 100, 2),
               1: round((ak_r * ms_d + ak_d * ms_r) * 100, 2),
               2: round(ak_r * ms_r * 100, 2)}
    # rho=0.3 sensitivity (2-race binary-correlation form, inlined
    # -- the only use site; the general N-race helper is not needed).
    # Cov = rho*sqrt(p1(1-p1)p2(1-p2)), CLAMPED to the
    # Frechet-Hoeffding bounds (an unclamped Cov can exceed the
    # maximum mathematically possible correlation when the two
    # marginals diverge). Its P(0) is on the R-leg basis, ~0.3c
    # below the direct joint -- the difference is the R+D
    # over-round, smaller than the 2c wake threshold.
    cov = 0.3 * math.sqrt(ms_r * (1 - ms_r) * ak_r * (1 - ak_r))
    cov = max(-min(ms_r * ak_r, (1 - ms_r) * (1 - ak_r)),
              min(ms_r * (1 - ak_r), (1 - ms_r) * ak_r, cov))
    implied_rho03_b45_c = round(
        max(0.0, min(1.0, (1 - ms_r) * (1 - ak_r) + cov)) * 100, 2)
    dev_b45 = round(b45 - implied[0], 2)
    dev_e45 = round(e45 - implied[1], 2)
    dev_e46 = round(e46 - implied[2], 2)
    signal = ("confirm_bar" if abs(dev_b45) >= confirm_c else
              "within_bar" if abs(dev_b45) < 2.0 else "between_bars")
    return {"hypothesis": "H-069",
            "ms_r_mid_c": round(ms_r * 100, 2),
            "ms_d_mid_c": round(ms_d * 100, 2),
            "ak_r_mid_c": round(ak_r * 100, 2),
            "ak_d_mid_c": round(ak_d * 100, 2),
            "race_rd_sum_ms_c": round((ms_r + ms_d) * 100, 2),
            "race_rd_sum_ak_c": round((ak_r + ak_d) * 100, 2),
            "b45_mid_c": b45, "e45_mid_c": e45, "e46_mid_c": e46,
            "implied_indep": {str(k): v
                              for k, v in implied.items()},
            "implied_rho03_b45_c": implied_rho03_b45_c,
            "dev_ladder_minus_implied": {"b45": dev_b45,
                                         "e45": dev_e45,
                                         "e46": dev_e46},
            "signal": signal,
            "confirm_bar_c": confirm_c}


def eval_h070(books, baseline, confirm_c=DEFAULT_CONFIRM_C):
    """H-070 evaluation from live books + the FedWatch fallback row.

    baseline: the H-070 baselines from the config (Nov 5, FIXED
    levels -- dKalshi/dFedWatch are measured from these, not from
    last-seen mids; the config baseline is the Nov 5 read). The
    Dec H25/H0 legs are REQUIRED (raises Unquotable when missing
). The four CPI ladder legs are the COMPONENT: they
    are included (mid + delta vs baseline) when quotable, and
    reported as None when a leg is uncomputable -- a missing CPI
    leg does not block the Dec-leg comparison, but it is never
    silently omitted from the row. Raises Unquotable when the
    FedWatch fallback row is unavailable. Returns the row to append
    to results/h70_cpi_fed_baseline.jsonl.
    """
    need = ["KXFEDDECISION-26DEC-H25", "KXFEDDECISION-26DEC-H0"]
    missing = [t for t in need if t not in books]
    if missing:
        raise Unquotable(f"H-070 missing legs: {missing}")
    fw = latest_fedwatch_row()
    if fw is None:
        raise Unquotable(
            "H-070 FedWatch fallback row unavailable (no row with "
            "a numeric fedwatch_hike)")
    h25 = mid_c(books["KXFEDDECISION-26DEC-H25"])
    h0 = mid_c(books["KXFEDDECISION-26DEC-H0"])
    d_kalshi = round(h25 - baseline["dec_h25_c"], 2)
    d_fedwatch = round(float(fw["fedwatch_hike"])
                       - baseline["fedwatch_hike_pct"], 2)
    # CPI ladder component (optional per leg, never invented).
    cpi = {}
    for leg, key in (("KXCPI-26OCT-T0.1", "cpi_t01_c"),
                     ("KXCPI-26OCT-T0.2", "cpi_t02_c"),
                     ("KXCPI-26OCT-T0.3", "cpi_t03_c"),
                     ("KXCPI-26OCT-T0.4", "cpi_t04_c")):
        if leg in books:
            m = mid_c(books[leg])
            cpi[key] = {"mid_c": m,
                        "d_c": round(m - baseline[key], 2)}
        else:
            cpi[key] = {"mid_c": None, "d_c": None}
    # Signed ratio: d_kalshi / d_fedwatch. A positive ratio means
    # Kalshi moved WITH futures; a negative ratio means opposite
    # directions (the confirm case). An abs() ratio would hide
    # the opposite-sign case behind a positive number.
    if abs(d_fedwatch) >= 0.5:
        ratio = round(d_kalshi / d_fedwatch, 2)
    else:
        ratio = None
    if abs(d_fedwatch) >= confirm_c and (
            abs(d_kalshi) < 0.5 * abs(d_fedwatch)
            or (d_kalshi * d_fedwatch < 0)):
        signal = "confirm"
    elif (abs(d_fedwatch) >= confirm_c and ratio is not None
          and ratio >= 0.8):
        signal = "reject"
    else:
        signal = "no_signal"
    return {"hypothesis": "H-070",
            "dec_h25_mid_c": h25, "dec_h0_mid_c": h0,
            "fedwatch_hike_pct": float(fw["fedwatch_hike"]),
            "fedwatch_trade_date": fw.get("trade_date"),
            "d_kalshi_c": d_kalshi, "d_fedwatch_pp": d_fedwatch,
            "kalshi_over_futures_ratio": ratio,
            "cpi_ladder": cpi,
            "signal": signal,
            "confirm_bar_c": confirm_c}


def eval_h071(books, baseline, confirm_c=DEFAULT_CONFIRM_C):
    """H-071 evaluation from live books.

    baseline: the H-071 baselines from the config (Nov 5). Raises
    Unquotable when any of the three hike legs is missing.
    Returns the row to append to results/h71_fed_term.jsonl.
    """
    need = ["KXFEDDECISION-26DEC-H25", "KXFEDDECISION-27JAN-H25",
            "KXFEDDECISION-27MAR-H25"]
    missing = [t for t in need if t not in books]
    if missing:
        raise Unquotable(f"H-071 missing legs: {missing}")
    dec = mid_c(books["KXFEDDECISION-26DEC-H25"])
    jan = mid_c(books["KXFEDDECISION-27JAN-H25"])
    mar = mid_c(books["KXFEDDECISION-27MAR-H25"])
    d_dec = round(dec - baseline["dec_h25_c"], 2)
    d_jan = round(jan - baseline["jan_h25_c"], 2)
    d_mar = round(mar - baseline["mar_h25_c"], 2)
    beta_jan = (round(d_jan / d_dec, 2) if abs(d_dec) >= 1.0 else None)
    beta_mar = (round(d_mar / d_dec, 2) if abs(d_dec) >= 1.0 else None)
    if abs(d_dec) >= confirm_c and beta_jan is not None and beta_jan < 0.3:
        signal = "confirm"
    elif (abs(d_dec) >= confirm_c and beta_jan is not None
          and 0.5 <= beta_jan <= 1.0):
        signal = "reject"
    else:
        signal = "no_signal"
    return {"hypothesis": "H-071",
            "dec_h25_mid_c": dec, "jan_h25_mid_c": jan,
            "mar_h25_mid_c": mar,
            "d_dec_c": d_dec, "d_jan_c": d_jan, "d_mar_c": d_mar,
            "beta_jan_on_dec": beta_jan,
            "beta_mar_on_dec": beta_mar,
            "signal": signal,
            "confirm_bar_c": confirm_c}


EVALS = {"H-069": (eval_h069, H69_FILE),
         "H-070": (eval_h070, H70_FILE),
         "H-071": (eval_h071, H71_FILE)}


def read_books(cfg):
    """Read every watchlist orderbook once.

    Returns (books, errors). books is the {ticker: parsed book}
    map for the quotable legs; the uncomputable legs are just
    the watchlist tickers not in books. A leg that fails is
    UNCOMPUTABLE for this poll (its hypotheses are skipped); a
    single bad leg does not fail the read. A malformed API
    payload (ValueError/TypeError/KeyError from the parse) is
    treated as an uncomputable leg, not a crash. Raises
    Kalshi429 (the caller backs off) and RuntimeError when
    network/client errors outnumber the quotable legs (the
    tunnel dropped mid-poll, not a thin book) -- the caller's
    handler runs the egress self-heal and backs off. A single
    transient RuntimeError among mostly-quotable legs is NOT a
    poll failure.
    """
    books = {}
    errors = []
    runtime_failures = 0
    first_runtime_error = None
    for leg in cfg["legs"]:
        t = leg["ticker"]
        try:
            books[t] = get_orderbook(t)
        except Kalshi429:
            raise
        except Unquotable as e:
            errors.append(str(e))
        except RuntimeError as e:
            errors.append(f"{t}: {e}")
            runtime_failures += 1
            if first_runtime_error is None:
                first_runtime_error = str(e)
        except (ValueError, TypeError, KeyError) as e:
            errors.append(f"{t}: malformed orderbook payload "
                          f"({type(e).__name__}: {e})")
    if runtime_failures > 0 and runtime_failures > len(books):
        raise RuntimeError(
            f"{runtime_failures}/{len(cfg['legs'])} legs failed "
            f"with network/client errors, {len(books)} quotable; "
            f"first: {first_runtime_error}")
    return books, errors


def evaluate_hyp(hyp, books, baselines, confirm_c):
    """Evaluate one hypothesis and append its row.

    Returns (hyp, row-or-None, error-or-None). Raises nothing:
    Unquotable (a required leg is missing/unreadable) and any
    unexpected exception are both returned as the error, so a
    single bad evaluation never kills the poll or the loop.
    An unexpected exception is a code/data bug, not a market
    condition -- it is still retried via pending (in case it
    was transient data), and the first failure is logged by the
    caller.
    """
    fn, path = EVALS[hyp]
    try:
        row = fn(books, baselines.get(hyp), confirm_c)
        log_row(row, log_path=path)
        return hyp, row, None
    except Unquotable as e:
        return hyp, None, str(e)
    except Exception as e:
        return hyp, None, (f"eval_error {type(e).__name__}: {e}")


def poll_once(cfg, state):
    """One poll: read the watchlist, detect wakes, evaluate.

    Returns (wakes, evals, errors) where wakes is a list of
    {ticker, old_mid_c, new_mid_c, move_c, hypotheses}, evals is a
    list of (hypothesis, row-or-None, error-or-None), and errors
    is a list of strings. Raises Kalshi429 (caller backs off) or
    RuntimeError (caller backs off / self-heals) on a poll-level
    failure. A single leg failing does not fail the poll: that leg
    is UNCOMPUTABLE and its hypotheses are skipped this poll.

    last_seen (the wake anchor) is updated when a leg is first
    seen (initial baseline) or when a wake fires. It is NOT
    updated on a quiet poll: resetting the anchor every 60s would
    make a slow drift (1.5c/poll) invisible -- a 15c move over
    10 minutes would never cross the 2c threshold on any single
    tick. The anchor DOES move on a wake even if the triggered
    evaluation fails: a failed evaluation is retried via the
    pending set (below), not by re-firing the wake. Re-firing the
    wake on every poll until the missing leg recovers would
    duplicate the evaluation rows of any hypothesis that DID
    succeed (e.g. Dec H25 feeds both H-070 and H-071; if H-070
    fails but H-071 succeeds, re-firing would append a second
    H-071 row every 60s).

    pending (state["pending"]): hypotheses that failed to
    evaluate (a required leg was Unquotable) and must be retried.
    They are re-attempted on EVERY subsequent poll using that
    poll's fresh books, until they succeed -- no new wake is
    needed. A pending hypothesis that fails again stays pending
    (silently -- the failure is logged only when it first becomes
    pending, so a stuck leg does not spam the log every 60s).
    """
    legs = cfg["legs"]
    baselines = cfg["baselines"]
    confirm_c = cfg.get("confirm_bar_c", DEFAULT_CONFIRM_C)
    # read_books raises RuntimeError itself when network/client
    # errors outnumber the quotable legs (a tunnel outage).
    books, errors = read_books(cfg)
    prev_uncomp = set(state.get("uncomputable") or [])
    now_uncomp = {leg["ticker"] for leg in legs
                  if leg["ticker"] not in books}
    for t in sorted(now_uncomp - prev_uncomp):
        log_row({"event": "uncomputable", "ticker": t,
                 "detail": "leg unreadable this poll; hypotheses "
                           "needing it are skipped"})
    for t in sorted(prev_uncomp - now_uncomp):
        log_row({"event": "recovered", "ticker": t,
                 "detail": "leg quotable again"})
    state["uncomputable"] = sorted(now_uncomp)

    # Wake detection against last-seen mids. The anchor is NOT
    # moved on a quiet poll (see the docstring): a leg that drifts
    # below the threshold keeps its old anchor, so the cumulative
    # move eventually crosses it and wakes. The move is rounded
    # to 2 decimals before the comparison: binary floats make
    # (65.1 - 63.1) == 1.9999999999999929, so an exact 2.0c move
    # would otherwise fail the >= wake check.
    wakes = []
    to_eval = set(state.get("pending") or [])
    last_seen = state.setdefault("last_seen", {})
    for leg in legs:
        t = leg["ticker"]
        if t not in books:
            continue
        m = mid_c(books[t])
        wake_c = leg.get("wake_c", cfg.get("wake_threshold_c",
                                           DEFAULT_WAKE_C))
        old = last_seen.get(t)
        if old is None:
            last_seen[t] = m  # initial baseline, no wake
        elif round(abs(m - old), 2) >= wake_c:
            wakes.append({"ticker": t, "old_mid_c": old,
                          "new_mid_c": m,
                          "move_c": round(m - old, 2),
                          "hypotheses": leg["hypotheses"]})
            to_eval.update(leg["hypotheses"])
            # Anchor moves on the wake (even if the evaluation
            # below fails -- the retry is via pending, not a
            # re-fired wake, so a succeeded sibling hypothesis is
            # never evaluated twice).
            last_seen[t] = m
        # else: no wake -- anchor stays (drift accumulates).
    for w in wakes:
        log_row({"event": "wake", **w})

    # Evaluate each affected hypothesis once per poll (woken +
    # pending retries, deduped). evaluate_hyp never raises, so a
    # bad evaluation cannot kill the poll or skip the remaining
    # hypotheses.
    evals = []
    still_pending = set()
    was_pending = set(state.get("pending") or [])
    for hyp in sorted(to_eval):
        ev = evaluate_hyp(hyp, books, baselines, confirm_c)
        evals.append(ev)
        if ev[2] is not None:
            # Log the failure only when the hypothesis FIRST
            # becomes pending; a retry that fails again stays
            # pending silently (no 60s log spam).
            if hyp not in was_pending:
                log_row({"event": "eval_uncomputable",
                         "hypothesis": hyp, "detail": ev[2]})
            still_pending.add(hyp)
    state["pending"] = sorted(still_pending)
    return wakes, evals, errors


def selftest():
    """Pure-function tests: parse, mid, H-069 dev, anchor behavior,
    config validation.

    No network (the anchor test mocks get_orderbook). Returns True
    when all checks pass, else False. Prints one line per check.
    """
    ok = True

    def check(name, cond, detail=""):
        nonlocal ok
        print(f"{'PASS' if cond else 'FAIL'} {name} {detail}")
        if not cond:
            ok = False

    # parse_orderbook: two-sided book (B45: YES bid 89, YES ask 91
    # via best NO bid 0.09).
    d = {"orderbook_fp": {"yes_dollars": [[0.03, 6], [0.89, 4928]],
                          "no_dollars": [[0.01, 100], [0.09, 24]]}}
    b = parse_orderbook(d, "RSENATESEATS-27-B45")
    check("parse two-sided", b["yes_bid_c"] == 89.0
          and b["yes_ask_c"] == 91.0,
          f"bid={b['yes_bid_c']} ask={b['yes_ask_c']}")
    check("mid two-sided", mid_c(b) == 90.0)
    # parse_orderbook: one-sided (no YES bids) -> Unquotable. A
    # missing YES bid means NO executable mid; the watcher must
    # not invent one (ask/2) and fire a fake wake.
    try:
        parse_orderbook({"orderbook_fp": {"yes_dollars": [],
                                          "no_dollars": [[0.97, 100]]}},
                        "X")
        check("parse one-sided raises", False)
    except Unquotable:
        check("parse one-sided raises", True)
    # parse_orderbook: no NO bids -> Unquotable.
    try:
        parse_orderbook({"orderbook_fp": {"yes_dollars": [[0.99, 5]],
                                          "no_dollars": []}}, "Y")
        check("parse no-NO-bids raises", False)
    except Unquotable:
        check("parse no-NO-bids raises", True)
    # parse_orderbook: crossed book -> Unquotable (raised inside
    # the parser, not flagged for callers to check).
    try:
        parse_orderbook({"orderbook_fp": {"yes_dollars": [[0.95, 5]],
                                          "no_dollars": [[0.10, 5]]}},
                        "Z")
        check("parse crossed raises", False)
    except Unquotable as e:
        check("parse crossed raises", True, str(e))
    # mid_c rounds to 2 decimals (float safety): a 2.0c move
    # must not read as 1.9999999999999929 and miss the wake.
    check("mid float rounding",
          round(abs(mid_c({"yes_bid_c": 65.0, "yes_ask_c": 65.2})
                    - mid_c({"yes_bid_c": 63.0, "yes_ask_c": 63.2})), 2)
          == 2.0)
    # H-069 dev on the Nov 5 baseline books (synthetic orderbooks
    # matching the day-1 read): B45 dev should be -2.3c.
    def _book(bid_c, ask_c):
        return {"ticker": "T", "yes_bid_c": bid_c,
                "yes_ask_c": ask_c}
    books = {"SENATEMS-26-R": _book(3.0, 3.1),
             "SENATEMS-26-D": _book(97.0, 97.1),
             "SENATEAK-26-R": _book(5.0, 5.2),
             "SENATEAK-26-D": _book(95.0, 95.2),
             "RSENATESEATS-27-B45": _book(89.0, 91.0),
             "RSENATESEATS-27-E45": _book(7.0, 8.0),
             "RSENATESEATS-27-E46": _book(1.0, 2.0)}
    row = eval_h069(books)
    # B45 dev -2.29c is between the 2c track bar and the 5c
    # confirm bar, so the signal is "between_bars" (not
    # "within_bar": |dev| 2.29 > 2.0).
    check("H-069 dev on Nov 5 baseline",
          row["dev_ladder_minus_implied"]["b45"] == -2.29
          and row["dev_ladder_minus_implied"]["e45"] == -0.35
          and row["dev_ladder_minus_implied"]["e46"] == 1.34
          and row["signal"] == "between_bars",
          f"devs={row['dev_ladder_minus_implied']}")
    # rho=0.3 sensitivity (inlined 2-race formula): P(0) on the
    # R-leg basis is 0.9201, and rho=0.3 raises it to ~0.9314
    # (positive correlation). The direct joint is 0.9229 (D-leg
    # blues); the 0.28c gap is the R+D over-round.
    check("H-069 rho sensitivity",
          abs(row["implied_rho03_b45_c"] - 93.14) < 0.05
          and row["implied_rho03_b45_c"] > 92.29,
          f"rho03_b45={row['implied_rho03_b45_c']} "
          f"indep={row['implied_indep']['0']}")
    # Frechet clamp on the rho sensitivity: extreme marginals
    # (MS R 1c, AK R 99c) must not push implied_rho03_b45_c
    # outside [0, 100].
    books_x = {"SENATEMS-26-R": _book(1.0, 1.1),
               "SENATEMS-26-D": _book(98.9, 99.0),
               "SENATEAK-26-R": _book(99.0, 99.1),
               "SENATEAK-26-D": _book(0.9, 1.0),
               "RSENATESEATS-27-B45": _book(0.0, 0.1),
               "RSENATESEATS-27-E45": _book(1.0, 1.1),
               "RSENATESEATS-27-E46": _book(98.9, 99.0)}
    row_x = eval_h069(books_x)
    check("H-069 rho clamped",
          0.0 <= row_x["implied_rho03_b45_c"] <= 100.0,
          f"rho03_b45={row_x['implied_rho03_b45_c']}")
    # Anchor + pending behavior: a slow drift below the wake
    # threshold must accumulate, not reset. Mock get_orderbook
    # so B45 drifts 1.5c/poll: poll 1 sets the baseline (90.0),
    # poll 2 moves 1.5c (no wake, anchor stays 90.0), poll 3
    # moves to 93.0 (3.0c from the anchor -> WAKE, anchor moves
    # to 93.0). Then E46 goes one-sided: poll 4 wakes B45 again
    # (93.0 -> 95.5, +2.5c) but H-069 fails (E46 missing), so
    # H-069 goes to pending and the anchor still moves to 95.5
    # (no duplicate wake). Poll 5: E46 recovers, H-069 is
    # retried from pending with NO new wake and succeeds, and
    # pending clears. Uses a minimal H-069-only config and a
    # scratch state (no real files).
    import tempfile
    _orig_get = globals()["get_orderbook"]
    _mids = {"RSENATESEATS-27-B45": [90.0, 91.5, 93.0, 95.5, 95.5]}
    _poll_n = [0]
    _e46_down = [False]

    def _mock_get(ticker):
        if ticker == "RSENATESEATS-27-E46" and _e46_down[0]:
            raise Unquotable("RSENATESEATS-27-E46: one-sided book")
        if ticker == "RSENATESEATS-27-B45":
            m = _mids[ticker][min(_poll_n[0], 4)]
            return {"ticker": ticker, "yes_bid_c": m - 1.0,
                    "yes_ask_c": m + 1.0}
        return {"ticker": ticker, "yes_bid_c": 50.0,
                "yes_ask_c": 51.0}

    globals()["get_orderbook"] = _mock_get
    try:
        mini_cfg = {"legs": [
            {"ticker": "SENATEMS-26-R", "hypotheses": ["H-069"],
             "wake_c": 2.0},
            {"ticker": "SENATEMS-26-D", "hypotheses": ["H-069"],
             "wake_c": 2.0},
            {"ticker": "SENATEAK-26-R", "hypotheses": ["H-069"],
             "wake_c": 2.0},
            {"ticker": "SENATEAK-26-D", "hypotheses": ["H-069"],
             "wake_c": 2.0},
            {"ticker": "RSENATESEATS-27-B45",
             "hypotheses": ["H-069"], "wake_c": 2.0},
            {"ticker": "RSENATESEATS-27-E45",
             "hypotheses": ["H-069"], "wake_c": 2.0},
            {"ticker": "RSENATESEATS-27-E46",
             "hypotheses": ["H-069"], "wake_c": 2.0}],
            "baselines": {"H-069": {}, "H-070": {}, "H-071": {}},
            "wake_threshold_c": 2.0, "confirm_bar_c": 5.0}
        # Redirect the watcher log + H-069 file to scratch so the
        # selftest writes nothing to the real results files.
        with tempfile.TemporaryDirectory() as _tmpd:
            _tmp = Path(_tmpd)
            globals()["LOG"] = _tmp / "price_watch.jsonl"
            globals()["H69_FILE"] = _tmp / "h69.jsonl"
            globals()["EVALS"] = {
                "H-069": (eval_h069, globals()["H69_FILE"]),
                "H-070": (eval_h070, H70_FILE),
                "H-071": (eval_h071, H71_FILE)}
            st = {"last_seen": {}, "uncomputable": [], "pending": [],
                  "polls": 0, "last_heartbeat_ts": None,
                  "kill_logged": False,
                  "started_ts": datetime.now(timezone.utc).isoformat()}
            _poll_n[0] = 0
            w1, _e1, _er1 = poll_once(mini_cfg, st)
            check("anchor poll1 baseline", len(w1) == 0
                  and st["last_seen"]["RSENATESEATS-27-B45"] == 90.0,
                  f"wakes={len(w1)} anchor="
                  f"{st['last_seen'].get('RSENATESEATS-27-B45')}")
            _poll_n[0] = 1
            w2, _e2, _er2 = poll_once(mini_cfg, st)
            check("anchor poll2 drift no wake", len(w2) == 0
                  and st["last_seen"]["RSENATESEATS-27-B45"] == 90.0,
                  f"wakes={len(w2)} anchor="
                  f"{st['last_seen'].get('RSENATESEATS-27-B45')}")
            _poll_n[0] = 2
            w3, e3, _er3 = poll_once(mini_cfg, st)
            check("anchor poll3 cumulative wake",
                  len(w3) == 1
                  and w3[0]["ticker"] == "RSENATESEATS-27-B45"
                  and w3[0]["move_c"] == 3.0
                  and len(e3) == 1 and e3[0][0] == "H-069"
                  and e3[0][2] is None
                  and st["last_seen"]["RSENATESEATS-27-B45"] == 93.0
                  and st["pending"] == [],
                  f"wakes={len(w3)} move="
                  f"{w3[0]['move_c'] if w3 else None} anchor="
                  f"{st['last_seen'].get('RSENATESEATS-27-B45')}")
            # Poll 4: E46 down; B45 wakes (+2.5c) but H-069 fails
            # -> pending, anchor still moves (no duplicate wake).
            _e46_down[0] = True
            _poll_n[0] = 3
            w4, e4, _er4 = poll_once(mini_cfg, st)
            check("pending poll4 wake + failed eval",
                  len(w4) == 1
                  and w4[0]["move_c"] == 2.5
                  and len(e4) == 1 and e4[0][0] == "H-069"
                  and e4[0][2] is not None
                  and st["pending"] == ["H-069"]
                  and st["last_seen"]["RSENATESEATS-27-B45"] == 95.5,
                  f"wakes={len(w4)} pending={st['pending']} "
                  f"anchor={st['last_seen'].get('RSENATESEATS-27-B45')}")
            # Poll 5: E46 recovers; no new wake (B45 flat), but
            # H-069 is retried from pending and succeeds, and
            # pending clears. Exactly two H-069 rows were appended
            # in total across polls 3-5 (poll 3 + poll 5 retry).
            _e46_down[0] = False
            _poll_n[0] = 4
            w5, e5, _er5 = poll_once(mini_cfg, st)
            h69_rows = (_tmp / "h69.jsonl").read_text().splitlines()
            check("pending poll5 retry succeeds, no dup",
                  len(w5) == 0
                  and len(e5) == 1 and e5[0][0] == "H-069"
                  and e5[0][2] is None
                  and st["pending"] == []
                  and len(h69_rows) == 2,
                  f"wakes={len(w5)} pending={st['pending']} "
                  f"h69_rows={len(h69_rows)}")
    finally:
        globals()["get_orderbook"] = _orig_get
        globals()["LOG"] = BASE / "results" / "price_watch.jsonl"
        globals()["H69_FILE"] = BASE / "results" / "h69_race_seats.jsonl"
        globals()["EVALS"] = {"H-069": (eval_h069, H69_FILE),
                              "H-070": (eval_h070, H70_FILE),
                              "H-071": (eval_h071, H71_FILE)}
    # Config validation: unknown hypothesis and non-positive
    # wake_c must fail loudly at load.
    with tempfile.TemporaryDirectory() as _tmpd2:
        _tmp2 = Path(_tmpd2)
        _bad = dict(load_config(CONFIG_DEFAULT))
        _bad["legs"] = [dict(leg) for leg in _bad["legs"]]
        _bad["legs"][0] = dict(_bad["legs"][0],
                              hypotheses=["H-999"])
        _bad_path = _tmp2 / "bad.json"
        _bad_path.write_text(json.dumps(_bad))
        try:
            load_config(_bad_path)
            check("config rejects unknown hypothesis", False)
        except SystemExit as e:
            check("config rejects unknown hypothesis", True, str(e)[:60])
        _bad2 = dict(load_config(CONFIG_DEFAULT))
        _bad2["legs"] = [dict(leg) for leg in _bad2["legs"]]
        _bad2["legs"][0] = dict(_bad2["legs"][0], wake_c=0.0)
        _bad2_path = _tmp2 / "bad2.json"
        _bad2_path.write_text(json.dumps(_bad2))
        try:
            load_config(_bad2_path)
            check("config rejects non-positive wake_c", False)
        except SystemExit as e:
            check("config rejects non-positive wake_c", True, str(e)[:60])
    # H-071 beta on a synthetic Dec move: Dec +10c, Jan +2c ->
    # beta 0.2 -> confirm (back leg lags).
    books71 = {"KXFEDDECISION-26DEC-H25": _book(76.0, 77.0),
               "KXFEDDECISION-27JAN-H25": _book(25.0, 26.0),
               "KXFEDDECISION-27MAR-H25": _book(50.0, 51.0)}
    row71 = eval_h071(books71, {"dec_h25_c": 66.5, "jan_h25_c": 23.5,
                                "mar_h25_c": 48.5})
    check("H-071 beta confirm",
          row71["beta_jan_on_dec"] == 0.2
          and row71["signal"] == "confirm",
          f"beta={row71['beta_jan_on_dec']} d_dec={row71['d_dec_c']}")
    # Config loads and has the full watchlist.
    cfg = load_config(CONFIG_DEFAULT)
    tickers = [leg["ticker"] for leg in cfg["legs"]]
    check("config watchlist", len(tickers) == 15
          and len(set(tickers)) == 15
          and "SENATEMS-26-R" in tickers
          and "KXFEDDECISION-27JAN-H25" in tickers,
          f"{len(tickers)} unique tickers")
    return ok


def cmd_loop(a):
    """Hibernation loop: poll, wake on moves, heartbeat, sleep.

    Fail-closed: a poll-level failure (429, egress down, network)
    backs off and retries; a single poll's exception never kills
    the loop. The kill switch hibernates the loop (skip reads, keep
    looping) so removing it resumes watching without a restart.
    No prod read ever happens without a VERIFIED egress route:
    egress_ok is False at startup, after any RuntimeError, and
    while the kill switch is present; it is set True only by a
    successful ensure_egress() call, and every poll waits for it.
    """
    cfg = load_config(a.config)
    interval = a.interval or cfg.get("interval_s", DEFAULT_INTERVAL_S)
    heartbeat_s = (a.heartbeat_min
                   or cfg.get("heartbeat_min", DEFAULT_HEARTBEAT_MIN)) * 60
    if interval <= 0 or heartbeat_s <= 0:
        raise SystemExit(
            f"interval ({interval}s) and heartbeat "
            f"({heartbeat_s // 60}min) must be positive")
    state = load_state()
    backoff = BACKOFF_START_S
    egress_ok = False
    print(f"price_watch loop starting: {len(cfg['legs'])} legs, "
          f"interval {interval}s, heartbeat {heartbeat_s // 60}min")

    def wait_for_egress():
        """Block until the CA egress route is verified (or the
        kill switch appears). Retries with backoff; a VM
        replacement wipes /etc and egress_ensure.sh reinstalls
        it -- the retry IS the self-heal. Returns True when the
        route is verified, False when the kill switch appeared
        (the caller hibernates instead of polling)."""
        nonlocal backoff
        while not ensure_egress():
            log_row({"event": "egress_down",
                     "detail": "egress_ensure.sh failed; "
                               f"retrying in {backoff}s"})
            print(f"egress down; retrying in {backoff}s")
            time.sleep(backoff)
            backoff = min(BACKOFF_CAP_S, backoff * 2)
            if KILL_SWITCH.exists():
                return False
        backoff = BACKOFF_START_S
        return True

    polls = 0
    while True:
        if a.max_polls is not None and polls >= a.max_polls:
            print(f"max_polls {a.max_polls} reached; exiting")
            return 0
        t0 = time.time()
        if KILL_SWITCH.exists():
            if not state.get("kill_logged"):
                log_row({"event": "kill_switch",
                         "detail": "kill switch present; hibernating "
                                   "(reads skipped, loop alive)"})
                state["kill_logged"] = True
                save_state(state)
            print("kill switch present, hibernating")
            # Egress must be re-verified when the switch clears
            # (it may have been down the whole time).
            egress_ok = False
            time.sleep(interval)
            continue
        if state.get("kill_logged"):
            log_row({"event": "kill_switch_cleared",
                     "detail": "kill switch removed; resuming reads"})
            state["kill_logged"] = False
            # Persist before wait_for_egress(): if the service is
            # restarted while waiting on a down tunnel, the
            # cleared flag must survive (else a duplicate
            # kill_switch_cleared row is logged on startup).
            save_state(state)
        # No prod read without a verified egress route. This
        # covers startup, kill-switch clearance, and recovery
        # from a RuntimeError -- all three set egress_ok False.
        if not egress_ok:
            egress_ok = wait_for_egress()
            if not egress_ok:
                continue
        # polls counts actual polls, not hibernation ticks.
        polls += 1
        state["polls"] = state.get("polls", 0) + 1
        try:
            wakes, evals, errors = poll_once(cfg, state)
            backoff = BACKOFF_START_S
            n_ok = len(cfg["legs"]) - len(state.get("uncomputable") or [])
            print(f"poll {polls}: {n_ok}/{len(cfg['legs'])} quotable, "
                  f"{len(wakes)} wake(s), {len(evals)} eval(s)"
                  + (f", errors: {errors}" if errors else ""))
        except Kalshi429 as e:
            log_row({"event": "rate_limited", "detail": str(e)[:200],
                     "backoff_s": backoff})
            print(f"poll {polls}: Kalshi 429; backing off {backoff}s")
            time.sleep(backoff)
            backoff = min(BACKOFF_CAP_S, backoff * 2)
            save_state(state)
            continue
        except RuntimeError as e:
            # Poll-level failure (egress died mid-poll, network):
            # the route is unverified until wait_for_egress()
            # succeeds again -- the next poll does NOT read
            # until then.
            log_row({"event": "poll_error", "detail": str(e)[:200],
                     "backoff_s": backoff})
            print(f"poll {polls}: error {e}; egress re-check + "
                  f"backoff {backoff}s")
            egress_ok = False
            time.sleep(backoff)
            backoff = min(BACKOFF_CAP_S, backoff * 2)
            save_state(state)
            continue
        except Exception as e:
            # Safety net: an unexpected exception (a bug, a bad
            # payload shape, a state-file error) must never kill
            # the loop. Log it, back off, and continue -- the
            # next poll retries with fresh state.
            log_row({"event": "unexpected_error",
                     "detail": f"{type(e).__name__}: {e}"[:200],
                     "backoff_s": backoff})
            print(f"poll {polls}: unexpected {type(e).__name__}: "
                  f"{e}; backing off {backoff}s")
            time.sleep(backoff)
            backoff = min(BACKOFF_CAP_S, backoff * 2)
            save_state(state)
            continue
        save_state(state)
        # Heartbeat: one row every heartbeat_min, not per poll.
        now = time.time()
        last_hb = state.get("last_heartbeat_ts")
        hb_due = (last_hb is None
                  or now - _ts_to_epoch(last_hb) >= heartbeat_s)
        if hb_due:
            log_row({"event": "heartbeat", "polls": state["polls"],
                     "quotable_legs": len(cfg["legs"]) - len(
                         state.get("uncomputable") or []),
                     "total_legs": len(cfg["legs"])})
            state["last_heartbeat_ts"] = (
                datetime.now(timezone.utc).isoformat())
            save_state(state)
        # Exit promptly when the poll budget is spent -- do not
        # sleep a full interval first.
        if a.max_polls is not None and polls >= a.max_polls:
            print(f"max_polls {a.max_polls} reached; exiting")
            return 0
        elapsed = time.time() - t0
        time.sleep(max(0, interval - elapsed))
    return 0


def _ts_to_epoch(ts):
    """ISO timestamp -> epoch seconds (heartbeat math)."""
    try:
        return datetime.fromisoformat(ts).timestamp()
    except Exception:
        return 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=str(CONFIG_DEFAULT))
    ap.add_argument("--loop", action="store_true",
                    help="hibernation loop (service mode)")
    ap.add_argument("--once", action="store_true",
                    help="one poll + force-evaluate all hypotheses, "
                         "then exit")
    ap.add_argument("--selftest", action="store_true",
                    help="pure-function tests, no network")
    ap.add_argument("--interval", type=int, default=None,
                    help="poll interval seconds (default: config)")
    ap.add_argument("--heartbeat-min", type=int, default=None,
                    help="heartbeat cadence minutes (default: config)")
    ap.add_argument("--max-polls", type=int, default=None)
    a = ap.parse_args()

    if a.selftest:
        return 0 if selftest() else 1
    if a.once:
        cfg = load_config(a.config)
        if KILL_SWITCH.exists():
            print("kill switch present; --once aborts (no reads)")
            return 0
        if not ensure_egress():
            print("egress down; --once aborts (no reads)")
            return 1
        # --once reads the books directly (NOT poll_once): it is a
        # check mode, so it must not log WAKE/uncomputable rows to
        # the watcher log, must not touch the loop's state, and
        # must not double-append rows for a hypothesis that a poll
        # would also have evaluated. One read, then force-evaluate
        # all three hypotheses on those books.
        try:
            books, errors = read_books(cfg)
        except Kalshi429 as e:
            print(f"--once: Kalshi 429 ({e}); aborting")
            return 1
        except RuntimeError as e:
            # A total network/client failure is an error, not a
            # successful empty read.
            print(f"--once: {e}; aborting")
            return 1
        evals = []
        for hyp in ("H-069", "H-070", "H-071"):
            ev = evaluate_hyp(hyp, books, cfg["baselines"],
                              cfg.get("confirm_bar_c", DEFAULT_CONFIRM_C))
            evals.append(ev)
            if ev[2] is None:
                print(f"{hyp}: {json.dumps(ev[1])}")
            else:
                print(f"{hyp}: UNCOMPUTABLE ({ev[2]})")
        print(f"--once: {len(books)}/{len(cfg['legs'])} quotable, "
              f"{len(evals)} eval(s), errors: {errors}")
        return 0
    if a.loop:
        return cmd_loop(a)
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Shared morning / watch-cycle snapshot (quick win 2026-10-28).

Problem it fixes: the Senate seats ladder, House seats buckets, House
and Senate control markets, World Series legs, and Fed decision legs
were each fetched separately by half a dozen panel scripts in one
morning, plus the 2h watch and the daily scan, through the same
flaky egress tunnel, at slightly different timestamps. Panels then
disagreed about the same book at the same hour.

This script fetches each Kalshi book ONCE per cycle and writes one
JSON file that every panel derives from:

  results/snapshot-<UTC ts>.json   (timestamped run file)
  results/snapshot_latest.json     (same content, stable path)

Panels must read snapshot_latest.json (or the timestamped file for
the cycle they belong to) instead of re-fetching these books. A
panel that still needs a book outside this list, or a Polymarket
side, fetches only that missing piece, and says so in its note.

Scope (v1, Kalshi only): Senate seats ladder, House seats buckets,
Senate/House control, World Series winner legs, Fed decision legs.
Weather ladders are NOT in v1: their event tickers rotate daily and
their panels already share h4_weather_read.py; adding them here
without a verified daily-event listing would invent tickers.

Orderbook parse (same as spr003_fomc_snapshot.py, the documented
correct parse): get_orderbook returns orderbook_fp with yes_dollars
and no_dollars as YES/NO BID lists sorted ascending, so the best
bid is the LAST element, and YES ask = 1 - best NO bid. Any other
parse (first element as best, yes/no lists as asks) is wrong and
shows up as 20c+ spreads on 1-2c books.

FedWatch failure cache (quick win 2026-10-28): this script is the
ONE place that attempts the CME FedWatch pull per cycle. It reads
results/fedwatch_status.json first. If that file shows 3 or more
consecutive failures and the last failure is under 24h old, the
pull is SKIPPED and the snapshot records skipped_cached_failure
with the last good settle in clearly labeled last_good_* fields
(never as the current meetings dict), instead of every panel
script retrying a known-broken scrape and writing "failed again"
into the ledger. A successful pull resets the failure count to 0
and stores its meetings as the new last good settle. A failed
pull increments it and records the error (message only, no stack
trace dump). Panels must check fedwatch_status.json / the
snapshot's fedwatch section before calling fedwatch_pull.py
themselves; a cached failure is a skip, not a retry.

Fail-soft: a single ticker or event failing (missing book, egress
blip, 403) records {"error": ...} for that ticker and does NOT
abort the snapshot. A snapshot with errors is still written, with
the errors listed at top level, so panels can see what is stale
instead of silently using yesterday's numbers.

Read-only. No orders, no keys touched, no journal writes.
Usage:
  ../.venv/bin/python shared_snapshot.py
  ../.venv/bin/python shared_snapshot.py --no-fedwatch   (skip the FedWatch attempt entirely)
"""
import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from live_trade import client  # noqa: E402

RESULTS = Path(__file__).resolve().parent / "results"
STATUS_PATH = RESULTS / "fedwatch_status.json"
MEETINGS = ("2026-10-28", "2026-12-09")

# Flat lists on purpose (Argon ponytail review 2026-10-28): one
# canonical full snapshot per cycle, no partial-snapshot mode, so
# snapshot_latest.json can never be clobbered by a subset run.
DIRECT_TICKERS = (
    "CONTROLS-2026-D", "CONTROLS-2026-R",
    "CONTROLH-2026-D", "CONTROLH-2026-R",
    *("RSENATESEATS-27-%s" % s for s in
      ["B45"] + ["E%d" % k for k in range(45, 58)] + ["A57"]),
)
EVENTS = ("KXRHOUSESEATS-27", "KXMLB-26",
          "KXFEDDECISION-26OCT", "KXFEDDECISION-26DEC")


def atomic_write(path, text):
    """Write via tmp + os.replace so concurrent readers never see a
    truncated file (Argon BLOCKER 2026-10-28)."""
    tmp = path.with_name("%s.%d.tmp" % (path.name, os.getpid()))
    tmp.write_text(text)
    os.replace(tmp, path)


def top_of_book(c, ticker):
    """Executable top of book in cents. See module docstring for parse.

    Deliberately kept separate from spr003_fomc_snapshot.top_of_book
    (Argon ponytail note, judgment call): spr003 emits top-5 depth
    per leg, this snapshot emits top-of-book only. Both implement
    the same orderbook_fp parse documented in the module docstring;
    a parse change must change both. A response without an
    orderbook_fp key is an error, not an empty book.
    """
    out = {"yes_bid_c": None, "yes_bid_sz": None,
           "yes_ask_c": None, "yes_ask_sz": None,
           "mid_c": None, "spread_c": None}
    resp = c.get_orderbook(ticker)
    if not isinstance(resp, dict) or "orderbook_fp" not in resp:
        raise ValueError("get_orderbook response has no orderbook_fp key")
    ob = resp.get("orderbook_fp") or {}
    yd = ob.get("yes_dollars") or []
    nd = ob.get("no_dollars") or []
    if yd:
        out["yes_bid_c"] = round(float(yd[-1][0]) * 100, 2)
        out["yes_bid_sz"] = float(yd[-1][1])
    if nd:
        out["yes_ask_c"] = round((1 - float(nd[-1][0])) * 100, 2)
        out["yes_ask_sz"] = float(nd[-1][1])
    if out["yes_bid_c"] is not None and out["yes_ask_c"] is not None:
        out["mid_c"] = round((out["yes_bid_c"] + out["yes_ask_c"]) / 2, 2)
        out["spread_c"] = round(out["yes_ask_c"] - out["yes_bid_c"], 2)
    return out


def read_ticker(c, ticker, books, errors):
    try:
        books[ticker] = top_of_book(c, ticker)
        time.sleep(0.05)  # do not burst the prod API
    except Exception as e:  # fail-soft, per module docstring
        books[ticker] = {"error": str(e)[:200]}
        errors.append(ticker)


def read_event(c, event, books, errors):
    try:
        resp = c.list_markets(event_ticker=event, limit=200)
        markets = resp.get("markets") or []
        if not markets:
            # Kalshi returns HTTP 200 with [] for a missing/expired
            # event; that is a missing event, not an empty book.
            errors.append("%s:list:empty" % event)
            return
        for m in markets:
            read_ticker(c, m["ticker"], books, errors)
    except Exception as e:
        errors.append("%s:list:%s" % (event, str(e)[:200]))


def _write_status(new_status):
    RESULTS.mkdir(exist_ok=True)
    atomic_write(STATUS_PATH, json.dumps(new_status, indent=1))


def fedwatch_section(skip):
    """One FedWatch attempt per cycle, gated by the failure cache.

    The last good settle is reported ONLY as last_good_meetings /
    last_good_trade_date, clearly labeled stale, never as the
    current meetings dict: consumers must not mistake a cached
    settle for a fresh one.
    """
    section = {"status": None, "meetings": {}, "errors": {},
               "trade_date": None, "skipped_cached_failure": False,
               "last_good_meetings": {}, "last_good_trade_date": None}
    try:
        status = json.loads(STATUS_PATH.read_text())
    except Exception:
        status = {"consecutive_failures": 0, "last_failure_ts": None,
                  "last_good_trade_date": None, "last_good_meetings": {}}
    section["last_good_meetings"] = status.get("last_good_meetings") or {}
    section["last_good_trade_date"] = status.get("last_good_trade_date")
    if skip:
        section["status"] = "skipped_flag"
        return section
    if status.get("consecutive_failures", 0) >= 3 and status.get("last_failure_ts"):
        try:
            last = datetime.fromisoformat(status["last_failure_ts"])
            age_h = (datetime.now(timezone.utc) - last).total_seconds() / 3600
        except Exception:
            age_h = 999
        if age_h < 24:
            section["status"] = "skipped_cached_failure"
            section["skipped_cached_failure"] = True
            # trade_date stays None here: the cached settle lives
            # only in last_good_trade_date, never as current data.
            section["errors"]["cached"] = (
                "%d consecutive failures, last %s (%.1fh ago); "
                "no new CME attempt this cycle"
                % (status["consecutive_failures"],
                   status["last_failure_ts"], age_h))
            return section
    # One attempt, per-meeting isolation (same shape as spr003).
    try:
        from cme_fedwatch import get_probabilities
    except Exception as e:
        section["status"] = "import_failed"
        section["errors"]["import"] = str(e)[:200]
        # An import failure is a failure for cache purposes too;
        # otherwise it would be retried every cycle forever.
        _write_status({"consecutive_failures":
                       status.get("consecutive_failures", 0) + 1,
                       "last_failure_ts":
                       datetime.now(timezone.utc).isoformat(),
                       "last_good_trade_date":
                       status.get("last_good_trade_date"),
                       "last_good_meetings":
                       status.get("last_good_meetings") or {}})
        return section
    failures = 0
    for date in MEETINGS:
        try:
            probs = get_probabilities(date)
            section["meetings"][date] = probs
            if probs.get("trade_date"):
                section["trade_date"] = probs["trade_date"]
        except Exception as e:
            failures += 1
            section["errors"][date] = str(e)[:200]
    if failures == 0:
        section["status"] = "ok"
        _write_status({"consecutive_failures": 0, "last_failure_ts": None,
                       "last_good_trade_date": section["trade_date"],
                       "last_good_meetings": section["meetings"]})
    else:
        # A partial meeting set is not a settle: clear the current
        # fields so no consumer mistakes it for a complete one.
        section["meetings"] = {}
        section["trade_date"] = None
        section["status"] = "failed"
        _write_status({"consecutive_failures":
                       status.get("consecutive_failures", 0) + 1,
                       "last_failure_ts":
                       datetime.now(timezone.utc).isoformat(),
                       "last_good_trade_date":
                       status.get("last_good_trade_date"),
                       "last_good_meetings":
                       status.get("last_good_meetings") or {}})
    return section


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-fedwatch", action="store_true",
                    help="skip the FedWatch attempt this cycle "
                         "(watch cycles use this; the morning scan does not)")
    args = ap.parse_args()
    started = datetime.now(timezone.utc)

    c = client()
    books, errors = {}, []
    for t in DIRECT_TICKERS:
        read_ticker(c, t, books, errors)
    for ev in EVENTS:
        read_event(c, ev, books, errors)

    fw = fedwatch_section(args.no_fedwatch)
    snap = {"started_ts_utc": started.isoformat(),
            "finished_ts_utc": datetime.now(timezone.utc).isoformat(),
            "books": books, "errors": errors, "fedwatch": fw}
    payload = json.dumps(snap, indent=1)
    RESULTS.mkdir(exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    atomic_write(RESULTS / ("snapshot-%s.json" % ts), payload)
    atomic_write(RESULTS / "snapshot_latest.json", payload)
    print("snapshot: %d books, %d errors, fedwatch=%s"
          % (len(books), len(errors), snap["fedwatch"]["status"]))
    if errors:
        print("errors: %s" % ", ".join(errors[:10]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

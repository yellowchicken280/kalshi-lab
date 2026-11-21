#!/usr/bin/env python3
"""H-105 early-morning read — the entry-window owner for the weather-whiplash trade leg.

H-105 (TESTING, trade-track, verdict Dec 18, 2026): on qualifying unstable
city-days (|ΔF| >= 3°F in the 5:00 AM ET NWS forecast vs the prior-day
forecast), BUY NO on the modal 2°F bracket at the morning poll if NO ask
<= 64c and spread <= 5c, ~10 contracts, hold to settlement. The entry
window is 08:30-09:30 ET — BEFORE the daily hypothesis job's 11:46 ET
morning read — so this script, run by a 05:45 PT cron, owns the read.

For each of the 4 stations (NYC/CHI/MIA/LAX) this script:
  1. pulls the NWS 7-day forecast (api.weather.gov, keyless, S-064 client
     pattern) and computes ΔF vs the prior-day forecast FOR THE SAME
     TARGET DATE, from results/h105_nws_forecasts.jsonl (each run stores
     its own 7-day map). The baseline is the PRIOR MORNING's pull — no
     current job captures the entry's "D-1 afternoon" issuance, so the
     delta_source field names the store the baseline came from
     ("stored_forecast"); the forecast row's ts / nws_generated_at
     identifies the exact issuance (05:45 PT pull, midday seed, or
     --force rerun). The match is EXACT-DATE only: if the prior date's
     stored forecast is missing (a missed run), the station ERRORS
     unscored — an older forecast is never silently substituted, and
     there is no fallback to any other panel (a day-over-day baseline
     is not a revision);
  2. flags qualifying days (|ΔF| >= 3°F);
  3. reads the modal 2°F bracket (highest-midprice interior bucket) on the
     KXHIGH* ladder — YES bid / NO ask / spread — in the entry window;
  4. appends one row per run to results/h105_whiplash_sigma.jsonl in the
     SAME panel format as the day-0 row (same top-level keys; the
     qualifying_unstable_days entries carry the same sub-schema plus the
     modal-bracket price fields the day-0 note says capture starts with
     this read), plus a per-station "stations" array (calm days are scored
     too — the verdict compares unstable vs calm hit rates) and cumulative
     scored counts. A rerun for the same date SUPERSEDES the day's
     morning-poll row (replace, not a second row) so counts never
     double-count; rows with a different "read" value (e.g. settlement
     scoring appended later by the hypothesis job) are never superseded
     or counted by this script;
  5. prints a one-line verdict per station (QUALIFYING + price, or not
     qualifying, or ERROR).

PAPER ONLY. This script READS books; it places NO orders. It uses the
keyless public Kalshi endpoints exactly like h4_weather_read.py (no keys,
no signed client, no order path). KXHIGH reads pass on the direct path
(verified 2026-11-21: GET /markets + /orderbook return 200); if a read
403s, the station errors out and the 403 is reported exactly — never
worked around by changing categories or keys.

Book parse (2026-10-19 orderbook_fp lesson, same as h4_weather_read.py):
yes/no arrays are BIDS ascending, best bid = max price. The NO side is
the complement of the YES side: NO bid = 1 - YES ask, and to BUY NO you
lift the resting YES bid, so NO ask = 100 - YES bid (cents). The spread
is the YES spread (YES ask - YES bid), identical on the NO side. Prices
are parsed with Decimal and converted to INTEGER cents at parse time, so
float dust cannot move a tick or a gate (Kalshi prices are 1c ticks).

Completeness discipline (same as h4_weather_read.py): a leg with a live
one-sided quote, a fetch error, or an interior zero-bid/empty book
ABORTS that station's read — dropping it would fabricate the modal pick
and the ladder mean. The station is written with an error flag and null
prices, and is NOT scored. An empty tail is survivable (bounded mass);
a zero-bid wing is priced zero. The modal pick additionally requires the
ladder's total probability mass to cover [0.85, 1.35]: if mass is missing
or stale, the max-mid leg may not be the true mode, so the station
aborts instead of scoring a possibly-wrong modal bracket. (mu_kalshi
keeps h4's stricter gate — >= 4 two-sided legs, <= 1 empty — and is
None when that gate fails; a None mu does NOT abort the modal pick, since
the modal quote is a single leg's market price, not a fitted mean. On
2026-11-21 NYC's 6-leg ladder had only 3 two-sided legs, mu None, and a
sound 2c-wide modal quote — discarding it would starve the test.)

Window guard: outside 08:30-09:30 ET the script refuses to write a panel
row (a poll at the wrong time would contaminate the test) unless
--force is passed for a manual rerun. A rerun supersedes the day's
morning-poll row. Exit codes: 0 = all 4 stations scored; 2 = window-guard
refusal or dry-run failure (nothing written); 3 = partial station errors
(row written with error flags — commit it anyway, the forecast store in
it is tomorrow's baseline).

Usage:
  python h105_morning_read.py            # live morning read (in-window)
  python h105_morning_read.py --force    # live read outside the window
  python h105_morning_read.py --dry-run  # replay the Nov 20 day-0 data
                                           # from the H-100 panel; no live
                                           # orderbook read, nothing written
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
# Station table + endpoints shared with h4_weather_read.py (one source of
# truth for NYC/CHI/LAX; MIA added here — h4 predates the 4-station set).
# leg_quote is NOT shared: h4's leg_mid returns a mid only, and this script
# needs yes_bid / no_ask / spread per leg — forked deliberately, same
# status vocabulary and thresholds as leg_mid.
from h4_weather_read import parse_leg, KALSHI, NWS  # noqa: E402
from h4_weather_read import CITIES as H4_CITIES  # noqa: E402

PANEL = ROOT / "results" / "h105_whiplash_sigma.jsonl"
FORECAST_STORE = ROOT / "results" / "h105_nws_forecasts.jsonl"
H100_PANEL = ROOT / "results" / "h100_nws_temp_lag.jsonl"

QUALIFY_MIN_F = 3.0
GATE_NO_ASK_MAX_C = 64  # BUY NO iff NO ask <= 64c (<=> YES bid >= 36c)
GATE_SPREAD_MAX_C = 5
MIN_TWO_SIDED = 4
TOTAL_LO, TOTAL_HI = 0.85, 1.35

WINDOW_START_ET = (8, 30)
WINDOW_END_ET = (9, 30)

CITIES = {k: dict(H4_CITIES[k]) for k in ("NYC", "CHI", "LAX")}
CITIES["MIA"] = {"series": "KXHIGHMIA", "lat": 25.7959, "lon": -80.2870,
                 "tz": "America/New_York",
                 "grid": "MFL/106,51"}  # Miami Intl, KMIA
# NWS gridpoint per station, resolved once via /points/{lat},{lon} and
# verified against the H-100 rows (2026-11-20/21). The lat/lon above are
# the settlement-station coords the grid was resolved from; the script
# fetches the gridpoints forecast directly (no /points call per run).
CITIES["NYC"]["grid"] = "OKX/34,45"
CITIES["CHI"]["grid"] = "LOT/72,69"
CITIES["LAX"]["grid"] = "LOX/148,41"


def get_json(url, timeout=30, attempts=3):
    # Own copy of h4_weather_read.get_json (not imported): this one closes
    # the response with `with`, and retries transient 5xx / network errors
    # (api.weather.gov sporadically 500/503s — one failed pull must not
    # forfeit both today's score and tomorrow's baseline).
    req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab/1.0"})
    last = None
    for i in range(attempts):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            last = e
            if e.code < 500 or i == attempts - 1:
                raise
        except urllib.error.URLError as e:
            last = e
            if i == attempts - 1:
                raise
        time.sleep(2 * (i + 1))
    raise last


def cents(dec):
    """Decimal dollar price -> integer cents (1c ticks; ROUND_HALF_UP)."""
    return int((dec * 100).to_integral_value(rounding=ROUND_HALF_UP))


def leg_quote(ticker):
    """Return (yes_bid_c, no_ask_c, mid_c, spread_c, status, note).

    Status vocabulary mirrors h4_weather_read.leg_mid exactly:
    "ok" (two-sided, spread 1-10c) | "zero-bid" (no YES bid, tight NO bid
    >= 0.90 -> priced zero) | "one-sided-live" (a live one-sided quote or
    a spread outside 1-10c — carries price info that cannot be fairly
    mid-priced) | "empty" (no quotes either side) | "fetch-error".
    no_ask_c is the TRUE NO ask (100 - YES bid: buying NO lifts the
    resting YES bid); mid_c / spread_c are the YES mid / YES spread
    (identical on the NO side by complementarity).
    """
    try:
        ob = get_json(f"{KALSHI}/markets/{ticker}/orderbook", timeout=30)
    except urllib.error.HTTPError as e:
        return None, None, None, None, "fetch-error", f"orderbook HTTP {e.code}"
    except Exception:
        return None, None, None, None, "fetch-error", "fetch error"
    if not isinstance(ob, dict) or ob.get("orderbook_fp") is None:
        return None, None, None, None, "fetch-error", "missing orderbook_fp"
    fp = ob["orderbook_fp"] or {}
    yes = [(Decimal(p), Decimal(c)) for p, c in (fp.get("yes_dollars") or [])
           if Decimal(c) > 0]
    no = [(Decimal(p), Decimal(c)) for p, c in (fp.get("no_dollars") or [])
          if Decimal(c) > 0]
    if not yes and not no:
        return None, None, None, None, "empty", "empty book both sides"
    if not yes:
        best_no_bid = max(p for p, _ in no)
        if best_no_bid < Decimal("0.90"):
            return None, None, None, None, "one-sided-live", (
                f"no YES levels but live no-bid {best_no_bid:.2f} "
                "(YES ask > 10c carries price info)")
        return None, None, None, None, "zero-bid", (
            f"zero YES bid / no-bid {best_no_bid:.2f}")
    if not no:
        return cents(max(p for p, _ in yes)), None, None, None, \
            "one-sided-live", "live YES bid, no NO levels"
    best_bid = max(p for p, _ in yes)
    best_no_bid = max(p for p, _ in no)
    # Kalshi prices are 1c ticks. A sub-penny tick cannot be priced in
    # integer cents without silently rounding at the gate boundary, so it
    # aborts the leg instead of rounding.
    if (best_bid * 100) % 1 != 0 or ((Decimal(1) - best_no_bid) * 100) % 1 != 0:
        return None, None, None, None, "fetch-error", (
            f"non-1c tick (YES bid {best_bid} / NO bid {best_no_bid})")
    yes_bid_c = cents(best_bid)
    yes_ask_c = cents(Decimal(1) - best_no_bid)
    spread_c = yes_ask_c - yes_bid_c
    if not (1 <= spread_c <= 10):
        return yes_bid_c, 100 - yes_bid_c, None, spread_c, \
            "one-sided-live", (
                f"spread {spread_c}c outside 1-10c (YES bid {yes_bid_c}c / "
                f"YES ask {yes_ask_c}c) carries price info")
    mid_c = round((yes_bid_c + yes_ask_c) / 2, 2)
    return yes_bid_c, 100 - yes_bid_c, mid_c, spread_c, "ok", "ok"


def nws_forecast_highs(grid):
    """Daytime forecast highs {date_iso: high_f} + timestamps, S-064 pattern.

    Fetches the gridpoints forecast directly (grid IDs are fixed geography,
    stored in CITIES). Returns (generated_at, update_time, highs):
    generatedAt is the payload render time; updateTime is when the WFO
    last updated the forecast grid — both are stored per run so a later
    audit can tell a genuinely unchanged forecast from a stale cached grid.
    """
    fc = get_json(f"{NWS}/gridpoints/{grid}/forecast", timeout=30)
    fprops = fc["properties"]
    highs = {}
    for p in fprops["periods"]:
        if p.get("isDaytime"):
            highs[p["startTime"][:10]] = int(p["temperature"])
    return fprops.get("generatedAt"), fprops.get("updateTime"), highs


def prior_day_forecast(station, prev_date_iso, target_date_iso):
    """Prior-day forecast high for target_date_iso at station, or (None, None).

    EXACT-DATE match only: the stored forecast row whose date IS the prior
    date (its 7-day map holds the target date). An older forecast is never
    silently substituted — a missed day is an error, not a walk-back to a
    2-6-day-old issuance. There is deliberately NO fallback to any other
    panel: a day-over-day baseline is not a forecast revision, and scoring
    one as qualifying would fabricate unstable days.
    """
    if FORECAST_STORE.exists():
        for line in reversed(FORECAST_STORE.read_text().splitlines()):
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("station") != station or r.get("date") != prev_date_iso:
                continue
            highs = r.get("forecast_highs") or {}
            if target_date_iso in highs:
                return highs[target_date_iso], "stored_forecast"
    return None, None


def read_station(name, cfg, target_date, now_utc):
    """One station's morning read for target_date (an ET date).

    Returns (station_row, forecast_row). The event date is the single ET
    target date for all four stations (at 08:45 ET they share the calendar
    date); a city whose local date differs errors rather than splitting
    the row across dates.
    """
    date_iso = target_date.isoformat()
    prev_date_iso = (target_date - timedelta(days=1)).isoformat()
    date_tag = target_date.strftime("%y%b%d").upper()
    event = f"{cfg['series']}-{date_tag}"
    row = {"station": name, "event": event, "f_nws_d0": None,
           "f_nws_dminus1": None, "delta_f": None, "delta_source": None,
           "qualifying": False, "modal_ticker": None, "modal_center_f": None,
           "yes_bid_c": None, "no_ask_c": None, "spread_c": None,
           "price_gate_met": None, "gate_met": None, "mu_kalshi": None,
           "error": None}
    local = now_utc.astimezone(ZoneInfo(cfg["tz"]))
    if local.date() != target_date:
        row["error"] = (f"date mismatch: {cfg['tz']} local date "
                        f"{local.date()} != ET target {target_date}")
        return row, None
    # --- NWS forecast + revision ---
    try:
        generated_at, update_time, highs = nws_forecast_highs(cfg["grid"])
    except Exception as e:
        row["error"] = f"nws fetch: {type(e).__name__}: {e}"
        return row, None
    if date_iso not in highs:
        row["error"] = f"nws fetch: no daytime period for {date_iso}"
        return row, None
    f_d0 = highs[date_iso]
    f_dminus1, delta_source = prior_day_forecast(name, prev_date_iso,
                                                 date_iso)
    forecast_row = {"date": date_iso, "ts": now_utc.isoformat(),
                    "station": name, "grid": cfg["grid"],
                    "nws_generated_at": generated_at,
                    "nws_update_time": update_time,
                    "forecast_highs": highs}
    row.update({"f_nws_d0": f_d0, "f_nws_dminus1": f_dminus1,
                "delta_source": delta_source})
    if f_dminus1 is None:
        row["error"] = ("no prior-day forecast for "
                        f"{prev_date_iso} (no stored forecast row)")
        return row, forecast_row
    delta = f_d0 - f_dminus1
    row.update({"delta_f": delta, "qualifying": abs(delta) >= QUALIFY_MIN_F})
    # --- Kalshi ladder: classify legs, fit mu, pick the modal bracket ---
    try:
        mk = get_json(
            f"{KALSHI}/markets?event_ticker={event}&limit=200&status=open",
            timeout=30).get("markets") or []
    except urllib.error.HTTPError as e:
        row["error"] = f"market list HTTP {e.code}"
        return row, forecast_row
    except Exception as e:
        row["error"] = f"market list fetch: {type(e).__name__}"
        return row, forecast_row
    legs = [(m["ticker"], m.get("title", ""))
            for m in mk if m.get("event_ticker") == event]
    if not legs:
        row["error"] = "event not listed"
        return row, forecast_row
    classified = []
    for ticker, title in legs:
        yb, na, mid, spread, status, note = leg_quote(ticker)
        center, is_tail = parse_leg(ticker, title)
        if status in ("fetch-error", "one-sided-live") or center is None:
            row["error"] = (f"aborted: leg {ticker} status={status} "
                            f"center={center} note={note}")
            return row, forecast_row
        classified.append((ticker, center, is_tail, yb, na, mid, spread, status))
    # Range bounds are INTERIOR "ok" legs only: a quotable tail's synthetic
    # center (lo-1 / hi+1) must not make an interior hole look like a wing.
    ok_centers = [c for _, c, t, _, _, _, _, s in classified
                  if s == "ok" and not t]
    lo_ok = min(ok_centers) if ok_centers else None
    hi_ok = max(ok_centers) if ok_centers else None
    probs, n_two, n_empty = [], 0, 0
    max_tail_mid = None
    for ticker, center, is_tail, yb, na, mid, spread, status in classified:
        if status == "zero-bid" and not is_tail:
            if lo_ok is None:
                row["error"] = "aborted: no quotable legs on the ladder"
                return row, forecast_row
            if not (center < lo_ok or center > hi_ok):
                row["error"] = (f"aborted: bucket {ticker} is zero-bid "
                                f"inside the quotable range [{lo_ok}, {hi_ok}]")
                return row, forecast_row
            probs.append((0.0, center))
            continue
        if status == "empty":
            if not is_tail:
                row["error"] = (f"aborted: interior leg {ticker} "
                                "has an empty book")
                return row, forecast_row
            n_empty += 1
            continue
        if status == "zero-bid":  # tail: priced zero
            probs.append((0.0, center))
            continue
        n_two += 1
        probs.append((mid / 100.0, center))
        if is_tail and (max_tail_mid is None or mid > max_tail_mid):
            max_tail_mid = mid
    total = sum(p for p, _ in probs)
    if not (TOTAL_LO <= total <= TOTAL_HI):
        row["error"] = (f"aborted: ladder total_prob {total:.3f} outside "
                        f"[{TOTAL_LO}, {TOTAL_HI}] — mass missing/stale, "
                        "modal pick unreliable")
        return row, forecast_row
    if n_two >= MIN_TWO_SIDED and n_empty <= 1:
        row["mu_kalshi"] = round(sum(p * c for p, c in probs) / total, 2)
    interior_ok = [c for c in classified if c[7] == "ok" and not c[2]]
    if not interior_ok:
        row["error"] = "no quotable interior bracket (modal pick failed)"
        return row, forecast_row
    # Highest mid wins; ties break on tighter spread, then lower center.
    ticker, center, _, yb, na, mid_c, spread_c, _ = max(
        interior_ok, key=lambda l: (l[5], -l[6], -l[1]))
    # Mode censored in the tail: if a tail leg's mid meets or beats the
    # best interior bracket, the distribution's mode sits outside the
    # listed interior brackets (D-1 listing, ~8°F span) — the interior
    # pick would be a wing, not the mode, and scoring it would fabricate
    # NO edge on unstable days. Unscored, not fudged.
    if max_tail_mid is not None and max_tail_mid >= mid_c:
        row["error"] = (f"mode censored in tail (tail mid {max_tail_mid}c "
                        f">= modal {mid_c}c)")
        return row, forecast_row
    price_gate = na <= GATE_NO_ASK_MAX_C and spread_c <= GATE_SPREAD_MAX_C
    row.update({"modal_ticker": ticker, "modal_center_f": center,
                "yes_bid_c": yb, "no_ask_c": na, "spread_c": spread_c,
                "price_gate_met": price_gate,
                "gate_met": bool(row["qualifying"]) and price_gate})
    return row, forecast_row


def panel_counts(exclude_date=None):
    """Cumulative (qualifying_scored, total_scored) from prior panel rows.

    Deduped by (date, station), last row wins — a superseding rerun never
    double-counts toward the 20 qualifying / 80 total verdict bar.
    Only morning-poll rows count: settlement rows (a different "read"
    value, appended later by the hypothesis job) are never counted.
    exclude_date skips one date (today, on a rerun — its first run is
    still in the file until append_replace drops it).
    """
    latest = {}
    if PANEL.exists():
        for line in PANEL.read_text().splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("date") == exclude_date:
                continue
            if not (r.get("read") or "").startswith("morning poll"):
                continue
            for s in r.get("stations") or []:
                latest[(r.get("date"), s.get("station"))] = s
    q = sum(1 for s in latest.values()
            if s.get("yes_bid_c") is not None and s.get("qualifying"))
    t = sum(1 for s in latest.values() if s.get("yes_bid_c") is not None)
    return q, t


def append_replace(path, new_rows, key_fn):
    """Append new_rows, dropping existing rows with the same key first.

    A rerun for the same date (panel, keyed on (date, read)) or the same
    (date, station) (forecast store) SUPERSEDES the earlier row instead
    of duplicating it. Atomic: write to a temp file, then os.replace(),
    so an interruption never truncates the cumulative history. Prior
    rows are kept byte-for-byte (never re-serialized), so the day-0
    panel row is never rewritten by a later run.
    """
    drop = {key_fn(n) for n in new_rows}
    kept_lines = []
    if path.exists():
        for line in path.read_text().splitlines():
            if not line.strip():
                continue
            if key_fn(json.loads(line)) not in drop:
                kept_lines.append(line)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w") as f:
        for line in kept_lines:
            f.write(line + "\n")
        for r in new_rows:
            f.write(json.dumps(r) + "\n")
    os.replace(tmp, path)


def verdict_line(s):
    if s.get("error"):
        return f"{s['station']} ERROR: {s['error']}"
    d = s["delta_f"]
    sign = "+" if d >= 0 else ""
    base = (f"{s['station']} ΔF={sign}{d}°F "
            f"(D-1 {s['f_nws_dminus1']} -> D0 {s['f_nws_d0']}, "
            f"{s['delta_source']}) modal {s['modal_ticker']} "
            f"YES bid {s['yes_bid_c']}c / NO ask {s['no_ask_c']}c "
            f"spread {s['spread_c']}c")
    if not s["qualifying"]:
        return base + " — NOT QUALIFYING"
    gate = "GATE MET (BUY NO candidate)" if s["gate_met"] else (
        "gate NOT met (NO ask > 64c or spread > 5c)")
    return base + f" — QUALIFYING, {gate}"


def dry_run():
    """Replay the Nov 20 day-0 data from the H-100 panel.

    No live orderbook read, nothing written. Checks the replay
    reproduces the day-0 qualifying set (NYC/CHI/MIA, not LAX).
    """
    if not H100_PANEL.exists():
        print("DRY-RUN FAILED: H-100 panel not found", file=sys.stderr)
        return 2
    day0 = {}
    for line in H100_PANEL.read_text().splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        if r.get("date") == "2026-11-20":
            day0[r["station"]] = r
    missing = [s for s in CITIES if s not in day0]
    if missing:
        print(f"DRY-RUN FAILED: no 2026-11-20 H-100 row for {missing}",
              file=sys.stderr)
        return 2
    stations = []
    for name in CITIES:
        r = day0[name]
        d = r["delta_f_f"]
        stations.append({
            "station": name, "event": r["event"],
            "f_nws_d0": r["f_nws_d0_f"], "f_nws_dminus1": r["f_nws_dminus1_f"],
            "delta_f": d, "delta_source": "h100_day0_replay",
            "qualifying": abs(d) >= QUALIFY_MIN_F,
            "modal_ticker": None, "modal_center_f": None,
            "yes_bid_c": None, "no_ask_c": None, "spread_c": None,
            "price_gate_met": None, "gate_met": None,
            "mu_kalshi": r.get("mu_kalshi_f"),
            "error": None,
            "note": "dry-run: no live orderbook read"})
    qualifying = sorted(s["station"] for s in stations if s["qualifying"])
    expected = ["CHI", "MIA", "NYC"]
    would_be = {
        "date": "2026-11-20", "ts": "dry-run (not written)",
        "run": "dry-run", "hypothesis": "H-105",
        "read": "day-0 replay (would-be row)",
        "stations": stations,
        "qualifying_unstable_days": [
            {"station": s["station"], "delta_f": s["delta_f"],
             "f_nws_d0": s["f_nws_d0"], "mu_kalshi": s["mu_kalshi"],
             "modal_ticker": None, "modal_center_f": None,
             "yes_bid_c": None, "no_ask_c": None, "spread_c": None,
             "gate_met": None}
            for s in stations if s["qualifying"]],
        "qualifying_days_scored": 0, "total_city_days_scored": 0,
        "note": ("DRY-RUN: replay of the Nov 20 day-0 identification; "
                 "modal-bracket prices not captured (no live orderbook "
                 "read); nothing written to the panel.")}
    for s in stations:
        d = s["delta_f"]
        sign = "+" if d >= 0 else ""
        qual = "QUALIFYING" if s["qualifying"] else "NOT QUALIFYING"
        print(f"{s['station']} ΔF={sign}{d}°F "
              f"(D-1 {s['f_nws_dminus1']} -> D0 {s['f_nws_d0']}, "
              f"h100_day0_replay) — {qual} "
              f"(dry-run: modal price not captured, no live orderbook read)")
    print(json.dumps(would_be))
    if qualifying != expected:
        print(f"DRY-RUN FAILED: qualifying {qualifying} != day-0 {expected}",
              file=sys.stderr)
        return 2
    print("DRY-RUN OK: day-0 replay matches "
          "(3 qualifying: CHI/MIA/NYC; LAX not qualifying)")
    return 0


def in_window(now_utc):
    et = now_utc.astimezone(ZoneInfo("America/New_York"))
    return (WINDOW_START_ET[0], WINDOW_START_ET[1], 0) <= \
        (et.hour, et.minute, et.second) <= \
        (WINDOW_END_ET[0], WINDOW_END_ET[1], 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true",
                    help="replay Nov 20 day-0 from the H-100 panel; no live reads, nothing written")
    ap.add_argument("--force", action="store_true",
                    help="run outside the 08:30-09:30 ET window (manual rerun only)")
    args = ap.parse_args()
    if args.dry_run:
        return dry_run()
    now_utc = datetime.now(timezone.utc)
    if not args.force and not in_window(now_utc):
        et = now_utc.astimezone(ZoneInfo("America/New_York"))
        print(f"REFUSED: outside the 08:30-09:30 ET entry window "
              f"(now {et.strftime('%H:%M')} ET) — rerun in-window or pass "
              f"--force for a manual rerun; nothing written",
              file=sys.stderr)
        return 2
    now_pt = now_utc.astimezone(ZoneInfo("America/Los_Angeles"))
    target_date = now_utc.astimezone(ZoneInfo("America/New_York")).date()
    date_iso = target_date.isoformat()
    run = f"morning-{now_pt.strftime('%H%M')}"
    stations, forecasts = [], []
    for name, cfg in CITIES.items():
        srow, frow = read_station(name, cfg, target_date, now_utc)
        stations.append(srow)
        if frow is not None:
            forecasts.append(frow)
        print(verdict_line(srow))
    q_prior, t_prior = panel_counts(exclude_date=date_iso)
    q_new = sum(1 for s in stations
                if s.get("qualifying") and s.get("yes_bid_c") is not None)
    t_new = sum(1 for s in stations if s.get("yes_bid_c") is not None)
    n_err = sum(1 for s in stations if s.get("error"))
    note = (f"H-105 morning read: {q_new} qualifying station(s) scored "
            f"today ({q_prior + q_new} of 20 needed); "
            f"{t_new} city-day(s) scored today "
            f"({t_prior + t_new} of 80 needed).")
    if n_err:
        note += (f" {n_err} station(s) errored (see stations[].error); "
                 "errored stations are NOT scored and are excluded from "
                 "qualifying_unstable_days.")
    row = {
        "date": date_iso, "ts": now_utc.isoformat(), "run": run,
        "hypothesis": "H-105",
        "read": "morning poll (08:30-09:30 ET window)",
        "stations": stations,
        "qualifying_unstable_days": [
            {"station": s["station"], "delta_f": s["delta_f"],
             "f_nws_d0": s["f_nws_d0"], "mu_kalshi": s["mu_kalshi"],
             "modal_ticker": s["modal_ticker"],
             "modal_center_f": s["modal_center_f"],
             "yes_bid_c": s["yes_bid_c"], "no_ask_c": s["no_ask_c"],
             "spread_c": s["spread_c"], "gate_met": s["gate_met"]}
            for s in stations
            if s.get("qualifying") and s.get("yes_bid_c") is not None],
        "qualifying_days_scored": q_prior + q_new,
        "total_city_days_scored": t_prior + t_new,
        "note": note,
    }
    append_replace(PANEL, [row],
                   key_fn=lambda r: (r.get("date"), r.get("read")))
    if forecasts:
        append_replace(FORECAST_STORE, forecasts,
                       key_fn=lambda r: (r.get("date"), r.get("station")))
    if n_err:
        print(f"{n_err} station(s) errored — row written with error flags, "
              f"not scored (exit 3: commit the row anyway — its forecast "
              f"store is tomorrow's baseline)", file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())

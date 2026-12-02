#!/usr/bin/env python3
"""h119_morning_read.py — 09:00 PT T+10m read for H-119 (modal-bracket fade).

(a) pulls the 16:51Z METARs (KLGA/KMIA :51, KMDW :53) + NWS hourly 16:00Z
    grids and computes R_mid = T_ASOS - T_NWS_hourly per station (the H-117
    construction); (b) on a cold trigger (R <= -2F) reads the modal bracket's
    NO ask from the Kalshi prod client at T+10m (NO ask = 100 - YES bid; the
    modal bracket is the bracket containing the NWS 16:00Z hourly temp,
    e.g. NWS 76F -> B75.5); (c) on a warm trigger (R >= +2F) reads the modal
    bracket's YES ask (YES ask = 100 - best NO bid) and the above-bracket's
    YES ask — the H-131 modal-YES and H-129 above-bracket constructions;
    (d) appends to results/h119_modal_fade.jsonl.

Shared helpers (fetch_asos_day, nws_hourly_temp_f, r_mid, modal_bracket,
morning_max_f, parse_1xxxx_f) are the H-117/H-100/H-113/H-121 code path —
the daily panel reads import them from here.

Run at ~09:00 PT (16:51Z METARs exist from 08:51 PT). A late run still
records the actual read time and flags how late vs the T+10m target it is.
Kalshi reads via live_trade.client() (PROD), paced >=2s; any HTTP 429 aborts
remaining Kalshi calls immediately. Never places orders.
"""
import csv
import io
import json
import math
import re
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
from live_trade import client as prod_client  # noqa: E402

ET = ZoneInfo("America/New_York")
PT = ZoneInfo("America/Los_Angeles")
NWS = "https://api.weather.gov"
IEM = "https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py"

# station -> (ASOS id, NWS grid, UTC offset hours in Nov, hourly METAR minute)
STATIONS = {
    "NYC": ("KLGA", "OKX/34,45", -5, 51),
    "CHI": ("KMDW", "LOT/72,69", -6, 53),
    "MIA": ("KMIA", "MFL/106,51", -5, 53),
    "LAX": ("KLAX", "LOX/148,41", -8, 53),
}
# H-119 trades NYC / MIA / CHI only (LAX is validation-only in H-117).
H119_STATIONS = ("NYC", "CHI", "MIA")
TRIGGER_F = -2.0
WARM_TRIGGER_F = 2.0
PACE_S = 2.0


def get_json(url, timeout=30, attempts=3):
    last = None
    for i in range(attempts):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab/1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode())
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(1.0 * (i + 1))
    raise RuntimeError(f"GET {url} failed after {attempts} attempts ({type(last).__name__}: {last})")


def fetch_asos_day(station, date_iso):
    """All ASOS obs (tmpf + raw METAR) for a UTC date. Returns a list of dicts
    with keys valid (datetime UTC), tmpf (float|None), metar (str)."""
    y, m, d = (int(x) for x in date_iso.split("-"))
    q = ("station=%s&data=tmpf&data=metar&year1=%d&month1=%d&day1=%d"
         "&year2=%d&month2=%d&day2=%d&tz=Etc%%2FUTC&format=onlycomma"
         "&latlon=no&elev=no&missing=empty&trace=empty&direct=no"
         "&report_type=3&report_type=4" % (station, y, m, d, y, m, d))
    req = urllib.request.Request(IEM + "?" + q, headers={"User-Agent": "kalshi-lab/1.0"})
    last = None
    for i in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                text = r.read().decode()
            break
        except Exception as e:  # noqa: BLE001 — retry/backoff mirrors get_json
            last = e
            time.sleep(1.0 * (i + 1))
    else:
        raise RuntimeError(f"GET {IEM} failed after 3 attempts ({type(last).__name__}: {last})")
    rows = []
    for row in csv.DictReader(io.StringIO(text)):
        valid = row.get("valid", "")
        try:
            dt = datetime.strptime(valid, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
        except ValueError:
            continue
        tmpf = row.get("tmpf", "")
        rows.append({"valid": dt, "tmpf": float(tmpf) if tmpf not in ("", "M") else None,
                     "metar": row.get("metar", "")})
    rows.sort(key=lambda r: r["valid"])
    return rows


def hourly_obs(rows, minute):
    """Hourly METARs only (the :51/:53 proxy used by H-100/H-121)."""
    return [r for r in rows if r["valid"].minute == minute and r["tmpf"] is not None]


def obs_at(rows, date_iso, hhmm_utc, minute=None):
    """The hourly METAR valid at HH:MM UTC on date_iso (hourly obs are issued
    at :51/:53 of the previous hour, so take the latest hourly obs at or
    before HH:MM). Falls back to any obs if no hourly obs exists."""
    y, mo, d = (int(x) for x in date_iso.split("-"))
    h, m = (int(x) for x in hhmm_utc.split(":"))
    target = datetime(y, mo, d, h, m, tzinfo=timezone.utc)
    pool = [r for r in rows if r["valid"] <= target and r["tmpf"] is not None]
    if minute is not None:
        hourly = [r for r in pool if r["valid"].minute == minute]
        if hourly:
            return hourly[-1]
    return pool[-1] if pool else None


def nws_hourly_temp_f(grid, date_iso, hour_utc=16):
    """NWS hourly-grid temperature (F) for the period starting hour_utc UTC."""
    fc = get_json(f"{NWS}/gridpoints/{grid}/forecast/hourly")
    for p in fc.get("properties", {}).get("periods", []):
        start = p.get("startTime", "")
        if start.startswith(f"{date_iso}T{hour_utc:02d}:00"):
            return p.get("temperature")
    return None


def modal_bracket(nws_temp_f):
    """Bracket containing the NWS hourly temp, e.g. 76F -> 'B75.5'."""
    return f"B{int(math.floor(nws_temp_f)) - 0.5:.1f}"


def below_bracket(modal):
    n = float(modal[1:]) - 1.0
    return f"B{n:.1f}"


def above_bracket(modal):
    n = float(modal[1:]) + 1.0
    return f"B{n:.1f}"


def r_mid(asos_f, nws_f):
    return None if asos_f is None or nws_f is None else round(asos_f - nws_f, 1)


def fetch_hfmetar_5min(station, date_iso):
    """5-minute HFMETAR obs (IEM report_type=1) for a UTC date.

    Returns [(valid_utc, temp_f)] parsed from the RMK T-group — the tmpf
    column is blank on HFMETAR rows, so the temperature comes from the
    METAR text (T-group tenths of deg C, e.g. T02100010 = +21.0C).
    Proven fetchable 2026-11-27 for KLGA/KMDW/KMIA/KLAX (~200 obs/day each).
    CAVEAT (verified same day): the raw 5-min max is noise-inflated — KLAX
    read 21.0C (69.8F) at 08:00-08:35Z while the bracketing routine METARs
    read 17C (63F); a 4C drop in 53 min is a sensor-artifact window, not
    weather. Do NOT take a bare 5-min max as the overnight max: cross-check
    against the routine hourly METARs and flag windows where HF deviates
    >2F from the bracketing routine obs before trusting a 5-min extreme.
    """
    y, m, d = (int(x) for x in date_iso.split("-"))
    q = ("station=%s&data=tmpf&data=metar&year1=%d&month1=%d&day1=%d"
         "&year2=%d&month2=%d&day2=%d&tz=Etc%%2FUTC&format=onlycomma"
         "&latlon=no&elev=no&missing=empty&trace=empty&direct=no"
         "&report_type=1" % (station, y, m, d, y, m, d))
    req = urllib.request.Request(IEM + "?" + q, headers={"User-Agent": "kalshi-lab/1.0"})
    last = None
    for i in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                text = r.read().decode()
            break
        except Exception as e:  # noqa: BLE001 — retry/backoff mirrors get_json
            last = e
            time.sleep(1.0 * (i + 1))
    else:
        raise RuntimeError(f"GET {IEM} failed after 3 attempts ({type(last).__name__}: {last})")
    out = []
    for row in csv.DictReader(io.StringIO(text)):
        mm = re.search(r"\bT(\d)(\d{3})(\d)(\d{3})\b", row.get("metar", ""))
        if not mm:
            continue
        sign = -1 if mm.group(1) == "1" else 1
        temp_c = sign * int(mm.group(2)) / 10.0
        try:
            dt = datetime.strptime(row.get("valid", ""), "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
        except ValueError:
            continue
        out.append((dt, round(temp_c * 9.0 / 5.0 + 32.0, 1)))
    out.sort()
    return out


def morning_max_f(rows, minute, utc_start, utc_end):
    """Max tmpf over the hourly obs in [utc_start, utc_end) (datetimes UTC)."""
    vals = [r["tmpf"] for r in hourly_obs(rows, minute)
            if utc_start <= r["valid"] < utc_end and r["tmpf"] is not None]
    return max(vals) if vals else None


def parse_1xxxx_f(metar):
    """6-hour max temp (F) from a METAR's 1xxxx remark group, or None.

    Group is '1' + s + TTT (FMH-1): s is the sign (0=+, 1=-), TTT the temp
    in tenths of deg C. Verified against the day-4 panel: 10067 -> 6.7C =
    44.06F, 10228 -> 22.8C = 73.04F.
    """
    m = re.search(r"\b1([01]\d{3})\b", metar or "")
    if not m:
        return None
    digits = m.group(1)
    sign = -1 if digits[0] == "1" else 1
    temp_c = sign * int(digits[1:]) / 10.0
    return round(temp_c * 9.0 / 5.0 + 32.0, 2)


def yes_bid_no_ask(c, ticker):
    """(yes_bid_c, no_ask_c, no_bid_c) from the prod orderbook, or (None, None, None).

    NO ask = 100 - YES bid (the binary complement: a NO at 93c is a YES at 7c).
    The YES ask is 1 - best NO bid — NOT the NO ask (that mislabel shipped in
    the first version and was caught by the 2026-11-27 part-2 code review).
    Returns the None-triple if the YES side is empty (no NO ask exists without
    a YES bid); an empty NO side still yields a valid NO ask with no_bid None.
    Crossed book (YES bid + NO bid > 100) returns the None-triple."""
    ob = c.get_orderbook(ticker, depth=10)
    fp = ob.get("orderbook_fp") or {}
    yes = fp.get("yes_dollars") or []
    no = fp.get("no_dollars") or []
    if not yes:
        return None, None, None
    yb = round(float(yes[-1][0]) * 100.0, 2)
    nb = round(float(no[-1][0]) * 100.0, 2) if no else None
    na = round(100.0 - yb, 2)
    if nb is not None and yb + nb > 100.0:
        return None, None, None
    return yb, na, nb


def append_jsonl(path, row):
    with open(path, "a") as f:
        f.write(json.dumps(row) + "\n")


class _HardStop(Exception):
    """Kalshi 429 hard stop — abort remaining Kalshi calls immediately."""


def _list_brackets(c, event):
    try:
        mkts = c.list_markets(event_ticker=event).get("markets", [])
    except RuntimeError as e:
        if "429" in str(e):
            raise _HardStop from e
        raise
    return [m["ticker"] for m in mkts]


def _yes_quote(c, event, bracket):
    """YES-side quote for one bracket: yes_bid / yes_ask / no_bid / spread.

    YES ask = 100 - best NO bid (the binary complement)."""
    ticker = f"{event}-{bracket}"
    try:
        yb, _na, nb = yes_bid_no_ask(c, ticker)
    except RuntimeError as e:
        if "429" in str(e):
            raise _HardStop from e
        raise
    time.sleep(PACE_S)
    ya = round(100.0 - nb, 2) if nb is not None else None
    spread = round(ya - yb, 2) if (yb is not None and ya is not None) else None
    return {"ticker": ticker, "bracket": bracket, "listed": True,
            "yes_bid_c": yb, "yes_ask_c": ya, "no_bid_c": nb, "spread_c": spread}


def _nearest_rung(rungs, bracket, prefer_above=False):
    """Nearest listed rung to a requested (possibly unlisted) bracket.

    For the above-bracket, prefer the next rung UP: the rung spacing is
    2F, so an unlisted above-bracket sits 1F from the modal below and 1F
    from the next rung above — an absolute-nearest tie-break would return
    the modal bracket itself as 'nearest', logging the wrong context
    quote (Hydrogen review 2026-12-02, BLOCKER). For the modal, the
    absolute nearest is correct (an unlisted modal cannot be in rungs)."""
    if not rungs:
        return None
    target = float(bracket[1:])
    if prefer_above:
        higher = [b for b in rungs if float(b[1:]) > target]
        if higher:
            return min(higher, key=lambda b: float(b[1:]))
    return min(rungs, key=lambda b: abs(float(b[1:]) - target))


def warm_read(c, name, today, nws_f):
    """Warm-trigger T+10m read: modal YES ask + above-bracket YES ask.

    Mirrors the cold modal-NO read: the modal bracket is the bracket
    containing the NWS 16:00Z hourly temp; an unlisted bracket is a finding,
    not a failed read, and the nearest listed rung is quoted for context.
    The modal YES ask feeds H-131 (warm-trigger modal YES); the above-bracket
    YES ask feeds H-129 (warm above-bracket)."""
    series = {"NYC": "KXHIGHNY", "CHI": "KXHIGHCHI", "MIA": "KXHIGHMIA"}[name]
    event = f"{series}-{today.strftime('%y%b%d').upper()}"
    modal = modal_bracket(nws_f)
    above = above_bracket(modal)
    tickers = _list_brackets(c, event)
    time.sleep(PACE_S)
    rungs = sorted(t.rsplit("-", 1)[1] for t in tickers
                   if t.rsplit("-", 1)[1].startswith("B"))
    out = {"event": event}
    for key, bracket in (("modal", modal), ("above", above)):
        ticker = f"{event}-{bracket}"
        if ticker not in tickers:
            nearest = _nearest_rung(rungs, bracket, prefer_above=(key == "above"))
            entry = {"ticker": ticker, "bracket": bracket, "listed": False,
                     "rungs": rungs, "nearest_listed_rung": nearest}
            if nearest:
                entry["nearest_rung_context"] = _yes_quote(c, event, nearest)
            out[key] = entry
            continue
        out[key] = _yes_quote(c, event, bracket)
    return out


def main():
    today = datetime.now(ET).date()
    date_iso = str(today)
    now_utc = datetime.now(timezone.utc)
    run_label = datetime.now(PT).strftime("morning-%H%M")
    # 16:51Z METARs exist from 08:51 PT; T+10m target ~09:01 PT.
    target_utc = datetime(today.year, today.month, today.day, 17, 1,
                          tzinfo=timezone.utc)
    late_min = max(0.0, (now_utc - target_utc).total_seconds() / 60.0)

    c = prod_client()
    out = {"date": date_iso, "ts": now_utc.isoformat(), "run": run_label,
           "hypothesis": "H-119", "read": "09:00 PT T+10m read",
           "late_min": round(late_min, 1), "stations": {}, "triggers": []}
    for name in H119_STATIONS:
        asos_id, grid, _, minute = STATIONS[name]
        rows = fetch_asos_day(asos_id, date_iso)
        ob = obs_at(rows, date_iso, "16:53", minute)
        asos_f = ob["tmpf"] if ob else None
        nws_f = nws_hourly_temp_f(grid, date_iso, 16)
        r = r_mid(asos_f, nws_f)
        st = {"asos_1653z_f": asos_f, "nws_hourly_1600z_f": nws_f,
              "r_mid_f": r, "trigger": bool(r is not None and r <= TRIGGER_F),
              "warm_trigger": bool(r is not None and r >= WARM_TRIGGER_F)}
        out["stations"][name] = st
        if st["warm_trigger"]:
            out.setdefault("warm_triggers", []).append(name)
            try:
                st["warm"] = warm_read(c, name, today, nws_f)
            except _HardStop:
                st["warm"] = {"error": "Kalshi 429 hard stop"}
                print(json.dumps(out, indent=1))
                return 1
        if not st["trigger"]:
            continue
        out["triggers"].append(name)
        modal = modal_bracket(nws_f)
        series = {"NYC": "KXHIGHNY", "CHI": "KXHIGHCHI", "MIA": "KXHIGHMIA"}[name]
        event = f"{series}-{today.strftime('%y%b%d').upper()}"
        ticker = f"{event}-{modal}"
        # The ladders list 2F-spaced rungs, so the bracket containing the NWS
        # temp often is NOT listed (e.g. CHI B44.5 vs rungs B43.5/B45.5). Check
        # the listing first: an unlisted modal is a finding, not a failed read.
        try:
            mkts = c.list_markets(event_ticker=event).get("markets", [])
        except RuntimeError as e:
            if "429" in str(e):
                st["modal"] = {"ticker": ticker, "error": "Kalshi 429 hard stop"}
                print(json.dumps(out, indent=1))
                return 1
            raise
        rungs = sorted(m["ticker"].rsplit("-", 1)[1] for m in mkts
                       if m["ticker"].rsplit("-", 1)[1].startswith("B"))
        listed = ticker in [m["ticker"] for m in mkts]
        time.sleep(PACE_S)  # pace list_markets -> get_orderbook (>=2s)
        if not listed:
            nearest = min(rungs, key=lambda b: abs(float(b[1:]) - (nws_f - 0.5))) if rungs else None
            st["modal"] = {"ticker": ticker, "bracket": modal, "listed": False,
                           "rungs": rungs, "nearest_listed_rung": nearest}
            if nearest:
                try:
                    yb, na, nb = yes_bid_no_ask(c, f"{event}-{nearest}")
                except RuntimeError as e:
                    if "429" in str(e):
                        st["modal"]["error"] = "Kalshi 429 hard stop"
                        print(json.dumps(out, indent=1))
                        return 1
                    raise
                time.sleep(PACE_S)
                st["modal"]["nearest_rung_context"] = {
                    "ticker": f"{event}-{nearest}", "yes_bid_c": yb, "no_ask_c": na,
                    "no_bid_c": nb}
            continue
        try:
            yb, na, nb = yes_bid_no_ask(c, ticker)
        except RuntimeError as e:
            if "429" in str(e):
                st["modal"] = {"ticker": ticker, "error": "Kalshi 429 hard stop"}
                print(json.dumps(out, indent=1))
                return 1
            raise
        time.sleep(PACE_S)
        st["modal"] = {"ticker": ticker, "bracket": modal, "listed": True,
                       "yes_bid_c": yb, "no_ask_c": na, "no_bid_c": nb,
                       "spread_c": round(na - nb, 2) if (yb is not None and nb is not None) else None}
    append_jsonl(BASE / "results" / "h119_modal_fade.jsonl", out)
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

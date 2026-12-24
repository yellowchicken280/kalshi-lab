"""H-189 ensemble-spread modal fade read: Open-Meteo ensemble sigma vs
Kalshi KXHIGH ladder sigma, 4 cities, D-1 15:30Z read owner = hypothesis job.

Appends one row per city to results/h189_ensemble_modal_fade.jsonl.
Keyless. Kalshi ladder via public orderbook API (direct; weather legs are
read-only here, no orders). Qualifying trigger per H-189:
sigma_ens >= max(3.0F, 1.4 * sigma_ladder) and modal spread <= 4c.
"""
import json
import math
import statistics
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

CITIES = {  # Kalshi series suffix -> (lat, lon)
    "NY": (40.71, -74.01),
    "CHI": (41.88, -87.63),
    "DEN": (39.74, -104.99),
    "AUS": (30.27, -97.74),
}
RESULTS = Path(__file__).parent / "results" / "h189_ensemble_modal_fade.jsonl"
KALSHI = "https://api.elections.kalshi.com/trade-api/v2"


def ensemble_daily_max(lat, lon, target_date):
    """Per-member daily max temp (F) for target_date (UTC date approx)."""
    r = requests.get(
        "https://ensemble-api.open-meteo.com/v1/ensemble",
        params={"latitude": lat, "longitude": lon, "hourly": "temperature_2m",
                "models": "gfs_seamless", "forecast_days": 4,
                "temperature_unit": "fahrenheit", "timezone": "auto"},
        timeout=30)
    r.raise_for_status()
    hourly = r.json()["hourly"]
    times = hourly["time"]
    idx = [i for i, t in enumerate(times) if t.startswith(target_date)]
    if not idx:
        raise ValueError(f"no ensemble hours for {target_date}")
    member_max = []
    for key, vals in hourly.items():
        if key == "time" or not key.startswith("temperature_2m"):
            continue
        day = [vals[i] for i in idx if vals[i] is not None]
        if day:
            member_max.append(max(day))
    if len(member_max) < 5:
        raise ValueError(f"only {len(member_max)} ensemble members")
    return member_max


def ladder_books(series, date_suffix):
    """All bucket legs for one KXHIGH event: [(ticker, bid_c, ask_c)]."""
    r = requests.get(f"{KALSHI}/markets",
                     params={"series_ticker": series, "status": "open",
                             "limit": 100}, timeout=30)
    r.raise_for_status()
    legs = []
    for m in r.json().get("markets", []):
        t = m["ticker"]
        if date_suffix not in t:
            continue
        ob = requests.get(f"{KALSHI}/markets/{t}/orderbook", timeout=30)
        ob.raise_for_status()
        fp = ob.json().get("orderbook_fp", {})
        yes = fp.get("yes_dollars") or []
        no = fp.get("no_dollars") or []
        bid = round(float(yes[-1][0]) * 100, 2) if yes else None
        ask = round(100 - float(no[-1][0]) * 100, 2) if no else None
        legs.append((t, bid, ask))
    return legs


def ladder_sigma(legs):
    """Discrete sigma (F) from bucket mids; bucket center from ticker suffix
    Bxx.x (2F bucket) / Txx (tail, center at strike approx)."""
    pts = []
    for t, bid, ask in legs:
        if bid is None or ask is None:
            continue
        suffix = t.rsplit("-", 1)[-1]
        try:
            strike = float(suffix[1:])
        except ValueError:
            continue
        mid = (bid + ask) / 2 / 100
        if suffix.startswith("B"):
            center = strike
        elif suffix.startswith("T"):
            center = strike  # tail bucket approx; mass is small when modal
        else:
            continue
        pts.append((center, mid))
    total = sum(p for _, p in pts)
    if total <= 0 or len(pts) < 3:
        return None, None
    mu = sum(c * p for c, p in pts) / total
    var = sum(p * (c - mu) ** 2 for c, p in pts) / total
    return mu, math.sqrt(var)


def main():
    now = datetime.now(timezone.utc)
    target = (now + timedelta(days=1)).date()
    date_suffix = target.strftime("%y%b%d").upper()  # e.g. 26DEC26
    rows = []
    for city, (lat, lon) in CITIES.items():
        row = {"ts": now.isoformat(), "city": city,
               "target_date": target.isoformat()}
        try:
            members = ensemble_daily_max(lat, lon, target.isoformat())
            row["ens_n"] = len(members)
            row["ens_mean_f"] = round(statistics.mean(members), 2)
            row["sigma_ens_f"] = round(statistics.pstdev(members), 2)
        except Exception as e:
            row["ens_error"] = str(e)
        try:
            legs = ladder_books(f"KXHIGH{city}", date_suffix)
            row["legs"] = legs
            mu, sigma = ladder_sigma(legs)
            row["ladder_mu_f"] = round(mu, 2) if mu is not None else None
            row["sigma_ladder_f"] = round(sigma, 2) if sigma is not None else None
            two_sided = [(t, b, a) for t, b, a in legs
                         if b is not None and a is not None]
            if two_sided:
                modal = max(two_sided, key=lambda x: (x[1] + x[2]) / 2)
                row["modal_leg"] = modal[0]
                row["modal_bid_c"], row["modal_ask_c"] = modal[1], modal[2]
                row["modal_spread_c"] = round(modal[2] - modal[1], 2)
        except Exception as e:
            row["ladder_error"] = str(e)
        se, sl = row.get("sigma_ens_f"), row.get("sigma_ladder_f")
        row["qualifying"] = bool(
            se is not None and sl is not None and se >= max(3.0, 1.4 * sl)
            and row.get("modal_spread_c", 99) <= 4)
        rows.append(row)
        print(city, row.get("ens_mean_f"), "sigma_ens", se,
              "sigma_ladder", sl, "modal", row.get("modal_leg"),
              row.get("modal_bid_c"), "/", row.get("modal_ask_c"),
              "qualifying", row["qualifying"],
              row.get("ens_error", ""), row.get("ladder_error", ""))
    RESULTS.parent.mkdir(exist_ok=True)
    with RESULTS.open("a") as f:
        for row in rows:
            f.write(json.dumps(row) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

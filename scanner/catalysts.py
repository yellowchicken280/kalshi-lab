#!/usr/bin/env python3
"""Catalyst feed: upcoming schedulable events for hypothesis anchoring.

Sports section is auto-pulled from the Odds API /events endpoint (free,
no credits). Econ/awards/etc. are curated in catalysts.md and refreshed
by the daily hypothesis cron via web search.

Usage: ../.venv/bin/python catalysts.py  -> prints sports events, next 4 weeks
"""
import http.client
import json
import subprocess
import urllib.error
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

ODDS = "https://api.the-odds-api.com/v4"
KEY = (Path.home() / ".kalshi" / "odds_api_key").read_text().strip()


def get_json(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab/0.1"})
    try:
        return json.load(urllib.request.urlopen(req, timeout=timeout))
    except urllib.error.HTTPError:
        raise  # 4xx/5xx are answers, never retried via curl
    except (http.client.IncompleteRead, ConnectionError, TimeoutError,
            urllib.error.URLError):
        # urllib intermittently truncates Odds API bodies (2026-12-30:
        # IncompleteRead 0/9109 on /sports, 4 straight); curl fallback,
        # bytes captured (cron-locale trap, pmus_markets 2026-11-22).
        out = subprocess.run(
            ["curl", "-sS", "--max-time", str(timeout),
             "-H", "User-Agent: kalshi-lab/0.1", url],
            capture_output=True, timeout=timeout + 10)
        if out.returncode != 0:
            raise RuntimeError(
                f"curl fallback failed rc={out.returncode}: "
                f"{out.stderr[:200]!r}")
        return json.loads(out.stdout)


def main():
    sports = get_json(f"{ODDS}/sports?apiKey={KEY}")
    now = datetime.now(timezone.utc)
    horizon = now + timedelta(weeks=4)
    watch = [s["key"] for s in sports
             if s.get("active") and (
                 s["key"] == "americanfootball_nfl"
                 or s["key"].startswith("tennis_"))]
    for key in watch:
        try:
            evs = get_json(f"{ODDS}/sports/{key}/events?apiKey={KEY}")
        except Exception as e:
            print(f"# {key}: events fetch failed ({str(e)[:60]})")
            continue
        upcoming = [e for e in evs
                    if now <= datetime.fromisoformat(
                        e["commence_time"].replace("Z", "+00:00")) <= horizon]
        print(f"## {key} ({len(upcoming)} upcoming)")
        for e in sorted(upcoming, key=lambda x: x["commence_time"])[:25]:
            ct = e["commence_time"][:16].replace("T", " ")
            print(f"- {ct}Z  {e['away_team']} @ {e['home_team']}")


if __name__ == "__main__":
    main()

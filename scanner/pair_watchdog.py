#!/usr/bin/env python3
"""pair_watchdog.py -- watchdog for the T-016 pair-watch loop.

Checks the loop is alive by two signals:
  1. the state file results/pair_watch_state.json was updated
     recently (the loop saves state every poll), and
  2. the systemd service pair_watch_loop is active (best effort --
     falls back to the state file alone if systemctl is unavailable).

If the state file is stale (> 5 min) or the service is inactive, it
restarts the service (systemctl restart) and logs the action to
results/pair_watchdog.log. Exit 0 = loop healthy (or restarted OK),
exit 1 = restart attempted and failed, exit 2 = cannot determine
state (state file missing and service status unknown).

Meant to be run from a cron every 5 minutes (see pair_watch_loop.md
for the exact line). It never starts the loop from scratch on its
own -- it only restarts a service that was already installed and
enabled by the parent. Dry-run only: it touches no trading state.
"""
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
STATE_FILE = BASE / "results" / "pair_watch_state.json"
LOG = BASE / "results" / "pair_watchdog.log"
SERVICE = "pair_watch_loop"
STALE_S = 300  # 5 minutes without a state-file update = dead


def log(msg):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    line = (f"{datetime.now(timezone.utc).isoformat()} {msg}\n")
    with open(LOG, "a") as f:
        f.write(line)
    print(line.strip())


def service_active():
    try:
        r = subprocess.run(["systemctl", "is-active", SERVICE],
                           capture_output=True, text=True, timeout=10)
        return r.stdout.strip() == "active"
    except Exception:
        return None  # unknown: systemctl unavailable


def state_age_s():
    try:
        mtime = STATE_FILE.stat().st_mtime
        return time.time() - mtime
    except FileNotFoundError:
        return None


def main():
    age = state_age_s()
    active = service_active()
    if age is None and active is None:
        log("WATCHDOG UNKNOWN: no state file and no systemctl status")
        return 2
    stale = age is None or age > STALE_S
    inactive = active is False
    if not stale and not inactive:
        log(f"WATCHDOG OK: state age "
            f"{age:.0f}s, service {'active' if active else 'unknown'}")
        return 0
    reason = []
    if stale:
        reason.append(f"state stale ({age if age is not None else 'missing'})")
    if inactive:
        reason.append("service inactive")
    log(f"WATCHDOG RESTART: {'; '.join(reason)}")
    try:
        r = subprocess.run(["systemctl", "restart", SERVICE],
                           capture_output=True, text=True, timeout=30)
        if r.returncode != 0:
            log(f"WATCHDOG RESTART FAILED: rc={r.returncode} "
                f"{r.stderr.strip()[-200:]}")
            return 1
        log("WATCHDOG RESTARTED service OK")
        return 0
    except Exception as e:
        log(f"WATCHDOG RESTART FAILED: {type(e).__name__}: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())

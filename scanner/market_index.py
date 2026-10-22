#!/usr/bin/env python3
"""market_index.py — full-venue market catalog for the Kalshi lab.

WHY THIS EXISTS (2026-10-22): existence claims were repeatedly made from
hand-built registries and single search calls, producing false "market
doesn't exist" conclusions (CONTROLH, Ningbo, the PMUS Senate-seats ladder).
This builder replaces that with FULL ENUMERATION of both venues:

  PMUS   GET gateway.polymarket.us/v1/events?closed=false&limit=100&offset=N
         (category param is ignored; /v1/search is INCOMPLETE and is never
         used here). Events embed their markets.
  Kalshi GET api.elections.kalshi.com/trade-api/v2/series  (one call, all
         series — deterministic) plus GET /events?status=open&
         with_nested_markets=true cursor pagination for event/market level
         (the /markets cursor sweep is unreliable per AGENTS.md; the events
         sweep is guarded: repeat-cursor break, page cap, time budget,
         per-page checkpoint + --resume).

Output: scanner/results/market_index.json
  {"meta": {...counts, completeness, wall time...}, "records": [...]}
Record fields: venue, kind (series|event|market), event_id, event_slug,
event_title, market (market slug or ticker), label (outcome/question label),
category, end_date, fetched_at.

KXMV* parlay legs are NOT in this index at all: the /events endpoint
returns zero KXMV* events (verified across full sweeps), so the parlay
universe never reaches the builder; the parlay_legs_skipped counter
exists for the day one does. A specific parlay leg can only be checked
with a direct GET /markets/{ticker} read. Everything else is stored.

Usage:
  market_index.py [--venues pmus,kalshi] [--max-pages N] [--time-budget S]
                  [--resume] [--out PATH]
Checkpoints live in results/.market_index_work/ and survive interruption.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
WORK = RESULTS / ".market_index_work"
DEFAULT_OUT = RESULTS / "market_index.json"

PMUS = "https://gateway.polymarket.us"
KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
UA = {"User-Agent": "pmus-lab/1.0"}


def fetch_json(url: str, retries: int = 6, timeout: int = 60):
    """GET JSON with exponential backoff + jitter (PMUS gateway drops
    connections in bursts; same discipline as pmus_client._public)."""
    last = None
    for i in range(retries):
        req = urllib.request.Request(url, headers=UA)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.load(resp)
        except Exception as e:  # IncompleteRead, RemoteDisconnected, 5xx...
            last = e
            time.sleep(min(24.0, 1.0 * 2 ** i) + random.uniform(0, 1.0))
    raise RuntimeError(f"GET {url} failed after {retries} retries: {last!r}")


def now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def fetch_json_curl(url: str, rounds: int = 3):
    """GET JSON via curl — the PMUS gateway cuts large urllib responses
    mid-stream (IncompleteRead at ~9MB, seen 2026-10-22); curl with
    --retry-all-errors proved reliable against it."""
    import subprocess
    last = None
    for _ in range(rounds):
        p = subprocess.run(
            ["curl", "-sf", "--retry", "5", "--retry-all-errors",
             "--retry-delay", "2", "--max-time", "180",
             "-H", "User-Agent: pmus-lab/1.0", url],
            capture_output=True, text=True)
        try:
            if p.returncode != 0:
                raise RuntimeError(f"curl exit {p.returncode}")
            return json.loads(p.stdout)
        except Exception as e:
            last = e
            time.sleep(3)
    raise RuntimeError(f"curl GET {url} failed: {last!r}")


# ---------------------------------------------------------------- PMUS ----

def build_pmus(state: dict, fetched_at: str) -> dict:
    """Paginate all open PMUS events; checkpoint records per page."""
    rec_path = WORK / "pmus.jsonl"
    counts = state.get("pmus_counts", {"events": 0, "markets": 0})
    if state.get("pmus_done"):
        return {"events": counts["events"], "markets": counts["markets"],
                "complete": True,
                "fetched_at": state.get("pmus_fetched_at", fetched_at)}
    state.setdefault("pmus_fetched_at", fetched_at)
    mode = "a" if (state.get("resume") and "pmus_counts" in state) else "w"
    offset = state.get("pmus_offset", 0)
    seen_events = set(state.get("pmus_seen", []))
    done = False
    with open(rec_path, mode, encoding="utf-8") as fh:
        while not done:
            url = f"{PMUS}/v1/events?closed=false&limit=100&offset={offset}"
            page = fetch_json_curl(url)
            if "events" not in page:
                # An error body must never read as end-of-pagination:
                # that is how a truncated catalog gets marked complete.
                raise RuntimeError(f"PMUS page at offset {offset} has no "
                                   f"'events' key: {str(page)[:200]}")
            events = page.get("events") or []
            if not events:
                done = True
                state["pmus_done"] = True
                state["pmus_counts"] = counts
                save_state(state)
                break
            for ev in events:
                eid = str(ev.get("id"))
                if eid in seen_events:
                    continue
                seen_events.add(eid)
                counts["events"] += 1
                for m in ev.get("markets") or []:
                    label = (m.get("titleShort") or m.get("title")
                             or m.get("question") or "")
                    rec = {
                        "venue": "pmus", "kind": "market",
                        "event_id": eid,
                        "event_slug": ev.get("slug"),
                        "event_title": ev.get("title"),
                        "market": m.get("slug"),
                        "label": label,
                        "question": m.get("question"),
                        "desc": (m.get("description") or "")[:400],
                        "category": m.get("category") or ev.get("category"),
                        "end_date": m.get("endDate") or ev.get("endDate"),
                        "fetched_at": fetched_at,
                    }
                    fh.write(json.dumps(rec, separators=(",", ":")) + "\n")
                    counts["markets"] += 1
            fh.flush()
            offset += len(events)
            state.update({"pmus_offset": offset, "pmus_counts": counts,
                          "pmus_seen": list(seen_events)})
            save_state(state)
            if len(events) < 100:
                done = True
    if done:
        state["pmus_done"] = True
        state["pmus_counts"] = counts
        save_state(state)
    return {"events": counts["events"], "markets": counts["markets"],
            "complete": done}


# -------------------------------------------------------------- Kalshi ----

def kalshi_series_records(fetched_at: str) -> list[dict]:
    d = fetch_json(f"{KALSHI}/series", retries=4)
    out = []
    for s in d.get("series") or []:
        out.append({
            "venue": "kalshi", "kind": "series",
            "event_id": None,
            "event_slug": s.get("ticker"),
            "event_title": s.get("title"),
            "market": s.get("ticker"),
            "label": s.get("title"),
            "question": s.get("title"),
            "category": s.get("category"),
            "end_date": None,
            "fetched_at": fetched_at,
        })
    return out


def build_kalshi_events(state: dict, fetched_at: str, max_pages: int,
                        deadline: float) -> dict:
    """Cursor-paginate open events with nested markets, checkpointed."""
    rec_path = WORK / "kalshi.jsonl"
    mode = "a" if (state.get("resume")
                   and "kalshi_counts" in state) else "w"
    cursor = state.get("kalshi_cursor")
    counts = state.get("kalshi_counts",
                       {"events": 0, "markets": 0, "parlay_legs_skipped": 0,
                        "pages": 0})
    seen_events = set(state.get("kalshi_seen", []))
    seen_cursors = set(state.get("kalshi_cursors", []))
    complete = False
    if state.get("kalshi_done"):
        return {"events": counts["events"], "markets": counts["markets"],
                "parlay_legs_skipped": counts["parlay_legs_skipped"],
                "pages": counts["pages"], "complete": True,
                "fetched_at": state.get("kalshi_fetched_at", fetched_at)}
    state.setdefault("kalshi_fetched_at", fetched_at)
    with open(rec_path, mode, encoding="utf-8") as fh:
        while counts["pages"] < max_pages:
            if time.time() > deadline:
                break
            url = (f"{KALSHI}/events?status=open&limit=200"
                   f"&with_nested_markets=true")
            if cursor:
                url += f"&cursor={urllib.parse.quote(cursor)}"
            page = fetch_json(url, retries=5)
            if "events" not in page:
                # Same guard as PMUS: an error body must never read as
                # a valid (empty) page and mark the sweep complete.
                raise RuntimeError(f"Kalshi events page has no 'events' "
                                   f"key: {str(page)[:200]}")
            events = page.get("events") or []
            if not events:
                complete = True
                break
            for ev in events:
                et = ev.get("event_ticker")
                if et in seen_events:
                    continue
                seen_events.add(et)
                counts["events"] += 1
                series = ev.get("series_ticker") or ""
                markets = ev.get("markets") or []
                end = None
                for m in markets:
                    end = m.get("expiration_time") or end
                fh.write(json.dumps({
                    "venue": "kalshi", "kind": "event",
                    "event_id": et, "event_slug": et,
                    "event_title": ev.get("title"),
                    "market": et,
                    "label": ev.get("sub_title") or ev.get("title"),
                    "question": ev.get("title"),
                    "category": ev.get("category"),
                    "end_date": end,
                    "fetched_at": fetched_at,
                }, separators=(",", ":")) + "\n")
                if series.startswith("KXMV"):
                    counts["parlay_legs_skipped"] += len(markets)
                    continue
                for m in markets:
                    counts["markets"] += 1
                    fh.write(json.dumps({
                        "venue": "kalshi", "kind": "market",
                        "event_id": et, "event_slug": et,
                        "event_title": ev.get("title"),
                        "market": m.get("ticker"),
                        "label": (m.get("yes_sub_title")
                                  or m.get("title") or ""),
                        "question": m.get("title"),
                        "desc": (m.get("rules_primary") or "")[:400],
                        "category": ev.get("category"),
                        "end_date": (m.get("expiration_time")
                                     or m.get("close_time")),
                        "fetched_at": fetched_at,
                    }, separators=(",", ":")) + "\n")
            fh.flush()
            counts["pages"] += 1
            new_cursor = page.get("cursor")
            looped = bool(new_cursor) and new_cursor in seen_cursors
            if new_cursor:
                seen_cursors.add(new_cursor)
            # Persist the page's counts/seen/cursor TOGETHER: state must
            # never claim a cursor whose page records it cannot dedup.
            state.update({"kalshi_cursor": new_cursor,
                          "kalshi_counts": counts,
                          "kalshi_seen": list(seen_events),
                          "kalshi_cursors": list(seen_cursors)})
            save_state(state)
            if not new_cursor:
                complete = True
                break
            if looped:  # cursor loop guard (AGENTS.md)
                break
            cursor = new_cursor
    if complete:
        state["kalshi_done"] = True
        state["kalshi_counts"] = counts
        save_state(state)
    return {"events": counts["events"], "markets": counts["markets"],
            "parlay_legs_skipped": counts["parlay_legs_skipped"],
            "pages": counts["pages"], "complete": complete}


# --------------------------------------------------------------- state ----

def state_path() -> Path:
    return WORK / "state.json"


def load_state(resume: bool) -> dict:
    if resume and state_path().exists():
        s = json.loads(state_path().read_text())
        s["resume"] = True
        return s
    return {"resume": False}


def save_state(state: dict) -> None:
    tmp = state_path().with_suffix(".tmp")
    tmp.write_text(json.dumps(state))
    tmp.replace(state_path())


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]


# ---------------------------------------------------------------- main ----

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--venues", default="pmus,kalshi")
    ap.add_argument("--max-pages", type=int, default=6000,
                    help="Kalshi events page cap (200 events/page)")
    ap.add_argument("--time-budget", type=int, default=3300,
                    help="seconds for the Kalshi events sweep")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    a = ap.parse_args()

    WORK.mkdir(parents=True, exist_ok=True)
    fetched_at = now_iso()
    t0 = time.time()
    venues = [v.strip() for v in a.venues.split(",") if v.strip()]
    if a.resume:
        state = load_state(True)
    else:
        # Fresh build of the requested venues ONLY: drop their checkpoint
        # files and state keys up front — a kill mid-run can then never
        # pair a truncated jsonl with a stale "done" state — while the
        # other venue's checkpoint survives untouched.
        state = load_state(True) if state_path().exists() \
            else {"resume": False}
        state["resume"] = False
        for v in venues:
            (WORK / f"{v}.jsonl").unlink(missing_ok=True)
            for k in [k for k in state if k.startswith(f"{v}_")]:
                del state[k]
        save_state(state)
    meta: dict = {"generated_at": fetched_at, "venues": {}}
    records: list[dict] = []

    if "pmus" in venues:
        t = time.time()
        info = build_pmus(state, fetched_at)
        info.setdefault("fetched_at", fetched_at)
        info["wall_secs"] = round(time.time() - t, 1)
        meta["venues"]["pmus"] = info
        pmus_recs = read_jsonl(WORK / "pmus.jsonl")
        if info.get("markets", 0) > 0 and not pmus_recs:
            raise SystemExit("PMUS state claims markets but pmus.jsonl "
                             "is empty — refusing to write a lying index; "
                             "rerun without --resume")
        records += pmus_recs
        print(f"PMUS: {info}", flush=True)

    if "kalshi" in venues:
        t = time.time()
        series = kalshi_series_records(fetched_at)
        info = build_kalshi_events(state, fetched_at, a.max_pages,
                                   t0 + a.time_budget)
        info.setdefault("fetched_at", fetched_at)
        info["series"] = len(series)
        info["wall_secs"] = round(time.time() - t, 1)
        meta["venues"]["kalshi"] = info
        kalshi_recs = read_jsonl(WORK / "kalshi.jsonl")
        if info.get("markets", 0) > 0 and not kalshi_recs:
            raise SystemExit("Kalshi state claims markets but "
                             "kalshi.jsonl is empty — refusing to write "
                             "a lying index; rerun without --resume")
        records = series + records + kalshi_recs
        print(f"Kalshi: {info}", flush=True)

    # Final safety: dedupe identical records (a kill mid-page-write can
    # leave a page partially checkpointed; resume then re-appends it).
    seen_keys: set = set()
    deduped: list[dict] = []
    for r in records:
        k = (r.get("venue"), r.get("kind"), r.get("market"),
             r.get("event_id"))
        if k not in seen_keys:
            seen_keys.add(k)
            deduped.append(r)
    records = deduped
    meta["total_records"] = len(records)
    meta["wall_secs"] = round(time.time() - t0, 1)
    out = Path(a.out)
    # A single-venue run must not wipe the other venue from the index:
    # carry forward its records + meta from the existing index file.
    missing = [v for v in ("pmus", "kalshi") if v not in venues]
    if missing and out.exists():
        old = json.loads(out.read_text())
        for v in missing:
            old_recs = [r for r in old.get("records", [])
                        if r.get("venue") == v]
            records += old_recs
            if v in old.get("meta", {}).get("venues", {}):
                meta["venues"][v] = old["meta"]["venues"][v]
                meta["venues"][v]["carried_forward"] = True
        meta["total_records"] = len(records)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp.json")
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump({"meta": meta, "records": records}, fh,
                  separators=(",", ":"))
    tmp.replace(out)
    print(f"Wrote {out} ({out.stat().st_size/1e6:.1f} MB, "
          f"{len(records)} records, {meta['wall_secs']}s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

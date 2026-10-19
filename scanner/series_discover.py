"""Novel series discovery via event-title keyword search.

The registry (series_registry.json) remembers what we've seen. This module
finds what we HAVEN'T seen: given a concept and keywords, it paginates the
/events endpoint (much smaller than /markets) and matches event titles.

Rate limits: the events endpoint 429s on aggressive pagination. This module
backs off and caps pages. It's for targeted search ("find House control"),
not full enumeration.

Usage:
    from series_discover import find_series
    hits = find_series(["house"], must_all=True, limit_pages=20)
    # -> [("CONTROLH", "Which party will win the U.S. House?"), ...]
"""

import sys
import time
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def find_series(keywords, must_all=False, limit_pages=20, limit_per_page=200):
    """Search open events by title keywords. Returns [(series, title)].

    keywords: list of lowercase strings to match in event titles.
    must_all: if True, ALL keywords must appear; else ANY.
    limit_pages: max event pages to scan (rate-limit safety).
    """
    # Normalize: lowercase, drop empties. Empty keyword list matches nothing.
    keywords = [k.strip().lower() for k in keywords if k and k.strip()]
    if not keywords:
        return []
    # Lazy import so this module doesn't require keys at import time.
    import live_trade as kalshi

    c = kalshi.client()
    hits = []
    seen_series = set()
    cursor = None

    for page in range(limit_pages):
        url = f"/trade-api/v2/events?status=open&limit={limit_per_page}"
        if cursor:
            url += f"&cursor={urllib.parse.quote(cursor, safe='')}"
        try:
            d = c._request("GET", url)
        except RuntimeError as e:
            if "429" in str(e) or "too_many_requests" in str(e):
                # Back off and stop — partial results are still useful.
                time.sleep(5)
                break
            raise
        for ev in d.get("events", []):
            title = (ev.get("title") or "").lower()
            series = ev.get("series_ticker")
            if not series or series in seen_series:
                continue
            matched = (all(k in title for k in keywords) if must_all
                       else any(k in title for k in keywords))
            if matched:
                hits.append((series, ev.get("title", "")[:80]))
                seen_series.add(series)
        cursor = d.get("cursor")
        if not cursor:
            break
        # Gentle pacing to avoid 429s.
        time.sleep(0.3)

    return hits


def find_for_concept(concept, keyword_sets=None):
    """High-level: given a concept like 'house_control', find candidate series.

    Tries the registry first, then keyword search with concept-derived
    keywords. Returns {"registry": series_or_None, "discovered": [...]}.
    """
    from series_resolve import resolve
    reg_hit = resolve(concept)
    if reg_hit:
        return {"registry": reg_hit, "discovered": []}

    # Derive keywords from concept.
    words = concept.lower().replace("_", " ").split()
    if keyword_sets is None:
        keyword_sets = [
            words,                    # all words (strict)
            [words[0]],                # first word (loose)
        ]
    discovered = []
    seen = set()
    for kw in keyword_sets:
        for series, title in find_series(kw, must_all=(len(kw) > 1)):
            if series not in seen:
                discovered.append((series, title))
                seen.add(series)
        if discovered:
            break  # Found something; stop to save rate limit.
    return {"registry": None, "discovered": discovered}


if __name__ == "__main__":
    import json
    concept = sys.argv[1] if len(sys.argv) > 1 else "house_control"
    print(json.dumps(find_for_concept(concept), indent=1))

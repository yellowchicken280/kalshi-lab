"""Series resolution: find the Kalshi series_ticker for a human concept.

The underlying problem (2026-10-19): automation guessed series names from
intuition (HOUSESEATS, KXHOUSESEATS, HOUSECONTROL, HOUSE), all missed, and
then declared "no House market exists" — but it was under CONTROLH the
whole time. Guessing without memory or fallback is fragile.

Discipline:
1. Check series_registry.json FIRST (committed, durable).
2. If missing, probe systematically — try naming-family variants, not
   ad-hoc guesses. For "X control", try CONTROLS-family: CONTROL<X>,
   <X>CONTROL, KX<X>, etc.
3. NEVER write "no market exists" or "not listed" based on failed probes.
   Write "not found via [registry + probes tried]".
4. When verified, ADD it to series_registry.json with today's date.

This module is the lookup; the registry is the memory.
"""

import json
from pathlib import Path

REGISTRY = Path(__file__).resolve().parent / "series_registry.json"


def load_registry():
    with open(REGISTRY) as f:
        return json.load(f)


def resolve(concept):
    """Return the verified series_ticker for a concept, or None.

    Concept is a key like 'house_control', 'senate_seats', 'cpi_monthly'.
    Returns None if not in registry — caller must then probe systematically
    and update the registry on success.
    """
    reg = load_registry()
    entry = reg.get(concept)
    if isinstance(entry, dict):
        return entry.get("series")
    return None


def candidates_for(concept):
    """Generate systematic series_ticker candidates for a concept.

    Not guesses — pattern-based variants from Kalshi's naming conventions:
    - Control markets: CONTROL<X>, CONTROLS (check both)
    - Seat counts: R<X>SEATS, D<X>SEATS
    - KX-prefixed: KX<X>
    Returns a list to probe in order. Caller tries each via series_ticker=
    and records the hit in the registry.
    """
    concept = concept.upper().replace(" ", "_")
    cands = []
    # Control-family: CONTROLH came from CONTROLS pattern
    if "CONTROL" in concept:
        base = concept.replace("_CONTROL", "").replace("CONTROL_", "")
        cands += [f"CONTROL{base}", f"{base}CONTROL", "CONTROLS", "CONTROLH"]
    # Seat-family
    if "SEAT" in concept:
        cands += ["RSENATESEATS", "DSENATESEATS", "RHOUSESEATS", "DHOUSESEATS"]
    # KX prefix family
    cands.append(f"KX{concept.replace('_', '')}")
    # Bare
    cands.append(concept.replace("_", ""))
    # Dedupe, preserve order
    seen = set()
    return [c for c in cands if not (c in seen or seen.add(c))]

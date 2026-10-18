#!/usr/bin/env python3
"""
senate_model.py — Senate control consistency model (v0).

Question: given per-race Democratic win probabilities, what is the IMPLIED
probability Democrats control the Senate after the 2026 election? Compare it
against the market's own control price to find relative mispricing between
the parts (race markets) and the whole (control market).

Method — after Nate Silver's FLIPR/538 architecture (see notes below):
- Each race's win prob is a MARGINAL. Joint outcomes come from a Gaussian
  copula: draw correlated latent normals u_r; race r goes blue iff
  Phi(u_r) < p_r. Marginals are preserved exactly; correlation fattens tails.
- Single-factor correlation: u_r = sqrt(rho)*b + sqrt(1-rho)*e_r, so pairwise
  latent correlation = rho. Default rho=0.65 (see calibration note).
- The #1 modeling mistake is independent coin flips: 35 near-independent
  races concentrate hard around their mean, massively understating the chance
  of a correlated wave (Dems need NET +4). Real polling misses are correlated
  ("when the polls miss in Ohio they miss the same way in Iowa"), which is
  exactly Vinny's Talarico/blue-wave intuition, formalized.

Facts (verified 2026-09-30):
- Senate is 53R-47D. 35 seats up: 33 Class 2 + specials in FL (Rubio seat)
  and OH (Vance seat). Of the 35, 22 are R-held and 13 D-held.
- 65 seats not up: 31 R, 34 D (fixed).
- VP JD Vance (R) breaks 50-50 ties, so Democrats need >= 51 seats.

Methodology notes (why Silver is the right reference):
- Silver's FLIPR runs Lite (polls) / Classic (+fundamentals) / Deluxe
  (+expert ratings); late-Sept 2026 Deluxe had Dems ~60-65% for the Senate.
- His election-day error model: theta_r = theta_{r,T} + b_national + kappa_r,
  b_national ~ N(0, 0.065^2) [3.3 pts], kappa ~ MVN(0, 0.079^2 * C) [4.0 pts],
  total ~5.1 pts of margin for the Senate. Most error variance is
  shared/correlated -> pairwise latent rho ~0.6-0.7 is well-motivated.
  (Via open reimplementations documenting the Silver Bulletin structure.)
- We do NOT need his polls: Kalshi/Polymarket race prices stand in for the
  race-level means. Our value-add is the correlation aggregation.

Usage:
  python senate_model.py           # live run: Kalshi race quotes + control comps
  python senate_model.py --demo   # synthetic-prob mechanics demo (LABELED)

Read-only, no auth, no orders.
"""
import json
import math
import random
import statistics
import sys
import urllib.request

NORM = statistics.NormalDist()
UA = {"User-Agent": "kalshi-lab/0.1"}
KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
GAMMA = "https://gamma-api.polymarket.com"

# state abbrev -> party currently holding the seat (R/D)
SEATS_UP = {
    # 33 Class 2
    "AL": "R", "AK": "R", "AR": "R", "CO": "D", "DE": "D", "GA": "D",
    "ID": "R", "IL": "D", "IA": "R", "KS": "R", "KY": "R", "LA": "R",
    "ME": "R", "MA": "D", "MI": "D", "MN": "D", "MS": "R", "MT": "R",
    "NE": "R", "NH": "D", "NJ": "D", "NM": "D", "NC": "R", "OK": "R",
    "OR": "D", "RI": "D", "SC": "R", "SD": "R", "TN": "R", "TX": "R",
    "VA": "D", "WV": "R", "WY": "R",
    # 2 specials
    "FLs": "R", "OHs": "R",
}
FIXED_D = 34  # D seats not up for election
CONTROL_NEED = 51  # VP (R) breaks ties -> Dems need 51+

# Races where holder-party priors are NOT credible (need real market data)
COMPETITIVE = {"AK", "IA", "ME", "MI", "OHs", "TX", "GA", "NC",
               "MN", "NH", "VA", "CO", "NM", "FLs"}

SAFE_PRIOR = {"R": 0.03, "D": 0.97}  # P(Dem wins) for safe seats, labeled prior
MAX_SPREAD_C = 30
N_SIMS = 40000


def get_json(url, timeout=30):
    req = urllib.request.Request(url, headers=UA)
    return json.load(urllib.request.urlopen(req, timeout=timeout))


def orderbook_mid(ticker):
    """Best YES bid / implied YES ask from the live orderbook (cents).

    Kalshi's market-summary yes_bid/yes_ask fields come back blank; the
    orderbook endpoint is the authoritative quote source (lesson 2026-09-30).
    Returns (bid_c, ask_c) or (None, None).
    """
    try:
        d = get_json(f"{KALSHI}/markets/{ticker}/orderbook?depth=5")
    except Exception:
        return None, None
    fp = d.get("orderbook_fp", {}) or {}
    def best(side):
        lvls = fp.get(side) or []
        px = [float(p) for p, q in lvls if p is not None and float(q or 0) > 0]
        return round(max(px) * 100) if px else None
    yb, nb = best("yes_dollars"), best("no_dollars")
    if yb is None or nb is None:
        return None, None
    return yb, 100 - nb


def kalshi_race_probs():
    """Per-state P(Dem wins) from Kalshi SENATE<ST>-26-D executable mids."""
    probs, detail = {}, {}
    for st in SEATS_UP:
        series = "SENATE" + st.replace("s", "S")  # FLs->SENATEFLS, OHs->SENATEOHS
        ticker = f"{series}-26-D"
        b, a = orderbook_mid(ticker)
        # 0 <= spread: crossed/inverted books (a < b) are not quotable —
        # a negative "spread" would otherwise pass and mint a phantom mid.
        if b is None or a is None or not (0 <= (a - b) <= MAX_SPREAD_C):
            detail[st] = "no quotable -26-D leg"
            continue
        probs[st] = (b + a) / 200
        detail[st] = f"kalshi mid {probs[st]:.3f}"
    return probs, detail


def kalshi_control_mid():
    """Kalshi CONTROLS-2026-D executable mid (Dems win Senate), if quotable."""
    b, a = orderbook_mid("CONTROLS-2026-D")
    if b is None or a is None:
        return None, "no quotes"
    if 0 <= (a - b) <= MAX_SPREAD_C:
        return (b + a) / 200, "quotable"
    return None, "spread too wide"


def polymarket_control():
    """Polymarket 'Which party will win the Senate in 2026?' Dem mid."""
    try:
        req = urllib.request.Request(
            GAMMA + "/public-search?q=" +
            "Which%20party%20will%20win%20the%20Senate%20in%202026%3F",
            headers={"User-Agent": "Mozilla/5.0"})
        d = json.load(urllib.request.urlopen(req, timeout=30))
        evs = d if isinstance(d, list) else d.get("events", [])
        for e in evs:
            if "Senate in 2026" not in e.get("title", ""):
                continue
            for m in e.get("markets", []):
                if m.get("groupItemTitle") == "Democratic Party":
                    bb, ba = m.get("bestBid"), m.get("bestAsk")
                    if bb is not None and ba is not None:
                        return (float(bb) + float(ba)) / 2, "quotable"
            # no Dem leg in this event — keep searching other events
        return None, "not found or not quotable"
    except Exception as e:
        return None, f"fetch error: {e}"


def simulate(probs, rho, n_sims=N_SIMS, seed=7):
    """Gaussian-copula seat simulation. Returns list of Dem seat totals."""
    rng = random.Random(seed)
    states = list(probs.keys())
    thr = [NORM.inv_cdf(min(max(p, 1e-6), 1 - 1e-6)) for p in
           (probs[s] for s in states)]
    sq, sq1 = math.sqrt(rho), math.sqrt(1 - rho)
    totals = []
    for _ in range(n_sims):
        b = rng.gauss(0, 1)
        seats = FIXED_D
        for t in thr:
            if sq * b + sq1 * rng.gauss(0, 1) < t:
                seats += 1
        totals.append(seats)
    return totals


def implied_control(probs, rho):
    totals = simulate(probs, rho)
    return sum(1 for s in totals if s >= CONTROL_NEED) / len(totals), totals


def seat_distribution(probs, rho, n_sims=N_SIMS, seed=7):
    """P(Dem seats = k) for k in 40..60 — for T-002 ladder comparison."""
    from collections import Counter
    totals = simulate(probs, rho, n_sims=n_sims, seed=seed)
    n = len(totals)
    return {k: Counter(totals)[k] / n for k in range(40, 61)}


def r_seat_ladder_fairs(probs, rho=0.65, n_sims=N_SIMS, seed=7):
    """Return exact T-001 Dem control fair and T-002 R-seat ladder fairs
    (B45: R<=44, E45..E57: R==k, A57: R>=58) from a single simulation draw."""
    from collections import Counter
    totals = simulate(probs, rho, n_sims=n_sims, seed=seed)
    n = len(totals)
    counts = Counter(totals)
    control_dem = sum(1 for s in totals if s >= CONTROL_NEED) / n
    ladder = {"B45": sum(1 for s in totals if (100 - s) <= 44) / n}
    for rk in range(45, 58):
        ladder[f"E{rk}"] = counts[100 - rk] / n
    ladder["A57"] = sum(1 for s in totals if (100 - s) >= 58) / n
    return control_dem, ladder


def assemble_probs():
    """Market probs where quotable, holder-priors elsewhere. Returns
    (probs, detail, missing_competitive)."""
    mkt, detail = kalshi_race_probs()
    probs, missing = {}, []
    for st, holder in SEATS_UP.items():
        if st in mkt:
            probs[st] = mkt[st]
        else:
            probs[st] = SAFE_PRIOR[holder]
            if st in COMPETITIVE:
                missing.append(st)
    return probs, detail, missing


def report(probs, label, rhos=(0.0, 0.5, 0.65, 0.8)):
    print(f"--- {label} ---")
    lines = []
    for rho in rhos:
        p, totals = implied_control(probs, rho)
        mean_seats = sum(totals) / len(totals)
        p52 = sum(1 for s in totals if s >= 52) / len(totals)
        lines.append(f"  rho={rho:<4} P(Dem control)={p:6.1%}  "
                     f"mean Dem seats={mean_seats:5.1f}  P(52+)={p52:6.1%}")
    print("\n".join(lines))
    return lines


def demo():
    print("DEMO — SYNTHETIC race probs (illustrative only, NOT market data)\n")
    synth = {st: SAFE_PRIOR[h] for st, h in SEATS_UP.items()}
    synth.update({"TX": 0.35, "NC": 0.42, "GA": 0.52, "MI": 0.48,
                  "ME": 0.45, "AK": 0.30, "IA": 0.35, "OHs": 0.40,
                  "MN": 0.75, "NH": 0.70, "VA": 0.80, "CO": 0.78,
                  "NM": 0.72, "FLs": 0.15})
    report(synth, "implied control vs latent correlation")
    print("\nVinny's question: how much does TX (Talarico) move the needle?")
    print("P(Dem control) as P(Talarico wins TX) varies, rho=0.65:")
    for ptx in (0.10, 0.20, 0.35, 0.50, 0.65):
        s2 = dict(synth)
        s2["TX"] = ptx
        p, _ = implied_control(s2, 0.65)
        print(f"  P(TX dem)={ptx:4.0%} -> P(Dem control)={p:6.1%}")
    print("\nSame, but races INDEPENDENT (rho=0) — the mistake to avoid:")
    for ptx in (0.10, 0.35, 0.65):
        s2 = dict(synth)
        s2["TX"] = ptx
        p, _ = implied_control(s2, 0.0)
        print(f"  P(TX dem)={ptx:4.0%} -> P(Dem control)={p:6.1%}")


def main():
    if "--demo" in sys.argv:
        demo()
        return
    if "--dist" in sys.argv:
        # T-002: print model-implied P(Dem seats = k); compare vs RSENATESEATS legs
        probs, detail, missing = assemble_probs()
        n_mkt = sum(1 for st in SEATS_UP if "kalshi mid" in detail.get(st, ""))
        print(f"# coverage: {n_mkt}/{len(SEATS_UP)} Kalshi quotes "
              f"(missing competitive: {sorted(missing)})")
        for rho in (0.5, 0.65, 0.8):
            ctrl, ladder = r_seat_ladder_fairs(probs, rho=rho)
            print(f"# rho={rho} (P(Dem control)={ctrl:.4f}) -> P(R seats=k) [R = 100 - D]:")
            print(f"  B45 (R<=44): {ladder['B45']:6.2%}")
            for rk in range(45, 58):
                print(f"  R={rk}:        {ladder[f'E{rk}']:6.2%}")
            print(f"  A57 (R>=58): {ladder['A57']:6.2%}")
        return

    probs, detail, missing = assemble_probs()
    n_mkt = sum(1 for st in SEATS_UP if "kalshi mid" in detail.get(st, ""))
    print(f"Race inputs: {n_mkt}/{len(SEATS_UP)} from Kalshi quotes, "
          f"rest holder-party priors.")
    if missing:
        print(f"WARNING: {len(missing)} COMPETITIVE races lack market data "
              f"and use priors: {sorted(missing)}")
        print("Implied number below is prior-assisted, not a trading signal.")
    for st in sorted(probs):
        flag = " *MKT*" if "kalshi mid" in detail.get(st, "") else " (prior)"
        print(f"  {st:>4}: p_D={probs[st]:.3f}{flag}")
    print()
    report(probs, "implied control vs latent correlation")
    kc, knote = kalshi_control_mid()
    pc, pnote = polymarket_control()
    print(f"\nKalshi CONTROLS-2026-D: "
          f"{f'{kc:.1%}' if kc else knote}")
    print(f"Polymarket Senate-2026 Dem: "
          f"{f'{pc:.1%}' if pc else pnote}")
    print("\n(Silver Bulletin FLIPR Deluxe sanity benchmark, late Sept: ~60-65%.)")


if __name__ == "__main__":
    main()

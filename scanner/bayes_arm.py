#!/usr/bin/env python3
"""bayes_arm.py — Bayesian probationary arming for short-fuse catalysts.

The standard PAPER -> ARMED path needs >=10 paper trades, which is
infeasible when the catalyst is <4 weeks out (e.g. the Nov 3 midterms).
This module implements the probationary alternative (methodology.md
section 2b, PROPOSED):

  Prior (skeptical, pre-registered)
      Edge theta (cents/contract, net of realistic fees) ~ N(0, 3^2).
      The market is efficient until data says otherwise. An
      empirical-Bayes prior taken from a RELATED thesis's calibration
      history is allowed, but must be named and justified; "strong
      conviction" is not a prior.

  Likelihood
      Paper edge observations x_i (realized or marked-to-market, net of
      fees), each x_i ~ N(theta, sigma_i^2). sigma_i is the measurement
      noise you declare up front (default 2c for spread-crossing screens).

  Posterior (conjugate normal-normal)
      1/s_n^2 = 1/s_0^2 + sum(1/s_i^2)
      m_n     = s_n^2 * (m_0/s_0^2 + sum(x_i/s_i^2))

  Arm rule (ALL must hold)
      1. posterior mean m_n >= 2.0c  (economically meaningful, as usual)
      2. P(theta > 0) = Phi(m_n / s_n) >= 0.70
      3. Monte Carlo: over the planned probationary book,
         P(total loss > $10) <= 5%  (20k paths; each path draws theta
         from the posterior, converts to a true win prob, then draws
         the binary outcome -- so outcome variance, the dominant risk,
         is honestly represented)
      4. Factor caps: positions are tagged with risk factors
         (e.g. midterm-2026-poll-error, fomc-2026-10). Within a factor
         we assume rho = 1 (no diversification credit without data).
         Per-factor probationary max-loss <= $10; total probationary
         max-loss <= $25. Probationary orders are half-size:
         $2.50 notional / 5 contracts, inside the standard guardrails.

  Expiry + learning
      Probationary status dies at the catalyst. The realized edge is
      scored into the calibration ledger and becomes the empirical
      prior for the next thesis in the same family. Each election is
      unique; the prior is where the lessons live.

Usage:
  bayes_arm.py --demo            worked example on synthetic data
  bayes_arm.py --brief plan.json run the arm check on a real plan file
               (see --demo output for the schema)
"""
import json
import math
import random
import sys

PHI = lambda z: 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))

PRIOR_MU = 0.0      # skeptical: no edge until data
PRIOR_SIGMA = 3.0   # ...but a 6c edge is a 2-sigma surprise, allowed
ARM_MEAN_MIN = 2.0  # cents, net of fees (same economic bar as full arming)
ARM_PPOS_MIN = 0.70
MC_PATHS = 20000
MC_LOSS_LIMIT = 10.0   # dollars
MC_LOSS_PROB_MAX = 0.05
FACTOR_CAP = 10.0      # dollars of max-loss per risk factor
BOOK_CAP = 25.0        # dollars of probationary max-loss, whole book
PROB_NOTIONAL_MAX = 2.50
PROB_CONTRACTS_MAX = 5


def update_posterior(prior_mu=PRIOR_MU, prior_sigma=PRIOR_SIGMA,
                     observations=(), obs_sigma=2.0):
    """Conjugate normal-normal update. observations: iterable of (x, sigma)
    or bare x (uses obs_sigma). Returns (m_n, s_n)."""
    prec = 1.0 / prior_sigma ** 2
    wsum = prior_mu / prior_sigma ** 2
    for o in observations:
        x, s = (o if isinstance(o, (tuple, list)) else (o, obs_sigma))
        prec += 1.0 / s ** 2
        wsum += x / s ** 2
    s_n = math.sqrt(1.0 / prec)
    return wsum * s_n ** 2, s_n


def arm_check(m_n, s_n):
    ppos = PHI(m_n / s_n)
    ok = (m_n >= ARM_MEAN_MIN) and (ppos >= ARM_PPOS_MIN)
    return {"posterior_mean_c": round(m_n, 2),
            "posterior_sd_c": round(s_n, 2),
            "p_positive": round(ppos, 3),
            "mean_gate": m_n >= ARM_MEAN_MIN,
            "confidence_gate": ppos >= ARM_PPOS_MIN,
            "arm": ok}


def simulate_book(positions, n_paths=MC_PATHS, seed=7):
    """positions: list of dicts with
         name, entry_c (our buy price), contracts, fee_c,
         post_mu_c, post_sd_c (edge posterior), factors [..]
       Within a shared primary risk factor, rho = 1 (shared latent z and
       uniform u draw so correlated positions win/lose together).
       Returns P&L percentiles and P(loss > MC_LOSS_LIMIT)."""
    if not positions or n_paths <= 0:
        return {"p05": 0.0, "p25": 0.0, "p50": 0.0, "p75": 0.0, "p95": 0.0,
                "mean": 0.0, "p_loss_gt_10": 0.0, "mc_gate": True}
    rng = random.Random(seed)
    losses = 0
    pnls = []
    for _ in range(n_paths):
        total = 0.0
        factor_draws = {}
        for idx, p in enumerate(positions):
            factors = p.get("factors") or [f"_pos_{idx}"]
            primary_factor = factors[0]
            if primary_factor not in factor_draws:
                factor_draws[primary_factor] = (rng.gauss(0.0, 1.0), rng.random())
            z_f, u_f = factor_draws[primary_factor]
            theta = p["post_mu_c"] + p["post_sd_c"] * z_f  # true edge, c
            # edge = 100*w - entry - fee  =>  w = (theta + entry + fee)/100
            w = (theta + p["entry_c"] + p.get("fee_c", 0.0)) / 100.0
            w = min(0.99, max(0.01, w))
            win = u_f < w
            if win:
                total += p["contracts"] * (100 - p["entry_c"] - p.get("fee_c", 0.0)) / 100.0
            else:
                total -= p["contracts"] * (p["entry_c"] + p.get("fee_c", 0.0)) / 100.0
        pnls.append(total)
        if total < -MC_LOSS_LIMIT:
            losses += 1
    pnls.sort()
    q = lambda f: pnls[min(len(pnls) - 1, max(0, int(f * n_paths)))]
    return {"p05": round(q(0.05), 2), "p25": round(q(0.25), 2),
            "p50": round(q(0.50), 2), "p75": round(q(0.75), 2),
            "p95": round(q(0.95), 2),
            "mean": round(sum(pnls) / n_paths, 2),
            "p_loss_gt_10": round(losses / n_paths, 4),
            "mc_gate": losses / n_paths <= MC_LOSS_PROB_MAX}


def factor_exposure(positions):
    """Max-loss per risk factor, assuming rho=1 within a factor."""
    exp = {}
    for p in positions:
        maxloss = p["contracts"] * (p["entry_c"] + p["fee_c"]) / 100.0
        for f in p.get("factors", ["uncategorized"]):
            exp[f] = exp.get(f, 0.0) + maxloss
    total = sum(p["contracts"] * (p["entry_c"] + p["fee_c"]) / 100.0
                for p in positions)
    return {"per_factor": {k: round(v, 2) for k, v in exp.items()},
            "total": round(total, 2),
            "factor_gate": all(v <= FACTOR_CAP for v in exp.values()),
            "book_gate": total <= BOOK_CAP}


def size_gate(positions):
    ok = all(p["contracts"] * (p["entry_c"] + p.get("fee_c", 0.0)) / 100.0 <= PROB_NOTIONAL_MAX
             and p["contracts"] <= PROB_CONTRACTS_MAX for p in positions)
    return {"half_size_gate": ok,
            "note": f"probationary limits: ${PROB_NOTIONAL_MAX}/order, "
                    f"{PROB_CONTRACTS_MAX} contracts/order"}


def brief(plan):
    """plan: {thesis, catalyst, prior:{mu,sigma}, observations:[[x,sigma]..],
              positions:[...]}. Returns the full arming brief dict."""
    pr = plan.get("prior", {})
    m_n, s_n = update_posterior(pr.get("mu", PRIOR_MU),
                                pr.get("sigma", PRIOR_SIGMA),
                                plan.get("observations", []))
    ac = arm_check(m_n, s_n)
    positions = [
        {"post_mu_c": m_n, "post_sd_c": s_n, **p}
        for p in plan.get("positions", [])
    ]
    mc = simulate_book(positions)
    fe = factor_exposure(positions)
    sg = size_gate(positions)
    gates = [ac["arm"], mc["mc_gate"], fe["factor_gate"], fe["book_gate"],
             sg["half_size_gate"]]
    return {"thesis": plan.get("thesis"), "catalyst": plan.get("catalyst"),
            "n_observations": len(plan.get("observations", [])),
            "posterior": ac, "monte_carlo": mc, "factors": fe,
            "sizing": sg,
            "PROBATIONARY_ARM": all(gates)}



def demo():
    # Scenario A (fails): OH-special pair shows a modest ~2c gap on 4 screens.
    # The skeptical prior correctly refuses: not enough evidence.
    plan_a = {
        "thesis": "T-003-OH (demo A: insufficient evidence)",
        "catalyst": "2026-11-03 OH Senate special",
        "prior": {"mu": 0.0, "sigma": 3.0,
                  "note": "skeptical default; market efficient until data"},
        "observations": [[3.1, 2.0], [2.4, 2.0], [3.8, 2.0], [-0.5, 2.0]],
        "positions": [
            {"name": "OH special pair, dir B x5",
             "entry_c": 57, "contracts": 5, "fee_c": 2.0,
             "factors": ["midterm-2026-poll-error", "t003-pairs"]},
        ],
    }
    # Scenario B (passes): 6 screens, persistent ~3c gap, half-size orders.
    plan_b = {
        "thesis": "T-003-OH (demo B: armable)",
        "catalyst": "2026-11-03 OH Senate special",
        "prior": {"mu": 0.0, "sigma": 3.0,
                  "note": "skeptical default; market efficient until data"},
        "observations": [[3.1, 2.0], [2.4, 2.0], [3.8, 2.0], [2.9, 2.0],
                         [3.3, 2.0], [2.1, 2.0]],
        "positions": [
            {"name": "OH special pair, dir B x4",
             "entry_c": 57, "contracts": 4, "fee_c": 2.0,
             "factors": ["midterm-2026-poll-error", "t003-pairs"]},
            {"name": "GA pair x2",
             "entry_c": 95, "contracts": 2, "fee_c": 1.0,
             "factors": ["midterm-2026-poll-error", "t003-pairs"]},
        ],
    }
    for plan in (plan_a, plan_b):
        b = brief(plan)
        s = b["posterior"]
        print(f"=== {b['thesis']}")
        print(f"posterior mean {s['posterior_mean_c']}c, "
              f"P(edge>0)={s['p_positive']}, arm={s['arm']}")
        print(f"MC: P(loss>$10)={b['monte_carlo']['p_loss_gt_10']}, "
              f"p05={b['monte_carlo']['p05']}")
        print(f"factors: {b['factors']['per_factor']}, "
              f"gates: mc={b['monte_carlo']['mc_gate']} "
              f"factor={b['factors']['factor_gate']} "
              f"size={b['sizing']['half_size_gate']}")
        print(f"PROBATIONARY_ARM = {b['PROBATIONARY_ARM']}\n")
    print("Plan schema: {thesis, catalyst, prior:{mu,sigma,note}, "
          "observations:[[edge_c, sigma_c], ...], positions:[{name, entry_c, "
          "contracts, fee_c, factors:[...], post_mu_c, post_sd_c}]}")


def main():
    args = sys.argv[1:]
    if "--demo" in args:
        return demo()
    if "--brief" in args:
        plan = json.loads(open(args[args.index("--brief") + 1]).read())
        print(json.dumps(brief(plan), indent=2))
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()

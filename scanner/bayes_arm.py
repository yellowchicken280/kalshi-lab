#!/usr/bin/env python3
"""bayes_arm.py — Bayesian probationary arming for short-fuse catalysts.

The standard PAPER -> ARMED path needs >=10 paper trades, which is
infeasible when the catalyst is <4 weeks out (e.g. the Nov 3 midterms).
This module implements the probationary alternative (methodology.md
section 2b, ACTIVE):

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

  Arm rule (ALL must hold; re-denominated 2026-10-21, methodology SS2b/SS6)
      1. posterior mean m_n > 0c net of fees  (the +EV bar)
      2. P(theta > 0) = Phi(m_n / s_n) >= 0.70
      3. Monte Carlo: over the planned probationary book,
         P(total loss > 5% of portfolio value) <= 5%  (20k paths; each
         path draws theta from the posterior, converts to a true win
         prob, then draws the binary outcome -- so outcome variance,
         the dominant risk, is honestly represented)
      4. Factor caps: positions are tagged with risk factors
         (e.g. midterm-2026-poll-error, fomc-2026-10). Within a factor
         we assume rho = 1 (no diversification credit without data).
         Per-factor max-loss <= max(5% of portfolio, $5) -- the SAME
         bucket the live harnesses enforce; there is no separate book
         cap. Probationary positions are half-size: per-position
         max-loss <= max(2.5% of portfolio, $2.50).

  Expiry + learning
      Probationary status dies at the catalyst. The realized edge is
      scored into the calibration ledger and becomes the empirical
      prior for the next thesis in the same family. Each election is
      unique; the prior is where the lessons live.

Usage:
  bayes_arm.py --demo            worked example on synthetic data
  bayes_arm.py --brief plan.json [--portfolio-cents N]
               run the arm check on a real plan file (see --demo output
               for the schema). Portfolio value: --portfolio-cents wins,
               then plan["portfolio_cents"], then a live Kalshi balance
               read; if none works, the tool errors and asks for the flag.
"""
import json
import math
import random
import sys
from pathlib import Path

PHI = lambda z: 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))

PRIOR_MU = 0.0      # skeptical: no edge until data
PRIOR_SIGMA = 3.0   # ...but a 6c edge is a 2-sigma surprise, allowed
ARM_MEAN_MIN = 0.0  # arm requires posterior mean STRICTLY > this (the
                    # +EV bar, 2026-10-21: plus-EV after fees, no floor)
ARM_PPOS_MIN = 0.70
MC_PATHS = 20000
MC_LOSS_PCT = 5.0        # MC gate: P(loss > 5% of portfolio) <= 5%
MC_LOSS_PROB_MAX = 0.05
CAP_PCT = 5.0            # factor bucket cap, % of portfolio (floor $5)
PROB_CAP_PCT = 2.5       # probationary per-position cap, % (floor $2.50)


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
    mean_ok = m_n > ARM_MEAN_MIN  # strictly plus-EV, per the 2026-10-21 bar
    ok = mean_ok and (ppos >= ARM_PPOS_MIN)
    return {"posterior_mean_c": round(m_n, 2),
            "posterior_sd_c": round(s_n, 2),
            "p_positive": round(ppos, 3),
            "mean_gate": mean_ok,
            "confidence_gate": ppos >= ARM_PPOS_MIN,
            "arm": ok}


def simulate_book(positions, loss_limit_dollars, n_paths=MC_PATHS, seed=7):
    """positions: list of dicts with
         name, entry_c (our buy price), contracts, fee_c,
         post_mu_c, post_sd_c (edge posterior), factors [..]
       Returns P&L percentiles and P(loss > loss_limit_dollars).
       Positions sharing a factor share the same uniform draw (rho=1 within a factor)."""
    rng = random.Random(seed)
    losses = 0
    pnls = []
    for _ in range(n_paths):
        total = 0.0
        factor_z = {}
        factor_u = {}
        for p in positions:
            f0 = (p.get("factors") or [None])[0]
            if f0 is not None:
                z = factor_z.setdefault(f0, rng.gauss(0.0, 1.0))
                u = factor_u.setdefault(f0, rng.random())
            else:
                z, u = rng.gauss(0.0, 1.0), rng.random()
            theta = p["post_mu_c"] + p["post_sd_c"] * z  # true edge, c
            # edge = 100*w - entry - fee  =>  w = (theta + entry + fee)/100
            w = (theta + p["entry_c"] + p["fee_c"]) / 100.0
            w = min(0.99, max(0.01, w))
            win = u < w
            if win:
                total += p["contracts"] * (100 - p["entry_c"] - p["fee_c"]) / 100.0
            else:
                total -= p["contracts"] * (p["entry_c"] + p["fee_c"]) / 100.0
        pnls.append(total)
        if total < -loss_limit_dollars:
            losses += 1
    pnls.sort()
    q = lambda f: pnls[int(f * n_paths)]
    return {"p05": round(q(0.05), 2), "p25": round(q(0.25), 2),
            "p50": round(q(0.50), 2), "p75": round(q(0.75), 2),
            "p95": round(q(0.95), 2),
            "mean": round(sum(pnls) / n_paths, 2),
            "loss_limit_dollars": round(loss_limit_dollars, 2),
            "p_loss_gt_limit": round(losses / n_paths, 4),
            "mc_gate": losses / n_paths <= MC_LOSS_PROB_MAX}


def _cap_dollars(portfolio_cents, pct):
    """The §6 cap shape in dollars: max(pct% of portfolio, pct*100
    cents) — $5 floor at 5%, $2.50 at 2.5%."""
    return max(pct / 100.0 * portfolio_cents, pct * 100.0) / 100.0


def factor_exposure(positions, portfolio_cents):
    """Max-loss per risk factor, assuming rho=1 within a factor.
    Gate: every factor <= the unified 5% bucket cap. (No separate book
    cap since 2026-10-21: the bucket IS the book-level control.)"""
    cap = _cap_dollars(portfolio_cents, CAP_PCT)
    exp = {}
    for p in positions:
        maxloss = p["contracts"] * (p["entry_c"] + p["fee_c"]) / 100.0
        for f in p.get("factors", ["uncategorized"]):
            exp[f] = exp.get(f, 0.0) + maxloss
    return {"per_factor": {k: round(v, 2) for k, v in exp.items()},
            "factor_cap_dollars": round(cap, 2),
            "factor_gate": all(v <= cap for v in exp.values())}


def size_gate(positions, portfolio_cents):
    cap = _cap_dollars(portfolio_cents, PROB_CAP_PCT)
    ok = all(p["contracts"] * (p["entry_c"] + p.get("fee_c", 0.0)) / 100.0
             <= cap for p in positions)
    return {"half_size_gate": ok,
            "note": f"probationary per-position cap: max(2.5% of "
                    f"portfolio, $2.50) = ${cap:.2f}"}


def _kalshi_portfolio_cents():
    """Best-effort live Kalshi portfolio value (cash + position value,
    cents) via the prod client; None when keys/client are unavailable."""
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
        from kalshi_client import KalshiClient
        key_id = json.loads(
            (Path.home() / ".kalshi" / "prod-key.json").read_text())["key_id"]
        c = KalshiClient(env="prod", key_id=key_id,
                         key_path=str(Path.home() / ".kalshi" / "prod-key.pem"))
        b = c.get_balance()
        bal = b.get("balance")
        if bal is None:
            bal = int(round(float(b.get("balance_dollars", 0)) * 100))
        return int(bal) + int(b.get("portfolio_value") or 0)
    except Exception:
        return None


def brief(plan, portfolio_cents=None):
    """plan: {thesis, catalyst, prior:{mu,sigma}, observations:[[x,sigma]..],
              positions:[...], portfolio_cents (optional)}.
    Returns the full arming brief dict."""
    if portfolio_cents is None:
        portfolio_cents = plan.get("portfolio_cents")
    if portfolio_cents is None:
        portfolio_cents = _kalshi_portfolio_cents()
    if portfolio_cents is None:
        sys.exit("portfolio value unknown: pass --portfolio-cents or add "
                 "portfolio_cents to the plan (the §2b loss, factor, and "
                 "size gates are all denominated on it)")
    portfolio_cents = float(portfolio_cents)
    pr = plan.get("prior", {})
    m_n, s_n = update_posterior(pr.get("mu", PRIOR_MU),
                                pr.get("sigma", PRIOR_SIGMA),
                                plan.get("observations", []))
    ac = arm_check(m_n, s_n)
    for p in plan["positions"]:
        p.setdefault("post_mu_c", m_n)
        p.setdefault("post_sd_c", s_n)
    loss_limit = MC_LOSS_PCT / 100.0 * portfolio_cents / 100.0  # dollars
    mc = simulate_book(plan["positions"], loss_limit)
    fe = factor_exposure(plan["positions"], portfolio_cents)
    sg = size_gate(plan["positions"], portfolio_cents)
    gates = [ac["arm"], mc["mc_gate"], fe["factor_gate"],
             sg["half_size_gate"]]
    return {"thesis": plan.get("thesis"), "catalyst": plan.get("catalyst"),
            "portfolio_cents": portfolio_cents,
            "n_observations": len(plan.get("observations", [])),
            "posterior": ac, "monte_carlo": mc, "factors": fe,
            "sizing": sg,
            "PROBATIONARY_ARM": all(gates)}


def demo():
    # Synthetic $300 portfolio for the %-denominated gates.
    demo_portfolio_c = 30000
    # Scenario A (fails): 4 screens, mixed signs — the posterior straddles
    # zero. Even under the +EV bar the confidence gate refuses a coin
    # flip: not enough evidence is not enough evidence.
    plan_a = {
        "thesis": "T-003-OH (demo A: insufficient evidence)",
        "catalyst": "2026-11-03 OH Senate special",
        "prior": {"mu": 0.0, "sigma": 3.0,
                  "note": "skeptical default; market efficient until data"},
        "observations": [[3.1, 2.0], [-1.5, 2.0], [0.8, 2.0], [-2.6, 2.0]],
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
        b = brief(plan, portfolio_cents=demo_portfolio_c)
        s = b["posterior"]
        print(f"=== {b['thesis']}")
        print(f"posterior mean {s['posterior_mean_c']}c, "
              f"P(edge>0)={s['p_positive']}, arm={s['arm']}")
        print(f"MC: P(loss>${b['monte_carlo']['loss_limit_dollars']})="
              f"{b['monte_carlo']['p_loss_gt_limit']}, "
              f"p05={b['monte_carlo']['p05']}")
        print(f"factors: {b['factors']['per_factor']} "
              f"(cap ${b['factors']['factor_cap_dollars']}), "
              f"gates: mc={b['monte_carlo']['mc_gate']} "
              f"factor={b['factors']['factor_gate']} "
              f"size={b['sizing']['half_size_gate']}")
        print(f"PROBATIONARY_ARM = {b['PROBATIONARY_ARM']}\n")
    print("Plan schema: {thesis, catalyst, prior:{mu,sigma,note}, "
          "observations:[[edge_c, sigma_c], ...], positions:[{name, entry_c, "
          "contracts, fee_c, factors:[...], post_mu_c, post_sd_c}], "
          "portfolio_cents (optional)}")


def main():
    args = sys.argv[1:]
    if "--demo" in args:
        return demo()
    if "--brief" in args:
        plan = json.loads(open(args[args.index("--brief") + 1]).read())
        pc = None
        if "--portfolio-cents" in args:
            pc = float(args[args.index("--portfolio-cents") + 1])
        print(json.dumps(brief(plan, portfolio_cents=pc), indent=2))
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()

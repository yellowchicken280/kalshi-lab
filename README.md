# kalshi-lab

Agentic prediction-market experiments on Kalshi. Measure everything, write a
thesis before every trade, and let the harness enforce the guardrails.

Live auto-trading is ARMED (approved 2026-10-02): the 2h thesis watch may
place real-money orders on LIVE-ARMED theses, inside coded limits.

## Working in an AI coding CLI

This repo is set up to work under a coding CLI (Claude Code,
Antigravity, or similar), two ways — see `CLI_HANDOFF.md` for the full
handoff, feasibility notes, and the secrets inventory:

- **Hybrid (default):** the CLI does code work on a branch; Muse keeps
  running the five scheduled jobs. Branch rules: `git fetch` before
  branching, push to a branch never main, Muse + Gemini review the
  diff on the VM before merge.
- **Full migration:** the five jobs live verbatim in `scanner/jobs/`
  with a runner at `scanner/run_job.sh` — a CLI agent can run the
  daily harness independently once its machine has the keys (Kalshi,
  Odds API, Gemini, Polymarket US, GCP) and the CA egress tunnel. Move
  the read-only jobs first; the live 2h watch moves last, only on
  Vinny's call, after a week of shadow runs.

A CLI agent starts at `CLAUDE.md` (repo root), which points at the
vault, the rulebook, and the job files.

## Agent context vault

`vault/` holds portable agent context (profile, working norms, project
briefs, communication style configs for Claude Code / Antigravity). Any AI
agent can read it to pick up context; see `vault/README.md` and
`vault/AGENTS.md` for the read/write-back rules. No secrets ever go in it.

## Setup

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

Copy `config.example.json` to `config.json` and add your key id.
Keys live at `~/.kalshi/` (chmod 600) — demo and prod — and never enter this
repo, chat, memory, or logs.

## Layout

- `kalshi_client.py` — minimal signed REST client (demo + prod envs, RSA-PSS auth)
- `scanner/live_trade.py` — PROD-only harness (refuses demo). Coded guardrails
  (2026-10-21 sizing reset, methodology §6): position/factor max loss
  ≤ max(5% of venue portfolio, $5) via shared `scanner/sizing.py` +
  `scanner/factors.json`; daily realized-loss kill at max($10, 10% of
  portfolio); kill switch at `~/.kalshi/kill_switch`, dry-run default,
  `--marketable` (real book must show contra-side size at-or-better, no blind
  resting orders). Journal: `scanner/results/live_trades.jsonl`
- `scanner/paper_trade.py` — DEMO-only harness (hard-refuses prod). The lab
  notebook: demo fills on thin legs are not trustworthy, so demo P&L is never
  quoted as evidence. Journal: `scanner/results/paper_trades.jsonl`
- `scanner/theses.md` — every order needs a written `T-NNN` thesis from this
  file; live orders additionally need the thesis under LIVE-ARMED
- `scanner/senate_model.py` — Gaussian-copula Senate model (per-race Dem win
  probs, rho=0.65); backs T-001 (control) and T-002 (seat ladder)
- `scanner/clv_tracker.py` — Kalshi NFL moneylines vs devigged sportsbook
  consensus; snapshots, settlement, and hypothetical-P&L reporting (T-008)
- `scanner/calibration.py` — (fair_prob, market_prob) ledger per
  (thesis, ticker); Brier / log-loss / ECE, model vs market
- `scanner/second_opinion.py` — Gemini second opinion: red-team reviews and
  independent fair values (`T-NNN-gemini` rows in the calibration ledger)
- `scanner/scan.py`, `linkcheck.py`, `odds_compare.py`,
  `polymarket_compare.py`, `tennis_clv.py`, `catalysts.py`,
  `watch_quotes.py`, `discover.py` (on-demand only), `sharp_tracker.py`,
  `series_census.py` — measurement and discovery tooling
- `scanner/hypotheses.md` — research ledger (hypotheses never imply trades)

## Safety rules

1. Two books, never mixed: `live_trade.py` is prod-only by construction,
   `paper_trade.py` is demo-only by construction.
2. Live auto-trading runs only on LIVE-ARMED theses, inside the harness's
   coded limits (above). The kill switch halts both books immediately.
3. Every order needs a written thesis; every thesis states its edge, trigger,
   and invalidation. No thesis, no trade.
4. Auto mode only takes marketable fills — never rest blind on a thin book.
5. Keys never enter chat, memory, logs, or this repo. The Secure Vault
   declines Kalshi (per-request RSA signing), so key files stay chmod 600
   under `~/.kalshi/` and are revokable from Kalshi Settings → API Keys.

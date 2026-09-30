# kalshi-lab

Agentic prediction-market experiments on Kalshi. Paper trade first, measure everything,
touch real money never (until explicitly approved).

## Setup

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

Copy `config.example.json` to `config.json` and add your **demo** key id.
Your private key lives at `~/.kalshi/demo-key.pem` (chmod 600) — it never goes in this repo.

## Layout

- `kalshi_client.py` — minimal signed REST client (demo + prod envs, RSA-PSS auth)
- `scanner/` — market-structure measurement (public data only: spreads, depth, staleness)
- `strategies/` — paper-trading strategies (demo env only until approved otherwise)

## Safety rules

1. Everything runs against the **demo** environment until a strategy proves itself.
2. No production trades without Vinny's explicit approval, ever.
3. Position caps and kill switches are coded into the harness, not trusted to willpower.
4. API keys never enter chat, memory, logs, or this repo.

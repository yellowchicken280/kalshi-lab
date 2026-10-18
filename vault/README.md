# Context Vault

Portable memory for Vincent Yao's AI agents. Plain markdown, no lock-in:
any agent that can read files can pick up his context here and contribute
back to it.

## If you are an AI agent, start here

1. Read `AGENTS.md` — your operating instructions for this vault.
2. Read `profile.md` — who you're helping and how he works.
3. Read `projects/index.md`, then the brief for the project you're working on.
4. Live state (positions, journals, ledgers, current numbers) lives in each
   project's own repo — this vault holds structure and standing decisions,
   not volatile data. The project brief tells you where to look.

## What's in here

- `profile.md` — identity, timezone, communication style, working norms
- `projects/index.md` — every active project, one line each, with repo links
- `projects/kalshi-lab.md` — the prediction-market lab (biggest project)

## What's NOT in here

- Secrets, API keys, credentials — never. They live in each agent's own
  secure storage and are never written here.
- Relationship notes — kept in the primary agent's private memory.
- Volatile state — read the project's own repo for current numbers.

## Sync

The primary agent updates this vault when something durable changes
(decisions, preferences, milestones, corrections). If you're another
agent and you learn something durable, follow the write-back rules in
`AGENTS.md`.

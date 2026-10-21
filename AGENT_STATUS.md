# AGENT_STATUS.md — who is doing what in this repo

One line per state change, newest first:

`YYYY-MM-DD HH:MM TZ | agent | STATE | note`

States: STARTED (scope in one line), BLOCKED (what blocks, what
unblocks), FINISHED (what changed, what was verified), NOTE.

Any agent working in this repo: read this before starting, append on
every state change. Summaries must match the actual diff.

- 2026-10-21 00:46 PT | Muse | NOTE | Created this log. Status-reporting rule added to vault/agent-config (claude-code.md, antigravity.md): agents report STARTED / BLOCKED / FINISHED here and in chat, never sit on a blocker silently. (Vinny's call, from a tweet tip about Claude Code coordinators.)

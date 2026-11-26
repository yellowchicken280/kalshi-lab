#!/usr/bin/env python3
"""review_code.py — Gemini code review on uncommitted or range diffs.

Vinny's rule (2026-10-14): every new code addition gets a review
before it ships — Hydrogen from Nov 25, 2026 (model routing: Hydrogen
scores 51 on the AA index vs Argon's 50, $1.50/$7.50 flat — Argon-class
judgment at half the Dec Carbon/Argon price). Run this before `git commit`;
address BLOCKERs, use judgment on MINORs. Full transcript lands in
~/workspace/kalshi/gemini_logs/ per the standing transcript rule.

Usage:
  review_code.py [--staged] [--range HEAD~1..HEAD] [--label short-name]
Default reviews the unstaged+staged working-tree diff (i.e. what a commit
would include). --staged reviews only staged changes.
"""
import argparse
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
REPO = BASE.parent
GEMINI_ASK = Path.home() / "workspace" / "skills" / "gemini" / "bin" / "gemini_ask.py"
LOGDIR = REPO / "gemini_logs"
# Reviewer model (model routing, 2026-11-25): gemini-4-hydrogen — AA index
# 51 vs Argon 50, $1.50/$7.50 flat, half the Dec 1 Carbon/Argon price.
# Argon was the lab's reviewer for months and caught real bugs; Hydrogen
# is Argon-class. Reviews run at LOW thinking (complete verdicts; high
# thinking truncates at MAX_TOKENS and burns output tokens).
MODEL = "gemini-4-hydrogen"

PROMPT = """You are reviewing a code diff for a small quantitative-trading lab
(Kalshi/Polymarket US prediction markets, Python). Real money is on the line,
so correctness matters more than style.

For the diff below, report:
1. BLOCKERs: bugs, logic errors, wrong formulas, off-by-one / sign errors,
   race conditions, unhandled exceptions on plausible inputs, security issues
   (key handling, injection), or anything that would silently produce wrong
   numbers in a trading context. Quote the offending lines.
2. MINORs: edge cases worth handling, misleading comments/naming, dead code.
2b. PONYTAIL pass (simplicity audit — Vinny 2026-10-21: the laziest
   solution that works wins; less code is the feature):
   - Does every added function, class, parameter, or abstraction earn its
     existence? Flag speculative generality: options/config/wrappers built
     for a single use site, or for a future that has not arrived.
   - Is anything re-implemented that this codebase or the Python stdlib
     already provides? Name the existing helper to call instead.
   - Dead code, unused imports/params, unreachable branches, debug
     leftovers: flag for deletion, not improvement.
   - Could the same behavior be a smaller diff? Say how, concretely
     (which lines collapse into what).
   Report these as PONYTAIL items, each with the simpler alternative.
   They count as MINOR-class unless the excess complexity sits on the
   money path (order placement, sizing, P&L, kill switch) or hides a
   correctness risk — then say so explicitly and treat as a BLOCKER.
3. Anything you cannot judge from the diff alone (say what context is missing).

Be concrete and terse. Do not praise. If the diff is clean, say CLEAN and
stop. End with one line: VERDICT: CLEAN | MINOR | BLOCKER.

Diff:
```diff
{diff}
```
"""


def git_diff(staged, rev_range):
    cmd = ["git", "-C", str(REPO), "diff"]
    if rev_range:
        cmd.append(rev_range)
    elif staged:
        cmd.append("--staged")
    else:
        cmd.append("HEAD")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"git diff failed: {r.stderr.strip()}")
    return r.stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--staged", action="store_true")
    ap.add_argument("--range", dest="rev_range", default=None)
    ap.add_argument("--label", default="wip")
    ap.add_argument("--thinking-level", default="low",
                    choices=["minimal", "low", "medium", "high"])
    a = ap.parse_args()

    diff = git_diff(a.staged, a.rev_range)
    if not diff.strip():
        print("no diff to review")
        return 0
    if len(diff) > 60000:
        print(f"diff is {len(diff)} chars; truncating to 60000 for the review")
        diff = diff[:60000]

    prompt = PROMPT.format(diff=diff)
    cmd = [sys.executable, str(GEMINI_ASK), "--model", MODEL,
           "--thinking-level", a.thinking_level,
           # Output cap + retry (SPR-004 flag, applied here Nov 25): without
           # the cap a high-thinking call can burn the output budget on
           # thinking and return empty; --retry re-attempts once.
           "--max-output-tokens", "32768", "--retry",
           "--timeout", "600", prompt]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=1320)
    if r.returncode != 0:
        sys.exit(f"gemini_ask failed: {r.stderr.strip()[:500]}")
    review = r.stdout.strip()
    # gemini_ask.py's stderr is forwarded verbatim: it carries the
    # FALLBACK_MODEL marker (with reason/usage/finish), truncation
    # warnings, and ledger warnings. That stderr is the live signal the
    # review was a non-independent Muse self-review — the review text
    # printed to stdout is bare, by design, so the transcript and
    # stderr carry the tag (re-review 2026-11-22).
    if r.stderr:
        sys.stderr.write(r.stderr)
    m = re.search(r"FALLBACK_MODEL=(\S+)", r.stderr)
    if m:
        effective_model = f"{m.group(1)} (meta-model-api fallback)"
        thinking = "n/a (fallback model ignores thinking_level)"
    else:
        effective_model = MODEL
        thinking = a.thinking_level

    LOGDIR.mkdir(exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    log = LOGDIR / f"{ts}_{a.label}-codereview.md"
    log.write_text(
        f"# Code review — {a.label} ({ts})\n\n- model: {effective_model}\n"
        f"- thinking: {thinking}\n\n## Prompt (diff reviewed)\n\n{prompt}\n\n"
        f"## Review\n\n{review}\n"
    )
    print(review)
    print(f"\n[transcript: {log}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())

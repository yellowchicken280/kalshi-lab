#!/usr/bin/env python3
"""second_opinion.py — Gemini second opinion on Kalshi theses.

Two modes, both reading the thesis text from scanner/theses.md:
  fair     independent fair-value probability per (thesis, ticker)
  redteam  constructive red-team on the thesis (full text): verdict
           KILL | REVISE | PASS, with a structured repair list on
           REVISE. Round 1 -> proposer revises once -> round 2
           re-scores (--redteam-round 2); a second failure is KILL,
           no third round. Round 2 is gated on a logged round-1 REVISE
           and re-checks that round's repairs. Old (pre-2026-11-20)
           transcripts used KEEP/EXIT/REDUCE; that mapping is for human
           readers only — the parser accepts only KILL/REVISE/PASS.
  weekly   redteam on all LIVE-ARMED theses + fair on every unsettled
           absolute-probability ledger row (T-001/T-002/T-005/T-009),
           recording Gemini's fairs as T-NNN-gemini rows in calibration.jsonl
           so `calibration.py report` scores three forecasters: us, Gemini,
           and the market.

Logs every call to results/second_opinion.jsonl (gitignored).

Usage:
  second_opinion.py --thesis T-009 --ticker KXCPI-26OCT-T0.3 --mode fair \\
      --market 0.42 --context "nowcast 0.22 (2026-10-02)"
  second_opinion.py --thesis T-007 --mode redteam --scope position \\
      --context "live +5 YES @ 68.6 on 29FEB01-T1.5; pair gap 23.5c"
  second_opinion.py --thesis T-007 --mode redteam --redteam-round 2 \\
      --context "revised per round-1 repair list"
  second_opinion.py weekly
"""
import argparse
import json
import re
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
THESES = BASE / "theses.md"
LEDGER = BASE / "results" / "calibration.jsonl"
LOG = BASE / "results" / "second_opinion.jsonl"
GEMINI_ASK = Path.home() / "workspace" / "skills" / "gemini" / "bin" / "gemini_ask.py"
GEMINI_LOGS = BASE.parent / "gemini_logs"  # full prompt/response transcripts

# Reviewer/red-team model (Vinny, 2026-11-16): gemini-4-carbon while it is
# price-matched to Argon ($2/M in, $10/M out through Nov 30, 2026; doubles
# after). Switch to gemini-4-neon Nov 30, 2026 16:00 PT (one-time job
# carbon-review-switchback; Neon scores 61, $3/$15 flat).
DEFAULT_MODEL = "gemini-4-carbon"

# Fair-value model (model routing, 2026-11-25): fair checks are a
# single-number judgment with the full context in the prompt, so they run
# on gemini-4-hydrogen (AA index 51, $1.50/$7.50) instead of the top model.
# Fairs never block a trade, and the calibration ledger labels the source.
FAIR_MODEL = "gemini-4-hydrogen"

# Single source of truth for the armed set: parse the ## LIVE-ARMED section of
# theses.md via the same function live_trade.check_thesis() uses to gate
# orders. Never hardcode this list again — doc and code must not drift.
from live_trade import live_armed


def armed_theses():
    return sorted(live_armed())


ABSOLUTE = {"T-001", "T-002", "T-005", "T-009"}


def thesis_text(thesis_id):
    text = THESES.read_text()
    m = re.search(rf"^## {re.escape(thesis_id)}\b(.*?)(?=^## |\Z)",
                  text, re.M | re.S)
    if not m:
        raise SystemExit(f"thesis {thesis_id} not found in theses.md")
    # Full section, untruncated (revamp 2026-11-20, item 1). The old version
    # kept only the header block + first ~14 lines (~3000 chars); Gemini then
    # judged a truncated caricature, and three of four red-team EXITs
    # (T-014/T-015/T-017) were artifacts of that truncation. The run-note
    # avalanche inside a section is noise, but silently dropping it cost
    # more than the tokens it saved — pass everything and let the model
    # weigh it.
    return m.group(0).strip()


# Constructive red-team verdicts (revamp 2026-11-20, Vinny-approved).
# KILL  = dead idea, or (open live position) a sound thesis whose
#         position has lost its edge. No revision round. (Old EXIT.)
# REVISE = salvageable: steelman the live core, give a structured repair
#         list; the proposer revises once and the critic re-scores.
# PASS  = clean: no fatal flaw, no repair needed. (Old KEEP / clean.)
# The machine-readable verdict comes from a fenced ```json block at the
# end of the reply (see parse_redteam_verdict). The old KEEP/REDUCE/EXIT
# words are NOT accepted: the prompt never requests them, and matching
# them live turned "VERDICT: KEEP in PAPER" into a PASS. Old transcripts
# are human-read only; no code path parses them.
REDTEAM_VERDICTS = ("KILL", "REVISE", "PASS")

# The verdict block, anchored to end-of-reply: the fenced ```json block
# whose closing fence is the last thing in the reply (modulo trailing
# whitespace). Only that block is ever parsed — never an earlier quoted
# block, and never a bare fallback after a syntax error — so a malformed
# or truncated final block yields NO VERDICT instead of a quoted PASS.
# Greedy tempered token, no inner \s*: the earlier lazy group flanked
# by two \s* quantifiers backtracked cubically on an unclosed fence
# followed by a long whitespace tail. json.loads strips the surrounding
# whitespace the group now captures, so the match is equivalent.
JSON_BLOCK_RE = re.compile(
    r"```(?:[ \t]*json\b)?((?:(?!```).)*)```\s*\Z", re.S | re.I)


def parse_redteam_verdict(response, rnd=1, allow_revise=True):
    """Parse a constructive red-team reply into verdict + repair list.

    Returns {"verdict": "KILL"|"REVISE"|"PASS"|None, "repairs": [...]}.
    The verdict and repairs are read ONLY from the trailing fenced
    ```json block: {"verdict": ..., "repairs": [...]}. (The json tag
    is optional — a trailing fenced block with valid JSON and no tag
    is read the same way.) Prose verdicts
    are never parsed, and a bare-JSON reply with no fences is not
    accepted either (it means the model skipped the cited critique).
    A reply with no valid trailing JSON block, a verdict outside
    KILL/REVISE/PASS, or a REVISE with no complete repairs returns
    verdict None — callers must treat that as "no verdict, do not arm"
    (never as a clean pass). Repairs are kept only on REVISE; KILL/PASS
    log repairs: []. In round 2, REVISE is coerced to KILL HERE, before
    the repairs check: the round-2 prompt asks for "repairs": [], so a
    round-2 REVISE would otherwise parse as NO VERDICT and leave round
    2 unlocked for unlimited retries. When allow_revise is False
    (position checks: single-round KILL|PASS, no revision loop), a
    REVISE is NO VERDICT — there is nothing to revise it through.
    That rule is checked first: with allow_revise False a round-2
    REVISE is NO VERDICT, not KILL.
    """
    if not isinstance(response, str):
        return {"verdict": None, "repairs": []}
    m = JSON_BLOCK_RE.search(response)
    if not m:
        return {"verdict": None, "repairs": []}
    try:
        data = json.loads(m.group(1))
    except json.JSONDecodeError:
        return {"verdict": None, "repairs": []}
    if not isinstance(data, dict):
        return {"verdict": None, "repairs": []}
    verdict = data.get("verdict")
    verdict = verdict.strip().upper() if isinstance(verdict, str) else None
    if verdict not in REDTEAM_VERDICTS:
        return {"verdict": None, "repairs": []}
    if verdict == "PASS" and data.get("repairs"):
        # "Empty repairs list unless the verdict is REVISE": a PASS
        # carrying repairs contradicts its own verdict — fail closed
        # rather than silently discarding them and logging a clean
        # PASS for arming. (KILL with repairs is NOT rejected: a KILL
        # closes the thesis, so discarding its repairs cannot fail
        # open — while rejecting it as NO VERDICT would leave the
        # retry gate unlocked after a second-failure KILL.)
        return {"verdict": None, "repairs": []}
    if verdict == "REVISE" and not allow_revise:
        return {"verdict": None, "repairs": []}
    if verdict == "REVISE" and rnd == 2:
        return {"verdict": "KILL", "repairs": []}
    repairs = []
    if verdict == "REVISE":
        raw = data.get("repairs")
        if not isinstance(raw, list) or not raw:
            # A REVISE with nothing to revise is not a verdict: it
            # would otherwise unlock a blind round-2 re-score.
            return {"verdict": None, "repairs": []}
        for r in raw:
            if not isinstance(r, dict):
                return {"verdict": None, "repairs": []}
            # Keys are case-insensitive ("PROBLEM" from prose habits).
            low = {str(k).lower(): v for k, v in r.items()}
            rep = {}
            for k in ("problem", "fix", "verify"):
                v = low.get(k)
                # All three fields are required on EVERY repair, as
                # non-empty STRINGS: a non-string ("verify": true,
                # "fix": 1) must not be coerced to "True"/"1" and pass.
                # A dropped or unverifiable repair would never be
                # checked in round 2 (the re-score only verifies logged
                # repairs), so a malformed item voids the whole REVISE
                # — retry round 1 cleanly.
                if not isinstance(v, str) or not v.strip():
                    return {"verdict": None, "repairs": []}
                rep[k] = v
            repairs.append(rep)
    return {"verdict": verdict, "repairs": repairs}


def _redteam_rows(thesis):
    """All arming-scope red-team journal rows for a thesis, in order.

    Position-scope rows (weekly/live-position checks) are excluded:
    a position KILL must never gate the arming path or close the
    thesis.
    """
    if not LOG.exists():
        return
    # Stream, don't slurp: rows carry full Gemini responses, so the
    # journal grows large; read_text().splitlines() would hold it all
    # in memory (twice per invocation, before the refactor to one read).
    with LOG.open(encoding="utf-8") as f:
        for line in f:
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(row, dict):
                continue
            if (row.get("mode") == "redteam" and row.get("thesis") == thesis
                    and row.get("scope", "arming") == "arming"):
                yield row


def save_transcript(label, model, thinking_level, prompt, response):
    """Full prompt/response record for the gemini_logs/ folder."""
    GEMINI_LOGS.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d_%H%M%S")
    safe = re.sub(r"[^a-zA-Z0-9_-]+", "-", label).strip("-")[:60]
    path = GEMINI_LOGS / f"{ts}_{safe}.md"
    path.write_text(
        f"# Gemini conversation — {label}\n"
        f"- date: {datetime.now(timezone.utc).astimezone().isoformat(timespec='seconds')}\n"
        f"- model: {model}\n"
        f"- thinking level: {thinking_level or 'default'}\n\n"
        f"## Prompt\n\n{prompt}\n\n## Response\n\n{response}\n"
    )
    return path


def gemini(prompt, model=DEFAULT_MODEL, thinking_level=None, label="adhoc"):
    cmd = [sys.executable, str(GEMINI_ASK), "--model", model,
           # Output cap + retry (Nov 21 proposer fix, extended here Nov 25):
           # without the cap a high-thinking call can burn the whole output
           # budget on thinking and return empty (MAX_TOKENS). --retry
           # re-attempts once on an empty response or transient failure.
           "--max-output-tokens", "32768", "--retry"]
    if thinking_level:
        cmd += ["--thinking-level", thinking_level]
    cmd.append(prompt)
    # Timeout must cover a full retry cycle: gemini_ask --timeout 600 is
    # PER ATTEMPT, and --retry waits 60s then re-attempts (600s). 1320s =
    # 600 + 60 + 600 + 60s margin (same arithmetic as scoped_review.py).
    r = subprocess.run(
        cmd,
        capture_output=True, text=True, timeout=1320,
    )
    if r.returncode != 0:
        raise RuntimeError(f"gemini_ask failed: {r.stderr.strip()}")
    out = r.stdout.strip()
    # gemini_ask.py's stderr is forwarded verbatim: it carries the
    # FALLBACK_MODEL marker (with reason/usage/finish), truncation
    # warnings, and ledger warnings. That stderr is the live signal a
    # fallback response was a non-independent Muse self-review, not a
    # Gemini response — the return value itself is bare text, by design
    # (callers parse it), so the transcript and stderr carry the tag
    # (re-review 2026-11-22).
    if r.stderr:
        sys.stderr.write(r.stderr)
    m = re.search(r"FALLBACK_MODEL=(\S+)", r.stderr)
    if m:
        effective_model = f"{m.group(1)} (meta-model-api fallback)"
        thinking = "n/a (fallback model ignores thinking_level)"
    else:
        effective_model = model
        thinking = thinking_level
    try:
        save_transcript(label, effective_model, thinking, prompt, out)
    except Exception as e:
        print(f"warning: transcript save failed: {e}", file=sys.stderr)
    return out


def log_call(entry):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    entry["at"] = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    with LOG.open("a") as f:
        f.write(json.dumps(entry) + "\n")


def load_ledger():
    rows = []
    if LEDGER.exists():
        for line in LEDGER.read_text().splitlines():
            if line.strip():
                rows.append(json.loads(line))
    return rows


def ledger_rows(thesis):
    # Unsettled rows only, on BOTH settlement fields: settled rows
    # carry outcome 0/1 AND settled_at, unsettled rows carry null for
    # both (verified against calibration.jsonl). Filtering on outcome
    # alone would leak a settled row if a writer ever set settled_at
    # without outcome — and a settled row must never reach a live
    # position check (or ctx_lines) as if it were an open position.
    return [r for r in load_ledger()
            if r["thesis"] == thesis and r.get("outcome") is None
            and r.get("settled_at") is None]


def cmd_fair(a):
    th = thesis_text(a.thesis)
    prompt = (
        "You are an independent quantitative analyst giving a second opinion.\n"
        f"THESIS (from the team's ledger):\n{th}\n\n"
        f"CURRENT STATE:\n- Kalshi market YES price: {a.market}\n"
        f"- Team's model fair value: {a.fair if a.fair is not None else 'n/a'}\n"
        f"- Extra context: {a.context or 'none'}\n\n"
        "Give YOUR independent fair probability (0 to 1) that the YES outcome "
        "happens, using your own reasoning from the thesis and public "
        "information. Do not anchor on the team's number; if you disagree, "
        "say so and why. The thesis text above includes run notes that may "
        "quote the team's past fairs or prior Gemini estimates — ignore "
        "all of them; reason from the thesis mechanism and public "
        "information only.\n"
        'Reply ONLY with JSON: {"fair_prob": 0.xx, "reasoning": "one or two sentences"}'
    )
    out = gemini(prompt, model=FAIR_MODEL,
                 thinking_level=getattr(a, "thinking_level", None),
                 label=f"fair-{a.thesis}-{a.ticker}")
    log_call({"mode": "fair", "thesis": a.thesis, "ticker": a.ticker,
              "prompt_ctx": a.context, "response": out})
    # Non-greedy, anchored on fair_prob: the old greedy \{.*\} spanned
    # multiple JSON blocks when the model emitted thinking + answer.
    m = re.search(r"\{[^{}]*\"fair_prob\"[^{}]*\}", out, re.S)
    if not m:
        print(f"could not parse fair_prob from response; logged. raw:\n{out}")
        return
    try:
        data = json.loads(m.group(0))
        fp = float(data["fair_prob"])
        assert 0.0 <= fp <= 1.0
    except (ValueError, KeyError, AssertionError, json.JSONDecodeError):
        print(f"could not parse fair_prob from response; logged. raw:\n{out}")
        return
    print(f"Gemini fair for {a.thesis} {a.ticker or ''}: {fp:.3f}")
    print(f"reasoning: {data.get('reasoning', '')}")
    if a.record_calibration:
        if not a.ticker:
            raise SystemExit("--record-calibration needs --ticker")
        rows = load_ledger()
        ev = next((r for r in rows
                   if r["thesis"] == a.thesis and r["ticker"] == a.ticker), None)
        cmd = [
            sys.executable, str(BASE / "calibration.py"), "record",
            "--thesis", f"{a.thesis}-gemini",
            "--ticker", a.ticker,
            "--event", (ev or {}).get("event", f"{a.thesis} (gemini second opinion)"),
            "--fair", str(fp), "--market", str(a.market),
            "--fair-source", f"{FAIR_MODEL} independent estimate: {data.get('reasoning', '')}"[:300],
        ]
        if ev and ev.get("event_date"):
            cmd += ["--event-date", ev["event_date"]]
        sub = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        print(sub.stdout.strip() or sub.stderr.strip())


def cmd_redteam(a):
    th = thesis_text(a.thesis)
    raw_rnd = getattr(a, "redteam_round", 1)
    if raw_rnd is None:
        raw_rnd = 1
    scope = getattr(a, "scope", None) or "arming"
    # argparse constrains both on the CLI, but cmd_redteam is also
    # called programmatically (cmd_weekly): a scope=None Namespace
    # would otherwise fall into the arming gate while logging
    # "scope": None (which _redteam_rows ignores) and building a
    # position label. Validate up front (before the `or 1` default
    # below could mask an invalid 0 as round 1).
    if scope not in ("arming", "position"):
        raise SystemExit(f"redteam: invalid scope {scope!r} (arming|position)")
    if raw_rnd not in (1, 2):
        raise SystemExit(f"redteam: invalid round {raw_rnd!r} (1|2)")
    rnd = raw_rnd
    allow_fresh = bool(getattr(a, "allow_fresh", False))
    prev_state = None  # set in the arming branch below; position runs
    # never touch the journal gate, so no bypass can apply to them.
    ledger = ledger_rows(a.thesis)
    if scope == "position":
        # A position check judges current edge: one (latest) row per
        # ticker under CURRENT STATE, not the full history of
        # entry-time prices (the live mids in Extra context are the
        # current prices). Sort by recorded_at first: file order is
        # not guaranteed chronological under backfills.
        ledger = list({r['ticker']: r for r in sorted(
            ledger, key=lambda r: r.get("recorded_at") or "")}.values())
    ctx_lines = []
    for r in ledger:
        ctx_lines.append(
            f"- {r['ticker']}: team fair {r['fair_prob']:.3f}, "
            f"market {r['market_prob']:.3f} (recorded {r['recorded_at'][:10]})"
        )
    # Constructive red-team: the critic's job is not just to kill. On a
    # dead idea it names the fatal flaw; on a salvageable idea it
    # steelmans the live core and gives the exact repair that would make
    # it testable. Two rounds by design: round 1 -> if REVISE, the
    # proposer revises ONCE -> round 2 re-scores; a second failure is
    # KILL (no third round). ARMING rounds are gated on the journal
    # (results/second_opinion.jsonl) so a verdict can neither be shopped
    # for nor re-run blind: round 1 refuses to re-run after a REVISE or
    # a KILL, round 2 runs only after a logged round-1 REVISE. The gates
    # read only "arming"-scope rows: a weekly/position KILL (scope
    # "position") never closes the thesis or blocks its arming.
    round1_checks = ""
    if scope == "position":
        # A position check is a fresh single-round evaluation of a live
        # position, not an arming attempt: it is never journal-gated.
        # Gating it would abort the documented --scope position run
        # after any earlier weekly KILL and falsely report the thesis
        # "closed as not armed". Round 2 is an arming re-score only.
        if rnd == 2:
            raise SystemExit(
                f"--redteam-round 2 for {a.thesis} refused: position "
                "checks are single-round; round 2 is an arming re-score only.")
    else:
        # One journal read: the latest row and the latest DECISIVE row
        # (skipping verdict-None rows, which record a failed run, not a
        # decision — without that, a failed round-2 run would log
        # (2, None) and permanently lock round 2 out, stranding the
        # round-1 repairs).
        rows = list(_redteam_rows(a.thesis))
        prev = next((r for r in reversed(rows)
                     if r.get("verdict") is not None), None)
        prev_state = None if prev is None else (prev.get("round"), prev.get("verdict"))
        if rnd == 2:
            # Round 2 re-checks round 1's repairs (each VERIFY item)
            # against the revised thesis. A logged (1, REVISE) always
            # carries complete repairs (parse voids a REVISE with any
            # incomplete repair); the guard below covers only a
            # hand-corrupted journal row, not a parse outcome.
            if prev_state != (1, "REVISE"):
                if prev is None:
                    why = "no decisive round-1 record exists yet — run round 1 first."
                elif prev_state == (1, "KILL"):
                    why = ("round 1 already returned KILL; the thesis is closed "
                           "as not armed.")
                elif prev_state[0] == 2:
                    why = (f"round 2 already decided ({prev_state[1]}); "
                           "there is no third round.")
                else:
                    why = f"round 1 already returned {prev_state[1]}."
                raise SystemExit(f"--redteam-round 2 for {a.thesis} refused: {why}")
            # A later round-1 attempt supersedes the logged REVISE: a
            # failed --allow-fresh re-run logs (1, None) after it, and
            # round 2 must not re-score the rewritten thesis against
            # pre-rewrite repairs. Refuse until a fresh round 1 decides.
            latest_raw = rows[-1] if rows else None
            if (latest_raw is not None and latest_raw.get("round") == 1
                    and latest_raw.get("verdict") is None):
                raise SystemExit(
                    f"--redteam-round 2 for {a.thesis} refused: a round-1 "
                    "attempt after the logged REVISE produced no verdict "
                    "— complete a fresh round 1 first (use --allow-fresh "
                    "to retry it).")
            reps = [r for r in (prev.get("repairs") or [])
                    if isinstance(r, dict)
                    and all(isinstance(r.get(k), str) and r.get(k).strip()
                            for k in ("problem", "fix", "verify"))]
            if not reps:
                # Unreachable via parse (a logged REVISE always carries
                # complete repairs) — guards only against a hand-corrupted
                # journal row. The remedy is a fresh round 1, which the
                # round-1 gate allows via --allow-fresh.
                raise SystemExit(
                    f"--redteam-round 2 for {a.thesis} refused: the logged "
                    "round-1 REVISE has no repairs to verify — the journal "
                    "row is corrupted; re-run round 1 with --allow-fresh.")
            lines = "\n".join(
                f"- PROBLEM: {r.get('problem', '')} | FIX: {r.get('fix', '')} "
                f"| VERIFY: {r.get('verify', '')}" for r in reps)
            round1_checks = (
                "ROUND-1 REPAIRS TO VERIFY (from the logged round-1 REVISE "
                "verdict — check EACH one against the revised thesis "
                "above):\n" + lines + "\nFor each repair, apply its VERIFY "
                "check. If any repair is not fixed, that flaw survives "
                "and the verdict is KILL.\n\n")
        elif not allow_fresh and prev_state in ((1, "REVISE"), (1, "KILL"), (2, "KILL")):
            # Blind round 1 after a decision is verdict shopping: after a
            # REVISE it would skip repair verification and re-enable REVISE;
            # after a KILL it would let a dead thesis shop for a PASS.
            # Exempted only by --allow-fresh (a genuinely revised thesis).
            if prev_state == (1, "REVISE"):
                # After a failed --allow-fresh attempt (a later (1, None)
                # row), "run round 2" would be refused by the latest-raw
                # check — say so instead of pointing at round 2.
                latest_raw = rows[-1] if rows else None
                if (latest_raw is not None and latest_raw.get("round") == 1
                        and latest_raw.get("verdict") is None):
                    why = ("round 1 already returned REVISE, and a later fresh "
                           "attempt produced no verdict — re-run round 1 with "
                           "--allow-fresh (round 2 is refused until a fresh "
                           "round 1 decides).")
                else:
                    why = ("round 1 already returned REVISE — revise once per the "
                           "logged repair list, then run --redteam-round 2 "
                           "(or --allow-fresh for a genuinely revised thesis).")
            else:
                why = ("the thesis was already KILLed and is closed as not "
                       "armed — a fresh evaluation needs --allow-fresh.")
            raise SystemExit(f"redteam round 1 for {a.thesis} refused: {why}")
    # Prompt pieces: the mechanical ones derive from (scope, rnd) so
    # the branches cannot drift apart (a drift here is how the position
    # check once advertised a re-score it could not run). The position
    # check is a single-round KILL|PASS edge check (no REVISE, no
    # re-score); the arming check is the two-round KILL|REVISE|PASS
    # loop. The repairs live ONLY in the JSON block (no separate prose
    # step 4): writing them twice wasted output budget and risked
    # mid-JSON truncation. The live-position KILL rule belongs ONLY to
    # position scope: putting it in an arming prompt would let a
    # position-convergence KILL lock the thesis out as "closed as not
    # armed".
    is_pos = scope == "position"
    can_revise = not is_pos and rnd == 1
    allowed = "KILL | REVISE | PASS" if can_revise else "KILL | PASS"
    repairs_schema = ('"repairs": [{"problem": "...", "fix": "...", '
                      '"verify": "..."}]' if can_revise else '"repairs": []')
    fatal_step = (
        "2. FATAL FLAW: if the idea is dead, name the single flaw "
        "that kills it, in one line starting 'FATAL FLAW:'. If no "
        "flaw is fatal, write 'FATAL FLAW: none'.\n")
    live_core_step = (
        "3. LIVE CORE: steelman the salvageable core in 1-2 sentences, "
        "starting 'LIVE CORE:'. If there is nothing salvageable, write "
        "'LIVE CORE: none'.\n")
    position_note = ""
    if is_pos:
        fatal_step = (
            "2. FATAL FLAW: if the position has lost its edge, name the "
            "single flaw that kills it, in one line starting "
            "'FATAL FLAW:'. If the edge is intact, write "
            "'FATAL FLAW: none'.\n")
        # No "salvageable core" on a position check: that framing is
        # REVISE, and a position REVISE parses as NO VERDICT (which
        # would fail the weekly run non-zero for a valid critique).
        live_core_step = (
            "3. REMAINING EDGE: state the strongest reason the position "
            "still has edge, in 1-2 sentences, starting 'REMAINING "
            "EDGE:'. If there is none, write 'REMAINING EDGE: none'.\n")
        position_note = (
            "NOTE: this is a check on the LIVE POSITION, not the thesis "
            "idea — a sound thesis whose position has lost its edge is "
            "KILL; name the position, not the idea, as the fatal flaw "
            "(e.g. 'FATAL FLAW: pair gap closed to 2c; no live edge "
            "remains').\n\n")
        verdict_notes = (
            "This is a single-round live-position check: there is no "
            "revision and no re-score. "
            "KILL = the open live position has lost its edge. "
            "PASS = clean: the position still has edge. ")
        intro = ("You are a constructive red-team reviewer (adversarial "
                 "collaboration, not just a gate). Check whether this LIVE "
                 "POSITION still has edge. Steelman the case against "
                 "holding it.\n")
    elif rnd == 2:
        verdict_notes = (
            "This is the SECOND and FINAL round: the proposer has "
            "already used its one revision, so REVISE is not "
            "available — if a flaw survives, it is KILL. "
            "KILL = a fatal flaw survives — including any round-1 "
            "repair whose VERIFY check fails. "
            "PASS = clean: no fatal flaw, no repair needed. ")
        intro = ("You are a constructive red-team reviewer (adversarial "
                 "collaboration, not just a gate). Re-check this revised "
                 "trading thesis against the round-1 repairs below. "
                 "Steelman the case AGAINST it.\n")
    else:
        verdict_notes = (
            "REVISE = salvageable core with a repair list; the "
            "proposer gets exactly one revision, then a re-score. "
            "Each repair has three fields — problem: what is "
            "wrong; fix: the exact change to the thesis, numbers, "
            "or evidence that fixes it; verify: how the re-check "
            "will confirm the fix (which number, read, or ledger "
            "row). Empty repairs list unless the verdict is "
            "REVISE. "
            "KILL = a fatal flaw survives. "
            "PASS = clean: no fatal flaw, no repair needed. ")
        intro = ("You are a constructive red-team reviewer (adversarial "
                 "collaboration, not just a gate). Steelman the case "
                 "AGAINST this trading thesis, then say what would save "
                 "it.\n")
    verdict_step = (
        "4. End your reply with a fenced ```json block, exactly:\n"
        f'```json\n{{"verdict": "{allowed}", {repairs_schema}}}\n'
        "```\n"
        f"{verdict_notes}"
        "The verdict value must be exactly one of the listed words — no "
        "other words. The JSON block is the machine-readable verdict; "
        "write the verdict ONLY there, not as a prose VERDICT line.\n"
    )
    prompt = (
        f"{intro}"
        f"THESIS (full text):\n{th}\n\n"
        f"CURRENT STATE:\n{chr(10).join(ctx_lines) or '- no ledger rows'}\n"
        f"- Extra context: {a.context or 'none'}\n\n"
        f"{round1_checks}"
        f"{position_note}"
        "Keep the whole reply under 400 words.\n\n"
        "1. List the 2-4 strongest concrete reasons this thesis could be "
        "wrong or the position could lose money. Be specific, not generic. "
        "Each reason MUST cite the exact evidence it disputes: quote the "
        "ledger row (ticker, team fair, market, recorded date), the thesis "
        "text, or the extra context above that you are challenging, e.g. "
        "'[cites: T-009 KXCPI-26OCT-T0.3, team fair 0.247, market 0.245, "
        "recorded 2026-10-07]'. A reason that does not point at a specific "
        "row, line, or quote above is not a reason; drop it.\n"
        f"{fatal_step}"
        f"{live_core_step}"
        f"{verdict_step}"
    )
    # Position checks are single-round, so "round" is N/A on their rows
    # and transcript labels: logging round 1 would imply a round 2 exists.
    label = (f"redteam-{a.thesis}-r{rnd}" if scope == "arming"
             else f"redteam-{a.thesis}-position")
    out = gemini(prompt, thinking_level=getattr(a, "thinking_level", None),
                 label=label)
    # Round-2 REVISE -> KILL coercion lives inside parse_redteam_verdict
    # (it must run before the repairs check, or a round-2 REVISE would
    # parse as NO VERDICT and leave round 2 unlocked for retries).
    # Position checks allow no REVISE: a REVISE there is NO VERDICT.
    parsed = parse_redteam_verdict(out, rnd, allow_revise=(scope == "arming"))
    log_call({"mode": "redteam", "thesis": a.thesis,
              "round": rnd if scope == "arming" else None,
              "scope": scope,
              "verdict": parsed["verdict"], "repairs": parsed["repairs"],
              # allow_fresh is recorded only when it actually bypassed
              # a guard (after a REVISE or KILL), not when it was merely
              # passed on a first-ever run or after a PASS.
              "allow_fresh": (allow_fresh and scope == "arming" and rnd == 1
                              and prev_state in ((1, "REVISE"), (1, "KILL"),
                                                 (2, "KILL"))),
              "prompt_ctx": a.context, "response": out})
    tag = f"round {rnd}/2" if scope == "arming" else "position check"
    print(f"--- red team: {a.thesis} ({tag}) ---\n{out}\n")
    if parsed["verdict"] is None:
        # "No usable verdict", not "no parseable block": parse also
        # returns None on VALID JSON — a REVISE under --scope position,
        # or a REVISE with an empty/incomplete repair.
        print("WARNING: no usable verdict — treat as NO "
              "VERDICT, not a clean pass. "
              + ("Do not act on this position check."
                 if scope == "position" else "Do not arm on this run."))
    else:
        print(f"parsed verdict: {parsed['verdict']}"
              + (f" ({len(parsed['repairs'])} repair(s))"
                 if parsed["verdict"] == "REVISE" else ""))
        if parsed["verdict"] == "REVISE":
            print("next step: proposer revises ONCE per the repair list, "
                  "then re-run with --redteam-round 2.")
    return parsed


def live_yes_mid(ticker):
    """Fresh YES mid (0..1) from the public orderbook; None if unavailable."""
    try:
        url = ("https://api.elections.kalshi.com/trade-api/v2/markets/"
               f"{ticker}/orderbook?depth=5")
        req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab/1.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            ob = json.load(resp).get("orderbook_fp", {}) or {}
        yb = max((float(p) for p, _ in (ob.get("yes_dollars") or []) if p),
                 default=None)
        nb = max((float(p) for p, _ in (ob.get("no_dollars") or []) if p),
                 default=None)
        if yb is None or nb is None:
            return None
        return round((yb + (1 - nb)) / 2, 4)
    except Exception:
        return None


def cmd_weekly(_a):
    print("weekly second-opinion pass: redteam on LIVE-ARMED theses, "
          "fair on unsettled absolute-probability rows")
    failures = []
    for th in armed_theses():
        try:
            # Weekly checks are fresh single-round evaluations of live
            # positions, not arming attempts: scope "position" is never
            # journal-gated, so no --allow-fresh bypass is needed, and a
            # position KILL never closes the thesis or blocks arming.
            # A position verdict is only as good as the prices behind
            # it: refresh each ledger ticker's YES mid live (same
            # STALE-fallback pattern as the fair loop below), so Gemini
            # judges current edge, not entry-time prices. Last-wins
            # dedupe (sorted by recorded_at: file order is not
            # guaranteed chronological under backfills): a ticker
            # logged on multiple dates is fetched once, and the
            # fallback uses the LATEST ledger price. No memo: each
            # ticker is fetched once per thesis by the dedupe, and a
            # memo shared across theses would serve minutes-stale
            # quotes after slow high-thinking redteams.
            mids = []
            any_live = False
            for ticker, r in {r["ticker"]: r for r in sorted(
                    ledger_rows(th),
                    key=lambda r: r.get("recorded_at") or "")}.items():
                live = live_yes_mid(ticker)
                if live is not None:
                    any_live = True
                    mids.append(f"{ticker} live YES mid {live:.4f}")
                else:
                    mids.append(f"{ticker} live mid UNAVAILABLE "
                                f"(ledger market {r['market_prob']:.3f})")
            if mids and not any_live:
                # No live quote for any ledger ticker (e.g. API
                # outage): a KILL|PASS verdict on stale entry-time
                # prices would be unreliable, and a stale-price PASS
                # would exit 0 as if the position were verified
                # healthy. Skip the check and fail the run instead.
                # (Theses with no ledger tickers still run on run
                # notes — that is the only price record they have.)
                failures.append(f"{th} redteam skipped: no live mids available")
                print(f"{th} redteam skipped: no live mids available")
                continue
            ctx = ("weekly pass; " + ("; ".join(mids) if mids else
                                       "no ledger tickers"))
            a = argparse.Namespace(thesis=th, context=ctx,
                                   thinking_level="high",
                                   scope="position")
            parsed = cmd_redteam(a)
            if parsed["verdict"] is None:
                failures.append(f"{th} redteam NO VERDICT")
        except (Exception, SystemExit) as e:
            # SystemExit too: thesis_text() raises it (not Exception) on
            # a missing thesis, and a bare `except Exception` would let
            # it abort the loop instead of recording the failure.
            failures.append(f"{th} redteam failed: {e}")
            print(f"{th} redteam failed: {e}")
    for th in sorted(ABSOLUTE):
        try:
            # One fair call per ticker (latest row wins, sorted by
            # recorded_at — file order is not guaranteed chronological
            # under backfills): a ticker logged on multiple dates must
            # not trigger one thinking-level-high fair call per date.
            rows = list({r["ticker"]: r for r in sorted(
                ledger_rows(th),
                key=lambda r: r.get("recorded_at") or "")}.values())
        except (Exception, SystemExit) as e:
            failures.append(f"{th} fair ledger failed: {e}")
            print(f"{th} fair ledger failed: {e}")
            continue
        for r in rows:
            if r["thesis"].endswith("-gemini"):
                continue
            try:
                # Never feed the model (or the ledger) a stale market price:
                # refresh the quote live; fall back to the ledger value flagged.
                live_mkt = live_yes_mid(r["ticker"])
                a = argparse.Namespace(
                    thesis=th, ticker=r["ticker"], mode="fair",
                    market=(live_mkt if live_mkt is not None
                            else r["market_prob"]),
                    fair=r["fair_prob"],
                    context=f"weekly pass; team fair_source: {r.get('fair_source', '')}; "
                            f"market {'live' if live_mkt is not None else 'STALE (ledger)'}"
                            [:200],
                    record_calibration=True,
                    thinking_level="high",
                )
                cmd_fair(a)
            except (Exception, SystemExit) as e:
                # SystemExit too: thesis_text() raises it (not Exception)
                # on a missing thesis; without this the loop aborts
                # instead of recording the failure.
                failures.append(f"{th} {r['ticker']} fair failed: {e}")
                print(f"{th} {r['ticker']} fair failed: {e}")
    print("weekly pass done; see results/second_opinion.jsonl")
    if failures:
        # A weekly run whose checks failed (or returned NO
        # VERDICT) must not exit 0 looking completed.
        raise SystemExit("weekly second-opinion pass had failures:\n"
                         + "\n".join(failures))


def main():
    ap = argparse.ArgumentParser(description="Gemini second opinion on theses")
    ap.add_argument("--thesis", help="e.g. T-009")
    ap.add_argument("--ticker", default=None)
    ap.add_argument("--mode", choices=["fair", "redteam"], default="redteam")
    ap.add_argument("--market", type=float, default=None)
    ap.add_argument("--fair", type=float, default=None,
                    help="team's current fair, for context")
    ap.add_argument("--context", default="")
    ap.add_argument("--thinking-level", default=None,
                    choices=["minimal", "low", "medium", "high"],
                    help="gemini reasoning effort; omit for the model default")
    ap.add_argument("--redteam-round", type=int, default=1,
                    choices=[1, 2],
                    help="constructive red-team round: 1 (default) or 2 "
                    "(final re-score after the proposer's one revision; "
                    "REVISE is not available in round 2)")
    ap.add_argument("--allow-fresh", action="store_true",
                    help="bypass the round-1 shopping guard (refuses to "
                    "re-run round 1 after a REVISE or KILL). Use only for "
                    "a genuinely revised thesis or a fresh check; the "
                    "bypass is recorded in results/second_opinion.jsonl")
    ap.add_argument("--scope", choices=["arming", "position"], default="arming",
                    help="redteam scope: 'arming' (default; the verdict "
                    "gates arming and is journal-gated) or 'position' (a "
                    "single-round KILL|PASS live-position check on an "
                    "already-armed thesis; the verdict never closes the "
                    "thesis or blocks arming)")
    ap.add_argument("--record-calibration", action="store_true",
                    help="with --mode fair: upsert T-NNN-gemini row in calibration ledger")
    ap.add_argument("command", nargs="?", choices=["weekly"])
    a = ap.parse_args()

    if a.command == "weekly":
        cmd_weekly(a)
        return
    if not a.thesis:
        raise SystemExit("--thesis is required (or use the 'weekly' command)")
    if a.mode == "fair":
        if a.market is None:
            raise SystemExit("--mode fair needs --market")
        cmd_fair(a)
    else:
        parsed = cmd_redteam(a)
        if parsed["verdict"] is None:
            # NO VERDICT must not look like a completed run to a shell
            # wrapper or agent checking $?: exit non-zero. Raised here
            # in main(), not inside cmd_redteam: cmd_redteam returns
            # the parsed dict (its NO VERDICT warning on stdout is the
            # diagnostic the operator reads), and cmd_weekly checks
            # parsed["verdict"] itself and records the failure.
            act = ("do not act on this position check."
                   if a.scope == "position" else "do not arm on this run.")
            raise SystemExit(f"redteam: NO VERDICT — no usable verdict; {act}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""second_opinion.py — Gemini second opinion on Kalshi theses.

Two modes, both reading the thesis text from scanner/theses.md:
  fair     independent fair-value probability per (thesis, ticker)
  redteam  steelman the case AGAINST the thesis / open position
  weekly   redteam on all LIVE-ARMED theses + fair on every unsettled
           absolute-probability ledger row (T-001/T-002/T-005/T-009),
           recording Gemini's fairs as T-NNN-gemini rows in calibration.jsonl
           so `calibration.py report` scores three forecasters: us, Gemini,
           and the market.

Logs every call to results/second_opinion.jsonl (gitignored).

Usage:
  second_opinion.py --thesis T-009 --ticker KXCPI-26OCT-T0.3 --mode fair \\
      --market 0.42 --context "nowcast 0.22 (2026-10-02)"
  second_opinion.py --thesis T-007 --mode redteam \\
      --context "live +5 YES @ 68.6 on 29FEB01-T1.5; pair gap 23.5c"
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

ABSOLUTE = {"T-001", "T-002", "T-005", "T-009"}


def parse_section_theses(section_prefix="LIVE-ARMED"):
    """Parse thesis IDs from the first bullet list in a ## section of theses.md.

    Looks for bullet lines starting with `- T-NNN` (e.g. `- T-001, T-002, T-005, T-008`
    or `- T-007 — ...`) and ignores prose notes like `- T-003 is a ... PAIR`.
    """
    text = THESES.read_text()
    m = re.search(rf"^## {re.escape(section_prefix)}\b.*?\n(.*?)(?=^## |\n---\n|\Z)",
                  text, re.M | re.S)
    if not m:
        return []
    found = []
    for line in m.group(1).splitlines():
        line_s = line.strip()
        if not line_s.startswith("- "):
            continue
        # Match either comma-separated list `- T-001, T-002, ...` or `- T-007 — ...`
        if re.match(r"^-\s+T-\d{3}\s*(?:,|$|\s+[—–-])", line_s):
            for tid in re.findall(r"\bT-\d{3}\b", line_s):
                if tid not in found:
                    found.append(tid)
    return found


def live_armed_theses():
    return parse_section_theses("LIVE-ARMED")


def hold_only_theses():
    return parse_section_theses("HOLD-ONLY")


def thesis_text(thesis_id):
    text = THESES.read_text()
    m = re.search(rf"^## {re.escape(thesis_id)}\b(.*?)(?=^## |\Z)",
                  text, re.M | re.S)
    if not m:
        raise SystemExit(f"thesis {thesis_id} not found in theses.md")
    # Keep the specification block (including indented bullet continuation lines)
    # and stop if any timestamped watch-run bullet is encountered.
    section = m.group(0).strip()
    head = []
    for l in section.splitlines():
        if re.match(r"^- \*?\*?20\d{2}-\d{2}-\d{2}", l):
            break
        head.append(l)
    return "\n".join(head)[:3000]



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


def gemini(prompt, model="gemini-4-argon", thinking_level=None, label="adhoc"):
    cmd = [sys.executable, str(GEMINI_ASK), "--model", model]
    if thinking_level:
        cmd += ["--thinking-level", thinking_level]
    cmd.append(prompt)
    r = subprocess.run(
        cmd,
        capture_output=True, text=True, timeout=300,
    )
    if r.returncode != 0:
        raise RuntimeError(f"gemini_ask failed: {r.stderr.strip()}")
    out = r.stdout.strip()
    try:
        save_transcript(label, model, thinking_level, prompt, out)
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
    return [r for r in load_ledger()
            if r["thesis"] == thesis and r.get("outcome") is None]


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
        "say so and why.\n"
        'Reply ONLY with JSON: {"fair_prob": 0.xx, "reasoning": "one or two sentences"}'
    )
    out = gemini(prompt, thinking_level=getattr(a, "thinking_level", None),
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
            "--fair-source", f"gemini-4-argon independent estimate: {data.get('reasoning', '')}"[:300],
        ]
        if ev and ev.get("event_date"):
            cmd += ["--event-date", ev["event_date"]]
        sub = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        print(sub.stdout.strip() or sub.stderr.strip())


def cmd_redteam(a):
    th = thesis_text(a.thesis)
    ctx_lines = []
    for r in ledger_rows(a.thesis):
        ctx_lines.append(
            f"- {r['ticker']}: team fair {r['fair_prob']:.3f}, "
            f"market {r['market_prob']:.3f} (recorded {r['recorded_at'][:10]})"
        )
    prompt = (
        "You are a red-team reviewer. Steelman the case AGAINST this trading thesis.\n"
        f"THESIS:\n{th}\n\n"
        f"CURRENT STATE:\n{chr(10).join(ctx_lines) or '- no ledger rows'}\n"
        f"- Extra context: {a.context or 'none'}\n\n"
        "List the 2-4 strongest concrete reasons this thesis could be wrong "
        "or the position could lose money. Be specific, not generic. Each reason "
        "MUST cite the exact evidence it disputes: quote the ledger row (ticker, "
        "team fair, market, recorded date), the thesis text, or the extra context "
        "above that you are challenging, e.g. '[cites: T-009 KXCPI-26OCT-T0.3, "
        "team fair 0.247, market 0.245, recorded 2026-10-07]'. A reason that does "
        "not point at a specific row, line, or quote above is not a reason; drop "
        "it. End with one line: VERDICT: KEEP | REDUCE | EXIT, plus one sentence "
        "naming which cited rows drive the verdict.\n"
        "Keep the whole reply under 250 words."
    )
    out = gemini(prompt, thinking_level=getattr(a, "thinking_level", None),
                 label=f"redteam-{a.thesis}")
    log_call({"mode": "redteam", "thesis": a.thesis,
              "prompt_ctx": a.context, "response": out})
    print(f"--- red team: {a.thesis} ---\n{out}\n")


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
    armed = live_armed_theses()
    print(f"weekly second-opinion pass: redteam on LIVE-ARMED theses {armed}, "
          "fair on unsettled absolute-probability rows")
    for th in armed:
        try:
            a = argparse.Namespace(thesis=th, context="weekly pass", fair=None,
                                   thinking_level="high")
            cmd_redteam(a)
        except Exception as e:
            print(f"{th} redteam failed: {e}")
    for th in sorted(ABSOLUTE):
        for r in ledger_rows(th):
            if r["thesis"].endswith("-gemini"):
                continue
            # Never feed the model (or the ledger) a stale market price:
            # refresh the quote live; fall back to the ledger value flagged.
            live_mkt = live_yes_mid(r["ticker"])
            try:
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
            except Exception as e:
                print(f"{th} {r['ticker']} fair failed: {e}")
    print("weekly pass done; see results/second_opinion.jsonl")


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
        cmd_redteam(a)


if __name__ == "__main__":
    main()

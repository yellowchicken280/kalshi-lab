#!/usr/bin/env python3
"""Twitter sharp tracker: log picks, grade closing-line value (CLV).

WHY THIS EXISTS
    Most betting-twitter "sharps" are marketing. The one thing a tout can't
    fake is timestamps: if an account's posted lines consistently beat the
    closing line, they're sharp (or their timing is). ~30+ graded picks per
    account before taking anyone's numbers seriously.

WORKFLOW (ingestion is manual — X has no usable API here and scraping it
risks the account, so picks arrive by forward)
    1. Vinny forwards a pick (text, screenshot, or tweet link).
    2. log records it with an automatic timestamp:
         sharp_tracker.py log --account "@sharpname" --game PITCLE \
             --pick "PIT -2.5" --source "https://x.com/.../status/..."
       --pick formats: "PIT -2.5" (spread), "PIT ML -150" (moneyline),
                       "o45.5" (total; game-level).
    3. grade scores each pick's CLV once the closing line is known:
         spread/total: CLV = (close_line - posted_line) in the pick's favor,
                       in points. e.g. post PIT -2.5, closes -4.5 => +2.0.
         moneyline:    CLV = posted_prob - close_prob in cents.
    4. board shows the leaderboard: n picks, mean CLV, hit rate.

    Closing lines come from results/closing_lines.jsonl, written by the
    snapshot flow (spreads/totals/h2h at kickoff). Grading moneyline picks
    works today; spread/total grading needs the spread snapshot piece.

Files:
    results/sharp_picks.jsonl  append-only pick log
"""
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent
RESULTS = HERE / "results"
PICKS_PATH = RESULTS / "sharp_picks.jsonl"
CLOSES_PATH = RESULTS / "closing_lines.jsonl"

MIN_PICKS_SERIOUS = 30


def parse_pick(s):
    """'PIT -2.5' -> spread; 'PIT ML -150' -> moneyline; 'o45.5'/'u45.5' -> total."""
    s = s.strip().upper()
    m = re.fullmatch(r"([A-Z]{2,3})\s+ML\s+([+-]?\d+)", s)
    if m:
        return {"kind": "ml", "team": m.group(1), "price": int(m.group(2))}
    m = re.fullmatch(r"([OU])\s?(\d+(?:\.\d+)?)", s)
    if m:
        return {"kind": "total", "side": m.group(1), "line": float(m.group(2))}
    m = re.fullmatch(r"([A-Z]{2,3})\s+([+-]?\d+(?:\.\d+)?)", s)
    if m:
        return {"kind": "spread", "team": m.group(1), "line": float(m.group(2))}
    raise ValueError(f"can't parse pick: {s!r} "
                     f"(use 'PIT -2.5', 'PIT ML -150', 'o45.5')")


def american_to_prob(o):
    o = float(o)
    return 100.0 / (o + 100.0) if o > 0 else abs(o) / (abs(o) + 100.0)


def cmd_log():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--account", required=True)
    ap.add_argument("--game", required=True, help="e.g. PITCLE")
    ap.add_argument("--pick", required=True)
    ap.add_argument("--source", default="")
    ap.add_argument("--at", default=None, help="override timestamp (ISO)")
    args = ap.parse_args(sys.argv[2:])
    parsed = parse_pick(args.pick)
    ts = args.at or datetime.now(timezone.utc).isoformat()
    RESULTS.mkdir(exist_ok=True)
    rec = {"ts": ts, "account": args.account, "game": args.game.upper(),
           "pick_raw": args.pick.upper(), "pick": parsed,
           "source": args.source, "clv": None}
    with open(PICKS_PATH, "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(f"logged: {args.account} {args.pick.upper()} "
          f"({args.game.upper()}) @ {ts}")


def closing_lookup():
    """{(game, kind): close_line} from the closing-line store."""
    if not CLOSES_PATH.exists():
        return {}
    out = {}
    for line in open(CLOSES_PATH):
        c = json.loads(line)
        out[(c["game"], c["kind"], c.get("team", ""))] = c["line"]
    return out


def grade_pick(pick, closes):
    """Return CLV (points for spread/total, cents for ML) or None."""
    p, game = pick["pick"], pick["game"]
    if p["kind"] == "spread":
        close = closes.get((game, "spread", p["team"]))
        if close is None:
            return None
        # Signed from the bettor's team perspective: posted - line minus
        # close. Posted -2.5 closes -4.5 => +2.0; posted +6.5 closes +4.5
        # => +2.0. (abs()-based math inverts underdogs.)
        return round(p["line"] - close, 2) \
            if (p["line"] < 0) == (close < 0) else None
    if p["kind"] == "total":
        close = closes.get((game, "total", ""))
        if close is None:
            return None
        posted, side = p["line"], p["side"]
        return round((close - posted) if side == "O" else (posted - close), 2)
    if p["kind"] == "ml":
        close = closes.get((game, "ml", p["team"]))
        if close is None:
            return None
        # close prob higher than entry prob = beat the close = positive CLV
        return round((close - american_to_prob(p["price"])) * 100, 2)
    return None


def cmd_grade():
    closes = closing_lookup()
    if not PICKS_PATH.exists():
        print("no picks logged yet")
        return
    picks = [json.loads(l) for l in open(PICKS_PATH)]
    n = 0
    for p in picks:
        if p.get("clv") is None:
            clv = grade_pick(p, closes)
            if clv is not None:
                p["clv"] = clv
                n += 1
    with open(PICKS_PATH, "w") as f:
        for p in picks:
            f.write(json.dumps(p) + "\n")
    print(f"graded {n} picks "
          f"({sum(1 for p in picks if p.get('clv') is None)} still awaiting lines)")


def cmd_board():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--account", default=None)
    args = ap.parse_args(sys.argv[2:])
    if not PICKS_PATH.exists():
        print("no picks logged yet — forward me a pick to start")
        return
    picks = [json.loads(l) for l in open(PICKS_PATH)]
    if args.account:
        picks = [p for p in picks
                 if p["account"].lower() == args.account.lower()]
    by_acct = {}
    for p in picks:
        by_acct.setdefault(p["account"], []).append(p)
    for acct, ps in sorted(by_acct.items()):
        graded = [p for p in ps if p.get("clv") is not None]
        if graded:
            mean = sum(p["clv"] for p in graded) / len(graded)
            pos = sum(1 for p in graded if p["clv"] > 0)
            flag = "  <-- sample size OK" if len(graded) >= MIN_PICKS_SERIOUS \
                else f"  (needs {MIN_PICKS_SERIOUS - len(graded)} more for signal)"
            print(f"{acct}: {len(graded)} graded / {len(ps)} logged | "
                  f"mean CLV {mean:+.2f} | positive {pos}/{len(graded)}{flag}")
        else:
            print(f"{acct}: {len(ps)} logged, none graded yet")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "board"
    {"log": cmd_log, "grade": cmd_grade, "board": cmd_board}[cmd]()

#!/usr/bin/env python3
"""pair_review.py — review the pair-candidate queue, promote or reject.

The queue lives in results/pair_candidates.jsonl (written by
pair_discover.py). Promotion appends a VERIFIED entry to pmus_pairs.json,
which the read-only pmus_pairs.py screener picks up automatically.

A pair may be promoted ONLY after a human (or an agent that actually read
both texts) judges the Kalshi rules_primary and the PMUS description to
describe the same resolvable event. Record the equivalence reasoning in
--resolution; it becomes the audit trail.

Usage:
  pair_review.py list [--status PROPOSED] [--category politics]
  pair_review.py show --idx N
  pair_review.py promote --idx N --name "..." --pmus-no-slug S | --same-slug-no
      --resolution "why these resolve identically"
  pair_review.py reject --idx N --reason "..."
"""
import json
import sys
from datetime import date
from pathlib import Path

BASE = Path(__file__).resolve().parent
CANDIDATES = BASE / "results" / "pair_candidates.jsonl"
REGISTRY = BASE / "pmus_pairs.json"


def load():
    rows = []
    if CANDIDATES.exists():
        for i, line in enumerate(CANDIDATES.read_text().splitlines()):
            try:
                d = json.loads(line)
                d["_idx"] = i
                rows.append(d)
            except Exception:
                pass
    return rows


def save(rows):
    with open(CANDIDATES, "w") as f:
        for d in rows:
            d = {k: v for k, v in d.items() if not k.startswith("_")}
            f.write(json.dumps(d) + "\n")


def show(d):
    print(f"[{d['_idx']}] {d['status']} rule={d['rule']} "
          f"cat={d['category']} score={d['score']}")
    print(f"  KALSHI {d['kalshi_ticker']}: {d['kalshi_title']}")
    if d.get("kalshi_subtitle"):
        print(f"    subtitle: {d['kalshi_subtitle']}")
    print(f"    rules: {(d.get('kalshi_rules') or '')[:400]}")
    print(f"  PMUS   {d['pmus_slug']}: {d['pmus_question']}")
    print(f"    desc: {(d.get('pmus_description') or '')[:400]}")


def main():
    args = sys.argv[1:]
    if not args or args[0] not in ("list", "show", "promote", "reject"):
        sys.exit(__doc__)
    rows = load()
    cmd = args[0]

    def get_idx():
        n = int(args[args.index("--idx") + 1])
        return rows[n]

    if cmd == "list":
        status = args[args.index("--status") + 1] if "--status" in args else None
        cat = args[args.index("--category") + 1] if "--category" in args else None
        for d in rows:
            if status and d["status"] != status:
                continue
            if cat and d["category"] != cat:
                continue
            print(f"[{d['_idx']}] {d['status']:9s} {d['score']:.2f} "
                  f"[{d['rule']}] {d['kalshi_ticker']} <-> {d['pmus_slug']}")
        return

    if cmd == "show":
        show(get_idx())
        return

    if cmd == "reject":
        d = get_idx()
        d["status"] = "REJECTED"
        d["reason"] = args[args.index("--reason") + 1]
        save(rows)
        print(f"rejected [{d['_idx']}] {d['kalshi_ticker']}")
        return

    if cmd == "promote":
        d = get_idx()
        if d["status"] == "VERIFIED":
            sys.exit("already promoted")
        name = args[args.index("--name") + 1]
        resolution = args[args.index("--resolution") + 1]
        same_slug_no = "--same-slug-no" in args
        no_slug = args[args.index("--pmus-no-slug") + 1] if "--pmus-no-slug" in args else None
        if not same_slug_no and not no_slug:
            sys.exit("need --pmus-no-slug SLUG or --same-slug-no")
        reg = json.loads(REGISTRY.read_text()) if REGISTRY.exists() else []
        entry = {
            "kalshi_ticker": d["kalshi_ticker"],
            "name": name,
            "pmus_yes_slug": d["pmus_slug"],
            "pmus_no_slug": no_slug,
            "same_slug_no": same_slug_no,
            "category": d["category"],
            "status": "VERIFIED",
            "verified": date.today().isoformat(),
            "resolution": resolution,
        }
        reg.append(entry)
        REGISTRY.write_text(json.dumps(reg, indent=2) + "\n")
        d["status"] = "VERIFIED"
        save(rows)
        print(f"promoted [{d['_idx']}] -> registry as '{name}'")
        return


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""family_scoreboard.py — yield scoreboard by mechanism family.

Parses scanner/hypotheses.md, classifies every H-NNN entry into a
mechanism family (keyword rules in RULES, OVERRIDES for entries the
rules miss), tallies verdicts, and counts theses graduated per family
(explicit "Tracking hypothesis" / "Graduation package" lines in
scanner/theses.md — a passing panel with no draft is a process defect,
not a graduation).

Ranking ("trade yield"): theses graduated first, then confirm rate
(CONFIRMED / verdict-bearing entries), then fewest rejected, then
fewest inconclusive (less disproven first).

Outputs (re-runnable, deterministic):
  scanner/family_scoreboard.md    — committed ranked table + notes
  scanner/results/family_scoreboard.json — gitignored, for the daily job

Read-only wrt the lab: never places, modifies, or cancels any order.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
HYPOTHESES = BASE / "hypotheses.md"
THESES = BASE / "theses.md"
LIVE_TRADES = BASE / "results" / "live_trades.jsonl"
MD_OUT = BASE / "family_scoreboard.md"
JSON_OUT = BASE / "results" / "family_scoreboard.json"

VERDICTS = ("CONFIRMED", "REJECTED", "INCONCLUSIVE", "STALE")
KNOWN_OUTCOMES = {"confirmed", "rejected", "inconclusive", "stale",
                  "testing", "queued", "blocked"}

# Family taxonomy. Rules are checked in order against the entry title
# plus its Hypothesis line (lowercased); first match wins. First-match
# is a known failure mode: a new entry that mentions another family's
# keyword as a benchmark (PMUS, ZQ, CPI, "identity") is silently
# captured by the earlier rule instead of surfacing as unclassified.
# When adding an entry, check its classification in the script's
# output; if it lands in the wrong family, add an OVERRIDES line.
RULES = [
    ("attention", ["attention", "primetime"]),
    ("cross-venue", ["cross-venue", "vs pmus", "vs polymarket",
                      "kalshi vs", "pmus", "polymarket"]),
    ("sums", ["don't add up", "sum-to-100", "must sum", "implied majority",
              "implied p(", "vs game-implied", "identity"]),
    ("print-response", ["print →", "print-response", "minutes repricing"]),
    ("fed-term-structure", ["term structure", "dec h0",
                            "december fomc legs", "dovish drift"]),
    ("level-gap", ["fedwatch", "zq"]),
    ("component-to-aggregate", ["race → seats", "race-leg repricing",
                                "seats + control"]),
    ("weather", ["weather"]),
    ("btc-vol", ["btc"]),
    ("cpi-ladder", ["cpi"]),
    ("flow", ["taker flow", "maker size", "flow predicts"]),
    ("tails", ["tail", "tails", "lottery"]),
    ("sports", ["tennis", "nfl", "nba", "world series", "ws series",
                "ws legs", "injury", "injuries", "underdog", "underdogs",
                "dead-team"]),
    ("quoting", ["maker rebate", "liquidity program"]),
    ("fundamentals", ["fec", "fundraising"]),
    ("awards", ["festival", "festivals", "awards"]),
]

# Entries the keyword rules miss (no matching keyword in title/Hypothesis
# line). Keyed by hypothesis id; the script reports any entry that is
# still unclassified after rules + overrides.
OVERRIDES = {
    "H-002": "sports",        # "Books and Kalshi diverge more in-play"
    "H-018": "attention",     # Fed-blackout spreads (attention mechanism)
    "H-049": "cross-venue",   # H-039 X=215 robustness (parent is cross-venue)
    # Entries whose Hypothesis line mentions another family's keywords:
    "H-050": "quoting",       # title mentions PMUS, but it is a quoting test
    "H-080": "fed-term-structure",  # mentions Polymarket/FedWatch/ZQ
    "H-140": "btc-vol",         # ETH daily-ladder IV-spike wing (crypto vol; title has no BTC keyword)
    "H-083": "level-gap",     # "cross-venue level gap" vs the ZQ bucket:
                              # the comparison is Kalshi vs futures, not
                              # Kalshi vs another venue
    "H-084": "btc-vol",       # title/hypothesis text has no "btc" keyword;
                              # its Market line is the KXBTCD daily ladder
    "H-086": "btc-vol",       # Deribit weekend IV benchmark-side test; the
                              # title/hypothesis text has no "btc" keyword
    "H-087": "btc-vol",       # 5-day ladder IV-response; title/hypothesis
                              # text has no "btc" keyword
    "H-089": "btc-vol",       # Clean-day IV-response; title/hypothesis text
                              # has no "btc" keyword (KXBTCD daily ladder)
    "H-091": "component-to-aggregate",  # AK RCV → B45 convergence; the
                              # race-implied joint vs the seats ladder (M-02),
                              # same family as H-069
    "H-093": "btc-vol",       # 5-day ladder weekend split; title/hypothesis
                              # text has no "btc" keyword (KXBTCD 5-day ladder)
    "H-106": "btc-vol",       # T-017 basis-risk test: close-scaled vs
                              # expiry-scaled sigma on the KXBTCD daily
                              # ladder; title has no "btc" keyword
    "H-100": "weather",       # NWS revision-lag test; title/hypothesis text
                              # has no "weather" keyword (KXHIGHNY temp ladder)
    "H-134": "btc-vol",       # fixed-expiry 5-day IV-response validation;
                              # title/hypothesis text has no "btc" keyword
                              # (KXBTCD 5-day ladder, Deribit 11DEC26 IV)
    "H-137": "btc-vol",       # weekend 8-hour shoulder strangle; title/
                              # hypothesis text has no "btc" keyword
                              # (KXBTCD daily ladder, S-082 fixed-expiry IV)
    "H-105": "weather",       # Overnight NWS whiplash sigma test; title has
                              # no "weather" keyword (KXHIGH* temp ladders)
    "H-108": "btc-vol",       # 5-day ladder basis-risk control (H-106's
                              # control); title has no "btc" keyword
    "H-111": "weather",       # Large-revision NWS beta; title/hypothesis
                              # text has no "weather" keyword (temp ladders)
    "H-112": "fed-term-structure",  # Jan-Mar spread vs ZQ-implied spread;
                              # keyword rule would catch "zq" -> level-gap,
                              # but it is a term-structure slope test (H-101)
    "H-113": "weather",       # ASOS 1xxxx boundary lag; title/hypothesis
                              # text has no "weather" keyword (temp ladders)
    "H-114": "fed-term-structure",  # M-05 cross-tenor transmission lag;
                              # keyword rule would catch "zq" -> level-gap
    "H-116": "fed-term-structure",  # Jan H25 crash-day beta; title has no
                              # term-structure keyword (Jan vs Dec legs)
    "H-117": "weather",       # ASOS-vs-NWS residual lead; title/hypothesis
                              # text has no "weather" keyword (temp ladders)
    "H-119": "weather",       # Modal-bracket fade on H-117 cold-trigger
                              # days; temp-ladder trade, no "weather" keyword
    "H-122": "weather",       # LAX ASOS residual lead; temp-ladder trade,
                              # no "weather" keyword in title/hypothesis
    "H-123": "fed-term-structure",  # FOMC decision-day Jan-leg lag;
                              # term-structure lag on the decision itself
    "H-124": "weather",       # T-1 nocturnal-max / 24h CLI wedge;
                              # temp-ladder trade, no "weather" keyword
    "H-125": "weather",       # Cold-trigger below-bracket YES; temp-ladder
                              # trade, no "weather" keyword (added 2026-11-28)
    "H-129": "weather",       # Warm-trigger above-bracket YES; temp-ladder
                              # trade, no "weather" keyword (added 2026-11-28)
    "H-131": "weather",       # Modal-bracket YES on warm-trigger days;
                              # temp-ladder trade, no "weather" keyword
                              # (added 2026-11-30)
    "H-132": "btc-vol",       # Daily-ladder wing trade on clean IV-rise
                              # days; title/hypothesis text has no "btc"
                              # keyword (added 2026-11-30)
}

# Families closed by Vinny's direction regardless of their mechanical
# rank (sums: 2026-10-25 and 2026-11-05; attention: 0-3 record). The
# daily job must not allocate pitch slots to these.
DEAD = {"sums", "attention"}

# Per-family notes, grounded in learnings.md. One or two sentences each;
# the daily job reads these when allocating pitch slots.
NOTES = {
    "print-response": (
        "Live family. CPI moved the Dec leg 81% of the futures move "
        "(H-070 print window); PPI (H-082) tests whether it generalizes. "
        "Score moves against the survey surprise (S-049), not the raw "
        "print, and anchor deltas to the pre-print level, not the test "
        "baseline. No closed entries yet, so the mechanical rank "
        "understates it — its next read is the Nov 13 PPI print."),
    "level-gap": (
        "Dead as a level trade. Gaps whipsaw (H-067: -16.2c to +10.1c to "
        "+0.2c) and the venues move in opposite directions (H-073 sign "
        "agreement 1/4); the futures moves were positioning unwinds "
        "(S-043 COT), not information. A gap needs a persistence bar AND "
        "a sign-agreement check, and must never be scored against a stale "
        "benchmark (H-053)."),
    "component-to-aggregate": (
        "The T-016 mechanism: a component outcome causally determines "
        "part of an aggregate, priced by different flows, joint "
        "consistency unenforced. H-069 tracks within ~0.5c so far; the "
        "win was T-016's +8c net pairs. Do not generalize to definitional "
        "identities (H-064/65/66) or sums."),
    "weather": (
        "Model-sensitive, not tradeable as a bias. H-004's +1.66F warmth "
        "gap is mostly NWS underforecasting (H-046: the ladder beats NWS "
        "by 1.05F MAE); width tracks the ensemble (H-044/H-079). Any "
        "weather trade needs a skill read against actuals first."),
    "btc-vol": (
        "Mixed, live. H-072 CONFIRMED on the literal bar but sign-split "
        "(2 weekend compressions + 1 crash-day expansion); H-078 "
        "INCONCLUSIVE (weekday mean |dev| 10.42% vs weekend 37.6%, bar "
        "missed by 0.42pp); the ladder over-responds to IV moves (H-074, "
        "~140%, INCONCLUSIVE); the 5-day gap was horizon-contaminated "
        "(H-076, INCONCLUSIVE) and H-087 is the corrected test. T-017 "
        "stays DRAFT on the Argon EXIT."),
    "cross-venue": (
        "Liquid books agree to the cent (H-030/H-032/H-034: mean |dev| "
        "0.25-0.44c; H-075 Dec decision legs 0.86c, agreeing exactly on "
        "4 of 7 days including the print). Gaps need an illiquidity, "
        "timing, or settlement reason; devs between non-equivalent "
        "contracts are rules spreads (H-054), not mispricings. The "
        "drift-gap idea is closed (H-075 REJECTED Nov 14)."),
    "flow": (
        "Triggers that never fire are tests of the trigger, not the signal "
        "(H-063: the >=70% trigger fired once in 7 days, base rate 1/7). "
        "Future flow tests need a lower trigger or a longer window, must "
        "exclude print days, and must use the count share, not the "
        "whale-driven contract share."),
    "cpi-ladder": (
        "The ladder tracks the nowcast within noise (H-045/H-052: "
        "between bars, and the print beat both anchors); the Nov ladder's "
        "mu is anchored near -0.02% while the nowcast is volatile "
        "(H-068/H-077). No lottery premium on CPI tails (H-005). "
        "Early-month nowcasts are unanchored: never use a day-2 nowcast "
        "as ground truth."),
    "fed-term-structure": (
        "Jan over-moved on the print (H-071 beta 2.38, reject direction); "
        "the H0 tail leg was fairly priced once the fresh ZQ close landed "
        "(H-080 gate). The Dec legs' tail (H26) absorbs the missing 10c. "
        "Term-structure tests need fresh ZQ closes, not stale FedWatch "
        "rows."),
    "sums": (
        "Closed by Vinny's direction (2026-10-25, 2026-11-05). Adding-up "
        "deviations are structural over-rounding shared across venues "
        "(H-017/H-036/H-040) and fee-negative as baskets; definitional "
        "identities (H-064/65/66) are consistency audits, not edges. No "
        "new sum candidates."),
    "sports": (
        "Kalshi tracks the sportsbook consensus within ~1c on average "
        "(H-062: mean 1.02c, no leg >=3.5c in 90 legs; H-056: injury "
        "gap 0.40c). Headlines are already in the consensus by read time. "
        "A sports edge needs a trigger the books do not price (in-game "
        "injury) or a sample the consensus misses."),
    "attention": (
        "0-3 record (H-007/H-008/H-018). 'More eyeballs -> tighter "
        "prices' has failed on primetime, CPI week, and blackout spreads. "
        "Any attention candidate needs a sharper mechanism than watching."),
    "quoting": (
        "Not an edge on liquid books (H-050: resting orders earn "
        "-0.39c/fill; H-051: no Rewards pool on House, Senate cannot "
        "clear 1c/contract/day). Never cite liquidity pools as a generic "
        "edge without a per-market badge check."),
    "fundamentals": (
        "One data point, rejected. Fundraising share is not a "
        "win-probability input the race book prices (H-055); the "
        "nominee-aware mapping fix was the durable win. A fundamentals "
        "screen needs a mapping check before its residuals mean anything."),
    "tails": (
        "Lottery-premium story dead venue-wide (H-026: Senate tails trade "
        "BELOW model, B45 -3.34c; H-005 CPI tails flat/negative). Any "
        "tail candidate needs a mechanism other than longshot bias, and "
        "tail tests must use true sim tails, not binned distributions."),
    "awards": (
        "One entry, rejected. Festival-to-release drift was flat on 13/14 "
        "legs in phase 1 (H-003); a phase-2 schedule on a failed phase 1 "
        "is checklist activity, not a fix."),
}


def parse_hypotheses(path):
    """Return {hid: {title, status, verdict, outcome, text}} from the ledger."""
    text = path.read_text(encoding="utf-8")
    parts = re.split(r"(?:^|\n)#{2,3} (H-\d{3,}) — ", text)
    entries = {}
    for i in range(1, len(parts), 2):
        hid, body = parts[i], parts[i + 1]
        # Cut at the next section header of any kind: the split only cut
        # H-NNN headers, so a trailing non-entry section (e.g. "## Rules"
        # at the top, or an appendix) would otherwise bleed into the
        # last entry's body.
        body = re.split(r"\n#{2,3} ", body, maxsplit=1)[0]
        if hid in entries:
            sys.exit(f"duplicate hypothesis {hid} in hypotheses.md")
        # The body runs to the next header; the split already cut it,
        # but the first line after the header is the title remainder.
        title = body.split("\n", 1)[0].strip()
        # [ \t]*, not \s*: a blank Status/Verdict line must not capture
        # uppercase text from the next line.
        sm = re.search(r"- \*\*Status:\*\*[ \t]*([A-Z]+)", body)
        vm = re.search(r"- \*\*Verdict:\*\*[ \t]*([A-Z—]+)", body)
        status = sm.group(1) if sm else "NO-STATUS"
        verdict = vm.group(1) if vm else "—"
        # Outcome: the verdict line when it names one, else the status.
        outcome = verdict if verdict in VERDICTS else status
        hm = re.search(r"- \*\*Hypothesis:\*\*\s*(.+)", body)
        hyp_line = hm.group(1).strip() if hm else ""
        entries[hid] = {
            "title": title,
            "status": status,
            "verdict": verdict,
            "outcome": outcome,
            "text": (title + " " + hyp_line).lower(),
        }
    return entries


def _ever_armed(status):
    """True if a theses.md Status line shows the thesis reached LIVE-ARMED.

    Positive matching only, on the canonical phrasings: Status starts
    with "armed" / "LIVE-ARMED" (unless immediately followed by
    "gate"), or "was [briefly|once] LIVE-ARMED" / "previously" /
    "formerly" (bare "ARMED" too). Negated and bare mentions do not
    count. Markdown markers are stripped first; whitespace is
    collapsed, so hard-wrapped negations cannot bypass the guards.
    (A canonical "- **Ever armed:** yes" field in theses.md,
    including T-012, would delete this function — a theses.md edit
    for the coordinator, not this script.)
    """
    s = re.sub(r"[*`]", "", status)
    s = re.sub(r"\s+", " ", s).strip().lower()
    return bool(re.search(
        r"(?:^|(?<!\bnot )(?<!\bnever )\b(?:was(?:\s+(?:briefly|once))?|previously|formerly)\s+)"
        r"(?:live-)?armed\b(?!\s+gate\b)", s))


def parse_theses(path):
    """Return (grads, armed, all_ids).

    grads is {hid: [thesis_id, ...]}: a thesis counts as graduated
    only on an explicit "Tracking hypothesis" line (or the
    "Graduation package" fallback). A list per hid because one
    hypothesis can graduate more than one thesis. armed is
    {thesis_id ever LIVE-ARMED}, read in the same pass over
    theses.md, so the two parses can never drift apart. all_ids is
    every T-NNN section header, for validating thesis ids found
    elsewhere (trade rows).
    """
    text = path.read_text(encoding="utf-8")
    sections = re.split(r"(?:^|\n)## (T-\d{3,}) — ", text)
    grads, armed, all_ids = {}, set(), set()
    for i in range(1, len(sections), 2):
        tid, body = sections[i], sections[i + 1]
        all_ids.add(tid)
        # Cut at the next section header: theses.md has trailing
        # non-thesis sections ("## SPR-001", "## Closed / dead") after
        # the last T-NNN, which must not be attributed to it.
        body = re.split(r"\n## ", body, maxsplit=1)[0]
        # Status bullet, including hard-wrapped continuation lines:
        # theses.md wraps bullets, so "was LIVE-ARMED" may sit on a
        # later indented line. A continuation line is indented and
        # starts with a non-space char that is not a list marker
        # ("- "/"* ") or a header ("#") — so a wrapped "**LIVE-ARMED**"
        # or "-$12.50" line is kept, while a tab-indented sub-bullet
        # is not absorbed. Tolerate "- **Status**: ..." (colon
        # outside the bold) as well as "- **Status:** ...".
        sm = re.search(
            r"(?m)^[ \t]*-\s+\*\*Status:?\*\*:?[ \t]*([^\n]*(?:\n[ \t]+(?![-*][ \t]|#)\S[^\n]*)*)",
            body)
        if sm and _ever_armed(sm.group(1)):
            armed.add(tid)
        # Tolerate bold formatting: "Tracking hypothesis:** H-NNN" as
        # well as "Tracking hypothesis: H-NNN". The words must be
        # separated by spaces on one line — except that a line break may
        # split "Tracking" from "hypothesis:" (T-018: "Tracking" ends
        # one line, "hypothesis: H-092" starts the next), so allow
        # exactly one newline there (not bare concatenation, so
        # "Trackinghypothesis:" does not match). A line may credit
        # more than one hypothesis, so capture all H-NNN on it.
        m = re.search(r"Tracking(?:[ \t]+|[ \t]*\n[ \t]*)hypothesis:\*{0,2}[ \t]*([^\n]*)", body)
        if m:
            hids = list(dict.fromkeys(re.findall(r"H-\d{3,}", m.group(1))))
            if hids:
                for hid in hids:
                    grads.setdefault(hid, []).append(tid)
                continue
            # A "Tracking hypothesis: none" line names no hypothesis:
            # fall through to the Graduation package fallback instead
            # of skipping it.
        m = re.search(r"Graduation package:\*{0,2}[ \t]*([^\n]*)", body)
        if m:
            # Dedupe: the same H-NNN twice on one line must not
            # double-count the thesis.
            for hid in dict.fromkeys(re.findall(r"H-\d{3,}", m.group(1))):
                grads.setdefault(hid, []).append(tid)
    return grads, armed, all_ids


def _fmt_ids(ids):
    """Sorted, comma-joined thesis ids, or "none" for an empty set."""
    return ", ".join(sorted(ids)) or "none"


def count_traded_theses(path):
    """Return (thesis ids with live trades or None, skipped-or-reason).

    Only kind == "order" rows with env == "prod" count:
    live_trades.jsonl also logs "note" rows (watch summaries) and
    "close_pnl" rows, which mention theses without being trades, and a
    demo/paper order row must never count as a live trade. Splits
    combined labels ("T-009/T-007", "T-009; T-007") into their
    component theses; ids are uppercased, so lowercase "t-012" in a
    trade row still counts. None means the traded count is unknown
    (missing / unreadable / no valid rows), with the reason string as
    the second value; otherwise the second value is the malformed-line
    count. Never an invented number, and never a 0 that looks measured.
    """
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return None, f"{path.name} not found — traded unknown"
    except (OSError, UnicodeDecodeError):
        # No raw exception text in the note: it lands in committed
        # markdown, and an OS error string carries a filesystem path.
        return None, f"{path.name} unreadable — traded unknown"
    traded, skipped, valid_dicts = set(), 0, 0
    for line in lines:
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            skipped += 1
            continue
        # A parsed non-dict row (e.g. `123`, `null`) is malformed,
        # not a trade.
        if not isinstance(row, dict):
            skipped += 1
            continue
        valid_dicts += 1
        if row.get("kind") == "order" and row.get("env") == "prod":
            # \b blocks "TEST-001" / "MKT-001" (S/K are word chars)
            # and "FOO_T-001" (_ is a word char), while still
            # splitting "T-009/T-007", "T-009; T-007", "T-009-T-007".
            traded.update(re.findall(
                r"\bT-\d{3,}\b",
                str(row.get("thesis") or "").upper()))
    if valid_dicts == 0:
        # All-corrupt (or empty): a 0 here would look measured.
        # Empty (readable, nothing to parse) is not "corrupt".
        reason = "empty" if skipped == 0 else "no valid rows"
        return None, f"{path.name} {reason} — traded unknown"
    return traded, skipped


def _kw_hit(text, kw):
    """Keyword hit with word boundaries at word-char edges.

    Short tokens ("fec", "tail", "cpi") must not match as raw
    substrings inside unrelated words ("effect", "retail", "detail").
    """
    pat = re.escape(kw)
    if kw[0].isalnum():
        pat = r"\b" + pat
    if kw[-1].isalnum():
        pat += r"\b"
    return re.search(pat, text) is not None


def classify(hid, entry):
    """Family for one entry, or None if unclassified."""
    if hid in OVERRIDES:
        return OVERRIDES[hid]
    for family, keywords in RULES:
        if any(_kw_hit(entry["text"], k) for k in keywords):
            return family
    return None


def main():
    entries = parse_hypotheses(HYPOTHESES)
    grads, armed_theses, all_thesis_ids = parse_theses(THESES)
    if not entries:
        sys.exit("no hypothesis entries parsed from hypotheses.md")
    # Fail loudly on bad OVERRIDES: a mistyped or retired H-id, or a
    # mistyped family name, must never be silently ignored.
    rule_families = {f for f, _ in RULES}
    bad_keys = sorted(set(OVERRIDES) - set(entries))
    if bad_keys:
        sys.exit(f"OVERRIDES references unknown hypotheses: {bad_keys}")
    bad_vals = sorted(set(OVERRIDES.values()) - rule_families)
    if bad_vals:
        sys.exit(f"OVERRIDES references unknown families: {bad_vals}")
    # A thesis may not graduate from a hypothesis that is not in the
    # ledger at all.
    unknown_grads = sorted(set(grads) - set(entries))
    if unknown_grads:
        sys.exit(f"theses graduate from unknown hypotheses: {unknown_grads}")
    # Warn (do not fail) on a Status/Verdict mismatch: a TESTING entry
    # with a verdict value is counted as closed, which is only right if
    # the ledger was updated in the same edit.
    for hid in sorted(entries):
        e = entries[hid]
        if e["status"] in ("TESTING", "QUEUED", "BLOCKED") and \
                e["verdict"] in VERDICTS:
            print(f"WARNING: {hid} has Status {e['status']} but Verdict "
                  f"{e['verdict']} — counted as closed")

    per_family = {}  # family -> {"counts": Counter, "thesis_ids": set,
                     #            "members": list}
    # Seed every taxonomy family so a family with no matching entries
    # renders as n = 0 instead of silently vanishing.
    for family, _ in RULES:
        per_family[family] = {"counts": Counter(), "thesis_ids": set(),
                              "members": []}
    unclassified = []
    for hid in sorted(entries):
        entry = entries[hid]
        outcome = entry["outcome"].lower()
        # Fail loudly on an unrecognized outcome for EVERY entry, even
        # one that ends up unclassified: a malformed Status/Verdict line
        # must never silently inflate n without appearing in any
        # breakdown column.
        if outcome not in KNOWN_OUTCOMES:
            sys.exit(f"{hid}: unknown outcome {entry['outcome']!r} — fix "
                     "the Status/Verdict line in hypotheses.md")
        family = classify(hid, entry)
        if family is None:
            unclassified.append(hid)
            continue
        rec = per_family[family]  # pre-seeded from RULES; OVERRIDES
                                  # values are validated to be in RULES
        rec["members"].append(hid)
        rec["counts"][outcome] += 1
        if hid in grads:
            rec["thesis_ids"].update(grads[hid])

    families = []
    for family in sorted(per_family):
        rec = per_family[family]
        counts = rec["counts"]
        total = sum(counts.values())
        closed = (counts["confirmed"] + counts["rejected"]
                  + counts["inconclusive"])
        confirm_rate = (counts["confirmed"] / closed) if closed else None
        families.append({
            "family": family,
            "n": total,
            "confirmed": counts["confirmed"],
            "rejected": counts["rejected"],
            "inconclusive": counts["inconclusive"],
            "stale": counts["stale"],
            "testing": counts["testing"],
            "queued": counts["queued"],
            "blocked": counts["blocked"],
            "theses_graduated": len(rec["thesis_ids"]),
            "thesis_ids": sorted(rec["thesis_ids"]),
            "members": rec["members"],  # already in sorted-hid order
            "closed": closed,
            "confirm_rate": confirm_rate,
            "status": "dead" if family in DEAD else "live",
        })
    # Trade yield: theses graduated first, then confirm rate. The tie-
    # break is rejected ASCENDING, then inconclusive ASCENDING: with
    # zero confirms, a rejected entry is a hard fail and an inconclusive
    # one is unproven, so 0 rejected / 2 inconclusive outranks 1
    # rejected / 0 inconclusive. A None confirm rate (no closed entries
    # yet) sorts as 0%, not below it.
    families.sort(key=lambda f: (
        -f["theses_graduated"],
        -(f["confirm_rate"] if f["confirm_rate"] is not None else 0.0),
        f["rejected"],
        f["inconclusive"],
        f["family"],
    ))

    # --- Funnel (revamp §F): entries -> TESTING -> closed -> CONFIRMED
    # -> theses -> armed -> traded, from this same parse. Two
    # non-obvious exceptions: T-013 graduated from INCONCLUSIVE H-033,
    # so no CONFIRMED filter; and T-012's armed status comes only from
    # the trade log (its Status line never says armed), so a thesis
    # with a live order row counts as ever-armed. If live_trades.jsonl
    # is missing/unreadable, traded is unknown ("? traded", JSON null)
    # and the armed -> traded conversion is skipped, so a missing file
    # cannot fabricate a bottleneck. entries is non-empty (main exits
    # above otherwise), so the entries -> TESTING transition always
    # exists.
    # entry["outcome"] is UPPERCASE ("CONFIRMED", "QUEUED", ...); the
    # per-family loop lowercases it, so normalize here.
    outcomes = Counter(e["outcome"].upper() for e in entries.values())
    closed = sum(outcomes[k] for k in ("CONFIRMED", "REJECTED",
                                       "INCONCLUSIVE", "STALE"))
    testing = closed + outcomes["TESTING"] + outcomes["BLOCKED"]
    grad_theses = {tid for tids in grads.values() for tid in tids}
    traded_result, traded_info = count_traded_theses(LIVE_TRADES)
    traded_ok = traded_result is not None
    traded_theses = traded_result if traded_ok else set()
    if traded_ok:
        unknown_traded = traded_theses - all_thesis_ids
        if unknown_traded:
            # A typo'd thesis id in a trade row must not inflate traded
            # or armed: warn and drop it, like the Status/Verdict
            # mismatch warning above.
            print(f"WARNING: live_trades.jsonl names unknown theses "
                  f"{sorted(unknown_traded)} — not counted as traded")
            traded_theses -= unknown_traded
        # The note is built AFTER the filter, so its count always
        # matches the id list printed alongside it.
        traded_note = (f"{len(traded_theses)} distinct theses in "
                       f"{LIVE_TRADES.name}"
                       + (f" ({traded_info} malformed "
                          f"{'line' if traded_info == 1 else 'lines'} skipped)"
                          if traded_info else ""))
        if traded_info:
            # A malformed line may hide a thesis whose only prod order
            # was on it: say so on stdout, like the unknown-thesis
            # warning above, instead of silently reporting a smaller
            # measured count.
            print(f"WARNING: live_trades.jsonl has {traded_info} malformed "
                  f"{'line' if traded_info == 1 else 'lines'} — any thesis "
                  f"whose only prod order was on one is missing from traded")
    else:
        traded_note = traded_info
    armed_theses |= traded_theses
    traded_pipeline = traded_theses & grad_theses
    traded_pipeline_str = _fmt_ids(traded_pipeline) if traded_ok else "unknown"
    armed_note = ("" if traded_ok else " (trade-log backfill unavailable — "
                  "theses armed only via the trade log, e.g. T-012, "
                  "are not counted)")
    funnel_stages = [
        ("entries", len(entries)),
        ("TESTING", testing),
        ("closed", closed),
        ("CONFIRMED", outcomes["CONFIRMED"]),
        ("theses", len(grad_theses)),
        ("armed", len(grad_theses & armed_theses)),
        # Unknown, not zero, when the trade log is unreadable.
        ("traded", len(traded_pipeline) if traded_ok else None),
    ]
    transitions = [(r / l, f"{ln} → {rn}")
                   for (ln, l), (rn, r) in zip(funnel_stages, funnel_stages[1:])
                   if l > 0 and r is not None]
    bottleneck = min(transitions, key=lambda x: x[0])[1]
    funnel_line = ("Funnel: " + " → ".join(
        f"{v if v is not None else '?'} {n}" for n, v in funnel_stages)
        + f". Bottleneck: {bottleneck}.")
    funnel = {
        **{n.lower(): v for n, v in funnel_stages},
        "armed_overall": len(armed_theses),
        "traded_overall": len(traded_theses) if traded_ok else None,
        "traded_note": traded_note,
        "bottleneck": bottleneck,
        "line": funnel_line,
    }
    if traded_ok:
        traded_tail = (f"{traded_note} overall ({_fmt_ids(traded_theses)}), "
                       "of which the non-pipeline ones are "
                       f"{_fmt_ids(traded_theses - grad_theses)} — so "
                       f"the pipeline's own traded count is {len(traded_pipeline)}.")
    else:
        traded_tail = (f"{traded_note}, so the traded count is unknown "
                       "(not a measurement) and the armed → "
                       "traded conversion is skipped.")

    # --- JSON (gitignored, for the daily job) ---
    # No wall-clock timestamp: outputs are deterministic, so re-running
    # with unchanged inputs leaves the working tree clean.
    JSON_OUT.parent.mkdir(exist_ok=True)
    JSON_OUT.write_text(json.dumps({
        "families": families,
        "unclassified": unclassified,
        "graduations": grads,
        "funnel": funnel,
    }, indent=1) + "\n")

    # --- Markdown (committed) ---
    lines = [
        "# Family scoreboard — yield by mechanism family",
        "",
        "Generated by `scanner/family_scoreboard.py` (re-runnable, "
        "deterministic). Ranked by trade yield: theses graduated first, "
        "then confirm rate (CONFIRMED / verdict-bearing entries), then "
        "fewest rejected, then fewest inconclusive (less disproven "
        "first). STALE entries never got a verdict and are excluded from "
        "the confirm rate.",
        "",
        "How the daily job should use this: allocate the five daily pitch "
        "slots by yield. Dead families (sums, attention) get no slots "
        "regardless of their mechanical rank — they are closed by Vinny's "
        "direction. Live families (print-response, component-to-aggregate, "
        "BTC vol) get the slots, and their generalization slots in "
        "`scanner/mechanisms.md` are the first place to look for the next "
        "candidate.",
        "",
        "Per-family notes are hand-written commentary in the script's "
        "NOTES dict, current as of the last script edit — the table is "
        "always current; if a note contradicts the table, the table wins "
        "and the note needs an update.",
        "",
        "## Funnel",
        "",
        funnel_line,
        "",
        "Definitions, all from this same parse: TESTING = entries that "
        "entered TESTING (closed + TESTING + BLOCKED); closed "
        "= CONFIRMED + REJECTED + INCONCLUSIVE + STALE; theses = "
        "distinct theses graduated on an explicit 'Tracking hypothesis' "
        "/ 'Graduation package' line; armed = graduated theses that "
        "reached LIVE-ARMED (a thesis with a live order row counts as "
        "ever-armed even if its Status line no longer says so); traded "
        "= graduated theses with live order rows in live_trades.jsonl "
        f"({traded_pipeline_str}). {len(armed_theses)} "
        "theses overall ever reached LIVE-ARMED (including pre-pipeline "
        f"theses){armed_note}; {traded_tail}",
        "",
        "| Rank | Family | n | Conf | Rej | Inc | Stale | Testing | Queued | Blocked | Theses | Confirm rate | Status |",
        "|-----:|--------|---:|-----:|----:|----:|------:|--------:|-------:|--------:|-------:|-------------:|--------|",
    ]
    for rank, f in enumerate(families, 1):
        cr = f"{f['confirm_rate']:.0%}" if f["confirm_rate"] is not None else "—"
        lines.append(
            f"| {rank} | {f['family']} | {f['n']} | {f['confirmed']} | "
            f"{f['rejected']} | {f['inconclusive']} | {f['stale']} | "
            f"{f['testing']} | {f['queued']} | {f['blocked']} | "
            f"{f['theses_graduated']} | {cr} | "
            f"{f['status']} |")
    lines += ["", "## Per-family notes", ""]
    for f in families:
        noun = "entry" if f["n"] == 1 else "entries"
        lines.append(f"### {f['family']} ({f['n']} {noun}; "
                     f"members: {', '.join(f['members'])})")
        lines.append("")
        lines.append(NOTES.get(f["family"], "No note yet."))
        if f["thesis_ids"]:
            lines.append("")
            lines.append(f"Graduated theses: {', '.join(f['thesis_ids'])}.")
        lines.append("")
    if unclassified:
        lines += ["## Unclassified entries",
                  "",
                  "These entries matched no keyword rule and no override — "
                  "add an override in `family_scoreboard.py` OVERRIDES:",
                  "",
                  ", ".join(unclassified),
                  ""]
    lines.append("## Method")
    lines.append("")
    # The graduated list is generated from the parsed data, not
    # hardcoded: the table and the prose must never contradict each
    # other. Only classified hypotheses appear here: a graduation whose
    # origin is unclassified is excluded from grad_list and total_grads
    # (its hid still appears in the Unclassified section above and the
    # full map stays in the JSON "graduations" key).
    classified_hids = {hid for f in families for hid in f["members"]}
    grad_list = ", ".join(
        f"{hid}→{tid}" for hid, tids in sorted(grads.items())
        if hid in classified_hids for tid in sorted(tids)) or "none yet"
    lines.append("Classification: keyword rules in `family_scoreboard.py` "
                 "RULES (checked in order against the entry title plus its "
                 "Hypothesis line), OVERRIDES for entries the rules miss. "
                 "A thesis counts as graduated only on an explicit "
                 "'Tracking hypothesis' or 'Graduation package' line in "
                 "`scanner/theses.md` — T-016 does not count for H-069 "
                 "(the thesis came first; H-069 is its standing test). "
                 f"Graduated theses: {grad_list}. Graduation measures the "
                 "pipeline reaching a draft, not a trade — arm status "
                 "lives in theses.md, not here.")
    lines.append("")
    MD_OUT.write_text("\n".join(lines))

    total_grads = sum(len(v) for hid, v in grads.items()
                      if hid in classified_hids)
    print(f"parsed {len(entries)} hypotheses, {total_grads} graduations")
    print(funnel_line)
    print(f"unclassified: {unclassified if unclassified else 'none'}")
    print("ranked families:")
    for rank, f in enumerate(families, 1):
        cr = f"{f['confirm_rate']:.0%}" if f["confirm_rate"] is not None else "—"
        print(f"  {rank:2d}. {f['family']:<22s} theses={f['theses_graduated']} "
              f"confirm={cr} closed={f['closed']} n={f['n']} "
              f"[{f['status']}]")
    print(f"wrote {MD_OUT} and {JSON_OUT}")


if __name__ == "__main__":
    main()

# Code review — gate-check-codereview-r5-part3 (2026-11-22)

- model: gemini-4-carbon
- thinking: low

## Prompt (diff reviewed)

You are reviewing a code diff for a small quantitative-trading lab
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
diff --git a/scanner/gate_check.py b/scanner/gate_check.py
new file mode 100644
index 0000000..8151114
--- /dev/null
+++ b/scanner/gate_check.py
@@ -0,0 +2243,1023 @@
+                             "planned positions in the bayes plan "
+                             "well-formed with verified fees",
+                             "; ".join(pos_problems), "FAIL")
+        elif is_legacy_armed(thesis_id, section):
+            planned = []  # retrospective: timeline path below, not a
+            # $0 candidate pass — a closed thesis's live risk is what
+            # the journal can verify.
+        else:
+            return Check("4. cap-math",
+                         "planned positions present in the bayes plan",
+                         "probationary thesis with no planned positions "
+                         "in its bayes plan", "FAIL")
+    elif not is_legacy_armed(thesis_id, section):
+        planned, max_legs = _parse_planned_positions(section)
+        if not planned:
+            return Check("4. cap-math",
+                         "planned positions stated with numbers (size + "
+                         "entry price per leg)",
+                         "no parseable planned positions in thesis header",
+                         "FAIL")
+        if max_legs is not None and len(planned) > max_legs:
+            problems.append(f"planned legs {len(planned)} exceed stated "
+                            f"max {max_legs} legs")
+    # Named legs aggregate by (ticker, side): two tranches on the same
+    # contract are ONE position for the per-position cap (two $1.50
+    # tranches breach a $2.50 cap once filled, even though each alone
+    # passes). Unnamed legs (no ticker) are checked individually.
+    planned_by_key = {}
+    planned_sum_c = 0.0
+    for p in planned:
+        ml_c = _position_max_loss_cents(p, when)
+        planned_sum_c += ml_c
+        if p.get("name"):
+            key = (str(p["name"]), str(p.get("side", "yes")).lower())
+            planned_by_key[key] = planned_by_key.get(key, 0.0) + ml_c
+        elif ml_c > pos_cap_c + 1e-9:
+            problems.append(f"planned unnamed {p.get('side', 'yes')} "
+                            f"position max loss ${ml_c / 100:.2f} exceeds "
+                            f"per-position cap ${pos_cap:.2f}")
+    for (tk, s), agg_c in planned_by_key.items():
+        if agg_c > pos_cap_c + 1e-9:
+            problems.append(f"planned position {tk} {s} max loss "
+                            f"${agg_c / 100:.2f} exceeds per-position "
+                            f"cap ${pos_cap:.2f}")
+    if planned:
+        # Size-function table, when the thesis states one (Unicode →
+        # or ASCII ->): the stated size must FIT the cap under the
+        # true per-order fee (the thesis may undersize; it must not
+        # oversize). Scanned in the header only (journal bullets must
+        # not match), and each row is priced at ITS leg's venue — a
+        # Kalshi row on a cross-venue thesis must not be validated
+        # against the lower PMUS fee.
+        header = header_of(section)
+        for bullet in _bullets(header):
+            for m in re.finditer(r"ask (\d+)c (?:→|->) (\d+) contracts?\b",
+                                 bullet):
+                # Each row is priced at ITS leg's venue: the nearest
+                # venue mention before the row in the bullet (a
+                # cross-venue single-bullet table prices each row at
+                # its own venue); a dedicated PMUS bullet ('- **Sizing
+                # (PMUS):** ask 50c -> 5 contracts') resolves PMUS
+                # from the header's single-venue fallback.
+                bvenue = _claim_venue(bullet, m.start(), header)
+                ask, n = int(m.group(1)), int(m.group(2))
+                try:
+                    true_fee = fee_cents(n, ask, bvenue, when)
+                except ValueError as e:
+                    return Check("4. cap-math",
+                                 "size-table fee computable",
+                                 str(e), "FAIL")
+                if n * ask + true_fee > pos_cap_c + 1e-9:
+                    return Check(
+                        "4. cap-math",
+                        f"size table ask {ask}c -> {n} contracts fits cap "
+                        f"${pos_cap:.2f} at true per-order fee",
+                        f"{n} x {ask}c + fee {true_fee}c = "
+                        f"${(n * ask + true_fee) / 100:.2f} exceeds cap",
+                        "FAIL")
+        details.append(f"planned legs sum ${planned_sum_c / 100:.2f} "
+                       f"(each <= per-position cap ${pos_cap:.2f})")
+    # (b) Timeline: any lot this thesis ever held must have been within
+    # the cap (also catches a probationary thesis that already traded
+    # live over-cap).
+    own_timeline = [v for (th, _tk, _s), v in max_pos.items()
+                    if th == thesis_id]
+    own_max = max(own_timeline) if own_timeline else 0.0
+    if own_max > pos_cap + 1e-9:
+        problems.append(f"timeline max per-position loss ${own_max:.2f} "
+                        f"exceeds cap ${pos_cap:.2f}")
+    # (c) Factor bucket. Planned positions + currently-open lots
+    # sharing the factor — except where a planned position IS an open
+    # lot (same ticker+side): there the bucket takes the planned total
+    # (the SUM of its tranches) against the open lot's max loss and
+    # adds only the excess, or the candidate's exposure is counted
+    # twice once a leg is live. Legacy theses (no planned positions)
+    # use the timeline max bucket (their historical simultaneous
+    # exposure).
+    if planned:
+        bucket_c = planned_sum_c
+        for (th, tk, s), lot in open_lots.items():
+            f = factors.get(th, {})
+            if not (isinstance(f, dict) and f.get("factor") == factor):
+                continue
+            lot_ml = (sz.lot_max_loss_c(lot["qty"], lot["avg_c"])
+                      + lot["fees_c"])
+            if th == thesis_id and (tk, s) in planned_by_key:
+                bucket_c += max(0.0, lot_ml - planned_by_key[(tk, s)])
+            else:
+                bucket_c += lot_ml
+        bucket = bucket_c / 100.0
+    else:
+        bucket = max_bucket.get(factor, 0.0)
+    if bucket > bucket_cap + 1e-9:
+        problems.append(f"factor bucket ${bucket:.2f} exceeds cap "
+                        f"${bucket_cap:.2f}")
+    details.append(f"bucket '{factor}' ${bucket:.2f} vs ${bucket_cap:.2f}")
+    if own_max and not planned:
+        details.append(f"timeline max per-position ${own_max:.2f} vs "
+                       f"${pos_cap:.2f}")
+    bar = (f"position <= ${pos_cap:.2f}, bucket '{factor}' <= "
+           f"${bucket_cap:.2f} (portfolio ${portfolio_c / 100:.2f} "
+           f"from {pf_source})")
+    return Check("4. cap-math", bar, "; ".join(problems or details),
+                 "FAIL" if problems else "PASS")
+
+
+# ------------------------------------------------------------- check 5
+
+def _transcript_path_ok(path_str, thesis_id):
+    """A cited transcript path is usable iff it names this thesis and
+    resolves inside gemini_logs/ (a bare 'T-01' must not match T-010)."""
+    if not path_str:
+        return False
+    p = (REPO / path_str).resolve()
+    try:
+        p.relative_to(GEMINI_LOGS.resolve())
+    except ValueError:
+        return False
+    return bool(re.search(rf"redteam-{re.escape(thesis_id)}(?=[-_.])",
+                          p.name))
+
+
+def _transcript_matches_journal(transcript, journal_row):
+    """The cited transcript must be the journal row's own run: the
+    transcript filename carries the run's UTC timestamp
+    (YYYY-MM-DD_HHMMSS), and the journal row carries the same run's
+    'ts'. They must agree within 5 minutes (writer skew). A cited
+    transcript from an EARLIER run must not stand in for the latest
+    journal run's verdict."""
+    if not transcript or not isinstance(journal_row, dict):
+        return False
+    m = re.search(r"(\d{4}-\d{2}-\d{2})_(\d{2})(\d{2})(\d{2})",
+                  transcript)
+    if not m:
+        return False
+    try:
+        t_ts = datetime(int(m.group(1)[:4]), int(m.group(1)[5:7]),
+                        int(m.group(1)[8:10]), int(m.group(2)),
+                        int(m.group(3)), int(m.group(4)),
+                        tzinfo=timezone.utc)
+        j_ts = datetime.fromisoformat(
+            str(journal_row.get("ts", "")).replace("Z", "+00:00"))
+    except ValueError:
+        return False
+    if j_ts.tzinfo is None:
+        j_ts = j_ts.replace(tzinfo=timezone.utc)
+    return abs((t_ts - j_ts).total_seconds()) <= 300
+
+
+def _recorded_redteam_verdicts(section):
+    """Arming verdicts recorded in the thesis text: [(verdict, transcript
+    path or None)], in file order. Parsed bullet by bullet (a bullet
+    never spans into the next one, so 'red-team' in one bullet cannot
+    pair with a VERDICT: in the next). The verdict is the LAST one in
+    the bullet and the transcript is the LAST gemini_logs path in it —
+    'Prior VERDICT: PASS (_1.md) superseded -> VERDICT: KILL' is a
+    KILL, and 'Prior VERDICT: REVISE (_1.md), re-ran -> VERDICT: PASS
+    (_2.md)' is a PASS on _2.md. 'redteam' / 'red team' count as
+    'red-team'. A bullet is a weekly position check — and skipped —
+    only when it says so ('weekly red-team' / 'weekly pass' / 'weekly
+    position check'); a bullet that merely mentions a weekly series
+    (weekly jobless claims, weekly EIA) is a real arming verdict. The
+    transcript path is the LAST gemini_logs path in the bullet (it may
+    sit after the VERDICT, and a wrapped path 'gemini_logs/\\n
+    2026-...md' is rejoined)."""
+    out = []
+    for bullet in _bullets(section):
+        if not re.search(r"red[\s-]?team", bullet, re.I):
+            continue
+        if re.search(r"\bweekly\s+(?:position\s+)?(?:red[\s-]?team|check|"
+                     r"pass\b(?!\s*:))", bullet, re.I):
+            continue
+        verdicts = OLD_VERDICT_RE.findall(bullet)
+        if not verdicts:
+            continue
+        t = None
+        for tm in re.finditer(r"gemini_logs/\s*([^\s\)\]]+\.md)", bullet):
+            t = "gemini_logs/" + tm.group(1)
+        verdict = OLD_TO_NEW.get(verdicts[-1].upper(),
+                                 verdicts[-1].upper())
+        out.append((verdict, t))
+    return out
+
+
+def check_redteam(thesis_id, section, pre_redteam=False):
+    """Check 5: latest arming-scope red-team verdict is PASS + transcript.
+
+    PASS clears ONLY on a trailing fenced-JSON PASS, verified in the
+    transcript file itself. A prose KEEP/EXIT (old era) can FAIL the
+    check but never passes it — including when parse_json_verdict
+    deliberately returns None on a malformed JSON block (a prose
+    'VERDICT: PASS' elsewhere in the file must not override that
+    fail-closed None). The journal's LATEST arming row is decisive:
+    an unparseable latest run is a FAIL, not a pass on an earlier
+    run's PASS. No glob fallback: the recorded bullet must cite its
+    exact transcript path, and the path must belong to this thesis."""
+    if pre_redteam:
+        return Check("5. redteam",
+                     "arming-scope red-team verdict PASS + transcript",
+                     "not yet run (pre-redteam mode)", "N/A")
+    if _jsonl_problem(JOURNAL):
+        return Check("5. redteam",
+                     "second_opinion.jsonl readable without corrupt lines",
+                     _jsonl_problem(JOURNAL), "FAIL")
+    recorded = _recorded_redteam_verdicts(section)
+    journal = journal_arming_rows(thesis_id)
+    journal_latest = None  # (verdict, via_json) of the LATEST arming row
+    journal_undecidable = False
+    if journal:
+        v = parse_json_verdict(journal[-1].get("response", ""))
+        if v is not None:
+            journal_latest = (v, True)
+        else:
+            pv = prose_verdict(journal[-1].get("response", ""))
+            if pv is not None:
+                journal_latest = (pv, False)
+            else:
+                journal_undecidable = True
+    if not recorded and journal_latest is None and not journal_undecidable:
+        if is_legacy_armed(thesis_id, section):
+            return Check("5. redteam",
+                         "arming-scope red-team verdict PASS + transcript",
+                         "LEGACY: armed pre-revamp (frozen legacy set), "
+                         "no arming-scope verdict on file (weekly "
+                         "position checks only); retrospective only, not "
+                         "a pass", "N/A")
+        return Check("5. redteam",
+                     "arming-scope red-team verdict PASS + transcript",
+                     "no arming-scope red-team verdict on file", "FAIL")
+    if journal_undecidable:
+        return Check("5. redteam",
+                     "latest journal arming run has a parseable verdict",
+                     "latest journal arming run is unparseable (no JSON "
+                     "block, no prose verdict)", "FAIL")
+    latest = recorded[-1][0] if recorded else journal_latest[0]
+    transcript = recorded[-1][1] if recorded else None
+    # Journal cross-check: the latest journal verdict contradicting
+    # the thesis record fails. A prose-only latest journal run fails
+    # outright: its verdict is unverifiable, so an older transcript's
+    # PASS must not stand in for it (via_json is load-bearing, not
+    # dead data).
+    if journal_latest is not None and not journal_latest[1]:
+        return Check("5. redteam",
+                     "latest journal arming run has a parseable JSON "
+                     "verdict",
+                     f"latest journal arming run is prose-only "
+                     f"({journal_latest[0]}); a prose verdict never "
+                     f"clears the gate", "FAIL")
+    if journal_latest is not None and recorded:
+        if journal_latest[0] != recorded[-1][0]:
+            return Check("5. redteam",
+                         "journal arming verdict agrees with thesis record",
+                         f"journal latest {journal_latest[0]}, "
+                         f"thesis latest {recorded[-1][0]}", "FAIL")
+    if latest != "PASS":
+        detail = f"latest arming verdict {latest}"
+        if transcript:
+            detail += f" (transcript {transcript})"
+        return Check("5. redteam",
+                     "arming-scope red-team verdict PASS + transcript",
+                     detail, "FAIL")
+    # PASS claimed: the recorded bullet must cite its exact transcript
+    # path, the path must belong to this thesis and exist, the
+    # transcript's own trailing JSON block must parse to PASS, and —
+    # when a journal arming row exists — the cited transcript must be
+    # THAT run's transcript (filename timestamp vs the row's ts), not
+    # an earlier run's.
+    if transcript is None or not _transcript_path_ok(transcript, thesis_id):
+        return Check("5. redteam",
+                     "arming-scope red-team verdict PASS + transcript",
+                     "PASS recorded but no valid transcript path cited "
+                     "in the thesis record", "FAIL")
+    if journal and not _transcript_matches_journal(transcript,
+                                                   journal[-1]):
+        return Check("5. redteam",
+                     "cited transcript is the latest journal arming "
+                     "run's transcript",
+                     f"transcript {transcript} does not correspond to "
+                     f"the latest journal arming run", "FAIL")
+    if not (REPO / transcript).exists():
+        return Check("5. redteam",
+                     "arming-scope red-team verdict PASS + transcript",
+                     f"PASS recorded but transcript {transcript} not in "
+                     f"gemini_logs/", "FAIL")
+    text = (REPO / transcript).read_text(encoding="utf-8")
+    file_verdict = parse_json_verdict(text)
+    if file_verdict != "PASS":
+        prose = prose_verdict(text)
+        return Check("5. redteam",
+                     "transcript's trailing JSON block parses to PASS",
+                     f"transcript {transcript} parses as "
+                     f"{file_verdict or ('prose ' + str(prose))}; a prose "
+                     f"PASS never clears the bar", "FAIL")
+    return Check("5. redteam",
+                 "arming-scope red-team verdict PASS + transcript",
+                 f"PASS, transcript {transcript} agrees", "PASS")
+
+
+# ------------------------------------------------------------- check 6
+
+def check_catalyst(thesis_id, section):
+    """Check 6: trigger is a named, dated catalyst present in catalysts.md."""
+    plan = load_bayes_plan(thesis_id)
+    candidates = []  # (month, day, keyword, where)
+    if plan and plan.get("catalyst"):
+        cat = str(plan["catalyst"])
+        # ISO dates too ('2026-11-25 CPI'): _first_date handles ISO
+        # and 'Month D, YYYY'; a yearless 'Month D' falls back to
+        # parse_month_day (catalysts.md bullets carry no year).
+        d = _first_date(cat)
+        md = (d.month, d.day) if d else parse_month_day(cat)
+        low = cat.lower()
+        for kw in EVENT_KEYWORDS:
+            if re.search(rf"\b{re.escape(kw)}s?\b", low):
+                if md:
+                    candidates.append((md[0], md[1], kw,
+                                       "bayes plan catalyst"))
+    # Candidates come only from trigger/catalyst lines in the header
+    # bullets (before the first dated journal line). Any line with a
+    # keyword + date matches otherwise — fee-regime notes, settlement
+    # asides, and model descriptions all false-positive.
+    header = header_of(section)
+    trigger_re = re.compile(
+        r"catalyst|trigger|resolv|resolution|print|settle|expir|expected"
+        r"|hard window|entry|invalidation", re.I)
+    for line in header.splitlines():
+        if not trigger_re.search(line):
+            continue
+        low = line.lower()
+        # Pair a keyword with a date only when they sit near each
+        # other in the line (<= 60 chars): a long line mentioning two
+        # events must not pair one event's keyword with the other's
+        # date ("Oct FOMC legs ... AK last Nov 18" is not FOMC 11/18).
+        # The date regex keeps a trailing 'c' so parse_month_day can
+        # reject strikes ('Dec 25c' is a price, not a date), and the
+        # lookahead rejects times ('Dec 08:30'), rates ('Dec 4.25%')
+        # and cent prices ('Dec 25¢') outright. ISO dates count too.
+        dates = []
+        for im in re.finditer(r"(20\d\d-\d\d-\d\d)", line):
+            try:
+                idate = date.fromisoformat(im.group(1))
+            except ValueError:
+                continue
+            dates.append((im.start(), (idate.month, idate.day)))
+        for m in re.finditer(
+                r"\b(?:" + "|".join(
+                    sorted(MONTH_NUM, key=len, reverse=True))
+                + r")\.?\s+0?\d{1,2}(?:st|nd|rd|th)?c?(?!\d|:\d|\.\d|¢)"
+                  r"(?:\s*,?\s*\d{4})?",
+                line, re.I):
+            md = parse_month_day(m.group(0))
+            if md:
+                dates.append((m.start(), (md[0], md[1])))
+        for kw in EVENT_KEYWORDS:
+            for km in re.finditer(rf"\b{re.escape(kw)}s?\b", low):
+                for dpos, md in dates:
+                    if md and abs(km.start() - dpos) <= 60:
+                        candidates.append((md[0], md[1], kw,
+                                           line.strip()[:80]))
+    if not candidates:
+        return Check("6. catalyst",
+                     "named, dated catalyst in catalysts.md",
+                     "no dated catalyst found in thesis text or bayes plan",
+                     "FAIL")
+    cat_text = _read_text(CATALYSTS).lower()
+    # Match only on the curated top-level bullets ("- " at column 0):
+    # the indented UPDATE log lines are multi-topic paragraphs, and a
+    # line-level keyword+date match false-positives on them. The
+    # keyword must sit within 60 chars of the date in the bullet.
+    # (catalysts.md bullets carry no year, so the year is not matched.)
+    # A 2-day calendar entry ('Sept 17-18') matches a thesis citing
+    # either day; the range's start must be day-1 (a '15 - 8:30' time
+    # is not a range ending on the 8th), and a day followed by ':30'
+    # is a time, not a date.
+    def _cat_match(month, day, kw):
+        names = MONTH_NAMES[month]
+        parts = [rf"0?{day}\b(?!:\d)"]
+        if day >= 2:
+            parts.append(rf"0?{day - 1}\s*-\s*0?{day}\b(?!:\d)")
+        day_pat = (r"\b(?:" + "|".join(names) + r")\.?\s+(?:" +
+                   "|".join(parts) + r")")
+        for line in cat_text.splitlines():
+            if not line.startswith("- "):
+                continue
+            if not re.search(rf"\b{re.escape(kw)}s?\b", line):
+                continue
+            for m in re.finditer(day_pat, line):
+                span = line[max(0, m.start() - 60):m.end() + 60]
+                if re.search(rf"\b{re.escape(kw)}s?\b", span):
+                    return True
+        return False
+
+    # The bayes plan catalyst is AUTHORITATIVE when present: if it does
+    # not match catalysts.md, the check fails on it — another line
+    # mentioning a different valid catalyst must not rescue a wrong
+    # plan catalyst, and a plan catalyst with no dated event keyword
+    # at all fails rather than falling through to header lines. A plan
+    # catalyst matching two keywords ('Dec 18 Fed FOMC') is tried on
+    # each of them.
+    plan_has_catalyst = bool(plan and plan.get("catalyst"))
+    plan_candidates = [c for c in candidates if c[3] == "bayes plan catalyst"]
+    if plan_has_catalyst and not plan_candidates:
+        return Check("6. catalyst",
+                     "named, dated catalyst in catalysts.md",
+                     "bayes plan catalyst has no dated event keyword "
+                     "(plan catalyst is authoritative; no other line "
+                     "can rescue it)", "FAIL")
+    pool = plan_candidates if plan_has_catalyst else candidates
+    for month, day, kw, where in pool:
+        if _cat_match(month, day, kw):
+            return Check("6. catalyst",
+                         "named, dated catalyst in catalysts.md",
+                         f"{kw.upper()} {month:02d}/{day:02d} in "
+                         f"catalysts.md (from: {where})", "PASS")
+    m, d, kw, where = pool[0]
+    return Check("6. catalyst",
+                 "named, dated catalyst in catalysts.md",
+                 f"{kw.upper()} {m:02d}/{d:02d} (from: {where}) not found "
+                 f"in catalysts.md", "FAIL")
+
+
+# ------------------------------------------------------------------ main
+
+def run_gate(thesis_id, pre_redteam=False):
+    """All six checks; a checker error fails its check closed (never a
+    traceback, never a silent pass). The record load itself is inside
+    the guard too: a malformed bayes-plan JSON (raised inside
+    is_probationary) must not traceback either."""
+    try:
+        section = thesis_section(thesis_id)
+        probationary = is_probationary(section, thesis_id)
+    except SystemExit:
+        raise
+    except Exception as e:  # noqa: BLE001 - fail closed, with the cause
+        return [Check("0. gate", "thesis record loads without error",
+                      f"checker error: {type(e).__name__}: {e}", "FAIL")]
+    specs = [
+        ("1. arming-bars", lambda: check_arming_bars(
+            thesis_id, section, probationary)),
+        ("2. bayes-math", lambda: check_bayes_math(
+            thesis_id, section, probationary)),
+        ("3. fee-math", lambda: check_fee_math(thesis_id, section)),
+        ("4. cap-math", lambda: check_cap_math(
+            thesis_id, section, probationary)),
+        ("5. redteam", lambda: check_redteam(
+            thesis_id, section, pre_redteam)),
+        ("6. catalyst", lambda: check_catalyst(thesis_id, section)),
+    ]
+    results = []
+    for name, fn in specs:
+        try:
+            results.append(fn())
+        except Exception as e:  # noqa: BLE001 - fail closed, with the cause
+            results.append(Check(name, "check runs without error",
+                                 f"checker error: {type(e).__name__}: {e}",
+                                 "FAIL"))
+    return results
+
+
+def selftest():
+    """T-009 (settled, known-good) must PASS; T-018 (killed) must FAIL,
+    with the expected per-check outcomes. Also asserts the exact-integer
+    fee math, the PMUS S-069 coefficient boundaries, and the strict
+    bars parser on synthetic text."""
+    failures = []
+
+    def expect(cond, msg):
+        if not cond:
+            failures.append(msg)
+
+    # --- T-009: overall PASS; 1/2/5 N/A (legacy/full-path), 3/4/6 PASS.
+    r009 = {c.name.split(".")[0]: c for c in run_gate("T-009")}
+    expect(all(c.status != "FAIL" for c in r009.values()),
+           f"T-009: unexpected FAIL: {[c.line() for c in r009.values() if c.status == 'FAIL']}")
+    expect(r009["1"].status == "N/A", f"T-009 check 1: {r009['1'].line()}")
+    expect(r009["2"].status == "N/A", f"T-009 check 2: {r009['2'].line()}")
+    expect(r009["3"].status == "PASS", f"T-009 check 3: {r009['3'].line()}")
+    expect(r009["4"].status == "PASS", f"T-009 check 4: {r009['4'].line()}")
+    expect(r009["5"].status == "N/A", f"T-009 check 5: {r009['5'].line()}")
+    expect(r009["6"].status == "PASS", f"T-009 check 6: {r009['6'].line()}")
+
+    # --- T-018: overall FAIL; math checks pass, registry + red-team fail.
+    r018 = {c.name.split(".")[0]: c for c in run_gate("T-018")}
+    expect(any(c.status == "FAIL" for c in r018.values()),
+           "T-018: expected FAIL, all checks passed")
+    expect(r018["1"].status == "PASS", f"T-018 check 1: {r018['1'].line()}")
+    expect(r018["2"].status == "PASS", f"T-018 check 2: {r018['2'].line()}")
+    expect(r018["3"].status == "PASS", f"T-018 check 3: {r018['3'].line()}")
+    expect(r018["4"].status == "FAIL", f"T-018 check 4: {r018['4'].line()}")
+    expect("factors.json" in r018["4"].found,
+           f"T-018 check 4 should cite factors.json: {r018['4'].line()}")
+    expect(r018["5"].status == "FAIL", f"T-018 check 5: {r018['5'].line()}")
+    expect(r018["6"].status == "PASS", f"T-018 check 6: {r018['6'].line()}")
+
+    # --- Exact-integer Kalshi fees (float math.ceil overcharges here).
+    expect(kalshi_fee_cents(4, 50) == 7,
+           f"fee 4x50c should be 7c, got {kalshi_fee_cents(4, 50)}")
+    expect(kalshi_fee_cents(8, 50) == 14,
+           f"fee 8x50c should be 14c, got {kalshi_fee_cents(8, 50)}")
+    expect(kalshi_fee_cents(16, 25) == 21,
+           f"fee 16x25c should be 21c, got {kalshi_fee_cents(16, 25)}")
+    expect(kalshi_fee_cents(165, 3) == 34,
+           f"fee 165x3c should be 34c (per order), got "
+           f"{kalshi_fee_cents(165, 3)}")
+    expect(kalshi_fee_cents(1, 3) == 1, "fee 1x3c should be 1c")
+
+    # --- PMUS S-069 coefficient boundaries.
+    expect(pmus_fee_coefficient(date(2026, 11, 20)) == PMUS_GROSS_COEF,
+           "PMUS coef Nov 20 should be gross 0.0695")
+    expect(pmus_fee_coefficient(date(2026, 11, 21)) == PMUS_NET_COEF,
+           "PMUS coef Nov 21 should be net 0.02085")
+    expect(pmus_fee_coefficient(date(2026, 12, 31)) == PMUS_NET_COEF,
+           "PMUS coef Dec 31 should be net 0.02085")
+    expect(pmus_fee_coefficient(date(2027, 1, 1)) == PMUS_GROSS_COEF,
+           "PMUS coef Jan 1 2027 should be gross 0.0695")
+    expect(pmus_fee_cents(1, 50, date(2026, 11, 21)) == 1,
+           "PMUS net fee at 50c should be 1c (ceil(0.02085*25))")
+    expect(pmus_fee_cents(1, 50, date(2026, 11, 20)) == 2,
+           "PMUS gross fee at 50c should be 2c (ceil(0.0695*25))")
+
+    # --- Negative numbers must stay negative (sign-swallowing is a
+    # fail-open: a -EV thesis must never parse as +EV).
+    neg = """
+- **Status:** DRAFT (probationary)
+- **Mechanism:** M-06 anchoring.
+- **Invalidation:** nowcast revises to close the gap.
+- **Economics:** Net edge = 45.0 - 46.0 - 2.0 = -3.0c/contract.
+- **Arming bars (§2):** paper trades: 14; net paper P&L: -$4.92 after fees;
+  largest single trade: 21% of paper P&L; average edge: -3.2c after
+  round-trip fees.
+"""
+    bars = parse_arming_bars(neg)
+    expect(bars["paper_pnl"] == -4.92,
+           f"negative paper P&L must parse as -4.92, got {bars['paper_pnl']}")
+    expect(bars["avg_edge"] == -3.2,
+           f"negative avg edge must parse as -3.2, got {bars['avg_edge']}")
+    c = check_arming_bars("T-XXX", neg, probationary=True)
+    expect(c.status == "FAIL" and "-3.0c" in c.found,
+           f"net edge -3.0c should FAIL probationary check 1: {c.line()}")
+
+    # --- Strict bars parser on synthetic full-path text (in-memory only).
+    good = """
+- **Status:** PAPER
+- **Mechanism:** M-06 anchoring, trade form.
+- **Invalidation:** nowcast revises to close the gap.
+- **Arming bars (§2):** paper trades: 14; net paper P&L: +$4.92 after fees;
+  largest single trade: 21% of paper P&L; average edge: +3.2c after
+  round-trip fees.
+"""
+    bars = parse_arming_bars(good)
+    expect(bars["paper_trades"] == 14, f"bars paper_trades: {bars}")
+    expect(bars["paper_pnl"] == 4.92, f"bars paper_pnl: {bars}")
+    expect(bars["concentration"] == 21.0, f"bars concentration: {bars}")
+    expect(bars["avg_edge"] == 3.2, f"bars avg_edge: {bars}")
+    expect(bars["mechanism"] and bars["invalidation"],
+           f"bars mechanism/invalidation: {bars}")
+    bad = good.replace("largest single trade: 21%",
+                       "largest single trade (<40%): 55%")
+    c = check_arming_bars("T-XXX", bad, probationary=False)
+    expect(c.status == "FAIL" and "40%" in c.found,
+           f"concentration 55% should FAIL bar 3: {c.line()}")
+    c = check_arming_bars("T-XXX", good.replace(
+        "paper trades: 14", "paper trades: 6"), probationary=False)
+    expect(c.status == "FAIL" and "bar 1" in c.found,
+           f"6 paper trades should FAIL bar 1: {c.line()}")
+
+    # --- 'Nov 2026' is a year, not Nov 20; 'Sept' parses.
+    expect(parse_month_day("hold to settlement (Nov 2026 midterms)") is None,
+           "'Nov 2026' must not parse as Nov 20")
+    expect(parse_month_day("Sept 18, 2026") == (9, 18, 2026),
+           f"'Sept 18, 2026' should parse: {parse_month_day('Sept 18, 2026')}")
+    expect(parse_month_day("December 10") == (12, 10, None),
+           "'December 10' should parse")
+
+    # --- PMUS legs vs cross-venue mentions.
+    expect(has_pmus_legs("dir A = buy X on Kalshi @ yes_ask + buy not-X "
+                         "on PMUS @ comp ask"),
+           "buy on PMUS @ ask is a PMUS leg")
+    expect(not has_pmus_legs("PMUS BBO reads in only; T-003 PMUS screen "
+                             "every watch run"),
+           "PMUS BBO/screen mentions are not PMUS legs")
+
+    # --- 'may' as a modal verb is not the month of May.
+    expect(parse_month_day("spread may 5c widen before Nov 13 CPI")
+           == (11, 13, None),
+           "'may 5c ... Nov 13' should parse as Nov 13, not May 5")
+    expect(parse_month_day("May 5, 2026") == (5, 5, 2026),
+           "'May 5, 2026' should parse")
+    expect(parse_month_day("Dec 1st, 2026") == (12, 1, 2026),
+           "'Dec 1st, 2026' should parse")
+
+    # --- Fee helpers validate inputs instead of truncating: 0.29*100
+    # is 28.999... in float but rounds to the correct 29c; a genuinely
+    # non-integer price (50.5c) must raise.
+    expect(kalshi_fee_cents(1, 0.29 * 100) == kalshi_fee_cents(1, 29),
+           "0.29*100 should round to 29c, not truncate to 28c")
+    try:
+        kalshi_fee_cents(1, 50.5)
+        expect(False, "a 50.5c price should raise, not round silently")
+    except ValueError:
+        pass
+    try:
+        fee_cents(1, 50, "polymarket_us", date(2026, 11, 21))
+    except ValueError:
+        expect(False, "venue alias 'polymarket_us' should normalise to "
+               "pmus")
+    try:
+        fee_cents(1, 50, "unknown-venue")
+        expect(False, "unknown venue should raise, not fall back to "
+               "Kalshi")
+    except ValueError:
+        pass
+
+    # --- 'net edge >= 2c' is the bar, not a stated edge; a gross P&L
+    # is not the net P&L; a parenthesised threshold is not the actual.
+    bar_only = """
+- **Status:** DRAFT (probationary)
+- **Mechanism:** M-06 anchoring.
+- **Invalidation:** nowcast revises to close the gap.
+- **Economics:** (b) net edge >= 2c/pair after EXACT taker fees.
+"""
+    c = check_arming_bars("T-XXX", bar_only, probationary=True)
+    expect(c.status == "FAIL" and "net edge not stated" in c.found,
+           f"'net edge >= 2c' must not parse as a stated edge: {c.line()}")
+    gross = good.replace("net paper P&L: +$4.92 after fees",
+                         "Paper P&L: $1.00 gross, -$2.00 net")
+    bars = parse_arming_bars(gross)
+    expect(bars["paper_pnl"] == -2.00,
+           f"gross/net P&L must parse the net -2.00, got "
+           f"{bars['paper_pnl']}")
+    ok_conc = good.replace("largest single trade: 21%",
+                           "largest single trade (<40%): 28%")
+    bars = parse_arming_bars(ok_conc)
+    expect(bars["concentration"] == 28.0,
+           f"'(<40%): 28%' must parse 28, got {bars['concentration']}")
+
+    # --- Round-3 fixes: strikes/times are not dates; Feb 30 / Nov 31
+    # do not exist.
+    expect(parse_month_day("Buy Dec 25c YES ahead of Dec 10 CPI")
+           == (12, 10, None),
+           "'Dec 25c ... Dec 10' should parse as Dec 10, not Dec 25")
+    expect(parse_month_day("Dec 08:30 ET") is None,
+           "'Dec 08:30' is a time, not a date")
+    expect(parse_month_day("Feb 30, 2026") is None,
+           "'Feb 30' is not a real day")
+    expect(parse_month_day("Nov 31, 2026") is None,
+           "'Nov 31' is not a real day")
+
+    # --- _first_date takes the EARLIEST date in the text.
+    expect(_first_date("Oct 15: for 2026-12-31 contract")
+           == date(2026, 10, 15),
+           "bullet date Oct 15 must beat the later ISO expiry Dec 31")
+    expect(_first_date("2026-11-25 CPI") == date(2026, 11, 25),
+           "ISO date in a plan catalyst must parse")
+
+    # --- _count_int / _price_int reject bools and non-integers.
+    expect(_count_int(9.999999999999998) == 10,
+           "9.999... should round to 10, not truncate to 9")
+    for bad_count in (1.5, True, 0, -3):
+        try:
+            _count_int(bad_count)
+            expect(False, f"_count_int({bad_count!r}) should raise")
+        except ValueError:
+            pass
+    try:
+        _price_int(True)
+        expect(False, "_price_int(True) should raise")
+    except ValueError:
+        pass
+
+    # --- PMUS S-069 window is ET days, not UTC days; naive datetimes
+    # raise instead of guessing.
+    expect(pmus_fee_coefficient(
+        datetime(2026, 11, 21, 1, 30, tzinfo=timezone.utc))
+        == PMUS_GROSS_COEF,
+        "2026-11-21T01:30Z is Nov 20 20:30 EST (pre-rebate, gross)")
+    expect(pmus_fee_coefficient(
+        datetime(2027, 1, 1, 1, 30, tzinfo=timezone.utc))
+        == PMUS_NET_COEF,
+        "2027-01-01T01:30Z is Dec 31 20:30 EST (in rebate, net)")
+    try:
+        pmus_fee_coefficient(datetime(2026, 11, 21, 1, 30))
+        expect(False, "naive PMUS datetime should raise")
+    except ValueError:
+        pass
+
+    # --- 'not probationary' / 'graduated from probationary' are not
+    # probationary.
+    expect(not is_probationary(
+        "- **Status:** DRAFT (not probationary)", "T-XXX"),
+        "'not probationary' must not route onto SS2b")
+    expect(not is_probationary(
+        "- **Status:** ARMED (graduated from probationary 2026-11-25)",
+        "T-XXX"),
+        "'graduated from probationary' must not route onto SS2b")
+
+    # --- PMUS legs: venue-first and 'Polymarket US' count; a Kalshi
+    # cross-check does not.
+    expect(has_pmus_legs("- **Execution:** PMUS — buy YES at 45c"),
+           "'PMUS — buy YES' is a PMUS leg")
+    expect(has_pmus_legs("buy YES on Polymarket US @ 45c"),
+           "'buy YES on Polymarket US @' is a PMUS leg")
+    expect(not has_pmus_legs(
+        "- **Entry trigger:** Buy Kalshi YES when PMUS BBO reads > 55c"),
+        "'Buy Kalshi YES when PMUS BBO' is a Kalshi cross-check")
+
+    # --- Stated net edge: a subtraction is its result; '>=' plus a
+    # later '=' on the line is not a value.
+    expect(_stated_net_edge("net edge = 5.0c - 7.5c") == -2.5,
+           "'net edge = 5.0c - 7.5c' is -2.5c, not +5.0c")
+    expect(_stated_net_edge(
+        "net edge >= 2c (taker fee = 2c)") is None,
+        "'net edge >= 2c (taker fee = 2c)' states no edge")
+    expect(_stated_net_edge("net edge = 19.9 - 3 - 1 = 15.9c") == 15.9,
+           "arithmetic net-edge form should return the stated result")
+
+    # --- Round-5 (Carbon r4) regressions: sign handling, journal
+    # bullets, PMUS legs, probationary negations, date determinism,
+    # planned legs, timeline ordering, fee direction/venue, red-team
+    # weekly skip, catalyst ISO dates.
+    expect(_stated_net_edge("net edge = 5.0c - 3.0c - 4.0c") == -2.0,
+           "'net edge = 5.0c - 3.0c - 4.0c' is -2.0c, not +2.0c")
+    expect(_stated_net_edge("net edge = 10 - 1 - 2 - 3 = 4c") == 4.0,
+           "4-term net-edge chain should compute")
+    expect(_stated_net_edge("net edge = 5.0c \u2212 7.5c") == -2.5,
+           "unicode-minus net edge must parse negative")
+    gross_first = good.replace("net paper P&L: +$4.92 after fees",
+                               "Paper P&L: gross +$5.00, net -$2.00")
+    expect(parse_arming_bars(gross_first)["paper_pnl"] == -2.00,
+           "'gross +$5.00, net -$2.00' must parse the net -2.00")
+    spaced_range = good.replace("net paper P&L: +$4.92 after fees",
+                                "Paper P&L: $2 \u2013 $4 net")
+    expect(parse_arming_bars(spaced_range)["paper_pnl"] is None,
+           "'$2 \u2013 $4' is a range, not a stated P&L")
+    uni_minus = good.replace("net paper P&L: +$4.92 after fees",
+                             "Paper P&L: \u2212$2.00 net")
+    expect(parse_arming_bars(uni_minus)["paper_pnl"] == -2.00,
+           "unicode-minus P&L must parse -2.00")
+    expect(parse_arming_bars(
+        "- **Concentration** (<40%): 55%")["concentration"] == 55.0,
+        "'- **Concentration** (<40%): 55%' must parse 55")
+    expect(parse_arming_bars(
+        "- **Paper P&L** (>$1): -$2.00")["paper_pnl"] == -2.00,
+        "'- **Paper P&L** (>$1): -$2.00' must parse -2.00")
+    expect(_is_journal_bullet("- **Note:** 2026-11-21 foo"),
+           "'- **Note:** 2026-..' is a journal bullet")
+    expect(not _is_journal_bullet("- Note: 2026-2027 cycle"),
+           "'- Note: 2026-2027 cycle' is not a journal bullet")
+    expect(has_pmus_legs("Buy Kalshi YES at 45c and sell PMUS YES at 52c"),
+           "'sell PMUS YES' after a Kalshi leg is a PMUS leg")
+    expect(not has_pmus_legs(
+        "When PMUS BBO reads > 55c, buy Kalshi YES @ 50c"),
+        "'buy Kalshi YES when PMUS BBO reads' is a Kalshi cross-check")
+    expect(not has_pmus_legs("BUY YES KXFOO @ 40c; PMUS screen says sell"),
+           "'PMUS screen says sell' is not a PMUS leg")
+    expect(_first_date("Dec 10 FOMC") is None,
+           "a yearless date with no year context is not a date")
+    expect(_first_date("Dec 10 FOMC (2026-11-20 note)")
+           == date(2026, 12, 10),
+           "a yearless date takes its year from the text, not the clock")
+    expect(_first_date("Dec 4.5% FOMC") is None,
+           "'Dec 4.5%' is a rate, not a date")
+    expect(_first_date("Dec 25\u00a2 FOMC") is None,
+           "'Dec 25\u00a2' is a price, not a date")
+    # Probationary negations with a leftover plan file (T-018's plan
+    # exists): a graduated status takes the full path.
+    grad = ("## T-018\n- **Status:** Graduated from probationary "
+            "(armed 2026-11-25)\n")
+    expect(not is_probationary(grad, "T-018"),
+           "'Graduated from probationary' is not probationary")
+    expect(not is_probationary(
+        "## T-018\n- **Status:** PAPER (not probationary)\n", "T-018"),
+        "'PAPER (not probationary)' is not probationary")
+    # S-069 window mention is not the trade date.
+    s069 = ("## T-XXX\n- **Status:** DRAFT\n"
+            "- **Note:** 2026-11-20 fee regime note.\n"
+            "- **Entry trigger:** S-069 window Nov 21\u2013Dec 31, 2026; "
+            "buy on Dec 10 CPI print.\n")
+    expect(_thesis_trade_date(s069, None) == date(2026, 12, 10),
+           f"S-069 window must not be the trade date: "
+           f"{_thesis_trade_date(s069, None)}")
+    # Planned legs: greedy tickers, no clause bridging, Nx honoured,
+    # unnamed restatement deduped.
+    legs_head = ("## T-XXX\n- **Status:** DRAFT\n"
+                 "- **Size:** \u226410 contracts per leg, \u22642 legs\n"
+                 "- **Entry trigger:** BUY YES KXBTC-26APR17-T85000 @ 40c; "
+                 "BUY YES KXETH-26APR17-T3000 @ 40c\n")
+    legs, _ml = _parse_planned_positions(legs_head)
+    expect(legs is not None and len(legs) == 2
+           and {l["name"] for l in legs}
+           == {"KXBTC-26APR17-T85000", "KXETH-26APR17-T3000"},
+           f"two same-price legs on different tickers: {legs}")
+    stop_head = ("## T-XXX\n- **Status:** DRAFT\n"
+                 "- **Size:** \u226410 contracts per leg\n"
+                 "- **Entry trigger:** SELL YES KXFOO (resting near 40c); "
+                 "stop-loss @ 85c\n")
+    legs, _ml = _parse_planned_positions(stop_head)
+    expect(not legs, f"stop-loss @ 85c must not be a leg: {legs}")
+    restate_head = ("## T-XXX\n- **Status:** DRAFT\n"
+                    "- **Size:** \u226410 contracts per leg\n"
+                    "- **Entry trigger:** BUY YES KXFOO @ 40c "
+                    "(BUY YES at the 40c ask)\n")
+    legs, _ml = _parse_planned_positions(restate_head)
+    expect(legs is not None and len(legs) == 1,
+           f"named + unnamed restatement is one leg: {legs}")
+    qty_head = ("## T-XXX\n- **Status:** DRAFT\n"
+                "- **Size:** \u226410 contracts per leg\n"
+                "- **Entry trigger:** BUY 20x YES KXFOO @ 40c\n")
+    legs, _ml = _parse_planned_positions(qty_head)
+    expect(legs is not None and legs[0]["contracts"] == 20,
+           f"explicit 20x must measure 20, not max_contracts: {legs}")
+    # Timeline ordering: date-only close sorts after same-day orders;
+    # same-instant order before close.
+    expect(_ts_key("2026-04-10", "close_pnl")
+           > _ts_key("2026-04-10T14:30:00Z", "order"),
+           "date-only close must sort after same-day timed orders")
+    expect(_ts_key("2026-04-10T14:30:00Z", "order")
+           < _ts_key("2026-04-10T14:30:00Z", "close_pnl"),
+           "same-instant order must sort before close")
+    # Fee direction: 'BUY NO (short YES)' is a BUY — a 1c stated fee
+    # at a 50c entry understates the true 2c fee and must FAIL.
+    buy_short = ("## T-XXX\n- **Status:** DRAFT\n"
+                 "- **Economics:** BUY NO (short YES) at 50c, "
+                 "net edge = 5.0c - 50.0c - 1.0c = -46.0c\n")
+    c = check_fee_math("T-XXX", buy_short)
+    expect(c.status == "FAIL" and "understates" in c.expected,
+           f"'BUY NO (short YES)' fee must be judged at the 50c entry: "
+           f"{c.line()}")
+    # PMUS coefficient: (S-069) form collected, typo caught,
+    # correlation ignored.
+    pmus_ok = ("## T-XXX\n- **Status:** DRAFT\n"
+               "- **Entry trigger:** buy YES on PMUS @ 45c\n"
+               "- **Note:** PMUS fee coefficient (S-069): 0.02085\n")
+    c = check_fee_math("T-XXX", pmus_ok)
+    expect(c.status == "FAIL"
+           and "coefficient verified but no fee" in c.found,
+           f"PMUS (S-069) coefficient must be collected: {c.line()}")
+    pmus_typo = pmus_ok.replace("0.02085", "2.085")
+    c = check_fee_math("T-XXX", pmus_typo)
+    expect(c.status == "FAIL" and "2.085" in c.found,
+           f"'coefficient 2.085' typo must fail: {c.line()}")
+    pmus_corr = ("## T-XXX\n- **Status:** DRAFT\n"
+                 "- **Entry trigger:** buy YES on PMUS @ 45c\n"
+                 "- **Note:** correlation coefficient 0.85\n")
+    c = check_fee_math("T-XXX", pmus_corr)
+    expect(c.status == "FAIL" and "no coefficient claimed" in c.found,
+           f"'correlation coefficient' is not a fee coefficient: {c.line()}")
+    # Per-claim venue: cross-venue bullet prices each row at its own
+    # venue; a (PMUS)-labelled sizing bullet resolves PMUS.
+    xv = ("Buy PMUS YES (ask 50c -> 5 contracts); "
+          "buy Kalshi NO (ask 50c -> 5 contracts)")
+    expect(_claim_venue(xv, xv.index("ask 50c"), xv) == "pmus",
+           "first row of a cross-venue table is PMUS")
+    expect(_claim_venue(xv, xv.rindex("ask 50c"), xv) == "kalshi",
+           "second row of a cross-venue table is Kalshi")
+    pmus_size = "- **Sizing (PMUS):** ask 50c -> 5 contracts"
+    expect(_claim_venue(pmus_size, pmus_size.index("ask 50c"),
+                        pmus_size) == "pmus",
+           "'- **Sizing (PMUS):**' row is PMUS")
+    # Red-team weekly skip: weekly SERIES are real verdicts; weekly
+    # REVIEWS are skipped.
+    expect(_recorded_redteam_verdicts(
+        "- **2026-11-19:** Weekly jobless claims red-team -> "
+        "VERDICT: KILL") == [("KILL", None)],
+        "weekly jobless claims KILL must be recorded")
+    expect(_recorded_redteam_verdicts(
+        "- **Red-team (weekly EIA):** VERDICT: PASS") == [("PASS", None)],
+        "weekly EIA PASS must be recorded")
+    expect(_recorded_redteam_verdicts(
+        "- **2026-11-19:** weekly red-team -> VERDICT: KILL") == [],
+        "a genuine weekly red-team review is skipped")
+    # Catalyst: ISO dates count; times/rates do not.
+    iso_sec = ("## T-XXX\n- **Status:** DRAFT\n"
+               "- **Entry trigger:** CPI print 2026-11-25\n")
+    c = check_catalyst("T-XXX", iso_sec)
+    expect(c.status == "FAIL" and "not found in catalysts.md" in c.found,
+           f"ISO catalyst date must be extracted: {c.line()}")
+    time_sec = ("## T-XXX\n- **Status:** DRAFT\n"
+                "- **Entry trigger:** CPI Dec 08:30 ET\n")
+    c = check_catalyst("T-XXX", time_sec)
+    expect(c.status == "FAIL" and "no dated catalyst" in c.found,
+           f"'Dec 08:30' is a time, not a catalyst date: {c.line()}")
+    rate_sec = ("## T-XXX\n- **Status:** DRAFT\n"
+                "- **Entry trigger:** FOMC Dec 4.25%\n")
+    c = check_catalyst("T-XXX", rate_sec)
+    expect(c.status == "FAIL" and "no dated catalyst" in c.found,
+           f"'Dec 4.25%' is a rate, not a catalyst date: {c.line()}")
+
+    # --- P&L / concentration are read from the bullet that labels
+    # them, not from prose elsewhere in the header.
+    paren_gross = good.replace(
+        "net paper P&L: +$4.92 after fees",
+        "Paper P&L: $1.00 (gross), -$2.00 (net)")
+    bars = parse_arming_bars(paren_gross)
+    expect(bars["paper_pnl"] == -2.00,
+           f"'(gross), (net)' P&L must parse -2.00, got {bars['paper_pnl']}")
+    inv_only = """
+- **Status:** PAPER
+- **Mechanism:** M-06 anchoring.
+- **Invalidation:** halt if largest trade loss > cap: 5%
+"""
+    bars = parse_arming_bars(inv_only)
+    expect(bars["concentration"] is None,
+           f"Invalidation prose must not supply concentration, got "
+           f"{bars['concentration']}")
+    range_pnl = good.replace("net paper P&L: +$4.92 after fees",
+                             "Paper P&L: $2–$4 net")
+    bars = parse_arming_bars(range_pnl)
+    expect(bars["paper_pnl"] is None,
+           f"a '$2–$4' range is not a stated P&L, got {bars['paper_pnl']}")
+
+    # --- Cited transcript must be the latest journal run's transcript.
+    expect(_transcript_matches_journal(
+        "gemini_logs/2026-11-18_195508_redteam-T-018.md",
+        {"ts": "2026-11-18T19:55:08Z"}),
+        "same-second transcript/journal timestamps must match")
+    expect(not _transcript_matches_journal(
+        "gemini_logs/2026-11-18_195508_redteam-T-018.md",
+        {"ts": "2026-11-19T02:35:44Z"}),
+        "an older transcript must not stand in for a later journal run")
+    expect(not _transcript_matches_journal(
+        "gemini_logs/redteam-T-018.md", {"ts": "2026-11-18T19:55:08Z"}),
+        "a transcript without a timestamp cannot be tied to a run")
+
+    # --- Frozen legacy set: pre-revamp armed/closed theses report N/A
+    # (retrospective only) on checks 1/3/5; T-012's timeline risk still
+    # verifies (bucket + max per-position PASS), and T-010/T-011 stay
+    # overall FAIL (no factors.json entry, no dated catalyst).
+    for tid in ("T-001", "T-002", "T-005", "T-007", "T-008", "T-009",
+                "T-010", "T-011", "T-012", "T-016"):
+        expect(tid in LEGACY_THESIS_IDS,
+               f"{tid} should be in the frozen legacy set")
+    expect("T-014" not in LEGACY_THESIS_IDS,
+           "T-014 (DRAFT, no fills) must not be legacy")
+    expect("T-018" not in LEGACY_THESIS_IDS,
+           "T-018 (KILLED, never armed) must not be legacy")
+    r012 = {c.name.split(".")[0]: c for c in run_gate("T-012")}
+    expect(r012["1"].status == "N/A", f"T-012 check 1: {r012['1'].line()}")
+    expect(r012["3"].status == "PASS", f"T-012 check 3: {r012['3'].line()}")
+    expect(r012["4"].status == "PASS", f"T-012 check 4: {r012['4'].line()}")
+    expect(r012["5"].status == "FAIL", f"T-012 check 5: {r012['5'].line()}")
+    r010 = {c.name.split(".")[0]: c for c in run_gate("T-010")}
+    expect(r010["1"].status == "N/A", f"T-010 check 1: {r010['1'].line()}")
+    expect(r010["4"].status == "FAIL", f"T-010 check 4: {r010['4'].line()}")
+
+    if failures:
+        print("SELFTEST FAILED:")
+        for f in failures:
+            print(f"  - {f}")
+        return 1
+    print("SELFTEST OK: T-009 PASS (1/2/5 N/A legacy, 3/4/6 PASS), "
+          "T-018 FAIL (4 factors.json, 5 red-team EXIT); exact-integer "
+          "fees, PMUS S-069 boundaries, sign handling + strict bars "
+          "parser verified")
+    return 0
+
+
+def main():
+    ap = argparse.ArgumentParser(
+        description=(__doc__ or "gate_check.py").partition("\n")[0])
+    ap.add_argument("--thesis", help="thesis id, e.g. T-019")
+    ap.add_argument("--selftest", action="store_true",
+                    help="run the T-009/T-018 selftest")
+    ap.add_argument("--pre-redteam", action="store_true",
+                    help="mechanical math only; check 5 reports N/A "
+                         "(no red-team verdict exists yet)")
+    args = ap.parse_args()
+    if args.selftest:
+        return selftest()
+    if not args.thesis:
+        ap.error("--thesis or --selftest is required")
+    try:
+        results = run_gate(args.thesis, pre_redteam=args.pre_redteam)
+    except SystemExit as e:
+        print(f"ERROR: {e}")
+        return 2
+    except Exception as e:  # noqa: BLE001 - never traceback on the CLI
+        print(f"ERROR: {type(e).__name__}: {e}")
+        return 2
+    for c in results:
+        print(c.line())
+    failed = [c for c in results if c.status not in ("PASS", "N/A")]
+    ok = bool(results) and not failed
+    # A PASS built only on N/A checks is retrospective (a legacy
+    # thesis's evidence predates the bars-as-numbers discipline), not
+    # a live arming pass — say so. And an empty result list is an
+    # error, not a 'FAIL (0 check(s) failed)'.
+    if not results:
+        print("OVERALL: FAIL (no checks ran)")
+        return 1
+    qualifier = ""
+    if ok and all(c.status == "N/A" for c in results):
+        qualifier = " (RETROSPECTIVE: all checks N/A, legacy record)"
+    elif ok and not any(c.status == "PASS" for c in results):
+        qualifier = " (no check passed)"
+    print(f"OVERALL: {'PASS' if ok else 'FAIL'}"
+          f"{' (PRE-REDTEAM)' if args.pre_redteam else ''}{qualifier} "
+          f"({len(failed)} check(s) failed)")
+    return 0 if ok else 1
+
+
+if __name__ == "__main__":
+    sys.exit(main())

```


## Review

### 1. BLOCKERs

* **Case/direction mismatch double-counts open lots against planned positions in factor bucket (sizing / risk cap math):**
  ```python
  if p.get("name"):
      key = (str(p["name"]), str(p.get("side", "yes")).lower())
      planned_by_key[key] = planned_by_key.get(key, 0.0) + ml_c
  ...
  if th == thesis_id and (tk, s) in planned_by_key:
      bucket_c += max(0.0, lot_ml - planned_by_key[(tk, s)])
  else:
      bucket_c += lot_ml
  ```
  1. `planned_by_key` lowercases `side` (`"yes"` / `"no"`), and keeps `p["name"]` verbatim. If `open_lots` keys `(th, tk, s)` use uppercase side (`"YES"` / `"NO"`) or normalized ticker casing, `(tk, s) in planned_by_key` is `False` and the live lot is summed *on top of* the planned position instead of deduplicated. Normalize `(tk.upper(), s.lower())` on both sides.
  2. `_position_max_loss_cents` (not shown, but evidenced by the `SELL YES KXFOO` test) supports short/sell legs, whereas `sz.lot_max_loss_c(lot["qty"], lot["avg_c"])` only takes `qty` and `avg_c` (not `side` or short vs. long). Verify that short YES / long NO equivalence in `open_lots` matches how `planned_by_key` keys `(ticker, side)` and computes `lot_ml` (e.g., selling YES at 40c has 60c max loss, not 40c; if `open_lots` represents short YES as negative `qty` or as `no` at 60c, either `lot_max_loss_c` or the `(tk, s)` lookup will mismatch).

* **Size-table check assumes BUY YES / BUY NO and ignores SELL legs and tranches (sizing / risk cap math):**
  ```python
  for m in re.finditer(r"ask (\d+)c (?:→|->) (\d+) contracts?\b",
                       bullet):
      ...
      if n * ask + true_fee > pos_cap_c + 1e-9:
  ```
  If a thesis specifies a size table for selling (`bid 40c -> 5 contracts`) it isn't checked at all; if it says `ask 40c -> 5 contracts` on a `SELL` leg, max loss is `n * (100 - price) + true_fee`, not `n * ask + true_fee`.

* **Cross-month 2-day catalysts fail `_cat_match`:**
  ```python
  if day >= 2:
      parts.append(rf"0?{day - 1}\s*-\s*0?{day}\b(?!:\d)")
  ```
  A 2-day FOMC meeting spanning a month boundary (e.g., `Jan 31 - Feb 1` or `Apr 30 - May 1` in `catalysts.md`) has `day == 1` on the second day (print/decision day). A thesis citing `Feb 1 FOMC` or `May 1 FOMC` will not match `Jan 31-Feb 1` in `catalysts.md`.

* **Naive `j_ts` silently assumed UTC while `pmus_fee_coefficient` raises on naive datetimes:**
  ```python
  if j_ts.tzinfo is None:
      j_ts = j_ts.replace(tzinfo=timezone.utc)
  ```
  If a writer logs local time without `Z` / offset into `second_opinion.jsonl`, assuming UTC shifts `j_ts` by 4–5 hours and fails (or worse, falsely matches on DST/clock-skew edge) `_transcript_matches_journal`. Fail closed (`return False`) on naive `j_ts` just like `pmus_fee_coefficient` does.

---

### 2. MINORs

* **`_transcript_matches_journal` validates invalid calendar dates via manual slicing + `ValueError` catch, but regex can be tighter and `strptime` cleaner:**
  ```python
  m = re.search(r"(\d{4}-\d{2}-\d{2})_(\d{2})(\d{2})(\d{2})", transcript)
  ```
  Searches anywhere in `transcript` (including parent directory names if `GEMINI_LOGS` ever sits under a timestamped path) rather than `Path(transcript).name`.

* **Redundant double read/parse of `JOURNAL` on failure:**
  ```python
  if _jsonl_problem(JOURNAL):
      return Check("5. redteam",
                   "second_opinion.jsonl readable without corrupt lines",
                   _jsonl_problem(JOURNAL), "FAIL")
  ```
  Calls `_jsonl_problem(JOURNAL)` twice when corrupt. Bind `prob = _jsonl_problem(JOURNAL)`.

* **Unreachable `elif` branch in `main()`:**
  ```python
  failed = [c for c in results if c.status not in ("PASS", "N/A")]
  ok = bool(results) and not failed
  ...
  if ok and all(c.status == "N/A" for c in results):
      qualifier = " (RETROSPECTIVE: all checks N/A, legacy record)"
  elif ok and not any(c.status == "PASS" for c in results):
      qualifier = " (no check passed)"
  ```
  If `ok` is `True`, every `c.status` is either `"PASS"` or `"N/A"` (and `results` is non-empty). If `not any(c.status == "PASS")`, then *all* statuses are `"N/A"`, which was already caught by the `if` branch. The `elif` branch is dead code.

* **`main()` catches `SystemExit` from `run_gate`, which only re-raised `SystemExit`:**
  In `run_gate`: `except SystemExit: raise`, and in `main()`: `except SystemExit as e: print(f"ERROR: {e}"); return 2`. Using `SystemExit` as an internal error-signaling mechanism from `thesis_section()` (presumably) is brittle (`sys.exit(0)` prints `ERROR: 0` and returns exit code `2`). Raise a `ValueError` or custom exception instead.

---

### 2b. PONYTAIL pass

* **3,266-line regex markdown parser (`gate_check.py` is 3,266 lines total!) doing structured validation over free-form English prose:**
  Look at the selftest comments (`Round-3 fixes`, `Round-5 (Carbon r4) regressions`): dozens of brittle regex heuristics (`may 5c` modal verb vs May 5, `Dec 25c` strike vs Dec 25, `Dec 4.25%` rate vs date, `BUY NO (short YES)`, unicode minus vs en-dash ranges, `weekly EIA` vs `weekly red-team`, 60-char proximity windows). **This sits directly on the live-arming gate (money path / risk gate) and hides correctness risks** — every new phrasing in a markdown thesis requires another regex patch.
  *Simpler alternative:* Require theses (or at least all non-legacy theses) to put machine-checked fields (`status`, `probationary`, `venue`, `planned_legs`, `fee_cents`, `net_edge_c`, `catalyst_date`, `catalyst_keyword`, `redteam_transcript`, `arming_bars`) in the structured JSON/YAML frontmatter or the already-existing `bayes_plan` JSON file, instead of scraping English bullets with 50+ regexes. Legacy theses are *already* frozen in `LEGACY_THESIS_IDS`! That collapses ~2,000+ lines of prose-scraping regexes and edge-case tests into ~150 lines of `json.load` + schema/math checks. **(BLOCKER-class PONYTAIL: excess complexity on the arming gate hiding ongoing parser edge-case risk.)**

* **Manual timestamp parsing in `_transcript_matches_journal`:**
  ```python
  t_ts = datetime(int(m.group(1)[:4]), int(m.group(1)[5:7]),
                  int(m.group(1)[8:10]), int(m.group(2)),
                  int(m.group(3)), int(m.group(4)),
                  tzinfo=timezone.utc)
  ```
  Collapse with stdlib: `datetime.strptime(m.group(0), "%Y-%m-%d_%H%M%S").replace(tzinfo=timezone.utc)`.

* **Dead `elif` in `main()` (lines 3251–3252):**
  Delete `elif ok and not any(c.status == "PASS" for c in results): qualifier = " (no check passed)"` (unreachable, see MINORs).

* **430-line `selftest()` embedded in production module (`scanner/gate_check.py` lines 2720–3215):**
  Move unit tests into `tests/test_gate_check.py` under `pytest` (or `unittest`) instead of shipping 495 lines of test fixtures and `--selftest` CLI plumbing inside `scanner/gate_check.py`.

---

### 3. Missing context (cannot judge from diff alone)

* **Lines 1–2242 of `scanner/gate_check.py` are omitted from the diff hunk** (`@@ -0,0 +2243,1023 @@` — a truncated diff of a new 3,266-line file). Cannot audit:
  * `kalshi_fee_cents`, `pmus_fee_cents`, `pmus_fee_coefficient`, `fee_cents` (exact rounding/ceiling math, maker vs. taker handling, S-069 timezone conversion).
  * `check_arming_bars`, `check_bayes_math`, `check_fee_math`, and the top half of `check_cap_math` (including how `pos_cap`, `bucket_cap`, `portfolio_c`, `open_lots`, `max_pos`, `max_bucket`, and `_position_max_loss_cents` are computed).
  * `parse_json_verdict` and `journal_arming_rows` (whether `thesis_id` matching in `second_opinion.jsonl` can confuse `T-01` with `T-010`, or how malformed trailing JSON blocks are handled).
  * `sz.lot_max_loss_c` in the imported sizing module (how short lots / `NO` lots / fees are represented in `open_lots`).

VERDICT: BLOCKER

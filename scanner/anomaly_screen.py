#!/usr/bin/env python3
"""anomaly_screen.py — daily anomaly screen for the hypothesis loop.

Consumes EXISTING data only: the latest rows from the panel files in
results/ (h68, h69, h70, h71, h72, h74, h75, h76, h77, h79, h82, h83),
results/pmus_pairs.jsonl, and results/snapshot_latest.json for the
Fed legs. No fit recomputation, no API calls, no orders — read-only.
H-078 is computed from the h72 panel by read date (the h78 file is
the weekday record of the same reads, not a separate input). h82 is
a pre-print baseline only (first scored read after the Nov 13 PPI
print); the screen tracks it as nodata until a ratio lands.

Each check scores its latest SCORED row against the hypothesis bar
(progress-note rows with null values are skipped, not scored) and
emits a candidate with a status tier:
  flag — crossed the confirm bar (draft if the mechanism is
         tradeable; verdict evidence if it is validation-track)
  note — near the bar or trending toward it (watch; draft if it moves)
  info — between the bars, or evidence AGAINST the mechanism (record,
         do not draft)
  nodata — no scored row yet (check the panel, not the market)

Output (rewritten every run — the latest screen, not a history):
  results/anomaly_screen.jsonl — one candidate per line + a summary line
Stdout: the ranked candidate list + a one-line summary of quiet checks.

Bars are the hypotheses' own verdict bars (see scanner/mechanisms.md
for the mechanism each check serves).
"""
import json
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
# results/ lives INSIDE scanner/ — the panel files are written there
# by the daily job (not at the repo root)
RESULTS = BASE / "results"

SNAPSHOT = RESULTS / "snapshot_latest.json"
PMUS_PAIRS = RESULTS / "pmus_pairs.jsonl"

# (path, keys that must be non-null for the row to count as scored)
PANELS = {
    "h68": (RESULTS / "h68_nov_cpi_mu.jsonl", ["dev_pp"]),
    "h69": (RESULTS / "h69_race_seats.jsonl",
            ["dev_ladder_minus_implied"]),
    "h70": (RESULTS / "h70_cpi_fed_baseline.jsonl",
            ["kalshi_over_futures_ratio"]),
    "h71": (RESULTS / "h71_fed_term.jsonl", ["beta_jan_on_dec"]),
    "h72": (RESULTS / "h72_btc_deribit.jsonl", ["sigma_dev_pct"]),
    "h74": (RESULTS / "h74_btc_iv_sensitivity.jsonl",
            ["response_ratio_t_corrected_pct"]),
    "h75": (RESULTS / "h75_pmus_fed.jsonl", ["gap_h25_c", "gap_h0_c"]),
    "h76": (RESULTS / "h76_btc_5day_sigma.jsonl", ["sigma_dev_pct"]),
    "h77": (RESULTS / "h77_nov_cpi_t03.jsonl", ["dev_vs_mid_c", "mid_c"]),
    "h79": (RESULTS / "h79_weather_modelavg.jsonl", ["diff_f"]),
    "h82": (RESULTS / "h82_ppi_fed_response.jsonl",
            ["kalshi_over_futures_ratio"]),
    "h83": (RESULTS / "h83_dec_h26_zq.jsonl", ["gap_c"]),
}

TIER_ORDER = {"flag": 0, "note": 1, "info": 2, "nodata": 3}


def read_jsonl(path):
    """All parseable JSON rows from a .jsonl file (bad lines skipped)."""
    rows = []
    try:
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                # a valid non-dict line (null, [], "x") has no .get —
                # skip it here rather than crashing in a caller
                if isinstance(obj, dict):
                    rows.append(obj)
    except FileNotFoundError:
        return []
    return rows


def _chrono_key(r):
    """Chronological sort key for a panel row: its date, falling back
    to the date prefix of its ts (h69/h70/h71 rows mostly carry no
    date field, only a ts — sorting on date alone would put their
    single dated Nov 5 row last and make it the 'latest' read). Rows
    with neither sort first: they carry no chronology and must never
    pose as the latest read."""
    if r.get("date"):
        return r["date"]
    ts = r.get("ts")
    if isinstance(ts, str):
        return ts[:10]
    return ""


def scored_rows(panel_key, start_date=None):
    """All rows where every required key is present and non-null.

    Panel tallies (streaks, panel means, max-dev-on-record) must be
    computed over these rows, not the raw file: progress-note rows
    with nulls are unscored and must neither count nor break a streak.
    start_date (ISO) restricts to the hypothesis test window — some
    panels carry a pre-window baseline row (h76's Nov 8 proxy-IV row)
    that is not one of the verdict reads.
    """
    path, keys = PANELS[panel_key]
    rows = [r for r in read_jsonl(path)
            if all(r.get(k) is not None for k in keys)]
    if start_date is not None:
        # the chronological key (date, else ts date) — a row with no
        # chronology has key "" and is dropped from a windowed query
        # (fail closed: it cannot be placed in the window)
        rows = [r for r in rows if _chrono_key(r) >= start_date]
    return rows


def _parse_ts(ts_raw):
    """Parse an ISO timestamp to an aware datetime, or None.

    A non-string, missing, or unparseable ts is None (fails closed).
    A naive ISO ts is the writer's UTC by convention — attach UTC
    rather than crashing on naive-minus-aware subtraction. Shared by
    the two 24h freshness checks (pmus_pairs good rows, snapshot)."""
    if not isinstance(ts_raw, str):
        return None
    try:
        ts = datetime.fromisoformat(ts_raw.replace("Z", "+00:00"))
    except ValueError:
        return None
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)
    return ts


def dedupe_by_date(rows, key=None):
    """Last row per key (a later same-date row supersedes an earlier
    one). Panel tallies must not double-count a date the writer
    scored twice. The default key is the chronological key (_chrono_key:
    date, else ts date), so ts-only rows (h69/h70/h71) dedupe by their
    ts date instead of never deduping. Rows without a key are never
    deduped — collapsing them onto a single None key would shrink the
    whole panel to one row."""
    by_key = {}
    for i, r in enumerate(rows):
        k = key(r) if key else _chrono_key(r)
        # a list key is unhashable — normalize it to a tuple so
        # by_key.pop(k, None) below cannot TypeError
        if isinstance(k, list):
            k = tuple(k)
        # a key with no identity (None, "", or a composite key with ANY
        # element None/"" — e.g. h79's (date, city) with one missing)
        # never dedupes: collapsing on it would shrink the panel
        if k is None or k == "" or (isinstance(k, tuple)
                                    and any(v is None or v == ""
                                            for v in k)):
            k = ("__noidx__", i)
        # pop before re-inserting so a later row with a repeated key
        # moves to the end — scored[-1] is then the latest row, not
        # the row that first introduced the key (matters for h79's
        # (date, city) keys: NYC, CHI, then an updated NYC)
        by_key.pop(k, None)
        by_key[k] = r
    # sort by date so an out-of-order backfill (an earlier date
    # re-scored at the end of the file) cannot move an old date to
    # scored[-1] — the sort is stable, so the pop order within a date
    # is preserved. The key falls back to the ts date for rows without
    # a date field (see _chrono_key); sorting on date alone broke h69,
    # whose rows mostly carry only a ts.
    return sorted(by_key.values(), key=_chrono_key)


def nodata(check_id, hypothesis, label, unit, bar, bar_desc, source,
           ts=None, detail="no scored row yet"):
    """A candidate for a check with no scored row yet."""
    return candidate(check_id, hypothesis, label, None, unit, bar,
                     bar_desc, "nodata", 0.0, ts, source, detail)


def candidate(check_id, hypothesis, label, value, unit, bar, bar_desc,
              status, severity, ts, source, detail):
    # severity is a ranking hint within a tier — clamp it at zero so
    # a negative ratio (Kalshi moving opposite to futures/IV) can never
    # invert the sort order
    return {
        "id": check_id,
        "hypothesis": hypothesis,
        "label": label,
        "value": value,
        "unit": unit,
        "bar": bar,
        "bar_desc": bar_desc,
        "status": status,
        "severity": max(0.0, severity),
        "ts": ts,
        "source": source,
        "detail": detail,
    }


def check_cross_venue():
    """(a) Cross-venue level gaps >= 5c from pmus_pairs rows.

    Uses the last FRESH good row per pair (error rows skipped; a good
    row older than 24h is stale — the writer appends a row per pair
    every ~2h, so > 24h means 12+ consecutive runs failed to quote
    the pair, e.g. a book that went one-sided as a market resolved,
    and its gap is not today's). Both directions are net of fees
    (T-003 FLAG >= 5c, NOTE >= 2c).
    """
    out = []
    by_pair = {}
    # error rows after the last good row, per pair: (count, latest
    # error). A flag from a good row is weaker when every run since it
    # failed — the candidate's detail carries that warning. The file
    # is append-only, so rows arrive in run order.
    failed_after = {}
    for row in read_jsonl(PMUS_PAIRS):
        if "pair" not in row:
            continue
        pair = row["pair"]
        # "error": null is not an error — only a truthy error skips the
        # row. And only a row carrying at least one edge is a GOOD row:
        # a progress row with null dir dicts must NOT overwrite the
        # pair's last good row.
        if row.get("error"):
            if pair in by_pair:
                n, _ = failed_after.get(pair, (0, None))
                failed_after[pair] = (n + 1, row["error"])
            continue
        a = (row.get("dir_A_buyK_buyNotP") or {}).get("edge")
        b = (row.get("dir_B_buyP_buyNotK") or {}).get("edge")
        if a is None and b is None:
            continue
        by_pair[pair] = row
        # a fresh good row resets the failed-runs counter for the pair
        failed_after.pop(pair, None)
    # freshness: a good row counts only if its ts parses to within the
    # last 24h; a missing/unparseable ts fails closed (stale)
    now = datetime.now(timezone.utc)
    fresh_pairs = {}
    n_stale = 0
    for pair, row in by_pair.items():
        ts = _parse_ts(row.get("ts"))
        if ts is not None and (now - ts).total_seconds() <= 24 * 3600:
            fresh_pairs[pair] = row
        else:
            n_stale += 1
    by_pair = fresh_pairs
    max_edge = None
    for pair, row in sorted(by_pair.items()):
        a = (row.get("dir_A_buyK_buyNotP") or {}).get("edge")
        b = (row.get("dir_B_buyP_buyNotK") or {}).get("edge")
        # every row in by_pair carries at least one edge (checked in the
        # first loop), so `edges` is non-empty by construction
        edges = [e for e in (a, b) if e is not None]
        edge = max(edges)
        if max_edge is None or edge > max_edge:
            max_edge = edge
        if edge < 2:
            continue
        direction = ("A (buy Kalshi, buy not-PMUS)" if a == edge
                     else "B (buy PMUS, buy not-Kalshi)")
        if edge >= 5:
            status, sev, bar, bar_desc = "flag", edge / 5.0, 5, \
                "FLAG >= 5c net of fees"
            detail = (f"net edge {edge}c in direction {direction}; "
                      f"Kalshi {row.get('kalshi', {})} "
                      f"PMUS {row.get('pmus', {})}")
        else:
            status, sev, bar, bar_desc = "note", edge / 5.0, 2, \
                "NOTE >= 2c net of fees"
            detail = f"net edge {edge}c in direction {direction}"
        # warn when every run since this good row failed — the gap is
        # from an older quote, not the latest attempt
        n_failed, last_err = failed_after.get(pair, (0, None))
        if n_failed:
            detail += (f"; WARNING: {n_failed} run(s) since this quote "
                       f"failed (latest: {last_err}) — the gap may be stale")
        out.append(candidate(
            "a_cross_venue", "T-003", f"cross-venue gap: {pair}",
            edge, "c", bar, bar_desc,
            status, sev, row.get("ts"), "pmus_pairs.jsonl", detail))
    # H-075: Kalshi Dec-H25/H0 vs PMUS Dec decision, same outcome, no
    # ZQ-futures basis objection. Bar: CONFIRM if mean |gap| >= 5c over
    # 5+ reads; REJECT if <= 2c (panel mean, both legs). The pooled
    # mean (sum of |gap| over both legs / 2n reads) is the reading:
    # the Test line says "mean |gap|" over both legs, not
    # max(mean_h25, mean_h0). The confirm is a multi-read bar — a
    # mean >= 5c on fewer than 5 reads is a note, not a flag.
    rows = dedupe_by_date(scored_rows("h75"))
    if rows:
        gaps = [abs(r["gap_h25_c"]) for r in rows] + \
               [abs(r["gap_h0_c"]) for r in rows]
        mean_gap = sum(gaps) / len(gaps)
        mean_h25 = sum(abs(r["gap_h25_c"]) for r in rows) / len(rows)
        mean_h0 = sum(abs(r["gap_h0_c"]) for r in rows) / len(rows)
        last = rows[-1]
        if mean_gap >= 5 and len(rows) >= 5:
            status, sev = "flag", round(mean_gap / 5.0, 2)
            detail = "panel mean |gap| in the confirm band"
        elif mean_gap >= 5:
            status, sev = "note", round(mean_gap / 5.0, 2)
            detail = (f"panel mean |gap| >= 5c but only {len(rows)} of "
                      "5+ reads — confirm needs the full panel")
        elif mean_gap <= 2:
            status, sev = "info", round(mean_gap / 2.0, 2)
            detail = "panel mean |gap| in the reject band (legs linked)"
        else:
            status, sev = "note", round(mean_gap / 5.0, 2)
            detail = "panel mean |gap| between the bars"
        out.append(candidate(
            "a_fed_cross_venue", "H-075", "Kalshi vs PMUS Dec Fed gap",
            round(mean_gap, 2), "c", 5,
            "confirm: mean |gap| >= 5c over 5+ reads; reject <= 2c",
            status, sev, last.get("ts"), "h75_pmus_fed.jsonl",
            f"panel mean |gap| {mean_gap:.2f}c over {len(rows)} reads "
            f"(H25 mean {mean_h25:.2f}c, H0 mean {mean_h0:.2f}c); "
            f"latest gaps H25 {last['gap_h25_c']}c, H0 "
            f"{last['gap_h0_c']}c. {detail}. Settlement gate passed day 1 "
            f"(both legs exactly-25bp)."))
    else:
        out.append(nodata(
            "a_fed_cross_venue", "H-075", "Kalshi vs PMUS Dec Fed gap",
            "c", 5, "confirm: mean |gap| >= 5c over 5+ reads; reject <= 2c",
            "h75_pmus_fed.jsonl"))
    return out, {"pairs_with_good_row": len(by_pair),
                 "pairs_stale": n_stale,
                 "max_net_edge_c": max_edge}


def check_cpi_mu():
    """(b) CPI ladder fitted mu vs nowcast dev (h68 + h77)."""
    out = []
    scored = dedupe_by_date(scored_rows("h68"))
    row = scored[-1] if scored else None
    if row is None:
        out.append(nodata(
            "b_cpi_mu", "H-068", "CPI ladder mu vs nowcast", "pp", 0.10,
            "H-077 reject leg: |dev| >= 0.10pp through Nov 14",
            "h68_nov_cpi_mu.jsonl"))
    else:
        dev = row["dev_pp"]
        # how the dev got here: compare this scored row's mu and nowcast
        # against the previous scored row's (computed, not narrated —
        # the "sticky ladder vs falling nowcast" claim must be re-derived
        # every run as rows append)
        movement = ""
        if len(scored) >= 2:
            prev = scored[-2]
            if prev.get("mu_pct") is not None and row.get("mu_pct") is not None \
                    and prev.get("nowcast_pct") is not None \
                    and row.get("nowcast_pct") is not None:
                d_mu = row["mu_pct"] - prev["mu_pct"]
                d_nc = row["nowcast_pct"] - prev["nowcast_pct"]
                movement = (f" Since the last scored read the ladder mu "
                            f"moved {d_mu:+.4f}pp while the nowcast moved "
                            f"{d_nc:+.4f}pp.")
        if abs(dev) <= 0.05:
            status, sev = "flag", 1.0 - abs(dev) / 0.05
            detail = ("mu converged to within 0.05pp of the nowcast — "
                      "H-068 confirm and H-077's mu leg; the convergence "
                      "the Nov 8 long was betting on has happened, so the "
                      "mispricing is closed for a fresh entry")
        elif abs(dev) < 0.10:
            status, sev = "note", round((0.10 - abs(dev)) / 0.05, 2)
            detail = "dev between the converge (0.05pp) and reject (0.10pp) bars"
        else:
            status, sev = "info", abs(dev) / 0.10
            detail = ("ladder mu stays anchored away from the nowcast "
                      "(H-077 reject direction)." + movement)
        out.append(candidate(
            "b_cpi_mu", "H-068", "CPI ladder mu vs nowcast", dev, "pp",
            0.10, "H-077 reject leg: |dev| >= 0.10pp through Nov 14",
            status, round(sev, 2), row.get("ts"), "h68_nov_cpi_mu.jsonl",
            f"mu {row.get('mu_pct')}% vs nowcast {row.get('nowcast_pct')}%; "
            f"{detail}"))
    scored77 = dedupe_by_date(scored_rows("h77"))
    row = scored77[-1] if scored77 else None
    if row is None:
        out.append(nodata(
            "b_cpi_t03", "H-077", "Nov CPI T0.3 mid rise", "c", 5,
            "confirm leg: T0.3 mid rises >= 5c from the opening read",
            "h77_nov_cpi_t03.jsonl"))
    else:
        # dev_vs_mid_c = nowcast-implied P - market mid (panel notes:
        # the leg is "underpriced by +6.6c" at dev +6.6c) — positive =
        # underpriced, negative = overpriced; both signs are handled
        devs = row["dev_vs_mid_c"] or {}
        dev10 = devs.get("sigma_0.10")
        dev18 = devs.get("sigma_0.18")
        # "mid rises >= 5c" is a CHANGE from the opening read (Nov 8,
        # mid 6.5c) — NOT the level mid >= 5c. Three reasons, all from
        # the hypothesis entry itself: (1) "rises" is a change verb
        # while the reject leg "mid stays <= 8c" is a level; (2) the
        # level reading would have been met at inception (mid was
        # already 6.5c on Nov 8, while the leg was 6.6c underpriced);
        # (3) the change reading makes confirm (mid >= 11.5c) disjoint
        # from the reject level (<= 8c), while the level reading
        # overlaps it on [5, 8].
        # PANELS["h77"] guarantees mid_c non-None for every scored row,
        # so both mids are real numbers — no None-guards here
        mid = row["mid_c"]
        first_mid = scored77[0]["mid_c"]
        # round the float subtraction: a raw mid - first_mid prints
        # IEEE-754 artifacts (e.g. 4.900000000000001c) in stdout/JSONL
        d_mid = round(mid - first_mid, 2)
        # the confirm leg is the mid's RISE (d_mid >= 5) — it is met
        # whether the rise stops short of the nowcast-implied price
        # (dev10 > 0, still underpriced), lands on it (dev10 == 0: full
        # convergence), or overshoots it (dev10 < 0). So the rise is
        # tested FIRST: gating the flag on dev10 > 0 would suppress
        # exactly the full-convergence case the bar is about. The dev
        # only changes the DETAIL (and the no-rise overpriced note).
        if d_mid >= 5:
            status, sev = "flag", 1.0
            if dev10 is None:
                detail = ("T0.3 mid rose >= 5c from the opening read — "
                          "the confirm leg (dev vs nowcast-implied "
                          "unrecorded on this row, so no edge claim)")
            elif dev10 > 0:
                detail = ("T0.3 mid rose >= 5c from the opening read AND "
                          "the leg is still underpriced — the confirm leg")
            elif dev10 <= -5:
                detail = ("T0.3 mid rose >= 5c from the opening read — "
                          "the confirm leg — but the rise OVERSHOT the "
                          "nowcast-implied price by "
                          f"{abs(dev10):.1f}c: no long edge at this mid")
            else:
                detail = ("T0.3 mid rose >= 5c from the opening read and "
                          "converged to the nowcast-implied price — "
                          "the confirm leg")
        elif dev10 is not None and dev10 <= -5:
            status, sev = "note", round(abs(dev10) / 5.0, 2)
            detail = ("tail OVERpriced vs the nowcast-implied distribution "
                      "(the ladder sits above the nowcast-implied leg — "
                      "reject direction, NOT a confirm)")
        elif dev10 is not None and dev10 <= 0:
            # no rise and no edge: the leg is at/above the
            # nowcast-implied price without repricing up
            status, sev = "info", 0.0
            detail = ("tail at/above the nowcast-implied price and the mid "
                      "has not risen >= 5c — no edge, no convergence")
        elif dev10 is not None and dev10 > 0:
            # underpriced with no rise yet (d_mid < 5 here). The tier
            # is note when the leg is near EITHER bar — a >= 5c edge,
            # or a rise within 1c of the 5c bar — because a rising mid
            # shrinks dev10, so gating the note on the edge alone would
            # demote the candidate to info right as it approaches
            # confirmation.
            near = dev10 >= 5 or d_mid >= 4
            status = "note" if near else "info"
            sev = round(max(dev10, d_mid) / 5.0, 2)
            if d_mid >= 4:
                detail = ("mid within 1c of the >= 5c rise bar — trending "
                          "toward the confirm (the remaining edge is < 5c "
                          "because the rise has nearly closed it)")
            else:
                detail = ("tail underpriced vs the nowcast-implied "
                          "distribution, but the mid has not risen >= 5c "
                          "from the opening read")
        else:
            # dev10 is None: the dev is genuinely unrecorded on this row
            status, sev = "info", round(max(0.0, d_mid) / 5.0, 2)
            detail = ("mid has not risen >= 5c from the opening read "
                      "(dev vs nowcast-implied unrecorded)")
        dev_str = (f"{dev10}c (sigma 0.10) / {dev18}c (sigma 0.18)"
                   if dev10 is not None else "unrecorded")
        out.append(candidate(
            "b_cpi_t03", "H-077", "Nov CPI T0.3 mid rise",
            d_mid, "c", 5,
            "confirm leg: T0.3 mid rises >= 5c from the opening read",
            status, sev, row.get("ts"), "h77_nov_cpi_t03.jsonl",
            f"mid {mid}c (opening {first_mid}c, rise "
            f"{d_mid:+.1f}c); dev vs nowcast-implied {dev_str}; "
            f"reject level is mid <= 8c. {detail}"))
    return out


def check_btc_sigma():
    """(c) BTC fitted sigma vs Deribit IV dev (h72 daily + h76 5-day)."""
    out = []
    # one read of the h72 file serves both this candidate and the H-078
    # split below
    h72_rows = dedupe_by_date(scored_rows("h72"))
    row = h72_rows[-1] if h72_rows else None
    if row is None:
        out.append(nodata(
            "c_btc_daily", "H-072", "BTC daily sigma vs Deribit IV", "%", -20,
            "confirm band: sigma dev <= -20%",
            "h72_btc_deribit.jsonl"))
    else:
        dev = row["sigma_dev_pct"]
        # H-072's confirm is multi-read: >= 3 of 7 days at or below -20%
        # (panel note). The bar is a PANEL fact: once >= 3 days are in
        # the band the panel has confirmed, and a later tracking read
        # does not un-confirm it — the candidate reports the panel
        # state and the latest read separately.
        n_above = sum(1 for r in h72_rows if r["sigma_dev_pct"] <= -20)
        tally = (f"panel: {n_above} of {len(h72_rows)} scored reads at "
                 "or below -20% (confirm needs >= 3 of 7)")
        if n_above >= 3:
            # panel confirmed: severity is maximal (the latest single
            # read's dev must not zero out a panel-confirmed flag)
            status, sev = "flag", 1.0
            detail = f"panel confirmed (compression). {tally}"
        elif dev <= -20:
            status, sev = "note", round(abs(dev) / 20.0, 2)
            detail = f"sigma in the confirm band. {tally}"
        elif dev <= -10:
            status, sev = "note", round(abs(dev) / 20.0, 2)
            detail = ("sigma between the reject (10%) and confirm (20%) "
                      f"bands. {tally}")
        elif dev >= 10:
            status, sev = "info", round(dev / 20.0, 2)
            detail = ("sigma runs WIDER than Deribit (opposite direction "
                      "from the compression hypothesis; weekday/weekend "
                      "split tracked by H-078)")
        else:
            status, sev = "info", round(abs(dev) / 20.0, 2)
            detail = ("sigma tracks Deribit on this read "
                      "(weekday/weekend split tracked by H-078)")
        out.append(candidate(
            "c_btc_daily", "H-072", "BTC daily sigma vs Deribit IV",
            dev, "%", -20, "confirm band: sigma dev <= -20%",
            status, sev, row.get("ts"), "h72_btc_deribit.jsonl",
            f"Deribit IV {row.get('deribit_iv_pct')}%; "
            f"Kalshi sigma ${row.get('kalshi_sigma_usd')} vs Deribit "
            f"daily move ${row.get('deribit_daily_move_scaled_usd')}. "
            f"{detail}"))
    # start_date keeps the Nov 8 pre-window baseline out of BOTH the
    # latest row and the tally — it is not one of the 5 verdict reads
    scored = dedupe_by_date(scored_rows("h76", start_date="2026-11-09"))
    row = scored[-1] if scored else None
    if row is None:
        out.append(nodata(
            "c_btc_5day", "H-076", "BTC 5-day sigma vs Deribit IV", "%", -20,
            "confirm band: |sigma dev| >= 20% on >= 3 of 5 reads",
            "h76_btc_5day_sigma.jsonl"))
    else:
        dev = row["sigma_dev_pct"]
        # panel tally, computed from the scored rows IN THE TEST WINDOW
        # (Nov 9-13; the Nov 8 row is a pre-window baseline on a proxy
        # IV and is not one of the 5 verdict reads)
        n_confirm = sum(1 for r in scored if abs(r["sigma_dev_pct"]) >= 20)
        n_reject = sum(1 for r in scored if abs(r["sigma_dev_pct"]) <= 10)
        tally = (f"panel: {n_confirm} of {len(scored)} scored reads in "
                 f"the confirm band, {n_reject} in the reject band "
                 f"(needs >= 3 of 5 to confirm)")
        # the confirm/reject bars are PANEL facts: once >= 3 reads are
        # in a band the panel has met that bar, and a later read in the
        # other band does not un-meet it
        if n_confirm >= 3:
            # panel confirmed: severity is maximal (the latest single
            # read's dev must not zero out a panel-confirmed flag)
            status, sev = "flag", 1.0
            detail = f"panel confirmed. {tally}"
        elif n_reject >= 3:
            status, sev = "info", round(abs(dev) / 20.0, 2)
            detail = f"panel rejected (tracks Deribit). {tally}"
        elif abs(dev) >= 20:
            status, sev = "note", round(abs(dev) / 20.0, 2)
            detail = f"sigma in the confirm band. {tally}"
        elif abs(dev) <= 10:
            status, sev = "info", round(abs(dev) / 20.0, 2)
            detail = f"sigma in the reject band (tracks Deribit). {tally}"
        else:
            status, sev = "note", round(abs(dev) / 20.0, 2)
            detail = f"sigma between the bands. {tally}"
        out.append(candidate(
            "c_btc_5day", "H-076", "BTC 5-day sigma vs Deribit IV",
            dev, "%", -20,
            "confirm band: |sigma dev| >= 20% on >= 3 of 5 reads",
            status, sev, row.get("ts"), "h76_btc_5day_sigma.jsonl",
            f"Deribit 5-day move ${row.get('deribit_5day_move_usd')}; "
            f"Kalshi sigma ${row.get('sigma_usd')}. {detail}"))
    # H-078: the daily compression is a weekend-close artifact if weekday
    # closes' mean |dev| <= 10% AND weekend closes' mean |dev| >= 20%;
    # REJECT (compression is general) if weekday closes also compress
    # >= 20% on >= 2 of 4 days. Weekday/weekend comes from the read date
    # (Sat/Sun = weekend), computed over the h72 scored rows — no
    # string parsing of panel notes. Panel window is Nov 7 onward: the
    # 2 weekend reads on file + the weekday closes; the Nov 6 H-072
    # baseline read is pre-window and excluded.
    weekday_devs = []
    weekend_devs = []
    # slice the already-loaded h72 rows (read once at the top of this
    # function) instead of re-reading the file — it is already deduped,
    # and the chronological key (date, else ts date) is what places a
    # row in the window
    for r in h72_rows:
        if _chrono_key(r) < "2026-11-07":
            continue
        try:
            # parse the chronological key, not r["date"]: a ts-only row
            # has no "date" field and r["date"] would KeyError (the
            # _chrono_key guard above lets a ts-only row through)
            d = datetime.strptime(_chrono_key(r), "%Y-%m-%d").date()
        except (TypeError, ValueError):
            continue
        if d.weekday() < 5:
            weekday_devs.append(r["sigma_dev_pct"])
        else:
            weekend_devs.append(r["sigma_dev_pct"])
    if not weekday_devs or not weekend_devs:
        out.append(nodata(
            "c_btc_weekend", "H-078", "BTC weekend vs weekday compression",
            "%", 10,
            "confirm: weekday mean |dev| <= 10% AND weekend mean >= 20%",
            "h72_btc_deribit.jsonl",
            detail="need at least one weekday and one weekend read"))
    else:
        wd_mean = sum(abs(v) for v in weekday_devs) / len(weekday_devs)
        # compression is NEGATIVE (v <= -20) — a signed mean: taking
        # abs() here would count a weekend EXPANSION as compression
        we_mean = sum(weekend_devs) / len(weekend_devs)
        n_wd_compress = sum(1 for v in weekday_devs if v <= -20)
        # a mean over a single weekday read is too thin to flag — the
        # weekday panel needs >= 2 reads before the bar can be met.
        # The REJECT is checked first: with weekday reads like
        # [-20, -20, 0, 0], both the confirm mean (wd_mean <= 10) and
        # the reject count (n_wd_compress >= 2) hold — a panel meeting
        # the reject bar must not flag as confirmed.
        if n_wd_compress >= 2:
            status, sev = "info", round(wd_mean / 20.0, 2)
            detail = ("weekday closes also compress >= 20% on "
                      f"{n_wd_compress} days — reject direction, the "
                      "compression is general")
        elif wd_mean <= 10 and we_mean <= -20 and len(weekday_devs) >= 2:
            status, sev = "flag", round(abs(we_mean) / 20.0, 2)
            detail = ("weekend artifact holding: weekday closes track "
                      "within 10% while weekend closes compress >= 20% — "
                      "the daily compression is NOT general (verdict "
                      "evidence for H-072/T-017, not a pitch)")
        elif wd_mean <= 10 and we_mean <= -20:
            status, sev = "note", round(abs(we_mean) / 20.0, 2)
            detail = ("means in the confirm band but only "
                      f"{len(weekday_devs)} weekday read(s) — panel too "
                      "thin to flag")
        else:
            # "between the bars" is a note everywhere else in this file
            # (watch; draft if it moves) — H-078 is not special
            status, sev = "note", round(wd_mean / 10.0, 2)
            detail = ("panel between the bars"
                      if len(weekday_devs) >= 4 else
                      "panel between the bars (weekday panel still filling)")
        out.append(candidate(
            "c_btc_weekend", "H-078", "BTC weekend vs weekday compression",
            round(wd_mean, 2), "%", 10,
            "confirm: weekday mean |dev| <= 10% AND weekend mean >= 20%",
            status, sev,
            h72_rows[-1].get("ts") if h72_rows else None,
            "h72_btc_deribit.jsonl",
            f"weekday mean |dev| {wd_mean:.2f}% over {len(weekday_devs)} "
            f"reads ({len(weekday_devs)} of 4 weekday reads in), weekend "
            f"mean dev {we_mean:.2f}% over {len(weekend_devs)} reads. "
            f"{detail}"))
    return out


def check_fed_term():
    """(d) Fed term-structure: H25+H0+H26 sum vs 100c (snapshot),
    Jan-on-Dec beta (h71), and the H26 vs ZQ bucket gap (h83)."""
    out = []
    try:
        snap = json.loads(SNAPSHOT.read_text())
        # the snapshot root may be a valid non-dict JSON value (null,
        # []) — guard it the way read_jsonl guards its lines
        if not isinstance(snap, dict):
            snap = {}
        # books may be JSON null — a bare .get("books", {}) returns None
        # for a null value; use (x or {})
        books = snap.get("books") or {}
    except (FileNotFoundError, json.JSONDecodeError):
        # snap MUST be bound here: the nodata branch below reads
        # snap.get("finished_ts_utc")
        snap = {}
        books = {}
    # freshness: the snapshot is written by the 2h watch, so a finished
    # ts older than 24h means 12+ consecutive failed runs — its legs
    # are not today's. A missing/unparseable ts fails closed (stale).
    # (Same 24h rule as the pmus_pairs good rows in check_cross_venue.)
    snap_ts = _parse_ts(snap.get("finished_ts_utc"))
    snap_stale = (snap_ts is None or
                  (datetime.now(timezone.utc) - snap_ts).total_seconds()
                  > 24 * 3600)
    legs = {}
    for suffix in ("H25", "H0", "H26"):
        key = f"KXFEDDECISION-26DEC-{suffix}"
        mid = (books.get(key) or {}).get("mid_c")
        if mid is not None:
            legs[suffix] = mid
    if len(legs) < 3:
        out.append(nodata(
            "d_fed_sum", "H-080", "Dec legs sum dev vs 100c", "c", 5,
            "anomaly threshold: |sum - 100c| >= 5c",
            "snapshot_latest.json",
            ts=snap.get("finished_ts_utc"),
            detail=f"only {sorted(legs)} quotable in the snapshot"))
    elif snap_stale:
        out.append(nodata(
            "d_fed_sum", "H-080", "Dec legs sum dev vs 100c", "c", 5,
            "anomaly threshold: |sum - 100c| >= 5c",
            "snapshot_latest.json",
            ts=snap.get("finished_ts_utc"),
            detail=("snapshot stale (finished_ts_utc "
                    f"{snap.get('finished_ts_utc')} is > 24h old or "
                    "unparseable) — legs not scored")))
    else:
        total = sum(legs.values())
        dev = total - 100.0
        if abs(dev) >= 5:
            status, sev = "note", round(abs(dev) / 5.0, 2)
            detail = "sum is >= 5c from 100c — a leg is unanchored"
        else:
            status, sev = "info", round(abs(dev) / 5.0, 2)
            detail = "sum within 5c of 100c (all three legs quotable)"
        out.append(candidate(
            "d_fed_sum", "H-080", "Dec legs sum dev vs 100c",
            round(dev, 1),
            "c", 5, "anomaly threshold: |sum - 100c| >= 5c",
            status, sev, snap.get("finished_ts_utc"),
            "snapshot_latest.json",
            f"H25 {legs['H25']} + H0 {legs['H0']} + H26 {legs['H26']} = "
            f"{total}c (dev {dev:+.1f}c). {detail}"))
    h71_rows = dedupe_by_date(scored_rows("h71"))
    row = h71_rows[-1] if h71_rows else None
    if row is None:
        out.append(nodata(
            "d_fed_beta", "H-071", "Jan-on-Dec beta", "", 1.0,
            "lag as stated: beta < 1.0", "h71_fed_term.jsonl",
            detail="no scored beta yet"))
    else:
        beta = row["beta_jan_on_dec"]
        beta_mar = row.get("beta_mar_on_dec")
        if beta < 1.0:
            status, sev = "flag", round(1.0 - beta, 2)
            detail = "Jan lagged Dec on the release — the lag as stated"
        else:
            status, sev = "info", round(beta, 2)
            detail = ("Jan OVER-moved Dec on the release (reject direction "
                      "for the lag as stated)")
        out.append(candidate(
            "d_fed_beta", "H-071", "Jan-on-Dec beta", beta, "",
            1.0, "lag as stated: beta < 1.0",
            status, sev, row.get("ts"), "h71_fed_term.jsonl",
            f"print window: dDec {row.get('d_dec_c')}c, dJan "
            f"{row.get('d_jan_c')}c, dMar {row.get('d_mar_c')}c; "
            f"beta Mar {beta_mar}. {detail}"))
    scored = dedupe_by_date(scored_rows("h83"))
    row = scored[-1] if scored else None
    if row is None:
        out.append(nodata(
            "d_fed_h26", "H-083", "H26 vs ZQ >25bp bucket", "c", 5,
            "confirm >= 5c on >= 3 of 5 reads; reject <= 2c",
            "h83_dec_h26_zq.jsonl"))
    else:
        gap = row["gap_c"]
        # gap_c is SIGNED (h26_mid_c - zq_gt25bp_pct); H-083's bar is a
        # magnitude ("sits >= 5c from"), so classify on |gap| — a large
        # negative gap is a dislocation too, not a linked leg
        agap = abs(gap)
        n_scored = len(scored)
        # the confirm/reject bars are multi-read (>= 3 of 5) and PANEL
        # facts: once >= 3 reads are in a band the panel has met that
        # bar, and a later read in the other band does not un-meet it
        n_big = sum(1 for r in scored if abs(r["gap_c"]) >= 5)
        n_small = sum(1 for r in scored if abs(r["gap_c"]) <= 2)
        if n_big >= 3:
            # panel confirmed: severity is maximal (the latest single
            # read's gap must not zero out a panel-confirmed flag)
            status, sev = "flag", 1.0
            detail = "gap >= 5c on >= 3 of 5 reads — confirm bar met"
        elif n_small >= 3:
            status, sev = "info", round(agap / 5.0, 2)
            detail = "gap <= 2c on >= 3 of 5 reads — reject bar met (legs linked)"
        elif agap >= 5:
            status, sev = "note", round(agap / 5.0, 2)
            detail = (f"gap >= 5c on {n_big} of {n_scored} reads — "
                      "confirm needs >= 3 of 5")
        elif agap <= 2:
            status, sev = "info", round(agap / 5.0, 2)
            detail = "gap in the reject band (legs linked)"
        else:
            status, sev = "note", round(agap / 5.0, 2)
            detail = f"gap between the bars (read {n_scored} of 5)"
        out.append(candidate(
            "d_fed_h26", "H-083", "H26 vs ZQ >25bp bucket", gap, "c", 5,
            "confirm >= 5c on >= 3 of 5 reads; reject <= 2c",
            status, sev, row.get("ts"), "h83_dec_h26_zq.jsonl",
            f"H26 mid {row.get('h26_mid_c')}c vs ZQ bucket "
            f"{row.get('zq_gt25bp_pct')}% (trade date "
            f"{row.get('zq_trade_date')}) — signed gap {gap:+.1f}c. "
            f"{detail}"))
    return out


def tail_max_dev(row):
    """(leg, dev) of the largest |dev| over an h72 row's tail_devs_c
    [leg, dev] pairs, or (None, None) when the row records no
    well-formed tail devs. Single definition shared by the tail check
    and the H-074 confirm scan."""
    pairs = []
    for t in row.get("tail_devs_c") or []:
        if isinstance(t, (list, tuple)) and len(t) == 2:
            try:
                pairs.append((t[0], float(t[1])))
            except (TypeError, ValueError):
                continue
    if not pairs:
        return None, None
    return max(pairs, key=lambda p: abs(p[1]))


def check_btc_tails():
    """(e) BTC tail-leg richness vs ATM-IV-implied probability.

    A tail leg >= 5c from its Deribit-implied probability is a
    single-read anomaly threshold — it feeds H-074's confirm (which
    also needs the ratio < 50% on >= 3 IV-move days), so on its own
    it is a NOTE, not a flag.
    """
    out = []
    # the tail score needs a well-formed tail dev, which is NOT in
    # PANELS["h72"] (the sigma check only needs sigma_dev_pct) — filter
    # for rows that actually carry one BEFORE deduping (same as
    # check_h74 and the 5-day tail), so a later same-date row with a
    # null tail field cannot overwrite an earlier row that carried one;
    # then take the latest remaining row
    scored = dedupe_by_date([
        r for r in scored_rows("h72") if tail_max_dev(r)[1] is not None])
    row = scored[-1] if scored else None
    if row is None:
        out.append(nodata(
            "e_btc_tail_daily", "H-072", "BTC daily tail richness", "c", 5,
            "anomaly threshold: a tail leg >= 5c from Deribit-implied",
            "h72_btc_deribit.jsonl"))
    else:
        leg, dev = tail_max_dev(row)
        # tail_devs_c is a list of [leg, dev] pairs — malformed entries
        # are skipped by tail_max_dev, not crashed on
        maxdev = abs(dev)
        if maxdev >= 5:
            status, sev = "note", round(maxdev / 5.0, 2)
            detail = ("tail leg >= 5c from its Deribit-implied "
                      "probability (feeds H-074's confirm)")
        else:
            status, sev = "info", round(maxdev / 5.0, 2)
            detail = "no tail leg >= 5c from Deribit-implied"
        out.append(candidate(
            "e_btc_tail_daily", "H-072", "BTC daily tail richness",
            dev, "c", 5,
            "anomaly threshold: a tail leg >= 5c from Deribit-implied",
            status, sev, row.get("ts"), "h72_btc_deribit.jsonl",
            f"max |tail dev| {maxdev}c at T{leg} "
            f"({row.get('date')}, Deribit IV "
            f"{row.get('deribit_iv_pct')}%). {detail}"))
    # start_date keeps the Nov 8 pre-window baseline out of the latest
    # row AND the streak — it is not one of the 5 verdict reads. And
    # like the daily tail, take the latest row that actually carries a
    # max tail dev: filter for non-null max_tail_dev_c BEFORE deduping,
    # so a later same-date row with a null tail field cannot overwrite
    # an earlier row that carried one.
    scored = dedupe_by_date([
        r for r in scored_rows("h76", start_date="2026-11-09")
        if r.get("max_tail_dev_c") is not None])
    row = scored[-1] if scored else None
    if row is None:
        out.append(nodata(
            "e_btc_tail_5day", "H-076", "BTC 5-day tail richness", "c", 5,
            "anomaly threshold: a tail leg >= 5c from Deribit-implied",
            "h76_btc_5day_sigma.jsonl"))
    else:
        # every row in `scored` carries a max tail dev (pre-filtered)
        dev = row.get("max_tail_dev_c")
        if abs(dev) >= 5:
            # consecutive SCORED reads (from the latest back) with a tail
            # leg >= 5c from Deribit-implied — computed from the panel,
            # not asserted from memory
            streak = 0
            for r in reversed(scored):
                if abs(r["max_tail_dev_c"]) < 5:
                    break
                streak += 1
            status, sev = "note", round(abs(dev) / 5.0, 2)
            detail = (f"tail leg >= 5c from Deribit-implied "
                      f"({streak} straight reads)" if streak > 1 else
                      "tail leg >= 5c from Deribit-implied")
        else:
            status, sev = "info", round(abs(dev) / 5.0, 2)
            detail = "no tail leg >= 5c from Deribit-implied"
        out.append(candidate(
            "e_btc_tail_5day", "H-076", "BTC 5-day tail richness",
            dev, "c", 5,
            "anomaly threshold: a tail leg >= 5c from Deribit-implied",
            status, sev, row.get("ts"), "h76_btc_5day_sigma.jsonl",
            f"max tail dev {dev}c at {row.get('max_tail_leg')} "
            f"(sigma dev {row.get('sigma_dev_pct')}%). {detail}"))
    return out


def check_h69():
    """(f) H-069 race -> seats dev vs the 5c bar."""
    # the B45 dev lives INSIDE dev_ladder_minus_implied, which PANELS
    # cannot express as a flat key — filter for rows that actually
    # carry a B45 dev BEFORE deduping, so a later same-date row with a
    # null b45 cannot overwrite an earlier row that carried one
    scored = dedupe_by_date([
        r for r in scored_rows("h69")
        if (r.get("dev_ladder_minus_implied") or {}).get("b45") is not None])
    if not scored:
        return [nodata("f_race_seats", "H-069", "race -> seats dev (B45)",
                       "c", 5, "confirm bar: |dev| >= 5c",
                       "h69_race_seats.jsonl",
                       detail="B45 dev not recorded in any scored row")]
    row = scored[-1]
    devs = row["dev_ladder_minus_implied"]
    b45 = devs["b45"]
    # largest |B45 dev| on record — every row in `scored` carries one
    # (pre-filtered), so this is a plain max over the panel
    largest = " — the largest |dev| on record" if abs(b45) >= max(
        abs(r["dev_ladder_minus_implied"]["b45"]) for r in scored) else ""
    # the vol-window trigger is a race-leg price move >= 5c — compute it
    # from the panel (largest |move| across the four race-leg mids
    # between the last two scored rows), not from a narrative claim
    leg_move, leg_move_name = None, None
    if len(scored) >= 2:
        prev = scored[-2]
        for leg, name in (("ms_r_mid_c", "MS R"), ("ms_d_mid_c", "MS D"),
                          ("ak_r_mid_c", "AK R"), ("ak_d_mid_c", "AK D")):
            cur, old = row.get(leg), prev.get(leg)
            if cur is not None and old is not None:
                d = round(abs(cur - old), 2)
                if leg_move is None or d > leg_move:
                    leg_move, leg_move_name = d, name
    if leg_move is None:
        vol_window = "race-leg move unrecorded (fewer than 2 scored rows)"
    elif leg_move >= 5:
        vol_window = (f"race-leg {leg_move_name} moved {leg_move}c — the "
                      "vol window IS triggered")
    else:
        vol_window = (f"largest race-leg move on this read {leg_move}c "
                      f"({leg_move_name}) — vol window still not triggered")
    if abs(b45) >= 5:
        status, sev = "flag", round(abs(b45) / 5.0, 2)
        detail = ("dev crossed the 5c bar — the race-implied joint and "
                  f"the ladder disagree{largest}")
    elif abs(b45) >= 4:
        status, sev = "note", round(abs(b45) / 5.0, 2)
        detail = f"dev within 1c of the 5c bar{largest}"
    else:
        status, sev = "info", round(abs(b45) / 5.0, 2)
        detail = "ladder tracks the race-implied joint within the bar"
    return [candidate(
        "f_race_seats", "H-069", "race -> seats dev (B45)", b45, "c", 5,
        "confirm bar: |dev| >= 5c", status, sev, row.get("ts"),
        "h69_race_seats.jsonl",
        f"race-implied B45 {(row.get('implied_indep') or {}).get('0')}c "
        f"vs ladder {row.get('b45_mid_c')}c; E45 dev "
        f"{devs.get('e45')}c. {detail}. {vol_window}.")]


def check_h74():
    """(g) H-074 T-corrected IV-response ratio vs the <50% bar.

    The confirm is multi-read: ratio < 50% on >= 3 IV-move days AND
    >= 1 tail leg >= 5c from Deribit-implied. An IV-move day is the
    panel writer's own classification (type == "iv_move_day" or the
    iv_move_day flag) — no inferred threshold.
    """
    scored = dedupe_by_date(scored_rows("h74"))
    row = scored[-1] if scored else None
    if row is None:
        return [nodata(
            "g_iv_response", "H-074", "IV-response ratio (T-corrected)", "%", 50,
            "confirm: T-corrected ratio < 50% on >= 3 IV-move days",
            "h74_btc_iv_sensitivity.jsonl")]
    ratio = row.get("response_ratio_t_corrected_pct")
    iv_change = row.get("iv_implied_move_change_pct")
    iv_move_days = [r for r in scored
                    if r.get("type") == "iv_move_day"
                    or r.get("iv_move_day") is True]
    n_confirm = sum(
        1 for r in iv_move_days
        if r["response_ratio_t_corrected_pct"] < 50)
    n_reject = sum(
        1 for r in iv_move_days
        if 80 <= r["response_ratio_t_corrected_pct"] <= 120)
    # the >= 1 tail leg >= 5c half of the confirm, from ANY row in the
    # panel (not just the latest): it is a PANEL condition, so once a
    # tail leg >= 5c has appeared it stays met — a later read with a
    # thinner tail does not un-meet it. Filter for rows that actually
    # carry a tail dev BEFORE deduping (a later same-date row with a
    # null tail field must not drop an earlier row's tail), then dedupe
    # so a same-date row that superseded an earlier tail reading wins
    # — an existential scan over raw rows would permanently latch a
    # superseded bad tail.
    h72_tails = dedupe_by_date([
        r for r in scored_rows("h72") if tail_max_dev(r)[1] is not None])
    h76_tails = dedupe_by_date([
        r for r in scored_rows("h76", start_date="2026-11-09")
        if r.get("max_tail_dev_c") is not None])
    tail_ok = (
        any(abs(tail_max_dev(r)[1]) >= 5 for r in h72_tails)
        or any(abs(r["max_tail_dev_c"]) >= 5 for r in h76_tails)
    )
    latest_is_iv_day = (
        row.get("type") == "iv_move_day" or row.get("iv_move_day") is True)
    # the confirm/reject bars are PANEL facts, not properties of the
    # latest row: once the panel has met a bar, a later read in the
    # other band does not un-meet it — the candidate reports the panel
    # state and the latest read separately
    if n_confirm >= 3 and tail_ok:
        # panel confirmed: severity is maximal (the latest single
        # read's ratio must not zero out a panel-confirmed flag)
        status, sev = "flag", 1.0
        detail = (f"ratio < 50% on {n_confirm} IV-move days AND a tail "
                  "leg >= 5c — the full H-074 confirm")
    elif n_reject >= 4:
        status, sev = "info", round(ratio / 100.0, 2)
        detail = (f"ratio in the 80-120% reject band on {n_reject} "
                  "IV-move days — reject bar met")
    elif n_confirm >= 3 and not tail_ok:
        # the ratio leg is met — only the tail leg is missing. This is
        # a PANEL state, so it is reported ahead of the latest read's
        # band: a later read with ratio >= 80 must not overwrite it
        # with a "ladder tracked the IV move" single-read verdict
        status, sev = "note", 1.0
        detail = (f"ratio < 50% on {n_confirm} IV-move days (ratio leg "
                  "met) but no tail leg >= 5c from Deribit-implied has "
                  "appeared yet")
    elif ratio < 50:
        # only reachable with n_confirm < 3 (n_confirm >= 3 is caught
        # by the flag / ratio-leg-met branches above), so "only N of 3"
        # is always accurate here
        status, sev = "note", round(1.0 - ratio / 50.0, 2)
        detail = (f"ratio < 50% on this "
                  f"{'IV-move day' if latest_is_iv_day else 'read (not an IV-move day)'}, "
                  f"but only {n_confirm} of 3 needed confirm days so far")
    elif ratio < 80:
        # partial under-response — between the < 50% confirm bar and
        # the 80-120% reject band (NOT an over-response)
        status, sev = "note", round(ratio / 100.0, 2)
        detail = ("partial under-response — between the confirm (< 50%) "
                  "and track (>= 80%) bars"
                  + ("" if latest_is_iv_day else
                     " (latest read is not an IV-move day, so the ratio "
                     "is not a response measurement)"))
    elif 80 <= ratio <= 120:
        status, sev = "info", round(ratio / 100.0, 2)
        detail = ("ladder tracked the IV move (reject band)"
                  if latest_is_iv_day else
                  "latest read is not an IV-move day — the ratio is not "
                  "a response measurement (in the reject band on the "
                  "latest read)")
    else:
        status, sev = "info", round(min(ratio, 200.0) / 100.0, 2)
        detail = (("ladder OVER-responded to the IV move (above the reject "
                   "band) — confounded by realized vol on crash days; the "
                   "clean IV-move days are the ones WITHOUT a big index move")
                  if latest_is_iv_day else
                  "latest read is not an IV-move day — the ratio is not "
                  "a response measurement (above the reject band)")
    return [candidate(
        "g_iv_response", "H-074", "IV-response ratio (T-corrected)",
        ratio, "%", 50,
        "confirm: T-corrected ratio < 50% on >= 3 IV-move days",
        status, sev, row.get("ts"), "h74_btc_iv_sensitivity.jsonl",
        f"IV-implied move change {iv_change}%; Kalshi sigma change "
        f"{row.get('kalshi_sigma_change_pct_t_corrected')}% (T-corrected); "
        f"literal ratio {row.get('response_ratio_pct')}%. "
        f"{len(iv_move_days)} IV-move days on file. {detail}")]


def check_h79():
    """(h) H-079 weather model-average diff vs 1.0F.

    The bar is on the PANEL MEAN diff ("confirm: |mean diff| >= 1.0F;
    reject <= 0.3F"), not on the latest single city-day — so the
    candidate's value IS the panel mean, with the latest city-day in
    the detail.
    """
    scored = dedupe_by_date(
        scored_rows("h79"),
        # the chronological key, not r["date"]: a ts-only row would key
        # as (None, city) and never dedupe, so repeated reads of one
        # city-day could satisfy len(scored) >= 2 and falsely flag
        key=lambda r: (_chrono_key(r), r.get("city")))
    row = scored[-1] if scored else None
    if row is None:
        return [nodata(
            "h_weather_modelavg", "H-079", "weather model-average diff",
            "F", 1.0, "confirm: |mean diff| >= 1.0F; reject <= 0.3F",
            "h79_weather_modelavg.jsonl",
            detail="no scored row yet (thin books)")]
    diff = row.get("diff_f")
    # the bar is "|mean diff|" — the absolute value of the SIGNED mean
    # across city-days (mean of diffs), not the mean of |diff_f|:
    # opposite-sign city diffs cancel by design, per the entry's
    # phrasing
    panel_mean = sum(r["diff_f"] for r in scored) / len(scored)
    # the bar states no minimum sample, but a mean over a single
    # thin-book city-day is not a panel — require >= 2 city-days
    # before the confirm band can flag (same judgment as H-078's
    # >= 2 weekday reads)
    if abs(panel_mean) >= 1.0 and len(scored) >= 2:
        status, sev = "flag", round(abs(panel_mean), 2)
        detail = "panel mean in the confirm band (ladder width NOT tracking the model-average)"
    elif abs(panel_mean) >= 1.0:
        status, sev = "note", round(abs(panel_mean), 2)
        detail = (f"panel mean in the confirm band but only "
                  f"{len(scored)} city-day(s) — panel too thin to flag")
    elif abs(panel_mean) <= 0.3:
        status, sev = "info", round(abs(panel_mean), 2)
        detail = "panel mean in the reject band (ladder tracks the model-average)"
    else:
        status, sev = "note", round(abs(panel_mean), 2)
        detail = "panel mean between the bars"
    return [candidate(
        "h_weather_modelavg", "H-079", "weather model-average diff",
        round(panel_mean, 3), "F", 1.0,
        "confirm: |mean diff| >= 1.0F; reject <= 0.3F",
        status, sev, row.get("ts") or _chrono_key(row),
        "h79_weather_modelavg.jsonl",
        f"panel mean {panel_mean:+.3f}F over {len(scored)} city-days; "
        f"latest {row.get('city')} {diff:+.2f}F (ladder sigma "
        f"{row.get('ladder_sigma_f')}F vs model-average "
        f"{row.get('model_avg_sigma_f')}F). {detail}")]


def check_h70():
    """(i) H-070 print-response ratio vs 0.5."""
    h70_rows = dedupe_by_date(scored_rows("h70"))
    row = h70_rows[-1] if h70_rows else None
    if row is None:
        return [nodata(
            "i_print_response", "H-070", "print-response ratio", "", 0.5,
            "confirm: ratio < 0.50; track: ratio >= 0.80",
            "h70_cpi_fed_baseline.jsonl")]
    # scored_rows already guarantees kalshi_over_futures_ratio is non-None
    ratio = row.get("kalshi_over_futures_ratio")
    if ratio < 0.5:
        status, sev = "flag", round(1.0 - ratio / 0.5, 2)
        detail = "leg moved < 50% of the futures move — lag confirmed"
    elif ratio >= 0.8:
        status, sev = "info", round(ratio, 2)
        detail = "leg tracked the futures move (>= 80%) — no lag on this print"
    else:
        status, sev = "note", round(ratio, 2)
        detail = "ratio between the confirm (< 0.50) and track (>= 0.80) bars"
    return [candidate(
        "i_print_response", "H-070", "print-response ratio", ratio, "",
        0.5, "confirm: ratio < 0.50; track: ratio >= 0.80",
        status, sev, row.get("ts"), "h70_cpi_fed_baseline.jsonl",
        f"dKalshi {row.get('d_kalshi_c')}c vs dFedWatch "
        f"{row.get('d_fedwatch_pp')}pp (print window). {detail}")]


def check_h82():
    """H-082 PPI print-response: baseline only until the Nov 13 print.

    The h82 panel holds a pre-print baseline (no ratio yet); the first
    scored read lands after the Oct PPI print Nov 13. This tracker
    keeps the check visible in the screen instead of silently absent,
    and fails closed to nodata until the panel writer lands a ratio
    row — it does not guess the field name.
    """
    scored = dedupe_by_date(scored_rows("h82"))
    if not scored:
        rows = read_jsonl(PANELS["h82"][0])
        baseline = rows[-1] if rows else None
        return [nodata(
            "i2_ppi_response", "H-082", "PPI print-response ratio", "", 0.5,
            "confirm: ratio < 0.50 while |dFedWatch| >= 5pp; "
            "reject: ratio >= 0.80",
            "h82_ppi_fed_response.jsonl",
            ts=baseline.get("ts") if baseline else None,
            detail="baseline only (pre-print Dec H25 "
            f"{baseline.get('dec_h25_mid_c') if baseline else '—'}c); "
            "first scored read after the Nov 13 PPI print")]
    row = scored[-1]
    ratio = row["kalshi_over_futures_ratio"]
    d_fw = row.get("d_fedwatch_pp")
    # the bars only apply to a QUALIFYING print (|dFedWatch| >= 5pp) —
    # gate on that first: a small-move print with ratio >= 0.8 is not a
    # reject, and a ratio < 0.5 on a small move is not a confirm — and
    # an unrecorded futures move qualifies for neither bar
    if d_fw is None or abs(d_fw) < 5:
        status, sev = "note", round(ratio, 2)
        detail = ("futures move < 5pp (or unrecorded) — this print does "
                  "not qualify for the confirm/reject bars")
    elif ratio < 0.5:
        status, sev = "flag", round(1.0 - ratio / 0.5, 2)
        detail = "leg moved < 50% of the futures move on a >= 5pp print — lag confirmed"
    elif ratio >= 0.8:
        status, sev = "info", round(ratio, 2)
        detail = "leg tracked the futures move (>= 80%) — no lag on this print"
    else:
        status, sev = "note", round(ratio, 2)
        detail = "ratio between the bars (0.50-0.80) on a qualifying print"
    return [candidate(
        "i2_ppi_response", "H-082", "PPI print-response ratio", ratio, "",
        0.5, "confirm: ratio < 0.50 while |dFedWatch| >= 5pp; "
        "reject: ratio >= 0.80",
        status, sev, row.get("ts"), "h82_ppi_fed_response.jsonl",
        f"dKalshi {row.get('d_kalshi_c')}c vs dFedWatch {d_fw}pp. {detail}")]


def main():
    candidates = []
    quiet = {}
    cv, cv_summary = check_cross_venue()
    candidates.extend(cv)
    # the "no FLAG/NOTE" line is only true when (a) emitted no candidate
    stale_txt = ""
    if cv_summary["pairs_stale"]:
        stale_txt = (f"; {cv_summary['pairs_stale']} pair(s) stale "
                     "(last good row > 24h old)")
    if not any(c["id"] == "a_cross_venue" for c in cv):
        if cv_summary["max_net_edge_c"] is not None:
            quiet["a_cross_venue"] = (
                f"max net edge {cv_summary['max_net_edge_c']}c across "
                f"{cv_summary['pairs_with_good_row']} pairs with a fresh "
                f"good row (no FLAG >= 5c, no NOTE >= 2c){stale_txt}")
        else:
            quiet["a_cross_venue"] = (
                "no fresh pmus_pairs rows at all" + stale_txt)
    else:
        n_flag = sum(1 for c in cv
                     if c["id"] == "a_cross_venue" and c["status"] == "flag")
        n_note = sum(1 for c in cv
                     if c["id"] == "a_cross_venue" and c["status"] == "note")
        quiet["a_cross_venue"] = (
            f"{n_flag} FLAG + {n_note} NOTE pair(s); max net edge "
            f"{cv_summary['max_net_edge_c']}c{stale_txt}")
    candidates.extend(check_cpi_mu())
    candidates.extend(check_btc_sigma())
    candidates.extend(check_fed_term())
    candidates.extend(check_btc_tails())
    candidates.extend(check_h69())
    candidates.extend(check_h74())
    candidates.extend(check_h79())
    candidates.extend(check_h70())
    candidates.extend(check_h82())

    candidates.sort(key=lambda c: (
        TIER_ORDER[c["status"]], -c["severity"], c["id"]))

    out_path = RESULTS / "anomaly_screen.jsonl"
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    counts = {t: sum(1 for c in candidates if c["status"] == t)
              for t in ("flag", "note", "info", "nodata")}
    # every reader above tolerates a missing results/ dir (nodata), but
    # the write below would crash on it — create it first
    RESULTS.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w") as f:
        for c in candidates:
            f.write(json.dumps(c) + "\n")
        f.write(json.dumps({
            "type": "summary",
            "generated_utc": now,
            "n_candidates": len(candidates),
            "counts": counts,
            "quiet": quiet,
        }) + "\n")

    print(f"anomaly screen {now} — {counts['flag']} flag, "
          f"{counts['note']} note, {counts['info']} info, "
          f"{counts['nodata']} nodata")
    for i, c in enumerate(candidates, 1):
        val = f"{c['value']}{c['unit']}" if c["value"] is not None else "—"
        # surface a staleness warning in the log line itself — the full
        # warning lives in the candidate's detail (JSONL), but the
        # daily job's logs only show stdout
        stale = (" [WARNING in detail: quote may be stale]"
                 if "WARNING" in c["detail"] else "")
        print(f"  {i:2d}. [{c['status']:^6s}] {c['id']:<18s} {val:>10s} "
              f"vs bar {c['bar']}{c['unit']} ({c['hypothesis']}) "
              f"— {c['label']}{stale}")
    for check_id, text in quiet.items():
        print(f"  quiet {check_id}: {text}")
    print(f"wrote {out_path}")


if __name__ == "__main__":
    main()

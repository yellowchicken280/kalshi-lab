# Information sources registry

One new source proposed every day, trialed honestly, deprecated when stale.
Mirrors the hypotheses ledger: propose few, test fast, kill cleanly.

## Lifecycle

- PROPOSED → TRIAL → ACTIVE → DEPRECATED
- PROPOSED → REJECTED (declined before trial, with reason)
- At most 3 sources in TRIAL at once. New proposals wait as PROPOSED.
- TRIAL: 7 days to meet its trial bar (must feed at least one hypothesis
  evaluation). Miss → REJECTED with reason.
- ACTIVE → DEPRECATED when: unused by any hypothesis evaluation for 21 days,
  data quality degrades, or cost exceeds value. Entries stay in the file with
  date + reason; nothing is deleted. Vinny can revive anything.
- Integration: SELF (Muse wires it alone) or VINNY (needs an action from him,
  named explicitly with a time estimate).

## Deprecation rules (hypotheses too)

- A TESTING hypothesis with no new data for 10 days → flagged STALLED in the
  daily report.
- At 21 days with no new data, or its test window passed with no verdict →
  STALE: kept in the ledger with reason, no longer evaluated daily. Revivable.
- CONFIRMED / REJECTED / INCONCLUSIVE remain terminal; STALE is administrative.

## Format

### S-NNN — title
- **Proposed:** YYYY-MM-DD
- **Status:** PROPOSED / TRIAL / ACTIVE / DEPRECATED / REJECTED
- **Integration:** SELF / VINNY (what + time estimate)
- **Cost:** API quota / dollars / time
- **Feeds:** which hypotheses or markets it would serve
- **Trial bar:** what "works" looks like within 7 days
- **Result / Verdict:** ...

---

### S-001 — FRED macro data (CPI history + vintages)
- **Proposed:** 2026-10-06
- **Status:** ACTIVE (trial bar met same day)
- **Integration:** VINNY — free API key, ~2 min signup with his email at FRED. I store it chmod-600 like the Odds API key, never in repo or chat.
- **Cost:** free; 120 requests/min.
- **Feeds:** T-009 (backtest the nowcast-error model against history — directly answers Gemini's sigma critique), T-007 (historical CPI for a term-structure backtest), T-010 (fed funds history), any macro hypothesis needing realized data.
- **Trial bar:** within 7 days of key receipt, pull CPI vintages (ALFRED) plus history and produce one backtest dataset for T-009's sigma question.
- **Result:** 2026-10-06 — key worked first try. Built `scanner/fred_backtest.py` + `results/fred_cpi_backtest.json`: 138 months of m/m CPI, std(m/m) = 0.27, std(naive forecast err) = 0.27, revision noise (first-release vs latest, 23 vintages) = 0.023. Finding: our T-009 sigma of 0.13 is aggressive vs empirical 0.27 volatility — supports Gemini's critique; defensible sigma more like 0.18–0.20. Skill: `workspace/skills/fred/`.

### S-002 — NWS API forecast highs (api.weather.gov)
- **Proposed:** 2026-10-07
- **Status:** PROPOSED
- **Integration:** SELF — keyless public API, no signup; lat/lon → gridpoint → /forecast. Validated same day.
- **Cost:** free, no key, ~1 request/day per city.
- **Feeds:** H-004 (NWS forecast high vs the Kalshi KXHIGH* ladder's probability-weighted mean, each morning).
- **Trial bar:** within 7 days, pull daily forecast highs for the ladder cities and produce H-004's first NWS-vs-Kalshi comparison dataset.
- **Result / Verdict:** 2026-10-07 — first pull OK: 4-day forecast highs for NYC (69/75/71/71°F), CHI (75/68/69/79°F), LAX (98/96/90/81°F); raw in results/s2_nws_first_pull.json. Ready for TRIAL; the Kalshi ladder side is the remaining trial step.

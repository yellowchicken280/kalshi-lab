# Fundamentals coverage map (generated 2026-10-13 02:13 UTC)

Every pair and core series tagged with its fundamental source. NO_MODEL rows are the opportunity list: modelable markets with no model yet.

| key | markets | fundamental | feed | status | thesis |
|---|---|---|---|---|---|
| pair-senate-5 | TX/ME/AK/IA/MI Senate Dem pairs (Kalshi SENATE<ST>-26-D x PMUS ewc-usse) | Gaussian-copula Senate model (polls + priors) (`senate_model.py`) | ok | COVERED | T-002 / T-003 |
| pair-senate-control | US Senate control Dem pair (CONTROLS-2026-D x paccc-usse) | Gaussian-copula Senate model, implied P(Dem control) (`senate_model.py`) | ok | COVERED | T-001 / T-003 |
| pair-senate-new | OH special / GA / MN / NH Senate Dem pairs | Gaussian-copula Senate model (covers OHs/GA/MN/NH as competitive) (`senate_model.py`) | ok | COVERED | T-003 (screened; no pair-specific thesis) |
| pair-ca-gov | CA Governor Becerra (KXGOVCA-26-XBEC x ewc-usgub-ca-2026-11-03-xavbec) | CA gov polling aggregate (7 polls, Becerra vs Hilton) (`ca_gov_polls.py`) | n/a | PARTIAL | - |
| pair-fomc-oct | FOMC Oct 2026 no-change + hike-25bp pairs (KXFEDDECISION-26OCT x rdc-usfed-fomc) | Fed funds futures / FedWatch implied probabilities (`fedwatch_pull.py`) | ok | COVERED | T-010 / T-003 |
| T-001 | Senate control consistency (parts vs whole, Kalshi) | Gaussian-copula Senate model (`senate_model.py`) | ok | COVERED | T-001 |
| T-002 | Senate seat-count ladder vs simulated distribution | Gaussian-copula Senate model seat distribution (`senate_model.py`) | ok | COVERED | T-002 |
| T-004 | Sportsbook consensus vs Kalshi game markets | Devigged multi-book consensus (Odds API) (`odds_compare.py`) | ok | COVERED | T-004 |
| T-005 | Record-leg broken-quote fade (career props) | Internal book consistency (mechanical linkage) (`linkcheck.py`) | ok | STRUCTURAL | T-005 |
| T-006 | Mahomes career-yardage ladder | None | n/a | NO_MODEL | T-006 (research) |
| T-007 | CPI cross-year term-structure (29FEB01 etc.) | Cleveland Fed CPI nowcast + term-structure (`nowcast_watch.py`) | ok | COVERED | T-007 (LIVE +5) |
| T-008 | NFL moneyline vs sportsbook consensus | Devigged multi-book NFL consensus + CLV tracking (`clv_tracker.py`) | ok | COVERED | T-008 |
| T-009 | October CPI ladder vs Cleveland Fed nowcast | Cleveland Fed CPI nowcast (`nowcast_watch.py`) | ok | COVERED | T-009 (LIVE +5/-5) |
| T-010 | October FOMC: Kalshi vs Fed funds futures | Fed funds futures / FedWatch (`fedwatch_pull.py`) | ok | COVERED | T-010 |
| T-011 | NYC high-temp daily vs NWS forecast | NWS point forecast + Gaussian error model | n/a | CLOSED | T-011 (settled +$4.68) |
| H-011-S-005 | BTC daily (KXBTCD) realized-vol vs implied | BTC vol model (trial) (`hypothesis_reads.py`) | ok | PARTIAL | H-011 (TRIAL) |
| S-004 | CPI nowcast front-run (FRED oil + EIA gasoline) | FRED daily oil + EIA weekly gasoline -> nowcast revision model | n/a | PARTIAL | S-004 (TRIAL) |
| margin-ladder-MI-OH | MI/OH Senate margin-of-victory ladders (intl Polymarket reference) | Polling average + Normal model (ILLUSTRATIVE inputs only) (`margin_ladder.py`) | n/a | PARTIAL | - |
| pmus-sports-unmapped | PMUS sports: WS champ, NFL champ 2027, MLB awards, Ballon d'Or, UCL | None | n/a | NO_MODEL | - |
| pmus-exotic | PMUS GTA VI release, Anthropic IPO, BTC hit-price markets | None | n/a | NO_MODEL | - |

## Opportunity list (NO_MODEL / PARTIAL, modelable)

- **pair-ca-gov**: v1 live: weighted two-way margin +19.0 (+20.3 ex-partisan), P(Becerra)=98.8% vs market 96c. Needs: primary pollster feeds, house-effects model.
- **T-006**: Build career_model.py: QB aging-curve survival, post-ACL adjustment, validate on 3-5 historical comps
- **H-011-S-005**: Needs 5+ rows by Oct 16; first real row unverified
- **S-004**: Needs 2 nowcast updates by Oct 15; zero in 4 days so far
- **margin-ladder-MI-OH**: Open research thread: verified free polling-average feed (Silver Bulletin / POLITICO / NYT). Do not trade on illustrative D+2.5/sd-4 inputs.
- **pmus-sports-unmapped**: Sportsbook futures consensus feed (cf. dozor: PM+Kalshi rarely disagree; the edge is prediction-market-vs-sportsbook). Map Kalshi equivalents first.
- **pmus-exotic**: Low priority: thin, hard to model, mostly un-arbitrageable

No stale feeds.


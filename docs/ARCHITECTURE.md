# Riise systems architecture: implemented versus planned

## System boundaries

**Current:** provider → daily OHLCV history → technical indicators → sector-relative strength → quality/coverage gates → SQLite audit → Streamlit and an educational backtest. Optionally fetch unofficial company metadata. Offline tests use synthetic price series; this is not evidence of efficacy.

**Target:** versioned security master + timestamped vendor feeds + market/sector/industry signals + business fundamentals + institutional/insider events + quant risk and entry + evidence store + audited recommendation journal + live paper book + out-of-sample validator + user-facing dashboards and alerts.

## Module inventory (24 areas; subset implemented)

| # | Engine | Status | Required point-in-time inputs | How it should work / controls |
|---:|---|---|---|---|
| 1 | Data verification | Partial | OHLCV timestamps, corp actions, provider entitlements | Drop malformed bars, flag stale prices, reconcile split adjustment; abstain on failures |
| 2 | Market regime | Planned | SPY, VIX, rates, breadth, credit, liquidity | Classify bullish/sideways/bearish with probabilistic uncertainty and hysteresis |
| 3 | Sector rotation | Partial | 11 ETFs vs SPY | Compare trailing returns; add RRG-like relative strength and change in momentum, not pseudo-certainty |
| 4 | Industry rotation | Planned | Point-in-time industry constituents | Rank subindustries independently; handle classification changes |
| 5 | Fundamental growth | Partial adapter | Revenue, EPS, margins, FCF, ROIC, debt, revisions | Industry-specific thresholds, accounting lag and fiscal calendars |
| 6 | Valuation | Planned | Forward earnings, peers, rates, historical multiples | Model-based fair-value bands and uncertainty; avoid negative-EPS PE tricks |
| 7 | Smart money | Partial classifier | Form 4, 13F, 13D/G, filings | Publish-time tracking, transaction codes, insider role and delayed data; no buyer-identity guesses |
| 8 | Global money flow | Planned | Bonds, USD, gold, oil, FX, overseas ETFs | Monitor shifting correlations and macro sensitivities; no assertion of cash flows from proxy prices |
| 9 | Sector dependencies | Planned | Company segments, supplier relationships, capex | Source-backed graph and linked-beneficiary theses; remove stale relationships |
| 10 | Earnings expectations | Planned | Consensus/revisions/guidance | Compare expectations vs reported; timestamp forecasts |
| 11 | Catalyst detection | Planned | Earnings calendars, filings, credible news | Structured event taxonomy with source and expiry |
| 12 | Early opportunity | Partial | RS turn, momentum, breadth, fundamentals | Early-alert flags separately from validated buy confirmations |
| 13 | Entry timing | Partial | Indicators, volume, volatility | Technical score; validate breakouts and next-bar executable prices |
| 14 | Exit timing | Planned | Thesis, targets, stops, portfolio risk | Rules for thesis breach, stop/target gap and re-entry cooldown |
| 15 | Risk & portfolio | Planned | Equity, correlation, ATR, liquidity, exposures | Position size, sector caps, cash, drawdown and dynamic loss budgets |
| 16 | Adaptive regime strategies | Planned | Ex-ante regimes and held-out historical outcomes | Frozen strategy library, explicit approved changes; protect from overfitting |
| 17 | Historical pattern matching | Planned | Historical as-of feature vectors | Similarity with uncertainty, overlap/dependence and minimum sample counts |
| 18 | Opportunity cost | Planned | Portfolio, fees, tax, competing expected returns | Net incremental benefit versus current exposure; no forced churn |
| 19 | AI bull/bear committee | Planned | Verified cited evidence | Independent critical arguments; language models do not set trades autonomously |
| 20 | Black swan defenses | Planned | News, volatility, data-quality alarms | Kill switch, circuit breakers, alerting and audit trails |
| 21 | Recommendation lifecycle | Partial journal | Timestamped signals, market snapshots | Durable discovery/watch/entry/monitor/exit records; currently scan-only |
| 22 | Backtesting | Basic baseline | Survivorship-free histories, fees, filings as-of | Walk-forward, delisting-adjusted, independent evaluation; baseline not engine-wide |
| 23 | Accuracy / ablation | Planned | Frozen recommendations + fills + baselines | Track every failure, performance, calibration and module contribution |
| 24 | Cloud automation | Partial workflow | Scheduler, worker, durable DB, logging | GitHub manual run; daily schedule opt-in; 24/7 worker + alerts still needed |

## Data contracts

**PriceBar**: `symbol, exchange, observation_session_date, available_at_utc, fetched_at_utc, vendor, adjustment_method, open, high, low, close, volume, quality_status`.

**FundamentalFact**: `symbol, filing_accession, fiscal_period_end, accepted_at, public_at, metric, value, currency, accounting_taxonomy, source_url, revision_id`.

**InstitutionalEvent**: `symbol, entity_id, form_type, reporting_period_end, trade_date_if_known, filing_public_at, transaction_type, amount, ownership_type, source_url, footnotes, confidence`.

**Recommendation**: immutable `id, generated_at, valid_from, ticker, sector, input_snapshot_hash, model_version, scores, evidence_refs, prerequisites, scenario, entry_zone, invalidation_rule, target_horizon, position_limit, status`.

**Outcome**: `recommendation_id, market_session, open/high/low/close, brokerage_execution_if_any, fees, gross/net P&L, baseline_return, evidence, attribution`.

No data item should be backfilled to imply an earlier availability than its publication date.

## Evaluation principles

Freeze the algorithm, universe and feature versions before the out-of-sample period. Simulate trading costs, volatility, slippage and adverse gaps. Compare to both SPY and sector ETFs. Avoid survivorship, look-ahead, revision and publication-lag biases. For signals derived from Form 13F use filing-publication time and consider the 45-day standard reporting lag. A stock's 10-year historical chart is not equivalent to 10 years of investable point-in-time fundamentals.

## Public launch gates

Documented market-data licenses, security review, credible disclosure/holdings parsing, immutable recommendation records, independently audited test results, a paper-trading pilot, incident response, observability, regulatory review and user risk disclosures.

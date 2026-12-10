# Roadmap / implementation milestones

## Release 0.1 (delivered research prototype)

- Sector ETF mapping, sample stock universe, basic daily OHLCV adapter.
- Technical indicators and stock/sector/benchmark relative performance.
- Evidence-coverage guardrail and SQLite append-only scan logs.
- Streamlit dashboard, lightweight MA backtest, tests, Colab notebook, CI.
- Classification helpers for public insider filings, but not an automated disclosure feed.

## Release 0.2 (trustworthy data ingestion)

- Licensed/data-entitled provider interface with retry, rate limit, caching and adjusted/unadjusted checks.
- SEC EDGAR retrieval and normalization; SEC-compliant `User-Agent`, access limits and versioned timestamping.
- FRED adapter, point-in-time fundamentals where available, industry mappings, holiday calendar.
- SQLite migrations, comprehensive schema, raw data retention and data provenance panels.

## Release 0.3 (signals and safety)

- Sector-RRG, industry breadth, earnings estimate revisions, fair value intervals.
- Insider transaction aggregation; 13F holdings snapshots; passive-flow normalization.
- Entry and exit state machine, position limits, volatility and liquidity filters.
- Missing/late data kill switch, alert routing, human approval for strategy updates.

## Release 0.4 (historical validation)

- Historical membership/delistings, point-in-time filings, survivorship-free backtest inputs.
- Market/sector/stock attribution, walk-forward evaluation, benchmark alpha and uncertainty intervals.
- Immutable recommendation lifecycle and realistic bid/ask/fill/slippage model.
- Module ablation, calibration and full results, including losses.

## Release 0.5 (expanded research)

- Global cross-asset context, supply-chain dependencies, catalyst evidence indexing.
- Pattern similarity engine with confidence intervals and sample overlap controls.
- AI bull/bear explanations *only* from cited evidence, with independent quant decision gate.

## Release 1.0 (production only after review)

- PostgreSQL, scheduler/worker orchestration, data licenses and observability.
- User authentication, role-based access, alert preferences, monitoring and compliance.
- Controlled live-market visualization with licensed streaming entitlements.
- Security/regulatory review and externally reproducible, out-of-sample performance.

## Do not equate code coverage with investment accuracy

Tests show correct programming behavior on synthetic data, not predictive financial success. Every model change needs objective holdout tests and an accountable sign-off.

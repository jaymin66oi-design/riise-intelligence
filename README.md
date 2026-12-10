# riise. | US Equity Intelligence

> **Status: Research prototype v0.1.0.** Automated daily OHLCV scans, sector-relative-strength diagnostics, technical indicators, evidence coverage, append-only scan logs, basic backtest, Streamlit dashboard and tests are implemented. **Not** a live exchange feed, a production trading system, an accurate-predictions claim, or a complete implementation of all engines in the roadmap.

**Project authors (requested order):**
1. [Vishruti-codes](https://github.com/Vishruti-codes) — First author
2. [jaymin66oi-design](https://github.com/jaymin66oi-design) — Second author

See [CONTRIBUTORS.md](CONTRIBUTORS.md) for the difference between written author credits and GitHub's commit-based Contributors graph.

## Purpose

Riise helps investigate the *market → sector → industry → company → valuation → entry → risk → exit → audit* chain. A weak sector is **not** automatically a bargain. The project favors reproducibility, timestamps and abstaining when data are missing over impressive but unsubstantiated BUY labels.

## Implemented today

| Feature | Implementation | Limitations |
|---|---|---|
| 11 GICS-like broad US sectors | ETFs in `riise/config.py` | ETF proxies are not the entire constituent universe; classification can change |
| Sample multi-sector watchlist | `riise/config.py` | Not survivorship-free or the full S&P 500 |
| Sector vs SPY strength | trailing 63-day return differential | descriptive, not predictive |
| Stock vs sector strength | trailing 63-day return differential | descriptive, not predictive |
| EMA20, SMA50/200, RSI14, MACD, ATR14, volume, breakout | `riise/indicators.py` | research heuristics; not calibrated |
| Daily research scan | `python -m riise.engine` | requires internet and external provider availability |
| Fundamental provider adapter | optional yfinance company snapshot | provider values can be missing, stale or incorrect |
| Missing-evidence policy | `riise/scoring.py` | initial scoring rules experimental |
| Insider report classification | `riise/flows.py` | event *classification only*, not a live SEC downloader |
| Filing timestamp safeguards | `riise/flows.py` | actual filing feed integration remains to be built |
| Evidence and scan history | SQLite `riise/storage.py` | no migrations/user auth |
| Basic daily-close backtest | `riise/backtest.py` | educational baseline, not proof of alpha |
| Dashboard | `dashboard.py` | displays snapshots, not real-time orders |
| Tests | `tests/` + GitHub Actions CI | more financial integration tests needed |
| Opt-in scan automation | GitHub Actions manual workflow | schedule is commented out until reviewed |
| Google Colab | `notebooks/Riise_Colab.ipynb` | ephemeral runtime, not 24/7 hosting |

### Crucial limitation

The prototype **does not emit real BUY recommendations** with default settings. Its incomplete fundamentals, valuation, insider disclosures, catalysts and market-regime coverage lead to `INSUFFICIENT_EVIDENCE`. An incomplete dataset must not turn into an arbitrarily confident trade recommendation.

## Quick start: VS Code (Windows, macOS, Linux)

```bash
git clone https://github.com/jaymin66oi-design/riise-intelligence.git
cd riise-intelligence
python -m venv .venv
```

Activate the virtual environment:

```bash
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```bash
pip install -r requirements.txt
python -m riise.engine --per-sector 2
streamlit run dashboard.py
```

Visit http://localhost:8501. For a broader (still incomplete) sample watchlist, increase `--per-sector 5`; some sectors have fewer names.

Optional experimental metadata (slower; unofficial provider):

```bash
python -m riise.engine --per-sector 2 --fundamentals
```

The script creates `riise.sqlite3`, a local append-only record of observations. The dashboard reads this database. The scan needs internet; errors are reported, not replaced with synthetic prices.

## Google Colab

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/jaymin66oi-design/riise-intelligence/blob/main/notebooks/Riise_Colab.ipynb)


Open `notebooks/Riise_Colab.ipynb` in Colab or upload it manually. Run the cells in order. The notebook installs packages, downloads research data, runs the engine, displays the last scan, and demonstrates a SPY research baseline. Colab is **not suitable for uninterrupted automated 24/7 operation**. Saving the notebook in Drive does not keep its machine awake.

## Running daily without manually starting it

The `.github/workflows/daily.yml` includes **manual** `workflow_dispatch`. To opt in to recurring runs, review provider terms and GitHub usage limits, uncomment the schedule, and commit the change. It writes an ephemeral SQLite artifact (seven-day retention); it does **not** automatically maintain one permanent cumulative production database. GitHub scheduled Actions are best-effort and can be delayed; jobs do not run on a guaranteed exact minute.

For a reliable 24/7 hosted product use a VPS/managed worker, an external database (PostgreSQL), a licensed market-data service and a scheduler with monitoring. Store secrets in cloud secrets, not source files. Cloud deployment, retention, deduplication, and live streaming remain future engineering work.

## Architecture

```mermaid
flowchart TD
 A[Market data] --> B[Data validation]
 B --> C[Sector relative strength]
 C --> D[Stock indicators and fundamentals]
 D --> E[Evidence and risk gates]
 E --> F[SQLite scan history]
 F --> G[Streamlit dashboard]
 B --> H[Historical backtest]
```

## How the scan works

1. Fetch SPY and 11 sector ETF daily OHLCV bars through the yfinance research adapter.
2. Download the sample stocks in each sector (rate limits/data errors reported).
3. Calculate only backward-looking indicators (EMA, SMA, MACD, RSI, ATR, volume, breakout).
4. Compare each stock's trailing 63 trading-session price performance to its sector; compare sector to SPY.
5. Optionally retrieve company metadata and calculate an **unvalidated** illustrative growth-quality check, only when all required fields are present.
6. Combine available component scores with explicitly fixed prototype weights and calculate data coverage.
7. If evidence is inadequate or fundamental/entry data absent, issue `INSUFFICIENT_EVIDENCE` rather than BUY.
8. Save observed prices, timestamps, component scores, missing fields and traceable evidence to SQLite; show them in Streamlit.

### Initial research weights (NOT tuned or validated)

| Component | Weight |
|---|---:|
| Market regime | 10% |
| Sector rotation | 15% |
| Industry rotation | 5% |
| Fundamentals | 20% |
| Valuation | 15% |
| Smart money | 15% |
| Entry timing | 15% |
| Catalysts | 5% |

Weighted results are conditional on data availability. Coverage and missing field names must always be displayed. These weights must be tuned on *training periods only* and then validated on unseen data. Score 85/100 **does not mean an 85% chance of profit**.

## Research methodology and safeguards

- **Relative strength:** Price momentum may identify leaders or early turnarounds; outperformance is not proof of undervaluation.
- **Fundamental quality:** Compare forward revenue/EPS estimates, free cash flow, balance sheet, margin trends, ROIC and dilution *within industry*. The current adapter is a narrow heuristic only.
- **Smart money:** Form 4 open-market purchase codes must be interpreted with footnotes and transaction types. Form 13F is delayed holdings disclosure, **not** a live Buffett trade feed. Large prints cannot identify the buyer simply from volume.
- **Entry:** Prefer confirmed market structure and protective risk sizing to claiming precise bottoms. An indicator crossover does not guarantee a rebound.
- **Exit:** Stop prices, investment thesis invalidation, time stops, volatility, liquidity and portfolio correlation require a tested execution specification before any actual trading.
- **Black swans:** On stale data, missing risk controls or potential corporate-action errors, abstain and alert rather than invent signals.
- **Point-in-time:** For historical filings use **publication timestamp**, not transaction date; historical index membership, delisting data, corporate actions, earnings revisions and costs matter.
- **Licensing and regulation:** yfinance/Yahoo data are not assumed to include public commercial redistribution rights; publishing market data or investment recommendations may require licensed market data and legal compliance review.

## Backtesting and accuracy

`riise/backtest.py` demonstrates a 50/200-day moving-average strategy with next-bar exposure, illustrative turnover costs, CAGR, Sharpe, maximum drawdown and benchmark CAGR. This is a **separate educational baseline**, not a backtest of the future 24-module Riise engine. It is not a realistic trading-fill model and includes known limitations described in code.

The future recommendation tracker must freeze and timestamp every recommendation (including failed ones), use only information available at that time, store entry/exit logic, and compute:

- Win rate, realized and unrealized P&L, transaction costs, profit factor, expectancy.
- Sharpe/Sortino, volatility, max drawdown, CAGR, SPY and sector-relative return.
- Sector rotation hit rate, target-hit and stop-loss frequency, signal-to-entry delay.
- Calibration plots and Brier score for **explicit probability forecasts** only.
- Walk-forward, purged or embargoed validation when observations overlap, survivorship-free universes, point-in-time fundamental revisions, sensitivity and ablation tests.

**Never display invented performance, fabricated accuracy or a made-up historical win rate.** If there are no closed signals, accuracy is *not available*.

## Complete engine roadmap

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/ROADMAP.md](docs/ROADMAP.md) for all modules discussed, exact required inputs, safeguards, implementation status and suggested milestones. This repository is a base for building them, not an assertion that every one already works.

## Running tests

```bash
pytest -q
```

These tests are synthetic **software behavior tests** and are not evidence of predictive performance.

## Data ownership and provenance

Initial source is Yahoo Finance via the unofficial yfinance package. Data can fail or be delayed; users must independently check provider permissions. SEC filings (https://www.sec.gov/edgar/sec-api-documentation) and FRED (https://fred.stlouisfed.org/) are documented future adapters. Do not treat a known API's existence as an implemented connector.

## Disclaimer

This is open-source **educational research software**, not personalized financial advice, broker execution or guaranteed forecasts. No real order is placed. Please perform independent research and obtain applicable professional/regulatory review before launching a commercial recommendations service.

## Credits

**First author:** [Vishruti-codes](https://github.com/Vishruti-codes)  
**Second author:** [jaymin66oi-design](https://github.com/jaymin66oi-design)

GitHub's automated contributor ordering is determined by genuine Git commits, not this list. Contributions are governed by [CONTRIBUTING.md](CONTRIBUTING.md). Licensed under MIT.

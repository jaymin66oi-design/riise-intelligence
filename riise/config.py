"""Research watchlist, sector taxonomy and explicit prototype parameters."""
from dataclasses import dataclass
from pathlib import Path

SECTOR_ETFS = {
    'Technology': 'XLK', 'Financials': 'XLF', 'Healthcare': 'XLV',
    'Energy': 'XLE', 'Consumer Discretionary': 'XLY',
    'Consumer Staples': 'XLP', 'Communication Services': 'XLC',
    'Industrials': 'XLI', 'Materials': 'XLB', 'Utilities': 'XLU',
    'Real Estate': 'XLRE',
}
# Explicitly a sample watchlist: NOT the full current S&P 500 membership.
WATCHLIST = {
    'Technology': ['AAPL', 'MSFT', 'NVDA', 'AMD', 'CRM'],
    'Financials': ['JPM', 'BAC', 'GS', 'V'],
    'Healthcare': ['LLY', 'ABBV', 'JNJ', 'MRK'],
    'Energy': ['XOM', 'CVX', 'COP'],
    'Consumer Discretionary': ['AMZN', 'TSLA', 'HD'],
    'Consumer Staples': ['PG', 'WMT', 'KO'],
    'Communication Services': ['GOOGL', 'META', 'NFLX'],
    'Industrials': ['CAT', 'GE', 'RTX'],
    'Materials': ['LIN', 'FCX', 'NEM'],
    'Utilities': ['NEE', 'SO', 'DUK'],
    'Real Estate': ['PLD', 'AMT', 'O'],
}
MACRO_PROXIES = {'US Bonds': 'TLT', 'US Dollar': 'UUP', 'Gold': 'GLD', 'Oil': 'USO', 'Global Equities': 'ACWI'}
WEIGHTS = {'market': .10, 'sector': .15, 'industry': .05,
           'fundamentals': .20, 'valuation': .15, 'smart_money': .15,
           'entry': .15, 'catalysts': .05}
assert abs(sum(WEIGHTS.values()) - 1) < 1e-9

@dataclass(frozen=True)
class Settings:
    db_path: str = 'riise.sqlite3'
    data_dir: str = 'data'
    period: str = '2y'
    max_staleness_days: int = 7
    stop_atr_multiple: float = 2.0
    risk_budget_fraction: float = .01

    def ensure_dirs(self):
        Path(self.data_dir).mkdir(parents=True, exist_ok=True)

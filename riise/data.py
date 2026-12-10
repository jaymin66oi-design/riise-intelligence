"""Daily adjusted-price research feed, with explicit missing data and timestamps.

Yahoo Finance/yfinance is an unofficial research convenience, not a licensed
commercial market feed. No price or derived data is generated when downloads fail.
"""
from dataclasses import dataclass
import datetime as dt
from typing import Optional
import pandas as pd

@dataclass
class PriceResult:
    ticker: str
    frame: pd.DataFrame
    source: str
    fetched_at: str
    error: Optional[str] = None


def normalize_prices(df):
    """Normalize multi-index/standard OHLCV columns from yfinance."""
    if df is None or df.empty:
        return pd.DataFrame()
    out = df.copy()
    if isinstance(out.columns, pd.MultiIndex):
        out.columns = out.columns.get_level_values(0)
    needed = ['Open', 'High', 'Low', 'Close', 'Volume']
    if not set(needed).issubset(out.columns):
        return pd.DataFrame()
    out = out[needed].copy()
    for col in needed:
        out[col] = pd.to_numeric(out[col], errors='coerce')
    out = out.dropna(subset=['Close']).sort_index()
    out = out[~out.index.duplicated(keep='last')]
    return out


def fetch_prices(ticker: str, period='2y') -> PriceResult:
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    try:
        import yfinance as yf
        df = yf.download(ticker, period=period, interval='1d', auto_adjust=True,
                         progress=False, threads=False)
        cleaned = normalize_prices(df)
        if cleaned.empty:
            return PriceResult(ticker, cleaned, 'Yahoo Finance via yfinance', now, 'No usable OHLCV data')
        return PriceResult(ticker, cleaned, 'Yahoo Finance via yfinance', now)
    except Exception as exc:
        return PriceResult(ticker, pd.DataFrame(), 'Yahoo Finance via yfinance', now, str(exc))


def get_company_snapshot(ticker: str):
    """Optional, *unverified* provider metadata. Each unavailable value remains None."""
    fields = ['revenueGrowth', 'earningsGrowth', 'returnOnInvestedCapital',
              'returnOnEquity', 'freeCashflow', 'debtToEquity', 'forwardPE',
              'trailingPE', 'profitMargins', 'marketCap', 'sector', 'industry']
    try:
        import yfinance as yf
        info = yf.Ticker(ticker).info or {}
        return {'ticker': ticker, 'source': 'Yahoo Finance via yfinance',
                'retrieved_at': dt.datetime.now(dt.timezone.utc).isoformat(),
                **{key: info.get(key) for key in fields}}
    except Exception as exc:
        return {'ticker': ticker, 'error': str(exc), **{key: None for key in fields}}

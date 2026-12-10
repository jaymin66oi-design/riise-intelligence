"""Indicators use only current and historical daily bars."""
import numpy as np
import pandas as pd


def rsi(close: pd.Series, window=14):
    delta = close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1/window, adjust=False, min_periods=window).mean()
    loss = -delta.clip(upper=0).ewm(alpha=1/window, adjust=False, min_periods=window).mean()
    rs = gain / loss.replace(0, np.nan)
    result = 100 - (100 / (1 + rs))
    result = result.mask((loss == 0) & (gain > 0), 100.0)
    return result.mask((loss == 0) & (gain == 0), 50.0)


def atr(frame, window=14):
    high, low, close = frame['High'], frame['Low'], frame['Close']
    true_range = pd.concat([high-low, (high-close.shift()).abs(),
                            (low-close.shift()).abs()], axis=1).max(axis=1)
    return true_range.rolling(window, min_periods=window).mean()


def add_indicators(frame):
    out = frame.copy()
    close = out['Close']
    out['ema20'] = close.ewm(span=20, adjust=False, min_periods=20).mean()
    out['sma50'] = close.rolling(50).mean()
    out['sma200'] = close.rolling(200).mean()
    out['rsi14'] = rsi(close)
    macd = close.ewm(span=12, adjust=False).mean() - close.ewm(span=26, adjust=False).mean()
    out['macd'] = macd
    out['macd_signal'] = macd.ewm(span=9, adjust=False).mean()
    out['atr14'] = atr(out)
    out['volume20'] = out['Volume'].rolling(20).mean()
    out['return_63d'] = close.pct_change(63)
    out['return_21d'] = close.pct_change(21)
    out['high_20_prior'] = close.shift(1).rolling(20).max()
    out['low_20_prior'] = close.shift(1).rolling(20).min()
    return out


def relative_strength(stock, benchmark, periods=63):
    """Point-in-time trailing performance difference in percentage points."""
    aligned = pd.concat([stock.rename('s'), benchmark.rename('b')], axis=1).dropna()
    if len(aligned) <= periods:
        return None
    s, b = aligned.iloc[-1], aligned.iloc[-periods-1]
    return float(100*((s['s']/b['s']-1)-(s['b']/b['b']-1)))


def technical_snapshot(frame):
    df = add_indicators(frame)
    if len(df) < 210:
        return {'status':'INSUFFICIENT_DATA', 'reason':'At least 210 daily bars required'}
    last, prev = df.iloc[-1], df.iloc[-2]
    required = ['ema20','sma50','sma200','rsi14','macd','macd_signal','atr14','volume20','high_20_prior']
    if any(pd.isna(last[k]) for k in required):
        return {'status':'INSUFFICIENT_DATA', 'reason':'Incomplete indicator history'}
    flags = {
        'above_ema20': bool(last['Close'] > last['ema20']),
        'above_sma50': bool(last['Close'] > last['sma50']),
        'positive_rsi': bool(50 < last['rsi14'] < 75),
        'macd_bullish': bool(last['macd'] > last['macd_signal']),
        'volume_confirmation': bool(last['Volume'] >= 1.5*last['volume20']),
        'breakout': bool(last['Close'] > last['high_20_prior']),
        'higher_low': bool(last['Low'] > prev['Low']),
    }
    score = round(100 * sum(flags.values()) / len(flags), 1)
    price = float(last['Close']); distance = 2*float(last['atr14'])
    return {'status':'OK', 'score':score, 'flags':flags, 'price':price,
            'atr14':float(last['atr14']), 'candidate_stop':max(0,price-distance),
            'rsi14':float(last['rsi14']), 'as_of':str(df.index[-1].date())}

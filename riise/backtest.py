"""Simple no-lookahead MA strategy simulation (educational baseline only)."""
import math
import numpy as np
import pandas as pd
from .indicators import add_indicators


def backtest(frame, fee_bps=10, exposure=1.0):
    """Yesterday's completed signal enters at next session adjusted close return.

    This is NOT an executable fill model. Gaps, slippage, survivorship bias,
    delistings, and corporate actions require more rigorous modeling.
    """
    if frame.empty or len(frame)<220:
        return {'status':'INSUFFICIENT_DATA'}
    data=add_indicators(frame)
    signal=((data['Close']>data['sma50']) &
            (data['sma50']>data['sma200']) & (data['rsi14']>50)).astype(float)
    position=signal.shift(1).fillna(0)*exposure
    returns=data['Close'].pct_change().fillna(0)
    turnover=position.diff().abs().fillna(position.abs())
    strategy=position*returns-turnover*fee_bps/10000
    equity=(1+strategy).cumprod()
    years=len(strategy)/252
    cagr=float(equity.iloc[-1]**(1/years)-1) if years>0 and equity.iloc[-1]>0 else -1.0
    drawdown=equity/equity.cummax()-1
    volatility=float(strategy.std()*np.sqrt(252))
    sharpe=float(strategy.mean()/strategy.std()*np.sqrt(252)) if strategy.std()>0 else None
    benchmark=(1+returns).cumprod()
    return {'status':'OK','cagr':cagr,'max_drawdown':float(drawdown.min()),
            'sharpe':sharpe,'volatility':volatility,
            'benchmark_cagr':float(benchmark.iloc[-1]**(1/years)-1),
            'fee_bps':fee_bps,'observations':len(strategy),
            'equity_curve':equity, 'returns':strategy}


def walk_forward(frame, split=.7):
    if len(frame)<320:
        return {'status':'INSUFFICIENT_DATA'}
    cut=int(len(frame)*split)
    train=backtest(frame.iloc[:cut])
    # Include historical warmup but evaluation only out-of-sample.
    test=backtest(frame.iloc[max(0,cut-220):])
    return {'train':train,'test_with_warmup':test,
            'warning':'Test statistics include warmup; do not call these strict OOS results.'}

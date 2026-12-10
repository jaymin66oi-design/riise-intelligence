import numpy as np
import pandas as pd
from riise.indicators import add_indicators, relative_strength, technical_snapshot
from riise.scoring import combine
from riise.flows import classify_form4, filing_is_known
from riise.backtest import backtest

def make_prices(n=300):
    idx=pd.bdate_range('2024-01-01', periods=n)
    close=pd.Series(np.linspace(90,150,n)+np.sin(np.arange(n)/7),index=idx)
    return pd.DataFrame({'Open':close,'High':close+2,'Low':close-2,
                         'Close':close,'Volume':np.full(n,100000)},index=idx)

def test_indicators_ready():
    snapshot=technical_snapshot(make_prices())
    assert snapshot['status']=='OK'
    assert 0<=snapshot['score']<=100

def test_missing_evidence_never_issues_buy():
    result=combine({'entry':95,'sector':90})
    assert result.decision=='INSUFFICIENT_EVIDENCE'
    assert result.coverage<.65

def test_form4_not_confuse_compensation():
    assert classify_form4('P','A').startswith('REPORTED_PURCHASE')
    assert 'COMPENSATION' in classify_form4('M','A')

def test_filing_availability_prevents_lookahead():
    assert not filing_is_known('2026-05-15T10:00:00Z','2026-05-01T10:00:00Z')
    assert filing_is_known('2026-05-15T10:00:00Z','2026-05-16T10:00:00Z')

def test_backtest_output():
    out=backtest(make_prices())
    assert out['status']=='OK'
    assert (out['equity_curve']>0).all()
    assert out['max_drawdown']<=0

def test_relative_strength():
    d=make_prices()
    assert abs(relative_strength(d['Close'],d['Close']))<1e-9

def test_short_history_rejected():
    assert technical_snapshot(make_prices(30))['status']=='INSUFFICIENT_DATA'

"""Nightly snapshot generator. Not a real-time recommendation service."""
import argparse
import json
import time
import pandas as pd
from .config import Settings, SECTOR_ETFS, WATCHLIST
from .data import fetch_prices, get_company_snapshot
from .indicators import technical_snapshot, relative_strength
from .scoring import combine, company_quality
from .storage import connect, insert_scan


def run_scan(db_path='riise.sqlite3', tickers_per_sector=3, fundamentals=False, pause=.2):
    db=connect(db_path)
    bench=fetch_prices('SPY')
    if bench.error or bench.frame.empty:
        raise RuntimeError(f'SPY benchmark not available: {bench.error}')
    sector_prices={}
    for sector, symbol in SECTOR_ETFS.items():
        result=fetch_prices(symbol)
        sector_prices[sector]=result.frame if not result.error else pd.DataFrame()
        time.sleep(pause)
    count=0; errors=[]
    for sector, tickers in WATCHLIST.items():
        for ticker in tickers[:tickers_per_sector]:
            result=fetch_prices(ticker)
            if result.error or result.frame.empty:
                errors.append(f'{ticker}: {result.error}')
                continue
            tech=technical_snapshot(result.frame)
            sector_df=sector_prices[sector]
            rs=relative_strength(result.frame['Close'],sector_df['Close']) if not sector_df.empty else None
            market_rs=relative_strength(sector_df['Close'],bench.frame['Close']) if not sector_df.empty else None
            # Sector RS maps to an uncalibrated descriptive 0-100 indicator;
            # it is not a probability or validated forecast.
            sector_score=max(0,min(100,50+3*market_rs)) if market_rs is not None else None
            snapshot=get_company_snapshot(ticker) if fundamentals else {}
            fundamental_score=company_quality(snapshot) if fundamentals else None
            scores={'market':None,'sector':sector_score,'industry':None,
                    'fundamentals':fundamental_score, 'valuation':None,'smart_money':None,
                    'entry':tech.get('score') if tech['status']=='OK' else None,
                    'catalysts':None}
            combined=combine(scores)
            evidence={'data_source':result.source,'fetched_at':result.fetched_at,
                      'technical':tech,'sector_relative_strength_pp':rs,
                      'market_relative_strength_pp':market_rs, 'fundamental_metadata':snapshot,
                      'component_scores':scores, 'missing':combined.missing,
                      'caveat':'Unvalidated prototype. Not a buy recommendation.'}
            insert_scan(db,ticker,sector,tech.get('price'),rs,tech.get('score'),
                        combined.decision,combined.coverage,evidence)
            count+=1
            time.sleep(pause)
    db.close()
    return {'scanned':count,'errors':errors,'database':db_path}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--db',default='riise.sqlite3')
    p.add_argument('--per-sector',type=int,default=3)
    p.add_argument('--fundamentals',action='store_true',help='slow unofficial metadata provider')
    args=p.parse_args()
    print(json.dumps(run_scan(args.db,max(1,args.per_sector),args.fundamentals),indent=2))

if __name__=='__main__':
    main()

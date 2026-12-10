"""Run with: streamlit run dashboard.py"""
import json
import os
import pandas as pd
import streamlit as st
from riise.storage import connect, latest_scans

st.set_page_config(page_title='Riise Intelligence', layout='wide')
st.title('riise. | US Equity Intelligence')
st.caption('EXPERIMENTAL RESEARCH · Not investment advice · Daily snapshots, not live exchange data')
path=os.environ.get('RIISE_DB','riise.sqlite3')
if not os.path.exists(path):
    st.warning('No scan database exists yet. Run `python -m riise.engine` in a terminal first.')
    st.stop()
conn=connect(path)
rows=latest_scans(conn)
conn.close()
if not rows:
    st.info('No completed scans yet.')
    st.stop()
df=pd.DataFrame(rows)
c1,c2,c3=st.columns(3)
c1.metric('Stocks with snapshots',len(df))
c2.metric('Full-coverage recommendations',int((df['decision']=='RESEARCH_CANDIDATE').sum()))
c3.metric('Missing evidence',int((df['decision']=='INSUFFICIENT_EVIDENCE').sum()))
st.subheader('Sector snapshot coverage')
st.dataframe(df.groupby('sector').agg(stocks=('ticker','count'),
              average_technical=('technical_score','mean')).reset_index(),hide_index=True)
st.subheader('Latest research candidates and diagnostics')
selected=st.multiselect('Sectors',sorted(df['sector'].unique()))
shown=df[df['sector'].isin(selected)] if selected else df
st.dataframe(shown[['observed_at','ticker','sector','price','sector_relative_strength',
                    'technical_score','coverage','decision']],hide_index=True,use_container_width=True)
symbol=st.selectbox('Inspect evidence',sorted(df['ticker'].unique()))
row=df[df['ticker']==symbol].iloc[0]
evidence=json.loads(row['evidence_json'])
st.json(evidence)
st.error('When quality, valuation, institutional disclosures, or catalysts are missing, signals must not be treated as validated investment recommendations.')

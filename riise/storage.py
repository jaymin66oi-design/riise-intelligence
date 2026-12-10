"""Append-only research signal audit trail. SQLite local prototype."""
import json
import sqlite3
import datetime as dt

SCHEMA = '''
CREATE TABLE IF NOT EXISTS scans (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  observed_at TEXT NOT NULL, ticker TEXT NOT NULL, sector TEXT NOT NULL,
  price REAL, sector_relative_strength REAL, technical_score REAL,
  decision TEXT NOT NULL, coverage REAL NOT NULL, evidence_json TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS scans_ticker_time ON scans(ticker,observed_at);
'''

def connect(path):
    conn=sqlite3.connect(path)
    conn.executescript(SCHEMA)
    return conn

def insert_scan(conn, ticker, sector, price, rs, technical, decision, coverage, evidence):
    conn.execute('''INSERT INTO scans(observed_at,ticker,sector,price,sector_relative_strength,
       technical_score,decision,coverage,evidence_json) VALUES (?,?,?,?,?,?,?,?,?)''',
       (dt.datetime.now(dt.timezone.utc).isoformat(),ticker,sector,price,rs,technical,
        decision,coverage,json.dumps(evidence,default=str)))
    conn.commit()

def latest_scans(conn):
    conn.row_factory=sqlite3.Row
    return [dict(r) for r in conn.execute('''SELECT s.* FROM scans s JOIN
       (SELECT ticker,MAX(id) id FROM scans GROUP BY ticker) t ON t.id=s.id
       ORDER BY s.technical_score DESC LIMIT 500''')]

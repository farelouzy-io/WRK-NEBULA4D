import sqlite3
from pathlib import Path
from datetime import datetime

DB = Path(__file__).resolve().parents[1] / "database" / "history.db"

def connect():
    DB.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE IF NOT EXISTS runs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        created_at TEXT, target TEXT, threads INTEGER, connections INTEGER,
        duration INTEGER, latency TEXT, requests_sec TEXT, transfer_sec TEXT,
        non_2xx TEXT, stopped INTEGER
    )""")
    con.commit()
    return con

def save_run(target, threads, connections, duration, summary, stopped):
    con = connect()
    con.execute("""INSERT INTO runs
    (created_at,target,threads,connections,duration,latency,requests_sec,
     transfer_sec,non_2xx,stopped) VALUES (?,?,?,?,?,?,?,?,?,?)""",
    (datetime.now().isoformat(timespec="seconds"), target, threads, connections,
     duration, summary.get("latency","—"), summary.get("requests_sec","—"),
     summary.get("transfer_sec","—"), summary.get("non_2xx","—"), int(stopped)))
    con.commit()
    con.close()

def history(limit=100):
    con = connect()
    rows = con.execute("""SELECT id,created_at,target,threads,connections,duration,
    latency,requests_sec,transfer_sec,non_2xx,stopped
    FROM runs ORDER BY id DESC LIMIT ?""", (limit,)).fetchall()
    con.close()
    return rows

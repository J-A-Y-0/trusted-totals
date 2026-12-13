"""Read-only SQL runner for the BTS SQLite file, with a hard wall-clock timeout (default 20 s).

    from runner import run_sql
    rows, cols, seconds = run_sql("SELECT COUNT(*) FROM flights")

A query that runs past the timeout is interrupted and raises QueryTimeout (counted as a failure
by the scorer). The connection is opened read-only (mode=ro), so a model-written
query cannot change the data.
"""
import sqlite3
import threading
import time
from pathlib import Path

DB = Path(__file__).resolve().parent / "_local" / "bts2025.sqlite"
TIMEOUT_S = 20.0


class QueryTimeout(Exception):
    pass


def connect(db=DB):
    if not Path(db).exists():
        raise FileNotFoundError(f"{db} missing: run download.py then load_sqlite.py")
    return sqlite3.connect(f"file:{db}?mode=ro", uri=True, check_same_thread=False)


def run_sql(sql, params=(), timeout=TIMEOUT_S, con=None):
    own = con is None
    con = con or connect()
    timer = threading.Timer(timeout, con.interrupt)
    t0 = time.perf_counter()
    timer.start()
    try:
        cur = con.execute(sql, params)
        rows = cur.fetchall()
        cols = [d[0] for d in cur.description or []]
    except sqlite3.OperationalError as exc:
        if "interrupted" in str(exc):
            raise QueryTimeout(f"query exceeded {timeout:.0f}s") from exc
        raise
    finally:
        timer.cancel()
        if own:
            con.close()
    return rows, cols, time.perf_counter() - t0

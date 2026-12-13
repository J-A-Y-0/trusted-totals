"""Execute one model-written statement against the BTS SQLite file, per access mode.

Modes:
  flights      C1-C3: the raw `flights` table only.
  views_raw    Arm B: the reporting views in views.sql plus the raw table.
  views_only   Arm C: the reporting views only. Enforced two ways:
                 1. sqlite3 set_authorizer denies every column read of `flights` unless SQLite
                    reports it as made inside one of our views (the callback's `source`);
                 2. because a CTE named like a view also reports that name as `source`, the
                    statement is first prepared against a shadow schema that holds only the
                    views' columns; any reference to another table fails there and is denied.
Every mode is read-only (mode=ro), SELECT-only (the authorizer denies PRAGMA, ATTACH and every
write), runs one statement, stops at 20 s (runner.TIMEOUT_S) and returns at most 64 rows.
"""
import re
import sqlite3
import threading
from pathlib import Path

from runner import DB, QueryTimeout, TIMEOUT_S, connect

HERE = Path(__file__).resolve().parent
VIEWS_SQL = HERE / "views.sql"
VIEW_NAMES = tuple(re.findall(r"CREATE TEMP VIEW (\w+)", VIEWS_SQL.read_text()))
MODES = ("flights", "views_raw", "views_only")
ROW_LIMIT = 64
MAX_SQL_BYTES = 16_384
# Errors that come from executor policy, not from the statement: never sent back for repair.
POLICY_ERRORS = {"auth_denied", "timeout", "row_limit", "sql_size_or_type", "multiple_statements"}
RAW_OUTCOMES = frozenset({"DepDelay", "ArrDelay", "ArrDel15", "Cancelled", "CancellationCode",
                          "Diverted", "DivReachedDest", "DivArrDelay", "Flights", "CarrierDelay",
                          "WeatherDelay", "NASDelay", "SecurityDelay", "LateAircraftDelay"})


def make_authorizer(mode):
    tables = {"flights"} if mode == "flights" else set(VIEW_NAMES) | ({"flights"} if mode == "views_raw" else set())

    def authorize(action, arg1, arg2, database, source):
        if action in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_RECURSIVE, sqlite3.SQLITE_FUNCTION):
            return sqlite3.SQLITE_OK
        if action == sqlite3.SQLITE_READ:
            if arg1 in tables:
                return sqlite3.SQLITE_OK
            if arg2 == "" and database is None:
                # COUNT(*) emits a columnless read with no database name (for a CTE, or for the table
                # under a view). It reads no column. In views_only the shadow prepare has already
                # rejected any statement that names `flights` itself.
                return sqlite3.SQLITE_OK
            if mode == "views_only" and arg1 == "flights" and source in VIEW_NAMES:
                return sqlite3.SQLITE_OK  # a view's own read of its base table
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_DENY

    return authorize


class Executor:
    """One read-only connection per access mode; statements run one at a time."""

    def __init__(self, mode, db=DB, timeout=TIMEOUT_S):
        if mode not in MODES:
            raise ValueError(mode)
        self.mode, self.timeout = mode, timeout
        self.con = connect(db)
        self.con.setlimit(sqlite3.SQLITE_LIMIT_SQL_LENGTH, MAX_SQL_BYTES)
        self.shadow = None
        if mode != "flights":
            self.con.executescript(VIEWS_SQL.read_text())
        self.raw_reads = set()
        if mode != "flights":
            self.shadow = sqlite3.connect(":memory:", check_same_thread=False)
            for name in VIEW_NAMES:
                cols = [r[1] for r in self.con.execute(f"PRAGMA temp.table_info({name})")]
                self.shadow.execute(f"CREATE TEMP TABLE {name} ({', '.join(cols)})")
            if mode == "views_raw":
                cols = [r[1] for r in self.con.execute("PRAGMA main.table_info(flights)")]
                self.shadow.execute(f"CREATE TABLE flights ({', '.join(cols)})")
        self.con.set_authorizer(make_authorizer(mode))
        self.lock = threading.Lock()

    def close(self):
        self.con.close()
        if self.shadow:
            self.shadow.close()

    def _shadow_denies(self, sql):
        try:
            self.shadow.execute("EXPLAIN " + sql)
        except sqlite3.OperationalError as exc:
            return "no such table" in str(exc)
        except sqlite3.Error:
            return False
        return False

    def _fetch(self, sql):
        # Same wall-clock interrupt as runner.run_sql, but fetch at most ROW_LIMIT + 1 rows.
        timer = threading.Timer(self.timeout, self.con.interrupt)
        timer.start()
        try:
            return self.con.execute(sql).fetchmany(ROW_LIMIT + 1)
        except sqlite3.OperationalError as exc:
            if "interrupted" in str(exc):
                raise QueryTimeout(f"query exceeded {self.timeout:.0f}s") from exc
            raise
        finally:
            timer.cancel()

    def run(self, sql):
        """-> (rows, error, sqlite_error_detail). error is None on success."""
        return self.run_with_bypass(sql)[0]

    def run_with_bypass(self, sql):
        """Execute and report whether the statement directly read any raw outcome column."""
        with self.lock:
            self.raw_reads.clear()
            result = self._run(sql)
            if self.mode == "views_raw" and result[1] is None:
                # The shadow's inert views cannot contribute raw reads, even if SQL aliases a CTE as a view.
                self.shadow.set_authorizer(self._track_raw_reads)
                try:
                    self.shadow.execute("EXPLAIN " + sql).close()
                except sqlite3.Error:
                    return (None, "bypass_trace_failed", None), False
            return result, bool(self.raw_reads & RAW_OUTCOMES)

    def _track_raw_reads(self, action, table, column, database, source):
        if action == sqlite3.SQLITE_READ and table == "flights" and database == "main":
            self.raw_reads.add(column)
        return sqlite3.SQLITE_OK

    def _run(self, sql):
        if not isinstance(sql, str) or not sql.strip() or len(sql.encode()) > MAX_SQL_BYTES:
            return None, "sql_size_or_type", None
        if self.mode == "views_only" and self._shadow_denies(sql):
            return None, "auth_denied", None
        try:
            cur_rows = self._fetch(sql)
        except QueryTimeout:
            return None, "timeout", None
        except sqlite3.DatabaseError as exc:
            text = str(exc)
            if "one statement" in text:
                return None, "multiple_statements", None
            if "not authorized" in text or getattr(exc, "sqlite_errorname", "") == "SQLITE_AUTH":
                return None, "auth_denied", None
            return None, "sql_error", text[:512]
        except (sqlite3.Warning, ValueError) as exc:
            return None, "multiple_statements" if "one statement" in str(exc) else "sql_error", str(exc)[:512]
        if len(cur_rows) > ROW_LIMIT:
            return None, "row_limit", None
        return cur_rows, None, None

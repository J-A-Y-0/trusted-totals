"""Step 3: load the 2025 BTS monthly files into _local/bts2025.sqlite (git-ignored).

Run from the repo root after download.py:
    python3 load_sqlite.py

One table, `flights`, one row per CSV record, column names exactly as BTS publishes them.
Column selection:
  keep a column if (a) an official ATCR control metric needs it, or
  (b) a realistic question family the official tables do not cover needs it
      (day of week, route, distance band, departure delay, cancellation reason), or
  (c) it is a documented count or outcome field needed to describe a kept outcome exactly
      (Flights; DivReachedDest and DivArrDelay for diverted flights).
  Everything else (identifiers kept for cross-year joins, tail numbers, duplicate geography,
  gate/taxi/wheels times, per-diversion-airport detail) is dropped.
Values: empty strings become NULL; whole-number fields stored as INTEGER, Distance as INTEGER miles.
"""
import csv
import io
import sqlite3
import sys
import time
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "_local" / "raw"
DB = HERE / "_local" / "bts2025.sqlite"

KEEP = [
    # (name, sqlite type)
    ("FlightDate", "TEXT"),            # yyyy-mm-dd in the CSV
    ("DayOfWeek", "INTEGER"),
    ("Reporting_Airline", "TEXT"),
    ("DOT_ID_Reporting_Airline", "INTEGER"),
    ("Origin", "TEXT"),
    ("Dest", "TEXT"),
    ("CRSDepTime", "INTEGER"),
    ("DepDelay", "INTEGER"),
    ("ArrDelay", "INTEGER"),
    ("ArrDel15", "INTEGER"),
    ("Cancelled", "INTEGER"),
    ("CancellationCode", "TEXT"),
    ("Diverted", "INTEGER"),
    ("DivReachedDest", "INTEGER"),
    ("DivArrDelay", "INTEGER"),
    ("Flights", "INTEGER"),
    ("Distance", "INTEGER"),
    ("CarrierDelay", "INTEGER"),
    ("WeatherDelay", "INTEGER"),
    ("NASDelay", "INTEGER"),
    ("SecurityDelay", "INTEGER"),
    ("LateAircraftDelay", "INTEGER"),
]
INDEXES = [
    ("ix_date", "FlightDate"),
    ("ix_carrier_date", "Reporting_Airline, FlightDate"),
    ("ix_dest_date", "Dest, FlightDate"),
    ("ix_origin_date", "Origin, FlightDate"),
]


def convert(value, kind):
    if value == "":
        return None
    if kind == "INTEGER":
        f = float(value)
        if f != int(f):
            raise ValueError(f"non-integer {value!r}")
        return int(f)
    return value


def main():
    zips = sorted(RAW.glob("otp_2025_*.zip"))
    if not zips:
        sys.exit("no zips in _local/raw; run download.py first")
    if DB.exists():
        DB.unlink()
    con = sqlite3.connect(DB)
    cols = ", ".join(f'"{n}" {t}' for n, t in KEEP)
    con.execute(f"CREATE TABLE flights ({cols})")
    insert = f"INSERT INTO flights VALUES ({', '.join('?' for _ in KEEP)})"
    t0 = time.time()
    for path in zips:
        with zipfile.ZipFile(path) as z:
            name = next(n for n in z.namelist() if n.lower().endswith(".csv"))
            with z.open(name) as f:
                reader = csv.reader(io.TextIOWrapper(f, encoding="latin-1", newline=""))
                header = next(reader)
                idx = [header.index(n) for n, _ in KEEP]
                batch, n = [], 0
                for row in reader:
                    batch.append([convert(row[i], k) for i, (_, k) in zip(idx, KEEP)])
                    if len(batch) == 100_000:
                        con.executemany(insert, batch)
                        n += len(batch)
                        batch = []
                con.executemany(insert, batch)
                n += len(batch)
        con.commit()
        print(f"{path.name}: {n:,} rows ({time.time() - t0:.0f}s)")
    for ix, cols in INDEXES:
        con.execute(f"CREATE INDEX {ix} ON flights ({cols})")
    con.execute("ANALYZE")
    con.commit()
    con.execute("VACUUM")
    con.close()
    print(f"{DB.name}: {DB.stat().st_size / 2**20:.0f} MiB, {len(KEEP)} columns, {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()

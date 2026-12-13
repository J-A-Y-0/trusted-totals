"""Step 3 and 7: SQLite size/speed benchmark, and proof that uncovered question types are answerable.

Run from the repo root:  python3 bench.py
Ten queries written the way a text-to-SQL model typically writes them (strftime on the date text,
CASE inside SUM, no index-friendly ranges), each run 3 times through runner.run_sql (20 s timeout).
Writes results/bench.json.
"""
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runner import DB, connect, run_sql  # noqa: E402

RESULTS = Path(__file__).resolve().parent / "results"

TYPICAL = {
    "monthly flights": "SELECT strftime('%m', FlightDate) AS m, COUNT(*) FROM flights GROUP BY m",
    "national on-time % for July": (
        "SELECT 100.0 * SUM(CASE WHEN ArrDel15 = 0 THEN 1 ELSE 0 END) / COUNT(*) FROM flights "
        "WHERE strftime('%Y-%m', FlightDate) = '2025-07'"),
    "on-time % by carrier, March": (
        "SELECT Reporting_Airline, AVG(CASE WHEN ArrDel15 = 0 THEN 100.0 ELSE 0 END) FROM flights "
        "WHERE strftime('%m', FlightDate) = '03' GROUP BY Reporting_Airline ORDER BY 2 DESC"),
    "cancellation rate by month": (
        "SELECT strftime('%Y-%m', FlightDate), ROUND(100.0 * SUM(Cancelled) / COUNT(*), 2) FROM flights "
        "GROUP BY 1 ORDER BY 1"),
    "worst 10 airports by avg arrival delay, Q3": (
        "SELECT Dest, AVG(ArrDelay) FROM flights WHERE CAST(strftime('%m', FlightDate) AS INTEGER) BETWEEN 7 AND 9 "
        "GROUP BY Dest HAVING COUNT(*) > 1000 ORDER BY 2 DESC LIMIT 10"),
    "delay minutes by cause, year": (
        "SELECT SUM(CarrierDelay), SUM(WeatherDelay), SUM(NASDelay), SUM(SecurityDelay), SUM(LateAircraftDelay) "
        "FROM flights WHERE strftime('%Y', FlightDate) = '2025'"),
    "diverted flights by carrier, December": (
        "SELECT Reporting_Airline, SUM(Diverted) FROM flights WHERE FlightDate LIKE '2025-12-%' "
        "GROUP BY Reporting_Airline"),
    "ATL arrivals on-time % by month": (
        "SELECT strftime('%m', FlightDate), 100.0 * SUM(ArrDel15 = 0) / COUNT(*) FROM flights "
        "WHERE Dest = 'ATL' GROUP BY 1"),
    "top 10 routes by flights": (
        "SELECT Origin || '-' || Dest AS route, COUNT(*) FROM flights GROUP BY route ORDER BY 2 DESC LIMIT 10"),
    "weekday vs weekend on-time %": (
        "SELECT CASE WHEN strftime('%w', FlightDate) IN ('0','6') THEN 'weekend' ELSE 'weekday' END, "
        "100.0 * SUM(ArrDel15 = 0) / COUNT(*) FROM flights GROUP BY 1"),
}

# Question types the official ATCR tables do not publish, answered from the data.
UNCOVERED = {
    "on-time % by day of week (all 2025)": (
        "SELECT DayOfWeek, COUNT(*), ROUND(100.0 * SUM(Cancelled = 0 AND Diverted = 0 AND COALESCE(ArrDel15, 0) = 0)"
        " / COUNT(*), 2) FROM flights GROUP BY DayOfWeek ORDER BY DayOfWeek"),
    "on-time % by 500-mile distance band": (
        "SELECT (Distance / 500) * 500 AS band, COUNT(*), ROUND(100.0 * SUM(Cancelled = 0 AND Diverted = 0 AND "
        "COALESCE(ArrDel15, 0) = 0) / COUNT(*), 2) FROM flights GROUP BY band ORDER BY band"),
    "cancellation % by route, top 5 routes": (
        "SELECT Origin, Dest, COUNT(*), ROUND(100.0 * SUM(Cancelled) / COUNT(*), 2) FROM flights "
        "GROUP BY Origin, Dest ORDER BY COUNT(*) DESC LIMIT 5"),
    "departure on-time % by scheduled hour (Table 4 is per airport only)": (
        "SELECT CRSDepTime / 100 AS hour, COUNT(*), ROUND(100.0 * SUM(DepDelay < 15) / SUM(DepDelay IS NOT NULL), 2) "
        "FROM flights GROUP BY hour ORDER BY hour"),
    "cancellations by reason code": "SELECT CancellationCode, COUNT(*) FROM flights WHERE Cancelled = 1 GROUP BY 1",
}


def main():
    con = connect()
    size_mib = DB.stat().st_size / 2**20
    timings = {}
    for name, sql in TYPICAL.items():
        runs = [run_sql(sql, con=con)[2] for _ in range(3)]
        timings[name] = statistics.median(runs)
    med = statistics.median(timings.values())
    print(f"SQLite file {size_mib:.0f} MiB ({DB.stat().st_size / 1e9:.2f} GB); rows "
          f"{run_sql('SELECT COUNT(*) FROM flights', con=con)[0][0][0]:,}; columns "
          f"{len(run_sql('PRAGMA table_info(flights)', con=con)[0])}")
    for name, t in timings.items():
        print(f"  {t:6.2f}s  {name}")
    print(f"median of 10 typical queries: {med:.2f}s; max {max(timings.values()):.2f}s; timeout 20s")
    print("\nUNCOVERED QUESTION TYPES (answerable from the data; no official control)")
    unc = {}
    for name, sql in UNCOVERED.items():
        rows, cols, t = run_sql(sql, con=con)
        unc[name] = {"rows": len(rows), "seconds": t, "first_rows": rows[:3]}
        print(f"  {name}: {len(rows)} rows in {t:.2f}s; e.g. {rows[:2]}")
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "bench.json").write_text(json.dumps({
        "sqlite_bytes": DB.stat().st_size, "typical_query_median_s": med, "typical_query_max_s": max(timings.values()),
        "typical_queries": {n: {"sql": TYPICAL[n], "median_of_3_s": timings[n]} for n in TYPICAL},
        "uncovered": {n: {"sql": UNCOVERED[n], **v} for n, v in unc.items()}}, indent=1, default=str) + "\n")


if __name__ == "__main__":
    main()

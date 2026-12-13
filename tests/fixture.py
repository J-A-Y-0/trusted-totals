"""A small synthetic flights table with the real schema, and controls computed from it.

The controls come from reconcile.REFERENCE (the reference SQL) and are rounded the way the
ATCR prints them, so tests can check reference.py and gate.py against an independent path.
No real records: every row is generated from a fixed seed.
"""
import json
import random
import sqlite3
from datetime import date, timedelta

from load_sqlite import KEEP
from vocab import CARRIERS

AIRPORTS = ["ATL", "ORD", "DFW", "DEN", "LAX", "JFK", "LGA", "SEA", "LAS", "MCO", "SFO", "BOS", "DCA",
            "BOI", "SAV", "OKC"]
TOP_AIRPORTS = AIRPORTS[:13]  # these get Table 2A-style controls; BOI, SAV, OKC do not


def build_db(path, rows_per_day=24, seed=7):
    rnd = random.Random(seed)
    con = sqlite3.connect(path)
    cols = ", ".join(f'"{n}" {t}' for n, t in KEEP)
    con.execute(f"CREATE TABLE flights ({cols})")
    names = [n for n, _ in KEEP]
    day = date(2025, 1, 1)
    carriers = sorted(CARRIERS)
    batch = []
    while day.year == 2025:
        for _ in range(rows_per_day):
            o, d = rnd.sample(AIRPORTS, 2)
            carrier = rnd.choice(carriers)
            r = dict.fromkeys(names)
            r.update(FlightDate=day.isoformat(), DayOfWeek=day.isoweekday(), Reporting_Airline=carrier,
                     DOT_ID_Reporting_Airline=CARRIERS[carrier], Origin=o, Dest=d,
                     CRSDepTime=rnd.randrange(0, 24) * 100 + rnd.choice([0, 15, 30, 45]),
                     Flights=1, Distance=rnd.randrange(80, 3200), Cancelled=0, Diverted=0)
            u = rnd.random()
            if u < 0.04:
                r.update(Cancelled=1, CancellationCode=rnd.choice("ABCD"))
            elif u < 0.05:
                reached = rnd.random() < 0.5
                r.update(Diverted=1, DivReachedDest=int(reached), DivArrDelay=rnd.randrange(0, 60) if reached else None)
            else:
                dep = rnd.randrange(-10, 90)
                arr = dep + rnd.randrange(-15, 20)
                r.update(DepDelay=dep)
                if rnd.random() < 0.02:
                    r.update(ArrDelay=None, ArrDel15=None)  # operated, no recorded arrival delay
                else:
                    r.update(ArrDelay=arr, ArrDel15=int(arr >= 15))
                    if arr >= 15:
                        parts = [rnd.choice([0, 0, rnd.randrange(1, 40)]) for _ in range(5)]
                        if sum(parts) == 0:
                            parts[rnd.randrange(5)] = arr
                        r.update(CarrierDelay=parts[0], WeatherDelay=parts[1], NASDelay=parts[2],
                                 SecurityDelay=parts[3], LateAircraftDelay=parts[4])
                    else:
                        r.update(CarrierDelay=None, WeatherDelay=None, NASDelay=None, SecurityDelay=None,
                                 LateAircraftDelay=None)
            batch.append([r[n] for n in names])
        day += timedelta(days=1)
    con.executemany(f"INSERT INTO flights VALUES ({', '.join('?' for _ in names)})", batch)
    con.execute("CREATE INDEX ix_date ON flights (FlightDate)")
    con.commit()
    con.close()
    return len(batch)


def build_controls(db, path):
    from reconcile import CARRIER_METRICS, CARRIER_PCTS, CAUSES, REFERENCE, run_level_sql
    from runner import connect
    con = connect(db)
    values, _ = run_level_sql(REFERENCE, con)
    con.close()
    controls = []
    for (lvl, month, k, metric), v in sorted(values.items()):
        if lvl == "arrival_airport":
            if k not in TOP_AIRPORTS:
                continue
            scope = {"level": "arrival_airport", "Dest": k}
            unit, prec = ("percent", 0.1) if metric == "on_time_pct" else ("flights", 1)
        else:
            if metric not in CARRIER_METRICS and metric not in CARRIER_PCTS:
                continue
            scope = ({"level": "all"} if lvl == "all" else
                     {"level": "carrier", "name": k, "Reporting_Airline": k, "DOT_ID_Reporting_Airline": CARRIERS[k]})
            unit, prec = ("percent", 0.01) if metric.endswith("_pct") else ("flights", 1)
        if unit == "percent":
            printed = round(v, 2 if prec == 0.01 else 1)
        else:
            printed = int(round(v)) if metric in CAUSES else int(v)
        controls.append({"metric": metric, "scope": scope, "month": month, "value": printed, "unit": unit,
                         "displayed_precision": prec, "source": {"report": "fixture"}})
    with open(path, "w") as f:
        json.dump({"about": "synthetic fixture", "controls": controls}, f)
    return len(controls)

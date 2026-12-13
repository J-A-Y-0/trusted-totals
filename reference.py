"""Reference answers for any declared intent, from the validated reference SQL.

    from reference import load_questions, Reference
    ref = Reference()                      # opens _local/bts2025.sqlite read-only
    ref.values(intent, note)               # {key: value}, the correct answer
    ref.attribution(intent, note, values, compare)  # attribution variants that reproduce a wrong value

The per-flight expressions are imported from reconcile.py (ON_TIME and the apportioned
cause count), the ones that reproduce 3,778 of 3,780 published ATCR cells. One query per intent
returns per-month partial sums for every key; Python combines months, so a multi-month cause
percentage rounds each month's cause count before dividing (R6), as ATCR does.

Attribution: one variant per reference mutant that can explain a wrong answer (M1-M9),
the two reconciliation-only ablations (R2a, R6) and two of our own (R5op, R8op), named and mapped
to rule IDs in rules.py; then every pair of variants that touch different parts of the metric.
Pairs are tried only when no single variant reproduces the value. Variants only label wrong
answers in the scoring table; they never decide correctness.

Departure hour: CRSDepTime 2400 is hour 0 (the convention stated in the shared instructions).
"""
import hashlib
import itertools
import json
import math
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from reconcile import CAUSE_COL as RECONCILE_CAUSE_COL, MINUTES, ON_TIME, cause_count  # noqa: E402
from rules import VARIANT_RULE  # noqa: E402
from runner import DB, connect, run_sql  # noqa: E402
from vocab import (CAUSES, INTENT_FIELDS, PIPELINE_ONLY, TOTAL, canonical_intent, definition_dependent,  # noqa: E402
                   intent_error, months_between, note_groups, scope_parts, unit)

CACHE = HERE / "_local" / "reference_cache.json"
CACHE_VERSION = 4   # bump when partials_sql changes
SPLITS = {"diagnosis", "validation_time", "validation_semantic", "dev"}
CAUSE_COL = {c: RECONCILE_CAUSE_COL[c + "_delay"] for c in CAUSES}
OPERATED = "(Cancelled = 0 AND Diverted = 0)"
DEP_HOUR = "((CRSDepTime / 100) % 24)"


# ---------------------------------------------------------------- questions
def load_questions(path):
    """Read a questions/*.json file and check every item against the schema. Returns the list."""
    items = json.loads(Path(path).read_text())
    if not isinstance(items, list) or not items:
        raise ValueError(f"{path}: expected a non-empty list")
    seen = set()
    out = []
    for q in items:
        if not isinstance(q, dict):
            raise ValueError(f"{path}: item is not an object")
        missing = {"id", "family", "split", "text", "intent"} - set(q)
        extra = set(q) - {"id", "family", "split", "text", "intent", "note"}
        if missing or extra:
            raise ValueError(f"{path}: {q.get('id')}: fields missing {sorted(missing)} extra {sorted(extra)}")
        if q["id"] in seen:
            raise ValueError(f"{path}: duplicate id {q['id']}")
        seen.add(q["id"])
        if q["split"] not in SPLITS:
            raise ValueError(f"{path}: {q['id']}: unknown split {q['split']}")
        if not isinstance(q["text"], str) or not q["text"].strip():
            raise ValueError(f"{path}: {q['id']}: empty text")
        intent = canonical_intent(q["intent"])
        error = intent_error(intent)
        if error:
            raise ValueError(f"{path}: {q['id']}: intent {error}")
        if intent != {k: q["intent"][k] for k in INTENT_FIELDS}:
            raise ValueError(f"{path}: {q['id']}: intent is not in canonical form")
        note = q.get("note", "")
        if note and not note_groups(note):
            raise ValueError(f"{path}: {q['id']}: unsupported note")
        out.append({**q, "intent": intent, "note": note,
                    "definition_dependent": definition_dependent(q["id"]),
                    "scored": q["split"] != "dev" and intent["metric"] not in PIPELINE_ONLY})
    return out


# ---------------------------------------------------------------- reference computation
def _key_expr(intent, note):
    dim = intent["dimension"]
    if dim == "none":
        return f"'{TOTAL}'"
    if dim == "day_of_week":
        if note_groups(note):
            return ("CASE WHEN DayOfWeek IN (6, 7) THEN 'weekend' "
                    "WHEN DayOfWeek BETWEEN 1 AND 5 THEN 'weekday' END")
        return "CAST(DayOfWeek AS TEXT)"
    if dim == "distance_band_500mi":
        return "CAST((Distance / 500) * 500 AS TEXT)"
    if dim == "dep_hour":
        return f"CAST({DEP_HOUR} AS TEXT)"
    if dim == "cancellation_reason":
        return "CancellationCode"
    raise ValueError(dim)


def partials_sql(intent, note, airport_col="Dest"):
    """One grouped query: per key, month (and carrier) partial sums. Returns (sql, params).
    airport_col="Origin" gives the M8 variant (airport attributed by origin)."""
    parts = scope_parts(intent["scope"])
    where, params = ["FlightDate >= ?", "FlightDate < ?"], [intent["start"], intent["end"]]
    if "carrier" in parts:
        where.append("Reporting_Airline = ?")
        params.append(parts["carrier"])
    if "airport" in parts:
        where.append(f"{airport_col} = ?")
        params.append(parts["airport"])
    if "route" in parts:
        where += ["Origin = ?", "Dest = ?"]
        params += list(parts["route"])
    cols = [
        "COUNT(*) AS n",
        f"{ON_TIME} AS on_time",
        "SUM(Cancelled = 1) AS cancelled",
        "SUM(Diverted = 1) AS diverted",
        f"SUM{OPERATED} AS operated",
        "SUM(ArrDel15 = 0) AS on_time_strict",
        "SUM(Diverted = 1 AND DivReachedDest = 1 AND DivArrDelay < 15) AS div_on_time",
        "SUM(Cancelled = 0 AND COALESCE(DepDelay, 0) < 15) AS dep_on_time",
        "SUM(Cancelled = 0 AND Diverted = 0 AND COALESCE(ArrDelay, 0) <= 15) AS on_time_m2",
        "SUM(COALESCE(ArrDel15, 0) = 0) AS on_time_m3",
        "SUM(Cancelled = 1 AND COALESCE(ArrDel15, 0) = 0) AS cancelled_on_time_m3",
        "SUM(ArrDel15 = 1) AS late",
        "SUM(ArrDelay > 15) AS late_m2",
        "TOTAL(ArrDelay) AS arr_delay_sum",
        "COUNT(ArrDelay) AS arr_delay_n",
    ]
    for c, col in CAUSE_COL.items():
        cols.append(f"TOTAL({cause_count(col)[4:-1]}) AS frac_{c}")
        cols.append(f"SUM(ArrDel15 = 1 AND {col} > 0) AS whole_{c}")
        cols.append(f"SUM(ArrDelay > 15 AND {col} > 0) AS whole_m2_{c}")
        cols.append(f"TOTAL(CASE WHEN ArrDelay > 15 THEN {col} * 1.0 / NULLIF({MINUTES}, 0) END) AS frac_m2_{c}")
    sql = (f"SELECT {_key_expr(intent, note)} AS k, substr(FlightDate, 1, 7) AS month, "
           f"Reporting_Airline AS carrier,\n  " + ",\n  ".join(cols) +
           f"\nFROM flights\nWHERE {' AND '.join(where)}\nGROUP BY k, month, carrier")
    return sql, params


def round_half_up(x):
    # SQLite ROUND() rounds half away from zero; the reference used it (counts are >= 0).
    return math.floor(x + 0.5)


def _sum(rows, field):
    return sum(r[field] or 0 for r in rows)


def _months(rows):
    by = {}
    for r in rows:
        by.setdefault(r["month"], []).append(r)
    return by


ON_TIME_METRICS = ("on_time_count", "on_time_pct", "airport_on_time_pct")


def _metric(metric, rows, flags=frozenset()):
    """Combine partial rows (all months, all carriers of one key) into the metric value.
    flags: attribution variants (rules.VARIANT_RULE names) applied together; empty = the reference."""
    n = _sum(rows, "n")
    if n == 0:
        return None
    if metric in ("flights_reported",):
        return float(n)
    if metric == "airport_arrivals":
        if "M9" in flags:
            return float(n - _sum(rows, "cancelled"))
        return float(_sum(rows, "operated") if "R8op" in flags else n)
    if metric in ON_TIME_METRICS:
        num = _sum(rows, "on_time")
        if "M2" in flags:
            num = _sum(rows, "on_time_m2")
        elif "M3" in flags:
            num = _sum(rows, "on_time_m3")
        elif "M4" in flags:
            num = _sum(rows, "on_time") + _sum(rows, "div_on_time")
        elif "R2a" in flags:
            num = _sum(rows, "on_time_strict")
        if metric == "on_time_count":
            return float(num)
        den = n
        if "M1" in flags:
            den = _sum(rows, "operated")
        elif "M9" in flags:
            den = n - _sum(rows, "cancelled")
            if "M3" in flags:
                num -= _sum(rows, "cancelled_on_time_m3")
        return 100.0 * num / den if den else None
    if metric in ("cancelled_count", "diverted_count"):
        return float(_sum(rows, metric.split("_")[0]))
    if metric in ("cancelled_pct", "diverted_pct"):
        return 100.0 * _sum(rows, metric.split("_")[0]) / n
    if metric.startswith("cause_count:"):
        c = metric.split(":")[1]
        if "M5" in flags:
            return float(_sum(rows, f"whole_m2_{c}" if "M2" in flags else f"whole_{c}"))
        return float(_sum(rows, f"frac_m2_{c}" if "M2" in flags else f"frac_{c}"))
    if metric.startswith("cause_pct:"):
        c = metric.split(":")[1]
        frac = f"frac_m2_{c}" if "M2" in flags else f"frac_{c}"
        if "M5" in flags:
            num = _sum(rows, f"whole_m2_{c}" if "M2" in flags else f"whole_{c}")
        elif "R6" in flags:
            num = _sum(rows, frac)
        else:
            num = sum(round_half_up(_sum(m, frac)) for m in _months(rows).values())
        den = n
        if "M6" in flags:
            den = _sum(rows, "late_m2" if "M2" in flags else "late")
        elif "R5op" in flags:
            den = _sum(rows, "operated")
        return 100.0 * num / den if den else None
    if metric == "dep_on_time_pct":
        return 100.0 * _sum(rows, "dep_on_time") / n
    if metric == "avg_arrival_delay_min":
        k = _sum(rows, "arr_delay_n")
        return _sum(rows, "arr_delay_sum") / k if k else None
    raise ValueError(metric)


def _carrier_mean(metric, rows, flags=frozenset()):
    """M7: unweighted mean of per-carrier rates over the same period."""
    by = {}
    for r in rows:
        by.setdefault(r["carrier"], []).append(r)
    vals = [v for v in (_metric(metric, rs, flags) for rs in by.values()) if v is not None]
    return sum(vals) / len(vals) if vals else None


def variant_slots(intent):
    """{slot: [variant, ...]} of the variants that apply to this intent. Two variants in the same slot
    replace the same part of the computation, so pairs combine only variants from different slots."""
    metric, parts = intent["metric"], scope_parts(intent["scope"])
    airport, rate = "airport" in parts, unit(metric) == "percent"
    slots = {}
    if metric in ON_TIME_METRICS:
        slots["numerator"] = ["M2", "M3", "M4", "R2a"]
        if metric != "on_time_count":
            slots["denominator"] = ["M1"] + (["M9"] if airport else [])
    if metric == "airport_arrivals":
        slots["denominator"] = ["M9", "R8op"]
    if metric.startswith("cause_count:"):
        slots["cause"] = ["M5"]
        slots["threshold"] = ["M2"]
    if metric.startswith("cause_pct:"):
        slots["cause"] = ["M5", "R6"]
        slots["threshold"] = ["M2"]
        slots["cause_denominator"] = ["M6", "R5op"]
    if rate and intent["scope"] == "all" and metric not in ("dep_on_time_pct",):
        slots["aggregation"] = ["M7"]
    if airport:
        slots["airport"] = ["M8"]
    return slots


def variant_sets(intent, pairs=False):
    """Single variants, or (pairs=True) every two-variant combination across slots, as frozensets."""
    slots = variant_slots(intent)
    if not pairs:
        return [frozenset([v]) for vs in slots.values() for v in vs]
    out = []
    for (_s1, a), (_s2, b) in itertools.combinations(slots.items(), 2):
        out += [frozenset([x, y]) for x in a for y in b]
    return out


def variant_name(flags):
    return "+".join(name for name in VARIANT_RULE if name in flags)


def combine(intent, rows, flags=frozenset()):
    """Partial rows -> {key: value} for the intent's grain (months) and dimension (members)."""
    metric = intent["metric"]
    groups = {}
    for r in rows:
        if r["k"] is None or r["k"] == "":
            continue
        key = r["k"]
        if intent["grain"] == "month":
            key = r["month"] if intent["dimension"] == "none" else f"{r['month']}|{r['k']}"
        groups.setdefault(key, []).append(r)
    out = {}
    rest = frozenset(flags) - {"M7", "M8"}
    for key, rs in groups.items():
        v = _carrier_mean(metric, rs, rest) if "M7" in flags else _metric(metric, rs, rest)
        if v is not None:
            out[key] = v
    if metric == "cancelled_count" and intent["dimension"] == "cancellation_reason":
        out = {k: v for k, v in out.items() if v}
    return out


def db_fingerprint(db):
    st = Path(db).stat()
    return f"{st.st_size}:{int(st.st_mtime)}"


def intent_digest(intent, note):
    blob = json.dumps({"intent": intent, "weekpart": note_groups(note)}, sort_keys=True)
    return hashlib.sha256(blob.encode()).hexdigest()[:16]


class Reference:
    def __init__(self, db=DB, cache=CACHE):
        self.db = Path(db)
        self.cache_path = Path(cache) if cache else None
        self.fingerprint = db_fingerprint(self.db)
        self._con = None
        self._cache = {}
        if self.cache_path and self.cache_path.exists():
            data = json.loads(self.cache_path.read_text())
            if data.get("db") == self.fingerprint and data.get("version") == CACHE_VERSION:
                self._cache = data["entries"]

    @property
    def con(self):
        if self._con is None:
            self._con = connect(self.db)
        return self._con

    def _rows(self, intent, note, airport_col="Dest"):
        key = intent_digest(intent, note) + ("" if airport_col == "Dest" else ":" + airport_col)
        if key not in self._cache:
            sql, params = partials_sql(intent, note, airport_col)
            rows, cols, _ = run_sql(sql, params, timeout=120, con=self.con)
            self._cache[key] = [dict(zip(cols, r)) for r in rows]
            self._save()
        return self._cache[key]

    def _save(self):
        if self.cache_path:
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.cache_path.with_suffix(".tmp")
            tmp.write_text(json.dumps({"db": self.fingerprint, "version": CACHE_VERSION, "entries": self._cache}))
            tmp.replace(self.cache_path)

    def values(self, intent, note=""):
        intent = canonical_intent(intent)
        if intent_error(intent):
            raise ValueError(f"invalid intent: {intent_error(intent)}")
        return combine(intent, self._rows(intent, note))

    def variant_values(self, intent, note, flags):
        intent = canonical_intent(intent)
        rows = self._rows(intent, note, "Origin" if "M8" in flags else "Dest")
        return combine(intent, rows, flags)

    def variants(self, intent, note="", pairs=False):
        """{variant name: values} for the single variants (or the pairs) that apply to the intent."""
        return {variant_name(f): self.variant_values(intent, note, f) for f in variant_sets(
            canonical_intent(intent), pairs)}

    def attribution(self, intent, note, values, compare):
        """Variant names whose values reproduce `values` (and differ from the correct answer): the
        single variants first; the pairs only when no single variant matches."""
        correct = self.values(intent, note)
        for pairs in (False, True):
            hits = [name for name, alt in self.variants(intent, note, pairs).items()
                    if alt and not compare(alt, correct) and compare(values, alt)]
            if hits:
                return hits
        return []


def months_in(intent):
    return len(months_between(intent["start"], intent["end"]))


def main():
    """Print the reference answer for every question in the given files (aggregates only)."""
    ref = Reference()
    for path in sys.argv[1:] or [HERE / "questions" / "dev.json", HERE / "questions" / "heldout.json"]:
        for q in load_questions(path):
            vals = ref.values(q["intent"], q["note"])
            shown = ", ".join(f"{k}={v:.4f}" for k, v in sorted(vals.items())[:6])
            print(f"{q['id']:7} {q['intent']['metric']:24} {q['intent']['scope']:22} {len(vals):3} keys  {shown}")


if __name__ == "__main__":
    main()

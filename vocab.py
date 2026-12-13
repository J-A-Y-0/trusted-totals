"""Declaration vocabulary shared by the prompts, the gate, the reference and the scorer.

An answer is one JSON object:
    {"intent": {...}, "sql": "...", "abstain": bool, "ambiguity_reason": ""}
The intent has the same six fields as the question set (questions/README.md):
    metric, scope, start, end (exclusive), grain (period | month), dimension.
The SQL returns either one scalar or two columns (k, value); `answer_values` turns the rows
into a {key: value} dict with canonical keys, so two answers and a reference compare key by key.
"""
import math
import re
from datetime import date

CAUSES = ("carrier", "weather", "nas", "security", "late_aircraft")
METRICS = {
    "flights_reported": "count",
    "on_time_count": "count",
    "on_time_pct": "percent",
    "cancelled_count": "count",
    "cancelled_pct": "percent",
    "diverted_count": "count",
    "diverted_pct": "percent",
    **{f"cause_count:{c}": "apportioned_count" for c in CAUSES},
    **{f"cause_pct:{c}": "percent" for c in CAUSES},
    "airport_arrivals": "count",
    "airport_on_time_pct": "percent",
    # Development-only metrics with no published definition; never used in a scored result.
    "dep_on_time_pct": "percent",
    "avg_arrival_delay_min": "minutes",
}
PIPELINE_ONLY = {"dep_on_time_pct", "avg_arrival_delay_min"}
AIRPORT_METRICS = {"airport_arrivals", "airport_on_time_pct"}
DIMENSIONS = ("none", "day_of_week", "distance_band_500mi", "dep_hour", "cancellation_reason")
GRAINS = ("period", "month")
INTENT_FIELDS = ("metric", "scope", "start", "end", "grain", "dimension")
WINDOW = ("2025-01-01", "2026-01-01")
TOTAL = "total"
WEEKPART = {"weekday", "weekend"}
CANCEL_CODES = {"A", "B", "C", "D"}
DEFINITION_DEPENDENT_FAMILIES = {"C17", "C20", "U12"}


def definition_dependent(question_id):
    return question_id.partition("-")[0] in DEFINITION_DEPENDENT_FAMILIES


def count_metric(metric):
    return unit(metric) in ("count", "apportioned_count")

# The 14 reporting carriers of 2025 (code -> DOT carrier ID), as in controls.json (a test checks).
# Kept literal so that modules importing vocab, such as diagnose.py, never read controls.json.
CARRIERS = {"AA": 19805, "AS": 19930, "B6": 20409, "DL": 19790, "F9": 20436, "G4": 20368, "HA": 19690,
            "MQ": 20398, "NK": 20416, "OH": 20397, "OO": 20304, "UA": 19977, "WN": 19393, "YX": 20452}
DOT_TO_CODE = {str(v): k for k, v in CARRIERS.items()}

AIRPORT = re.compile(r"[A-Z]{3}")


def unit(metric):
    return METRICS[metric]


def months_between(start, end):
    """Calendar months in [start, end), as 'YYYY-MM'; empty if either bound is not a month start."""
    a, b = date.fromisoformat(start), date.fromisoformat(end)
    if a.day != 1 or b.day != 1:
        return []
    out = []
    while a < b:
        out.append(a.isoformat()[:7])
        a = date(a.year + (a.month == 12), a.month % 12 + 1, 1)
    return out


def normalize_scope(scope):
    """Upper-case codes and map a DOT carrier ID to its carrier code. Returns None if malformed."""
    if not isinstance(scope, str):
        return None
    s = scope.strip()
    if s.lower() == "all":
        return "all"
    parts = s.split("+")
    out = []
    for part in parts:
        kind, _, code = part.partition(":")
        kind, code = kind.strip().lower(), code.strip().upper()
        if kind == "carrier":
            code = DOT_TO_CODE.get(code, code)
            if code not in CARRIERS:
                return None
        elif kind == "airport":
            if not AIRPORT.fullmatch(code):
                return None
        elif kind == "route":
            o, _, d = code.partition("-")
            if not (AIRPORT.fullmatch(o) and AIRPORT.fullmatch(d)):
                return None
        else:
            return None
        out.append(f"{kind}:{code}")
    kinds = [p.split(":")[0] for p in out]
    if len(out) == 2 and kinds != ["carrier", "airport"]:
        return None
    if len(out) > 2:
        return None
    return "+".join(out)


def scope_parts(scope):
    """{'carrier': 'DL', 'airport': 'ATL', 'route': ('SEA', 'SFO')} for a normalized scope."""
    out = {}
    if scope == "all":
        return out
    for part in scope.split("+"):
        kind, _, code = part.partition(":")
        out[kind] = tuple(code.split("-")) if kind == "route" else code
    return out


def canonical_intent(intent):
    """Normalize case, scope aliases and a one-month 'month' series to 'period'. None if malformed."""
    if not isinstance(intent, dict) or set(intent) != set(INTENT_FIELDS):
        return None
    if not all(isinstance(intent[f], str) for f in INTENT_FIELDS):
        return None
    out = {f: intent[f].strip() for f in INTENT_FIELDS}
    out["metric"] = out["metric"].lower()
    out["grain"] = out["grain"].lower()
    out["dimension"] = out["dimension"].lower()
    scope = normalize_scope(out["scope"])
    if scope is None:
        return None
    out["scope"] = scope
    try:
        if out["grain"] == "month" and len(months_between(out["start"], out["end"])) == 1:
            out["grain"] = "period"
    except ValueError:
        pass
    return out


def intent_error(intent):
    """None if the (canonical) intent is well formed and inside the vocabulary, else a reason code."""
    if intent is None:
        return "intent_fields"
    if intent["metric"] not in METRICS:
        return "metric"
    if intent["grain"] not in GRAINS:
        return "grain"
    if intent["dimension"] not in DIMENSIONS:
        return "dimension"
    try:
        months = months_between(intent["start"], intent["end"])
    except ValueError:
        return "date"
    if not months or not (WINDOW[0] <= intent["start"] < intent["end"] <= WINDOW[1]):
        return "period"
    parts = scope_parts(intent["scope"])
    airport_metric = intent["metric"] in AIRPORT_METRICS
    if airport_metric != ("airport" in parts):
        return "scope"
    if "route" in parts and airport_metric:
        return "scope"
    if intent["dimension"] == "cancellation_reason" and intent["metric"] != "cancelled_count":
        return "dimension"
    return None


def note_groups(note):
    """The question set's only note asks for weekday (Mon-Fri) vs weekend (Sat-Sun) grouped rates."""
    return bool(note) and "weekend" in note.lower()


# ---------------------------------------------------------------- result rows -> values
def _number(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        return None
    return float(v)


def _member(dimension, raw):
    if raw is None:
        return None
    text = str(raw).strip()
    if dimension == "day_of_week":
        if text.lower() in WEEKPART:
            return text.lower()
        m = re.fullmatch(r"([1-79])(?:\.0+)?", text)
        return m.group(1) if m else None
    if dimension in ("distance_band_500mi", "dep_hour"):
        m = re.match(r"\s*(\d+)(?:\.0+)?", text)
        if not m:
            return None
        n = int(m.group(1))
        if dimension == "distance_band_500mi":
            return str(n) if n % 500 == 0 else None
        return str(n) if 0 <= n < 24 else None
    if dimension == "cancellation_reason":
        return text.upper() if text.upper() in CANCEL_CODES else None
    return None


def _month(raw):
    m = re.match(r"(\d{4}-\d{2})", str(raw).strip()) if raw is not None else None
    return m.group(1) if m else None


def answer_values(intent, rows):
    """Rows from the answer's SQL -> ({key: float}, None) or (None, failure reason)."""
    if not rows:
        return None, "empty_result"
    dim, grain = intent["dimension"], intent["grain"]
    if dim == "none" and grain == "period":
        if len(rows) != 1 or len(rows[0]) not in (1, 2):
            return None, "result_shape"
        v = _number(rows[0][-1])
        return ({TOTAL: v}, None) if v is not None else (None, "null_or_nonnumeric")
    values = {}
    for row in rows:
        if len(row) == 2:
            raw, v = row
            month = member = None
            if grain == "month" and dim != "none":
                text = str(raw)
                month, _, rest = text.partition("|")
                month, member = _month(month), _member(dim, rest)
            elif grain == "month":
                month = _month(raw)
            else:
                member = _member(dim, raw)
        elif len(row) == 3 and grain == "month" and dim != "none":
            month, member, v = _month(row[0]), _member(dim, row[1]), row[2]
        else:
            return None, "result_shape"
        key = "|".join(x for x in (month, member) if x is not None)
        if (grain == "month" and month is None) or (dim != "none" and member is None):
            return None, "key_format"
        if key in values:
            return None, "duplicate_key"
        v = _number(v)
        if v is None:
            return None, "null_or_nonnumeric"
        values[key] = v
    return values, None


def expected_keys(intent):
    """Keys the answer must cover when they are known in advance (None when set by the data)."""
    if intent["dimension"] != "none":
        return None
    if intent["grain"] == "period":
        return {TOTAL}
    return set(months_between(intent["start"], intent["end"]))


def range_error(intent, values):
    u = unit(intent["metric"])
    for v in values.values():
        if u == "percent" and not 0 <= v <= 100:
            return "percent_range"
        if u == "count" and (v < 0 or v != int(v)):
            return "count_range"
        if u == "apportioned_count" and v < 0:
            return "count_range"
    return None


# ---------------------------------------------------------------- comparison (reference displayed-precision rule)
PERCENT_PRECISION = 0.01   # ATCR Table 7A prints percentages to 0.01


def exact_tolerance(metric, months=1):
    """Half a displayed unit: counts equal, apportioned counts within 0.5 per month, percents 0.005."""
    u = unit(metric)
    if u == "percent":
        return 0.5 * PERCENT_PRECISION + 1e-9
    if u == "apportioned_count":
        return 0.5 * months + 1e-9
    if u == "minutes":
        return 0.005 + 1e-9
    return 0.0


def same_values(a, b, metric, months=1, rel=None, pp=None):
    """Compare at the display tolerance or a tier. An omitted count key represents zero."""
    if a is None or b is None or (not count_metric(metric) and a.keys() != b.keys()):
        return False
    tol = exact_tolerance(metric, months)
    for k in a.keys() | b.keys():
        actual, expected = a.get(k, 0), b.get(k, 0)
        d = abs(actual - expected)
        if d <= tol:
            continue
        if rel is not None and d <= rel * abs(expected):
            continue
        if pp is not None and unit(metric) == "percent" and d <= pp:
            continue
        return False
    return True


def answer_schema():
    """Structured-output schema for the answer (strict: every field required, no extras)."""
    string = {"type": "string"}

    def obj(props):
        return {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}

    return obj({
        "intent": obj({
            "metric": {**string, "enum": sorted(METRICS)},
            "scope": string,
            "start": string,
            "end": string,
            "grain": {**string, "enum": list(GRAINS)},
            "dimension": {**string, "enum": list(DIMENSIONS)},
        }),
        "sql": string,
        "abstain": {"type": "boolean"},
        "ambiguity_reason": string,
    })

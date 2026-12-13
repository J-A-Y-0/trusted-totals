"""Reconciliation gate: match a declared intent and its values to the official ATCR control totals.

    from gate import Registry, Tiers
    reg = Registry.load()                             # controls.json
    reg.resolve(intent)    -> ({key: (official, tolerance)}, reason) or (None, reason)
    reg.decide(intent, values, Tiers(rel=0.01))  -> Decision(action, reason)

Actions: "show" (every key matches its control), "hold" (some key does not), "unchecked"
(no control resolves: a dimension, route or carrier-at-airport slice, or an unpublished metric).

Exact match is the displayed-precision rule (reconcile.exact_tol): plain counts equal,
apportioned delay-cause counts within 0.5, percentages within half the printed unit (0.005 for
Table 7A, 0.05 for Table 2A). Tolerance tiers widen that rule for offline sweeps: `rel` accepts
|d| <= rel * |official| and `pp` accepts percentage values within pp points, exactly as
reconcile.passes does. Tiers are a parameter; the live default is exact.

Multi-month periods resolve from monthly controls as data/gate.py does: additive counts roll up
(tolerances add), carrier and national percentages are derived from the rolled-up counts (the
cause counts as printed, i.e. already rounded per month), and airport on-time percentages are
the arrival-weighted mean of the printed monthly rates, which stays within the printed half-unit.
"""
import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from vocab import canonical_intent, count_metric, intent_error, months_between, scope_parts, TOTAL  # noqa: E402

CONTROLS = HERE / "controls.json"
CAUSE_METRIC = {"carrier": "carrier_delay", "weather": "weather_delay", "nas": "nas_delay",
                "security": "security_delay", "late_aircraft": "late_aircraft_delay"}
# question-vocabulary metric -> (control metric, numerator count for multi-month derivation)
METRIC_MAP = {
    "flights_reported": ("total_records", None),
    "on_time_count": ("on_time", None),
    "on_time_pct": ("on_time_pct", "on_time"),
    "cancelled_count": ("cancelled", None),
    "cancelled_pct": ("cancelled_pct", "cancelled"),
    "diverted_count": ("diverted", None),
    "diverted_pct": ("diverted_pct", "diverted"),
    **{f"cause_count:{c}": (m, None) for c, m in CAUSE_METRIC.items()},
    **{f"cause_pct:{c}": (m + "_pct", m) for c, m in CAUSE_METRIC.items()},
    "airport_arrivals": ("arrivals", None),
    "airport_on_time_pct": ("on_time_pct", None),
}
APPORTIONED = set(CAUSE_METRIC.values())


@dataclass(frozen=True)
class Decision:
    action: str
    reason: str


@dataclass(frozen=True)
class Tiers:
    rel: float = None
    pp: float = None

    def label(self):
        if self.rel is not None:
            return f"rel {self.rel:g}"
        if self.pp is not None:
            return f"pp {self.pp:g}"
        return "exact"


EXACT = Tiers()
SWEEP = (EXACT, Tiers(rel=0.001), Tiers(rel=0.005), Tiers(rel=0.01), Tiers(rel=0.02),
         Tiers(pp=0.1), Tiers(pp=0.5), Tiers(pp=1.0), Tiers(pp=2.0))


def exact_tol(control):
    """The reference rule for one printed cell."""
    if control["unit"] == "percent":
        return 0.5 * control["displayed_precision"] + 1e-9
    return 0.5 if control["metric"] in APPORTIONED else 0.0


def passes(official, tol, value, percent, tiers=EXACT):
    d = abs(value - official)
    if d <= tol:
        return True
    if tiers.rel is not None:
        return d <= tiers.rel * abs(official)
    if tiers.pp is not None:
        return percent and d <= tiers.pp
    return False


class Registry:
    def __init__(self, payload):
        self.records = {}
        for c in payload["controls"]:
            s = c["scope"]
            code = s.get("Reporting_Airline") or s.get("Dest") or "ALL"
            key = (s["level"], c["month"], code, c["metric"])
            if key in self.records or type(c["value"]) not in (int, float) or not math.isfinite(c["value"]):
                raise ValueError(f"duplicate or invalid control {key}")
            self.records[key] = c

    @classmethod
    def load(cls, path=CONTROLS):
        return cls(json.loads(Path(path).read_text()))

    def official_values(self, intent):
        """Public view used by diagnose packs: {key: official value} or None (no tolerances, no sources)."""
        control, _ = self.resolve(intent)
        return None if control is None else {k: v for k, (v, _t) in control.items()}

    @staticmethod
    def _level(intent):
        parts = scope_parts(intent["scope"])
        if intent["scope"] == "all":
            return "all", "ALL"
        if set(parts) == {"carrier"}:
            return "carrier", parts["carrier"]
        if set(parts) == {"airport"}:
            return "arrival_airport", parts["airport"]
        return None, None

    def _cell(self, level, month, code, metric):
        return self.records.get((level, month, code, metric))

    def _month(self, level, code, month, metric):
        target, _ = METRIC_MAP[metric]
        c = self._cell(level, month, code, target)
        if c is None:
            return None, "control_unavailable"
        return (float(c["value"]), exact_tol(c)), "exact"

    def _period(self, level, code, months, metric):
        if len(months) == 1:
            return self._month(level, code, months[0], metric)
        target, numerator = METRIC_MAP[metric]
        if level == "arrival_airport" and target == "on_time_pct":
            num = den = 0.0
            for m in months:
                p, a = self._cell(level, m, code, "on_time_pct"), self._cell(level, m, code, "arrivals")
                if p is None or a is None:
                    return None, "control_unavailable"
                num += p["value"] * a["value"]
                den += a["value"]
            return (num / den, 0.5 * p["displayed_precision"] + 1e-9), "derived_weighted"
        if numerator is None:  # additive count
            total = tol = 0.0
            for m in months:
                c = self._cell(level, m, code, target)
                if c is None:
                    return None, "control_unavailable"
                total += c["value"]
                tol += exact_tol(c)
            return (total, tol + 1e-9 if tol else 0.0), "rollup"
        num = den = 0.0
        for m in months:
            n, d = self._cell(level, m, code, numerator), self._cell(level, m, code, "total_records")
            if n is None or d is None:
                return None, "control_unavailable"
            num += n["value"]
            den += d["value"]
        return (100.0 * num / den, 0.005 + 1e-9), "derived"

    def resolve(self, intent):
        intent = canonical_intent(intent)
        error = intent_error(intent)
        if error:
            return None, "intent_" + error
        if intent["metric"] not in METRIC_MAP:
            return None, "metric_not_published"
        if intent["dimension"] != "none":
            return None, "dimension_not_published"
        level, code = self._level(intent)
        if level is None:
            return None, "scope_not_published"
        months = months_between(intent["start"], intent["end"])
        if intent["grain"] == "period":
            cell, reason = self._period(level, code, months, intent["metric"])
            return ({TOTAL: cell}, reason) if cell else (None, reason)
        out = {}
        for m in months:
            cell, reason = self._month(level, code, m, intent["metric"])
            if cell is None:
                return None, reason
            out[m] = cell
        return out, "monthly"

    def decide(self, intent, values, tiers=EXACT):
        control, reason = self.resolve(intent)
        if control is None:
            return Decision("unchecked", reason)
        if values is None or (values.keys() != control.keys()
                              and not (count_metric(intent["metric"]) and values.keys() <= control.keys())):
            return Decision("hold", "key_mismatch")
        percent = intent["metric"].endswith("_pct")
        if all(passes(official, tol, values.get(k, 0), percent, tiers) for k, (official, tol) in control.items()):
            return Decision("show", reason)
        return Decision("hold", "reconciliation_mismatch")

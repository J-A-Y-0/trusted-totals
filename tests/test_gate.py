import json

import pytest

from gate import CONTROLS, EXACT, Registry, Tiers
from vocab import CARRIERS


@pytest.fixture(scope="module")
def reg():
    return Registry.load()


def intent(metric="on_time_pct", scope="all", start="2025-02-01", end="2025-03-01", grain="period", dimension="none"):
    return dict(metric=metric, scope=scope, start=start, end=end, grain=grain, dimension=dimension)


def control(metric, level, month, code=None):
    for c in json.loads(CONTROLS.read_text())["controls"]:
        s = c["scope"]
        if c["metric"] == metric and s["level"] == level and c["month"] == month and \
                (code is None or code in (s.get("Reporting_Airline"), s.get("Dest"))):
            return c
    raise KeyError(metric)


def test_carrier_literal_matches_controls():
    seen = {(c["scope"]["Reporting_Airline"], c["scope"]["DOT_ID_Reporting_Airline"])
            for c in json.loads(CONTROLS.read_text())["controls"] if c["scope"]["level"] == "carrier"}
    assert seen == set(CARRIERS.items())


def test_exact_match_uses_displayed_precision(reg):
    official = control("on_time_pct", "all", "2025-02")["value"]
    i = intent()
    assert reg.decide(i, {"total": official + 0.0049}).action == "show"
    assert reg.decide(i, {"total": official + 0.006}) == reg.decide(i, {"total": official - 0.006})
    assert reg.decide(i, {"total": official + 0.006}).action == "hold"
    airport = control("on_time_pct", "arrival_airport", "2025-01", "ORD")["value"]  # Table 2A: 0.1
    ia = intent("airport_on_time_pct", "airport:ORD", "2025-01-01", "2025-02-01")
    assert reg.decide(ia, {"total": airport + 0.049}).action == "show"
    assert reg.decide(ia, {"total": airport + 0.051}).action == "hold"


def test_counts_equal_and_cause_counts_half_flight(reg):
    n = control("cancelled", "carrier", "2025-01", "B6")["value"]
    i = intent("cancelled_count", "carrier:B6", "2025-01-01", "2025-02-01")
    assert reg.decide(i, {"total": n}).action == "show"
    assert reg.decide(i, {"total": n + 1}).action == "hold"
    w = control("weather_delay", "all", "2025-01")["value"]
    iw = intent("cause_count:weather", "all", "2025-01-01", "2025-02-01")
    assert reg.decide(iw, {"total": w + 0.49}).action == "show"
    assert reg.decide(iw, {"total": w + 0.51}).action == "hold"


def test_dot_id_scope_resolves_like_code(reg):
    a = reg.resolve(intent(scope="carrier:DL"))
    b = reg.resolve(intent(scope=f"carrier:{CARRIERS['DL']}"))
    assert a == b and a[0] is not None


def test_tolerance_tiers_are_a_parameter(reg):
    official = control("on_time_pct", "all", "2025-02")["value"]
    i, v = intent(), {"total": official + 0.3}
    assert reg.decide(i, v).action == "hold"
    assert reg.decide(i, v, Tiers(pp=0.5)).action == "show"
    assert reg.decide(i, v, Tiers(pp=0.1)).action == "hold"
    assert reg.decide(i, v, Tiers(rel=0.005)).action == "show"
    n = control("total_records", "all", "2025-02")["value"]
    ic = intent("flights_reported")
    assert reg.decide(ic, {"total": n * 1.004}, Tiers(rel=0.005)).action == "show"
    assert reg.decide(ic, {"total": n + 5}, Tiers(pp=2.0)).action == "hold"  # pp tiers apply to percentages only
    assert EXACT.label() == "exact"


def test_unchecked_when_no_control(reg):
    assert reg.decide(intent(dimension="day_of_week"), {"1": 80.0}).reason == "dimension_not_published"
    assert reg.decide(intent(scope="route:SEA-SFO"), {"total": 1.0}).reason == "scope_not_published"
    assert reg.decide(intent("airport_arrivals", "carrier:DL+airport:ATL"), {"total": 1.0}).reason == \
        "scope_not_published"
    assert reg.decide(intent("airport_on_time_pct", "airport:BOI"), {"total": 1.0}).reason == "control_unavailable"
    assert reg.decide(intent("dep_on_time_pct"), {"total": 1.0}).reason == "metric_not_published"
    assert reg.decide(intent(scope="region:East"), {"total": 1.0}).action == "unchecked"
    assert all(reg.decide(i, {"total": 1}).action == "unchecked" for i in (
        intent(start="2024-12-01"), intent(end="2025-02-15"), intent(metric="revenue")))


def test_multi_month_rollup_and_derivation(reg):
    months = ["2025-07", "2025-08", "2025-09"]
    i = intent("flights_reported", "carrier:WN", "2025-07-01", "2025-10-01")
    total = sum(control("total_records", "carrier", m, "WN")["value"] for m in months)
    assert reg.resolve(i) == ({"total": (total, 0.0)}, "rollup")
    i_pct = intent("on_time_pct", "carrier:WN", "2025-07-01", "2025-10-01")
    on = sum(control("on_time", "carrier", m, "WN")["value"] for m in months)
    (value, tol), reason = reg.resolve(i_pct)[0]["total"], reg.resolve(i_pct)[1]
    assert reason == "derived" and value == pytest.approx(100 * on / total)
    ia = intent("airport_on_time_pct", "airport:ATL", "2025-07-01", "2025-10-01")
    (wv, wt), reason = reg.resolve(ia)[0]["total"], reg.resolve(ia)[1]
    assert reason == "derived_weighted" and wt == pytest.approx(0.05)
    iw = intent("cause_count:weather", "all", "2025-07-01", "2025-10-01")
    assert reg.resolve(iw)[0]["total"][1] == pytest.approx(1.5)


def test_monthly_series_keys(reg):
    i = intent("airport_arrivals", "airport:ATL", "2025-10-01", "2026-01-01", grain="month")
    control_values, reason = reg.resolve(i)
    assert reason == "monthly" and set(control_values) == {"2025-10", "2025-11", "2025-12"}
    good = {k: v for k, (v, _) in control_values.items()}
    assert reg.decide(i, good).action == "show"
    assert reg.decide(i, {"total": sum(good.values())}).reason == "key_mismatch"


def test_official_values_have_no_internals(reg):
    out = reg.official_values(intent())
    assert set(out) == {"total"} and isinstance(out["total"], float)

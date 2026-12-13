import pytest

from vocab import (answer_schema, answer_values, canonical_intent, expected_keys, intent_error, range_error,
                   same_values)


def i(**kw):
    base = dict(metric="on_time_pct", scope="all", start="2025-03-01", end="2025-04-01", grain="period",
                dimension="none")
    return {**base, **kw}


def test_canonical_intent():
    assert canonical_intent(i(scope="carrier:19790"))["scope"] == "carrier:DL"
    assert canonical_intent(i(scope=" Carrier:dl+AIRPORT:atl ", metric="airport_arrivals"))["scope"] == \
        "carrier:DL+airport:ATL"
    assert canonical_intent(i(grain="month"))["grain"] == "period"  # one month is one period
    assert canonical_intent(i(grain="month", end="2025-05-01"))["grain"] == "month"
    assert canonical_intent(i(scope="carrier:ZZ")) is None
    assert canonical_intent(i(scope="airport:ATL+carrier:DL")) is None
    assert canonical_intent({"metric": "x"}) is None
    assert canonical_intent({**i(), "unit": "pct"}) is None


@pytest.mark.parametrize("kw, err", [
    (dict(metric="revenue"), "metric"), (dict(grain="week"), "grain"), (dict(dimension="route"), "dimension"),
    (dict(start="2024-12-01"), "period"), (dict(end="2025-03-15"), "period"), (dict(start="March"), "date"),
    (dict(scope="airport:ATL"), "scope"), (dict(metric="airport_arrivals"), "scope"),
    (dict(metric="airport_arrivals", scope="route:SEA-SFO"), "scope"),
    (dict(dimension="cancellation_reason"), "dimension"),
])
def test_intent_errors(kw, err):
    assert intent_error(canonical_intent(i(**kw))) == err


def test_answer_values_shapes():
    assert answer_values(i(), [(81.2,)]) == ({"total": 81.2}, None)
    assert answer_values(i(), [("March", 81.2)]) == ({"total": 81.2}, None)
    assert answer_values(i(), [(1, 2)] * 2)[1] == "result_shape"
    assert answer_values(i(), [])[1] == "empty_result"
    assert answer_values(i(), [(None,)])[1] == "null_or_nonnumeric"
    m = canonical_intent(i(grain="month", end="2025-05-01"))
    assert answer_values(m, [("2025-03", 1), ("2025-04-01", 2)]) == ({"2025-03": 1.0, "2025-04": 2.0}, None)
    assert answer_values(m, [("2025-03", 1), ("2025-03", 2)])[1] == "duplicate_key"
    d = i(dimension="day_of_week")
    assert answer_values(d, [(1, 80.0), ("7", 70.0), (3.0, 75.0)])[0] == {"1": 80.0, "7": 70.0, "3": 75.0}
    assert answer_values(d, [("Weekend", 70.0), ("weekday", 80.0)])[0] == {"weekend": 70.0, "weekday": 80.0}
    assert answer_values(d, [("Monday", 80.0)])[1] == "key_format"
    assert answer_values(d, [(9, 80.0)])[0] == {"9": 80.0}
    b = i(dimension="distance_band_500mi")
    assert answer_values(b, [(0, 1.0), ("500-999", 2.0)])[0] == {"0": 1.0, "500": 2.0}
    assert answer_values(b, [(250, 1.0)])[1] == "key_format"
    c = i(metric="cancelled_count", dimension="cancellation_reason")
    assert answer_values(c, [("a", 3), ("B", 4)])[0] == {"A": 3.0, "B": 4.0}
    md = canonical_intent(i(grain="month", end="2025-05-01", dimension="dep_hour"))
    assert answer_values(md, [("2025-03|9", 1.0), ("2025-04", 10, 2.0)])[0] == {"2025-03|9": 1.0, "2025-04|10": 2.0}
    assert answer_values(md, [("2025-03|24", 1.0)])[1] == "key_format"


def test_expected_keys_and_ranges():
    assert expected_keys(i()) == {"total"}
    assert expected_keys(canonical_intent(i(grain="month", end="2025-06-01"))) == {"2025-03", "2025-04", "2025-05"}
    assert expected_keys(i(dimension="dep_hour")) is None
    assert range_error(i(), {"total": 101.0}) == "percent_range"
    assert range_error(i(metric="flights_reported"), {"total": 2.5}) == "count_range"
    assert range_error(i(metric="cause_count:nas"), {"total": 2.5}) is None


def test_same_values_tolerances():
    assert same_values({"total": 80.004}, {"total": 80.0}, "on_time_pct")
    assert not same_values({"total": 80.006}, {"total": 80.0}, "on_time_pct")
    assert same_values({"total": 80.3}, {"total": 80.0}, "on_time_pct", pp=0.5)
    assert not same_values({"total": 101}, {"total": 100}, "flights_reported")
    assert same_values({"total": 101.4}, {"total": 100}, "cause_count:weather", months=3)
    assert not same_values({"a": 1}, {"b": 1}, "flights_reported")
    assert same_values({"A": 2}, {"A": 2, "B": 0}, "cancelled_count")
    assert not same_values({"A": 2}, {"A": 2, "B": 0}, "cancelled_pct")


def test_schema_is_strict():
    s = answer_schema()
    assert s["additionalProperties"] is False and set(s["required"]) == {"intent", "sql", "abstain",
                                                                         "ambiguity_reason"}
    assert set(s["properties"]["intent"]["required"]) == {"metric", "scope", "start", "end", "grain", "dimension"}

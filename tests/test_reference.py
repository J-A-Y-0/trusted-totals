import json
import sqlite3

import pytest

from reconcile import MUTANTS, run_level_sql
from conftest import REAL, real_db
from gate import Registry
from load_sqlite import KEEP
from reference import Reference, load_questions
from rules import label
from vocab import same_values


def test_loader_reads_the_question_set(questions):
    dev, heldout = questions["dev"], questions["heldout"]
    assert len(dev) == 24 and len(heldout) == 96
    assert {q["split"] for q in heldout} == {"diagnosis", "validation_time", "validation_semantic"}
    assert not any(q["scored"] for q in dev)
    assert all(q["scored"] for q in heldout)
    notes = [q for q in heldout if q["note"]]
    assert len(notes) == 3 and all(q["intent"]["dimension"] == "day_of_week" for q in notes)
    assert all(q["note"] in q["text"] for q in notes)
    assert {q["id"] for q in heldout if q["definition_dependent"]} == {
        f"{family}-{n}" for family in ("C17", "C20", "U12") for n in range(1, 4)}
    assert any(q["intent"]["scope"] == "carrier:DL+airport:ATL" for q in heldout)


@pytest.mark.parametrize("bad, message", [
    ({"text": None}, "empty text"),
    ({"split": "test"}, "unknown split"),
    ({"intent": {"metric": "on_time_pct", "scope": "region:East", "start": "2025-01-01", "end": "2025-02-01",
                 "grain": "period", "dimension": "none"}}, "intent"),
    ({"intent": {"metric": "on_time_pct", "scope": "carrier:dl", "start": "2025-01-01", "end": "2025-02-01",
                 "grain": "period", "dimension": "none"}}, "canonical"),
    ({"extra": 1}, "extra"),
    ({"note": "rates by quarter"}, "note"),
])
def test_loader_rejects_malformed_items(tmp_path, bad, message):
    item = json.loads((REAL / "questions" / "dev.json").read_text())[1]
    item.update(bad)
    path = tmp_path / "q.json"
    path.write_text(json.dumps([item]))
    with pytest.raises(ValueError, match=message):
        load_questions(path)


def test_loader_rejects_duplicate_ids(tmp_path):
    item = json.loads((REAL / "questions" / "dev.json").read_text())[0]
    path = tmp_path / "q.json"
    path.write_text(json.dumps([item, item]))
    with pytest.raises(ValueError, match="duplicate"):
        load_questions(path)


def test_reference_matches_independent_reference_controls_on_fixture(fixture_db, questions):
    # Fixture controls come from reconcile.REFERENCE; reference.py combines partial sums itself.
    ref = Reference(fixture_db["db"], None)
    reg = Registry.load(fixture_db["controls"])
    actions = []
    for q in questions["heldout"] + questions["dev"]:
        d = reg.decide(q["intent"], ref.values(q["intent"], q["note"]))
        actions.append(d.action)
        assert d.action != "hold", q["id"]
    assert actions.count("show") == 60 + 18


def tiny_db(path, rows):
    names = [n for n, _ in KEEP]
    con = sqlite3.connect(path)
    con.execute(f"CREATE TABLE flights ({', '.join(names)})")
    for r in rows:
        full = dict.fromkeys(names)
        full.update(FlightDate="2025-03-03", DayOfWeek=1, Reporting_Airline="DL", Origin="SEA", Dest="ATL",
                    Cancelled=0, Diverted=0, Distance=700, CRSDepTime=905)
        full.update(r)
        con.execute(f"INSERT INTO flights VALUES ({', '.join('?' for _ in names)})", [full[n] for n in names])
    con.commit()
    con.close()
    return path


def i(metric, scope="all", dimension="none", start="2025-03-01", end="2025-04-01", grain="period"):
    return dict(metric=metric, scope=scope, start=start, end=end, grain=grain, dimension=dimension)


def test_confirmed_rules_on_hand_built_rows(tmp_path):
    rows = [
        {"ArrDel15": 0},                                              # on time
        {"ArrDel15": None, "CRSDepTime": 2400},                        # missing delay on an operated flight (R2a)
        {"ArrDel15": 1, "CarrierDelay": 30, "WeatherDelay": 10, "NASDelay": 0, "SecurityDelay": 0,
         "LateAircraftDelay": 0},                                     # late: 0.75 carrier, 0.25 weather
        {"ArrDel15": 1, "CarrierDelay": 10, "WeatherDelay": 10, "NASDelay": 0, "SecurityDelay": 0,
         "LateAircraftDelay": 0},                                     # late: 0.5 carrier, 0.5 weather
        {"Cancelled": 1, "CancellationCode": "B", "Dest": "ORD"},     # never on time, in denominator
        {"Diverted": 1, "DivReachedDest": 1, "DivArrDelay": 5, "DayOfWeek": 6},  # never on time (R3)
    ]
    ref = Reference(tiny_db(tmp_path / "t.sqlite", rows), None)
    assert ref.values(i("on_time_pct")) == {"total": pytest.approx(100 * 2 / 6)}
    assert ref.values(i("on_time_count")) == {"total": 2.0}
    assert ref.values(i("cause_count:carrier")) == {"total": pytest.approx(1.25)}
    # monthly cause count rounded before dividing: ROUND(1.25) = 1; ROUND(0.75) = 1 (half away from zero below)
    assert ref.values(i("cause_pct:carrier")) == {"total": pytest.approx(100 * 1 / 6)}
    assert ref.values(i("cause_pct:weather")) == {"total": pytest.approx(100 * 1 / 6)}
    assert ref.values(i("airport_arrivals", "airport:ATL")) == {"total": 5.0}  # cancelled one went to ORD
    assert ref.values(i("cancelled_count", dimension="cancellation_reason")) == {"B": 1.0}
    assert ref.values(i("on_time_pct", dimension="day_of_week"), "weekday vs weekend") == \
        {"weekday": pytest.approx(40.0), "weekend": 0.0}
    assert ref.values(i("flights_reported", dimension="distance_band_500mi")) == {"500": 6.0}
    assert ref.values(i("flights_reported", dimension="dep_hour")) == {"9": 5.0, "0": 1.0}
    variants = ref.variants(i("on_time_pct"))
    assert variants["M1"] == {"total": pytest.approx(100 * 2 / 4)}   # cancelled/diverted left out
    assert variants["M4"] == {"total": pytest.approx(100 * 3 / 6)}   # diverted-but-arrived counted
    assert variants["R2a"] == {"total": pytest.approx(100 * 1 / 6)}  # missing delay counted late
    assert variants["M7"] == {"total": pytest.approx(100 * 2 / 6)}   # one carrier: mean equals pooled


def test_round_half_up_like_sqlite(tmp_path):
    rows = [{"ArrDel15": 1, "CarrierDelay": 10, "WeatherDelay": 10, "NASDelay": 0, "SecurityDelay": 0,
             "LateAircraftDelay": 0}, {"ArrDel15": 0}]
    ref = Reference(tiny_db(tmp_path / "h.sqlite", rows), None)
    assert ref.values(i("cause_pct:carrier")) == {"total": pytest.approx(50.0)}  # ROUND(0.5) = 1


def test_attribution_names_the_dropped_rule(tmp_path):
    rows = [{"ArrDel15": 0}, {"ArrDel15": 0}, {"ArrDel15": 1, "CarrierDelay": 20, "WeatherDelay": 0, "NASDelay": 0,
                                               "SecurityDelay": 0, "LateAircraftDelay": 0}, {"Cancelled": 1}]
    ref = Reference(tiny_db(tmp_path / "a.sqlite", rows), None)
    intent = i("on_time_pct")
    compare = lambda x, y: same_values(x, y, "on_time_pct")  # noqa: E731
    assert ref.attribution(intent, "", {"total": 100 * 2 / 3}, compare) == ["M1"]
    assert ref.attribution(intent, "", {"total": 12.0}, compare) == []


def test_single_variants_match_reference_and_the_pair_reproduces_joint_errors(fixture_db):
    ref = Reference(fixture_db["db"], None)
    cases = {
        "M1": ("all", "ALL", "on_time_pct", i("on_time_pct")),
        "M2": ("all", "ALL", "on_time_pct", i("on_time_pct")),
        "M3": ("all", "ALL", "on_time_pct", i("on_time_pct")),
        "M4": ("all", "ALL", "on_time_pct", i("on_time_pct")),
        "M5": ("all", "ALL", "carrier_delay", i("cause_count:carrier")),
        "M6": ("all", "ALL", "carrier_delay_pct", i("cause_pct:carrier")),
        "M7": ("all", "ALL", "on_time_pct", i("on_time_pct")),
        "M8": ("arrival_airport", "ATL", "arrivals", i("airport_arrivals", "airport:ATL")),
        "M9": ("arrival_airport", "ATL", "arrivals", i("airport_arrivals", "airport:ATL")),
    }
    for name, queries in MUTANTS.items():
        mutant = name.split()[0]
        level, key, metric, intent = cases[mutant]
        reference_values, _ = run_level_sql({level: queries[level]}, ref.con)
        assert ref.variants(intent)[mutant]["total"] == pytest.approx(reference_values[(level, "2025-03", key, metric)]), mutant
    intent = i("cause_pct:carrier")
    pair = ref.variants(intent, pairs=True)["M5+M6"]
    hits = ref.attribution(intent, "", pair, lambda a, b: same_values(a, b, intent["metric"]))
    assert label(hits) == "R4+R5"


@pytest.mark.skipif(not real_db().is_file(), reason="BTS SQLite not built (_local/bts2025.sqlite)")
def test_reference_matches_official_controls_on_real_data(questions, tmp_path):
    ref, reg = Reference(real_db(), tmp_path / "reference_cache.json"), Registry.load()
    for q in questions["heldout"]:
        d = reg.decide(q["intent"], ref.values(q["intent"], q["note"]))
        assert d.action == ("show" if q["id"].startswith("C") else "unchecked"), q["id"]


def test_offline_transcription_checkpoint():
    result = json.loads((REAL / "results" / "uncovered_truth.json").read_text())
    assert result["in_live_registry"] is False and result["departure_hour_2400_rows"] == 1
    assert len(result["transcribed"]["table5"]) == 5 and len(result["transcribed"]["table2a"]) == 9
    assert len(result["check"]) == 17 and all(r["match"] for r in result["check"])

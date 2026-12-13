import csv
import json

import pytest

import run
import diagnose
from grading_packets import packets
from conftest import REAL
from scoring import CSV_FIELDS, POLICIES

PLAN = json.loads((REAL / "run_plan.json").read_text())
ANSWERS = [r for r in PLAN["steps"] if r["type"] == "answers" and r.get("condition") != "rule_update"]
RULE_UPDATES = [r for r in PLAN["steps"] if r.get("condition") == "rule_update"]
DIAG = [r for r in PLAN["steps"] if r["type"] == "diagnose"]


@pytest.fixture(scope="module")
def mock_all(fixture_db, tmp_path_factory):
    base = tmp_path_factory.mktemp("mockrun")
    args = ["--mock", "--all", "--sweep", "--db", str(fixture_db["db"]), "--controls", str(fixture_db["controls"]),
            "--base", str(base), "--reference-cache", str(base / "cache.json")]
    return base, args


def test_every_condition_and_arm_runs_end_to_end(mock_all, capsys):
    base, args = mock_all
    assert run.main(args) == 0
    out = capsys.readouterr().out
    assert {r["condition"] for r in ANSWERS} == {"c1", "c2", "c2_cfr", "c3", "c1_sentences", "arm_b", "arm_c"}
    for r in ANSWERS:
        assert f"== {r['name']}" in out
        d = base / "runs" / r["name"]
        rows = list(csv.DictReader(open(d / "scores.csv")))
        n = 24 if r["split"] == "dev" else 76 if r.get("splits") else 96
        assert len(rows) == 2 * n
        assert set(rows[0]) == set(CSV_FIELDS)
        assert {row["model_id"] for row in rows} == set(PLAN["pairs"][r["pair"]])
        assert all(row[p] in ("correct_delivered", "wrong_delivered", "abstained", "held") for row in rows
                   for p in POLICIES)
        items = json.loads((d / "diagnosis_items.json").read_text())["items"]
        assert all(i["question_id"].endswith("-1") for i in items)  # diagnosis split only
        if items:
            assert set(items[0]) == {"question_id", "family", "question", "answers",
                                     "close_flagged", "disagree", "basic_failure"}
            assert set(items[0]["answers"][0]) == {"sql", "value", "declaration", "error", "official"}
    assert "tolerance sweep" in out and "spend so far" in out
    for d in DIAG:  # every diagnoser step and repeat ran (static/negative have no items, so no top-1)
        for k in range(1, d["repeats"] + 1):
            assert f"== {d['name']} r{k}" in out
    for r in RULE_UPDATES:
        d = base / "runs" / r["name"]
        rows = list(csv.DictReader(open(d / "scores.csv")))
        assert len(rows) == 2 * 76
        assert {row["split"] for row in rows} == set(PLAN["validation_splits"])
        assert (d / "prompt.md").read_text().startswith(
            run.load_prompt(r["base_condition"]) + "\n\n# Additional reporting rules")
    repeat = base / "runs" / "small-c1-repeat" / "meta.json"
    original = base / "runs" / "small-c1-heldout" / "meta.json"
    assert json.loads(repeat.read_text())["prefix_sha256"] == json.loads(original.read_text())["prefix_sha256"]
    assert "Validation: small-c1-heldout -> small-c1-repeat" in out
    assert out.count("including C17/C20/U12") and out.count("excluding C17/C20/U12")
    assert "STOP after stage" not in out  # the mock ignores stop_after


def test_tables_reflect_the_mock_behaviours(mock_all):
    base, _ = mock_all
    rows = {r["name"]: list(csv.DictReader(open(base / "runs" / r["name"] / "scores.csv"))) for r in ANSWERS}
    c1 = rows["small-c1-heldout"]
    assert any(r["rule_attribution"] == "R2" for r in c1)          # M1 drops the reference denominator rule
    assert not any(r["rule_attribution"] == "R2" for r in rows["small-c3-heldout"])
    assert any(r["rule_attribution"] == "declaration" and r["value_correct"] == "True" for r in c1)
    assert any(r["semantic_bypass"] == "True" for r in rows["small-armb-heldout"])
    assert any(r["repair_transition"] == "technical_failure->correct" for r in c1)
    assert any(r["failure_category"] == "auth_denied" for r in rows["small-armc-heldout"])
    assert not any(r["failure_category"] == "auth_denied" for r in rows["small-armb-heldout"])
    for name, rs in rows.items():
        wrong = {p: sum(r[p] == "wrong_delivered" for r in rs) for p in POLICIES}
        assert wrong["agreement_close"] <= wrong["agreement"] <= wrong["basic"], name
        assert wrong["close_only"] <= wrong["basic"], name


def test_scoring_table_holds_no_response_text(mock_all):
    base, _ = mock_all
    text = (base / "runs" / "small-c1-heldout" / "scores.csv").read_text()
    assert "SELECT" not in text and "abstention" not in text and "{" not in text
    blind, key = packets(base)
    assert blind and {c["id"] for c in blind} == set(key)
    assert all(set(c) == {"id", "rule", "check"} for c in blind)
    assert {v["mode"] for v in key.values()} >= {"reconcile", "ablate", "disagree"}


def test_replay_rescoring_needs_no_requests(mock_all, capsys):
    base, args = mock_all
    before = json.loads((base / "request_costs.json").read_text())["entries"]
    first = (base / "runs" / "mid-c3-heldout" / "scores.csv").read_text()
    assert run.main([a for a in args if a != "--mock"] + ["--replay"]) == 0
    after = json.loads((base / "request_costs.json").read_text())["entries"]
    assert len(after) == len(before)
    assert (base / "runs" / "mid-c3-heldout" / "scores.csv").read_text() == first
    assert "REPLAY" in capsys.readouterr().out


def test_paid_runs_refuse_without_manifest(fixture_db, tmp_path):
    with pytest.raises(SystemExit, match="manifest|--spend"):
        run.main(["--run", "mid-c1-dev", "--db", str(fixture_db["db"]), "--base", str(tmp_path)])


def test_diagnosis_attaches_controls_to_each_declaration(questions, fixture_db):
    question = questions["heldout"][0]
    assert question["split"] == "diagnosis"
    intent = question["intent"]
    different = {**intent, "scope": "carrier:DL"}
    candidate = {"error": None, "abstained": False, "sql": "SELECT 1", "values": {"total": 1}}
    answers = {"a": {question["id"]: {"final": dict(candidate, intent=intent)}},
               "b": {question["id"]: {"final": dict(candidate, intent=different)}}}
    registry = run.Registry.load(fixture_db["controls"])
    packed = run.diagnosis_items({"name": "test", "condition": "c1"}, [question], answers, registry)
    a, b = packed["items"][0]["answers"]
    assert a["official"] == registry.official_values(intent)
    assert b["official"] == registry.official_values(different) and a["official"] != b["official"]
    assert packed["items"][0]["close_flagged"]
    prompt = diagnose.build_pack("reconcile", "c1", packed)["prompt"]
    assert '"scope": "carrier:DL"' in prompt and prompt.count("Official published value for this declared") == 2


def test_all_stops_after_development_and_skips_optional_steps():
    required = [r for r in PLAN["steps"] if not r.get("optional")]
    assert PLAN["stop_after"] == ["development"] and required[0]["stage"] == "development"
    assert [r["name"] for r in required if r["stage"] == "development"] == ["mid-c1-dev"]
    assert {r["name"] for r in PLAN["steps"] if r.get("optional")} == {"mid-rule-update-c1"}
    assert len(DIAG) == 9 and all(d["repeats"] == 2 for d in DIAG)
    assert list(dict.fromkeys(r["stage"] for r in PLAN["steps"])) == [
        "development", "prompt-comparison", "baseline-repeat", "reporting-views", "diagnoser", "rule-update", "mid", "mid-rule-update"]
    assert [r["condition"] for r in required if r["stage"] == "mid"] == ["c1", "c2", "c3"]
    assert all(r["splits"] == ["validation_time", "validation_semantic"] and r["pair"] == "small"
               for r in RULE_UPDATES if not r.get("optional"))


def test_replay_all_stops_after_development_until_told_to_continue(mock_all, capsys):
    base, args = mock_all
    plain = [a for a in args if a not in ("--mock", "--sweep")] + ["--replay"]
    assert run.main(plain) == 0
    out = capsys.readouterr().out
    assert "== mid-c1-dev" in out and "STOP after stage development" in out and "== small-c1-heldout" not in out
    assert run.main(plain + ["--past-stop", "development"]) == 0
    out = capsys.readouterr().out
    assert "STOP after stage" not in out and "== small-rule-update-c1" in out and "== mid-c2-heldout" in out
    assert "Validation" not in out and "152 validation answers not shown" in out

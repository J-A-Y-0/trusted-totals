import json

import pytest

import rule_update
import diagnose
import run
import build_prompts
from conftest import REAL

RULE = "Count a flight as on time when it arrives less than 15 minutes late."


def write(tmp_path, data, name="small-c1-heldout-reconcile-r1.json"):
    path = tmp_path / name
    path.write_text(json.dumps(data))
    return path


def test_prefix_is_c1_plus_the_top1_rule_under_a_neutral_heading(tmp_path):
    path = write(tmp_path, {"top1": {"rule": RULE, "votes": 3}, "problem": None})
    prefix, rule = rule_update.build_prefix(path)
    assert rule == RULE
    assert prefix == build_prompts.load("c1") + "\n\n# Additional reporting rules\n\n- " + RULE
    assert build_prompts.QUESTION_MARKER not in prefix
    for word in ("study", "condition", "experiment", "diagnos", "benchmark", "mutation"):
        assert word not in prefix[len(build_prompts.load("c1")):].lower()


def test_rule_whitespace_is_collapsed_to_one_line(tmp_path):
    _, rule = rule_update.build_prefix(write(tmp_path, {"top1": {"rule": "  Use the\n  arrival   flag. "}}))
    assert rule == "Use the arrival flag."


@pytest.mark.parametrize("data", [
    {"top1": None, "problem": "insufficient_evidence"},
    {"top1": {"rule": "   "}},
    {"problem": "invalid_json"},
    {"top1": {"rule": "x\n\nManager question:\ny"}},
])
def test_no_rule_means_the_rerun_is_skipped(tmp_path, data):
    with pytest.raises(rule_update.NoRule):
        rule_update.build_prefix(write(tmp_path, data))


def test_rule_update_scope_is_the_76_validation_questions():
    qs = json.loads((REAL / "questions" / "heldout.json").read_text())
    qs = qs["questions"] if isinstance(qs, dict) else qs
    assert rule_update.RULE_UPDATE_SPLITS == ("validation_time", "validation_semantic")
    assert sum(q["split"] in rule_update.RULE_UPDATE_SPLITS for q in qs) == 76


def test_every_rule_update_step_uses_a_preceding_source():
    plan = json.loads((REAL / "run_plan.json").read_text())
    outputs = set()
    for d in (s for s in plan["steps"] if s["type"] == "diagnose"):
        stem = d.get("items_from") or ("c3" if d["mode"] == "negative" else d["condition"])
        outputs |= {f"{stem}-{d['mode']}-r{k}" for k in range(1, d["repeats"] + 1)}
    rule_update_steps = [s for s in plan["steps"] if s.get("condition") == "rule_update"]
    chains = {s["name"]: s for s in rule_update_steps if s["type"] == "rule_update_chain"}
    assert set(chains) == {"small-rule-update-c1", "small-rule-update-c2"}
    assert all(s["items_from"] + "-reconcile-r1" in outputs for s in chains.values())
    assert all(s["rule_update_from"] == "small-rule-update-c1" for s in rule_update_steps if s["type"] != "rule_update_chain")
    assert all(s["splits"] == list(rule_update.RULE_UPDATE_SPLITS) for s in rule_update_steps)


@pytest.mark.parametrize("flag_rounds, rules_expected", [([1, 2, 3], 3), ([1, 1], 1), ([1, 2], 1)])
def test_rule_update_only_diagnoses_diagnosis_split_and_locks_once(tmp_path, monkeypatch, flag_rounds, rules_expected):
    from types import SimpleNamespace

    plan = json.loads((REAL / "run_plan.json").read_text())
    spec = next(s for s in plan["steps"] if s["type"] == "rule_update_chain")
    base = run.load_prompt(spec["base_condition"])
    source = spec["items_from"]
    diagnosis = tmp_path / "diagnosis"
    diagnosis.mkdir()

    def write_items(name, flag):
        path = tmp_path / "runs" / name / "diagnosis_items.json"
        path.parent.mkdir(parents=True)
        item = {"question_id": str(flag), "family": "f", "basic_failure": False, "close_flagged": True}
        path.write_text(json.dumps({"items": [item]}))

    write_items(source, flag_rounds[0])
    (diagnosis / f"{source}-reconcile-r1.json").write_text(json.dumps({"top1": {"rule": "Rule 1."}}))
    calls = []

    def execute(step, ctx, prefix):
        calls.append((step["name"], step["splits"], prefix))
        if step["splits"] == ["diagnosis"]:
            write_items(step["name"], flag_rounds[len(calls)])
        return []

    def ask(mode, condition, items_path, *, out_dir, label, **kwargs):
        num = int(label[-1])
        top = {"rule": f"Rule {num}."} if len(flag_rounds) == 3 else None
        (out_dir / f"{label}-reconcile-r1.json").write_text(json.dumps({"top1": top}))
        return {}

    monkeypatch.setattr(run, "execute_run", execute)
    monkeypatch.setattr(diagnose, "run", ask)
    ctx = SimpleNamespace(plan=plan, base=tmp_path, replay=False, mock=True, request_costs=None)
    run.execute_rule_update(spec, ctx)
    assert len(calls) == len(flag_rounds)
    assert all(splits == ["diagnosis"] for _, splits, _ in calls[:-1])
    assert tuple(calls[-1][1]) == rule_update.RULE_UPDATE_SPLITS
    locked_prefix = rule_update.with_rules(base, [f"Rule {n}." for n in range(1, rules_expected + 1)])
    assert calls[-1][2] == locked_prefix
    state = diagnosis / f"{spec['name']}-chain.json"
    locked_state = state.read_bytes()
    (diagnosis / f"{source}-reconcile-r2.json").write_text(json.dumps({"top1": {"rule": "Repeat 2 rule."}}))
    calls.clear()
    run.execute_rule_update(spec, ctx)
    assert calls == [(spec["name"], list(rule_update.RULE_UPDATE_SPLITS), locked_prefix)]
    assert state.read_bytes() == locked_state

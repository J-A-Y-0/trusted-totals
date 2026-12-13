
import json

import pytest

from analyze import (COHORTS, HERE, candidate_marks, detection, mutation_analysis, paired_counts,
                     policy_counts, read_json, study_summary, summary_markdown)
from grading_packets import main as packet_cli


@pytest.fixture(scope="module")
def summary():
    return study_summary(HERE)


def test_policy_keeps_unchecked_within_delivered():
    rows = [{"basic": "wrong_delivered", "basic_value_correct": True, "basic_unchecked": True},
            {"basic": "abstained", "basic_value_correct": None, "basic_unchecked": False},
            {"basic": "held", "basic_value_correct": None, "basic_unchecked": False}]
    assert policy_counts(rows, "basic", "strict") == {
        "correct_delivered": 0, "wrong_delivered": 1, "held": 1, "abstained": 1, "unchecked": 1}
    assert policy_counts(rows, "basic", "value only") == {
        "correct_delivered": 1, "wrong_delivered": 0, "held": 1, "abstained": 1, "unchecked": 1}


def test_exact_paired_comparison_matches_question_keys():
    before = dict.fromkeys("abcde", False)
    after = dict.fromkeys("edcba", True)
    assert paired_counts(before, after) == {
        "n": 5, "incorrect_to_correct": 5, "correct_to_incorrect": 0,
        "exact_mcnemar_p_descriptive": 0.0625}
    assert paired_counts(before, before)["exact_mcnemar_p_descriptive"] == 1
    with pytest.raises(ValueError, match="same questions"):
        paired_counts(before, dict.fromkeys("abcdx", True))


def test_mutation_pp_preserves_exact_for_count_cells():
    mutants = mutation_analysis(read_json(HERE / "results" / "mutation.json"))
    m4 = next(d for k, d in mutants.items() if k.startswith("M4 "))
    pp = m4["tiers"]["pp 1"]
    assert pp["of_affected"]["count"] == 15
    assert pp["of_affected"]["n"] == 37
    assert pp["of_exact_detectable"]["n"] == 19
    assert pp["percentage_cells_only"]["of_affected"]["count"] == 0
    assert pp["percentage_cells_only"]["of_exact_detectable"]["n"] == 4
    with pytest.raises(ValueError, match="nonmonotonic"):
        detection(11, 12, 10)


def test_diagnosis_detailed_marks_override_broad_grade():
    grade = {"grade": "Match", "rule_ids": ["R7", "R8"],
             "grades": [{"rule_id": "R7", "grade": "Match"},
                        {"rule_id": "R8", "grade": "Partial"}]}
    assert candidate_marks(grade) == {"R7": "Match", "R8": "Partial"}


def test_repeat_two_packet_leaves_repeat_one_packet_and_key_intact(tmp_path, monkeypatch):
    diagnosis = tmp_path / "diagnosis"
    diagnosis.mkdir()
    run = tmp_path / "runs" / "small-c1-heldout"
    run.mkdir(parents=True)
    (run / "diagnosis_attribution.json").write_text('{"sample":["R1"]}')
    for repeat in (1, 2):
        receipt = {"mode": "reconcile", "condition": "c1", "repeat": repeat, "items_used": ["sample"],
                   "candidates": [{"rule": f"Candidate {repeat}", "check": "Compare totals."}]}
        (diagnosis / f"{run.name}-reconcile-r{repeat}.json").write_text(json.dumps(receipt))
    monkeypatch.setattr("sys.argv", ["grading_packets.py", "--base", str(tmp_path)])
    packet_cli()
    originals = {path: path.read_bytes() for path in tmp_path.glob("grading-*.json")}
    monkeypatch.setattr("sys.argv", ["grading_packets.py", "--base", str(tmp_path), "--repeat", "2"])
    packet_cli()
    assert len(originals) == 2
    assert all(path.read_bytes() == content for path, content in originals.items())
    candidate, = read_json(tmp_path / "grading-packet-r2.json")
    assert candidate == {"id": "Candidate-101", "rule": "Candidate 2", "check": "Compare totals."}
    key = read_json(tmp_path / "grading-map-r2.json")
    assert key[candidate["id"]]["repeat"] == 2


def test_study_agreement_and_replay_denominators(summary):
    q1 = summary["q1"]["small-c1-heldout"][COHORTS[0]]["heldout"]["pair_agreement"]
    assert q1["n"] == 96
    assert q1["counts"]["agreement_on_wrong"] == 40
    assert len(q1["agreed_wrong"]) == 40
    assert q1["counts"]["same_wrong_values_literal"] == 39
    assert q1["counts"]["joint_basic_disagreed"] == 12
    reduced = summary["q1"]["mid-c1-heldout"][COHORTS[1]]["heldout"]["pair_agreement"]
    assert reduced["agreement_on_wrong_per_question"]["count"] == 0
    assert reduced["n"] == 87
    q2 = summary["q2"]["observed_replay"]["small-c1-heldout"][COHORTS[0]]["strict"]
    assert q2["exact"]["agreement_close"]["released_unchecked"] == 22
    assert q2["tiers"]["exact"]["agreement_close"]["wrong_held"] == 58
    assert q2["tiers"]["rel 0.02"]["agreement_close"]["wrong_held"] == 34
    assert summary["q2"]["cause_pp_sweep_audit_exploratory"]["small-c1-heldout"]["pp 1"][
        "agreement_close"]["wrong_delivered"] == 4


def test_q5_repeat_has_two_separate_validation_splits(summary):
    q5 = summary["q5"]
    repeat = q5["small-c1-repeat"]
    assert repeat["noise_floor"]
    assert set(repeat["cohorts"][COHORTS[0]]) == {"validation_time", "validation_semantic"}
    time = repeat["cohorts"][COHORTS[0]]["validation_time"]["gpt-6-luna"]
    semantic = repeat["cohorts"][COHORTS[0]]["validation_semantic"]["gpt-6-luna"]
    assert (time["flips"]["strict"]["count"], time["flips"]["strict"]["n"]) == (1, 40)
    assert (semantic["flips"]["strict"]["count"], semantic["flips"]["strict"]["n"]) == (6, 36)
    rule_update = q5["small-rule-update-c1"]["cohorts"][COHORTS[0]]["validation_semantic"]["gpt-6-luna"]
    assert rule_update["correct_to_wrong"] == 1 and rule_update["correct_delivered_rose"]
    reduced = q5["small-rule-update-c1"]["cohorts"][COHORTS[1]]["validation_semantic"]["gpt-6-luna"]
    assert reduced["correct_to_wrong"] == 0 and reduced["flips"]["strict"]["n"] == 33


def test_diagnosis_grades_and_arm_c_audit(summary):
    diagnosis = summary["diagnosis"]
    for grader in ("grader_A", "grader_B", "resolved"):
        assert [name for name, d in diagnosis["scores"].items() if d[grader]["top1_match"]] == [
            "small-c1-heldout-reconcile-r1.json"]
        assert diagnosis["scores"]["small-c1-heldout-negative-r1.json"][grader]["negative_control_no_invented"]
    c2 = diagnosis["scores"]["small-c2-heldout-static-r1.json"]["resolved"]
    assert (1, "R12") in c2["matches_outside_source_rules_exploratory"]
    assert (3, "R2") in c2["matches_outside_source_rules_exploratory"]
    assert not c2["top3_match"]
    assert all(name.endswith("-r1.json") for name in diagnosis["scores"])
    assert diagnosis["repeat_2"]["status"] == "Separate candidate grades"
    assert diagnosis["rule_update_chains"]["mid-rule-update-c1"]["rules"] == diagnosis["rule_update_chains"]["small-rule-update-c1"]["rules"]
    audit = summary["q6"]["haiku_arm_c_sql_exploratory"]["flights_reported"]
    assert (audit["asked"], audit["wrong"], audit["operated_filter"], audit["operated_sum"]) == (9, 8, 6, 2)
    assert "no items for this mode" in summary_markdown(summary)

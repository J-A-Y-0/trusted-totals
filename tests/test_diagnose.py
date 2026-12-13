import ast
import json
import sys
from types import SimpleNamespace

import pytest

import diagnose
import providers
import run
from conftest import REAL
from request_costs import RequestCosts
from reference import partials_sql

C3_RULES = [l[2:] for l in (REAL / "prompts" / "c3_rules.md").read_text().splitlines() if l.startswith("- ")]


def item(qid, family, close=True, disagree=False, official=80.38, basic_failure=False):
    declaration = {"metric": "on_time_pct", "scope": "carrier:DL", "start": "2025-01-01", "end": "2025-02-01"}
    answers = [{"sql": f"SELECT {v} AS value", "value": {"total": v}, "error": None,
                "declaration": declaration, "official": {"total": official} if close else None}
               for v in (81.3, 81.9)]
    if basic_failure:
        answers[0].update(error="empty_result", value=None)
    return {"question_id": qid, "family": family, "question": f"What was the on-time rate for {qid}?",
            "answers": answers, "close_flagged": close, "disagree": disagree, "basic_failure": basic_failure}


def payload(items, condition="c1"):
    return {"run": "t", "condition": condition, "items": items}


def test_reconcile_shows_official_values_ablate_and_disagree_do_not():
    p = payload([item("C02-1", "f1", disagree=True), item("C09-1", "f2", official=77.77)])
    rec = diagnose.build_pack("reconcile", "c1", p)
    abl = diagnose.build_pack("ablate", "c1", p)
    dis = diagnose.build_pack("disagree", "c1", p)
    assert "Official published value for this declared metric, scope and period: 80.38" in rec["prompt"]
    assert "77.77" in rec["prompt"] and '"scope": "carrier:DL"' in rec["prompt"]
    for pack in (abl, dis):
        assert "80.38" not in pack["prompt"] and "77.77" not in pack["prompt"]
        assert "Official published value" not in pack["prompt"]
    assert rec["items_used"] == abl["items_used"] == ["C02-1", "C09-1"]
    assert dis["items_used"] == ["C02-1"]
    for pack in (rec, abl, dis):
        assert "SELECT 81.3 AS value" in pack["prompt"] and "SELECT 81.9 AS value" in pack["prompt"]


def test_neutral_prompt_allows_insufficient_evidence():
    text = diagnose.build_pack("static", "c1")["prompt"].lower()
    assert "insufficient_evidence" in text
    assert "missing" not in text and "wrong" not in text and "error" not in text


def test_static_and_negative_include_only_basic_failures():
    s = diagnose.build_pack("static", "c2", payload([item("C02-1", "f1")]))
    n = diagnose.build_pack("negative", "c1", payload([item("C02-1", "f1")]))
    assert s["items_used"] == [] and n["items_used"] == [] and n["condition"] == "c3"
    assert "## Answers" not in s["prompt"] + n["prompt"]
    assert all(rule in n["prompt"] for rule in C3_RULES)
    assert "# Official reporting definitions (BTS and DOT)" in s["prompt"]
    p = payload([item("C02-1", "f1"), item("C04-1", "f2", close=False, basic_failure=True)])
    for mode in diagnose.MODES:
        pack = diagnose.build_pack(mode, "c1", p)
        assert pack["items_used"][0] == "C04-1" and "Basic check: empty_result" in pack["prompt"]
        if mode in ("static", "negative", "disagree"):
            assert pack["items_used"] == ["C04-1"]


def test_c1_and_c2_packs_never_contain_the_confirmed_rules():
    for cond in ("c1", "c2"):
        for mode in ("reconcile", "ablate", "disagree", "static"):
            pack = diagnose.build_pack(mode, cond, payload([item("C02-1", "f1", disagree=True)], cond))
            assert not any(rule in pack["prompt"] for rule in C3_RULES), (cond, mode)
            assert "Rules confirmed by reconciling" not in pack["prompt"]


def test_no_reference_sql_or_control_internals_in_pack(questions):
    p = payload([item(q["id"], q["family"], disagree=True) for q in questions["heldout"] if q["split"] == "diagnosis"])
    for mode in ("reconcile", "ablate", "disagree", "static", "negative"):
        prompt = diagnose.build_pack(mode, "c1", p)["prompt"]
        for q in questions["heldout"]:
            assert partials_sql(q["intent"], q["note"])[0] not in prompt
        for marker in ("displayed_precision", "transcribed_by", "ATCR Table 7A p.", "reconcile",
                       "reference.py", "notes/", "TOTAL(CASE WHEN ArrDel15"):
            assert marker not in prompt, (mode, marker)
        assert ("R2a" in prompt) == (mode == "negative")


def test_dedup_by_family_cap_and_token_cap():
    many = [item(f"Q{n:02d}", f"fam{n // 2}") for n in range(30)]
    pack = diagnose.build_pack("reconcile", "c1", payload(many))
    assert len(pack["items_used"]) == 20 and pack["items_used"][:2] == ["Q00", "Q02"]
    assert pack["items_used"][:15] == [f"Q{n:02d}" for n in range(0, 30, 2)]
    cap = diagnose.build_pack("static", "c1")["input_tokens"] + 400
    small = diagnose.build_pack("reconcile", "c1", payload(many), max_tokens=cap)
    assert small["input_tokens"] <= cap and 0 < len(small["items_used"]) < 20 and small["items_dropped"] > 0
    assert diagnose.build_pack("ablate", "c1", payload(many), max_tokens=cap)["items_used"] == small["items_used"]
    assert diagnose.build_pack("reconcile", "c1", payload([item("A", "f", close=False)])) is None


def test_top1_is_picked_by_the_script():
    resp = {"text": json.dumps({"insufficient_evidence": False, "candidates": [
        {"rule": "first", "check": "c1"}, {"rule": "second", "check": "c2"}, {"rule": "third", "check": "c3"},
        {"rule": "fourth", "check": "c4"}]})}
    pick, cands, problem = diagnose.top1(resp)
    assert pick["rule"] == "first" and len(cands) == 3 and problem is None
    assert diagnose.top1({"text": json.dumps({"insufficient_evidence": True, "candidates": []})})[0] is None
    assert diagnose.top1({"text": "not json"})[2] == "invalid_json"


def test_repeat_two_sends_a_new_request_and_reuses_repeat_one(tmp_path, monkeypatch):
    calls = []

    def generate(identity, prompt, credential, timeout):
        calls.append(prompt)
        return {"text": '{"insufficient_evidence":true,"candidates":[]}', "cost_nano_usd": 1}

    monkeypatch.setattr(providers, "credential", lambda identity: "test")
    monkeypatch.setattr(providers.provider_http, "generate_anthropic", generate)
    request_costs = RequestCosts(tmp_path / "request_costs.json")
    ctx = SimpleNamespace(base=tmp_path, mock=False, replay=False, request_costs=request_costs)
    step = {"name": "diagnose-static", "mode": "static", "condition": "c1", "repeats": 1}
    first, = run.execute_diagnose(step, ctx)
    receipt = tmp_path / "diagnosis" / "c1-static-r1.json"
    original = receipt.read_bytes()

    step["repeats"] = 2
    first_again, second = run.execute_diagnose(step, ctx)
    assert run.execute_diagnose(step, ctx) == [first, second]
    assert first_again == first and receipt.read_bytes() == original
    assert len(calls) == 2 and calls[0] == calls[1]
    assert [first["repeat"], second["repeat"]] == [1, 2]
    entries = json.loads(request_costs.path.read_text())["entries"]
    assert [entry["request"] for entry in entries] == [first["pack_sha256"], f"{first['pack_sha256']}:r2"]


FORBIDDEN = ("notes", "reference.py", "controls.json", "results", "questions", "docs", "reconcile.py",
             "gate.py", "scoring.py")


def test_diagnoser_opens_nothing_but_the_prompt_and_its_items(tmp_path):
    items_path = tmp_path / "diagnosis_items.json"
    items_path.write_text(json.dumps(payload([item("C02-1", "f1", disagree=True)])))
    opened, active = [], [False]

    def hook(event, args):
        if active[0] and event == "open" and args and isinstance(args[0], (str, bytes)):
            opened.append(str(args[0]))

    sys.addaudithook(hook)
    active[0] = True
    try:
        for mode in ("reconcile", "ablate", "disagree", "static", "negative"):
            diagnose.run(mode, "c1", items_path, mock=True, out_dir=tmp_path / "out")
    finally:
        active[0] = False
    real = str(REAL)
    touched = {p for p in opened if p.startswith(real)}
    assert touched, "audit hook saw no project file"
    for p in touched:
        rel = p[len(real) + 1:]
        assert rel.startswith("prompts/") or not any(rel.startswith(f) for f in FORBIDDEN), rel
    assert any(p.endswith("prompts/c1.md") for p in touched) and any(p.endswith("prompts/c3.md") for p in touched)


def test_diagnose_imports_nothing_that_knows_the_answers():
    tree = ast.parse((REAL / "diagnose.py").read_text())
    names = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    names |= {n.module.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module}
    assert not names & {"gate", "reference", "scoring", "reconcile", "run", "execution"}


def test_cli_mock_modes(tmp_path, capsys):
    items_path = tmp_path / "diagnosis_items.json"
    items_path.write_text(json.dumps(payload([item("C02-1", "f1", disagree=True)])))
    for mode in ("reconcile", "ablate", "disagree"):
        assert diagnose.main(["--mode", mode, "--items", str(items_path), "--mock", "--base", str(tmp_path)]) == 0
    assert diagnose.main(["--mode", "static", "--condition", "c2", "--mock", "--base", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert out.count("top-1 = Mock candidate one.") == 3 and "insufficient_evidence" in out
    with pytest.raises(SystemExit):
        diagnose.main(["--mode", "static", "--condition", "c1", "--base", str(tmp_path)])  # paid needs --spend

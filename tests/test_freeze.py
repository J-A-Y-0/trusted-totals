import json

import freeze


def test_manifest_round_trip_and_change_detection(fixture_db, tmp_path):
    path = tmp_path / "manifest.json"
    m = freeze.write(path, fixture_db["db"])
    groups = set(m["files"])
    assert {"questions", "prompts", "views", "registry", "scorer", "run_plan", "provider_protocols"} <= groups
    assert "prompts/c1.md" in m["files"]["prompts"] and m["gate_settings"]["live"] == "exact"
    assert freeze.verify(path, fixture_db["db"]) == []
    data = json.loads(path.read_text())
    data["files"]["views"]["views.sql"] = "0" * 64
    data["gate_settings"]["sweep"] = ["exact"]
    path.write_text(json.dumps(data))
    problems = freeze.verify(path, fixture_db["db"])
    assert "views.sql changed" in problems and "gate settings changed" in problems
    assert freeze.verify(tmp_path / "missing.json", fixture_db["db"])[0].startswith("missing.json missing")

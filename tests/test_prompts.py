import re
import subprocess
import sys

import build_prompts
from conftest import REAL


def test_committed_prompts_are_current():
    r = subprocess.run([sys.executable, str(REAL / "build_prompts.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_shared_instructions_identical_and_sources_verbatim():
    task = "# Task\n\n" + (REAL / "prompts" / "shared_instructions.md").read_text().strip("\n")
    table = [l for l in (REAL / "docs" / "field_dictionary.md").read_text().splitlines() if l.startswith("|")]
    quoted = [l for l in (REAL / "docs" / "official_business_text.md").read_text().splitlines() if l.startswith(">")]
    rules = (REAL / "prompts" / "c3_rules.md").read_text().strip("\n")
    views = (REAL / "prompts" / "view_schema.md").read_text().strip("\n")
    weekdays = (REAL / "docs" / "L_WEEKDAYS.csv").read_text().strip("\n")
    business = build_prompts.business_section()
    p = {c: build_prompts.load(c) for c in build_prompts.CONDITIONS}
    assert len(table) > 10 and len(quoted) > 10
    for text in p.values():
        assert text.startswith(task + "\n\n# Database\n\n")
        assert "\n".join(table) in text and build_prompts.QUESTION_MARKER not in text
        assert f"```csv\n{weekdays}\n```" in text
    assert all(line in business for line in quoted)  # every official sentence, verbatim
    assert business.startswith("# Official reporting definitions (BTS and DOT)")
    assert p["c2"] == p["c1"] + "\n\n" + business
    block = p["c3"].removeprefix(p["c2"])
    assert block.startswith("\n\n# Rules stated explicitly\n\n")
    assert p["c1_sentences"] == p["c1"] + block
    assert all(line.removeprefix("- ") in block for line in rules.splitlines())
    assert quoted[0] not in p["c1"] and rules not in p["c2"]
    assert views in p["arm_b"] and views in p["arm_c"] and "CREATE TABLE flights" in p["arm_b"]
    assert "CREATE TABLE flights" not in p["arm_c"] and "Only the views below" in p["arm_c"]
    assert all(p[arm].endswith(business) and rules not in p[arm] for arm in ("arm_b", "arm_c"))


def test_prompts_do_not_say_they_are_part_of_a_study():
    """Only verbatim official sentences (the "> " lines) may carry these words."""
    words = re.compile(r"\b(stud(y|ies)|conditions?|experiments?|tests?|benchmarks?|mutations?)\b", re.I)
    for c in build_prompts.CONDITIONS:
        for line in build_prompts.load(c).splitlines():
            assert not words.search(line) or line.startswith(">"), (c, line)
        text = build_prompts.load(c)
        assert "documentation condition" not in text and "Excerpt" not in text and "kept columns" not in text


def test_diffs_are_pure_additions():
    for name in ("diff_c1_c2.diff", "diff_c2_c3.diff"):
        lines = (REAL / "prompts" / name).read_text().splitlines()
        body = [l for l in lines if not l.startswith(("---", "+++", "@@"))]
        assert body and not any(l.startswith("-") for l in body)
    assert "Rules stated explicitly" in (REAL / "prompts" / "diff_c2_c3.diff").read_text()


def test_question_marker_matches_cache_boundary():
    import providers
    assert providers.provider_http.QUESTION_MARKER == build_prompts.QUESTION_MARKER

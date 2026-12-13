import os
import sys
from pathlib import Path

import pytest

REAL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REAL))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import fixture  # noqa: E402


@pytest.fixture(scope="session")
def fixture_db(tmp_path_factory):
    d = tmp_path_factory.mktemp("bts")
    db = d / "fixture.sqlite"
    fixture.build_db(db)
    controls = d / "controls.json"
    fixture.build_controls(db, controls)
    return {"db": db, "controls": controls, "dir": d}


@pytest.fixture(scope="session")
def questions():
    from reference import load_questions
    return {s: load_questions(REAL / "questions" / f"{s}.json") for s in ("dev", "heldout")}


def real_db():
    from runner import DB
    return Path(os.environ.get("BTS_LOCAL", DB.parent)) / DB.name

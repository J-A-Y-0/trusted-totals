"""Hash the run inputs and SQLite database for repeatable local runs."""
import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
MANIFEST = HERE / "manifest.json"

GROUPS = {
    "questions": ["questions/dev.json", "questions/heldout.json"],
    "prompts": ["prompts/c1.md", "prompts/c2.md", "prompts/c2_cfr.md", "prompts/c3.md", "prompts/c1_sentences.md",
                "prompts/arm_b.md", "prompts/arm_c.md", "prompts/view_schema.md", "docs/L_WEEKDAYS.csv",
                "prompts/shared_instructions.md", "prompts/c3_rules.md", "docs/field_dictionary.md",
                "docs/official_business_text.md", "docs/cfr_234_2.md", "build_prompts.py"],
    "views": ["views.sql"],
    "registry": ["controls.json"],
    "scorer": ["scoring.py", "vocab.py", "reference.py", "rules.py", "reconcile.py", "gate.py",
               "docs/grading.md", "grading_packets.py"],
    "runner": ["run.py", "execution.py", "runner.py", "providers.py", "request_costs.py", "diagnose.py", "rule_update.py",
               "load_sqlite.py"],
    "run_plan": ["run_plan.json"],
    "provider_protocols": ["provider_http.py", "prompts/repair.md"],
}


def sha256_file(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(chunk):
            h.update(block)
    return h.hexdigest()


def gate_settings():
    from gate import EXACT, SWEEP
    return {"live": EXACT.label(), "sweep": [t.label() for t in SWEEP]}


def snapshot(db=None):
    from runner import DB
    db = Path(db or DB)
    files = {g: {p: sha256_file(HERE / p) for p in paths} for g, paths in GROUPS.items()}
    return {
        "format": 1,
        "files": files,
        "gate_settings": gate_settings(),
        "database": {"path": str(db.relative_to(HERE)) if db.is_relative_to(HERE) else db.name,
                     "bytes": db.stat().st_size, "sha256": sha256_file(db)},
    }


def write(path=MANIFEST, db=None):
    manifest = snapshot(db)
    Path(path).write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")
    return manifest


def verify(path=MANIFEST, db=None):
    """[] if every frozen item matches, else a list of differences."""
    path = Path(path)
    if not path.exists():
        return [f"{path.name} missing: run freeze.py"]
    frozen = json.loads(path.read_text())
    now = snapshot(db)
    problems = []
    for group, files in frozen["files"].items():
        for p, digest in files.items():
            if now["files"].get(group, {}).get(p) != digest:
                problems.append(f"{p} changed")
    for group, files in now["files"].items():
        for p in files:
            if p not in frozen["files"].get(group, {}):
                problems.append(f"{p} not frozen")
    if now["gate_settings"] != frozen["gate_settings"]:
        problems.append("gate settings changed")
    if now["database"]["sha256"] != frozen["database"]["sha256"]:
        problems.append("database changed")
    return problems


def main():
    from runner import DB
    parser = argparse.ArgumentParser(description=__doc__)
    operation = parser.add_mutually_exclusive_group(required=True)
    operation.add_argument("--verify", action="store_true")
    operation.add_argument("--write", action="store_true")
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    parser.add_argument("--db", type=Path, default=Path(os.environ.get("BTS_LOCAL", DB.parent)) / DB.name)
    args = parser.parse_args()
    if args.verify:
        problems = verify(args.manifest, args.db)
        print("manifest matches" if not problems else "\n".join(problems))
        return 1 if problems else 0
    m = write(args.manifest, args.db)
    n = sum(len(v) for v in m["files"].values())
    print(f"wrote {args.manifest}: {n} files, database {m['database']['bytes']:,} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())

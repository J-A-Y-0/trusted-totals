"""Build a shuffled diagnosis grading packet and a separate private key from local diagnosis receipts."""
import argparse
import json
import random
from pathlib import Path

from rules import ORDER

HERE = Path(__file__).resolve().parent
# Integer seeds preserve the original candidate-to-grade mapping in both runs.
_SHUFFLE_SEEDS = {
    1: 0x42545320416d656e646d656e742031205134ed6d7156881b92efa5088476db920bfd94e427ef55e67933ebab8b2f7cc489942a4328de67215be3e98ceb7d3f686ab25990966e4ff9ab70d65e9aa15ec93e86,
    2: 0x42545320416d656e646d656e7420322051344d5187a807db7ef314d0d0da2f3ff2b29f7fa0d4f411a09ad9845fbd03f749387caa6db67ad08900189c387f546537bbf858b7cbab84d61e03aa34864ba94d65,
}


def packets(base, repeat=1):
    base = Path(base)
    out = base / "diagnosis"
    candidates = []
    for receipt in sorted(out.glob(f"*-r{repeat}.json")):
        result = json.loads(receipt.read_text())
        source = receipt.name.removesuffix(f"-{result['mode']}-r{repeat}.json")
        attribution = base / "runs" / source / "diagnosis_attribution.json"
        items = json.loads(attribution.read_text())
        implicated = {rule for qid in result["items_used"] for tag in items[qid] for rule in tag.split("+")}
        for rank, candidate in enumerate(result["candidates"], 1):
            private = {"receipt": receipt.name, "rank": rank, "mode": result["mode"],
                       "condition": result["condition"], "repeat": result["repeat"],
                       "source_rules": [rule for rule in ORDER if rule in implicated]}
            candidates.append(({"rule": candidate["rule"], "check": candidate.get("check", "")}, private))
    seed = _SHUFFLE_SEEDS[repeat]
    random.Random(seed).shuffle(candidates)
    blind, key = [], {}
    for number, (candidate, private) in enumerate(candidates, 1 if repeat == 1 else 101):
        label = f"Candidate-{number:03d}"
        blind.append({"id": label, **candidate})
        key[label] = private
    return blind, key


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, default=HERE / "_local")
    parser.add_argument("--repeat", type=int, choices=(1, 2), default=1)
    args = parser.parse_args()
    blind, key = packets(args.base, args.repeat)
    if not blind:
        parser.error("no collected candidates")
    suffix = "" if args.repeat == 1 else "-r2"
    packet_name = f"grading-packet{suffix}.json"
    (args.base / packet_name).write_text(json.dumps(blind, indent=2) + "\n")
    (args.base / f"grading-map{suffix}.json").write_text(json.dumps(key, indent=2) + "\n")
    print(f"Shuffled {len(blind)} candidates. Use {packet_name} and docs/grading.md for blind grading.")


if __name__ == "__main__":
    main()

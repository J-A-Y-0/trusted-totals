"""Build a shuffled diagnosis grading packet and a separate private key from local diagnosis receipts."""
import argparse
import json
import random
from pathlib import Path

from rules import ORDER

HERE = Path(__file__).resolve().parent
# Integer seeds preserve the original candidate-to-grade mapping in both runs.
_SHUFFLE_SEEDS = {
    1: 77471723161565558705772854327918650702826926306525843644206756965088692681466911839159697208218469428608750457067374801122379370150403736360679686929972259988291388569382337535622383034568102461062,
    2: 77471723161565558705772854327918650927772607648095109114082175779667069970930426220825901637912513398344788649683780044886347454838102876418929064578712993494589627712174096018885113270832787443045,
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

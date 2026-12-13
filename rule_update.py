"""rule update prompts append the cumulative top-1 rules to the C1 or C2 base.

    from rule_update import build_prefix, RULE_UPDATE_SPLITS
    prefix, rule = build_prefix(Path("_local/diagnosis/small-c1-heldout-reconcile-r1.json"))

The rule is the `top1.rule` the diagnoser script picked (no person selects or edits it). It is
appended to the base prefix under a neutral heading. NoRule stops diagnosis when there is no usable
rule. Validation runs once with the rules collected so far.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_prompts import QUESTION_MARKER, load  # noqa: E402

HEADING = "# Additional reporting rules"
RULE_UPDATE_SPLITS = ("validation_time", "validation_semantic")


class NoRule(Exception):
    pass


def top1_rule(diagnosis_path):
    data = json.loads(Path(diagnosis_path).read_text())
    top = data.get("top1")
    rule = top.get("rule") if isinstance(top, dict) else None
    if not isinstance(rule, str) or not rule.strip():
        raise NoRule(f"{Path(diagnosis_path).name}: no top-1 rule ({data.get('problem') or 'none'})")
    rule = " ".join(rule.split())  # one line, as the diagnoser was asked for one sentence
    if QUESTION_MARKER.strip() in rule:
        raise NoRule(f"{Path(diagnosis_path).name}: rule text contains the question marker")
    return rule


def build_prefix(diagnosis_path, base="c1"):
    rule = top1_rule(diagnosis_path)
    return with_rules(load(base), [rule]), rule


def with_rules(prefix, rules):
    return "\n\n".join([prefix, HEADING, "\n".join(f"- {rule}" for rule in rules)]) if rules else prefix

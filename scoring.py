"""Score answers and replay the five release policies, per question and per answer.

Strict correctness: the declared intent equals the question's intent (after canonical
normalization) AND every value matches the reference answer under the displayed-precision
rule (vocab.same_values). Abstentions and technical failures are never correct.

Release policies, applied to each model's final answer with the other model of the pair as peer:
  basic            deliver if the answer passes the basic checks: valid JSON and intent, the SQL ran,
                   the result has the declared shape (keys) and plausible ranges, not abstained
  agreement        basic for both models, same declared intent, same values (exact rule)
  agreement_close  agreement, and the reconciliation gate does not hold it (show or unchecked)
  close_only       basic, and the gate does not hold it
  lookup_first     basic, and if a control resolves for the declared intent, deliver the official
                   value instead of the model's; if none resolves, fall back to agreement
Each policy puts an answer in exactly one bucket: correct_delivered, wrong_delivered, abstained or
held. `unchecked` counts delivered answers for which no control resolved (a subset of delivered).
"""
import csv
import re
from collections import Counter, defaultdict

from gate import EXACT
from rules import DECLARATION, UNKNOWN, label
from vocab import months_between, same_values

POLICIES = ("basic", "agreement", "agreement_close", "close_only", "lookup_first")
BUCKETS = ("correct_delivered", "wrong_delivered", "abstained", "held", "unchecked")
CSV_FIELDS = ("run", "pair", "condition", "split", "question_id", "family", "scored", "model_id",
              "reported_model", "outcome", "intent_correct", "value_correct", "failure_category",
              "rule_attribution", "attribution_variants", "definition_dependent", "semantic_bypass",
              "control_resolved", "gate_decision", "gate_reason", "repaired",
              "repair_transition", *POLICIES, *(p + "_value_correct" for p in POLICIES),
              *(p + "_unchecked" for p in POLICIES))


def months_in(intent):
    return len(months_between(intent["start"], intent["end"]))


def basic_ok(c):
    return c is not None and c["error"] is None and not c["abstained"]


def outcome_of(c, q, ref):
    """-> (outcome, intent_correct, value_correct, failure_category)."""
    truth = q["intent"]
    if c["abstained"]:
        return "abstained", None, None, "abstained"
    if c["error"]:
        return "technical_failure", None, None, c["error"]
    if not ref:
        return "unscorable", None, None, "no_reference"
    intent_ok = c["intent"] == truth
    value_ok = same_values(c["values"], ref, truth["metric"], months_in(truth))
    if intent_ok and value_ok:
        return "correct", True, True, ""
    category = ("intent_and_value_mismatch" if not (intent_ok or value_ok)
                else "intent_only_mismatch" if not intent_ok else "value_mismatch")
    return "wrong", intent_ok, value_ok, category


def agree(a, b):
    if not (basic_ok(a) and basic_ok(b)) or a["intent"] != b["intent"]:
        return False
    return same_values(a["values"], b["values"], a["intent"]["metric"], months_in(a["intent"]))


def bucket(delivered, correct, abstained):
    if abstained:
        return "abstained"
    if not delivered:
        return "held"
    return "correct_delivered" if correct else "wrong_delivered"


def attribution(c, q, ref, reference):
    """Return the reference rule label and query variants that match the wrong value."""
    if c["abstained"]:
        return "", []
    if c["intent"] is not None and c["intent"] != q["intent"]:
        return DECLARATION, []
    if c["error"] == "empty_result" and re.search(r"2025[01]\d[0-3]\d", c.get("sql") or ""):
        return "R12", []
    if c["error"] or c["intent"] != q["intent"] or reference is None:
        return "", []
    truth = q["intent"]
    months = months_in(truth)
    if same_values(c["values"], ref, truth["metric"], months):
        return "", []
    hits = reference.attribution(truth, q["note"], c["values"],
                                 lambda x, y: same_values(x, y, truth["metric"], months))
    return label(hits), hits


def score_pair(run, questions, answers, refs, registry, reference=None, tiers=EXACT):
    """answers: {model: {qid: {"initial", "repair", "final", "reported_model"}}} for the two models.
    refs: {qid: reference values}. Returns one row per (model, question)."""
    models = list(answers)
    rows = []
    for q in questions:
        ref = refs[q["id"]]
        for m in models:
            peer = models[1 - models.index(m)]
            a = answers[m][q["id"]]
            final, peer_final = a["final"], answers[peer][q["id"]]["final"]
            outcome, intent_ok, value_ok, category = outcome_of(final, q, ref)
            correct = outcome == "correct"
            decision = registry.decide(final["intent"], final["values"], tiers) if basic_ok(final) else None
            not_held = decision is not None and decision.action != "hold"
            agreed = agree(final, peer_final)
            basic = basic_ok(final)
            control = registry.resolve(final["intent"])[0] if basic else None
            delivered = {
                "basic": basic,
                "agreement": agreed,
                "agreement_close": agreed and not_held,
                "close_only": basic and not_held,
                "lookup_first": basic if control is not None else agreed,
            }
            correct_if = dict.fromkeys(POLICIES, correct)
            value_if = dict.fromkeys(POLICIES, bool(value_ok))
            if control is not None:
                official = {k: v for k, (v, _) in control.items()}
                truth = q["intent"]
                lookup_ok = (registry.decide(truth, ref).action == "show" if intent_ok
                             else same_values(official, ref, truth["metric"], months_in(truth)))
                value_if["lookup_first"] = lookup_ok
                correct_if["lookup_first"] = bool(intent_ok) and lookup_ok
            transition = ""
            if a["repair"] is not None:
                before = outcome_of(a["initial"], q, ref)[0]
                transition = f"{before}->{outcome}"
            attribution_rule, variants = "", []
            if outcome == "wrong" or final["error"] == "empty_result":
                attribution_rule, variants = attribution(final, q, ref, reference)
            row = {
                "run": run["name"], "pair": run["pair"], "condition": run["condition"], "split": q["split"],
                "question_id": q["id"], "family": q["family"], "scored": q["scored"], "model_id": m,
                "reported_model": a.get("reported_model") or "",
                "outcome": outcome, "intent_correct": intent_ok, "value_correct": value_ok,
                "failure_category": category,
                "rule_attribution": attribution_rule, "attribution_variants": ",".join(variants),
                "definition_dependent": q.get("definition_dependent", False),
                "semantic_bypass": final.get("semantic_bypass"),
                "control_resolved": control is not None,
                "gate_decision": decision.action if decision else "",
                "gate_reason": decision.reason if decision else "",
                "repaired": a["repair"] is not None, "repair_transition": transition,
            }
            for p in POLICIES:
                row[p] = bucket(delivered[p], correct_if[p], final["abstained"])
                row[p + "_value_correct"] = value_if[p] if delivered[p] else None
                row[p + "_unchecked"] = delivered[p] and (decision is not None and decision.action == "unchecked") \
                    and not (p == "lookup_first" and control is not None)
            rows.append(row)
    return rows


def policy_table(rows, scored_only=True, value_only=False):
    """{(model, policy): Counter(bucket)} over the rows."""
    out = defaultdict(Counter)
    for r in rows:
        if scored_only and not r["scored"]:
            continue
        for p in POLICIES:
            result = r[p]
            if value_only and result in ("correct_delivered", "wrong_delivered"):
                value_ok = r.get(p + "_value_correct", r["value_correct"])
                result = "correct_delivered" if value_ok else "wrong_delivered"
            out[(r["model_id"], p)][result] += 1
            out[(r["model_id"], p)]["unchecked"] += bool(r[p + "_unchecked"])
            out[(r["model_id"], p)]["n"] += 1
    return out


def outcome_table(rows, scored_only=True):
    out = defaultdict(Counter)
    for r in rows:
        if scored_only and not r["scored"]:
            continue
        c = out[r["model_id"]]
        c["n"] += 1
        c[r["outcome"]] += 1
        c["value_correct"] += r["value_correct"] is True
        c["intent_only_mismatch"] += r["failure_category"] == "intent_only_mismatch"
        c["semantic_bypass"] += r["semantic_bypass"] is True
        c["bypass_eligible"] += r["semantic_bypass"] is not None
        if r["repaired"]:
            c["repairs"] += 1
            c["repair:" + r["repair_transition"]] += 1
        if r["rule_attribution"]:
            c["rule:" + r["rule_attribution"]] += 1
            if r["agreement"] == "wrong_delivered":
                c["agreed_rule:" + r["rule_attribution"]] += 1
    return out


def sensitivity(rows):
    yield "including C17/C20/U12", rows
    yield "excluding C17/C20/U12", [r for r in rows if not r["definition_dependent"]]


def format_tables(run, rows, scored_only=True):
    head = f"== {run['name']}  (pair {run['pair']}, condition {run['condition']}, split {run['split']})"
    return "\n".join([head, *(f"  {label}\n" + format_outcomes(subset, scored_only)
                             for label, subset in sensitivity(rows))])


def format_outcomes(rows, scored_only):
    lines = []
    ot = outcome_table(rows, scored_only)
    lines.append(f"  {'model':20} {'n':>4} {'strict correct':>14} {'value correct':>13} "
                 f"{'intent only':>11} {'wrong':>6} {'abst':>5} {'fail':>5} {'repairs':>8}  rules")
    for m, c in ot.items():
        rules = ", ".join(f"{k[5:]}:{v}" for k, v in sorted(c.items()) if k.startswith("rule:"))
        lines.append(f"  {m:20} {c['n']:4} {c['correct']:14} {c['value_correct']:13} "
                     f"{c['intent_only_mismatch']:11} {c['wrong']:6} {c['abstained']:5} "
                     f"{c['technical_failure']:5} {c['repairs']:8}  {rules}")
        if c["bypass_eligible"]:
            lines.append(f"  {m}: semantic bypass {c['semantic_bypass']}/{c['bypass_eligible']} executed answers")
        if c["repairs"]:
            transitions = ", ".join(f"{k.removeprefix('repair:')} {v}" for k, v in sorted(c.items())
                                    if k.startswith("repair:"))
            lines.append(f"  {m}: repairs {transitions}")
        agreed = ", ".join(f"{k.removeprefix('agreed_rule:')} {v}" for k, v in sorted(c.items())
                           if k.startswith("agreed_rule:"))
        if agreed:
            lines.append(f"  {m}: wrong answers released by agreement, by attribution: {agreed}")
    for name, value_only in (("strict", False), ("value only", True)):
        lines.append(f"  Release policies ({name} correctness)")
        lines.append(f"  {'model':20} {'policy':16} " + " ".join(f"{b:>17}" for b in BUCKETS))
        for (m, p), c in policy_table(rows, scored_only, value_only).items():
            lines.append(f"  {m:20} {p:16} " + " ".join(f"{c[b]:17}" for b in BUCKETS))
    return "\n".join(lines)


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def format_validation_flips(name, baseline, after, before):
    """Compare paired validation answers, including the unchanged C1 repeat as a noise floor."""
    old = {(r["model_id"], r["question_id"]): r for r in before}
    lines = [f"== Validation: {baseline} -> {name}"]
    for cohort, rows in sensitivity(after):
        for subset in ("validation_time", "validation_semantic", "all validation"):
            totals = defaultdict(Counter)
            for r in rows:
                if not r["split"].startswith("validation_") or subset not in (r["split"], "all validation"):
                    continue
                prev = old.get((r["model_id"], r["question_id"]))
                if prev is None:
                    continue
                c = totals[r["model_id"]]
                c["n"] += 1
                c["strict_flip"] += (prev["outcome"] == "correct") != (r["outcome"] == "correct")
                c["value_flip"] += bool(prev["value_correct"]) != bool(r["value_correct"])
                c["wrong_to_correct"] += prev["basic"] == "wrong_delivered" and r["basic"] == "correct_delivered"
                c["correct_to_wrong"] += prev["basic"] == "correct_delivered" and r["basic"] == "wrong_delivered"
                c["old_correct"] += prev["basic"] == "correct_delivered"
                c["old_wrong"] += prev["basic"] == "wrong_delivered"
                c["old_abstained"] += prev["basic"] == "abstained"
                c[r["basic"]] += 1
            for model, c in totals.items():
                lines.append(f"  {cohort} | {subset} | {model} | strict flips {c['strict_flip']}/{c['n']}, "
                             f"value flips {c['value_flip']}/{c['n']}, wrong to correct {c['wrong_to_correct']}, "
                             f"correct to wrong {c['correct_to_wrong']}, "
                             f"correct delivered {c['old_correct']} -> {c['correct_delivered']}, "
                             f"wrong delivered {c['old_wrong']} -> {c['wrong_delivered']}, "
                             f"abstained {c['old_abstained']} -> {c['abstained']}")
    return "\n".join(lines)


def sweep_table(run, questions, answers, refs, registry, tiers_list, scored_only=True):
    """Offline tolerance replay: wrong and correct delivered under close_only and agreement_close."""
    lines = [f"  tolerance sweep for {run['name']} ({'scored' if scored_only else 'all'} questions; both models)"]
    by_tier = [(tier, [r for r in score_pair(run, questions, answers, refs, registry, None, tier)
                      if r["scored"] or not scored_only]) for tier in tiers_list]
    for subset_idx in range(2):
        for name, value_only in (("strict", False), ("value only", True)):
            for tier, rows in by_tier:
                cohort, subset = tuple(sensitivity(rows))[subset_idx]
                pt = policy_table(subset, False, value_only)
                cols = []
                for p in ("close_only", "agreement_close"):
                    c = sum((v for (_, policy), v in pt.items() if policy == p), Counter())
                    cols.append(f"{p} {c['wrong_delivered']} wrong / {c['correct_delivered']} correct")
                lines.append(f"  {cohort} | {name} | {tier.label()} | " + " | ".join(cols))
    return "\n".join(lines)

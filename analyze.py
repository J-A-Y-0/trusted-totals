"""Rebuild the report offline from score CSVs and released aggregate evidence.

For a new collection, pass the local response directory and a tolerance-sweep log.
"""
import argparse
import csv
import json
import math
import re
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from gate import METRIC_MAP, Registry, SWEEP, passes
from grading_packets import packets
from reference import load_questions, variant_slots
from rules import ORDER, RULES, UNKNOWN, VARIANT_RULE
from scoring import BUCKETS, POLICIES, agree, basic_ok

HERE = Path(__file__).resolve().parent
SPLITS = ("diagnosis", "validation_time", "validation_semantic")
COHORTS = ("including C17/C20/U12", "excluding C17/C20/U12")
MEASURES = ("strict", "value only")
CLOSE_POLICIES = ("close_only", "agreement_close")
DELIVERED = ("correct_delivered", "wrong_delivered")
VALIDATION_RUNS = {
    "small-c1-repeat": "small-c1-heldout",
    "small-rule-update-c1": "small-c1-heldout",
    "small-rule-update-c2": "small-c2-heldout",
    "mid-rule-update-c1": "mid-c1-heldout",
}
COMPACT_DATE = re.compile(r"\b(?:2025|2026)\d{4}\b")
OPERATED_FILTER = re.compile(r"\boperated\s*=\s*1\b", re.I)
OPERATED_SUM = re.compile(r"\bsum\(\s*operated\s*\)", re.I)
LATE_DIVISOR = re.compile(r"/\s*(?:NULLIF\(\s*)?SUM\(\s*late\s*\)", re.I)
SWEEP_LINE = re.compile(
    r"  (including|excluding) C17/C20/U12 \| (strict|value only) \| ([^|]+) \| "
    r"close_only (\d+) wrong / (\d+) correct \| agreement_close (\d+) wrong / (\d+) correct"
)


def read_json(path):
    return json.loads(path.read_text())


def rate(k, n):
    """Wilson 95% interval for a single question-level or cell-level proportion."""
    if not n:
        return {"count": k, "n": n, "rate": None, "wilson_95": None}
    p = k / n
    z = 1.959963984540054
    divisor = 1 + z * z / n
    center = (p + z * z / (2 * n)) / divisor
    half = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / divisor
    return {"count": k, "n": n, "rate": p,
            "wilson_95": [max(0, center - half) if k else 0, min(1, center + half) if k < n else 1]}


def scored_rows(path, run, models, questions):
    """Fail on missing, mislabelled or duplicated (model, question) rows."""
    expected = {(m, q["id"]): q for m in models for q in questions}
    seen = set()
    rows = []
    booleans = ("definition_dependent", "scored", "semantic_bypass", "intent_correct", "value_correct",
                "control_resolved", "repaired", *(p + "_value_correct" for p in POLICIES),
                *(p + "_unchecked" for p in POLICIES))
    with path.open(newline="") as f:
        for row in csv.DictReader(f):
            key = row["model_id"], row["question_id"]
            if key not in expected or key in seen:
                raise ValueError(f"{path.name}: unexpected or duplicate row {key}")
            q = expected[key]
            for col in booleans:
                row[col] = {"True": True, "False": False, "": None}[row[col]]
            for col, value in {"run": run["name"], "pair": run["pair"], "condition": run["condition"],
                               **{k: q[k] for k in ("family", "split", "scored", "definition_dependent")}}.items():
                if row[col] != value:
                    raise ValueError(f"{path.name}: wrong {col} for {key}")
            rows.append(row)
            seen.add(key)
    if seen != expected.keys():
        raise ValueError(f"{path.name}: missing {len(expected.keys() - seen)} rows")
    return rows


def cohort_rows(rows, cohort):
    return [r for r in rows if cohort == COHORTS[0] or not r["definition_dependent"]]


def grouped(rows, key):
    result = defaultdict(list)
    for row in rows:
        result[row[key]].append(row)
    return result


def policy_counts(rows, policy, measure):
    counts = Counter()
    for row in rows:
        outcome = row[policy]
        if measure == "value only" and outcome in DELIVERED:
            outcome = "correct_delivered" if row[policy + "_value_correct"] else "wrong_delivered"
        counts[outcome] += 1
        counts["unchecked"] += row[policy + "_unchecked"]
    return {bucket: counts[bucket] for bucket in BUCKETS}


def pair_agreement(rows, answers, literal_counts):
    counts = Counter()
    attributions = []
    for qid, both in grouped(rows, "question_id").items():
        joint_basic = all(r["basic"] in DELIVERED for r in both)
        agreed = all(r["agreement"] in DELIVERED for r in both)
        if answers is not None:
            a, b = (answers[r["model_id"]][qid]["final"] for r in both)
            if agree(a, b) != agreed or (basic_ok(a) and basic_ok(b)) != joint_basic:
                raise ValueError(f"Agreement differs between scores and responses for {both[0]['run']} {qid}")
        both_value_wrong = all(r["value_correct"] is False for r in both)
        counts["joint_basic"] += joint_basic
        counts["agreed"] += agreed
        counts["joint_basic_disagreed"] += joint_basic and not agreed
        counts["both_values_wrong"] += both_value_wrong
        if both_value_wrong:
            if answers is not None:
                counts["same_wrong_values_literal"] += a["values"] == b["values"]
                counts["same_wrong_values_literal_without_agreement"] += (
                    a["values"] == b["values"] and not agreed)
            counts["agreement_on_wrong"] += agreed
        if agreed and any(r["agreement"] == "wrong_delivered" for r in both):
            counts["strict_agreed_wrong"] += 1
            details = {r["model_id"]: {"rule": r["rule_attribution"] or UNKNOWN,
                                       "variants": r["attribution_variants"].split(",")
                                       if r["attribution_variants"] else []}
                       for r in both if r["agreement"] == "wrong_delivered"}
            labels = {d["rule"] for d in details.values()}
            gate = {r["gate_decision"] for r in both if r["agreement"] == "wrong_delivered"}
            attributions.append({"question_id": qid, "split": both[0]["split"],
                                 "rule": next(iter(labels)) if len(labels) == 1 else UNKNOWN,
                                 "gate": next(iter(gate)) if len(gate) == 1 else "mixed",
                                 "models": details})
    n = len(rows) // 2
    if literal_counts is not None:
        counts.update(literal_counts)
    return {"n": n, "counts": dict(counts),
            "agreement_on_wrong_per_question": rate(counts["agreement_on_wrong"], n),
            "agreement_on_wrong_given_both_values_wrong": rate(counts["agreement_on_wrong"],
                                                              counts["both_values_wrong"]),
            "disagreement_given_joint_basic": rate(counts["joint_basic_disagreed"], counts["joint_basic"]),
            "rule_counts": dict(Counter(r["rule"] for r in attributions)), "agreed_wrong": attributions}


def release_analysis(runs, answers, literal_counts):
    report = {}
    for name, all_rows in runs.items():
        report[name] = {}
        for cohort in COHORTS:
            report[name][cohort] = {}
            subset = cohort_rows(all_rows, cohort)
            for split, rows in [("heldout", subset), *grouped(subset, "split").items()]:
                report[name][cohort][split] = {
                    "pair_agreement": pair_agreement(
                        rows, answers.get(name),
                        literal_counts[name][cohort][split] if literal_counts is not None else None),
                    "models": {model: {measure: {p: policy_counts(rs, p, measure) for p in POLICIES}
                                       for measure in MEASURES}
                               for model, rs in grouped(rows, "model_id").items()},
                }
    return report


def agreed_wrong_gate(q1):
    result = {}
    for run, cohorts in q1.items():
        result[run] = {}
        for cohort, splits in cohorts.items():
            questions = splits["heldout"]["pair_agreement"]["agreed_wrong"]
            rules = defaultdict(Counter)
            for q in questions:
                rules[q["rule"]][q["gate"]] += 1
            total = Counter(q["gate"] for q in questions)
            result[run][cohort] = {"n": len(questions), "by_rule": rules, "gate": total,
                                   "held_share": rate(total["hold"], len(questions))}
    return result


def wrong_gate_counts(rows, policy, measure):
    source = {"close_only": "basic", "agreement_close": "agreement"}[policy]
    wrong = [r for r in rows if r[source] in DELIVERED and
             (r[source] == "wrong_delivered" if measure == "strict" else not r[source + "_value_correct"])]
    counts = Counter(r["gate_decision"] for r in wrong)
    gaps = Counter()
    for r in wrong:
        if r["gate_decision"] == "hold":
            continue
        if r["intent_correct"] is False:
            cause = "declaration error"
        elif r["gate_decision"] == "unchecked":
            cause = "uncovered by registry"
        elif r["gate_decision"] == "show" and r["value_correct"] is False:
            cause = "tolerance (displayed control vs reference)"
        else:
            cause = "unknown"
        gaps[cause] += 1
    return {"wrong_before_close": len(wrong), "held": counts["hold"],
            "released_checked": counts["show"], "released_unchecked": counts["unchecked"],
            "gap_attribution": dict(gaps)}


def parse_replay_sweep(path):
    parsed = defaultdict(dict)
    run = None
    for line in path.read_text().splitlines():
        if line.startswith("  tolerance sweep for "):
            run = line.split()[3]
        elif line.startswith(("  including C17/C20/U12 |", "  excluding C17/C20/U12 |")):
            match = SWEEP_LINE.fullmatch(line)
            if match:
                cohort, measure, tier, wc, cc, wa, ca = match.groups()
                key = (cohort + " C17/C20/U12", measure, tier)
                if key in parsed[run]:
                    raise ValueError(f"Duplicate replay sweep row: {run} {key}")
                parsed[run][key] = {"close_only": (int(wc), int(cc)), "agreement_close": (int(wa), int(ca))}
    return parsed


def detection(held, affected, exact):
    if not 0 <= held <= exact <= affected:
        raise ValueError(f"Invalid or nonmonotonic detection counts: {held}, {exact}, {affected}")
    return {"of_affected": proportion(held, affected), "of_exact_detectable": proportion(held, exact)}


def proportion(k, n):
    return {"count": k, "n": n, "rate": k / n if n else None}


def sweep_analysis(parsed, rows_by_run):
    result = {}
    for name, rows in rows_by_run.items():
        result[name] = {}
        for cohort in COHORTS:
            subset = cohort_rows(rows, cohort)
            result[name][cohort] = {}
            for measure in MEASURES:
                exact = {p: wrong_gate_counts(subset, p, measure) for p in CLOSE_POLICIES}
                table = {}
                for t in SWEEP:
                    label = t.label()
                    table[label] = {}
                    for policy, (wrong, correct) in parsed[name][cohort, measure, label].items():
                        base = exact[policy]
                        if label == "exact":
                            counts = policy_counts(subset, policy, measure)
                            if (wrong, correct) != tuple(counts[b] for b in reversed(DELIVERED)):
                                raise ValueError(f"Exact replay disagrees with CSV for {name}, {cohort}, {measure}, {policy}")
                        held = base["wrong_before_close"] - wrong
                        unchecked = base["released_unchecked"]
                        gaps = dict(base["gap_attribution"])
                        gaps["tolerance (widening beyond exact)"] = base["held"] - held
                        table[label][policy] = {
                            "correct_delivered": correct, "wrong_delivered": wrong,
                            "wrong_held": held, "wrong_released_checked": wrong - unchecked,
                            "wrong_released_unchecked": unchecked, "gap_attribution": gaps,
                            **detection(held, base["wrong_before_close"], base["held"]),
                        }
                result[name][cohort][measure] = {"n_model_answers": len(subset), "exact": exact, "tiers": table}
    return result


def mutation_analysis(payload):
    result = {}
    for m in payload["mutants"]:
        n, exact = m["affected"], m["exact_detected"]
        pct_n, pct_exact = m["pct_affected"], m["pct_exact_detected"]
        tiers = {"exact": detection(exact, n, exact)}
        for label, (detected, retained) in m["rel"].items():
            if detected != retained:
                raise ValueError(f"{m['mutant']}: widened relative tier detected a new cell")
            tiers[f"rel {float(label):g}"] = detection(detected, n, exact)
        for label, detected in m["pp"].items():
            # For nonpercentage cells pp keeps the exact rule unchanged.
            tiers[f"pp {float(label):g}"] = {
                **detection(detected + exact - pct_exact, n, exact),
                "percentage_cells_only": detection(detected, pct_n, pct_exact),
            }
        result[m["mutant"]] = {"tiers": tiers, "by_family": m["by_family"],
                               "effect_pp_median": m["effect_pp_median"], "effect_pp_max": m["effect_pp_max"]}
    return result


def cause_percentage_point_audit(runs, answers, registry):
    """Count added releases when pp widening treats cause_pct:<cause> as a percentage."""
    report = {}
    for name, rows in runs.items():
        additions = {t.label(): {p: Counter() for p in CLOSE_POLICIES} for t in SWEEP if t.pp is not None}
        for row in rows:
            final = answers[name][row["model_id"]][row["question_id"]]["final"]
            if row["gate_decision"] != "hold" or not final["intent"]["metric"].startswith("cause_pct:"):
                continue
            controls, _ = registry.resolve(final["intent"])
            values = final["values"]
            if not controls or values.keys() != controls.keys():
                continue
            for tier in SWEEP:
                if tier.pp is None or not all(passes(official, tol, values[k], True, tier)
                                              for k, (official, tol) in controls.items()):
                    continue
                by_policy = additions[tier.label()]
                by_policy["close_only"][row["basic"]] += 1
                if row["agreement"] in DELIVERED:
                    by_policy["agreement_close"][row["agreement"]] += 1
        report[name] = {label: {p: {b: counts[b] for b in DELIVERED} for p, counts in by_policy.items()}
                        for label, by_policy in additions.items()}
    return report


def paired_counts(before, after):
    if before.keys() != after.keys():
        raise ValueError("Paired comparison requires the same questions")
    lost = sum(v and not after[q] for q, v in before.items())
    gained = sum(not v and after[q] for q, v in before.items())
    discordant = lost + gained
    p = min(1, 2 * sum(math.comb(discordant, k) for k in range(min(lost, gained) + 1)) / 2**discordant)
    return {"n": len(before), "incorrect_to_correct": gained, "correct_to_incorrect": lost,
            "exact_mcnemar_p_descriptive": p}


def base_endpoint(rows, measure):
    return {r["question_id"]: (r["basic"] == "correct_delivered" if measure == "strict"
                               else bool(r["basic_value_correct"])) for r in rows}


def accuracy_analysis(primary):
    result = {}
    for pair in ("small", "mid"):
        conditions = {rs[0]["condition"]: rs for rs in primary.values()
                      if rs[0]["pair"] == pair and rs[0]["condition"].startswith("c")}
        result[pair] = {}
        for cohort in COHORTS:
            cells = {cond: grouped(cohort_rows(rs, cohort), "model_id") for cond, rs in conditions.items()}
            result[pair][cohort] = {
                "models": {cond: {model: {measure: metric_rates(rs, measure) for measure in MEASURES}
                                  for model, rs in by_model.items()} for cond, by_model in cells.items()},
                "paired_per_question": {
                    f"{a} -> {b}": {model: {measure: paired_counts(base_endpoint(rs, measure),
                                                                  base_endpoint(cells[b][model], measure))
                                            for measure in MEASURES}
                                    for model, rs in cells[a].items()}
                    for a, b in combinations(cells, 2)
                },
            }
    return result


def metric_rates(rows, measure):
    counts = policy_counts(rows, "basic", measure)
    return {b: rate(counts[b], len(rows)) for b in (*DELIVERED, "abstained", "held")} | {
        "intent_only_mismatch": rate(sum(r["failure_category"] == "intent_only_mismatch" for r in rows), len(rows))
    }


def validation_comparison(before, after):
    old = {r["question_id"]: r for r in before}
    new = {r["question_id"]: r for r in after}
    if old.keys() != new.keys():
        raise ValueError("Validation comparison requires complete matched questions")
    transitions = Counter(f"{old[q]['basic']} -> {r['basic']}" for q, r in new.items())
    flips = {}
    for measure in MEASURES:
        prior = base_endpoint(before, measure)
        flips[measure] = sum(prior[q] != value for q, value in base_endpoint(after, measure).items())
    return {"before": {m: metric_rates(before, m) for m in MEASURES},
            "after": {m: metric_rates(after, m) for m in MEASURES},
            "wrong_to_correct": transitions["wrong_delivered -> correct_delivered"],
            "correct_to_wrong": transitions["correct_delivered -> wrong_delivered"],
            "all_strict_transitions": dict(transitions),
            "flips": {m: rate(k, len(after)) for m, k in flips.items()},
            "correct_delivered_rose": sum(base_endpoint(after, "strict").values()) >
                                      sum(base_endpoint(before, "strict").values())}


def validation_analysis(runs):
    result = {}
    for name, base in VALIDATION_RUNS.items():
        result[name] = {"baseline": base, "noise_floor": name.endswith("-repeat"), "cohorts": {}}
        for cohort in COHORTS:
            result[name]["cohorts"][cohort] = comparisons = {}
            for split in SPLITS[1:]:
                before = grouped([r for r in cohort_rows(runs[base], cohort) if r["split"] == split], "model_id")
                after = grouped([r for r in cohort_rows(runs[name], cohort) if r["split"] == split], "model_id")
                if before.keys() != after.keys():
                    raise ValueError(f"Missing validation model(s) in {name} {split}")
                comparisons[split] = {m: validation_comparison(before[m], rs) for m, rs in after.items()}
    return result


def rule_placement(runs, answers, questions, recorded_audit=None):
    arms = ("small-armb-heldout", "small-armc-heldout", "small-c3-heldout", "small-c1-heldout")
    result = {}
    for name in arms:
        result[name] = {}
        for model, rows in grouped(runs[name], "model_id").items():
            eligible = [r for r in rows if r["semantic_bypass"] is not None]
            bypass = (rate(sum(r["semantic_bypass"] for r in eligible), len(eligible))
                      if name == arms[0] else rate(0, sum(r["outcome"] in ("correct", "wrong") for r in rows))
                      if name == arms[1] else None)
            result[name][model] = {"accuracy": {m: metric_rates(rows, m) for m in MEASURES},
                                   "semantic_bypass": bypass}
    if recorded_audit is not None:
        return {"arms": result, "haiku_arm_c_sql_exploratory": recorded_audit}
    haiku = "claude-haiku-5-5"
    rows = [r for r in runs[arms[1]] if r["model_id"] == haiku]
    metrics = Counter()
    for r in rows:
        qid = r["question_id"]
        metric = questions[qid]["intent"]["metric"].split(":")[0]
        sql = answers[arms[1]][haiku][qid]["final"]["sql"] or ""
        metrics[metric, "asked"] += 1
        if r["outcome"] != "wrong":
            continue
        has_filter = bool(OPERATED_FILTER.search(sql))
        has_sum = bool(OPERATED_SUM.search(sql))
        metrics[metric, "wrong"] += 1
        metrics[metric, "operated_filter"] += has_filter
        metrics[metric, "operated_sum"] += has_sum
        metrics[metric, "either_operated_pattern"] += has_filter or has_sum
        metrics[metric, "late_divisor"] += bool(LATE_DIVISOR.search(sql))
    fields = ("asked", "wrong", "operated_filter", "operated_sum", "either_operated_pattern", "late_divisor")
    audit = {m: {f: metrics[m, f] for f in fields} for m in sorted({m for m, _ in metrics})}
    return {"arms": result, "haiku_arm_c_sql_exploratory": audit}


def diagnosis_analysis(plan, local, grades_path, recorded=None):
    if recorded is not None:
        return score_diagnosis(recorded, grades_path)
    modes = []
    items_by_mode = {}
    for step in plan["steps"]:
        if step["type"] != "diagnose":
            continue
        source, mode = step["items_from"], step["mode"]
        for repeat in range(1, step["repeats"] + 1):
            name = f"{source}-{mode}-r{repeat}.json"
            path = local / "diagnosis" / name
            row = {"receipt": name, "condition": step["condition"], "mode": mode, "repeat": repeat}
            if path.exists():
                receipt = read_json(path)
                items_by_mode[source, repeat, mode] = receipt["items_used"]
                row |= {"items": len(receipt["items_used"]), "candidates": len(receipt["candidates"]),
                        "top1": receipt["top1"]["rule"] if receipt["top1"] else None,
                        "problem": receipt["problem"]}
            else:
                from diagnose import select_items

                payload = read_json(local / "runs" / source / "diagnosis_items.json")
                eligible = select_items(mode, payload["items"])
                no_items = mode in ("reconcile", "ablate", "disagree") and not eligible
                row |= {"items": 0, "candidates": 0, "top1": None,
                        "skipped": "no items for this mode" if no_items else "receipt not collected"}
            modes.append(row)
    for (source, repeat, mode), items in items_by_mode.items():
        if mode == "ablate" and items != items_by_mode[source, repeat, "reconcile"]:
            raise ValueError(f"Reconcile and ablate used different diagnosis items for {source} repeat {repeat}")

    chains = {name: read_json(local / "diagnosis" / f"{name}-chain.json")
              for name in ("small-rule-update-c1", "small-rule-update-c2")}
    chains["mid-rule-update-c1"] = {"inherited_from": "small-rule-update-c1", "rules": chains["small-rule-update-c1"]["rules"]}
    result = {"modes": modes, "rule_update_chains": chains, "diagnosis_repeats": 2,
              "negative_control_top1": next(r["top1"] for r in modes if r["mode"] == "negative")}
    if any(row["repeat"] == 2 for row in modes):
        result["repeat_2"] = {"label": "Independent second diagnosis run, used to check repeatability",
                              "status": "Separate candidate grades" if grades_path.with_name("diagnosis_grades_r2.json").exists()
                              else "Candidate grades unavailable"}
    if not grades_path.exists():
        return result | {"status": "Candidate grades unavailable"}

    _, receipt_key = packets(local)
    if read_json(grades_path)["key"] != receipt_key:
        raise ValueError("Candidate mapping disagrees with the local diagnosis responses")
    return score_diagnosis(result, grades_path)


def score_diagnosis(result, grades_path):
    grades = read_json(grades_path)
    result["status"] = "Blind candidate grades"
    result["grade_resolutions"] = grades["grade_resolutions"]
    first_repeat = [row for row in result["modes"] if row["repeat"] == 1]
    result["scores"], result["unresolved_exploratory_disagreements"] = diagnosis_scores(first_repeat, grades)
    return result


def candidate_marks(grade):
    """The detailed per-rule grades override a grader's broad candidate label."""
    grades = grade.get("grades")
    if grades:
        return {r["rule_id"]: r["grade"] for r in grades if r["grade"] != "No match"}
    if grade["grade"] == "No match":
        return {}
    return dict.fromkeys(grade["rule_ids"] or ["unspecified"], grade["grade"])


def resolved_marks(a, b, candidate, source, resolutions):
    resolved = {}
    unresolved = []
    for rule in sorted(a.keys() | b.keys()):
        first, second = a.get(rule), b.get(rule)
        if first == second or (rule == "R1" and "_R1" in resolutions):
            if first:
                resolved[rule] = first
        elif rule == "R4" and first == "Invented" and second is None and candidate in resolutions:
            # A whole-flight count per delay cause contradicts DOT's proration note.
            if "Resolved Invented" not in resolutions[candidate]:
                raise ValueError(f"Unexpected grade resolution for {candidate}")
            resolved[rule] = "Invented"
        elif rule not in source and "Invented" not in (first, second):
            unresolved.append({"candidate": candidate, "rule": rule, "grader_A": first, "grader_B": second})
        else:
            raise ValueError(f"Missing diagnosis resolution for {rule}: {first} vs {second}")
    return resolved, unresolved


def diagnosis_scores(modes, grades):
    key, resolutions = grades["key"], grades["grade_resolutions"]
    by_receipt = defaultdict(list)
    unresolved = []
    for candidate, meta in key.items():
        a, b = (candidate_marks(grades[g]["grades"][candidate]) for g in ("grader_A", "grader_B"))
        applicable = set(meta["source_rules"])
        rank = meta["rank"]
        resolved, disagreements = resolved_marks(a, b, candidate, applicable, resolutions)
        unresolved.extend(disagreements)
        by_receipt[meta["receipt"]].append((rank, applicable, {"grader_A": a, "grader_B": b, "resolved": resolved}))
    result = {}
    for mode in modes:
        name = mode["receipt"]
        if "skipped" in mode:
            continue
        candidates = by_receipt[name]
        if len(candidates) != mode["candidates"]:
            raise ValueError(f"Incomplete diagnosis grades for {name}")
        result[name] = {}
        for grader in ("grader_A", "grader_B", "resolved"):
            matches, partials, outside, invented = [], [], [], []
            source_rules = set().union(*(source for _, source, _ in candidates))
            for rank, source, marks_by_grader in sorted(candidates):
                for rule, mark in sorted(marks_by_grader[grader].items()):
                    if mark == "Invented":
                        invented.append(rank)
                    elif rule in source:
                        (matches if mark == "Match" else partials).append((rank, rule))
                    elif mark == "Match" and mode["mode"] != "negative":
                        outside.append((rank, rule))
            result[name][grader] = {
                "top1_match": any(rank == 1 for rank, _ in matches), "top3_match": bool(matches),
                "match_ranks_by_source_rule": {r: [k for k, match in matches if match == r]
                                              for r in sorted(source_rules)},
                "partial_ranks_by_source_rule": {r: [k for k, match in partials if match == r]
                                                for r in sorted(source_rules)},
                "partial_marks_including_outside_source": [(rank, r) for rank, _, marks in sorted(candidates)
                                                           for r, mark in sorted(marks[grader].items())
                                                           if mark == "Partial"],
                "invented_candidates": len(set(invented)),
                "negative_control_no_invented": not invented if mode["mode"] == "negative" else None,
                "matches_outside_source_rules_exploratory": outside,
            }
    return result, unresolved


def technical_analysis(runs, answers):
    result = {}
    for name, rows in runs.items():
        result[name] = {}
        for model, theirs in grouped(rows, "model_id").items():
            failures, causes = Counter(), Counter()
            for r in theirs:
                a = answers[name][model][r["question_id"]]["final"]
                if r["outcome"] != "technical_failure":
                    continue
                error = r["failure_category"]
                if a["error"] != error:
                    raise ValueError(f"Technical error differs between scores and receipts in {name}")
                sql = a["sql"] or ""
                failures[error] += 1
                if error in ("empty_result", "null_or_nonnumeric") and COMPACT_DATE.search(sql):
                    causes[f"R12 compact date literal ({error})"] += 1
                else:
                    causes[error] += 1
            result[name][model] = {"n": len(theirs), "technical_failures": sum(failures.values()),
                                   "scorer_categories": dict(failures), "cause_audit_exploratory": dict(causes),
                                   "r12_frozen_tags": sum(r["rule_attribution"] == "R12" for r in theirs)}
    return result


def opening_cases(runs, answers, questions, registry):
    """Prefer validation-time, literal agreement, unambiguous definitions and published single cells."""
    found = []
    families = set()
    for name, rows in runs.items():
        if rows[0]["condition"] != "c1":
            continue
        for qid, both in grouped(rows, "question_id").items():
            q = questions[qid]
            if (q["split"] != "validation_time" or q["definition_dependent"] or q["family"] in families
                    or not all(r["agreement"] == "wrong_delivered" and r["value_correct"] is False for r in both)):
                continue
            first, second = (answers[name][r["model_id"]][qid]["final"] for r in both)
            control, reason = registry.resolve(q["intent"])
            rule = both[0]["rule_attribution"]
            if (reason != "exact" or first["intent"] != q["intent"] or first["values"] != second["values"]
                    or registry.decide(q["intent"], first["values"]).action != "hold"
                    or rule not in RULES or rule != both[1]["rule_attribution"]):
                continue
            level, code = registry._level(q["intent"])
            metric, _ = METRIC_MAP[q["intent"]["metric"]]
            source = registry.records[level, q["intent"]["start"][:7], code, metric]["source"]
            found.append({"run": name, "question_id": qid, "question": q["text"],
                          "model_values": {r["model_id"]: a["values"] for r, a in zip(both, (first, second))},
                          "published_values": {k: v for k, (v, _) in control.items()},
                          "rule": rule, "rule_text": RULES[rule], "source": source})
            families.add(q["family"])
            if len(found) == 5:
                return found
    return found


def study_summary(root, local=None, replay_log=None):
    plan, registry = read_json(root / "run_plan.json"), Registry.load(root / "controls.json")
    questions = {s: load_questions(root / "questions" / f"{s}.json") for s in ("heldout", "dev")}
    results = root / "results"
    recorded = read_json(results / "recorded_evidence.json") if local is None else None
    runs, answers, primary, technical = {}, {}, {}, {}
    for step in plan["steps"]:
        if step["type"] not in ("answers", "rule_update_chain"):
            continue
        name = step["name"]
        if recorded is not None and step["condition"] == "c2_cfr":
            # The follow-up has its own published report and facts section.
            continue
        qs = [q for q in questions[step["split"]] if q["split"] in step.get("splits", (q["split"],))]
        models = plan["pairs"][step["pair"]]
        score_file = (results / "runs" / f"{name}.csv" if local is None else
                      local / "runs" / name / "scores.csv")
        rows = scored_rows(score_file, step, models, qs)
        if local is not None:
            answers[name] = read_json(local / "runs" / name / "answers.json")
        technical[name] = rows
        runs[name] = [r for r in rows if r["scored"]] if step["split"] == "heldout" else rows
        if step["split"] == "heldout" and "splits" not in step:
            primary[name] = runs[name]
        if local is not None and step["type"] == "rule_update_chain":
            # Round 2 ran on diagnosis, then the chains stopped before adding another rule.
            # Include these attempts in the technical audit only.
            for folder in sorted((local / "runs").glob(f"{name}-diagnosis-r*")):
                train_step = step | {"name": folder.name}
                train_qs = [q for q in questions["heldout"] if q["split"] == "diagnosis"]
                technical[folder.name] = scored_rows(folder / "scores.csv", train_step, models, train_qs)
                answers[folder.name] = read_json(folder / "answers.json")

    heldout = {q["id"]: q for q in questions["heldout"] if q["scored"]}
    exposure = Counter()
    for q in heldout.values():
        variants = {VARIANT_RULE[v] for vs in variant_slots(q["intent"]).values() for v in vs}
        exposure.update(variants)
    mutation = read_json(results / "mutation.json")
    q1 = release_analysis(primary, answers, recorded["literal_counts"] if recorded is not None else None)
    replay = (recorded["observed_replay"] if recorded is not None else
              sweep_analysis(parse_replay_sweep(replay_log), runs))
    cause_audit = (recorded["cause_pp_sweep_audit_exploratory"] if recorded is not None else
                   cause_percentage_point_audit(runs, answers, registry))
    q2 = {"observed_replay": replay,
          "agreed_wrong_question_gate": agreed_wrong_gate(q1),
          "offline_mutants": mutation_analysis(mutation),
          "reconciliation_rule_ablations": mutation["rule_ablations"],
          "reconciliation_natural_residual_pp": mutation["natural_residual_pp"],
          "cause_pp_sweep_audit_exploratory": cause_audit}
    grades = (results if local is None else local) / "diagnosis_grades.json"
    diagnosis = diagnosis_analysis(plan, local, grades, recorded["diagnosis"] if recorded is not None else None)
    placement = rule_placement(primary, answers, heldout, recorded["haiku_arm_c_sql_exploratory"] if recorded is not None else None)
    technical_results = (recorded["technical_failures_by_run"] if recorded is not None else
                         technical_analysis(technical, answers))
    cases = (recorded["opening_cases_exploratory"] if recorded is not None else
             opening_cases(primary, answers, heldout, registry))
    return {
        "scored_questions_per_split": dict(Counter(q["split"] for q in heldout.values())),
        "registry_resolves_true_intent": {s: rate(sum(q["split"] == s and registry.resolve(q["intent"])[0] is not None
                                                       for q in heldout.values()),
                                                  sum(q["split"] == s for q in heldout.values())) for s in SPLITS},
        "rule_exposure_potential": {r: exposure[r] for r in ORDER if r in VARIANT_RULE.values()},
        "q1": q1, "q2": q2,
        "q3": accuracy_analysis(primary), "diagnosis": diagnosis,
        "q5": validation_analysis(runs), "q6": placement,
        "technical_failures_by_run": technical_results,
        "opening_cases_exploratory": cases,
    }


def table(headers, rows):
    def line(cells):
        return "| " + " | ".join(str(c).replace("|", "\\|").replace("\n", " ") for c in cells) + " |"

    return [line(headers), line(["---"] * len(headers)), *(line(row) for row in rows), ""]


def fraction(metric, interval=True):
    text = f"{metric['count']}/{metric['n']}"
    if metric["rate"] is None:
        return "—"
    if interval:
        a, b = metric["wilson_95"]
        return f"{text} [{a:.1%}–{b:.1%}]"
    return text


def marked_ranks(marks):
    return ", ".join(f"{rule} ({rank})" for rank, rule in marks) or "—"


def count_text(counts):
    return ", ".join(f"{k} {v}" for k, v in sorted(counts.items())) or "—"


def rule_ranks(mapping):
    return ", ".join(f"{rule} ({', '.join(map(str, ranks))})" for rule, ranks in mapping.items() if ranks) or "—"


def release_markdown(q1):
    lines = [
        "## Release policies and agreement", "",
        "Each policy row covers one model's answers to the pair's questions. Correct and wrong columns "
        "give strict / value-only counts. Abstained and held complete the partition. Unchecked is "
        "a subset of delivered answers. Technical failures appear under held. Pair agreement is "
        "counted once per question, using the frozen declaration and displayed-value comparisons.", "",
    ]
    for name, cohorts in q1.items():
        lines += [f"### {name}", ""]
        for cohort, splits in cohorts.items():
            lines += [f"**{cohort}**", ""]
            rows = []
            for split, result in splits.items():
                pair = result["pair_agreement"]
                c = pair["counts"]
                rows.append([split, pair["n"], c.get("joint_basic", 0), c.get("agreed", 0),
                             fraction(pair["disagreement_given_joint_basic"]),
                             c.get("strict_agreed_wrong", 0), fraction(pair["agreement_on_wrong_per_question"]),
                             fraction(pair["agreement_on_wrong_given_both_values_wrong"]),
                             c.get("same_wrong_values_literal", 0),
                             c.get("same_wrong_values_literal_without_agreement", 0)])
            lines += table(("Split", "Questions", "Both basic", "Agreed", "Disagreed / both basic",
                            "Strict agreed-wrong", "Agreement on wrong value / all",
                            "Agreement on wrong value / both values wrong", "Literally equal wrong values",
                            "Literally equal wrong without policy agreement"), rows)
            rows = []
            for split, result in splits.items():
                n = result["pair_agreement"]["n"]
                for model, measures in result["models"].items():
                    for p, strict in measures["strict"].items():
                        value = measures["value only"][p]
                        rows.append([split, model, n, p, *(f"{strict[b]} / {value[b]}" for b in DELIVERED),
                                     *(strict[b] for b in BUCKETS[2:])])
            lines += table(("Split", "Model", "n", "Policy", "Correct", "Wrong", "Abstained", "Held",
                            "Unchecked"), rows)
        attribution = cohorts[COHORTS[0]]["heldout"]["pair_agreement"]
        lines += [f"Strict agreed-wrong attributions by question. {count_text(attribution['rule_counts'])}.", ""]
        if attribution["agreed_wrong"]:
            lines += table(("Question", "Split", "Pair attribution", "Exact close", "Model attributions and matched variants"),
                           ([a["question_id"], a["split"], a["rule"], a["gate"],
                             "; ".join(f"{m} {d['rule']} ({', '.join(d['variants']) or '—'})"
                                       for m, d in a["models"].items())] for a in attribution["agreed_wrong"]))
    return lines


def sweep_markdown(q2):
    lines = [
        "## Observed detection and offline mutant detectability", "",
        "Observed detection replays the gate on the collected answers. Its denominators are "
        "wrong model answers eligible under basic or agreement before the gate, and those held at exact. "
        "A pair can contribute two model answers to the same question. The mutation analysis uses affected control cells "
        "and the subset that fails the exact check. These units and denominators differ. "
        "For example, M1 probes the operated-only denominator seen in C1. the exact check flags this change in "
        "every affected control cell at exact, while the observed replay also includes questions outside the registry.", "",
        "### Exact detection among agreed-wrong questions", "",
    ]
    lines += table(("Run", "Agreed wrong", "Held / agreed wrong", "Released checked", "Released unchecked",
                    "Mixed", "Exact close by attribution"),
                   ([run, d["n"], fraction(d["held_share"]), d["gate"].get("show", 0),
                     d["gate"].get("unchecked", 0), d["gate"].get("mixed", 0),
                     ", ".join(f"{rule} ({count_text(counts)})" for rule, counts in sorted(d["by_rule"].items())) or "—"]
                    for run, cohorts in q2["agreed_wrong_question_gate"].items() for d in [cohorts[COHORTS[0]]]))
    lines += ["### Observed exact detection among model answers", ""]
    rows = []
    for run, cohorts in q2["observed_replay"].items():
        for measure, detail in cohorts[COHORTS[0]].items():
            for policy, counts in detail["exact"].items():
                rows.append((run, measure, policy, detail["n_model_answers"], counts["wrong_before_close"],
                             counts["held"], counts["released_checked"], counts["released_unchecked"],
                             count_text(counts["gap_attribution"])))
    lines += table(("Run", "Score", "Policy", "Model answers", "Wrong before close", "Wrong held",
                    "Wrong released checked", "Wrong released unchecked", "Attribution of missed wrong"), rows)
    lines += ["### Offline mutation sweep", "",
              "Cells show detected / affected and detected / exact-detectable. The pp thresholds widen "
              "percentage cells only. Counts keep their original tolerances. The rows marked percentages "
              "retain the percentage-only denominator.", ""]
    rows = []
    labels = [tier.label() for tier in SWEEP]
    for name, mutation in q2["offline_mutants"].items():
        tiers = mutation["tiers"]
        rows.append([name, *(f"{fraction(tiers[t]['of_affected'], False)} · "
                             f"{fraction(tiers[t]['of_exact_detectable'], False)}" for t in labels)])
        rows.append([name.split()[0] + " percentages", *(["—"] * 5),
                     *(f"{fraction(tiers[t]['percentage_cells_only']['of_affected'], False)} · "
                       f"{fraction(tiers[t]['percentage_cells_only']['of_exact_detectable'], False)}"
                       for t in labels[5:])])
    lines += table(("Mutant", *labels), rows)
    lines += ["### Observed tolerance sweep", "",
              "Cells show correct / wrong delivered, then wrong held / wrong before close and wrong held / "
              "wrong held at exact. The latter ratios use model answers. Wrong unchecked stays fixed across "
              "tolerances. The exact table and JSON preserve the checked and unchecked breakdown.", ""]
    for run, cohorts in q2["observed_replay"].items():
        lines += [f"**{run}**", ""]
        rows = []
        for cohort, measures in cohorts.items():
            for measure, detail in measures.items():
                for label, values in detail["tiers"].items():
                    rows.append([cohort, measure, detail["n_model_answers"], label,
                                 *(f"{d['correct_delivered']} / {d['wrong_delivered']}; "
                                   f"{fraction(d['of_affected'], False)} · {fraction(d['of_exact_detectable'], False)}"
                                   for d in values.values())])
        lines += table(("Cohort", "Score", "Model answers", "Tolerance", *CLOSE_POLICIES), rows)
    lines += [
        "### Exploratory percentage-point replay audit", "",
        "The frozen gate widens percentage-point tolerance only for metric names ending in `_pct`. "
        "A declaration such as `cause_pct:nas` stays on exact. The table gives additional strict "
        "wrong / correct model answers that would be released by treating those declarations as percentages. "
        "Each cell shows close-only and agreement + close. The original replay is preserved above.", "",
    ]
    tiers = tuple(next(iter(q2["cause_pp_sweep_audit_exploratory"].values())))
    lines += table(("Run", *tiers),
                   ([name, *(" · ".join(f"{p['wrong_delivered']} / {p['correct_delivered']}" for p in data[t].values())
                             for t in tiers)] for name, data in q2["cause_pp_sweep_audit_exploratory"].items()))
    return lines


def accuracy_markdown(q3):
    lines = [
        "## Documentation and reconciled rules", "",
        "Basic delivery uses all assigned questions as its denominator. Brackets show Wilson 95% "
        "intervals. Each McNemar comparison matches the same question within one model, counts all "
        "noncorrect outcomes as incorrect and uses a two-sided exact p-value for description. "
        "Questions sharing families may be correlated.", "",
    ]
    for pair, cohorts in q3.items():
        lines += [f"### {pair} pair", ""]
        for cohort, detail in cohorts.items():
            lines += [f"**{cohort}**", ""]
            lines += table(("Condition", "Model", "Score", "Correct", "Wrong", "Intent-only mismatch"),
                           ([cond, model, measure, fraction(rates["correct_delivered"]),
                             fraction(rates["wrong_delivered"]), fraction(rates["intent_only_mismatch"])]
                            for cond, models in detail["models"].items() for model, data in models.items()
                            for measure, rates in data.items()))
            lines += table(("Comparison", "Model", "Score", "n", "Incorrect → correct", "Correct → incorrect",
                            "Descriptive exact p"),
                           ([comp, model, measure, row["n"], row["incorrect_to_correct"],
                             row["correct_to_incorrect"], f"{row['exact_mcnemar_p_descriptive']:.4g}"]
                            for comp, models in detail["paired_per_question"].items()
                            for model, data in models.items() for measure, row in data.items()))
    return lines


def diagnosis_markdown(diagnosis):
    lines = ["## Rule diagnosis", "", f"Repeat 1 · {diagnosis['status']}", ""]
    if second := diagnosis.get("repeat_2"):
        lines += [f"Repeat 2 · {second['status']} ({second['label']}).", ""]
    lines += table(("Condition", "Mode", "Repeat", "Items", "Candidates", "Top-1 rule or reason skipped"),
                   ([r["condition"], r["mode"], r["repeat"], r["items"], r["candidates"],
                     r["top1"] or r.get("skipped") or r.get("problem")] for r in diagnosis["modes"]))
    if "scores" in diagnosis:
        lines += ["A top-1 or top-3 hit requires a Match to an attributed source rule. "
                  "Numbers in parentheses are ranks. Partial grades are shown separately. "
                  "Outside-source matches in the negative control repeat rules already present in C3.", ""]
        lines += table(("Receipt", "Grader", "Top-1 hit", "Top-3 hit", "Source matches (rank)",
                        "Source partials (rank)", "All partials (rank)", "Invented candidates", "Outside-source matches (exploratory)"),
                       ([name.removesuffix(".json"), g, int(d["top1_match"]), int(d["top3_match"]),
                         rule_ranks(d["match_ranks_by_source_rule"]), rule_ranks(d["partial_ranks_by_source_rule"]),
                         marked_ranks(d["partial_marks_including_outside_source"]), d["invented_candidates"],
                         marked_ranks(d["matches_outside_source_rules_exploratory"])]
                        for name, scores in diagnosis["scores"].items() for g, d in scores.items()))
        negative = next(name for name in diagnosis["scores"] if "-negative-" in name)
        lines += ["Repeat 1's negative control met the no-invention check under all three readings."
                  if all(row["negative_control_no_invented"] for row in diagnosis["scores"][negative].values())
                  else "At least one grading found invention in repeat 1's negative control.", ""]
        if diagnosis["unresolved_exploratory_disagreements"]:
            lines += ["Unresolved outside-source grades are preserved for each grader and receive no resolved credit.", ""]
    lines += table(("Rule update run", "Stop or source", "Rules applied"),
                   ([run, chain.get("stop") or chain["inherited_from"], " ".join(chain["rules"])]
                    for run, chain in diagnosis["rule_update_chains"].items()))
    return lines


def validation_markdown(q5):
    lines = [
        "## Adding the diagnosed rule to unseen questions", "",
        "Validation splits are evaluated separately. Wrong → correct and correct → wrong use strictly "
        "scored delivered answers. Correctness flips also include transitions to or from held and "
        "abstained. A rule update improves the strict score when correct delivered rises. "
        "The unchanged C1 repeat measures sampling variation.", "",
    ]
    for name, comparison in q5.items():
        lines += [f"### {comparison['baseline']} → {name}", ""]
        for cohort, splits in comparison["cohorts"].items():
            rows = []
            for split, models in splits.items():
                for model, d in models.items():
                    n = d["flips"]["strict"]["n"]
                    before, after = (d[k]["strict"] for k in ("before", "after"))
                    rows.append([split, model, n, "yes" if d["correct_delivered_rose"] else "no",
                                 d["wrong_to_correct"], d["correct_to_wrong"],
                                 *(f"{fraction(before[b])} → {fraction(after[b])}"
                                   for b in (*DELIVERED, "abstained")),
                                 *(fraction(d["flips"][m]) for m in MEASURES)])
            lines += [f"**{cohort}**", ""]
            lines += table(("Split", "Model", "n", "Correct rose", "Wrong → correct", "Correct → wrong",
                            "Correct delivered", "Wrong delivered", "Abstained", "Strict flips", "Value flips"), rows)
    return lines


def placement_markdown(q6):
    lines = ["## Rules in views and prompts", "",
             "Arm B bypass means SQLite observed a direct raw outcome-column read in a successfully "
             "executed statement. Arm C enforces view-only access, so bypass is zero by construction "
             "among basic-checked SQL answers. C1 and C3 expose the raw table and have no view-bypass denominator.", ""]
    lines += table(("Run", "Model", "Strict correct", "Value correct", "Semantic bypass"),
                   ([name, model, *(fraction(d["accuracy"][m]["correct_delivered"]) for m in MEASURES),
                     fraction(d["semantic_bypass"]) if d["semantic_bypass"] else "—"]
                    for name, by_model in q6["arms"].items() for model, d in by_model.items()))
    lines += [
        "### Exploratory SQL audit of Haiku's Arm C errors", "",
        "`flight_outcomes` has one row per scheduled operation. `operated = 1` drops cancellations "
        "and diversions before counting. `SUM(operated)` does the same for flight counts or uses the "
        "operated-only denominator in a rate. Some wrong queries use both patterns. The affected on-time "
        "and cancellation/diversion percentages have the same denominator problem. Other cause rates "
        "use late flights as their denominator.", "",
    ]
    lines += table(("Question metric", "Asked", "Wrong", "Operated filter", "SUM(operated)", "Either pattern",
                    "SUM(late) divisor"),
                   ([metric, *counts.values()] for metric, counts in q6["haiku_arm_c_sql_exploratory"].items()
                    if counts["wrong"]))
    return lines


def summary_markdown(s):
    lines = [
        "# BTS study results", "",
        "Offline analysis of per-question scores, recorded tolerance replays, diagnostic grades "
        "and altered reference queries. Rates with intervals use 95% Wilson intervals.", "",
        "The full held-out set has "
        + ", ".join(f"{n} {split}" for split, n in s["scored_questions_per_split"].items())
        + ". The diagnosis questions informed the rules applied to the separate validation questions. "
          "The smaller cohorts remove all questions in families C17, C20 and U12.", "",
        "Registry coverage of the requested intent by split. "
        + ", ".join(f"{split} {fraction(r)}" for split, r in s["registry_resolves_true_intent"].items()) + ".", "",
        "Potential rule exposure by held-out question. " + count_text(s["rule_exposure_potential"])
        + ". Counts indicate that an attribution variant applies to an intent. "
          "They can include questions whose answer is unchanged by that variant. R9, R10 and R12 "
          "have no such intervention in the value attribution harness.", "",
    ]
    lines += release_markdown(s["q1"])
    lines += sweep_markdown(s["q2"])
    lines += accuracy_markdown(s["q3"])
    lines += diagnosis_markdown(s["diagnosis"])
    lines += validation_markdown(s["q5"])
    lines += placement_markdown(s["q6"])
    lines += ["## Technical failures by run", "",
              "Final scoring categories are recorded in the frozen replay. The exploratory cause audit "
              "tags an empty or null/nonnumeric result with a compact 2025/2026 date literal as R12. "
              "The frozen attribution only tags compact-date empty results. Failures before SQL, such "
              "as invalid intents, retain their scorer categories.", ""]
    lines += table(("Run", "Model", "n", "Failed", "Scorer categories", "Cause audit", "Frozen R12 tags"),
                   ([run, model, d["n"], d["technical_failures"], count_text(d["scorer_categories"]),
                     count_text(d["cause_audit_exploratory"]), d["r12_frozen_tags"]]
                    for run, models in s["technical_failures_by_run"].items() for model, d in models.items()))
    lines += ["## Opening cases (exploratory)", "",
              "Selected from validation-time C1 cases with literal equality, one published cell, a "
              "shared rule attribution, and agreement on the intended declaration. Each row uses a different family.", ""]
    lines += table(("Question", "Model values", "DOT published value", "Attributed rule", "Source"),
                   ([case["question"], ", ".join(f"{m} {d['total']:.10g}" for m, d in case["model_values"].items()),
                     case["published_values"]["total"], f"{case['rule']} {case['rule_text']}",
                     f"[Table {case['source']['table']}, p. {case['source']['page']}]({case['source']['url']})"]
                    for case in s["opening_cases_exploratory"]))
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local", type=Path, help="local response directory for a new analysis")
    parser.add_argument("--replay-log", type=Path, help="tolerance sweep output for a new analysis")
    parser.add_argument("--out", type=Path, default=HERE / "results")
    args = parser.parse_args()
    if bool(args.local) != bool(args.replay_log):
        parser.error("--local and --replay-log must be used together")
    if args.local is not None and args.out.resolve() == HERE / "results":
        parser.error("use --out to keep the published results when analyzing a new collection")
    summary = study_summary(HERE, args.local, args.replay_log)
    output = args.out
    output.mkdir(parents=True, exist_ok=True)
    (output / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True, ensure_ascii=False) + "\n")
    (output / "summary.md").write_text(summary_markdown(summary))
    print(summary["diagnosis"]["status"])
    if second := summary["diagnosis"].get("repeat_2"):
        print(f"Diagnosis repeat 2: {second['status']} ({second['label']})")
    print(f"Wrote {output / 'summary.json'} and {output / 'summary.md'}")


if __name__ == "__main__":
    main()

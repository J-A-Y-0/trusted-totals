"""Rebuild the article's numerical facts and worked examples from released evidence.

If a BTS database is available, check the dataset totals and the August example
directly. Use --local or BTS_LOCAL to point to the directory containing it.
"""

import argparse
import csv
import json
import os
import re
import sqlite3
from collections import Counter
from contextlib import closing
from decimal import Decimal
from pathlib import Path

from reconcile import ON_TIME
from analyze import candidate_marks, pair_agreement, scored_rows
from gate import Registry, exact_tol
from reference import load_questions, variant_sets
from rules import VARIANT_RULE

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
SUMMARY = "results/summary.json"
EXAMPLES = "results/article_examples.json"
FULL = "including C17/C20/U12"
EXCLUDED = "excluding C17/C20/U12"
SMALL_C1 = "small-c1-heldout"
SMALL_C3 = "small-c3-heldout"
MID_C1 = "mid-c1-heldout"
HAIKU, LUNA = "claude-haiku-5-5", "gpt-6-luna"
SONNET, SOL = "claude-sonnet-5-5", "gpt-6-sol"
MODEL_NAMES = {
    HAIKU: "Claude Haiku 5.5", LUNA: "GPT-6 Luna",
    SONNET: "Claude Sonnet 5.5", SOL: "GPT-6 Sol",
}
RELATIVE_TIERS = ("0.001", "0.005", "0.01", "0.02")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def emit(label, value, source):
    if type(value) is int:
        value = f"{value:,}"
    print(f"{label} = {value}  # {source}")


def national_controls(controls, month):
    return {c["metric"]: c for c in controls if c["month"] == month and c["scope"]["level"] == "all"}


def opening(summary, controls):
    case = next(c for c in summary["opening_cases_exploratory"] if c["rule"] == "R2"
                and "all carriers in August 2025" in c["question"] and c["run"] == SMALL_C1)
    national = national_controls(controls, "2025-08")
    official = case["published_values"]["total"]
    scheduled = national["total_records"]["value"]
    cancelled = national["cancelled"]["value"]
    diverted = national["diverted"]["value"]
    on_time = national["on_time"]["value"]
    operated = scheduled - cancelled - diverted
    models = {model: case["model_values"][model]["total"] for model in (HAIKU, LUNA)}
    assert round(100 * on_time / scheduled, 2) == official == national["on_time_pct"]["value"]
    assert all(round(value, 2) == round(100 * on_time / operated, 2) for value in models.values())
    return scheduled, cancelled, diverted, on_time, operated, official, models


def agreement_outcomes(summary):
    pair = summary["q1"][SMALL_C1][FULL]["heldout"]["pair_agreement"]
    counts = pair["counts"]
    return {
        "Agreed correct": counts["agreed"] - counts["strict_agreed_wrong"],
        "Agreed wrong": counts["strict_agreed_wrong"],
        "Disagreed": counts["joint_basic_disagreed"],
        "Failed or abstained": pair["n"] - counts["joint_basic"],
    }


def agreed_wrong_gate(summary, cohort=FULL):
    return summary["q2"]["agreed_wrong_question_gate"][SMALL_C1][cohort]


def mutation_counts(mutant):
    return [mutant["exact_detected"], *(mutant["rel"][tier][0] for tier in RELATIVE_TIERS)]


def dataset_facts(local, controls, reconciliation, mutation, usage):
    db = (local / "bts2025.sqlite").resolve()
    from load_sqlite import KEEP

    sources = load(HERE / "sources.json")["files"]
    august_cells = national_controls(controls, "2025-08")
    scheduled, cancelled, diverted, on_time = (august_cells[m]["value"] for m in
                                                ("total_records", "cancelled", "diverted", "on_time"))
    expected = (sum(item["rows"] for item in sources.values()), len(KEEP), usage["iso_date_example_present"])
    expected_august = scheduled, cancelled, diverted, on_time, scheduled - cancelled - diverted
    if db.exists():
        with closing(sqlite3.connect(f"{db.as_uri()}?mode=ro", uri=True)) as con:
            rows, = con.execute("SELECT COUNT(*) FROM flights").fetchone()
            columns, = con.execute("SELECT COUNT(*) FROM pragma_table_info('flights')").fetchone()
            august = con.execute(f"""
                SELECT COUNT(*), SUM(Cancelled), SUM(Diverted), {ON_TIME},
                       SUM(Cancelled = 0 AND Diverted = 0)
                FROM flights
                WHERE FlightDate >= '2025-08-01' AND FlightDate < '2025-09-01'
            """).fetchone()
            iso_dates, = con.execute("""
                SELECT EXISTS(SELECT 1 FROM flights WHERE FlightDate = '2025-08-01')
                   AND NOT EXISTS(SELECT 1 FROM flights WHERE FlightDate = '20250801')
            """).fetchone()
        assert (rows, columns, bool(iso_dates)) == expected
        assert tuple(august) == expected_august
    emit("BTS scheduled-flight rows", expected[0], "sources.json")
    emit("BTS columns kept", expected[1], "load_sqlite.py")
    emit("ISO-date example present and compact equivalent absent", expected[2], "results/measured_usage.json")

    months = {c["month"] for c in controls}
    assert months == set(load(HERE / "sources.json")["files"]) == set(reconciliation["months"])
    emit("Flight data year", min(months)[:4], "sources.json; controls.json")
    emit("Months of BTS flight data", len(months), "sources.json")
    emit("Monthly DOT reports represented", len({c["source"]["report"] for c in controls}), "controls.json")
    carriers = {c["scope"]["DOT_ID_Reporting_Airline"] for c in controls if c["scope"]["level"] == "carrier"}
    emit("Reporting carriers in Table 7A", len(carriers), "controls.json")
    airports_per_month = {
        len({c["scope"]["Dest"] for c in controls
             if c["scope"]["level"] == "arrival_airport" and c["month"] == month})
        for month in months
    }
    airport_count, = airports_per_month
    emit("Arrival airports per monthly Table 2A", airport_count, "controls.json")
    assert len(controls) == reconciliation["cells"]
    emit("Published control cells", len(controls), "controls.json; results/reconciliation.json")
    revised = sum("revised" in c["source"]["report"].casefold() for c in controls)
    emit("Published control cells from revised report titles", f"{revised:,}/{len(controls):,}",
         "controls.json, report title contains revised")
    shape = {}
    for level in ("table_7a", "arrival_airport"):
        cells = [c for c in controls if (c["scope"]["level"] != "arrival_airport") == (level == "table_7a")]
        rows = {json.dumps(c["scope"], sort_keys=True) for c in cells}
        shape[level] = (len(rows), len({c["metric"] for c in cells}), len({c["month"] for c in cells}))
        assert len(cells) == shape[level][0] * shape[level][1] * shape[level][2]
    (rows_7a, metrics_7a, months_7a), (airports, metrics_2a, months_2a) = shape["table_7a"], shape["arrival_airport"]
    assert rows_7a * metrics_7a * months_7a + airports * metrics_2a * months_2a == len(controls)
    emit("Published control cells breakdown",
         f"{len(controls):,} = {rows_7a}×{metrics_7a}×{months_7a} + {airports}×{metrics_2a}×{months_2a}",
         "controls.json; Table 7A rows (carriers plus national) × metrics × months + Table 2A airports × metrics × months")
    checked = reconciliation["matched"]
    failures = reconciliation["mismatches"]
    assert checked + len(failures) == len(controls)
    emit("Reference cells matching at printed precision", checked, "results/reconciliation.json")
    emit("Reference cells failing the printed-precision check", len(failures), "results/reconciliation.json")
    r6 = next(r for r in mutation["rule_ablations"] if r["rule"].startswith("R6 "))
    emit("Additional failures without rounding apportioned counts before rates",
         r6["failing_cells"] - len(failures), "results/mutation.json R6 ablation minus baseline failures")
    emit("Total failures without rounding apportioned counts before rates",
         r6["failing_cells"], "results/mutation.json R6 ablation")
    return expected_august


def question_facts(summary, questions):
    splits = Counter(q["split"] for q in questions)
    assert splits == summary["scored_questions_per_split"]
    emit("Questions in full cohort", len(questions), "questions/heldout.json")
    families = Counter(q["family"] for q in questions)
    emit("Question families", len(families), "questions/heldout.json")
    for size, count in sorted(Counter(families.values()).items()):
        emit(f"Question families of size {size}", count, "questions/heldout.json, grouped by family")
    for split in ("diagnosis", "validation_time", "validation_semantic"):
        emit(f"Questions in {split}", splits[split], "questions/heldout.json")
    emit("Validation questions", splits["validation_time"] + splits["validation_semantic"],
         "questions/heldout.json, validation_time plus validation_semantic")
    ambiguous = [q for q in questions if q["definition_dependent"]]
    emit("Definition-dependent questions", len(ambiguous), "questions/heldout.json; vocab.py, C17/C20/U12")
    emit("Definition-dependent families", len({q["family"] for q in ambiguous}), "questions/heldout.json")
    spot_checks = load(RESULTS / "uncovered_truth.json")["check"]
    matches = [r["match"] for r in spot_checks]
    matches += [r["arrivals_match"] for r in spot_checks if "arrivals_match" in r]
    emit("Reference spot-check values outside the registry", len(matches), "results/uncovered_truth.json")
    emit("Reference spot-check values matching DOT", sum(matches), "results/uncovered_truth.json")
    summed = sum("months" in r for r in spot_checks)
    emit("Reference spot checks using quarterly sums of published counts", summed, "results/uncovered_truth.json")
    emit("Reference spot-check values compared with a single printed DOT number", len(matches) - summed,
         "results/uncovered_truth.json, spot-check values minus quarterly sums")
    coverage = summary["registry_resolves_true_intent"]
    emit("Questions whose intended scope matches the registry", sum(d["count"] for d in coverage.values()),
         f"{SUMMARY}, registry_resolves_true_intent over all splits")


def opening_facts(summary, controls, august_db, usage, example):
    scheduled, cancelled, diverted, on_time, operated, official, models = opening(summary, controls)
    assert (scheduled, cancelled, diverted, on_time, operated) == august_db
    source = "controls.json, August 2025 Table 7A"
    emit("August national DOT table", "7A", "controls.json, August reporting month")
    for label, value in (
        ("scheduled flights", scheduled), ("cancellations", cancelled), ("diversions", diverted),
        ("on-time arrivals", on_time), ("operated flights", operated),
    ):
        emit(f"August national {label}", value, source)
    emit("August national DOT on-time rate", f"{official:.2f}%", source)
    record = national_controls(controls, "2025-08")["on_time_pct"]
    emit("August national on_time_pct registry record", json.dumps(record), "controls.json")
    emit("Baseline API run month", usage["baseline_run_month"], "results/measured_usage.json")
    question_id = example["question_id"]
    case = next(c for c in summary["opening_cases_exploratory"]
                if c["question_id"] == question_id and c["run"] == SMALL_C1)
    assert example["run"] == case["run"] and set(example["sql"]) == set(models)
    assert all(case["model_values"][model]["total"] == value for model, value in models.items())
    for model, value in models.items():
        emit(f"August national {MODEL_NAMES[model]} on-time rate", f"{value:.2f}%",
             f"{SUMMARY}, opening_cases_exploratory")
        emit(f"August national {MODEL_NAMES[model]} final SQL ({question_id})", example["sql"][model], EXAMPLES)
    july = next(c for c in summary["opening_cases_exploratory"] if "inbound aircraft" in c["question"])
    published = july["published_values"]["total"]
    assert published == national_controls(controls, "2025-07")["late_aircraft_delay_pct"]["value"]
    for model in (HAIKU, LUNA):
        emit(f"July national {MODEL_NAMES[model]} late-aircraft rate", f"{july['model_values'][model]['total']:.2f}%",
             f"{SUMMARY}, opening_cases_exploratory")
    emit("July national DOT late-aircraft rate", f"{published:.2f}%", "controls.json, July 2025 Table 7A")


def release_facts(summary, heldout):
    q1 = summary["q1"]
    small = q1[SMALL_C1][FULL]
    pair = small["heldout"]["pair_agreement"]["counts"]
    source = f"{SUMMARY}, release policies small C1, full cohort"
    for name, value in agreement_outcomes(summary).items():
        emit(f"Small pair {name.lower()}", value, source)
    for label, key in (
        ("both passed basic checks", "joint_basic"),
        ("both values wrong", "both_values_wrong"),
        ("agreed wrong with numerically equal values", "same_wrong_values_literal"),
    ):
        emit(f"Small pair {label}", pair[key], source)
    diagnosis = small["diagnosis"]["pair_agreement"]["counts"]
    emit("Small pair diagnosis questions both passed", diagnosis["joint_basic"], f"{source}, diagnosis split")
    emit("Small pair diagnosis questions both agreed", diagnosis["agreed"], f"{source}, diagnosis split")
    mid = q1[MID_C1][FULL]["heldout"]["pair_agreement"]
    emit("Mid pair agreed wrong", mid["counts"]["strict_agreed_wrong"], f"{SUMMARY}, release policies mid C1, full cohort")
    emit("Mid pair agreed wrong attributed to airport arrival definition",
         mid["rule_counts"]["R8"], f"{SUMMARY}, release policies mid C1, full cohort")

    gate = agreed_wrong_gate(summary)
    gate_source = f"{SUMMARY}, tolerance replay agreed_wrong_question_gate, small C1, full cohort"
    for rule in ("R2", "R4", "unknown/multiple"):
        held = gate["by_rule"][rule].get("hold", 0)
        unchecked = gate["by_rule"][rule].get("unchecked", 0)
        emit(f"Small pair agreed wrong attributed to {rule}", held + unchecked, gate_source)
        emit(f"Small pair {rule} held by exact check", held, gate_source)
        emit(f"Small pair {rule} released unchecked", unchecked, gate_source)
    emit("Small pair agreed wrong held by exact check", gate["gate"]["hold"], gate_source)
    emit("Small pair held agreed wrong attributed to R2", f"{gate['by_rule']['R2']['hold']}/{gate['gate']['hold']}",
         gate_source)
    r4 = [heldout[q["question_id"]]["intent"] for q in small["heldout"]["pair_agreement"]["agreed_wrong"]
          if q["rule"] == "R4"]
    assert len(r4) == gate["by_rule"]["R4"].get("hold", 0) + gate["by_rule"]["R4"].get("unchecked", 0)
    r4_source = f"{source}, agreed_wrong questions attributed to R4; questions/heldout.json intents"
    for metric, count in sorted(Counter(i["metric"] for i in r4).items()):
        emit(f"Small pair R4 agreed wrong asking {metric}", count, r4_source)
    for scope, count in sorted(Counter(i["scope"] for i in r4).items()):
        emit(f"Small pair R4 agreed wrong with scope {scope}", count, r4_source)
    emit("Small pair agreed wrong released unchecked", gate["gate"]["unchecked"], gate_source)
    filtered = agreed_wrong_gate(summary, EXCLUDED)
    emit("Small pair agreed wrong without definition-dependent families", filtered["n"],
         f"{SUMMARY}, tolerance replay agreed_wrong_question_gate, excluding C17/C20/U12")
    emit("Small pair agreed wrong held without definition-dependent families", filtered["gate"]["hold"],
         f"{SUMMARY}, tolerance replay agreed_wrong_question_gate, excluding C17/C20/U12")

    for model in (HAIKU, LUNA):
        policies = small["heldout"]["models"][model]["strict"]
        for policy in ("basic", "agreement", "agreement_close", "close_only", "lookup_first"):
            row = policies[policy]
            for field in ("correct_delivered", "wrong_delivered", "held", "abstained"):
                emit(f"{MODEL_NAMES[model]} {policy} {field}", row[field], source)
        lookup = policies["lookup_first"]
        emit(f"{MODEL_NAMES[model]} lookup_first total released",
             lookup["correct_delivered"] + lookup["wrong_delivered"], source)
    scores_path = RESULTS / "runs" / f"{SMALL_C1}.csv"
    with scores_path.open(encoding="utf-8", newline="") as file:
        released = Counter(r["model_id"] for r in csv.DictReader(file)
                           if r["lookup_first"] == "wrong_delivered" and r["lookup_first_unchecked"] == "True")
    for model in (HAIKU, LUNA):
        emit(f"{MODEL_NAMES[model]} lookup-first wrong releases that were unchecked", released[model],
             f"results/runs/{scores_path.name}, full cohort")
    # In this exploratory replay, use the published value when a control resolves.
    with scores_path.open(encoding="utf-8", newline="") as file:
        single = Counter((r["model_id"], r["lookup_first"] if r["control_resolved"] == "True" else r["basic"])
                         for r in csv.DictReader(file) if r["scored"] == "True")
    for model in (HAIKU, LUNA):
        for field in ("correct_delivered", "wrong_delivered", "held", "abstained"):
            emit(f"{MODEL_NAMES[model]} single-model lookup-first replay {field}", single[model, field],
                 f"results/runs/{scores_path.name}, full cohort; exploratory replay")


def lookup_replay_facts(summary, controls, heldout, declarations):
    scored = []
    for path in sorted((RESULTS / "runs").glob("*.csv")):
        if path.stem not in summary["technical_failures_by_run"]:
            continue  # Preserve the original lookup-replay cohort.
        with path.open(encoding="utf-8", newline="") as file:
            scored.extend(row for row in csv.DictReader(file) if row["scored"] == "True")

    c3 = Counter((row["model_id"], row["lookup_first"]) for row in scored if row["run"] == SMALL_C3)
    for model in (HAIKU, LUNA):
        assert sum(count for (model_id, _), count in c3.items() if model_id == model) == len(heldout)
        for field in ("correct_delivered", "wrong_delivered", "held"):
            emit(f"{SMALL_C3} {MODEL_NAMES[model]} lookup_first {field}", c3[model, field],
                 f"results/runs/{SMALL_C3}.csv, scored rows")

    columns = ("run", "model_id", "question_id")
    wrong = {tuple(row[field] for field in columns): row for row in scored
             if row["intent_correct"] == "False" and row["control_resolved"] == "True"}
    declared = {tuple(case[field] for field in columns): case["intent"] for case in declarations}
    assert wrong.keys() == declared.keys() and len(declared) == len(declarations)
    emit("Wrong declarations resolving to published totals", f"{len(wrong):,}/{len(scored):,}",
         "results/runs/*.csv, original study scored rows")
    for question_id in sorted({row["question_id"] for row in wrong.values()}):
        q = heldout[question_id]
        emit(f"{question_id} question", q["text"], "questions/heldout.json")
        emit(f"{question_id} intended scope", q["intent"]["scope"], "questions/heldout.json")

    registry = Registry({"controls": controls})
    for (run, model, question_id), row in wrong.items():
        intent = declared[run, model, question_id]
        expected = heldout[question_id]["intent"]
        control, reason = registry.resolve(intent)
        assert intent != expected and control is not None
        assert registry.resolve(expected)[0] != control
        published = {key: value for key, (value, _) in control.items()}
        emit(f"{run} {MODEL_NAMES[model]} {question_id} wrong declaration",
             f"scope={intent['scope']}; gate={row['gate_decision']}; lookup_first={row['lookup_first']}; "
             f"lookup_first_value_correct={row['lookup_first_value_correct']}; published {reason}={json.dumps(published)}",
             f"results/runs/{run}.csv; {EXAMPLES}; controls.json")


def attribution_facts(questions):
    intents = [q["intent"] for q in questions]
    singles = set().union(*(s for i in intents for s in variant_sets(i)))
    pairs = {s for i in intents for s in variant_sets(i, pairs=True)}
    assert singles == set(VARIANT_RULE)
    source = "rules.VARIANT_RULE; reference.variant_sets over the held-out question intents"
    emit("Attribution variants, single", len(singles), f"{source} (M1–M9, R2a and R6 ablations, R5op, R8op)")
    emit("Attribution variant pairs used", len(pairs), f"{source}, pairs across different slots")
    emit("Attribution variants including pairs", len(singles) + len(pairs), source)


def tolerance_facts(controls, mutation):
    national = national_controls(controls, "2025-08")
    for metric in ("on_time_pct", "total_records", "late_aircraft_delay"):
        emit(f"Table 7A {metric} comparison allowance", f"{exact_tol(national[metric]):.3f}",
             "gate.py exact_tol; controls.json, printed precision")
    emit("Altered reference queries", len(mutation["mutants"]), "results/mutation.json")
    for mutant in mutation["mutants"]:
        label = mutant["mutant"].split()[0]
        emit(f"{label} affected cells", mutant["affected"], "results/mutation.json, all control cells")
        labels = ["exact", *(f"{100 * float(tier):g}% relative" for tier in RELATIVE_TIERS)]
        for tolerance, count in zip(labels, mutation_counts(mutant), strict=True):
            emit(f"{label} cells flagged at {tolerance}", count, "results/mutation.json")
    denominator = next(m for m in mutation["mutants"] if m["mutant"].startswith("M1 "))
    emit("Operated-denominator median effect", f"{denominator['effect_pp_median']:.4f} pp",
         "results/mutation.json, M1 affected percentage cells")


def validation_facts(summary):
    for cohort in (FULL, EXCLUDED):
        for run, models in (("small-rule-update-c1", (HAIKU, LUNA)), ("mid-rule-update-c1", (SONNET,))):
            for split in ("validation_time", "validation_semantic"):
                for model in models:
                    data = summary["q5"][run]["cohorts"][cohort][split][model]
                    before = data["before"]["strict"]["correct_delivered"]
                    after = data["after"]["strict"]["correct_delivered"]
                    wrong = data["after"]["strict"]["wrong_delivered"]["count"]
                    cohort_label = "full" if cohort == FULL else "without definition-dependent families"
                    label = f"rule update {MODEL_NAMES[model]} {split} ({cohort_label})"
                    source = f"{SUMMARY}, validation {run}, {cohort}"
                    emit(f"{label} questions", after["n"], source)
                    emit(f"{label} correct before", before["count"], source)
                    emit(f"{label} correct after", after["count"], source)
                    emit(f"{label} wrong released after", wrong, source)
                    emit(f"{label} correct to wrong released", data["correct_to_wrong"], source)
    repeat = summary["q5"]["small-c1-repeat"]["cohorts"][FULL]
    for split in ("validation_time", "validation_semantic"):
        for model in (HAIKU, LUNA):
            flips = repeat[split][model]["flips"]["strict"]
            emit(f"No-change repeat {MODEL_NAMES[model]} {split} correctness flips",
                 f"{flips['count']}/{flips['n']}", f"{SUMMARY}, validation small-c1-repeat, full cohort")


def diagnosis_facts(summary, usage):
    for repeat in (1, 2):
        suffix = "" if repeat == 1 else "_r2"
        source = f"results/diagnosis_grades{suffix}.json"
        grades = load(HERE / source)
        grader_ids = ("grader_A", "grader_B")
        for grader in grader_ids:
            emit(f"Diagnosis repeat {repeat} {grader}", grades[grader]["grader"], source)
        graders = [grades[g]["grades"] for g in grader_ids]
        graders = [{g["id"]: g for g in rows} if isinstance(rows, list) else rows for rows in graders]

        def receipt_name(condition, mode):
            return f"small-{condition}-heldout-{mode}-r{repeat}.json"

        diagnosis = summary["diagnosis"]
        modes = {row["receipt"]: row for row in diagnosis["modes"]}
        reconcile = modes[receipt_name("c1", "reconcile")]
        ablate = modes[receipt_name("c1", "ablate")]
        assert reconcile["items"] == ablate["items"]
        emit(f"Diagnosis repeat {repeat} matched C1 items", reconcile["items"],
             f"{SUMMARY}, C1 reconcile and ablate counts")

        def grade_rows(condition, mode):
            return {meta["rank"]: [g[key] for g in graders] for key, meta in grades["key"].items()
                    if meta["receipt"] == receipt_name(condition, mode)}

        graded = grade_rows("c1", "reconcile")
        emit(f"Diagnosis repeat {repeat} graders marking C1 reconcile top-1 R2 Match",
             sum(candidate_marks(g).get("R2") == "Match" for g in graded[1]), source)
        ablate_grades = grade_rows("c1", "ablate")[1]
        # The rubric labels the inverse as No match, with the reason in prose.
        opposite = [bool(re.search(r"excludes both cancellations|leaves out cancelled and diverted|"
                                    r"reverses R2|opposite of R2", g["reason"], re.I))
                    for g in ablate_grades]
        emit(f"Diagnosis repeat {repeat} graders describing C1 ablate top-1 as opposite to R2",
             sum(opposite), f"{source}, top-1 grader rationales")
        invented = [rank for rank, marks in graded.items() if rank > 1 and
                    all("Invented" in candidate_marks(g).values() for g in marks)]
        emit(f"Diagnosis repeat {repeat} lower-ranked reconcile candidates both graders called Invented",
             len(invented), source)
        negative = grade_rows("c3", "negative")
        emit(f"Diagnosis repeat {repeat} negative-control candidates either grader called Invented",
             sum(any("Invented" in candidate_marks(g).values() for g in marks) for marks in negative.values()),
             source)

        c2_reconcile = modes[receipt_name("c2", "reconcile")]
        emit(f"Diagnosis repeat {repeat} C2 reconcile items", c2_reconcile["items"],
             f"{SUMMARY}, C2 reconcile")
        emit(f"Diagnosis repeat {repeat} C2 reconcile candidates", c2_reconcile["candidates"],
             f"{SUMMARY}, C2 reconcile")
        emit(f"Diagnosis repeat {repeat} C2 reconcile problem", c2_reconcile["problem"] or "none",
             f"{SUMMARY}, C2 reconcile")
        if c2_reconcile["problem"]:
            emit(f"Diagnosis repeat {repeat} C2 reconcile reported output token count",
                 usage["diagnosis_repeat_2_output_tokens"], "results/measured_usage.json")
        if c2_reconcile["top1"]:
            top = grade_rows("c2", "reconcile")[1]
            emit(f"Diagnosis repeat {repeat} graders marking C2 reconcile top-1 R5 Match",
                 sum(candidate_marks(g).get("R5") == "Match" for g in top), source)

        if repeat == 1:
            for run in ("small-rule-update-c1", "mid-rule-update-c1"):
                rules = diagnosis["rule_update_chains"][run]["rules"]
                emit(f"{run} uses the C1 reconcile top-1 rule verbatim", reconcile["top1"] in rules,
                     f"{SUMMARY}, diagnosis rule text and applied rules")


def prompt_and_view_facts(summary):
    c2 = (HERE / "prompts" / "c2.md").read_text(encoding="utf-8")
    quotes = " ".join(line.removeprefix(">") for line in c2.splitlines() if line.startswith(">"))
    emit("C2 quoted methodology word count", len(re.findall(r"\b\w+\b", quotes)),
         "prompts/c2.md, quoted lines only, word-character runs")
    emit("C2 quoted on-time cutoff in minutes", int(re.search(r"operated less than (\d+) minutes", quotes)[1]),
         "prompts/c2.md, DOT report excerpt")
    rules = (HERE / "prompts" / "c3_rules.md").read_text(encoding="utf-8").splitlines()
    emit("Explicit prompt rule entries", sum(line.startswith("- ") for line in rules), "prompts/c3_rules.md")

    c1_pairs = {pair: summary["q3"][pair][FULL]["models"]["c1"] for pair in ("small", "mid")}
    emit("Model pairs in the main comparison", len(c1_pairs), f"{SUMMARY}, prompt comparison, full cohort")
    emit("Models in the main comparison", sum(map(len, c1_pairs.values())), f"{SUMMARY}, prompt comparison, full cohort")
    for condition in ("c1", "c2", "c3", "c1_sentences"):
        for pair in ("small", "mid"):
            conditions = summary["q3"][pair][FULL]["models"]
            for model, results in conditions.get(condition, {}).items():
                emit(f"{condition} {MODEL_NAMES[model]} correct", results["strict"]["correct_delivered"]["count"],
                     f"{SUMMARY}, prompt comparison, full cohort")
    for condition in ("c1", "c2"):
        run = f"mid-{condition}-heldout"
        tech = summary["technical_failures_by_run"][run][SOL]
        compact = sum(n for cause, n in tech["cause_audit_exploratory"].items()
                      if cause.startswith("R12 compact date literal"))
        emit(f"{condition} GPT-6 Sol technical failures", tech["technical_failures"],
             f"{SUMMARY}, technical_failures_by_run")
        emit(f"{condition} GPT-6 Sol failures with compact date literals", compact,
             f"{SUMMARY}, technical_failures_by_run, SQL cause audit")

    q6 = summary["q6"]
    for run in ("small-armb-heldout", "small-armc-heldout"):
        for model, data in q6["arms"][run].items():
            emit(f"{run} {MODEL_NAMES[model]} correct", data["accuracy"]["strict"]["correct_delivered"]["count"],
                 f"{SUMMARY}, rule placement")
            if run == "small-armb-heldout":
                bypass = data["semantic_bypass"]
                emit(f"{run} {MODEL_NAMES[model]} raw outcome column reads", f"{bypass['count']}/{bypass['n']}",
                     f"{SUMMARY}, rule placement, successful auditable executions")
    for metric in ("on_time_pct", "flights_reported", "airport_on_time_pct"):
        data = q6["haiku_arm_c_sql_exploratory"][metric]
        for field in ("asked", "wrong", "either_operated_pattern"):
            emit(f"View-only Haiku {metric} {field}", data[field], f"{SUMMARY}, rule placement SQL audit")
    on_time = q6["haiku_arm_c_sql_exploratory"]
    for field in ("asked", "wrong"):
        emit(f"View-only Haiku all on-time metrics {field}",
             on_time["on_time_pct"][field] + on_time["airport_on_time_pct"][field],
             f"{SUMMARY}, rule placement SQL audit, on_time_pct plus airport_on_time_pct")
    view_gaps = summary["q2"]["observed_replay"]["small-armc-heldout"][FULL]["strict"]["exact"]["close_only"]
    for field in ("wrong_before_close", "held", "released_unchecked", "released_checked"):
        emit(f"View-only close replay {field}", view_gaps[field], f"{SUMMARY}, tolerance replay, paired models pooled")
    for label, count in view_gaps["gap_attribution"].items():
        emit(f"View-only close replay gap: {label}", count, f"{SUMMARY}, tolerance replay, paired models pooled")


def cost_facts(usage):
    source = "results/measured_usage.json, recorded request aggregates"
    total = Decimal(usage["total_usd"])
    emit("Total API requests", usage["request_count"], source)
    emit("Total API spend", f"${total:.9f}", source)
    emit("Total API spend to cents", f"${total:.2f}", source)
    for pair, models in (("small", (HAIKU, LUNA)), ("mid", (SONNET, SOL))):
        costs = []
        for condition in ("c1", "c2", "c3"):
            run = f"{pair}-{condition}-heldout"
            for model in models:
                name = MODEL_NAMES[model]
                record = usage["by_run_and_model"][run][name]
                cost = Decimal(record["usd"])
                costs.append(cost)
                emit(f"{run} {name} actual API spend", f"${cost:.9f}", source)
                for label, field in (("input tokens", "input_tokens"), ("cached input tokens read", "cached_tokens"),
                                     ("cache write tokens", "cache_write_tokens")):
                    emit(f"{run} {name} {label}", record[field], source)
        for label, value in (("minimum", min(costs)), ("maximum", max(costs))):
            emit(f"{pair} pair per-model run {label} to cents", f"${value:.2f}", source)
    bench = load(RESULTS / "bench.json")
    emit("Local typical-query median", f"{bench['typical_query_median_s']:.2f} s",
         "results/bench.json, recorded query timing")
    emit("Queries in the local typical-query benchmark", len(bench["typical_queries"]), "results/bench.json")


def cfr_facts(summary, usage, questions):
    print("\n## CFR definition baseline")
    plan = load(HERE / "run_plan.json")
    models = plan["pairs"]["small"]
    metrics = {q["id"]: q["intent"]["metric"].split(":")[0] for q in questions if q["scored"]}
    metric_counts = Counter(metrics.values())
    emit("Non-airport on-time questions", metric_counts["on_time_pct"], "questions/heldout.json")

    # These aggregates require original SQL, answer values or request accounting.
    report = "results/cfr-baseline.md"
    denominator_categories = ("all scheduled", "operated only or subset", "other or unauditable")
    denominator_counts = {
        "c1": {HAIKU: (1, 25, 1), LUNA: (2, 25, 0)},
        "c2": {HAIKU: (7, 20, 0), LUNA: (5, 22, 0)},
        "c2_cfr": {HAIKU: (7, 20, 0), LUNA: (5, 22, 0)},
        "c3": {HAIKU: (27, 0, 0), LUNA: (27, 0, 0)},
    }
    cfr_spend = {HAIKU: Decimal("0.079786200"), LUNA: Decimal("0.055348925")}
    cfr_requests = 192
    for condition in denominator_counts:
        run = f"small-{condition.replace('_', '')}-heldout"
        step = next(step for step in plan["steps"] if step["name"] == run)
        source = f"results/runs/{run}.csv"
        rows = [r for r in scored_rows(HERE / source, step, models, questions) if r["scored"]]
        paired = pair_agreement(rows, None, None)["counts"]
        emit(f"{run} agreed wrong", paired["agreement_on_wrong"], source)
        if condition == "c2_cfr":
            emit(f"{run} identical wrong values", 31, f"{report}, recorded value matches")
        else:
            original = summary["q1"][run][FULL]["heldout"]["pair_agreement"]["counts"]
            emit(f"{run} identical wrong values", original.get("same_wrong_values_literal", 0), SUMMARY)
        for model in models:
            label = f"{run} {MODEL_NAMES[model]}"
            scored = [r for r in rows if r["model_id"] == model]
            correct = [r for r in scored if r["outcome"] == "correct"]
            emit(f"{label} correct", f"{len(correct)}/{len(scored)}", source)
            correct_by_metric = Counter(metrics[r["question_id"]] for r in correct)
            for metric in ("on_time_pct", "cause_pct", "cause_count"):
                emit(f"{label} {metric} correct", f"{correct_by_metric[metric]}/{metric_counts[metric]}", source)
            counts = denominator_counts[condition][model]
            assert sum(counts) == metric_counts["on_time_pct"]
            for category, count in zip(denominator_categories, counts, strict=True):
                emit(f"{label} denominator {category}", count, f"{report}, recorded SQL audit")
        if condition == "c2_cfr":
            spend_source = f"{report}, recorded request aggregates"
            for model in models:
                emit(f"{run} {MODEL_NAMES[model]} API spend", f"${cfr_spend[model]:.9f}", spend_source)
            total = sum(cfr_spend.values())
            emit(f"{run} requests", cfr_requests, spend_source)
            emit(f"{run} total API spend", f"${total:.9f}", spend_source)
            combined_source = f"results/measured_usage.json; {report}"
            emit("Combined API requests", usage["request_count"] + cfr_requests, combined_source)
            emit("Combined API spend to cents", f"${Decimal(usage['total_usd']) + total:.2f}", combined_source)

    for model, flips in ((HAIKU, 3), (LUNA, 4)):
        for change in ("gained", "lost"):
            emit(f"C2 to CFR {MODEL_NAMES[model]} scheduled denominators {change}",
                 flips, f"{report}, recorded paired SQL audit")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local", type=Path, default=os.environ.get("BTS_LOCAL"),
                        help="directory containing the optional BTS SQLite database")
    selected = parser.parse_args().local
    local = selected.expanduser() if selected is not None else HERE / "_local"
    if selected is not None and not (local / "bts2025.sqlite").is_file():
        parser.error(f"no bts2025.sqlite in {local}")

    summary = load(RESULTS / "summary.json")
    controls = load(HERE / "controls.json")["controls"]
    questions = load_questions(HERE / "questions" / "heldout.json")
    heldout = {q["id"]: q for q in questions}
    reconciliation = load(RESULTS / "reconciliation.json")
    mutation = load(RESULTS / "mutation.json")
    usage = load(RESULTS / "measured_usage.json")
    examples = load(HERE / EXAMPLES)
    august = dataset_facts(local, controls, reconciliation, mutation, usage)
    question_facts(summary, questions)
    opening_facts(summary, controls, august, usage, examples["opening_sql"])
    release_facts(summary, heldout)
    lookup_replay_facts(summary, controls, heldout, examples["wrong_declaration_intents"])
    attribution_facts(questions)
    tolerance_facts(controls, mutation)
    diagnosis_facts(summary, usage)
    validation_facts(summary)
    prompt_and_view_facts(summary)
    cost_facts(usage)
    cfr_facts(summary, usage, questions)


if __name__ == "__main__":
    main()

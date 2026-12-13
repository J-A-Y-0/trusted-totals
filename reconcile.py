"""reference: reconcile reference SQL against the official ATCR controls, then run real SQL mutants.

Run from the repo root (after download.py, load_sqlite.py; parse_atcr.py has written controls.json):
    python3 reconcile.py
Prints the reconciliation and mutation tables and writes aggregate results to results/.

Comparison rule ("exact", the reference pass rule, fixed before the first run):
  * plain counts (total_records, on_time, cancelled, diverted, airport arrivals): equal;
  * delay-cause counts, which ATCR prints as whole numbers of apportioned flights: the reference
    fractional count rounds to the printed integer (|ref - printed| <= 0.5);
  * percentages: within half a unit of the printed precision (0.005 for Table 7A, 0.05 for Table 2A).
No tolerance is widened to absorb a gap; every failure is listed and classified in EXPLAINED below.
"""
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runner import connect, run_sql  # noqa: E402

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
CONTROLS = json.loads((HERE / "controls.json").read_text())

CAUSES = ["carrier_delay", "weather_delay", "nas_delay", "security_delay", "late_aircraft_delay"]
CAUSE_COL = dict(zip(CAUSES, ["CarrierDelay", "WeatherDelay", "NASDelay", "SecurityDelay", "LateAircraftDelay"]))
MINUTES = "(CarrierDelay + WeatherDelay + NASDelay + SecurityDelay + LateAircraftDelay)"

# ---------------------------------------------------------------- reference SQL
def cause_count(col):
    # Each late flight counts once in total, split across causes by its share of reported delay minutes.
    return f"SUM(CASE WHEN ArrDel15 = 1 THEN {col} * 1.0 / NULLIF({MINUTES}, 0) END)"


ON_TIME = "SUM(Cancelled = 0 AND Diverted = 0 AND COALESCE(ArrDel15, 0) = 0)"
CARRIER_METRICS = {
    "total_records": "COUNT(*)",
    "on_time": ON_TIME,
    "cancelled": "SUM(Cancelled = 1)",
    "diverted": "SUM(Diverted = 1)",
    **{c: cause_count(CAUSE_COL[c]) for c in CAUSES},
}
# ATCR computes each cause % from the cause count already rounded to a whole flight (rule R6).
CARRIER_PCTS = {m + "_pct": (f"100.0 * ROUND({expr}) / COUNT(*)" if m in CAUSES else f"100.0 * {expr} / COUNT(*)")
                for m, expr in CARRIER_METRICS.items() if m != "total_records"}


def carrier_sql(key):
    cols = ",\n  ".join(f"{e} AS {m}" for m, e in {**CARRIER_METRICS, **CARRIER_PCTS}.items())
    group = "month" if key == "'ALL'" else f"month, {key}"
    return (f"SELECT substr(FlightDate, 1, 7) AS month, {key} AS k,\n  {cols}\n"
            f"FROM flights\nGROUP BY {group}")


REFERENCE = {
    "carrier": carrier_sql("Reporting_Airline"),
    "all": carrier_sql("'ALL'"),
    "arrival_airport": ("SELECT substr(FlightDate, 1, 7) AS month, Dest AS k,\n"
                        "  COUNT(*) AS arrivals,\n"
                        f"  100.0 * {ON_TIME} / COUNT(*) AS on_time_pct\n"
                        "FROM flights\nGROUP BY month, Dest"),
}

# ---------------------------------------------------------------- mutants (text edits of the reference SQL)
def edit(sql, old, new, count=None):
    n = sql.count(old)
    if n == 0 or (count is not None and n != count):
        raise ValueError(f"mutation anchor {old!r} found {n} times")
    return sql.replace(old, new)


def unweighted_all():
    inner = carrier_sql("Reporting_Airline")
    pct = ", ".join(f"AVG({m}) AS {m}" for m in CARRIER_PCTS)
    cnt = ", ".join(f"SUM({m}) AS {m}" for m in CARRIER_METRICS)
    return f"SELECT month, 'ALL' AS k, {cnt}, {pct}\nFROM (\n{inner}\n)\nGROUP BY month"


def mutate_all_levels(fn):
    return {lvl: fn(sql) for lvl, sql in REFERENCE.items()}


def mut_cause(sql, old_fn, new_fn):
    for c in CAUSES:
        sql = edit(sql, old_fn(CAUSE_COL[c]), new_fn(CAUSE_COL[c])) if old_fn(CAUSE_COL[c]) in sql else sql
    return sql


MUTANTS = {
    "M1 on-time denominator = operated flights (drop cancelled+diverted)": {
        lvl: edit(sql, f"100.0 * {ON_TIME} / COUNT(*)",
                  f"100.0 * {ON_TIME} / SUM(Cancelled = 0 AND Diverted = 0)")
        for lvl, sql in REFERENCE.items()},
    "M2 late means > 15 min, not >= 15": mutate_all_levels(
        lambda s: edit(edit(s, "COALESCE(ArrDel15, 0) = 0", "COALESCE(ArrDelay, 0) <= 15"), "ArrDel15 = 1",
                       "ArrDelay > 15")
        if "ArrDel15 = 1" in s else edit(s, "COALESCE(ArrDel15, 0) = 0", "COALESCE(ArrDelay, 0) <= 15")),
    "M3 NULL arrival flag treated as on time (COALESCE)": mutate_all_levels(
        lambda s: edit(s, ON_TIME, "SUM(COALESCE(ArrDel15, 0) = 0)")),
    "M4 diverted flights that reached destination <15 min late counted on time": mutate_all_levels(
        lambda s: edit(s, ON_TIME, ON_TIME[:-1] + " OR (Diverted = 1 AND DivReachedDest = 1 AND DivArrDelay < 15))")),
    "M5 cause count = flights with any minutes of that cause (no apportioning)": {
        lvl: mut_cause(sql, lambda c: f"SUM(CASE WHEN ArrDel15 = 1 THEN {c} * 1.0 / NULLIF({MINUTES}, 0) END)",
                       lambda c: f"SUM(ArrDel15 = 1 AND {c} > 0)")
        for lvl, sql in REFERENCE.items() if lvl != "arrival_airport"},
    "M6 cause % over late flights instead of all scheduled flights": {
        lvl: mut_cause(sql, lambda c: f"{c} * 1.0 / NULLIF({MINUTES}, 0) END)) / COUNT(*)",
                       lambda c: f"{c} * 1.0 / NULLIF({MINUTES}, 0) END)) / SUM(ArrDel15 = 1)")
        for lvl, sql in REFERENCE.items() if lvl != "arrival_airport"},
    "M7 national rate = unweighted mean of carrier rates": {"all": unweighted_all()},
    "M8 airport attributed by origin, not destination": {
        "arrival_airport": edit(edit(REFERENCE["arrival_airport"], "Dest AS k", "Origin AS k"),
                                "GROUP BY month, Dest", "GROUP BY month, Origin")},
    "M9 airport arrivals exclude cancelled flights": {
        "arrival_airport": edit(REFERENCE["arrival_airport"], "FROM flights\n",
                                "FROM flights\nWHERE Cancelled = 0\n")},
}
# Rules found only by reconciliation: the reference without each rule (same comparison).
ABLATIONS = {
    "R2a on time = ArrDel15 = 0 (operated flight with no arrival time counted not on time)": {
        lvl: edit(sql, ON_TIME, "SUM(ArrDel15 = 0)") for lvl, sql in REFERENCE.items()},
    "R6 cause % from the unrounded apportioned count": {
        lvl: edit(sql, "100.0 * ROUND(SUM(CASE", "100.0 * (SUM(CASE") for lvl, sql in REFERENCE.items()
        if lvl != "arrival_airport"},
}
NOT_POSSIBLE = {
    "marketing carrier instead of operating carrier":
        "This BTS table has no marketing-carrier column (it is the Reporting/operating Carrier table); "
        "marketing data sit in the separate 'Marketing Carrier On-Time Performance (2018-present)' table. "
        "ATCR Table 7 (marketing networks) therefore cannot be reconciled from this file, and the mutant "
        "cannot be expressed against it.",
}

# ---------------------------------------------------------------- comparison
TOLS_REL = [0.001, 0.005, 0.01, 0.02]
TOLS_PP = [0.1, 0.5, 1.0, 2.0]

# Cells that fail the exact rule, explained after inspection. Anything not listed is "unknown".
EXPLAINED = {
    ("2025-11", "B6", "carrier_delay"): (
        "unknown (publisher row internally inconsistent)",
        "ATCR prints 1,412 flights but 7.31%. 7.31% of 19,818 is 1,449, and only 1,449 makes the row's counts sum "
        "to its total records. The data give 1,448.5, consistent with the printed %. Not corrected by the "
        "January 2026 revision."),
    ("2025-11", "ALL", "carrier_delay"): (
        "unknown (publisher row internally inconsistent)",
        "Follows from the JetBlue cell: the printed TOTAL (33,689 in the original issue, 33,691 in the revision) "
        "carries JetBlue's 1,412. Reference minus official = 36.7, the same as JetBlue's 1,448.5 - 1,412 = 36.5 "
        "plus rounding."),
}


def key_of(c):
    s = c["scope"]
    return (s["level"], c["month"], s.get("Reporting_Airline") or s.get("Dest") or "ALL", c["metric"])


def exact_tol(c):
    if c["unit"] == "percent":
        return 0.5 * c["displayed_precision"] + 1e-9
    return 0.5 if c["metric"] in CAUSES else 0.0


def passes(c, v, rel=None, pp=None):
    p = c["value"]
    d = abs(v - p)
    if d <= exact_tol(c):
        return True
    if rel is not None:
        return d <= rel * abs(p)
    if pp is not None:
        return c["unit"] == "percent" and d <= pp
    return False


def run_level_sql(sql_by_level, con):
    out, timing = {}, {}
    for lvl, sql in sql_by_level.items():
        rows, cols, secs = run_sql(sql, con=con)
        timing[lvl] = secs
        for r in rows:
            rec = dict(zip(cols, r))
            for m, v in rec.items():
                if m not in ("month", "k") and v is not None:
                    out[(lvl, rec["month"], rec["k"], m)] = float(v)
    return out, timing


def family(c):
    m = c["metric"]
    if c["scope"]["level"] == "arrival_airport":
        return "airport " + m
    base = m.removesuffix("_pct")
    kind = "cause" if base in CAUSES else base
    return f"{kind} {'%' if m.endswith('_pct') else 'count'}"


def main():
    con = connect()
    controls = CONTROLS["controls"]
    ref, timing = run_level_sql(REFERENCE, con)

    # ---- reconciliation
    fam = defaultdict(lambda: [0, 0, 0.0, 0.0])  # cells, matched, max abs residual, max rel residual
    mismatches, residual = [], {}
    for c in controls:
        k = key_of(c)
        v = ref.get(k)
        if v is None:
            mismatches.append((c, None))
            continue
        residual[k] = v - c["value"]
        f = fam[family(c)]
        f[0] += 1
        ok = passes(c, v)
        f[1] += ok
        f[2] = max(f[2], abs(v - c["value"]))
        if c["value"]:
            f[3] = max(f[3], abs(v - c["value"]) / abs(c["value"]))
        if not ok:
            mismatches.append((c, v))
    months = sorted({c["month"] for c in controls})
    total = sum(f[0] for f in fam.values())
    matched = sum(f[1] for f in fam.values())
    print(f"reference RECONCILIATION  {len(months)} months ({months[0]}..{months[-1]}), {total} control cells, "
          f"{matched} match exactly ({100 * matched / total:.2f}%)")
    print(f"{'metric family':28} {'cells':>6} {'match':>6} {'max |ref-official|':>20} {'max rel':>9}")
    for name in sorted(fam):
        f = fam[name]
        print(f"{name:28} {f[0]:6d} {f[1]:6d} {f[2]:20.4f} {100 * f[3]:8.4f}%")
    taxonomy = []
    print("\nMISMATCHES (every cell failing the exact rule)")
    for c, v in mismatches:
        k = key_of(c)
        cls, why = EXPLAINED.get((c["month"], k[2], c["metric"]), ("unknown", "not yet explained"))
        taxonomy.append({"month": c["month"], "scope": k[2], "metric": c["metric"], "official": c["value"],
                         "reference": v, "class": cls, "explanation": why,
                         "source": f"{c['source']['report']} T{c['source']['table']} p{c['source']['page']}"})
        print(f"  {c['month']} {k[2]:>4} {c['metric']:<22} official={c['value']} reference={v}  [{cls}]")
    if not mismatches:
        print("  none")

    # ---- mutation testing
    print("\nSQL MUTATION TESTING (affected = mutant value differs from reference; "
          "exact-detectable = fails the exact rule)")
    hdr = ["mutant", "affected", "exact"] + [f"{100*t:g}%" for t in TOLS_REL] + [f"{t:g}pp" for t in TOLS_PP]
    print(" | ".join(hdr))
    mut_rows, ablation_rows = [], []
    for name, sqls in MUTANTS.items():
        mv, _ = run_level_sql(sqls, con)
        affected = [c for c in controls if key_of(c) in mv and key_of(c) in ref
                    and abs(mv[key_of(c)] - ref[key_of(c)]) > 1e-9]
        exact_det = [c for c in affected if not passes(c, mv[key_of(c)])]
        row = {"mutant": name, "affected": len(affected), "exact_detected": len(exact_det), "rel": {}, "pp": {}}
        for t in TOLS_REL:
            det = [c for c in affected if not passes(c, mv[key_of(c)], rel=t)]
            row["rel"][t] = (len(det), len([c for c in det if c in exact_det]))
        pct_aff = [c for c in affected if c["unit"] == "percent"]
        pct_exact = [c for c in pct_aff if c in exact_det]
        row["pct_affected"], row["pct_exact_detected"] = len(pct_aff), len(pct_exact)
        for t in TOLS_PP:
            det = [c for c in pct_aff if not passes(c, mv[key_of(c)], pp=t)]
            row["pp"][t] = len(det)
        # effect size vs natural residual, on affected percentage cells (pp) and count cells (relative)
        eff_pp = [abs(mv[key_of(c)] - ref[key_of(c)]) for c in pct_aff]
        cnt_aff = [c for c in affected if c["unit"] != "percent" and c["value"]]
        eff_rel = [abs(mv[key_of(c)] - ref[key_of(c)]) / abs(c["value"]) for c in cnt_aff]
        row["effect_pp_median"] = statistics.median(eff_pp) if eff_pp else None
        row["effect_pp_max"] = max(eff_pp) if eff_pp else None
        row["effect_rel_median"] = statistics.median(eff_rel) if eff_rel else None
        by_fam = defaultdict(list)
        for c in affected:
            by_fam[family(c)].append(c)
        row["by_family"] = {f: {"affected": len(cs),
                                "exact": sum(not passes(c, mv[key_of(c)]) for c in cs),
                                "rel_1pct": sum(not passes(c, mv[key_of(c)], rel=0.01) for c in cs),
                                "pp_1": sum(not passes(c, mv[key_of(c)], pp=1.0) for c in cs)
                                if cs[0]["unit"] == "percent" else None}
                            for f, cs in sorted(by_fam.items())}
        mut_rows.append(row)

        def rate(n, d):
            return f"{100 * n / d:.0f}%" if d else "n/a"
        cells = [name[:3], str(len(affected)), rate(len(exact_det), len(affected))]
        cells += [f"{rate(row['rel'][t][0], len(affected))}/{rate(row['rel'][t][1], len(exact_det))}" for t in TOLS_REL]
        cells += [f"{rate(row['pp'][t], len(pct_aff))}" for t in TOLS_PP]
        print(" | ".join(cells))
    print("  (relative columns: share of affected cells detected / share of exact-detectable cells still detected;"
          " pp columns: share of affected percentage cells detected)")
    for name in MUTANTS:
        print(f"  {name}")
    print("\nMUTANT DETECTION BY METRIC FAMILY (affected cells; detected at exact / 1% relative / 1 pp)")
    for r in mut_rows:
        parts = [f"{f}: {v['affected']} -> {v['exact']}/{v['rel_1pct']}/{'-' if v['pp_1'] is None else v['pp_1']}"
                 for f, v in r["by_family"].items()]
        print(f"  {r['mutant'][:3]} " + "; ".join(parts))
    print("\nRULE ABLATION (reference with one reconciliation-found rule removed; cells failing the exact rule)")
    for name, sqls in ABLATIONS.items():
        av, _ = run_level_sql(sqls, con)
        fails = [c for c in controls if key_of(c) in av and not passes(c, av[key_of(c)])]
        changed = [c for c in controls if key_of(c) in av and abs(av[key_of(c)] - ref[key_of(c)]) > 1e-9]
        print(f"  {name}: {len(fails)} failing cells ({len(fails) - len(mismatches)} more than the reference), "
              f"{len(changed)} cells change")
        ablation_rows.append({"rule": name, "failing_cells": len(fails), "changed_cells": len(changed)})
    for name, why in NOT_POSSIBLE.items():
        print(f"  not expressible: {name}: {why[:90]}...")

    pct_res = [abs(residual[key_of(c)]) for c in controls if c["unit"] == "percent" and key_of(c) in residual
               and (c["month"], key_of(c)[2], c["metric"]) not in EXPLAINED]
    print("\nEFFECT SIZE vs NATURAL RESIDUAL (percentage cells, percentage points)")
    print(f"  natural residual |reference - official|: median {statistics.median(pct_res):.4f} pp, "
          f"max {max(pct_res):.4f} pp (rounding only)")
    for r in mut_rows:
        if r["effect_pp_median"] is not None:
            print(f"  {r['mutant'][:3]} effect median {r['effect_pp_median']:.4f} pp, max {r['effect_pp_max']:.3f} pp "
                  f"over {r['pct_affected']} affected % cells; median/residual-max = "
                  f"{r['effect_pp_median'] / max(pct_res):.1f}x")
        else:
            print(f"  {r['mutant'][:3]} affects count cells only; median relative effect "
                  f"{100 * (r['effect_rel_median'] or 0):.3f}%")

    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "reconciliation.json").write_text(json.dumps({
        "months": months, "cells": total, "matched": matched,
        "families": {k: {"cells": v[0], "matched": v[1], "max_abs_residual": v[2], "max_rel_residual": v[3]}
                     for k, v in sorted(fam.items())},
        "mismatches": taxonomy, "reference_sql": REFERENCE,
        "reference_query_seconds": timing}, indent=1) + "\n")
    (RESULTS / "mutation.json").write_text(json.dumps({
        "tolerances_relative": TOLS_REL, "tolerances_pp": TOLS_PP,
        "natural_residual_pp": {"median": statistics.median(pct_res), "max": max(pct_res)},
        "mutants": [{**r, "rel": {str(k): v for k, v in r["rel"].items()},
                     "pp": {str(k): v for k, v in r["pp"].items()}} for r in mut_rows],
        "mutant_sql": MUTANTS, "not_expressible": NOT_POSSIBLE,
        "rule_ablations": ablation_rows, "ablation_sql": ABLATIONS}, indent=1) + "\n")


if __name__ == "__main__":
    main()

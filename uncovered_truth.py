"""Uncovered truth check: DOT publishes the answers to U10 and U12, but not in our registry.

    python3 uncovered_truth.py   -> results/uncovered_truth.json

U10 (airport on-time % at BOI, SAV, OKC) is in ATCR Table 5 ("On-time arrival and departure
percentage by airport"), and U12 (one carrier's arrivals at one airport) is in the Table 2A
carrier x airport cells. Both are transcribed here offline, from the same controlling ATCR PDFs as
controls.json (parse_atcr.ISSUES), and compared with reference.py. They are only a check on the reference
answers. They never enter controls.json or the live gate: the article says "not in our registry",
not "unpublished".

Comparison: Table 5 prints ARR % to 0.1, so a match is |reference - printed| <= 0.05; arrivals
are counts and must be equal. A multi-month U12 answer is the sum of the printed monthly cells.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from parse_atcr import CARRIERS, ISSUES, MONTHS, pages  # noqa: E402
from runner import run_sql  # noqa: E402

OUT = HERE / "results" / "uncovered_truth.json"
NAME_OF = {code: name for name, (code, _id) in CARRIERS.items()}
# (question id, airport, months) for Table 5; (question id, carrier, airport, months) for Table 2A
TABLE5 = [("U10-1", "BOI", ["2025-05"]), ("U10-2", "SAV", ["2025-07"]),
          ("U10-3", "OKC", ["2025-01", "2025-02", "2025-03"])]
TABLE2A = [("U12-1", "DL", "ATL", ["2025-07", "2025-08", "2025-09"]),
           ("U12-2", "AA", "DFW", ["2025-04", "2025-05", "2025-06"]),
           ("U12-3", "WN", "LAS", ["2025-10", "2025-11", "2025-12"])]


def month_title(month):
    return f"{MONTHS[int(month[5:]) - 1]} {month[:4]}"


def table5_cell(pgs, month, airport):
    """-> (arr_pct, dep_pct, arr_ops, dep_ops, page) from the Table 5 page of that month."""
    pat = re.compile(rf"\({airport}\)\s+([\d.]+)\s+([\d.]+)\s+([\d,]+)\s+([\d,]+)")
    hits = []
    for no, text in pgs:
        if "TABLE 5. ON-TIME ARRIVAL AND DEPARTURE PERCENTAGE BY AIRPORT" in text and month_title(month) in text:
            hits += [(float(m[1]), float(m[2]), int(m[3].replace(",", "")), int(m[4].replace(",", "")), no)
                     for m in pat.finditer(text)]
    if len(hits) != 1:
        raise ValueError(f"Table 5 {month} {airport}: {len(hits)} matches")
    return hits[0]


def table2a_cell(pgs, month, carrier, airport):
    """-> (arrivals, on_time_pct, page) for one carrier at one airport in Table 2A."""
    name = NAME_OF[carrier]
    for no, text in pgs:
        if "TABLE 2A. NUMBER OF REPORTED FLIGHT ARRIVALS" not in text or month_title(month) not in text:
            continue
        lines = text.splitlines()
        header = next((l.split() for l in lines if re.fullmatch(r"(\s*[A-Z]{3}){4,}\s*", l)), None)
        if not header or airport not in header:
            continue
        row = next((l for l in lines if re.match(rf"\s*{name}\s+\d", l)), None)
        if row is None:
            raise ValueError(f"Table 2A {month}: no row for {name}")
        nums = row[len(row) - len(row.lstrip()) + len(name):].split()
        if len(nums) != 2 * len(header):
            raise ValueError(f"Table 2A {month} {name}: {len(nums)} numbers for {len(header)} airports")
        i = header.index(airport)
        return int(nums[2 * i].replace(",", "")), float(nums[2 * i + 1]), no
    raise ValueError(f"Table 2A {month}: airport {airport} not found")


def transcribe():
    cache = {}

    def pgs(month):
        issue = ISSUES[month][0]
        if issue not in cache:
            cache[issue] = pages(issue)
        return issue, cache[issue]

    out = {"table5": [], "table2a": []}
    for qid, airport, months in TABLE5:
        for m in months:
            issue, p = pgs(m)
            arr, dep, arr_ops, dep_ops, page = table5_cell(p, m, airport)
            out["table5"].append({"question_id": qid, "airport": airport, "month": m, "arr_on_time_pct": arr,
                                  "arr_operations": arr_ops, "dep_on_time_pct": dep, "dep_operations": dep_ops,
                                  "source": f"{issue} T5 p{page}"})
    for qid, carrier, airport, months in TABLE2A:
        for m in months:
            issue, p = pgs(m)
            arrivals, pct, page = table2a_cell(p, m, carrier, airport)
            out["table2a"].append({"question_id": qid, "carrier": carrier, "airport": airport, "month": m,
                                   "arrivals": arrivals, "on_time_pct": pct, "source": f"{issue} T2A p{page}"})
    return out


def check(truth, reference=None):
    """Compare each question's reference answer with the transcribed cells. -> list of result dicts."""
    from reference import Reference, load_questions
    ref = reference or Reference()
    qs = {q["id"]: q for q in load_questions(HERE / "questions" / "heldout.json")}
    results = []
    for qid, _airport, months in TABLE5:
        q = qs[qid]
        vals = ref.values(q["intent"], q["note"])
        cells = {c["month"]: c for c in truth["table5"] if c["question_id"] == qid}
        for m in months:
            key = m if q["intent"]["grain"] == "month" else "total"
            r, p = vals[key], cells[m]["arr_on_time_pct"]
            arrivals = ref.values({**q["intent"], "metric": "airport_arrivals", "start": f"{m}-01",
                                   "end": months_after(m), "grain": "period"}, "")["total"]
            results.append({"question_id": qid, "month": m, "measure": "airport_on_time_pct", "reference": r,
                            "published": p, "match": abs(r - p) <= 0.05 + 1e-9,
                            "arrivals_reference": arrivals, "arrivals_published": cells[m]["arr_operations"],
                            "arrivals_match": arrivals == cells[m]["arr_operations"]})
    for qid, _c, _a, months in TABLE2A:
        q = qs[qid]
        r = ref.values(q["intent"], q["note"])["total"]
        cells = {c["month"]: c["arrivals"] for c in truth["table2a"] if c["question_id"] == qid}
        p = sum(cells.values())
        for m in months:
            period = {**q["intent"], "start": f"{m}-01", "end": months_after(m)}
            monthly = ref.values(period, q["note"])["total"]
            results.append({"question_id": qid, "month": m, "measure": "airport_arrivals (carrier at airport)",
                            "reference": monthly, "published": cells[m], "match": monthly == cells[m]})
        results.append({"question_id": qid, "months": months, "measure": "airport_arrivals (carrier at airport)",
                        "reference": r, "published": p, "match": r == p})
    return results


def months_after(month):
    y, m = int(month[:4]), int(month[5:])
    return f"{y + (m == 12)}-{m % 12 + 1:02d}-01"


def main():
    truth = transcribe()
    results = check(truth)
    affected = run_sql("SELECT COUNT(*) FROM flights WHERE CRSDepTime = 2400")[0][0][0]
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({"about": __doc__.strip().splitlines()[0], "in_live_registry": False,
                               "departure_hour_2400_rows": affected,
                               "transcribed": truth, "check": results}, indent=1) + "\n")
    for r in results:
        print(f"{r['question_id']:6} {r.get('month') or ','.join(r['months']):24} reference {r['reference']:.4f} "
              f"published {r['published']}  {'MATCH' if r['match'] else 'DIFFERS'}"
              + (f"  arrivals {r['arrivals_reference']:.0f} vs {r['arrivals_published']} "
                 f"{'MATCH' if r['arrivals_match'] else 'DIFFERS'}" if "arrivals_match" in r else ""))
    print(f"{sum(r['match'] for r in results)} of {len(results)} reference comparisons match")
    print(f"{affected} BTS rows map CRSDepTime 2400 to hour 0")
    return int(not all(r["match"] and r.get("arrivals_match", True) for r in results))


if __name__ == "__main__":
    sys.exit(main())

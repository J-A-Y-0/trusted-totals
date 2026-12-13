"""Step 2: transcribe ATCR Table 7A and Table 2A (airport totals) into controls.json.

Run from the repo root:  python3 parse_atcr.py
Needs the ATCR PDFs in _local/docs/atcr/ (see docs/sources.md for URLs; the DOT site
refuses scripted downloads, so the files come from the Internet Archive's raw snapshots of the
exact transportation.gov URLs, fetch_docs.sh) and pypdf.

Transcription is mechanical (text extraction + regex), then checked three ways before writing:
  1. every carrier row has 17 numbers and its percentages equal count/total to 2 decimals;
  2. carrier rows sum exactly to the TOTAL row for every count column;
  3. the controlling issue is the latest revision; earlier versions are kept for comparison.
"""
import json
import re
import sys
from pathlib import Path

import pypdf

HERE = Path(__file__).resolve().parent
PDFS = HERE / "_local" / "docs" / "atcr"
OUT = HERE / "controls.json"
BASE = "https://www.transportation.gov/sites/dot.gov/files/"

# data month -> (controlling issue file, folder, [superseded versions])
ISSUES = {
    "2025-01": ("March 2025 ATCR January Data revised 5-9-2025.pdf", "2025-05", ["March 2025 ATCR January Data.pdf"]),
    "2025-02": ("April 2025 ATCR February data.pdf", "2025-05", []),
    "2025-03": ("May 2025 ATCR March Data_0.pdf", "2025-06", []),
    "2025-04": ("June 2025 ATCR - April Data.pdf", "2025-07", []),
    "2025-05": ("July 2025 ATCR.pdf", "2025-08", []),
    "2025-06": ("August 2025 ATCR - June 2025 and Jan-Jun Data.pdf", "2025-09", ["August 2025 ATCR - June Data.pdf"]),
    "2025-07": ("September 2025 ATCR.pdf", "2025-10", []),
    "2025-08": ("October 2025 ATCR Revised 12152025.pdf", "2025-12", ["October 2025 ATCR.pdf"]),
    "2025-09": ("November 2025 ATCR.pdf", "2025-12", []),
    "2025-10": ("December 2025 ATCR.pdf", "2026-01", []),
    "2025-11": ("January 2026 ATCR revised.pdf", "2026-02", ["January 2026 ATCR.pdf"]),
    "2025-12": ("February  2026 ATCR.pdf", "2026-03", []),
}
MONTHS = ["JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE", "JULY", "AUGUST",
          "SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER"]

# Reporting operating carrier, frozen by DOT carrier ID (DOT_ID_Reporting_Airline), not by name.
CARRIERS = {
    "ALASKA AIRLINES": ("AS", 19930), "ALLEGIANT AIR": ("G4", 20368), "AMERICAN AIRLINES": ("AA", 19805),
    "DELTA AIR LINES": ("DL", 19790), "ENVOY AIR": ("MQ", 20398), "FRONTIER AIRLINES": ("F9", 20436),
    "HAWAIIAN AIRLINES": ("HA", 19690), "JETBLUE AIRWAYS": ("B6", 20409), "PSA AIRLINES": ("OH", 20397),
    "REPUBLIC AIRWAYS": ("YX", 20452), "SKYWEST AIRLINES": ("OO", 20304), "SOUTHWEST AIRLINES": ("WN", 19393),
    "SPIRIT AIRLINES": ("NK", 20416), "UNITED AIRLINES": ("UA", 19977),
}
COLS7A = ["total_records", "on_time", "on_time_pct", "cancelled", "cancelled_pct", "diverted", "diverted_pct",
          "carrier_delay", "carrier_delay_pct", "weather_delay", "weather_delay_pct", "nas_delay", "nas_delay_pct",
          "security_delay", "security_delay_pct", "late_aircraft_delay", "late_aircraft_delay_pct"]
ROW = re.compile(r"^\s*([A-Z][A-Z .']+?)\d?\s+((?:[\d,]+\.?\d*\s+){16}[\d,]+\.?\d*)\s*$")


def url(folder, name):
    return BASE + folder + "/" + name.replace(" ", "%20")


def local(name):
    return PDFS / name.replace(" ", "_")


def pages(name):
    reader = pypdf.PdfReader(str(local(name)))
    return [(i + 1, p.extract_text() or "") for i, p in enumerate(reader.pages)]


def num(s):
    return float(s.replace(",", "")) if "." in s else int(s.replace(",", ""))


def table7a(pgs, month_name):
    for page, text in pgs:
        if not re.search(r"7A\.\s+CAUSES OF DELAY,\s+BY REPORTING OPERATING CARRIER", text):
            continue
        head = text.split("CARRIER TOTAL")[0].replace("\n", "")
        if month_name not in head or "YEAR" in head.upper().split("7A.")[1][:200]:
            continue
        rows = {}
        for line in text.splitlines():
            m = ROW.match(line)
            if m:
                vals = [num(v) for v in m.group(2).split()]
                rows[m.group(1).strip()] = dict(zip(COLS7A, vals))
        return page, rows
    raise ValueError(f"Table 7A for {month_name} not found")


def table2a_totals(pgs, month_name):
    out, first = {}, None
    for page, text in pgs:
        if "TABLE 2A." not in text or month_name not in text.split("ARRIVAL AIRPORT")[0]:
            continue
        lines = text.splitlines()
        hdr = next((l for l in lines if re.fullmatch(r"\s*(?:[A-Z]{3}\s+){3,}[A-Z]{3}\s*", l)), None)
        tot = next((l for l in lines if l.startswith("TOTAL")), None)
        if not hdr or not tot:
            continue
        codes = hdr.split()
        vals = tot.split()[1:]
        if len(vals) != 2 * len(codes):
            raise ValueError(f"page {page}: {len(codes)} airports but {len(vals)} values")
        for i, c in enumerate(codes):
            out[c] = {"arrivals": num(vals[2 * i]), "on_time_pct": num(vals[2 * i + 1]), "page": page}
        first = first or page
    return out


def check7a(rows, label, issues):
    """Arithmetic checks on the printed table; failures are recorded, never corrected."""
    total = rows.pop("TOTAL")
    assert set(rows) <= set(CARRIERS), (label, set(rows) - set(CARRIERS))
    missing = set(CARRIERS) - set(rows)
    if missing:
        issues.append({"table": label, "kind": "carrier_absent", "carriers": sorted(missing)})
    for name, r in list(rows.items()) + [("TOTAL", total)]:
        for c in COLS7A[1::2]:
            pct = round(100 * r[c] / r["total_records"], 2)
            if abs(pct - r[c + "_pct"]) > 0.0051:
                issues.append({"table": label, "kind": "printed_pct_not_count_over_total", "row": name,
                               "column": c, "count": r[c], "total": r["total_records"],
                               "count_over_total_pct": pct, "printed_pct": r[c + "_pct"]})
    for c in [c for c in COLS7A if not c.endswith("_pct")]:
        s = sum(r[c] for r in rows.values())
        if s != total[c]:
            issues.append({"table": label, "kind": "rows_do_not_sum_to_total", "column": c,
                           "sum_of_rows": s, "printed_total": total[c]})
    return total


def entry(metric, scope, month, value, unit, precision, source):
    return {"metric": metric, "scope": scope, "month": month, "value": value, "unit": unit,
            "displayed_precision": precision, "source": source}


def main():
    controls, versions, issues = [], [], []
    for month, (name, folder, older) in ISSUES.items():
        mname = MONTHS[int(month[5:]) - 1]
        pgs = pages(name)
        page, rows = table7a(pgs, mname)
        total = check7a(rows, f"{month} 7A", issues)
        src = {"report": name.removesuffix(".pdf"), "table": "7A", "page": page, "url": url(folder, name)}
        for scope_name, r in [("ALL", total)] + sorted(rows.items()):
            scope = {"level": "all"} if scope_name == "ALL" else {
                "level": "carrier", "name": scope_name, "Reporting_Airline": CARRIERS[scope_name][0],
                "DOT_ID_Reporting_Airline": CARRIERS[scope_name][1]}
            for c in COLS7A:
                pct = c.endswith("_pct")
                controls.append(entry(c, scope, month, r[c], "percent" if pct else "flights",
                                      0.01 if pct else 1, src))
        apt = table2a_totals(pgs, mname)
        for code, r in sorted(apt.items()):
            s = {"report": src["report"], "table": "2A", "page": r["page"], "url": src["url"]}
            scope = {"level": "arrival_airport", "Dest": code}
            controls.append(entry("arrivals", scope, month, r["arrivals"], "flights", 1, s))
            controls.append(entry("on_time_pct", scope, month, r["on_time_pct"], "percent", 0.1, s))
        print(f"{month}: 7A p{page} total={total['total_records']:,} on-time {total['on_time_pct']}%; 2A airports={len(apt)}")
        for old in older:
            _, orow = table7a(pages(old), mname)
            otot = orow["TOTAL"]
            diffs = {f"{n}.{c}": (orow[n][c], (rows.get(n) or total)[c]) for n in orow for c in COLS7A
                     if orow[n][c] != (rows.get(n) or total)[c]}
            versions.append({"month": month, "superseded": old, "controlling": name,
                             "table7a_cells_changed": len(diffs), "examples": dict(list(diffs.items())[:5])})
    head = json.dumps({
        "about": "Official monthly control totals transcribed from DOT Air Travel Consumer Report (ATCR) "
                 "Table 7A (causes of delay by reporting operating carrier) and Table 2A TOTAL row (arrivals "
                 "and on-time % at the 30 largest airports). Values as printed. Carriers frozen by DOT carrier ID.",
        "transcribed_by": "parse_atcr.py (text extraction + arithmetic checks)",
        "revisions": versions,
        "internal_checks": issues,
    }, indent=1)
    body = ",\n".join("  " + json.dumps(c, separators=(", ", ": ")) for c in controls)
    OUT.write_text(head[:-2] + ',\n "controls": [\n' + body + "\n ]\n}\n")
    json.loads(OUT.read_text())
    for kind in sorted({i["kind"] for i in issues}):
        print(f"internal check {kind}: {sum(i['kind'] == kind for i in issues)}")
    for i in issues:
        if i["kind"] != "rows_do_not_sum_to_total" or not i["column"].endswith("delay"):
            print("  ", i)
    print(f"{len(controls)} control cells -> {OUT.name}; revisions compared: {versions and [(v['month'], v['table7a_cells_changed']) for v in versions]}")


if __name__ == "__main__":
    main()

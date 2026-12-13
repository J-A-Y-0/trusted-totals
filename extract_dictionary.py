"""Write docs/field_dictionary.md: the official BTS definitions of the kept columns, verbatim.

Run from the repo root after download.py:  python3 extract_dictionary.py
Source is readme.html inside the BTS monthly zip ("RECORD LAYOUT"); text is copied unchanged
except that HTML entities are decoded and runs of whitespace collapse to one space.
"""
import hashlib
import html
import re
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from load_sqlite import KEEP, RAW  # noqa: E402


def main():
    zips = sorted(RAW.glob("otp_2025_*.zip"))
    readmes = {zipfile.ZipFile(z).read("readme.html") for z in zips}
    assert len(readmes) == 1, "readme differs between monthly files"
    raw = readmes.pop()
    text = raw.decode("latin-1")
    defs = {}
    for row in re.findall(r"(?is)<tr[^>]*>(.*?)(?=<tr|</table)", text):
        cells = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", c))).strip()
                 for c in re.findall(r"(?is)<td[^>]*>(.*?)(?=<td|</tr|$)", row)]
        if len(cells) == 2 and cells[0]:
            defs[cells[0]] = cells[1]
    missing = [n for n, _ in KEEP if n not in defs]
    if missing:
        sys.exit(f"definitions not found for {missing}")
    out = ["# BTS field definitions for the kept columns (verbatim)", "",
           "Source: `readme.html` inside each BTS prezipped monthly file of the Reporting Carrier On-Time "
           "Performance (1987-present) table, section \"RECORD LAYOUT\" (identical in all "
           f"{len(zips)} files for 2025; sha256 {hashlib.sha256(raw).hexdigest()}). The same layout is "
           "published on TranStats for this table. US government work, public domain. Only the "
           f"{len(KEEP)} kept columns are listed, in table order; the definitions are copied unchanged.",
           "",
           "| Column | Official definition |", "| --- | --- |"]
    out += [f"| {n} | {defs[n]} |" for n, _ in KEEP]
    (HERE / "docs" / "field_dictionary.md").write_text("\n".join(out) + "\n")
    print(f"wrote docs/field_dictionary.md ({len(KEEP)} columns)")


if __name__ == "__main__":
    main()

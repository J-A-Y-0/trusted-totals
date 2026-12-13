"""Build the documentation-condition prompts from their sources, and the C1->C2 and C2->C3 diffs.

    python3 build_prompts.py          # write prompts/*.md and *.diff
    python3 build_prompts.py --check  # fail if any file is stale

Each prompt is the fixed prefix sent before "\\n\\nManager question:\\n<question>":
  c1      task instructions + flights DDL (22 kept columns) + the definitions table of docs/field_dictionary.md
  c2      c1 + the quoted official excerpts of docs/official_business_text.md
  c2_cfr  c2 + the quoted definitions of docs/cfr_234_2.md
  c3            c2 + rules stated explicitly
  c1_sentences  c1 + the same rules
  arm_b         c2 with the reporting view schemas added
  arm_c         c2 with only the reporting view schemas available for queries
Every prompt uses the same task instructions and verbatim BTS dictionary and day codes.
The official excerpts use neutral source headers. C3 and C1 plus sentences use the same
numbered block, and the two arms describe the available views without their implementation SQL.
"""
import difflib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from load_sqlite import KEEP  # noqa: E402
from rules import C3_SENTENCE_RULES  # noqa: E402

PROMPTS = HERE / "prompts"
QUESTION_MARKER = "\n\nManager question:\n"
C3_HEADING = "# Rules stated explicitly"
ARM_C_ACCESS = "Only the views below can be queried. The field dictionary describes the source records."
CONDITIONS = ("c1", "c2", "c2_cfr", "c3", "c1_sentences", "arm_b", "arm_c")
ACCESS_MODE = dict.fromkeys(CONDITIONS, "flights") | {"arm_b": "views_raw", "arm_c": "views_only"}


def read(path):
    return Path(path).read_text().strip("\n")


def ddl():
    cols = ",\n".join(f"  {name} {kind}" for name, kind in KEEP)
    return f"CREATE TABLE flights (\n{cols}\n);"


def sql_block(text):
    return f"```sql\n{text}\n```"


DICTIONARY_TITLE = "# Field definitions (BTS record layout)"
DICTIONARY_SOURCE = ("From the BTS Reporting Carrier On-Time Performance record layout "
                     "(readme.html in the 2025 monthly files).")
BUSINESS_TITLE = "# Official reporting definitions (BTS and DOT)"
EXCERPT_SOURCES = {
    "A": 'From the DOT Air Travel Consumer Report, "Flight Delays" section (2025 issues)',
    "B": "From the DOT Air Travel Consumer Report, notes to Table 7A, causes of delay (2025 issues)",
    "C": "From the DOT Air Travel Consumer Report, December 2025 issue, note on Alaska and Hawaiian",
    "D": "From BTS Technical Reporting Directive No. 39, On-Time Performance (2025)",
    "E": 'From BTS TranStats, "Airline On-Time Performance: Delay Causes" page',
}


def dictionary_section():
    """The official definitions table, byte for byte, under a neutral title and source line."""
    table = [line for line in read(HERE / "docs" / "field_dictionary.md").splitlines() if line.startswith("|")]
    return "\n\n".join([DICTIONARY_TITLE, DICTIONARY_SOURCE, "\n".join(table)])


def business_section():
    """Each official excerpt (the quoted publisher text, byte for byte) under a neutral source header.
    Our own preamble, excerpt labels and provenance notes in docs/official_business_text.md stay out."""
    text = read(HERE / "docs" / "official_business_text.md")
    parts = re.split(r"^## Excerpt ([A-Z]): .*$", text, flags=re.M)
    excerpts = dict(zip(parts[1::2], parts[2::2]))
    if set(excerpts) != set(EXCERPT_SOURCES):
        raise AssertionError(f"excerpts {sorted(excerpts)} do not match the source headers")
    blocks = [BUSINESS_TITLE]
    for label, body in excerpts.items():
        quoted = [line for line in body.strip("\n").splitlines() if line.startswith(">")]
        blocks.append(f"## {EXCERPT_SOURCES[label]}\n\n" + "\n".join(quoted))
    return "\n\n".join(blocks)


def build():
    task = "# Task\n\n" + read(PROMPTS / "shared_instructions.md")
    dictionary = dictionary_section()
    business = business_section()
    sentences = read(PROMPTS / "c3_rules.md").splitlines()
    rules = "\n".join(f"- {', '.join(ids)}. {sentence.removeprefix('- ')}"
                      for ids, sentence in zip(C3_SENTENCE_RULES, sentences, strict=True))
    views = read(PROMPTS / "view_schema.md")
    weekdays = read(HERE / "docs" / "L_WEEKDAYS.csv")
    dictionary += "\n\n## DayOfWeek codes (BTS lookup table)\n\n```csv\n" + weekdays + "\n```"
    c1 = "\n\n".join([task, "# Database", sql_block(ddl()), dictionary])
    c2 = "\n\n".join([c1, business])
    cfr = "\n\n".join(line for line in read(HERE / "docs" / "cfr_234_2.md").splitlines() if line.startswith("> "))
    c2_cfr = "\n\n".join([c2, cfr])
    c3 = "\n\n".join([c2, C3_HEADING, rules])
    c1_sentences = "\n\n".join([c1, C3_HEADING, rules])
    arm_b = "\n\n".join([task, "# Database", sql_block(ddl()), views, dictionary, business])
    arm_c = "\n\n".join([task, "# Database", ARM_C_ACCESS, views, dictionary, business])
    out = {"c1": c1, "c2": c2, "c2_cfr": c2_cfr, "c3": c3,
           "c1_sentences": c1_sentences, "arm_b": arm_b, "arm_c": arm_c}
    for name, text in out.items():
        if not text.startswith(task + "\n\n") or QUESTION_MARKER in text:
            raise AssertionError(f"{name}: shared instructions not first, or question marker inside prefix")
    return out


def diff(a_name, a, b_name, b):
    lines = difflib.unified_diff(a.splitlines(keepends=True), b.splitlines(keepends=True),
                                 fromfile=f"prompts/{a_name}.md", tofile=f"prompts/{b_name}.md", n=1)
    return "".join(lines)


def outputs():
    p = build()
    files = {PROMPTS / f"{k}.md": v + "\n" for k, v in p.items()}
    files[PROMPTS / "diff_c1_c2.diff"] = diff("c1", p["c1"] + "\n", "c2", p["c2"] + "\n")
    files[PROMPTS / "diff_c2_c3.diff"] = diff("c2", p["c2"] + "\n", "c3", p["c3"] + "\n")
    return files


def load(condition):
    """The committed prefix for a condition (what the runner sends)."""
    return (PROMPTS / f"{condition}.md").read_text().rstrip("\n")


def prompt_for(prefix, question):
    return prefix + QUESTION_MARKER + question


def main():
    check = "--check" in sys.argv
    stale = []
    for path, text in outputs().items():
        if check:
            if not path.exists() or path.read_text() != text:
                stale.append(path.name)
        else:
            path.write_text(text)
            print(f"{path.relative_to(HERE)}: {len(text.encode()):,} bytes")
    if stale:
        sys.exit(f"stale prompt files: {', '.join(stale)} (run build_prompts.py)")


if __name__ == "__main__":
    main()

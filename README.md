# Trusted totals for text-to-SQL

This repository measures how often two language models agree on a wrong SQL result and how many of those answers a check against published figures would hold. The models answer 96 questions about 2025 U.S. flight operations. Reference queries reconcile to the U.S. Department of Transportation's published totals. The released scores support offline policy replay, comparisons across prompts, and a check of whether a rule diagnosed from mismatches helps on separate questions.

## Data sources

- The Bureau of Transportation Statistics [Reporting Carrier On-Time Performance](https://www.transtats.bts.gov/Fields.asp?gnoyr_VQ=FGJ) downloads supply the flight records for January through December 2025. [sources.json](sources.json) lists the twelve ZIP URLs, row counts, and SHA-256 hashes.
- Tables 7A and 2A from the U.S. DOT [Air Travel Consumer Reports](https://www.transportation.gov/individuals/aviation-consumer-protection/air-travel-consumer-reports) supply the control totals. The [source notes](docs/sources.md) list each issue, its SHA-256 hash, and the documentation used in the prompts.

The DOT documents came from the Internet Archive's raw captures of the government URLs. A current download can differ from the archived copy. The [capture list](docs/atcr_snapshots.txt) and [source hashes](docs/sources.md) identify the versions used.

## Reproduce the published numbers

Use Python 3.12 or newer on macOS or Linux. Install `pytest` for tests and `matplotlib==3.10.6` to render the figures. The released evidence is sufficient to rebuild the report without a database or API credentials.

```sh
python3 analyze.py
python3 facts.py | diff - facts.txt
python3 charts.py
python3 -m pytest -q
```

`analyze.py` rebuilds the original study summary from the CSVs, grading files and [recorded evidence](results/recorded_evidence.json). [measured_usage.json](results/measured_usage.json) records charges and aggregate token usage for that collection. `facts.py` also reproduces the [CFR follow-up](results/cfr-baseline.md) using the released scores and recorded aggregates for exact value matches, the denominator audit and request charges.

## Rebuild the data and run the checks

The downloads require `curl`. Install `pypdf` to rebuild `controls.json` from the archived reports. The SQLite database is about 1 GB. Keep the raw files, database and new outputs in `_local/`.

```sh
python3 download.py
python3 load_sqlite.py
python3 reference.py
python3 reconcile.py
python3 run.py --mock --all
```

The reconciliation reruns the reference SQL and deliberately altered queries. It reports the two discrepancies with printed DOT cells and the sensitivity to widening the comparison tolerance. The mock run exercises the plan with deterministic responses and costs $0 in API charges. Set `BTS_LOCAL` to the directory containing `bts2025.sqlite` for `facts.py` and the mock runner if the database lives elsewhere. When it is available, `facts.py` checks the row count, the stored date format and the August totals in SQLite. To recreate the controls from the source PDFs, run `sh fetch_docs.sh`, compare the hashes with the source notes, then run `python3 parse_atcr.py`.

## Collect a fresh set of model answers

The published runs cost **$3.38 across 2,681 API requests**. The original collection cost $3.25 across 2,489 requests, including retries, repairs, diagnosis and repeat runs. The [CFR follow-up](results/cfr-baseline.md) added 192 requests and about $0.135. [cost.json](results/cost.json) contains pre-run estimates for the original collection. The request options and token limits are in [providers.py](providers.py) and [provider_http.py](provider_http.py). Model output, availability and API charges can vary across collections.

Set `OPENAI_API_KEY` and `ANTHROPIC_API_KEY` in your shell environment and set `SPEND_LIMIT_USD` to your desired dollar limit. A database built with a different SQLite version may have different file bytes. After verifying your downloads and reconciliation, you can record a manifest for that database with `python3 freeze.py --write --manifest _local/manifest.json` and pass `--manifest _local/manifest.json` to the collection command.

```sh
python3 freeze.py --verify
python3 run.py --all --past-stop development --optional mid-rule-update-c1 \
  --spend --cap-usd "$SPEND_LIMIT_USD"
python3 run.py --replay --all --past-stop development --optional mid-rule-update-c1 \
  --export-scores --sweep --cap-usd "$SPEND_LIMIT_USD" > _local/replay.log
```

New scores and responses go under `_local/runs/`. To grade a fresh diagnosis, prepare blinded candidates with `python3 grading_packets.py --base _local` (add `--repeat 2` for the second set). Use the [grading rubric](docs/grading.md) and [published grade format](results/diagnosis_grades.json) to supply `_local/diagnosis_grades.json`. Run `python3 analyze.py --local _local --replay-log _local/replay.log --out _local/report` to analyze the new collection. The facts and figures commands above use the published collection.

## Find the article results

| Article material | Evidence and generator |
| --- | --- |
| August 2025 example and Figure 1 | [Control totals](controls.json), `opening_cases_exploratory` in [summary.json](results/summary.json), `facts.py` and `charts.py` → [Figure 1](figures/03-fig1-august.png) |
| Pair agreement and Figure 2 | [Release policies and agreement](results/summary.md#release-policies-and-agreement), `charts.py` → [Figure 2](figures/03-fig2-agreement.png) |
| Haiku release-policy table and Figure 3 | [Small-pair baseline scores](results/runs/small-c1-heldout.csv), `facts.py` (`release_facts`) and `charts.py` → [Figure 3](figures/03-fig3-held.png) |
| SQL mutations and Figure 4 | `reconcile.py` → [mutation.json](results/mutation.json), `charts.py` → [Figure 4](figures/03-fig4-tolerance.png) |
| Before and after the diagnosed rule | `analyze.py` → [validation comparison](results/summary.md#adding-the-diagnosed-rule-to-unseen-questions), `facts.py` (`validation_facts`) |
| Prompt comparison table | `analyze.py` → [documentation comparison](results/summary.md#documentation-and-reconciled-rules) |
| C2 plus 14 CFR § 234.2 definitions | [CFR baseline report](results/cfr-baseline.md), [per-question scores](results/runs/small-c2cfr-heldout.csv), `facts.py` (`cfr_facts`) |
| Proposed architecture and Figure 5 | `charts.py` → [Figure 5](figures/03-fig5-architecture.png) |

[Question sets](questions/) join to [per-question scores](results/runs/) by question ID. Both scoring cohorts appear in [summary.json](results/summary.json) and [summary.md](results/summary.md), labeled `including C17/C20/U12` and `excluding C17/C20/U12`. Exclusion drops the nine questions whose arrival-count definition depends on the table convention. The CSV field `definition_dependent` marks those questions. The report prints 95% Wilson intervals alongside proportions. In JSON, each interval is stored with its numerator and denominator in `wilson_95` fields.

## License

Code is under the [MIT License](LICENSE). The BTS data and DOT reports are U.S. government works. See the [source notes](docs/sources.md) for provenance.

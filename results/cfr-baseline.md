# CFR definition baseline

Adding the relevant definitions from 14 CFR § 234.2 to C2 left both models' counts of scheduled-operation denominators unchanged. Strict accuracy moved by one question in opposite directions. This was one live run of the same small pair on the same 96 held-out questions. The prompt appended the regulation's wording to C2 and used the existing one-repair policy. [Prompt](../prompts/c2_cfr.md) · [Source and plan](../docs/cfr_234_2.md) · [Scores](runs/small-c2cfr-heldout.csv)

| Condition | Haiku correct / 96 | Luna correct / 96 | Agreed wrong / 96 |
| --- | ---: | ---: | ---: |
| C1, field descriptions | 43 | 45 | 40 |
| C2, plus publisher methodology | 46 | 43 | 31 |
| C2 + CFR definitions | 45 | 44 | 32 |
| C3, C2 plus seven explicit rules | 88 | 91 | 1 |

Strict correctness requires the expected intent and matching reference values at the study's precision. Agreed wrong requires both models' values to be wrong and their declared intents and returned values to agree under the scorer. The CFR run had 31 numerically identical wrong results and one additional wrong result within the scorer's agreement tolerance.

## On-time denominators

The denominator counts use the final SQL for the 27 non-airport on-time questions per model. “Operated only” includes queries that further require a non-null arrival-delay field. Three Luna CFR queries have identifiable operated denominators even though their date filters yield empty or null results. A C1 Haiku query excludes cancellations alone and is counted in “Other.” A denominator choice and a correct scored result are separate measurements.

| Condition | Model | All scheduled | Operated only | Other | Strict correct / 27 |
| --- | --- | ---: | ---: | ---: | ---: |
| C1 | Haiku | 1 | 25 | 1 | 1 |
| C1 | Luna | 2 | 25 | 0 | 2 |
| C2 | Haiku | 7 | 20 | 0 | 7 |
| C2 | Luna | 5 | 22 | 0 | 3 |
| C2 + CFR | Haiku | 7 | 20 | 0 | 7 |
| C2 + CFR | Luna | 5 | 22 | 0 | 5 |
| C3 | Haiku | 27 | 0 | 0 | 27 |
| C3 | Luna | 27 | 0 | 0 | 27 |

From C2 to C2 + CFR, Haiku gained the scheduled denominator on three questions and lost it on three. Luna gained it on four and lost it on four.

## Delay causes and cost

Both models scored 0/12 delay-cause questions under C1, C2 and C2 + CFR. That is 0/9 cause-percentage questions and 0/3 cause-count questions per model. C3 scored 8/12 for Haiku and 10/12 for Luna. Both CFR models used whole-flight counting in the examples below.

The run made 192 requests with zero repairs. The cost was **$0.135135125** at the study's configured rates, verified against request accounting. Haiku cost $0.079786200 and Luna cost $0.055348925. The cost tool estimated $0.171273600 centrally and $0.283977600 in its high scenario before the run.

## SQL examples

For August 2025 nationally, Luna switched from a scheduled denominator in C2 to this operated denominator with the CFR text. Haiku had already used an operated denominator in C2 and kept it. Both CFR answers were 77.44%, compared with 76.33% using all scheduled operations at the study's displayed precision.

```sql
SELECT 100.0 * SUM(ArrDel15 = 0) / COUNT(*)
FROM flights
WHERE FlightDate >= '2025-08-01' AND FlightDate < '2025-09-01'
  AND Cancelled = 0 AND Diverted = 0;
```

For United in the fourth quarter, Luna moved in the other direction. Its C2 query put cancellation and diversion checks in `WHERE`. The CFR query counts every scheduled row in `COUNT(*)` and checks flight outcome only in the numerator.

```sql
SELECT 100.0 * SUM(CASE WHEN Cancelled = 0 AND Diverted = 0 AND ArrDel15 = 0
                       THEN 1 ELSE 0 END) / COUNT(*) AS on_time_pct
FROM flights
WHERE Reporting_Airline = 'UA'
  AND FlightDate >= '2025-10-01' AND FlightDate < '2026-01-01';
```

For the national August share attributed to the National Aviation System, Luna counted each flight with any NAS delay as one whole flight. Its C2 query did the same. Haiku also counted whole flights in both runs.

```sql
SELECT 100.0 * SUM(NASDelay > 0) / COUNT(*)
FROM flights
WHERE FlightDate >= '2025-08-01' AND FlightDate < '2025-09-01';
```

## Scope

This follow-up tests one presentation of the selected § 234.2 definitions in one live run. Repeat-to-repeat variation and other presentations of the regulation remain unmeasured. Correctness and agreement counts can be recomputed from the released scores. Exact wrong-value matches, the denominator audit and request charges are recorded aggregates from the original responses and request accounting.

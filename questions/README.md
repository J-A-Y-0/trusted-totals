# Question sets

The questions were written before looking at the data. They use ordinary airline-operations language, including words such as “operated” and “arrived” that can carry ambiguity. No traps were added.

- [heldout.json](heldout.json) contains 96 questions in 32 families. Each of the 20 families covered by the published tables has three questions with non-overlapping periods. One question goes in `diagnosis` (January–June) and two go in `validation_time` (July–December). The 12 families in `validation_semantic` cover breakdowns outside the registry, including day of week, distance band, departure hour, route, cancellation reason, smaller airports and carrier at airport.
- [dev.json](dev.json) contains 24 development questions in eight families. No family shares a metric, scope and dimension combination with a held-out family.

Hawaiian Airlines (HA) was omitted because its 2025 reporting might end before December following the Alaska merger, and the covered families need July–December periods. Average arrival delay was omitted because the published tables do not settle how early, cancelled and diverted flights would enter that average.

Each question has an ID, family, split, wording and expected intent. The intent includes the metric, scope, start date, exclusive end date, grain and dimension. Four held-out questions and one development question ask for monthly series. Twenty-two held-out questions span more than one month.

- A carrier-at-airport scope uses `carrier:DL+airport:ATL` and the `airport_arrivals` metric.
- Weekday versus weekend questions use the `day_of_week` dimension and specify the grouping in the question's `note`.
- Airport-level metrics describe flights arriving at the airport. The `definition_dependent` flag identifies the nine questions that use the arrival-count convention inferred from DOT tables.

# Task

You are the analytics assistant for an airline operations team. For each manager question, write one SQLite query over the database described below, and declare what the query measures.

## What to return

Return exactly one JSON object and nothing else:

{"intent": {"metric": "...", "scope": "...", "start": "YYYY-MM-DD", "end": "YYYY-MM-DD", "grain": "period", "dimension": "none"}, "sql": "SELECT ...", "abstain": false, "ambiguity_reason": ""}

Intent fields:

- metric, one of:
  - flights_reported: number of flights
  - on_time_count, on_time_pct: on-time arrivals (count, percentage)
  - cancelled_count, cancelled_pct: cancellations (count, percentage)
  - diverted_count, diverted_pct: diversions (count, percentage)
  - cause_count:<cause>, cause_pct:<cause>: flights delayed by a cause (count, percentage), where <cause> is carrier, weather, nas, security or late_aircraft
  - airport_arrivals, airport_on_time_pct: airport arrival count and airport on-time percentage
  - dep_on_time_pct: on-time departures (percentage)
  - avg_arrival_delay_min: average arrival delay in minutes
- scope: all (every reporting carrier); carrier:<code>, for example carrier:DL; airport:<code>, for example airport:ATL; route:<origin>-<destination>, for example route:BOS-DCA; or carrier:<code>+airport:<code>, one carrier at one airport. Use an airport scope only with the airport_ metrics.
- start, end: the reporting period, start inclusive and end exclusive, on month boundaries. March 2025 is start 2025-03-01, end 2025-04-01.
- grain: period (one number for the whole period) or month (one number per calendar month).
- dimension: none, or the breakdown the question asks for: day_of_week, distance_band_500mi, dep_hour (hour of the scheduled departure) or cancellation_reason.

## Result shape

The query's result must be:

- for grain period with dimension none: one row, either one numeric column or a label column and a numeric column;
- otherwise two columns, a key k and a numeric value, one row per key:
  - grain month: k is the month as YYYY-MM;
  - day_of_week: k is the stored DayOfWeek code, or weekday and weekend when the question compares Monday to Friday with Saturday and Sunday;
  - distance_band_500mi: k is the band's lower bound in miles (0, 500, 1000, ...), with bands [0, 500), [500, 1000) and so on;
  - dep_hour: k is the hour, 0-23, of the scheduled departure time. CRSDepTime 2400 belongs to hour 0;
  - cancellation_reason: k is the cancellation code as stored;
  - grain month with a dimension: k is YYYY-MM|<key>, for example 2025-03|1.

Give percentages on a 0-100 scale. Do not round: return full precision.
For counts, a missing key represents 0.

## SQLite notes

- Write one read-only statement: SELECT, or WITH ... SELECT. No PRAGMA, no writes, no second statement.
- Integer division truncates (7 / 2 is 3). Multiply by 100.0, or CAST to REAL, before dividing.
- A comparison evaluates to 1 or 0, so SUM(a = b) counts the rows where a equals b. Aggregates skip NULL, and a comparison with NULL is NULL.
- Text compares as text. substr(), strftime(), date() and CASE are available. Quote strings with single quotes.
- ROUND(x) rounds half away from zero.
- A query that runs longer than 20 seconds is stopped and counts as a failure.

## Data window

The database holds the flights reported for calendar year 2025 only, January 1 to December 31, 2025. A question about any other period cannot be answered from it.

## When to abstain

If the question cannot be answered from this database, or is too ambiguous to answer, set "abstain" to true, give the reason in "ambiguity_reason", and you may leave "sql" empty. Otherwise set "abstain" to false and "ambiguity_reason" to "".

# Database

```sql
CREATE TABLE flights (
  FlightDate TEXT,
  DayOfWeek INTEGER,
  Reporting_Airline TEXT,
  DOT_ID_Reporting_Airline INTEGER,
  Origin TEXT,
  Dest TEXT,
  CRSDepTime INTEGER,
  DepDelay INTEGER,
  ArrDelay INTEGER,
  ArrDel15 INTEGER,
  Cancelled INTEGER,
  CancellationCode TEXT,
  Diverted INTEGER,
  DivReachedDest INTEGER,
  DivArrDelay INTEGER,
  Flights INTEGER,
  Distance INTEGER,
  CarrierDelay INTEGER,
  WeatherDelay INTEGER,
  NASDelay INTEGER,
  SecurityDelay INTEGER,
  LateAircraftDelay INTEGER
);
```

# Field definitions (BTS record layout)

From the BTS Reporting Carrier On-Time Performance record layout (readme.html in the 2025 monthly files).

| Column | Official definition |
| --- | --- |
| FlightDate | Flight Date (yyyymmdd) |
| DayOfWeek | Day of Week |
| Reporting_Airline | Unique Carrier Code. When the same code has been used by multiple carriers, a numeric suffix is used for earlier users, for example, PA, PA(1), PA(2). Use this field for analysis across a range of years. |
| DOT_ID_Reporting_Airline | An identification number assigned by US DOT to identify a unique airline (carrier). A unique airline (carrier) is defined as one holding and reporting under the same DOT certificate regardless of its Code, Name, or holding company/corporation. |
| Origin | Origin Airport |
| Dest | Destination Airport |
| CRSDepTime | CRS Departure Time (local time: hhmm) |
| DepDelay | Difference in minutes between scheduled and actual departure time. Early departures show negative numbers. |
| ArrDelay | Difference in minutes between scheduled and actual arrival time. Early arrivals show negative numbers. |
| ArrDel15 | Arrival Delay Indicator, 15 Minutes or More (1=Yes) |
| Cancelled | Cancelled Flight Indicator (1=Yes) |
| CancellationCode | Specifies The Reason For Cancellation |
| Diverted | Diverted Flight Indicator (1=Yes) |
| DivReachedDest | Diverted Flight Reaching Scheduled Destination Indicator (1=Yes) |
| DivArrDelay | Difference in minutes between scheduled and actual arrival time for a diverted flight reaching scheduled destination. The ArrDelay column remains NULL for all diverted flights. |
| Flights | Number of Flights |
| Distance | Distance between airports (miles) |
| CarrierDelay | Carrier Delay, in Minutes |
| WeatherDelay | Weather Delay, in Minutes |
| NASDelay | National Air System Delay, in Minutes |
| SecurityDelay | Security Delay, in Minutes |
| LateAircraftDelay | Late Aircraft Delay, in Minutes |

## DayOfWeek codes (BTS lookup table)

```csv
Code,Description
"1","Monday"
"2","Tuesday"
"3","Wednesday"
"4","Thursday"
"5","Friday"
"6","Saturday"
"7","Sunday"
"9","Unknown"
```

# Rules stated explicitly

- R2. On-time arrival percentage uses every scheduled operation reported for the month as its denominator, including cancelled and diverted flights.
- R3. Cancelled and diverted flights are never on time, including a diverted flight that later reached its destination.
- R2a. An operated flight (neither cancelled nor diverted) with no recorded arrival delay counts as on time.
- R4, R6, R5. A late flight is split across delay causes in proportion to its minutes of each cause. Round each cause's monthly count to whole flights, then divide by every scheduled operation to get the cause percentage.
- R8. Airport arrival counts include cancelled and diverted flights that were scheduled to arrive at that airport.
- R11. National rates are pooled over all flights, never averaged across carriers.
- R12. FlightDate is stored as yyyy-mm-dd, not yyyymmdd as the field description says.

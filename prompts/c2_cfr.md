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

# Official reporting definitions (BTS and DOT)

## From the DOT Air Travel Consumer Report, "Flight Delays" section (2025 issues)

> This section provides information about airline on-time performance, flight delays, and cancellations. It is based on data filed by airlines each month with the Department of Transportation's Bureau of Transportation Statistics (Office of Airline Information), as described in 14 CFR Part 234 of DOT's regulations. It covers nonstop operated and marketed scheduled-service flights between points within the United States (including territories) by the fourteen (14) U.S. air carriers that have at least half of one percent of total domestic scheduled-service passenger revenues.
>
> The reportable airports with respect to which data must be submitted to the Department are those large, medium, small, or non-hub airports as defined in 49 U.S.C. 47102. [...] This report includes the 30 largest U.S. airports, except Table 5, which lists more than 200 airports in alphabetical order with the corresponding on-time arrival and departure percentages.
>
> A flight is counted as "on-time" if it operated less than 15 minutes after the scheduled time shown in the carriers' Computerized Reservations Systems (CRS). All tables in this report except Table 4 are based on gate arrival times; Table 4 is based on gate departure times.
>
> [...] A carrier may voluntarily file data for its entire domestic system. Tables 2, 2A, 3, and 4 are limited to the 30 largest airports; Tables 5, 6, 6A, 7 and 7A contain data on flights to/from all airports that were reported.
>
> Tables 1 through 4 display percentages of flight operations that were on-time. Tables 1, 1A, 1B, 2 and 2A present data by marketing or reporting carrier [...]
>
> Tables 6 and 6A display the number of operations, number of flight cancellations, and percentage of cancellations by air carrier marketing and reporting flights at all airports and for the air carriers' domestic system. Table 7 and 7A displays airline flight delay causation data by categories, and Table 7B provides an overall graphic representation of that data.

## From the DOT Air Travel Consumer Report, notes to Table 7A, causes of delay (2025 issues)

> \* Causes of Delay:
> · Air Carrier Delay: The cause of the cancellation or delay was due to circumstances within the airline's control (e.g. maintenance or crew problems, etc.).
> · Extreme Weather Delay: Significant meteorological conditions (actual or forecasted) that, in the judgment of the carrier, delays or prevents the operation of a flight.
> · National Aviation System Delay: Delays and cancellations attributable to the national aviation system refer to a broad set of conditions -- non-extreme weather conditions, airport operations, heavy traffic volume, air traffic control, etc.
> · Security Delay: Delays caused by evacuation of terminal or concourse, re-boarding of aircraft because of security breach, inoperative screening equipment and long lines more than 29 minutes at screening areas.
> · Late Arriving Aircraft Delay: Previous flight with same aircraft arrived late which caused the present flight to depart late.
> A "cancelled" flight is a flight that was not operated but was in the carrier's computer reservation system within 7 days of the scheduled departure. A "diverted" flight is a flight which is operated from the scheduled origin point to a point other than the scheduled destination point in the carrier's published schedule.
>
> All U.S. airlines with at least half of one percent of total domestic scheduled-service passenger revenue
> \* Note: For simplicity, statistics are displayed to one decimal place. Actual ranking order is calculated to nine decimal places.

## From the DOT Air Travel Consumer Report, December 2025 issue, note on Alaska and Hawaiian

> On October 29, 2025, Alaska Airlines and Hawaiian Airlines received a Single Operating Certificate from the FAA in the name of "Alaska Airlines, Inc. and/or Hawaiian Airlines, Inc." As such, FAA now recognizes Alaska/Hawaiian as a single certificated carrier. Hawaiian Airlines branded flights are now operated by Alaska Airlines.

## From BTS Technical Reporting Directive No. 39, On-Time Performance (2025)

> II. 4. The reportable flight operations for which data must be submitted to the Department are (1) all scheduled nonstop domestic passenger operations, including a mechanically delayed flight, to or from any reportable airport, operated by a reporting air carrier to or from any reportable airport; and (2) all scheduled nonstop domestic passenger operations, including a mechanically delayed flight, to or from any reportable airport, operated by a codeshare partner of the reporting carrier's, and marketed under only one U.S. carrier's (the reporting carrier's) code. [...]
>
> III. 1. (3). 'Flight' for purposes of the data to be reported to the Department, means one or more scheduled nonstop operations identified by a specific flight number in conjunction with a specific origin-destination city-pair designation; e.g., flight 102 DCA-ATL-MIA includes two separate flights (DCA-ATL, ATL-MIA).
>
> (5). 'Flight operation' means a specific operation of a given flight on a given day, e.g., if flight 102 DCA-ATL operated daily during the month of July, then it had 31 flight operations in July.
>
> (6). 'Gate arrival time' is the instance when the pilot sets the aircraft parking brake after arriving at the airport gate or passenger unloading area. [...]
>
> 2. (1). Each reporting air carrier will file Form 234 for each calendar month. Each report will include all nonstop domestic passenger scheduled flight operation operated or marketed by the reporting carrier that serve one or more of the reportable airports.
>
> L. Gate Arrival Time (Actual) in Local Time (Complete this field for all flights that reach their scheduled destination airport – otherwise, report NO data between the commas separating the fields)
>
> R. Arrival Delay (Difference in Minutes between Actual Arrival Time and CRS Scheduled Arrival Time): L minus K (Complete this field for all flights that reach their scheduled destination airport – otherwise, report NO data between the commas separating the fields)
>
> CANCELLATION CODES: A-Carrier Caused, B-Weather, C-National Aviation System, D-Security. DELAY CODES: E-Carrier Caused, F-Weather, G-National Aviation System, H-Security, I-Late Arriving Aircraft.
>
> 3.a. (1). All scheduled and actual arrival and departure times will be reported in local time using a 24-hour clock; e.g., 3:15 p.m. will be 1515, midnight is 2400, and one minute after midnight is 0001. [...]
>
> (3). Flight operations that begin and end in different months will be reported in the month in which they begin.
>
> (4). Extra-section, nonscheduled and charter flights will not be reported in Part 234 [...]
>
> 5. Reporting the Causes of Canceled and Delayed Flights
>
> 1. There are four categories for cancellation: A. Air Carrier B. Extreme Weather C. National Aviation System D. Security
>
> 2. There are five categories for delayed flights: E. Air Carrier F. Extreme Weather G. National Aviation System H. Security I. Late Arriving Aircraft
>
> 3. Causal data must be reported for canceled and late arriving flights (flights that arrive at the destination airport 15 minutes or more after the scheduled arrival time. No causal data are required for flights that are considered on-time or for diverted flights.
>
> 4. For all late flights, you account for the cause and length of departure delays of 5 minutes or longer (with the exception of No. 5 below). Carriers may choose to report only the predominant departure delay, but they must do it on a consistent basis. [...]
>
> 5. When there are multiple causes of delays that start at the same time, report the cause of delay having the longest duration.
>
> 6. Reported delay minutes must equal the arrival delay. When the arrival delay is greater than the departure delay, the difference is attributed to NAS.
>
> 7. When departure delay is greater than the arrival delay, report the arrival delay minutes. If there were multiple delay causes, prorate the time-savings to each cause of delay. Report in whole minutes and do not report a negative number for the length of delay.
>
> 8. Causal delay minutes assigned to late arriving aircraft can be equal to or less than, but not more than the delay time of the previous flight operated with the same aircraft with one exception [...]

## From BTS TranStats, "Airline On-Time Performance: Delay Causes" page

> A flight is considered delayed when it arrived 15 or more minutes than the schedule (see definitions in Frequently Asked Questions). Delayed minutes are calculated for delayed flights only. When multiple causes are assigned to one delayed flight, each cause is prorated based on delayed minutes it is responsible for. The displayed numbers are rounded and may not add up to the total.

> § 234.2 Definitions.

> For the purpose of this part:

> Cancelled flight means a flight operation that was not operated, but was listed in a carrier's computer reservation system within seven calendar days of the scheduled departure.

> Discontinued flight means a flight dropped from a carrier's computer reservation system more than seven calendar days before its scheduled departure.

> Diverted flight means a flight which is operated from the scheduled origin point to a point other than the scheduled destination point in the carrier's published schedule. For example, a carrier has a published schedule for a flight from A to B to C. If the carrier were to actually fly an A to C operation, the A to B segment is a diverted flight, and the B to C segment is a cancelled flight.

> Extra-section flight means a flight conducted as an integral part of scheduled passenger service, that has not been provided for in published schedules and is required for transportation of traffic that cannot be accommodated on the regularly scheduled flight.

> Flight means any nonstop scheduled passenger flight segment with a specific flight number scheduled to be operated pursuant to a published schedule within a specific origin-destination city pair, other than transborder or foreign air transportation. In the case of reporting to computer reservations system vendors, flight also means one-stop or multi-stop single plane scheduled operations that include any flight segments for which performance is reported pursuant to this part.

> Late or late flight means a flight that arrives at the gate 15 minutes or more after its published arrival time.

> On-time means a flight that arrives less than 15 mintues after its published arrival time.

> On-time performance means the percentage of scheduled operations of a specific flight that an air carrier operates on-time during a month.

# BTS field definitions for the kept columns (verbatim)

Source: `readme.html` inside each BTS prezipped monthly file of the Reporting Carrier On-Time Performance (1987-present) table, section "RECORD LAYOUT" (identical in all 12 files for 2025; sha256 0ba795b87d903d1b556ea93c19924cab0d240deb478e53a2f551b37ea6686867). The same layout is published on TranStats for this table. US government work, public domain. Only the 22 kept columns are listed, in table order; the definitions are copied unchanged.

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

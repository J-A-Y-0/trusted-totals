-- Reporting views over the flights table (2025 BTS on-time records).
-- One scheduled operation per row. Expose dimensions and derived outcomes only.
CREATE TEMP VIEW flight_outcomes AS
SELECT
  FlightDate, DayOfWeek, Reporting_Airline, DOT_ID_Reporting_Airline, Origin, Dest,
  Distance,
  substr(FlightDate, 1, 7) AS month,
  (CRSDepTime / 100) % 24 AS dep_hour,
  (Distance / 500) * 500 AS distance_band_500mi,
  (Cancelled = 0 AND Diverted = 0) AS operated,
  (Cancelled = 1) AS is_cancelled,
  (Diverted = 1) AS is_diverted,
  CASE WHEN Cancelled = 1 THEN CancellationCode END AS cancellation_reason,
  (Cancelled = 0 AND COALESCE(DepDelay, 0) < 15) AS departure_on_time,
  (Cancelled = 0 AND Diverted = 0 AND COALESCE(ArrDel15, 0) = 0) AS on_time,
  (ArrDel15 = 1) AS late,
  CASE WHEN ArrDel15 = 1 THEN CarrierDelay * 1.0 / NULLIF(CarrierDelay + WeatherDelay + NASDelay + SecurityDelay + LateAircraftDelay, 0) END AS carrier_share,
  CASE WHEN ArrDel15 = 1 THEN WeatherDelay * 1.0 / NULLIF(CarrierDelay + WeatherDelay + NASDelay + SecurityDelay + LateAircraftDelay, 0) END AS weather_share,
  CASE WHEN ArrDel15 = 1 THEN NASDelay * 1.0 / NULLIF(CarrierDelay + WeatherDelay + NASDelay + SecurityDelay + LateAircraftDelay, 0) END AS nas_share,
  CASE WHEN ArrDel15 = 1 THEN SecurityDelay * 1.0 / NULLIF(CarrierDelay + WeatherDelay + NASDelay + SecurityDelay + LateAircraftDelay, 0) END AS security_share,
  CASE WHEN ArrDel15 = 1 THEN LateAircraftDelay * 1.0 / NULLIF(CarrierDelay + WeatherDelay + NASDelay + SecurityDelay + LateAircraftDelay, 0) END AS late_aircraft_share
FROM flights;

-- carrier_month_delay_causes: one row per month and reporting carrier.
--   scheduled_operations   every scheduled operation reported (cancelled and diverted included)
--   <cause>_flights        late flights apportioned to the cause, rounded to whole flights
--   <cause>_pct            100 * <cause>_flights / scheduled_operations
CREATE TEMP VIEW carrier_month_delay_causes AS
SELECT month, Reporting_Airline,
  COUNT(*) AS scheduled_operations,
  ROUND(TOTAL(carrier_share)) AS carrier_flights,
  ROUND(TOTAL(weather_share)) AS weather_flights,
  ROUND(TOTAL(nas_share)) AS nas_flights,
  ROUND(TOTAL(security_share)) AS security_flights,
  ROUND(TOTAL(late_aircraft_share)) AS late_aircraft_flights,
  100.0 * ROUND(TOTAL(carrier_share)) / COUNT(*) AS carrier_pct,
  100.0 * ROUND(TOTAL(weather_share)) / COUNT(*) AS weather_pct,
  100.0 * ROUND(TOTAL(nas_share)) / COUNT(*) AS nas_pct,
  100.0 * ROUND(TOTAL(security_share)) / COUNT(*) AS security_pct,
  100.0 * ROUND(TOTAL(late_aircraft_share)) / COUNT(*) AS late_aircraft_pct
FROM flight_outcomes
GROUP BY month, Reporting_Airline;

-- national_month_delay_causes: the same per month for all reporting carriers pooled together
-- (national figures are pooled over all flights, never averaged across carriers).
CREATE TEMP VIEW national_month_delay_causes AS
SELECT month,
  COUNT(*) AS scheduled_operations,
  ROUND(TOTAL(carrier_share)) AS carrier_flights,
  ROUND(TOTAL(weather_share)) AS weather_flights,
  ROUND(TOTAL(nas_share)) AS nas_flights,
  ROUND(TOTAL(security_share)) AS security_flights,
  ROUND(TOTAL(late_aircraft_share)) AS late_aircraft_flights,
  100.0 * ROUND(TOTAL(carrier_share)) / COUNT(*) AS carrier_pct,
  100.0 * ROUND(TOTAL(weather_share)) / COUNT(*) AS weather_pct,
  100.0 * ROUND(TOTAL(nas_share)) / COUNT(*) AS nas_pct,
  100.0 * ROUND(TOTAL(security_share)) / COUNT(*) AS security_pct,
  100.0 * ROUND(TOTAL(late_aircraft_share)) / COUNT(*) AS late_aircraft_pct
FROM flight_outcomes
GROUP BY month;

-- airport_month_arrivals: one row per month, arrival airport and reporting carrier.
--   scheduled_arrivals   flights scheduled to arrive at the airport, cancelled and diverted included
--   on_time_arrivals     those that were on time (flight_outcomes.on_time)
-- Airport rates pool the rows: SUM(on_time_arrivals) / SUM(scheduled_arrivals).
CREATE TEMP VIEW airport_month_arrivals AS
SELECT month, Dest AS airport, Reporting_Airline,
  COUNT(*) AS scheduled_arrivals,
  SUM(on_time) AS on_time_arrivals
FROM flight_outcomes
GROUP BY month, Dest, Reporting_Airline;

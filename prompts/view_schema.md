## Reporting views

- `flight_outcomes`, one row per reported operation. Dimensions are `FlightDate`, `month` (YYYY-MM), `DayOfWeek`, `Reporting_Airline`, `DOT_ID_Reporting_Airline`, `Origin`, `Dest`, `Distance`, `dep_hour`, `distance_band_500mi` and `cancellation_reason`. The integer outcome flags are `operated`, `is_cancelled`, `is_diverted`, `on_time`, `departure_on_time` and `late`. The fractional delay-cause columns are `carrier_share`, `weather_share`, `nas_share`, `security_share` and `late_aircraft_share`.
- `carrier_month_delay_causes`, one row per `month` and `Reporting_Airline`, and `national_month_delay_causes`, one row per `month`. Both expose `scheduled_operations` and `<cause>_flights` and `<cause>_pct` for `carrier`, `weather`, `nas`, `security` and `late_aircraft`.
- `airport_month_arrivals`, one row per `month`, destination `airport` and `Reporting_Airline`, with `scheduled_arrivals` and `on_time_arrivals`.

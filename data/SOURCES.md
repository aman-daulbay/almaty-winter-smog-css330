# Data sources

All files in `data/raw/` are saved exactly as downloaded. Re-create them with:

```
.venv/bin/python scripts/download_data.py
```

Date accessed for all sources: **2026-12-07**.

---

## Source 1: Hourly PM2.5, Almaty (OpenAQ archive, AirNow feed)

| Item | Value |
|---|---|
| Name | OpenAQ location 8876 "Almaty", PM2.5 sensor 25903 |
| Publisher | OpenAQ (aggregator). Original provider listed by OpenAQ: **AirNow**; owner listed as "Unknown Governmental Organization" |
| Location page | https://explore.openaq.org/locations/8876 |
| Bucket | `s3://openaq-data-archive` (AWS Registry of Open Data, public, no key): https://registry.opendata.aws/openaq/ |
| Exact URLs | List: `https://openaq-data-archive.s3.amazonaws.com/?list-type=2&prefix=records/csv.gz/locationid=8876/` |
| | Files: `https://openaq-data-archive.s3.amazonaws.com/records/csv.gz/locationid=8876/year=YYYY/month=MM/location-8876-YYYYMMDD.csv.gz` |
| License | OpenAQ location page shows **"US Public Domain (usa.gov label 1.0)"**. AWS registry entry for the bucket: "License: Varies, depends on data provider". Attribution: OpenAQ and AirNow / U.S. Department of State. |
| Saved as | `data/raw/openaq_location_8876/location-8876-YYYYMMDD.csv.gz` (1,555 daily gzipped CSV files, 6.1 MB) |
| Date range | 2020-04-09 22:00 (+06:00) to 2025-11-14 16:00 (+05:00) |
| Rows | 34,534 hourly rows (all files together) |
| Columns | `location_id, sensors_id, location, datetime, lat, lon, parameter, units, value` |
| Coordinates | 43.252855, 76.93118 |

### Why not the State Department file directly

The preferred source was the U.S. State Department "DOS Historical Data" files
(`https://dosairnowdata.org/dos/historical/Almaty/<YEAR>/Almaty_PM2.5_<YEAR>_YTD.csv`).
On 2026-12-07 the host `dosairnowdata.org` does not resolve (DNS SERVFAIL), and the
Wayback Machine has no copy of any Almaty file. Reports say the State Department stopped
the embassy air-quality data program in 2025. The disclaimer page for that data could not
be reached, so its wording is not quoted here. OpenAQ's archive is the closest copy
of the same AirNow feed that is still public.

**Caveat:** OpenAQ does not name the monitor's owner ("Unknown Governmental
Organization"). We assume it is the U.S. Consulate General Almaty monitor because the
provider is AirNow, but OpenAQ does not confirm this. Say so in the report.

### Raw-data problems seen (not fixed here)

1. **No QC flag column and no -999 codes.** The original DOS files had `QC Name` and
   -999 for missing hours. OpenAQ drops those rows, so missing hours are simply absent
   rows, not coded values.
2. **Missing hours:** 49,076 hours in the full span, only 34,534 present (14,542 missing, ~30%).
3. **Long gaps**, e.g. 145 days (2022-04-30 to 2022-09-22), 49 days (Apr-Jun 2021),
   38 and 37 days (Jan-Apr 2021), 26 days (Oct-Nov 2021), 24 days (Feb-Mar 2023).
   There are 71 gaps longer than 1 day.
4. **Uneven winter coverage** (Dec-Feb hours): 2020/21: 972, 2021/22: 1,238,
   2022/23: 1,233, 2023/24: 2,020, 2024/25: 2,153 (a full winter has about 2,160).
5. **Timezone change inside the data:** `datetime` is local time with an offset.
   It is `+06:00` up to 2024-03-09 00:00 and `+05:00` from 2024-03-09 01:00
   (20,113 vs 14,421 rows). Kazakhstan officially moved to UTC+5 on 2024-03-01,
   so the offset changes about 8 days late. Convert everything to UTC before joining,
   and check the rows from 2024-03-01 to 2024-03-09.
6. **Negative values:** 57 rows below 0 (-1: 37, -2: 14, -3: 6). PM2.5 cannot be negative
   (instrument noise near zero).
7. **Zero values:** 84 rows exactly 0.
8. **High values:** max 396 µg/m³. These are plausible winter smog peaks, not errors,
   but check them as outliers.
9. **Constant columns:** `location_id`, `sensors_id`, `location`, `lat`, `lon`,
   `parameter`, `units` have one value each, so they carry no information.
10. **Data split into 1,555 small files**, one per day, so they must be combined.
11. `units` contains a non-ASCII character (`µg/m³`); read files as UTF-8.
12. No duplicate rows or duplicate timestamps were found.

---

## Source 2: Hourly weather, Almaty (Open-Meteo Historical Weather API)

| Item | Value |
|---|---|
| Name | Open-Meteo Historical Weather API (ERA5 / ERA5-Land reanalysis based) |
| Publisher | Open-Meteo, https://open-meteo.com |
| Exact URL | `https://archive-api.open-meteo.com/v1/archive?latitude=43.252855&longitude=76.93118&start_date=2020-04-01&end_date=2025-11-30&hourly=temperature_2m,relative_humidity_2m,wind_speed_10m,wind_direction_10m,precipitation,surface_pressure,boundary_layer_height&timezone=GMT` |
| License | API data under **Attribution 4.0 International (CC BY 4.0)**, https://creativecommons.org/licenses/by/4.0/ . The free API is for non-commercial use (Open-Meteo README, https://github.com/open-meteo/open-meteo). Attribution: "Weather data by Open-Meteo.com". |
| Saved as | `data/raw/open_meteo_almaty_hourly.json` (2.5 MB, raw JSON response) |
| Date range | 2020-04-01T00:00 to 2025-11-30T23:00 (GMT) |
| Rows | 49,680 hourly rows |
| Columns (`hourly`) | `time, temperature_2m, relative_humidity_2m, wind_speed_10m, wind_direction_10m, precipitation, surface_pressure, boundary_layer_height` |
| Units | °C, %, km/h, °, mm, hPa, m |

All requested variables were available.

### Raw-data problems seen (not fixed here)

1. **Timezone:** times are GMT/UTC with no offset in the string (`2024-01-01T00:00`),
   while PM2.5 uses local time with `+06:00`/`+05:00`. Join only after converting to UTC.
2. **Nested JSON:** values sit in parallel lists under `hourly`; units in `hourly_units`.
3. **`boundary_layer_height` missing for 4,368 hours: all of 2024-01-01 to 2024-06-30**
   (half a year, including winter 2023/24). Other columns have no missing values.
4. **Grid snapping:** we asked for 43.2529, 76.9312; the API returned the grid cell
   43.26889, 76.95067 (elevation 801 m). This is model data for a ~10 km cell, not a
   station measurement. Almaty's mountain valley inversions may be smoothed.
5. **Wind direction** is in degrees (1-360), a circular value: it cannot be averaged directly.
6. **Wind speed** is in km/h (not m/s).
7. Weather covers more hours (49,680) than PM2.5 (34,534), so a join leaves
   many weather rows with no PM2.5.
8. Ranges look physically plausible: temperature -28.4 to 39.1 °C, humidity 7-100 %,
   wind 0-38.6 km/h, precipitation 0-10.6 mm, pressure 907.7-951.5 hPa, BLH 10-3,935 m.

---

## Optional third source

Not added (Kazhydromet / data.egov.kz were skipped because of time).

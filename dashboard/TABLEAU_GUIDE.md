# Building the Almaty PM2.5 dashboard in Tableau Public (about 30 minutes)

Dashboard title: **Almaty winter smog: which weather conditions drive PM2.5?**
Audience: Almaty akimat and residents.

Files used (both made by `dashboard/build_dashboard.py`):

| File | Grain | Rows | Used for |
|---|---|---|---|
| `tableau_daily.csv` | one row per day | 1,399 | KPIs, calendar heatmap, scatter |
| `tableau_hourly.csv` | one row per hour | 35,129 | hourly profile, wind sector |

Install Tableau Public (free desktop app): https://public.tableau.com/app/discover → "Create" → download Tableau Public.
A finished HTML version of the same dashboard is in `dashboard/dashboard.html` for comparison.

---

## 1. Connect the data (3 min)

1. Open Tableau Public. Under **Connect → To a File → Text file**, choose `tableau_daily.csv`.
2. On the Data Source page check the field types (click the small icon above each column):
   - `Date` → **Date**
   - `Year`, `Month`, `Hour` → leave as Number but drag them to **Dimensions** later (right-click → Convert to Dimension).
   - `Heating season`, `Exceeds WHO 24h (15)` → **Boolean**
   - all fields ending in a unit, e.g. `PM2.5 daily mean (µg/m³)` → **Number (decimal)**
3. Add the hourly file as a **second data source**: menu **Data → New Data Source → Text file → `tableau_hourly.csv`**.
   Set `Datetime (local)` → **Date & Time**, `Date` → **Date**.
   Do not join the two files (different grain). Filters are linked across them in step 5.
4. Rename the sources (right-click in the Data pane): `Daily` and `Hourly`.

## 2. Calculated fields (5 min)

Create each one with **Analysis → Create Calculated Field** in the data source shown.

**Daily source**

| Name | Formula |
|---|---|
| `Mean PM2.5` | `AVG([PM2.5 daily mean (µg/m³)])` |
| `% days above WHO` | `SUM(IIF([Exceeds WHO 24h (15)], 1, 0)) / COUNT([Date])` (Format → Percentage, 0 decimals) |
| `Worst day PM2.5` | `MAX([PM2.5 daily mean (µg/m³)])` |
| `Number of days` | `COUNTD([Date])` |
| `WHO guideline` | `15` |
| `AQI order` | `CASE [AQI-style category] WHEN "Good" THEN 1 WHEN "Moderate" THEN 2 WHEN "Unhealthy for sensitive groups" THEN 3 WHEN "Unhealthy" THEN 4 WHEN "Very unhealthy" THEN 5 ELSE 6 END` |

**Hourly source**

| Name | Formula |
|---|---|
| `Mean hourly PM2.5` | `AVG([PM2.5 hourly (µg/m³)])` |
| `Sector order` | `CASE [Wind sector] WHEN "N" THEN 1 WHEN "NE" THEN 2 WHEN "E" THEN 3 WHEN "SE" THEN 4 WHEN "S" THEN 5 WHEN "SW" THEN 6 WHEN "W" THEN 7 ELSE 8 END` |

Season colours (use everywhere: click the Season legend → Edit Colors):
Winter `#2B6CB0`, Spring `#38A169`, Summer `#DD8A1E`, Autumn `#9C4221`.

## 3. Sheets (15 min)

### 3.1 Sheet "KPIs" (Daily)

1. Drag **Measure Names** to Columns, **Measure Values** to Text.
2. In the Measure Values card keep only: `Mean PM2.5`, `% days above WHO`, `Worst day PM2.5`, `Number of days`. Remove the rest.
3. Marks → Text: font size 24, bold. Format `Mean PM2.5` and `Worst day PM2.5` to 1 decimal.
4. Alias the headers (right-click header → Edit Alias): "Mean daily PM2.5 (µg/m³)", "Days above WHO 15 µg/m³", "Worst day (µg/m³)", "Days with data".
5. Expected values with no filter: **28.5 | 53% | 229.0 (2020-12-24) | 1,399**.

Worst-day date that follows the filters: make a small sheet "Worst day": Rows `Date` (exact date, discrete), Text `PM2.5 daily mean (µg/m³)` (SUM). Drag `Date` to Filters → Top → By field → Top 1 by Max of `PM2.5 daily mean (µg/m³)`, then on this sheet right-click the Year, Season, Heating season and Month filters → **Add to Context**, so they apply before the Top 1.

Alternative look (separate tiles): make four tiny sheets, one measure each on Text, and place them side by side on the dashboard.

### 3.2 Sheet "Calendar heatmap" (Daily)

1. Columns: `Month` (as Dimension, discrete). Rows: `Year` (Dimension, discrete).
2. Marks: **Square**. Colour: `AVG(PM2.5 daily mean (µg/m³))`, palette **Orange-Red** (Sequential), Edit Colors → Start 0.
3. Label: same measure, format 0 decimals.
4. Tooltip: `<Year> <Month>: <AVG(PM2.5 daily mean)> µg/m³, <CNT(Date)> days with data`.
5. Title: "Monthly mean PM2.5 by year". Empty cells are months without monitor data.

### 3.3 Sheet "PM2.5 vs temperature" (Daily)

1. Columns: `Temperature (°C)`, Rows: `PM2.5 daily mean (µg/m³)`. Turn off **Analysis → Aggregate Measures** so every day is one dot.
2. Marks: **Circle**, Colour: `Season`, opacity 60 %, size small.
3. Detail: `Date`. Tooltip adds `Date`, `Wind speed (m/s)`, `Boundary layer height (m)`.
4. Reference line: right-click the Y axis → Add Reference Line → Entire Table → Constant **15**, label "WHO 15", dashed red.
5. Optional: **Analytics** pane → drag **Trend Line** (Linear or Polynomial) onto the view.
6. Title: "Colder days are smoggier: PM2.5 vs temperature".

### 3.4 Sheet "Hourly profile" (Hourly)

1. Columns: `Hour` (Dimension, continuous is fine). Rows: `Mean hourly PM2.5`.
2. Marks: **Line**, Colour: `Season` (same colours as above).
3. Title: "Average PM2.5 by hour of day (local time)". Axis title: "µg/m³".

### 3.5 Sheet "Wind sector" (Hourly)

1. Columns: `Wind sector`, Rows: `Mean hourly PM2.5`. Marks: **Bar**.
2. Sort `Wind sector` by field `Sector order` (right-click → Sort → Field → Sector order, Ascending), so the bars read N, NE, E, … NW.
3. Colour: `Mean hourly PM2.5`, palette Orange-Red. Label: 1 decimal.
4. Tooltip: add `CNT(PM2.5 hourly)` as "hours".
5. Title: "Mean hourly PM2.5 by wind direction (wind blowing from)".

Optional 6th sheet "Daily time series" (Daily): Columns `DAY(Date)` continuous, Rows `PM2.5 daily mean`, Marks Circle, Colour `AQI-style category` (sort by `AQI order`, colours Good `#00A65A`, Moderate `#E6C300`, USG `#FF7E00`, Unhealthy `#E0201B`, Very unhealthy `#8F3F97`, Hazardous `#7E0023`), reference line 15.

## 4. Filters (3 min)

Fields in both files have the same names, so link them once:
**Data → Edit Blend Relationships** (or Data → Edit Relationships) → primary `Daily`, secondary `Hourly` → Custom → add `Year`, `Season`, `Month`, `Heating season`.

Then on any Daily sheet:

1. Drag `Year`, `Season`, `Heating season`, `Month` to Filters (select all values).
2. Right-click each filter → **Apply to Worksheets → All Using Related Data Sources**. This makes one filter control every sheet, including the hourly ones.
3. Right-click each filter → **Show Filter**. Style: Year = Multiple values (dropdown), Season = Multiple values (list), Heating season = Single value (list) with "All", Month = Multiple values (dropdown).

If "All Using Related Data Sources" is greyed out, the relationship in step 4 is missing.

## 5. Dashboard layout (4 min)

1. **New Dashboard**. Size: **Automatic** (or Fixed 1400 × 1000).
2. Add a **Text** object at the top: title + one subtitle line "Daily and hourly PM2.5 at the Almaty AirNow monitor with ERA5 weather, Apr 2020 to Nov 2025. Dashed line = WHO 24-h guideline (15 µg/m³)."
3. Layout (use a Vertical container, then Horizontal containers inside):

```
+------------------------------------------------------------+
| Title / subtitle                                            |
| Filters: Year | Season | Heating season | Month (horizontal)|
| KPIs (full width)                                           |
+-----------------------------+------------------------------+
| Calendar heatmap            | PM2.5 vs temperature         |
+-----------------------------+------------------------------+
| Hourly profile              | Wind sector                  |
+-----------------------------+------------------------------+
| Sources footnote (Text)                                     |
+------------------------------------------------------------+
```

4. Make one legend (Season) floating or put it under the filters; delete duplicate legends.
5. Optional action: **Dashboard → Actions → Add Action → Filter**, source sheet "Calendar heatmap", run on Select, target all sheets. Clicking a month-year cell then filters the other views.
6. Footnote text (copy exactly):
   > Sources: PM2.5 from OpenAQ archive, location 8876 "Almaty" (AirNow feed), US Public Domain (usa.gov label 1.0). Weather: Open-Meteo historical weather API (ERA5 reanalysis), CC BY 4.0, "Weather data by Open-Meteo.com". Categories use US EPA PM2.5 AQI breakpoints (2012 table: Good ≤12, Moderate ≤35.4, Unhealthy for sensitive groups ≤55.4, Unhealthy ≤150.4, Very unhealthy ≤250.4, Hazardous above), applied to daily means. Gaps in the monitor record (2021, 2022) make yearly figures not fully comparable.

## 6. Save and export (2 min)

- Tableau Public saves only to your Tableau Public profile: **File → Save to Tableau Public As…** → sign in → name "Almaty PM2.5 dashboard". This publishes it (public). Copy the link for the report.
- To keep a local file for submission: after it opens in the browser, click **Download → Tableau Workbook**, which gives a **.twbx** (packaged workbook including the data). Tableau Public desktop can also **File → Save As → .twbx** in recent versions.
- For slides: **Dashboard → Export Image…** (PNG).

---

## Power BI Desktop alternative (Windows, free)

1. **Get data → Text/CSV** → load `tableau_daily.csv` and `tableau_hourly.csv`. In Power Query set `Date` to Date, `Datetime (local)` to Date/Time, booleans to True/False.
2. Model view: create a small dimension table so one slicer filters both files:
   `Calendar = DISTINCT(SELECTCOLUMNS(tableau_hourly, "Date", tableau_hourly[Date], "Year", tableau_hourly[Year], "Month", tableau_hourly[Month], "Season", tableau_hourly[Season]))`
   (built from the hourly file because it covers every date in the daily file too). Use `tableau_daily[Heating season]` as its own slicer, or add it to `Calendar` with `LOOKUPVALUE` if you need it to filter the hourly visuals as well.
   Relate `Calendar[Date]` 1→* to `tableau_daily[Date]` and to `tableau_hourly[Date]`.
3. Measures (DAX):
   ```
   Mean PM2.5 = AVERAGE(tableau_daily[PM2.5 daily mean (µg/m³)])
   % days above WHO = DIVIDE(COUNTROWS(FILTER(tableau_daily, tableau_daily[Exceeds WHO 24h (15)] = TRUE())), COUNTROWS(tableau_daily))
   Worst day PM2.5 = MAX(tableau_daily[PM2.5 daily mean (µg/m³)])
   Worst day date = MAXX(TOPN(1, tableau_daily, tableau_daily[PM2.5 daily mean (µg/m³)], DESC), tableau_daily[Date])
   Number of days = COUNTROWS(tableau_daily)
   Mean hourly PM2.5 = AVERAGE(tableau_hourly[PM2.5 hourly (µg/m³)])
   ```
4. Visuals: 4 **Card** visuals (KPIs); **Matrix** with Year on rows, Month on columns, `Mean PM2.5` as values + conditional formatting background colour (heatmap); **Scatter chart** X = Temperature, Y = PM2.5 daily mean, Legend = Season, Values = Date; **Line chart** X = Hour, Y = Mean hourly PM2.5, Legend = Season; **Clustered bar** X = Wind sector, Y = Mean hourly PM2.5 (sort via a sector-order column). Add a constant line at 15 in the Analytics pane of the scatter and time-series visuals.
5. Slicers from the `Calendar` table: Year, Season, Heating season, Month. They filter all visuals through the relationships.
6. Save as **.pbix**. Publishing to the web needs a Power BI account; for the course, the .pbix file plus a screenshot is enough.

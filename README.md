# Almaty Winter Smog: Which Weather Conditions Drive PM2.5?

CSS 330 Final Project: "From Raw Data to Data Story" (individual work).

**Question:** How bad is Almaty's air, when is it worst, and which weather conditions push PM2.5 up?
**Audience:** Almaty city akimat (Department of Ecology and Environment) and residents.

## Folder contents

| Path | What it is |
|---|---|
| `notebook.ipynb` | All code: load raw → audit → clean → merge → analysis → tests → models → findings |
| `data/raw/` | Untouched downloads (1,555 daily OpenAQ `.csv.gz` files + 1 Open-Meteo JSON) |
| `data/clean/` | Cleaned, merged hourly and daily tables produced by the notebook |
| `data/SOURCES.md` | Exact URLs, licenses, access date and raw-data problems |
| `scripts/download_data.py` | Re-downloads all raw data (about 6 min) |
| `figures/` | PNG charts saved by the notebook (used in the report) |
| `dashboard/dashboard.html` | Interactive multi-view dashboard (open in any browser, works offline) |
| `dashboard/tableau_*.csv`, `dashboard/TABLEAU_GUIDE.md` | Tableau-ready extracts and the step-by-step guide to rebuild the dashboard in Tableau Public / Power BI |
| `report/report.pdf` | Short report (3–5 pages) |
| `slides/slides.pdf` | Presentation slides |
| `REQUIREMENTS.md`, `PLAN.md` | Project requirements checklist and the work plan |

## How to run

```bash
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -m ipykernel install --user --name css330 --display-name "Python (css330)"
.venv/bin/python scripts/download_data.py      # optional: raw data is already in data/raw/
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebook.ipynb
.venv/bin/python dashboard/build_dashboard.py
```

Plain `pip install -r requirements.txt` in any Python 3.10+ environment works too. Open `notebook.ipynb` in Jupyter and choose **Run All**.

## Data sources

1. **PM2.5, hourly, Almaty:** OpenAQ archive (`s3://openaq-data-archive`, location 8876, provider AirNow), 2020-04-09 to 2025-11-14. License: US Public Domain (AirNow data, as labelled by OpenAQ).
2. **Weather, hourly:** Open-Meteo Historical Weather API (ERA5 reanalysis), grid point near 43.27 N, 76.95 E. License: CC BY 4.0.

Full details are in [data/SOURCES.md](data/SOURCES.md).

## Assumptions (Допущения)

1. **Data source replacement:** The U.S. State Department "DOS AirNow historical data" site (dosairnowdata.org) no longer resolves, so the same AirNow feed was taken from the OpenAQ public archive. OpenAQ lists the owner as "Unknown Governmental Organization". That it is the U.S. Consulate monitor is an assumption, not a confirmed fact.
2. **Timezones:** The UTC offset written in each PM2.5 row was trusted. Rows from 1 to 8 March 2024 (191 rows) may really be UTC+5, so they could be shifted by up to 1 hour. Weather is in UTC. Both sources were joined on UTC hours.
3. **Duplicate timestamps** would be averaged. There are none in this data.
4. **Negative PM2.5** (57 values, down to −3) is instrument noise and was set to NaN. Zeros (84) were kept because they never appear in runs longer than 3 hours.
5. **Spikes:** a spike is a value more than 3× the mean of the hours before and after it, and more than 50 µg/m³ above that mean. Spikes are only flagged in `is_spike` (18 hours), never deleted. High winter values are real smog, not errors.
6. **Gaps:** only gaps of 1–2 hours were filled, by linear interpolation (flag `is_interpolated`). Longer gaps stay missing, and the longest is 145 days in 2022.
7. **Heating season** is 15 Oct to 15 Apr, Almaty's usual heating period. **Winter** means meteorological Dec–Feb.
8. Calendar features and daily grouping use **Asia/Almaty local time**.
9. A **day is valid** only if it has at least 18 measured hours. Interpolated hours don't count.
10. `boundary_layer_height` is missing for Jan–Jun 2024 in the weather source and was not filled. Models that need it drop those rows.
11. **Weather is model (reanalysis) data** for a ~10 km grid cell, not a station at the monitor.
12. **Dashboard:** Tableau and Power BI cannot be run in this environment. The dashboard was built as an interactive Plotly HTML file with the same views, filters and KPIs. `dashboard/TABLEAU_GUIDE.md` and the Tableau-ready CSVs let you rebuild it in Tableau Public (about 30 min) if a `.twbx` is required.
13. **AQI categories** in the dashboard use the US EPA PM2.5 breakpoints (2012 table). The WHO 2021 24-hour guideline (15 µg/m³) is the main threshold in the analysis.
14. **Hour labels:** the winter hourly profile peaks at 16:00 local. A lag check in the notebook shows PM2.5 matches boundary layer height best about 8 h later. This could be a real delay or hour labels shifted in the source. The data were **not** shifted, and all conclusions use daily means.
15. The PDF describes a team project. This version is individual, so all parts are presented by one person.

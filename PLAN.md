# PLAN (time budget: 3 h)

| Stage | Budget | Status | Notes |
|---|---|---|---|
| 1. Requirements | 10 min | [x] done | REQUIREMENTS.md written; Python venv (.venv) created |
| 2. Data | 30 min | [x] done (~15 min) | OpenAQ S3 archive (AirNow feed, loc 8876) PM2.5 2020-04→2025-11 + Open-Meteo ERA5 hourly weather. State Dept site is down, replaced by OpenAQ. See data/SOURCES.md |
| 3. Cleaning | 30 min | [x] done (~10 min) | notebook part 1; data/clean/ hourly 35,129 rows, daily 1,399 days; 10 assumptions → README |
| 4. Analysis | 30 min | [x] done | Parts 2–4: stats, pivots, correlations, Mann-Whitney, chi-square, baseline vs MLR vs RF (time split) |
| 5. Visualization + dashboard | 25 min | [x] done | 9 PNG figures; dashboard/dashboard.html + Tableau guide/CSVs |
| 6. Report + slides | 30 min | [x] done | report/report.pdf (5 pages), slides/slides.pdf (12 slides), DEFENSE_QA.md |
| 7. Final check | 25 min | [x] done | QA agent + own run: notebook 0 errors from a fresh kernel, numbers match report, raw data untouched, lag wording fixed |

Working topic: **Almaty winter smog: which weather conditions drive PM2.5?** (confirmed)

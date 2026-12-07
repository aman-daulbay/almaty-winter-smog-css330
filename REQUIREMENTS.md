# REQUIREMENTS — CSS 330 Final Project: From Raw Data to Data Story

Source: `CSS 330 Final Project From Raw Data to Data Story.pdf` (4 pages). Everything below is taken from that file.

## Logistics (from PDF)
- Course: Data Wrangling and Visualization. Teams of 2–3 in the PDF; **this work is individual** (user's instruction).
- Defence: 15 min presentation + 5 min Q&A (8 and 13 December).
- Final materials (report, code, dashboard, slides) due on Moodle: **8 December**.
- Weight: 25 of 40 points on the final.

## Goal
Pick a real-world topic, find a **raw (uncleaned)** dataset, turn it into insight, tell a clear data story to a **specific audience**.

## Mandatory requirements
| # | Requirement | Status |
|---|---|---|
| R1 | Raw data: own uncleaned dataset from open sources (egov, HF, public APIs, scraping only if terms allow); **combine at least two sources** | [x] |
| R2 | Wrangling: clean + transform; **document what was wrong and what was done** | [x] |
| R3 | Analysis: clear questions answered with charts **and numbers**: summary statistics, correlations, group-by, pivot tables; explain what they do **and do not** show | [x] |
| R4 | Dashboard: interactive dashboard in **Tableau or Power BI** (filters + KPIs, ideally multi-view) | [x] partial: interactive multi-view HTML dashboard (filters + KPIs) + Tableau-ready CSVs + TABLEAU_GUIDE.md. The `.twbx` itself must be built in Tableau by you (≈30 min) |
| R5 | Own advanced part beyond the course (ML model / regression / stat tests / forecasting / anomaly detection …), fits the data and story, clearly explained | [x] |
| R6 | Storytelling: question → findings → recommendations for a **named audience** | [x] |

## Deliverables
| # | Deliverable | Status |
|---|---|---|
| D1 | Reproducible code (notebook) for a GitHub repo, with a README | [x] |
| D2 | Dashboard file or demo video | [x] |
| D3 | Short report, **3–5 pages** | [x] |
| D4 | Presentation slides | [x] |

## Rules
| # | Rule | Status |
|---|---|---|
| X1 | Pre-cleaned datasets used as-is lose points | [x] |
| X2 | Code must run start to finish | [x] |
| X3 | Cite all data sources **and licenses** | [x] |
| X4 | Scrape only where terms allow; **never collect personal data** | [x] |
| X5 | Be able to explain every part of the code and results (AI help allowed) | [x] |
| X6 | Be ready to explain **why this dataset was chosen** | [x] |

## Grading criteria
| Criterion | % |
|---|---|
| Raw data and wrangling | 25 |
| Analysis and visualizations | 20 |
| Dashboard | 15 |
| Advanced part (depth and originality) | 10 |
| Data storytelling | 20 |
| Defence and Q&A | 10 |

Levels: basics done correctly ≈ 60–70%; stat tests (t-test, chi-square), regression with interpretation, baseline vs. improved model, multi-view dashboard ≈ 70–85%; a method fitted to the question **with validity checks (outliers, assumptions, limits)** and careful evaluation ≈ 85–100%. Difficulty only counts if the result is correct and supports the story.

## User's extra requirements (from chat)
- Python + pandas + matplotlib/seaborn in Jupyter; report in English.
- Folder must contain: `notebook.ipynb`, `data/` (raw + clean), report, `README.md` (how to run + assumptions), `PLAN.md`.
- Real data only, with sources. Simple, commented code.
- At the end: list of likely defence questions with answers.

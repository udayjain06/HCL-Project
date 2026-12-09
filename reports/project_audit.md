# Project Completion Audit

**Audit date:** 2026-12-09
**Project:** Student Performance and Attendance Dashboard
**Repository:** https://github.com/udayjain06/HCL-Project
**Scope:** Repository files and locations, local Python validation/tests, native Power BI artifact, and live Oracle FreeSQL objects and query results.

## Status by deliverable

| Deliverable | Status | Evidence |
| --- | --- | --- |
| Problem statement, KPI definitions, grading rules, schema | Complete | docs/problem_statement.md, docs/kpi_definitions.md, docs/grading_rules.md, docs/schema.md, docs/schema.png |
| Source data, edge cases, and 20-student hand check | Complete | data/raw/, data/clean/, data/raw/handcheck_20.csv, docs/edge_cases.md, docs/handcheck_working.md |
| Python cleaning, merge, and quality reports | Complete | python/clean_merge.py, python/clean_merge.ipynb, reports/data_quality_report.md, reports/dq_log.csv |
| Python grade validation | Verified locally | python/validate_grades.py returned 20/20 MATCH when rerun during this audit. |
| Python automated tests | Verified locally | python -m pytest -q returned 8 passed; one non-blocking deprecation warning comes from the installed anyio pytest plugin. |
| Power BI CSV exports and insights | Complete | powerbi/data/ contains the model exports; python/insights.py output is summarized in reports/insights_summary.md. |
| Oracle project data and schema | Verified in live Oracle FreeSQL 26ai | DIM_STUDENT 150, DIM_CLASS 3, DIM_SUBJECT 5, FACT_MARKS 750, FACT_ATTENDANCE 750, HANDCHECK_20_REF 20, GRADES 750, and VW_STUDENT_RESULT 150. |
| Oracle grade procedure | Verified in live Oracle FreeSQL 26ai | CALCULATE_GRADES object status VALID; invocation completed successfully and reported 750 rows processed. |
| Oracle analytical views | Verified in live Oracle FreeSQL 26ai | Seven views are VALID. Row counts: student result 150, class summary 3, low attendance 14, toppers 19, subject detail 750, absent students 12, subject performance 5. |
| Oracle analytics and 20-record comparison | Verified in live Oracle FreeSQL 26ai | Class pass rates 70%, 62%, 58%; 14 low-attendance students; 12 absent records; hand-check comparison returned 20 checked, 20 MATCH, 0 MISMATCH. |
| Power BI report | Complete | Genuine report at powerbi/student_performance_dashboard.pbix. It contains the model and three pages, was opened/reopened in Power BI Desktop, and the saved report is open there. |
| Power BI screenshots | Complete | Genuine Desktop captures at docs/img/page1_overview.png, page2_performance.png, and page3_attendance.png. CSV previews remain separate and labeled as previews. |
| Demo item | Preview retained; owner review remains | demo/preview_walkthrough.mp4 is a silent 12-second static preview, not a live app recording. The owner asked to handle/review the demo portion. |
| README and audit | Updated | README.md now points to the implemented artifacts and records the observed verification results. |
| GitHub synchronization | Verified after push | The audited files, Power BI report, and genuine screenshots are published on origin/main; the remote main ref was checked after the push. |

## Validation run during this audit

- python python/validate_grades.py returned Validation Score: 20/20 MATCH.
- python -m pytest -q returned 8 passed and 1 warning.

The Oracle comparison was run against HANDCHECK_20_REF and actual STUDENT_RESULTS/GRADES. It checked overall grade and status, valid subject count, total and average marks, attendance percentage and low-attendance flag, rank behavior, and all five subject grades. The Oracle worksheet returned 20 checked, 20 MATCH, and 0 MISMATCH. This is separate from the Python result.

## Oracle execution detail and source reproducibility

The FreeSQL session is an authenticated user schema. Existing project tables and data were confirmed by live row-count queries. CALCULATE_GRADES was VALID and completed successfully. The seven views returned the expected row counts and the analytics queries returned class pass rates, tied class toppers, the low-attendance list, subject aggregates, and absent records.

The current 02_load.sql source includes the CHR(38) fix for ampersands. It was not run again over the already populated schema to avoid duplicate primary-key rows. The checked-in 05_views.sql has been completed to include the absent-student and subject-performance view definitions; the corresponding live objects were already verified VALID and returning 12 and 5 rows. The edited source file has not been re-executed after those two definitions were added. The source scripts remain available for a clean Oracle schema. The DDL script drops existing project objects, so do not run it against a schema whose data must be preserved.

## Power BI audit

The PBIX is a real Power BI Desktop report, not the HTML preview. The artifact package contains a data model and three report pages. The report is backed by the project Power BI CSV exports; Oracle was tested separately. The screenshots under docs/img/page*.png are captures of the Power BI report. docs/img/preview_page*.png are different, static CSV preview assets.

## Remaining item

Only the final demo item remains for the owner to review. No full application walkthrough is claimed. The silent static preview remains preserved in demo/preview_walkthrough.mp4.

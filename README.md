# Student Performance and Attendance Dashboard

- **Author:** Uday Jain ([GitHub: udayjain06](https://github.com/udayjain06))
- **Domain:** HR & Education
- **Repository:** [udayjain06/HCL-Project](https://github.com/udayjain06/HCL-Project)

---

## Project Status

The Python pipeline, Oracle database work, and native Power BI report are implemented. The report and real Power BI Desktop page captures are included in this repository. The existing MP4 is a silent static preview reel; the final demo item is left for the owner to review.

| Requirement | Status | Evidence |
| --- | --- | --- |
| Problem statement, KPI definitions, grading rules, and star schema | Complete | docs/problem_statement.md, docs/kpi_definitions.md, docs/grading_rules.md, docs/schema.md, docs/schema.png |
| Python cleaning, merging, data quality, and insights | Complete | python/clean_merge.py, reports/data_quality_report.md, reports/dq_log.csv, reports/insights_summary.md |
| Hand-check and local grade validation | Complete | data/raw/handcheck_20.csv, docs/handcheck_working.md, python/validate_grades.py |
| Oracle tables, grade procedure, views, and validation | Verified in Oracle FreeSQL 26ai | sql/oracle_execution_log.md |
| Power BI report and page captures | Complete | powerbi/student_performance_dashboard.pbix and docs/img/page1_overview.png through page3_attendance.png |
| Demo | Preview retained; final demo left for owner review | demo/preview_walkthrough.mp4 is a silent, 12-second static preview, not an application recording |

---

## 1. Problem Statement

Student marks and attendance are often kept in separate spreadsheets. Manual merging and grading make it easy to treat absences as zero, overlook invalid marks, apply attendance thresholds inconsistently, or assign tied ranks incorrectly. This project combines student, marks, and attendance data into a repeatable Python pipeline, an Oracle star schema with PL/SQL grading, and a Power BI report for class and student performance.

See [docs/problem_statement.md](docs/problem_statement.md), [docs/kpi_definitions.md](docs/kpi_definitions.md), and [docs/grading_rules.md](docs/grading_rules.md) for the complete scope and rules.

## 2. Data and Grading Rules

The reproducible dataset contains 150 students across three classes and five subjects. The rules documented in the project are:

- Attendance strictly below 75% results in DETAINED status and grade F. Exactly 75% is eligible.
- An absent exam has a NULL mark and ABSENT status; the mark is never treated as a scored zero.
- Out-of-range marks remain NULL and are flagged INVALID_MARK.
- Class ranks use DENSE_RANK among eligible passing students; tied students share a rank and the next distinct score receives the next consecutive rank.
- The local data contains 12 absent exam records, 6 invalid marks, and 14 students below the attendance threshold.

## 3. Repository Contents

- data/raw — reproducible source CSVs and the curated 20-student hand-check.
- data/clean — cleaned student, subject, marks, attendance, and merged CSVs.
- python — data generation, cleaning and merge, grade validation, and insight scripts; clean_merge.ipynb is also included.
- sql — Oracle DDL, data load, PL/SQL procedure, analytical queries, seven reporting views, and hand-check validation.
- powerbi/data — CSV model exports used by the Power BI report.
- powerbi/student_performance_dashboard.pbix — the native Power BI report.
- docs/img/page1_overview.png, page2_performance.png, page3_attendance.png — genuine Power BI Desktop captures.
- docs/img/preview_page*.png — separate static CSV layout previews, labeled as previews.
- reports — data-quality report, audit log, insight summary, and project audit.
- demo — HTML browser preview, local preview server, narration/demo script, and the silent preview reel.

## 4. Verified Results

### Python

The cleaning and validation artifacts are in the repository. Running python/validate_grades.py produced **20/20 MATCH** against data/raw/handcheck_20.csv. The project test suite completed with **8 passed** and one non-blocking deprecation warning from the installed pytest plugin.

### Oracle SQL and PL/SQL

The authenticated Oracle FreeSQL 26ai schema was checked live. The CALCULATE_GRADES procedure is VALID and ran successfully, reporting 750 processed subject-mark rows. The loaded schema contains 150 students, 750 marks, 750 attendance rows, 20 hand-check reference rows, 750 GRADES rows, and 150 student result rows.

All seven reporting views are VALID and returned data:

| View | Rows |
| --- | ---: |
| VW_STUDENT_RESULT | 150 |
| VW_CLASS_SUMMARY | 3 |
| VW_LOW_ATTENDANCE | 14 |
| VW_TOPPERS | 19 |
| VW_SUBJECT_MARKS_DETAIL | 750 |
| VW_ABSENT_STUDENTS | 12 |
| VW_SUBJECT_PERFORMANCE | 5 |

The live class pass rates were CSE-S3-A 70%, CSE-S3-B 62%, and CSE-S3-C 58%. The topper output preserves the CSE-S3-A tie between STU001 and STU002. The low-attendance list contains 14 students; the absent list contains 12 records.

A full Oracle comparison against HANDCHECK_20_REF checked the overall grade and status, subject grades, attendance, valid mark counts, totals, averages, low-attendance flag, and rank rules. It returned **20 checked, 20 MATCH, 0 MISMATCH**. The Python validation is separate verification and also returned 20/20.

The current SQL loader source includes an ampersand-safe CHR(38) fix. It was not rerun over the already-populated FreeSQL schema because that would attempt duplicate inserts. The existing database rows were verified by counts and the live comparison. For a fresh schema, run the numbered scripts in order. See [sql/oracle_execution_log.md](sql/oracle_execution_log.md) for execution details and the distinction between live-object verification and source-script execution.

### Power BI

Open [powerbi/student_performance_dashboard.pbix](powerbi/student_performance_dashboard.pbix) in Power BI Desktop. The saved report contains three pages, uses the project CSV exports, and was reopened successfully in Power BI Desktop.

- **Class Overview:** student, pass, average-mark, attendance, and topper views.
- **Student Performance:** subject averages, grade distribution, rank list, and class/subject/grade filters.
- **Attendance Analysis:** attendance and absence details, low-attendance list, and attendance-versus-marks scatter plot.
- Student drill-through uses student_id so duplicate names remain distinct.

The report uses the supplied CSV model exports. Oracle is validated independently in FreeSQL; the PBIX is not a live Oracle-connected report. For model/export details, see [powerbi/connection_notes.md](powerbi/connection_notes.md), [powerbi/dax_measures.md](powerbi/dax_measures.md), and [powerbi/dashboard_build_guide.md](powerbi/dashboard_build_guide.md).

## 5. KPI Summary

| Metric | Verified value |
| --- | ---: |
| Students | 150 |
| Passed students / pass rate | 95 / 150 — 63.33% |
| Average valid marks | 60.20 across 732 scored records |
| Overall attendance | 86.08% |
| Students below 75% attendance | 14 (9.33%) |
| Absent exam records | 12 across 10 students |
| Weakest subject | CS304 — 58.25 average; 80.67% pass rate |

Toppers: CSE-S3-A has STU001 and STU002 tied at 465; CSE-S3-B has STU051 at 470; CSE-S3-C has STU101 at 468. Ties are preserved in the report and Oracle results.

## 6. Power BI Screenshots

These are captures of the native Power BI Desktop report, not the separate browser or CSV previews.

### Page 1 — Class Overview

![Power BI Class Overview](docs/img/page1_overview.png)

### Page 2 — Student Performance

![Power BI Student Performance](docs/img/page2_performance.png)

### Page 3 — Attendance Analysis

![Power BI Attendance Analysis](docs/img/page3_attendance.png)

The static preview images remain available as docs/img/preview_page1_overview.png, docs/img/preview_page2_performance.png, and docs/img/preview_page3_attendance.png.

## 7. Reproducing the Project

Install the dependencies with pip install -r requirements.txt. Then run:

1. python python/generate_data.py
2. python python/clean_merge.py
3. python python/validate_grades.py
4. python powerbi/export_for_powerbi.py
5. python python/insights.py
6. python -m pytest -q

For Oracle, run sql/01_ddl.sql through sql/06_validation.sql in order in an Oracle schema. The DDL script removes existing project objects before creating them, so use it only when setting up a fresh or intentionally reset project schema. Then open the saved PBIX in Power BI Desktop or follow the build guide to recreate its report.

## 8. Known Limits and Demo

The dataset is synthetic and reproducible (seed 42). Six out-of-range marks remain flagged as invalid until corrected source values are provided. The demo folder contains an HTML preview and a silent 12-second static reel; it does not show the live applications. The final demo item is intentionally left for the owner to review.
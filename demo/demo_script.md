# Narrated Project Walkthrough

**Video:** [`student_performance_dashboard_walkthrough.mp4`](student_performance_dashboard_walkthrough.mp4)
**Duration:** 3 minutes 51 seconds.
**Format:** spoken narration over title cards, report figures, and static CSV-based page previews. It is not a screen recording and does not show Power BI Desktop or a live Oracle worksheet.

The narration accurately distinguishes Python hand-check results from Oracle validation. It states that the native `.pbix`, Power BI screenshots, and full Oracle SQL validation are still pending.

## 1. Project introduction

**Visual:** `README.md and docs/problem_statement.md`

> “Hello, I am Uday Jain. This project combines exam marks, attendance, grading rules, and rankings for college teams. This narrated repository overview uses static visuals; it is not a screen recording. The native Power BI report and final Oracle validation are still pending.”

## 2. Synthetic cohort and edge cases

**Visual:** `python/generate_data.py and docs/edge_cases.md`

> “The reproducible synthetic cohort uses seed 42: 150 students, three sections, and five subjects. The raw files deliberately include duplicate rows, inconsistent absence markers, name formatting issues, invalid scores, and students at 74.90 and 75.00 attendance.”

## 3. Python ETL and data quality

**Visual:** `python/clean_merge.py and reports/dq_log.csv`

> “Python cleaning trims and normalizes text, removes duplicate records, joins marks to attendance, and logs data issues. Twelve absence entries become null rather than zero. Six invalid scores are flagged for review. The final extracts contain 750 mark records and 750 attendance records; 14 students are under 75 percent.”

## 4. Oracle model and grading procedure

**Visual:** `docs/schema.png and sql/03_grade_procedure.sql`

> “The Oracle star schema has student, class, subject, and date dimensions with marks and attendance facts. The grading procedure checks attendance eligibility first, then absence or invalid marks, and finally applies the grade scale. Dense rank preserves ties without gaps.”

## 5. Observed Oracle execution status

**Visual:** `sql/oracle_execution_log.md`

> “The FreeSQL 26ai worksheet showed the DDL reach its last index creation and an earlier loader reach Commit complete. The current ampersand-safe loader edit still needs rerunning. The procedure outcome is unconfirmed, and queries, views, and Oracle hand-check validation remain pending.”

## 6. Python hand-check validation

**Visual:** `python/validate_grades.py and data/raw/handcheck_20.csv`

> “Python validation matches all 20 hand-checked students, including tied toppers, an eligible student at exactly 75 percent attendance, and detention at 74.90 percent. This confirms the Python mirror only; no Oracle 20-match result was captured.”

## 7. Overview preview

**Visual:** `docs/img/preview_page1_overview.png`

> “The overview preview shows a 63.33 percent pass rate, or 95 of 150 students, and 86.08 percent overall attendance. These are static renders from exported CSV files, not Power BI Desktop captures.”

## 8. Performance preview

**Visual:** `docs/img/preview_page2_performance.png`

> “The performance preview compares subject averages to the 40 mark pass line and lists unique student IDs. STU001 and STU002 share the top score in section A. The F count includes absence grades with ABSENT status.”

## 9. Attendance preview

**Visual:** `docs/img/preview_page3_attendance.png`

> “The attendance preview lists 14 students below the 75 percent threshold and plots attendance against marks. Ten of those 14 passed academically, so attendance and exam performance are shown separately. Interactive filtering exists in the HTML preview only.”

## 10. Findings and remaining completion work

**Visual:** `reports/insights_summary.md`

> “CS304 Python Programming has the lowest subject average at 58.25. The repository contains the Python pipeline, reports, SQL sources, DAX, exports, and previews. Remaining work is the PBIX, real Power BI screenshots, full Oracle run and validation, and a final application recording.”

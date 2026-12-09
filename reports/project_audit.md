# Project Completion Audit

**Audit date:** 2026-12-09  
**Project:** Student Performance and Attendance Dashboard  
**Scope:** Repository files, repeatable Python processing, local grading tests, and the execution evidence recorded in this repository.

This audit distinguishes locally verified Python behavior from Oracle or Power BI work that has not been executed. It does not treat a CSV preview or a Python mirror as proof of Oracle or Power BI execution.

## Status by deliverable

| Deliverable | Status | Evidence / remaining work |
| --- | --- | --- |
| Problem statement, KPI definitions, grading rules, schema | Complete | `docs/problem_statement.md`, `docs/kpi_definitions.md`, `docs/grading_rules.md`, `docs/schema.md`, and `docs/schema.png` are present. |
| Source data, edge cases, and 20-student hand check | Complete | Reproducible source data and `data/raw/handcheck_20.csv`; calculations documented in `docs/handcheck_working.md` and edge cases in `docs/edge_cases.md`. |
| Python cleaning and merge | Executed locally | `python/python/clean_merge.py` completed: 150 students, 754 raw marks and 752 attendance rows were cleaned to 750 subject-mark rows and 750 attendance rows, then merged. It reported 12 absent marks, 6 invalid marks, 14 low-attendance students, and 9 DQ categories. |
| Python grade and hand-check validation | Executed locally | `python/python/validate_grades.py` reported **20/20 MATCH** against the curated hand check. This is Python verification, not Oracle verification. |
| Python tests | Executed locally | `python -m pytest -q`: **8 passed**. Coverage includes grade boundaries, absence and invalid marks, the attendance threshold, detention, dense ties, and duplicate display names. Pytest reported one non-blocking deprecation warning from the installed `anyio` plugin. |
| Power BI data exports and insight reports | Executed locally | `powerbi/export_for_powerbi.py` generated 9 CSV exports; `python/insights.py` generated cohort metrics and reports. |
| Oracle schema, load, procedure, queries, views, and validation | Partial; not fully verified | The prior FreeSQL session log records DDL reaching its final index statement and a prior loader reaching `COMMIT`. The current ampersand-safe loader was not rerun; procedure completion was not captured; scripts 04–06 were not run. There is no captured Oracle `20 MATCH, 0 MISMATCH` result. See `sql/oracle_execution_log.md`. |
| Native Power BI report and screenshots | Not complete | The repository has CSVs, DAX, setup notes, guides, and clearly labeled static/browser previews. There is no genuine `.pbix` and no Power BI Desktop screenshot. Power BI Desktop is installed, but desktop control was denied in this environment. |
| Demo preview | Present, limited scope | `demo/preview_walkthrough.mp4` is a silent, 12-second static reel of CSV-based page previews. It is not a narrated walkthrough, screen recording, PBIX demonstration, or Oracle execution proof. |
| README and repository audit | Updated | `README.md` links this audit and includes the local test command and current limitations. |
| GitHub synchronization | To be verified after commit | Configured remote: `https://github.com/udayjain06/HCL-Project.git`. The completion record should only claim synchronization after the pushed `main` ref is verified against the local commit. |

## Local checks run

The following commands completed successfully in the project environment:

```text
python python/clean_merge.py
python python/validate_grades.py       # Validation Score: 20/20 MATCH
python powerbi/export_for_powerbi.py
python python/insights.py
python -m pytest -q                    # 8 passed
```

The pipeline and test outputs are reproducible from the checked-in data and scripts. Generated Power BI CSVs are view-equivalent exports; their presence does not mean a Power BI report was authored.

## Remaining external execution requirements

1. Re-run the revised `sql/02_load.sql` in Oracle, compile and execute `sql/03_grade_procedure.sql`, then run scripts `04` through `06`; preserve actual Oracle output in `sql/oracle_execution_log.md`.
2. Create and reopen `powerbi/student_performance_dashboard.pbix` in Power BI Desktop, then save genuine page captures as `docs/img/page1_overview.png`, `page2_performance.png`, and `page3_attendance.png`.
3. If a live demo is required, record it from the working Oracle and Power BI applications. The current silent preview reel remains available as a preview deliverable.


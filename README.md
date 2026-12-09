# Student Performance and Attendance Dashboard

- **Author:** Uday Jain (GitHub: [`udayjain06`](https://github.com/udayjain06))
- **Domain:** HR & Education
- **Repository:** [`udayjain06/HCL-Project`](https://github.com/udayjain06/HCL-Project)

---

## 1. Problem Statement

Colleges often track student examination marks and classroom attendance in disconnected spreadsheets. This leads to:
- **Inconsistent Absenteeism Handling:** Missing exam entries (`""`, `"AB"`, `"Absent"`) are mistakenly treated as `0`, dragging down class and subject averages.
- **Dirty Master Data:** Duplicate rows, trailing spaces, mixed-case names, and impossible scores (negative or above maximum marks) distort results.
- **Manual Grading & Ranking Errors:** Enforcing minimum attendance eligibility (`< 75%` detention) and resolving score ties consistently (`DENSE_RANK`) across sections is slow and error-prone in manual spreadsheets.
- **Limited Actionable Visibility:** Teachers, Heads of Department (HODs), and Academic Admins lack a single analytical view combining grades, attendance compliance, and toppers.

Full details: [`docs/problem_statement.md`](docs/problem_statement.md), [`docs/kpi_definitions.md`](docs/kpi_definitions.md), and [`docs/grading_rules.md`](docs/grading_rules.md).

---

## 2. Tech Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Data Generation & ETL** | Python `3.13`, `pandas`, `numpy`, Jupyter (`clean_merge.ipynb`) | Reproducible synthetic data (`seed = 42`), standardization, deduplication, `NULL` absent handling, DQ audit logging, Power BI CSV export, and cohort insights |
| **Database & Business Logic** | Oracle SQL + PL/SQL | Star schema DDL (`DIM_*`, `FACT_*`), portable `INSERT` loader, `CALCULATE_GRADES` procedure, analytical queries, BI views, and SQL hand-check validation |
| **BI & Visualization** | Power BI Desktop + DAX | Planned 3-page dashboard (**Overview**, **Performance**, **Attendance**) with tie-aware `RANKX(..., DENSE)` and `CONCATENATEX`; `.pbix` build pending |

---

## 3. Repository Structure

```text
HCL-Project06/
├── data/
│   ├── clean/                              # Cleaned & merged CSVs (students, subjects, marks, attendance, merged)
│   └── raw/                                # Reproducible raw CSVs (seed=42) + 20-student handcheck_20.csv
├── demo/
│   ├── dashboard.html                      # Interactive local browser preview
│   ├── serve_dashboard.py                  # Serves the preview and Power BI CSV exports
│   ├── preview_walkthrough.mp4             # Silent 12-second CSV-based page preview reel
│   └── demo_script.md                       # Silent preview contents and status
├── docs/
│   ├── img/                                # Static page previews; Power BI captures pending
│   ├── edge_cases.md                       # Catalog of injected edge cases and student IDs
│   ├── grading_rules.md                    # Marks-to-grade scale, pass mark (40%), absent & detention rules
│   ├── handcheck_working.md                # Step-by-step manual calculations for 20 students
│   ├── kpi_definitions.md                  # KPI formulas, grains, source columns, tie & NULL rules
│   ├── problem_statement.md                # Problem, objectives, scope, user personas, assumptions
│   ├── schema.md                           # Star schema Mermaid ER diagram + Oracle datatypes
│   └── schema.png                          # Exported star schema diagram
├── powerbi/
│   ├── data/                               # View-equivalent CSVs ready for Power BI import
│   ├── connection_notes.md                 # CSV and Oracle (ODAC/ODBC) connection steps
│   ├── dashboard_build_guide.md            # ~45-minute click-by-click 3-page Power BI build guide
│   ├── dax_measures.md                     # DAX formulas (Pass Rate %, Avg Marks, Topper Name, Rank, etc.)
│   └── export_for_powerbi.py               # Exports /powerbi/data/*.csv from cleaned data
├── python/
│   ├── clean_merge.ipynb                   # Executed step-by-step cleaning & merging notebook
│   ├── clean_merge.py                      # Data cleaning, merging, and /reports/dq_log.csv generator
│   ├── generate_data.py                    # Reproducible raw data generator (RANDOM_SEED = 42)
│   ├── insights.py                         # Computes all DQ and academic insight metrics
│   └── validate_grades.py                  # Python mirror of CALCULATE_GRADES + 20/20 handcheck verifier
├── reports/
│   ├── data_quality_report.md              # DQ issues found, counts, treatments, residual risks
│   ├── dq_log.csv                          # Row-level audit log of 9 issue types (42 instances)
│   ├── insights_summary.md                 # 8 verified cohort insights with exact script commands
│   └── project_audit.md                     # Current deliverable status and verification evidence
├── sql/
│   ├── 01_ddl.sql                          # Executed in FreeSQL; final index creation observed
│   ├── 02_load.sql                         # Final COMMIT observed; current ampersand-safe edit needs rerun
│   ├── 03_grade_procedure.sql              # Run attempted; result not confirmed
│   ├── 04_queries.sql                      # Not yet run in the Oracle worksheet
│   ├── 05_views.sql                        # Not yet run in the Oracle worksheet
│   ├── 06_validation.sql                   # Oracle MATCH/MISMATCH result still pending
│   └── oracle_execution_log.md             # Observed FreeSQL output and validation limits
├── tests/
│   └── test_grading.py                      # Unit tests for thresholds, absence, detention, ties, duplicate names
├── .gitignore
├── README.md
└── requirements.txt
```

---

## 4. How to Run (Python -> Oracle -> Power BI)

### Step 1: Python Pipeline (Executed & Verified Locally)
```powershell
pip install -r requirements.txt

# 1. Generate reproducible raw data (seed=42) into /data/raw
python python/generate_data.py

# 2. Clean, merge, and generate /reports/dq_log.csv + /data/clean/*.csv
python python/clean_merge.py

# 3. Run Python grade/rank calculation and validate 20/20 against handcheck_20.csv
python python/validate_grades.py

# 4. Export Power BI view-equivalent CSVs into /powerbi/data
python powerbi/export_for_powerbi.py

# 5. Reproduce all numbers in /reports/data_quality_report.md and /reports/insights_summary.md
python python/insights.py

# 6. Run grading edge-case unit tests
python -m pytest -q
```

The unit tests cover every grade threshold, the exact `75%` attendance boundary, absence versus invalid marks, detention below the threshold, dense ties, and duplicate names with distinct student IDs. The current local run passed all 8 tests.

### Step 2: Oracle SQL + PL/SQL *(partially executed in Oracle FreeSQL)*
On 2026-12-08, `01_ddl.sql` reached its final index creation and `02_load.sql` reached its final `COMMIT` in Oracle FreeSQL 26ai. The loader was then revised to avoid FreeSQL ampersand-substitution prompts and needs a clean rerun. The procedure run was attempted but its result was not confirmed; `04_queries.sql` through `06_validation.sql` remain pending. See [`sql/oracle_execution_log.md`](sql/oracle_execution_log.md) for the observed output. Run the numbered scripts in order using the Oracle worksheet, SQL*Plus, SQLcl, or Oracle SQL Developer:
1. `@sql/01_ddl.sql` — Creates dimension, fact, `GRADES`, `STUDENT_RESULTS`, and `HANDCHECK_20_REF` tables.
2. `@sql/02_load.sql` — Loads cleaned datasets and handcheck reference rows (`SET DEFINE OFF;` enabled).
3. `@sql/03_grade_procedure.sql` — Compiles `CALCULATE_GRADES`, then run:
   ```sql
   SET SERVEROUTPUT ON;
   EXEC CALCULATE_GRADES(p_min_attendance_pct => 75.0, p_pass_marks => 40.0, p_batch_commit_size => 100);
   ```
4. `@sql/04_queries.sql` — Runs class pass rate, `DENSE_RANK` toppers, low-attendance, subject averages, and absent list.
5. `@sql/05_views.sql` — Creates `VW_STUDENT_RESULT`, `VW_CLASS_SUMMARY`, `VW_LOW_ATTENDANCE`, `VW_TOPPERS`, and `VW_SUBJECT_MARKS_DETAIL`.
6. `@sql/06_validation.sql` — Compares `CALCULATE_GRADES` output against `HANDCHECK_20_REF` (`MATCH` / `MISMATCH`); the Oracle `20 MATCH, 0 MISMATCH` result has not yet been captured.

### Step 3: Power BI Dashboard *(`.pbix` build pending)*
1. Follow [`powerbi/connection_notes.md`](powerbi/connection_notes.md) to connect Power BI Desktop to `/powerbi/data/*.csv` (or the Oracle views).
2. Add DAX measures from [`powerbi/dax_measures.md`](powerbi/dax_measures.md).
3. Build the 3 dashboard pages using [`powerbi/dashboard_build_guide.md`](powerbi/dashboard_build_guide.md), save `powerbi/student_performance_dashboard.pbix`, then capture Power BI Desktop screenshots into [`docs/img/`](docs/img/).
4. Until that build is complete, [`demo/dashboard.html`](demo/dashboard.html) is an interactive browser preview. The `preview_*.png` images and video are static CSV-based renderings, not Power BI Desktop captures.

---

## 5. KPI Summary (Observed Cohort Figures)

Computed directly via `python python/insights.py`:

| Metric | Observed Value | Rule / Notes |
| :--- | :--- | :--- |
| **Overall Pass Rate (%)** | **`63.33%`** (`95 / 150`) | `students with overall_grade != 'F' / total students`; `CSE-S3-A` `70.00%`, `CSE-S3-B` `62.00%`, `CSE-S3-C` `58.00%` |
| **Cohort Avg Marks** | **`60.20`** (`n = 732` valid scores) | Absent (`12`) and invalid out-of-range (`6`) kept as `NULL` and excluded (never `0`) |
| **Weakest Subject** | **`CS304` (Python Programming)** | Lowest avg (`58.25`) and lowest pass rate (`80.67%`) |
| **Overall Attendance %** | **`86.08%`** (`33,568 / 38,998`) | `SUM(classes_attended) / SUM(classes_held)` |
| **Low-Attendance Flag (`< 75%`)** | **`14 / 150` (`9.33%`)** | Includes borderline `74.90%` (`STU012`, `STU062` detained) vs `75.00%` (`STU011`, `STU061` eligible); `10/14` (`71.43%`) passed academically |
| **Class Toppers (`DENSE_RANK = 1`)** | `CSE-S3-A`: `STU001` & `STU002` (`465`, tie)<br>`CSE-S3-B`: `STU051` (`470`)<br>`CSE-S3-C`: `STU101` (`468`) | Tied toppers share Rank `1`; next distinct score receives Rank `2` with no gap |
| **Absent Count** | **`12`** records (`10` students, `1.60%`) | Blank `""`, `"AB"`, `"ab"`, `"Absent"`, `" absent "` unified to `NULL` |

---

## 6. Architecture & Screenshot Placeholders (`/docs/img`)

### Star Schema Diagram
![Star Schema ER Diagram](docs/schema.png)

### Dashboard Screenshots
Power BI Desktop captures belong at these exact paths inside [`docs/img/`](docs/img/) after the `.pbix` build:

| Page | Placeholder Path | Planned Visuals |
| :--- | :--- | :--- |
| **Page 1: Overview** | `docs/img/page1_overview.png` | 6 KPI cards, Pass Rate gauge (`80%` target), Class comparison column chart, Class summary table |
| **Page 2: Performance** | `docs/img/page2_performance.png` | Subject averages bar (`40` pass line), Grade distribution (`O–F`), Toppers table, `Class > Section > Student` drill-down |
| **Page 3: Attendance** | `docs/img/page3_attendance.png` | Low-attendance list (`< 75%`), Attendance vs Marks scatter plot (`75%` & `40` quadrant lines) |

The browser preview is explicitly labeled as such; it does not satisfy the Power BI screenshot deliverable. See [`docs/img/README.md`](docs/img/README.md) for capture status.

### CSV-Based Preview Images and Video

These preview renderings show the planned three-page layout and are labeled “Not Power BI.” The silent reel holds each page for four seconds. It is a static preview, not a screen recording, and does not show a native `.pbix` or live Oracle validation.

| Page | Preview image |
| :--- | :--- |
| Overview | ![Overview page preview](docs/img/preview_page1_overview.png) |
| Performance | ![Performance page preview](docs/img/preview_page2_performance.png) |
| Attendance | ![Attendance page preview](docs/img/preview_page3_attendance.png) |

[Open the silent preview reel](demo/preview_walkthrough.mp4). It is a static preview, not a full application demo.

---

## 7. Validation Results (`20/20` Hand-Check)

Running `python python/validate_grades.py` against [`data/raw/handcheck_20.csv`](data/raw/handcheck_20.csv) produced **`20/20 MATCH`**:
- Matched across `overall_grade`, `overall_pass_status`, `valid_subjects_count`, `total_valid_marks`, `avg_valid_marks`, `attendance_pct`, `low_attendance_flag`, all 5 subject grades (`CS301`–`CS305`), and `class_rank` (`1, 1, 2, 3, 4` in `CSE-S3-A`; `1, 2, 2, 3` in `CSE-S3-B`; `NULL` for all 8 non-`PASS` students; positive cohort ranks `10, 22, 29` for `STU005`, `STU006`, `STU007` whose ranks were left blank in Phase 2 `handcheck_20.csv`).

---

## 8. Limitations

- **Synthetic Data (`seed = 42`):** Marks and attendance for non-curated students were generated independently (`r = 0.0433` Pearson correlation), unlike real cohorts where attendance often correlates more strongly with marks.
- **Oracle SQL Scripts (partially executed remotely):** `01_ddl.sql` and `02_load.sql` reached their final statements in Oracle FreeSQL 26ai. The current ampersand-safe loader source still needs a rerun; the procedure outcome is unconfirmed; queries, views, and Oracle handcheck validation remain pending. No local Oracle client/server is installed. See [`sql/oracle_execution_log.md`](sql/oracle_execution_log.md).
- **Power BI `.pbix` Pending:** The exported CSVs, DAX measures, connection notes, build guide, HTML browser preview, and static preview assets are present. Power BI Desktop was installed during this session, but desktop control was denied, so no `.pbix` or Power BI Desktop captures were produced.
- **Unresolved Out-of-Range Marks:** `6` invalid entries (`3` negative, `3` above max) remain `NULL` (`INVALID_MARK`) until corrected raw values are provided and the pipeline is re-run.

For the latest deliverable-by-deliverable status and verification evidence, see [`reports/project_audit.md`](reports/project_audit.md).

# Demo Narration Script (3–4 Minutes)

**Presenter:** Uday Jain (`udayjain06`)  
**Project:** Student Performance and Attendance Dashboard (HR & Education)  
**Target Duration:** ~3 minutes 45 seconds  

**Current preview assets:** [`preview_walkthrough.mp4`](preview_walkthrough.mp4) is a silent 12-second reel of static page renderings from the Power BI CSV exports. It is not a screen recording and does not show a `.pbix` or an Oracle session. The narration below describes the project state accurately; record a spoken walkthrough after the Power BI and Oracle steps are complete.

---

### `[0:00 – 0:30]` 1. Problem & Stakeholders *(Show `README.md` / `docs/problem_statement.md`)*
> "Hi, I'm Uday Jain, and this is my Student Performance and Attendance Dashboard project. In many colleges, exam marks and attendance live in separate spreadsheets with messy text, duplicate entries, and inconsistent absent markers like `'AB'`, `'Absent'`, or blanks that accidentally get averaged as zero. Teachers, HODs, and Exam Admins need one reliable pipeline that enforces grading and attendance rules consistently—tracking pass rates, low-attendance detention below 75%, and fair class rankings."

---

### `[0:30 – 1:00]` 2. Synthetic Data & Deliberate Edge Cases *(Show `python/generate_data.py` & `docs/edge_cases.md`)*
> "I started by building `generate_data.py` with a fixed random seed of `42` so every dataset is 100% reproducible. It generates `150` students across 3 sections (`CSE-S3-A`, `B`, `C`) and `5` subjects, along with `754` raw mark rows and `752` attendance rows. I deliberately injected real-world edge cases: `12` absent records across inconsistent formats, `14` students under `75%` attendance—including exact `75.00%` and `74.90%` borderline cases—tied total scores including a Rank 1 class topper tie in `CSE-S3-A`, duplicate rows, trailing spaces, mixed-case names, negative marks, and marks above maximum."

---

### `[1:00 – 1:40]` 3. Python Cleaning, Merging & DQ Audit *(Show `python/clean_merge.py` & `reports/dq_log.csv`)*
> "Next, `clean_merge.py`—and its matching executed Jupyter notebook—cleans and merges everything using `pandas`. First, it trims whitespace and normalizes names to Title Case before deduplicating, catching hidden duplicates with trailing spaces and reducing marks and attendance from `754` and `752` down to `750` clean rows each. Absent markers become `NULL`—never zero—so they stay excluded from averages. Out-of-range marks like `-4` or `78` out of `70` are retained, nullified, flagged for admin review, and logged alongside all `9` issue categories (`42` total instances) in `reports/dq_log.csv`."

---

### `[1:40 – 2:20]` 4. Oracle Star Schema & PL/SQL Grading Procedure *(Show `docs/schema.png` & `sql/03_grade_procedure.sql`)*
> "On the database layer, I designed a star schema with four dimensions—`DIM_STUDENT`, `DIM_SUBJECT`, `DIM_CLASS`, `DIM_DATE`—and two fact tables, `FACT_MARKS` and `FACT_ATTENDANCE`, enforced with primary keys, foreign keys, `0–100` check constraints, and indexes. In `03_grade_procedure.sql`, the `CALCULATE_GRADES` PL/SQL procedure applies our policy in priority order: first checking the configurable `75%` attendance rule for detention, then `NULL` absent or invalid marks, and finally the `O` through `F` scale with `DENSE_RANK` so tied toppers share Rank 1 without gaps. Because Oracle isn't installed on this machine, the SQL scripts are documented and clearly marked `NOT EXECUTED` locally."

---

### `[2:20 – 2:45]` 5. 20-Student Hand-Check Validation *(Show `data/raw/handcheck_20.csv` & run `python python/validate_grades.py`)*
> "To verify our grading logic rigorously without a local Oracle instance, I manually calculated expected grades for `20` edge-case students in `handcheck_20.csv` and wrote `validate_grades.py` to mirror `CALCULATE_GRADES` in Python. Running it confirms a `20/20 MATCH`—from `STU001` and `STU002` tying at Rank 1 with `465`, to `STU011` passing at exact `75.00%` attendance, while `STU012` is detained at `74.90%` despite an `85.00` mark average."

---

### `[2:45 – 3:20]` 6. Dashboard Preview *(Show `demo/dashboard.html`, the `preview_*.png` images, and `powerbi/dashboard_build_guide.md`)*
> "For reporting, `export_for_powerbi.py` exports view-equivalent CSVs into `/powerbi/data/`, paired with DAX measures and a build guide. The repository also contains a browser preview and static page renderings to make the design reviewable. The planned Power BI pages cover KPI cards and class comparisons, subject averages and unique-ID topper tables, and an attendance risk list with an Attendance-vs-Marks scatter plot. These previews are not a `.pbix` file or Power BI Desktop captures; the native dashboard remains to be built."

---

### `[3:20 – 3:45]` 7. Key Insights & Conclusion *(Show `reports/insights_summary.md` & `python python/insights.py`)*
> "Finally, `insights.py` computes our cohort findings directly from the cleaned data: overall pass rate is `63.33%` (`95/150`), `CS304` Python Programming is our weakest subject at `58.25` average, `10` of the `14` low-attendance students passed all `5` exams academically, and treating `12` absent marks as `NULL` prevents a `0.97`-mark cohort distortion. The Python mirror matches all `20` manual hand-check records. Oracle execution and the native Power BI build are still pending. Thank you!"

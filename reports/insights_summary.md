# Insights Summary Report

**Data Source:** Real cleaned cohort datasets ([`/data/clean/`](../data/clean)) evaluated under [`/docs/grading_rules.md`](../docs/grading_rules.md) and [`/docs/kpi_definitions.md`](../docs/kpi_definitions.md)  
**Primary Script Executed:**
```powershell
python python/insights.py
```
*(All figures below come directly from running `python python/insights.py` on the cleaned data; no numbers are estimated or invented.)*

---

## Insight 1: Overall Pass Rate Is `63.33%` (`95/150`), With `CSE-S3-A` Leading by 12 Percentage Points Over `CSE-S3-C`

- **Command Used:** `python python/insights.py` *(Section 2: `OVERALL & CLASS-WISE PASS RATE`)*
- **Observed Numbers:**
  - **Cohort Overall Pass Rate:** **`63.33%`** (`95` passing students out of `150` total).
  - **Non-Passing Breakdown (`55` students = `36.67%`):** `25` scored academic failures (`FAIL`), `14` detained due to low attendance (`DETAINED`), `10` with exam absences (`ABSENT`), and `6` blocked by invalid raw mark entries (`INVALID_MARK`).
  - **Class Comparison:**

| Class | Total Students | Passed (`grade != F`) | Pass Rate (%) | Scored Fail | Detained | Absent | Invalid Mark | Avg Valid Marks | Avg Attendance (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `CSE-S3-A` | `50` | `35` | **`70.00%`** | `5` | `5` | `3` | `2` | `60.97` | `85.81%` |
| `CSE-S3-B` | `50` | `31` | **`62.00%`** | `9` | `5` | `3` | `2` | `60.02` | `86.28%` |
| `CSE-S3-C` | `50` | `29` | **`58.00%`** | `11` | `4` | `4` | `2` | `59.80` | `86.14%` |

- **Takeaway:** `CSE-S3-C` has more than double the scored academic failures of `CSE-S3-A` (`11` vs `5`), pulling its overall pass rate down to `58.00%` despite nearly identical attendance (`86.14%` vs `85.81%`).

---

## Insight 2: `CS304` (Python Programming) Is the Weakest Subject on Both Average Marks (`58.25`) and Pass Rate (`80.67%`)

- **Command Used:** `python python/insights.py` *(Section 3: `SUBJECT-WISE PERFORMANCE & WEAKEST SUBJECT`)*
- **Observed Numbers:**

| Subject Code | Subject Name | Valid Scored | Absent | Invalid | Passed (`!= F`) | Pass Rate (%) | Avg Marks | Median | Std Dev |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `CS304` | **Python Programming** | `146` | `3` | `1` | `121` | **`80.67%`** | **`58.25`** | `56.0` | `14.13` |
| `CS303` | Operating Systems | `147` | `2` | `1` | `129` | `86.00%` | `59.83` | `58.0` | `13.44` |
| `CS302` | Data Structures & Algorithms | `147` | `2` | `1` | `126` | `84.00%` | `60.82` | `61.0` | `13.96` |
| `CS301` | Database Management Systems | `145` | `3` | `2` | `126` | `84.00%` | `60.91` | `60.0` | `14.34` |
| `CS305` | **Discrete Mathematics** | `147` | `2` | `1` | `128` | `85.33%` | **`61.20`** | `62.0` | `13.40` |

- **Takeaway:** `CS304` trails `CS305` by `2.95` marks on average (`58.25` vs `61.20`) and trails `CS303` by `5.33` percentage points in pass rate (`80.67%` vs `86.00%`), making `CS304` the top candidate for targeted remedial labs.

---

## Insight 3: `CSE-S3-A` Has a Two-Way Tie for Class Topper (`465/500`), Properly Handled via `DENSE_RANK`

- **Command Used:** `python python/insights.py` *(Section 4: `CLASS TOPPERS & RANK TIES (DENSE_RANK)`)*
- **Observed Numbers:**
  - **`CSE-S3-A` Topper Tie (Rank 1):** **`STU001` (Aarav Sharma)** (`88.85%` att) and **`STU002` (Diya Patel)** (`90.00%` att) tied at **`465.0 / 500`** (`93.00%`, Grade `O`). Under `DENSE_RANK`, the next student **`STU003` (Vivaan Iyer)** (`452.0`, `90.40%`, Grade `O`) receives **Rank 2** with no gap.
  - **`CSE-S3-B` Solo Topper (Rank 1):** **`STU051` (Aditya Rao)** leads the entire 150-student cohort with **`470.0 / 500`** (`94.00%`, Grade `O`), followed by a **Rank 2 tie** between `STU052` (Sneha Kapoor) and `STU053` (Siddharth Bhat) at `430.0` (`86.00%`, `A+`), and `STU054` at Rank 3 (`420.0`).
  - **`CSE-S3-C` Solo Topper (Rank 1):** **`STU101` (Gaurav Sharma)** leads at **`468.0 / 500`** (`93.60%`, Grade `O`), followed by a **Rank 2 tie** between `STU102` (Riya Mehta) and `STU103` (Karan Reddy) at `440.0` (`88.00%`, `A+`), and `STU104` at Rank 3 (`415.0`).

---

## Insight 4: `9.33%` (`14/150`) of Students Fall Below `75%` Attendance — Blocking `10` Otherwise-Passing Students

- **Command Used:** `python python/insights.py` *(Section 5: `LOW ATTENDANCE (< 75.0%) & DETENTION IMPACT`)*
- **Observed Numbers:**
  - **Overall Cohort Attendance:** **`86.08%`** (`33,568 / 38,998` total student-subject class sessions).
  - **Students Below `75.0%`:** **`14 / 150` (`9.33%`)** (`5` in `CSE-S3-A`, `5` in `CSE-S3-B`, `4` in `CSE-S3-C`).
  - **Academic Qualification vs Detention:** **`10 / 14` (`71.43%`)** of detained students actually scored `>= 40` in all 5 subjects—meaning attendance shortage alone prevented them from passing.
  - **Borderline Impact:** `STU011` and `STU061` met the exact **`75.00%`** (`195/260`) threshold and stayed eligible (`STU011` passed with `72.00%`, Grade `A`, Rank `4`), while `STU012` and `STU062` fell short by a single class (`194/259 = 74.90%`) and were `DETAINED` (including `STU012` despite an `85.00` valid mark average!).

---

## Insight 5: Near-Zero Linear Correlation Between Attendance % and Valid Marks (`r = 0.0433`) Shows Marks Alone Cannot Predict Detention Risk

- **Command Used:** `python python/insights.py` *(Section 6: `ATTENDANCE VS MARKS CORRELATION`)*
- **Observed Numbers:**
  - **Pearson correlation `r` (all 150 students):** **`0.0433`**
  - **Spearman rank correlation `rho` (all 150 students):** **`0.1259`**
  - **Pearson `r` among `>= 75%` eligible students (`n = 136`):** **`0.0617`**
  - **Group Means:** Mean `avg_valid_marks` for `>= 75%` attendance students (`n = 136`) is **`60.27`**, nearly identical to `< 75%` students (`n = 14`) at **`60.20`**.
- **Takeaway:** In this synthetic cohort, attendance and exam performance vary independently—several low-attendance students (such as `STU012` at `85.00` avg / `74.90%` att) perform strongly in exams. Attendance monitoring must therefore run proactively alongside marks tracking rather than assuming high scorers attend regularly.

---

## Insight 6: Treating Absent Marks (`1.60%` of Attempts) as `NULL` Prevents a `-0.97` Cohort Average Distortion

- **Command Used:** `python python/insights.py` *(Section 7: `ABSENTEEISM & NULL VS ZERO-IMPUTATION IMPACT`)*
- **Observed Numbers:**
  - **Absent Records:** **`12 / 750` (`1.60%`)** across **`10` distinct students**.
  - **Cohort Average (NULL excluded, correct):** **`60.20`** (`n = 732` valid scores).
  - **Hypothetical Average if Absent = `0` (incorrect):** **`59.23`** (artificially depressed by **`0.97` marks** across the cohort).
  - **Individual Distortion Example (`STU014`):** `STU014` averaged **`77.00`** across `4` attempted subjects (`308 / 4`); treating `CS303` (`"AB"`) as `0` would falsely report **`61.60`** (`308 / 5`), misrepresenting subject mastery by `15.40` marks.

---

## Insight 7: Only `26.67%` (`32/120`) of Subject `F` Grades Are Scored Academic Failures

- **Command Used:** `python python/insights.py` *(Section 8: `GRADE DISTRIBUTION (750 SUBJECT RECORDS & 150 STUDENTS)`)*
- **Observed Numbers:**

| Grade | Subject Records (`n=750`) | Subject Share (%) | Student Overall (`n=150`) | Student Share (%) |
| :---: | :---: | :---: | :---: | :---: |
| `O` | `25` | `3.33%` | `5` | `3.33%` |
| `A+` | `36` | `4.80%` | `6` | `4.00%` |
| `A` | `100` | `13.33%` | `2` | `1.33%` |
| `B` | `167` | `22.27%` | `29` | `19.33%` |
| `C` | `157` | `20.93%` | `50` | `33.33%` |
| `D` | `145` | `19.33%` | `3` | `2.00%` |
| `F` | `120` | `16.00%` | `55` | `36.67%` |

- **Root-Cause Split of the `120` Subject `F` Grades:** `32` (`26.67%`) scored `< 40` (`FAIL`), `70` (`58.33%`) were `DETAINED` (`14` students × `5` subjects), `12` (`10.00%`) were `ABSENT`, and `6` (`5.00%`) were `INVALID_MARK`.
- **Takeaway:** Most subject `F` grades stem from attendance policy enforcement and missing/invalid entries rather than exam scores below `40`.

---

## Insight 8: `6` Students (`4.00%`) Are Held Back From Passing Solely by Uncorrected Out-of-Range Raw Marks

- **Command Used:** `python python/insights.py` *(Section 1 & Section 2)* and `python python/clean_merge.py`
- **Observed Numbers:**
  - `6` distinct students (`STU031`, `STU032`, `STU070`, `STU071`, `STU106`, `STU107`) each have `1` out-of-range mark (`3` negative, `3` above max) retained as `NULL` (`INVALID_MARK`).
  - As seen in `handcheck_20.csv`, students like `STU106` (`75.00` avg over 4 valid subjects) and `STU107` (`67.00` avg over 4 valid subjects) are passing their other 4 subjects and hold `>= 90%` attendance, yet remain at `overall_grade = 'F'` (`INVALID_MARK`) pending admin verification of the `6` corrupted entries.

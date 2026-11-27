# Injected Edge Cases & Data Quality Issues

This document catalogs every deliberate edge case and messy data quality issue injected into `/data/raw` by [`/python/generate_data.py`](../python/generate_data.py) (fixed seed `42`).

---

## 1. Summary Overview

| Category | Requirement | Injected Count | Primary Files |
| :--- | :--- | :---: | :--- |
| Absent Marks (`""`, `"AB"`, `"Absent"`) | At least 8 records | **12 records** (10 students) | `marks_raw.csv` |
| Low Attendance (`< 75.0%`) | At least 10 students (incl. `75.0%` & `74.9%`) | **14 students < 75.0%** + **2 at 75.00%** | `attendance_raw.csv` |
| Tied Total Marks Affecting Rank | At least 2 tie groups (incl. class topper tie) | **3 curated groups** (plus 1 random mid-rank tie) | `marks_raw.csv` |
| Duplicate Rows | Messy duplicates | **4 in `marks_raw.csv`**, **2 in `attendance_raw.csv`** | `marks_raw.csv`, `attendance_raw.csv` |
| Trailing / Leading Spaces | Messy string spacing | **6 in `students.csv`**, **4 in `marks_raw.csv`**, **1 in `attendance_raw.csv`** | `students.csv`, `marks_raw.csv`, `attendance_raw.csv` |
| Mixed-Case Names & Tokens | Inconsistent capitalization | **6 student names**, **3 absent tokens** | `students.csv`, `marks_raw.csv` |
| Marks Above Max (`> 30` internal or `> 70` external) | Out-of-range high values | **3 records** | `marks_raw.csv` |
| Negative Marks (`< 0`) | Out-of-range low values | **3 records** | `marks_raw.csv` |

---

## 2. Absent Marks (`12` Records Across `10` Students)

Per `/docs/kpi_definitions.md` and `/docs/grading_rules.md`:
- Blank (`""`), `"AB"`, `"ab"`, `"Absent"`, and `" absent "` represent absent exam attempts.
- If **either** `internal_marks` or `external_marks` is absent, the subject mark is **`NULL`** (never `0`), excluded from averages, flagged `is_absent = 'Y'`, and assigned `grade = 'F'` (`pass_status = 'ABSENT'`).

| Student ID | Subject Code | Raw `internal_marks` | Raw `external_marks` | Format Tested | Expected Cleaned Mark |
| :--- | :---: | :---: | :---: | :--- | :---: |
| `STU014` | `CS303` | `22` | `AB` | Uppercase `"AB"` in external only | `NULL` (`ABSENT`) |
| `STU028` | `CS301` | `18` | `AB` | Uppercase `"AB"` in external only | `NULL` (`ABSENT`) |
| `STU029` | `CS305` | `""` | `""` | Blank string in both | `NULL` (`ABSENT`) |
| `STU065` | `CS302` | `Absent` | `Absent` | Title-case `"Absent"` in both | `NULL` (`ABSENT`) |
| `STU066` | `CS304` | `21` | `ab` | Lowercase `"ab"` in external | `NULL` (`ABSENT`) |
| `STU066` | `CS305` | `19` | `Absent` | Title-case `"Absent"` in external | `NULL` (`ABSENT`) |
| `STU067` | `CS301` | `AB` | `AB` | Uppercase `"AB"` in both | `NULL` (`ABSENT`) |
| `STU105` | `CS304` | `""` | `""` | Blank string in both | `NULL` (`ABSENT`) |
| `STU112` | `CS302` | `20` | `""` | Blank string in external only | `NULL` (`ABSENT`) |
| `STU113` | `CS303` | `" absent "` | `" absent "` | Lowercase + spaces in both | `NULL` (`ABSENT`) |
| `STU114` | `CS301` | `22` | `AB` | Uppercase `"AB"` in external | `NULL` (`ABSENT`) |
| `STU114` | `CS304` | `""` | `""` | Blank string in both | `NULL` (`ABSENT`) |

---

## 3. Attendance Threshold & Borderline Cases (`14` Below `75%`, `2` At `75.00%`)

Minimum attendance threshold is configurable (default **`75.0%`**).  
- `attendance_pct < 75.0` -> `low_attendance_flag = 'Y'` (**`DETAINED`**, `grade = 'F'`).
- `attendance_pct >= 75.0` -> `low_attendance_flag = 'N'` (**ELIGIBLE**).

| Student ID | Class | Classes Attended / Held | Overall Attendance % | `low_attendance_flag` | Case Type |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `STU011` | `CSE-S3-A` | `195 / 260` | **`75.00%`** | `'N'` | **Exact `75.0%` borderline (Eligible)** |
| `STU061` | `CSE-S3-B` | `195 / 260` | **`75.00%`** | `'N'` | **Exact `75.0%` borderline (Eligible)** |
| `STU012` | `CSE-S3-A` | `194 / 259` | **`74.90%`** | `'Y'` | **Borderline `74.9%` (`39/52` × 4 + `38/51` × 1) — Detained** |
| `STU062` | `CSE-S3-B` | `194 / 259` | **`74.90%`** | `'Y'` | **Borderline `74.9%` (`39/52` × 4 + `38/51` × 1) — Detained** |
| `STU013` | `CSE-S3-A` | `160 / 260` | `61.54%` | `'Y'` | Low attendance (Handcheck sample) |
| `STU025` | `CSE-S3-A` | `175 / 260` | `67.31%` | `'Y'` | Low attendance |
| `STU026` | `CSE-S3-A` | `150 / 260` | `57.69%` | `'Y'` | Low attendance |
| `STU027` | `CSE-S3-A` | `185 / 260` | `71.15%` | `'Y'` | Low attendance |
| `STU063` | `CSE-S3-B` | `140 / 260` | `53.85%` | `'Y'` | Low attendance |
| `STU064` | `CSE-S3-B` | `180 / 260` | `69.23%` | `'Y'` | Low attendance |
| `STU075` | `CSE-S3-B` | `165 / 260` | `63.46%` | `'Y'` | Low attendance |
| `STU076` | `CSE-S3-B` | `190 / 260` | `73.08%` | `'Y'` | Low attendance |
| `STU110` | `CSE-S3-C` | `145 / 260` | `55.77%` | `'Y'` | Low attendance |
| `STU111` | `CSE-S3-C` | `170 / 260` | `65.38%` | `'Y'` | Low attendance |
| `STU125` | `CSE-S3-C` | `155 / 260` | `59.62%` | `'Y'` | Low attendance |
| `STU126` | `CSE-S3-C` | `185 / 260` | `71.15%` | `'Y'` | Low attendance |

---

## 4. Tied Total Marks Affecting Rank (`DENSE_RANK`)

Per `/docs/kpi_definitions.md`, ties are resolved via **`DENSE_RANK`** (tied students share a rank and the next rank has no gap).

| Tie Group | Class | Student IDs | Total Marks (out of 500) | Avg % | `DENSE_RANK` Sequence | Notes |
| :--- | :---: | :--- | :---: | :---: | :---: | :--- |
| **Tie Group 1 (Class Topper Tie)** | `CSE-S3-A` | `STU001`, `STU002` (followed by `STU003`) | `465`, `465` (next: `452`) | `93.00%` (next: `90.40%`) | **`1, 1, 2`** | Both `STU001` and `STU002` are Class Toppers for `CSE-S3-A`. |
| **Tie Group 2 (Mid-Rank Tie)** | `CSE-S3-B` | `STU052`, `STU053` (after `STU051`, followed by `STU054`) | `430`, `430` (topper `470`, next `420`) | `86.00%` | **`1, 2, 2, 3`** | Both `STU052` and `STU053` share Rank 2. |
| **Tie Group 3 (Mid-Rank Tie)** | `CSE-S3-C` | `STU102`, `STU103` (after `STU101`, followed by `STU104`) | `440`, `440` (topper `468`, next `415`) | `88.00%` | **`1, 2, 2, 3`** | Both `STU102` and `STU103` share Rank 2. |
| *Random Bonus Tie* | `CSE-S3-B` | `STU094`, `STU099` | `324`, `324` | `64.80%` | `5, 5` (next `6`) | Natural tie generated under seed `42`. |

---

## 5. Messy Data Quality Issues

### 5.1 Duplicate Rows
| File | Student ID | Subject Code | Duplicate Variant | Expected Cleaning Action |
| :--- | :---: | :---: | :--- | :--- |
| `marks_raw.csv` | `STU106` | `CS302` | Exact duplicate row (`22`, `52`) | Trim first, then drop duplicates on `(student_id, subject_code)` |
| `marks_raw.csv` | `STU033` | `CS301` | Exact duplicate row (`22`, `39`) | Drop duplicate after trimming |
| `marks_raw.csv` | `STU072` | `CS304` | Trailing space `"STU072 "` (`15`, `42`) | Trim `student_id` before deduplication so duplicate is caught |
| `marks_raw.csv` | `STU117` | `CS305` | Trailing space `"CS305 "` (`17`, `54`) | Trim `subject_code` before deduplication so duplicate is caught |
| `attendance_raw.csv` | `STU033` | `CS301` | Exact duplicate row (`50 / 52`) | Drop duplicate after trimming |
| `attendance_raw.csv` | `STU106` | `CS302` | Trailing space `"STU106 "` (`44 / 52`) | Trim `student_id`, then drop duplicate |

### 5.2 Trailing / Leading Spaces & Mixed-Case Names (`students.csv` & `marks_raw.csv`)
| Student ID | File | Column(s) Affected | Raw Value | Expected Cleaned Value |
| :--- | :--- | :--- | :--- | :--- |
| `STU105` | `students.csv` | `full_name` | `"rOHan shARMA  "` | `"Rohan Sharma"` |
| `STU030` | `students.csv` | `full_name`, `class_code` | `"  aNANYA  gUPta "`, `"CSE-S3-A "` | `"Ananya Gupta"`, `"CSE-S3-A"` |
| `STU068` | `students.csv` | `full_name` | `"kabir verma   "` | `"Kabir Verma"` |
| `STU069` | `students.csv` | `full_name` | `"PRIYA NAIR  "` | `"Priya Nair"` |
| `STU115` | `students.csv` | `full_name`, `class_code` | `"  aarav mehta"`, `"CSE-S3-C "` | `"Aarav Mehta"`, `"CSE-S3-C"` |
| `STU116` | `students.csv` | `full_name` | `"meera KRISHNAN   "` | `"Meera Krishnan"` |
| `STU033` | `marks_raw.csv` | `student_id` (`CS302` row) | `"STU033 "` | `"STU033"` |
| `STU107` | `marks_raw.csv` | `subject_code` (`CS304` row) | `"CS304 "` | `"CS304"` |

### 5.3 Marks Above Maximum (`internal_max = 30`, `external_max = 70`)
| Student ID | Subject Code | Raw Internal | Raw External | Issue | Expected Cleaning Rule |
| :--- | :---: | :---: | :---: | :--- | :--- |
| `STU031` | `CS302` | **`34`** | `51` | `34 > 30` (`internal_max`) | Nullify invalid total (`NULL`), flag `INVALID_MARK`, exclude from averages, grade `F` until corrected |
| `STU070` | `CS305` | `25` | **`85`** | `85 > 70` (`external_max`) | Nullify invalid total (`NULL`), flag `INVALID_MARK`, exclude from averages, grade `F` until corrected |
| `STU106` | `CS301` | `24` | **`78`** | `78 > 70` (`external_max`) | Nullify invalid total (`NULL`), flag `INVALID_MARK`, exclude from averages, grade `F` until corrected |

### 5.4 Negative Marks (`< 0`)
| Student ID | Subject Code | Raw Internal | Raw External | Issue | Expected Cleaning Rule |
| :--- | :---: | :---: | :---: | :--- | :--- |
| `STU032` | `CS303` | `17` | **`-5`** | `-5 < 0` | Nullify invalid total (`NULL`), flag `INVALID_MARK`, exclude from averages, grade `F` until corrected |
| `STU071` | `CS301` | **`-2`** | `44` | `-2 < 0` | Nullify invalid total (`NULL`), flag `INVALID_MARK`, exclude from averages, grade `F` until corrected |
| `STU107` | `CS304` | **`-4`** | `45` | `-4 < 0` | Nullify invalid total (`NULL`), flag `INVALID_MARK`, exclude from averages, grade `F` until corrected |

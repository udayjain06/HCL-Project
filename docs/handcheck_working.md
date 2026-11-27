# Manual Handcheck Working (20 Selected Students)

This document shows the manual, step-by-step calculations for the 20 students in [`/data/raw/handcheck_20.csv`](../data/raw/handcheck_20.csv), following the exact rules defined in [`/docs/grading_rules.md`](./grading_rules.md) and [`/docs/kpi_definitions.md`](./kpi_definitions.md).

---

## Rules Applied Step by Step

1. **String Standardization & Deduplication:** Trim leading/trailing spaces on IDs, subject codes, and names; normalize names to Title Case; deduplicate on `(student_id, subject_code)`.
2. **Attendance Eligibility Check (Priority 1):**
   $$\text{Attendance \%} = \frac{\sum \text{classes\_attended}}{\sum \text{classes\_held}} \times 100$$
   If $\text{Attendance \%} < 75.00\%$, set `low_attendance_flag = 'Y'`, `pass_status = 'DETAINED'`, and final `grade = 'F'` across subjects and overall.
3. **Absent & Invalid-Mark Handling (Priority 2):**
   - If `internal_marks` or `external_marks` is blank (`""`), `"AB"`, or `"Absent"`, set subject mark to `NULL` (`is_absent = 'Y'`, excluded from average, never treated as `0`, subject grade = `'F'`, `ABSENT`).
   - If `internal_marks` is outside `[0, 30]` or `external_marks` is outside `[0, 70]`, nullify subject mark to `NULL` (`INVALID_MARK`, excluded from average, subject grade = `'F'`).
4. **Marks-to-Grade Mapping (Priority 3):**
   - For valid present rows, `subject_total = internal_marks + external_marks` (out of `100`):
     `>= 90 -> O`, `80–89.99 -> A+`, `70–79.99 -> A`, `60–69.99 -> B`, `50–59.99 -> C`, `40–49.99 -> D`, `< 40 -> F`.
   - **Overall Semester Result:** A student must have `>= 75.00%` attendance AND pass all 5 subjects (`>= 40` in every subject) to pass (`PASS`); their overall grade is mapped from their 5-subject percentage (`total_valid_marks / 500 * 100`). Otherwise overall `grade = 'F'`.
5. **Class Ranking:** Computed among eligible passing students (`PASS`, 5 valid subjects) per `class_code` using `DENSE_RANK() OVER (PARTITION BY class_code ORDER BY total_valid_marks DESC)`.

---

## Step-by-Step Working for All 20 Students

### 1. `STU001` — Aarav Sharma (`CSE-S3-A`) [Rank 1 Topper Tie]
- **Attendance:** `231 / 260 = 88.85%` (`>= 75.0%`, `low_attendance_flag = N` -> Eligible).
- **Subject Marks:**
  - `CS301`: `28 + 66 = 94` -> `O`
  - `CS302`: `27 + 65 = 92` -> `O`
  - `CS303`: `29 + 66 = 95` -> `O`
  - `CS304`: `27 + 64 = 91` -> `O`
  - `CS305`: `28 + 65 = 93` -> `O`
- **Aggregate:** `5` valid subjects; `total = 94 + 92 + 95 + 91 + 93 = 465`; `avg = 465 / 5 = 93.00%`.
- **Rank & Result:** Highest total in `CSE-S3-A` (tied with `STU002` at `465`) -> **Rank 1 (Class Topper)**, Grade **`O`**, **`PASS`**.

---

### 2. `STU002` — Diya Patel (`CSE-S3-A`) [Rank 1 Topper Tie]
- **Attendance:** `234 / 260 = 90.00%` (`>= 75.0%`, `low_attendance_flag = N` -> Eligible).
- **Subject Marks:**
  - `CS301`: `28 + 65 = 93` -> `O`
  - `CS302`: `29 + 66 = 95` -> `O`
  - `CS303`: `27 + 64 = 91` -> `O`
  - `CS304`: `28 + 66 = 94` -> `O`
  - `CS305`: `27 + 65 = 92` -> `O`
- **Aggregate:** `5` valid subjects; `total = 93 + 95 + 91 + 94 + 92 = 465`; `avg = 465 / 5 = 93.00%`.
- **Rank & Result:** Tied with `STU001` at `465` in `CSE-S3-A` -> **Rank 1 (Class Topper)**, Grade **`O`**, **`PASS`**.

---

### 3. `STU003` — Vivaan Iyer (`CSE-S3-A`) [`DENSE_RANK` After Tie]
- **Attendance:** `222 / 260 = 85.38%` (`>= 75.0%`, `low_attendance_flag = N` -> Eligible).
- **Subject Marks:**
  - `CS301`: `27 + 63 = 90` -> `O`
  - `CS302`: `27 + 64 = 91` -> `O`
  - `CS303`: `28 + 64 = 92` -> `O`
  - `CS304`: `26 + 63 = 89` -> `A+`
  - `CS305`: `27 + 63 = 90` -> `O`
- **Aggregate:** `5` valid subjects; `total = 90 + 91 + 92 + 89 + 90 = 452`; `avg = 452 / 5 = 90.40%`.
- **Rank & Result:** Immediately follows the two Rank 1 students (`465, 465, 452`). Under `DENSE_RANK`, receives **Rank 2** (no skipped rank), Grade **`O`**, **`PASS`**.

---

### 4. `STU004` — Ananya Reddy (`CSE-S3-A`) [Standard Grade `A`]
- **Attendance:** `227 / 260 = 87.31%` (`>= 75.0%`, `low_attendance_flag = N`).
- **Subject Marks:** `74 (A)`, `76 (A)`, `72 (A)`, `78 (A)`, `75 (A)`.
- **Aggregate:** `total = 74 + 76 + 72 + 78 + 75 = 375`; `avg = 375 / 5 = 75.00%` (`70.00–79.99` -> `A`).
- **Rank & Result:** Rank `3` in `CSE-S3-A`, Grade **`A`**, **`PASS`**.

---

### 5. `STU005` — Arjun Nair (`CSE-S3-A`) [Standard Grade `B`]
- **Attendance:** `246 / 260 = 94.62%` (`>= 75.0%`, `low_attendance_flag = N`).
- **Subject Marks:** `64 (B)`, `62 (B)`, `66 (B)`, `65 (B)`, `63 (B)`.
- **Aggregate:** `total = 64 + 62 + 66 + 65 + 63 = 320`; `avg = 320 / 5 = 64.00%` (`60.00–69.99` -> `B`).
- **Result:** Grade **`B`**, **`PASS`**.

---

### 6. `STU006` — Kavya Verma (`CSE-S3-A`) [Standard Grade `C`]
- **Attendance:** `232 / 260 = 89.23%` (`>= 75.0%`, `low_attendance_flag = N`).
- **Subject Marks:** `54 (C)`, `52 (C)`, `56 (C)`, `55 (C)`, `53 (C)`.
- **Aggregate:** `total = 54 + 52 + 56 + 55 + 53 = 270`; `avg = 270 / 5 = 54.00%` (`50.00–59.99` -> `C`).
- **Result:** Grade **`C`**, **`PASS`**.

---

### 7. `STU007` — Ishaan Gupta (`CSE-S3-A`) [Grade `D` & Exact `40` Pass Boundary]
- **Attendance:** `236 / 260 = 90.77%` (`>= 75.0%`, `low_attendance_flag = N`).
- **Subject Marks:**
  - `CS301`: `12 + 28 = 40` -> exact pass boundary `>= 40` -> `D`
  - `CS302`: `13 + 31 = 44` -> `D`
  - `CS303`: `12 + 30 = 42` -> `D`
  - `CS304`: `14 + 32 = 46` -> `D`
  - `CS305`: `13 + 30 = 43` -> `D`
- **Aggregate:** `total = 40 + 44 + 42 + 46 + 43 = 215`; `avg = 215 / 5 = 43.00%` (`40.00–49.99` -> `D`).
- **Result:** All 5 subjects `>= 40` -> Grade **`D`**, **`PASS`**.

---

### 8. `STU008` — Neha Joshi (`CSE-S3-A`) [Scored Fail `F` & `39` Boundary]
- **Attendance:** `233 / 260 = 89.62%` (`>= 75.0%`, `low_attendance_flag = N`).
- **Subject Marks:**
  - `CS301`: `11 + 28 = 39` -> strictly `< 40` -> `F` (exact fail boundary)
  - `CS302`: `10 + 26 = 36` -> `F`
  - `CS303`: `12 + 30 = 42` -> `D`
  - `CS304`: `11 + 27 = 38` -> `F`
  - `CS305`: `10 + 25 = 35` -> `F`
- **Aggregate:** `total = 39 + 36 + 42 + 38 + 35 = 190`; `avg = 190 / 5 = 38.00%` (`< 40.00` -> `F`).
- **Result:** Grade **`F`**, **`FAIL`**.

---

### 9. `STU011` — Pranav Mehta (`CSE-S3-A`) [Borderline `75.00%` Attendance — Eligible]
- **Attendance:** `39/52` in each of the 5 subjects -> `195 / 260 = 75.00%`.
  - Check `< 75.0%`: `75.00 < 75.00` is **False** -> `low_attendance_flag = 'N'` (**Eligible!**).
- **Subject Marks:** `72 (A)`, `74 (A)`, `70 (A)`, `73 (A)`, `71 (A)`.
- **Aggregate:** `total = 72 + 74 + 70 + 73 + 71 = 360`; `avg = 360 / 5 = 72.00%` (`70.00–79.99` -> `A`).
- **Rank & Result:** Rank `4` in `CSE-S3-A`, Grade **`A`**, **`PASS`**.

---

### 10. `STU012` — Saanvi Kulkarni (`CSE-S3-A`) [Borderline `74.90%` Attendance — Detained]
- **Attendance:** `39/52` in `CS301..CS304` + `38/51` in `CS305` -> `194 / 259 = 74.9035% -> 74.90%`.
  - Check `< 75.0%`: `74.90 < 75.00` is **True** -> `low_attendance_flag = 'Y'` (**Ineligible / Detained**).
- **Raw Subject Marks:** `86, 84, 88, 85, 82` (`total = 425`, diagnostic `avg = 85.00%`, which would have been `A+`).
- **Priority 1 Override:** Attendance shortage detains student; raw marks are retained for diagnostic reporting while final subject & overall grades become **`F`** (`DETAINED`).
- **Result:** Grade **`F`**, **`DETAINED`**.

---

### 11. `STU013` — Karan Malhotra (`CSE-S3-A`) [Low Attendance `61.54%` — Detained]
- **Attendance:** `32/52` per subject -> `160 / 260 = 61.54%` (`< 75.0%`, `low_attendance_flag = 'Y'`).
- **Raw Subject Marks:** `70, 68, 72, 66, 69` (`total = 345`, diagnostic `avg = 69.00%`).
- **Result:** Attendance shortage overrides marks -> Grade **`F`**, **`DETAINED`**.

---

### 12. `STU014` — Riya Deshmukh (`CSE-S3-A`) [Absent `"AB"` in `CS303`]
- **Attendance:** `228 / 260 = 87.69%` (`>= 75.0%`, `low_attendance_flag = N`).
- **Subject Marks:**
  - `CS301`: `23 + 53 = 76` -> `A`
  - `CS302`: `24 + 56 = 80` -> `A+`
  - `CS303`: `internal = 22`, `external = "AB"` -> External absent, so consolidated score is **`NULL`** (NOT `22`, NOT `0`!), `is_absent = 'Y'`, grade `F` (`ABSENT`)
  - `CS304`: `22 + 52 = 74` -> `A`
  - `CS305`: `24 + 54 = 78` -> `A`
- **Aggregate:** `4` valid subjects (`CS303` excluded); `total_valid = 76 + 80 + 74 + 78 = 308`; `avg_valid = 308 / 4 = 77.00%`.
- **Result:** Cannot pass semester with absent subject -> Grade **`F`**, **`ABSENT`**.

---

### 13. `STU051` — Aditya Rao (`CSE-S3-B`) [Solo Topper `CSE-S3-B`]
- **Attendance:** `214 / 260 = 82.31%` (`>= 75.0%`, `low_attendance_flag = N`).
- **Subject Marks:** `95 (O)`, `94 (O)`, `93 (O)`, `96 (O)`, `92 (O)`.
- **Aggregate:** `total = 95 + 94 + 93 + 96 + 92 = 470`; `avg = 470 / 5 = 94.00%`.
- **Rank & Result:** **Rank 1 (Class Topper `CSE-S3-B`)**, Grade **`O`**, **`PASS`**.

---

### 14. `STU052` — Sneha Kapoor (`CSE-S3-B`) [Rank 2 Tie]
- **Attendance:** `232 / 260 = 89.23%` (`>= 75.0%`, `low_attendance_flag = N`).
- **Subject Marks:** `86 (A+)`, `85 (A+)`, `88 (A+)`, `84 (A+)`, `87 (A+)`.
- **Aggregate:** `total = 86 + 85 + 88 + 84 + 87 = 430`; `avg = 430 / 5 = 86.00%`.
- **Rank & Result:** Tied with `STU053` at `430` behind `STU051` (`470`) -> **Rank 2**, Grade **`A+`**, **`PASS`**.

---

### 15. `STU053` — Siddharth Bhat (`CSE-S3-B`) [Rank 2 Tie]
- **Attendance:** `225 / 260 = 86.54%` (`>= 75.0%`, `low_attendance_flag = N`).
- **Subject Marks:** `88 (A+)`, `84 (A+)`, `86 (A+)`, `87 (A+)`, `85 (A+)`.
- **Aggregate:** `total = 88 + 84 + 86 + 87 + 85 = 430`; `avg = 430 / 5 = 86.00%`.
- **Rank & Result:** Tied with `STU052` at `430` -> **Rank 2**, Grade **`A+`**, **`PASS`**.

---

### 16. `STU054` — Tanvi Agarwal (`CSE-S3-B`) [`DENSE_RANK` After Rank 2 Tie]
- **Attendance:** `232 / 260 = 89.23%` (`>= 75.0%`, `low_attendance_flag = N`).
- **Subject Marks:** `84 (A+)`, `85 (A+)`, `83 (A+)`, `86 (A+)`, `82 (A+)`.
- **Aggregate:** `total = 84 + 85 + 83 + 86 + 82 = 420`; `avg = 420 / 5 = 84.00%`.
- **Rank & Result:** Follows `470 (Rank 1)`, `430 (Rank 2)`, `430 (Rank 2)`. Under `DENSE_RANK`, receives **Rank 3** (no gap), Grade **`A+`**, **`PASS`**.

---

### 17. `STU065` — Nikhil Tiwari (`CSE-S3-B`) [Absent `"Absent"` in `CS302`]
- **Attendance:** `236 / 260 = 90.77%` (`>= 75.0%`, `low_attendance_flag = N`).
- **Subject Marks:**
  - `CS301`: `20 + 48 = 68` -> `B`
  - `CS302`: `"Absent"` + `"Absent"` -> **`NULL`**, `is_absent = 'Y'`, grade `F` (`ABSENT`)
  - `CS303`: `22 + 50 = 72` -> `A`
  - `CS304`: `19 + 45 = 64` -> `B`
  - `CS305`: `20 + 46 = 66` -> `B`
- **Aggregate:** `4` valid subjects (`CS302` excluded); `total_valid = 68 + 72 + 64 + 66 = 270`; `avg_valid = 270 / 4 = 67.50%`.
- **Result:** Grade **`F`**, **`ABSENT`**.

---

### 18. `STU105` — Rohan Sharma (`CSE-S3-C`) [Blank `""` Absent + Messy Name]
- **String Cleaning:** Raw name `"rOHan shARMA  "` -> `.strip()` + `.title()` -> `"Rohan Sharma"`.
- **Attendance:** `232 / 260 = 89.23%` (`>= 75.0%`, `low_attendance_flag = N`).
- **Subject Marks:**
  - `CS301`: `25 + 57 = 82` -> `A+`
  - `CS302`: `25 + 59 = 84` -> `A+`
  - `CS303`: `24 + 56 = 80` -> `A+`
  - `CS304`: `""` + `""` -> **`NULL`**, `is_absent = 'Y'`, grade `F` (`ABSENT`)
  - `CS305`: `26 + 60 = 86` -> `A+`
- **Aggregate:** `4` valid subjects; `total_valid = 82 + 84 + 80 + 86 = 332`; `avg_valid = 332 / 4 = 83.00%`.
- **Result:** Grade **`F`**, **`ABSENT`**.

---

### 19. `STU106` — Pooja Saxena (`CSE-S3-C`) [Mark Above Max + Duplicate Rows]
- **Deduplication:** `marks_raw.csv` has 2 identical rows for `(STU106, CS302)` (`22 + 52 = 74`), and `attendance_raw.csv` has 2 rows (`STU106` and `"STU106 "`) for `CS302` (`44 / 52`). Trimming IDs and deduplicating leaves 1 row per subject.
- **Attendance:** `234 / 260 = 90.00%` (`>= 75.0%`, `low_attendance_flag = N`).
- **Subject Marks:**
  - `CS301`: `internal = 24`, `external = 78` (`78 > 70` `external_max`!) -> Invalid mark nullified to **`NULL`** (`INVALID_MARK`), grade `F`.
  - `CS302`: `22 + 52 = 74` -> `A`
  - `CS303`: `23 + 53 = 76` -> `A`
  - `CS304`: `22 + 50 = 72` -> `A`
  - `CS305`: `24 + 54 = 78` -> `A`
- **Aggregate:** `4` valid subjects (`CS301` excluded); `total_valid = 74 + 76 + 72 + 78 = 300`; `avg_valid = 300 / 4 = 75.00%`.
- **Result:** Grade **`F`**, **`INVALID_MARK`** (awaiting data correction for `CS301`).

---

### 20. `STU107` — Harsh Pandey (`CSE-S3-C`) [Negative Mark + Trailing Space]
- **String Cleaning:** Raw `subject_code = "CS304 "` -> trimmed to `"CS304"`.
- **Attendance:** `235 / 260 = 90.38%` (`>= 75.0%`, `low_attendance_flag = N`).
- **Subject Marks:**
  - `CS301`: `20 + 46 = 66` -> `B`
  - `CS302`: `21 + 47 = 68` -> `B`
  - `CS303`: `19 + 45 = 64` -> `B`
  - `CS304`: `internal = -4` (`-4 < 0`!), `external = 45` -> Invalid mark nullified to **`NULL`** (`INVALID_MARK`), grade `F`.
  - `CS305`: `21 + 49 = 70` -> `A`
- **Aggregate:** `4` valid subjects (`CS304` excluded); `total_valid = 66 + 68 + 64 + 70 = 268`; `avg_valid = 268 / 4 = 67.00%`.
- **Result:** Grade **`F`**, **`INVALID_MARK`** (awaiting data correction for `CS304`).

# Grading Rules and Eligibility Policy

This document defines the grading scale, passing criteria, absent-student handling, and attendance-shortage rules enforced by the Python cleaning layer and the Oracle PL/SQL grading procedure.

---

## 1. Marks-to-Grade Scale

Marks are evaluated as a percentage (`percentage_score = (marks_obtained / max_marks) * 100`, rounded to 2 decimal places). For standard 100-mark subjects, `percentage_score` equals `marks_obtained`.

| Percentage Range | Letter Grade | Grade Point | Classification | Result Status |
| :--- | :---: | :---: | :--- | :---: |
| `90.00 – 100.00` | **O** | 10 | Outstanding | PASS |
| `80.00 – 89.99` | **A+** | 9 | Excellent | PASS |
| `70.00 – 79.99` | **A** | 8 | Very Good | PASS |
| `60.00 – 69.99` | **B** | 7 | Good | PASS |
| `50.00 – 59.99` | **C** | 6 | Average | PASS |
| `40.00 – 49.99` | **D** | 5 | Pass (Marginal) | PASS |
| `0.00 – 39.99` | **F** | 0 | Fail | FAIL |

---

## 2. Pass Mark Rule

- **Minimum Pass Mark:** **40%** (`40.00` out of `100`, or `marks_obtained >= DIM_SUBJECT.pass_marks`).
- Any present, eligible student scoring strictly below `40.00%` receives:
  - `grade = 'F'`
  - `pass_status = 'FAIL'`
- Any present, eligible student scoring `40.00%` or higher receives grades `D` through `O` and `pass_status = 'PASS'`.

---

## 3. Absent-Student Handling

When a student does not appear for an exam:

1. **Numeric Mark Preservation (`NULL`, not `0`):**  
   - `marks_obtained` is stored as `NULL` (and `percentage_score` as `NULL`).
   - Absence is **never** converted to `0`, ensuring subject and class averages remain accurate.
2. **Explicit Flagging:**  
   - `is_absent = 'Y'`
   - `pass_status = 'ABSENT'`
3. **Effect on Final Grade & Pass Rate:**  
   - An absent student has not cleared the subject, so the assigned final `grade` is **`'F'`** (with `is_absent = 'Y'` and `pass_status = 'ABSENT'` preserving the audit distinction between a scored failure and an exam absence).
   - Because `grade = 'F'`, absent students are excluded from the passing numerator in `Pass Rate (%) = students with grade != 'F' / total students`.
4. **Effect on Ranking:**  
   - Absent entries (`marks_obtained IS NULL`) receive `subject_rank = NULL` and are excluded from topper selection.

---

## 4. Attendance-Shortage Handling

Attendance compliance is evaluated against a **configurable threshold** (default: **`75.0%`**):

- **Parameter:** `MIN_ATTENDANCE_PCT = 75.0` (configured as an input parameter in PL/SQL and a constant/config variable in Python/Power BI).
- **Flagging:**  
  - If `attendance_pct < 75.0`, set `low_attendance_flag = 'Y'`.
  - If `attendance_pct >= 75.0`, set `low_attendance_flag = 'N'`.

### Impact on Eligibility and Final Grade

| Scenario | `is_absent` | `attendance_pct` | `low_attendance_flag` | `marks_obtained` | Final `grade` | `pass_status` | Eligibility / Action |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| Present & `>= 75%` attendance & `>= 40%` marks | `'N'` | `>= 75.0%` | `'N'` | Valid (`40–100`) | `O` / `A+` / `A` / `B` / `C` / `D` | `PASS` | Eligible; qualifies for rank and topper honors. |
| Present & `>= 75%` attendance & `< 40%` marks | `'N'` | `>= 75.0%` | `'N'` | Valid (`0–39.99`) | `'F'` | `FAIL` | Eligible, failed subject; not eligible for topper. |
| Absent & `>= 75%` attendance | `'Y'` | `>= 75.0%` | `'N'` | `NULL` | `'F'` | `ABSENT` | Excluded from average marks; marked absent; fails subject. |
| Attendance Shortage (`< 75%`), regardless of marks | `'N'` or `'Y'` | `< 75.0%` | `'Y'` | Retained as `marks_obtained` (or `NULL` if absent) | `'F'` | `DETAINED` | **Ineligible / Detained:** Raw mark (if present) is preserved for diagnostic analytics, but final grade is held as `'F'` (`DETAINED`) until attendance condonation/re-enrollment. Excluded from toppers. |

### Rule Priority Order (Evaluation Sequence in PL/SQL)
When evaluating a student's subject result, checks are applied in the following strict priority order:

1. **Attendance Eligibility Check:** If `attendance_pct < p_min_attendance_pct` (default `75.0`), assign `pass_status = 'DETAINED'` and `grade = 'F'` (while keeping `marks_obtained` untouched if present, or `NULL` if absent).
2. **Absence Check:** Else if `is_absent = 'Y'` or `marks_obtained IS NULL`, assign `pass_status = 'ABSENT'` and `grade = 'F'`.
3. **Marks Evaluation:** Else compute `percentage_score = (marks_obtained / max_marks) * 100`, map to `O / A+ / A / B / C / D / F`, and set `pass_status = 'PASS'` (if `>= 40%`) or `'FAIL'` (if `< 40%`).

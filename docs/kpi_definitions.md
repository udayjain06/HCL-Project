# KPI Definitions

This document defines all core Key Performance Indicators (KPIs) and analytical flags used across the Python pipeline, Oracle SQL/PL/SQL procedures, and Power BI dashboard.

---

## 1. Core KPI Summary Table

| KPI Name | Formula | Grain | Source Columns | Notes & Edge Cases |
| :--- | :--- | :--- | :--- | :--- |
| **Average Marks (Subject / Class)** | `SUM(marks_obtained) / COUNT(marks_obtained)` *(or `AVG(marks_obtained)`)* | Subject, Class, or Subject × Class | `FACT_MARKS.marks_obtained`, `FACT_MARKS.is_absent`, `DIM_SUBJECT.subject_key`, `DIM_CLASS.class_key` | Absent students have `marks_obtained IS NULL` (`is_absent = 'Y'`). Both SQL `AVG()` and pandas `.mean()` exclude `NULL`s automatically so absences do **not** drag down averages as zeros. |
| **Pass Rate (%)** | `(COUNT(CASE WHEN grade != 'F' THEN 1 END) / COUNT(*)) * 100` | Subject, Class, or Overall Cohort | `FACT_MARKS.grade`, `FACT_MARKS.student_key`, `DIM_SUBJECT.subject_key`, `DIM_CLASS.class_key` | Total students (`COUNT(*)`) includes all enrolled students in that grain (present, absent, and detained). Students with `grade = 'F'` (scored fail, absent, or detained) are counted in the denominator, not the numerator. |
| **Attendance (%)** | `(SUM(classes_attended) / NULLIF(SUM(classes_held), 0)) * 100` | Student × Subject × Term, Student × Class, or Class | `FACT_ATTENDANCE.classes_attended`, `FACT_ATTENDANCE.classes_held`, `FACT_ATTENDANCE.student_key`, `FACT_ATTENDANCE.class_key` | Rounded to 2 decimal places. `NULLIF(SUM(classes_held), 0)` prevents division-by-zero errors if no classes were logged. |
| **Low-Attendance Flag** | `CASE WHEN attendance_pct < p_min_attendance_pct THEN 'Y' ELSE 'N' END` *(default threshold = `75.0`)* | Student (overall or Student × Subject) | `FACT_ATTENDANCE.attendance_pct`, `FACT_ATTENDANCE.classes_attended`, `FACT_ATTENDANCE.classes_held` | Threshold `75%` is **configurable** via parameter/constant (`MIN_ATTENDANCE_PCT = 75.0`). Students strictly below `75.0%` receive `'Y'`; `75.00%` and above receive `'N'`. |
| **Topper (Per Class & Per Subject)** | Students where `rank_value = 1` *(evaluated per `class_key` for Class Topper, and per `subject_key` / `class_key + subject_key` for Subject Topper)* | Class (by total/average marks) and Subject (by `marks_obtained`) | `FACT_MARKS.marks_obtained`, `FACT_MARKS.is_absent`, `FACT_MARKS.grade`, `DIM_CLASS.class_key`, `DIM_SUBJECT.subject_key`, `DIM_STUDENT.student_key` | Only eligible, non-absent, passing students (`is_absent = 'N'`, `grade != 'F'`) qualify for topper honors. If multiple students tie for highest marks (`rank = 1`), **all tied students** are listed as toppers. |
| **Rank** | `DENSE_RANK() OVER (PARTITION BY <grain> ORDER BY <score> DESC)` | Student within Class (overall) or Student within Subject | `FACT_MARKS.marks_obtained`, `FACT_MARKS.is_absent`, `FACT_MARKS.pass_status`, `DIM_CLASS.class_key`, `DIM_SUBJECT.subject_key` | **Tie handling:** Uses **`DENSE_RANK`**. Tied students share the exact same rank number, and the next distinct lower score receives the next consecutive integer (e.g., `1, 1, 2, 3`, never `1, 1, 3`). Absent records (`NULL` marks) are excluded from numeric ranking (`NULL` rank). |
| **Absent-Mark Handling** | `IF raw_mark IN ('AB', 'ABSENT', '-', '', NULL) THEN marks_obtained = NULL, is_absent = 'Y' ELSE is_absent = 'N'` | Student × Subject × Exam | `FACT_MARKS.marks_obtained`, `FACT_MARKS.is_absent`, `FACT_MARKS.pass_status`, `FACT_MARKS.grade` | Absent = **`NULL` mark**, explicitly flagged with `is_absent = 'Y'` and `pass_status = 'ABSENT'`. **Never treated as `0`**, excluded from average marks and numeric rank, while still counted in total enrolled students for Pass Rate (`grade = 'F'`). |

---

## 2. Supporting Operational KPIs

| KPI Name | Formula | Grain | Source Columns | Notes & Edge Cases |
| :--- | :--- | :--- | :--- | :--- |
| **Student Overall Percentage** | `(SUM(marks_obtained) / NULLIF(SUM(CASE WHEN marks_obtained IS NOT NULL THEN max_marks END), 0)) * 100` *(or total across all enrolled subjects)* | Student × Class × Term | `FACT_MARKS.marks_obtained`, `FACT_MARKS.max_marks`, `DIM_STUDENT.student_key` | Used for overall class ranking when comparing students across multiple subjects. Policy defines whether missing/absent subjects contribute `0` to overall total or require passing all subjects for class topper eligibility. |
| **Absenteeism Rate (%)** | `(COUNT(CASE WHEN is_absent = 'Y' THEN 1 END) / COUNT(*)) * 100` | Subject, Class, or Exam | `FACT_MARKS.is_absent`, `DIM_SUBJECT.subject_key`, `DIM_CLASS.class_key` | Measures exam absenteeism independently from academic failure on attempted exams. |
| **Detained / Ineligible Count** | `COUNT(DISTINCT CASE WHEN low_attendance_flag = 'Y' THEN student_key END)` | Class or Department | `FACT_ATTENDANCE.low_attendance_flag`, `FACT_ATTENDANCE.student_key`, `DIM_CLASS.class_key` | Highlights students blocked from passing due to `< 75%` attendance (configurable). |

---

## 3. Detailed Handling Notes

### Tie Handling (`DENSE_RANK`)
- When two or more students achieve the exact same score (e.g., `94, 94, 91`), `DENSE_RANK` assigns `1, 1, 2`.
- Using `DENSE_RANK` rather than `RANK` avoids skipping rank numbers after ties, and using it instead of `ROW_NUMBER` avoids arbitrarily breaking ties by alphabetical name or `student_id`.
- For **Topper per Class**, students must also satisfy eligibility rules (`low_attendance_flag = 'N'` and no failed/absent subjects) before being awarded rank `1` as Class Topper.

### Absent Marks (`NULL` vs. `0`)
- Storing `0` for an absent student would falsely imply the student wrote the exam and scored zero, distorting mean and median subject marks.
- Therefore:
  1. `FACT_MARKS.marks_obtained` is strictly `NULL` when absent.
  2. `FACT_MARKS.is_absent` is `'Y'`.
  3. Subject/class averages ignore `NULL` values (`AVG(marks_obtained)`).
  4. Absent counts are surfaced explicitly in reports via `is_absent = 'Y'` and `pass_status = 'ABSENT'`.

# Power BI DAX Measures

Create a dedicated measures table in Power BI Desktop (**Home -> Enter Data -> Name: `_Measures`**) and place all measures below inside it. This keeps your model clean and easy to maintain.

---

## 1. Core Required Measures

### Pass Rate %
Evaluated per [`/docs/kpi_definitions.md`](../docs/kpi_definitions.md) as `students with grade != "F" / total students`.

```dax
Pass Rate % =
VAR TotalStudents = COUNTROWS ( vw_student_result )
VAR PassedStudents =
    CALCULATE (
        COUNTROWS ( vw_student_result ),
        vw_student_result[overall_grade] <> "F"
    )
RETURN
    DIVIDE ( PassedStudents, TotalStudents, 0 )
```
- **Format:** Percentage (`0.0%`)

---

### Subject Pass Rate %
Use on Page 2 when visuals or slicers filter by a specific subject (`dim_subject[subject_name]`):

```dax
Subject Pass Rate % =
VAR TotalRecords = COUNTROWS ( vw_subject_marks_detail )
VAR PassedRecords =
    CALCULATE (
        COUNTROWS ( vw_subject_marks_detail ),
        vw_subject_marks_detail[grade] <> "F"
    )
RETURN
    DIVIDE ( PassedRecords, TotalRecords, 0 )
```
- **Format:** Percentage (`0.0%`)

---

### Avg Marks
Absent and invalid entries are exported as blank (`NULL`), so `AVERAGE()` excludes them automatically and **never treats absences as `0`**.

```dax
Avg Marks =
AVERAGE ( vw_subject_marks_detail[marks_obtained] )
```
- **Format:** Decimal Number (`0.00`)

---

### Attendance %
Aggregates `classes_attended / classes_held` dynamically across any selected class, subject, or student:

```dax
Attendance % =
DIVIDE (
    SUM ( vw_subject_marks_detail[classes_attended] ),
    SUM ( vw_subject_marks_detail[classes_held] ),
    0
)
```
- **Format:** Percentage (`0.00%`)

---

### Low Attendance Count
Counts distinct students whose overall attendance is strictly below the `75.0%` threshold (`low_attendance_flag = "Y"`):

```dax
Low Attendance Count =
CALCULATE (
    DISTINCTCOUNT ( vw_student_result[student_id] ),
    vw_student_result[low_attendance_flag] = "Y"
)
```
- **Format:** Whole Number (`#,##0`)

*(Optional dynamic threshold slider: create a Numeric Range parameter `'Attendance Threshold'` from `60` to `90`, then compare `vw_student_result[overall_attendance_pct] < SELECTEDVALUE('Attendance Threshold'[Threshold], 75)`.)*

---

### Topper Name (Tie-Aware)
Returns all eligible passing students tied for the highest `total_valid_marks` within the active filter context. IDs are included because `full_name` is not unique in this dataset (for example, `STU051` and `STU073` share a name in the same class):

```dax
Topper Name =
VAR MaxScore =
    CALCULATE (
        MAX ( vw_student_result[total_valid_marks] ),
        vw_student_result[overall_pass_status] = "PASS"
    )
VAR TopperNames =
    CALCULATETABLE (
        VALUES ( vw_student_result[student_id] ),
        vw_student_result[overall_pass_status] = "PASS",
        vw_student_result[total_valid_marks] = MaxScore
    )
RETURN
    IF (
        ISBLANK ( MaxScore ),
        "No Eligible Topper",
        CONCATENATEX (
            TopperNames,
            vw_student_result[student_id]
                & " - "
                & CALCULATE ( SELECTEDVALUE ( vw_student_result[full_name] ) ),
            ", ",
            vw_student_result[student_id],
            ASC
        )
    )
```

---

### Rank (Tie-Aware via `DENSE`)
Computes dense class rank among eligible passing students (`PASS`) within each student's `class_code`. Tied students share the same rank without gaps (`1, 1, 2`):

```dax
Class Rank (Dense) =
IF (
    SELECTEDVALUE ( vw_student_result[overall_pass_status] ) <> "PASS",
    BLANK (),
    VAR CurrentStudentClass = SELECTEDVALUE ( vw_student_result[class_code] )
    VAR CurrentScore = SELECTEDVALUE ( vw_student_result[total_valid_marks] )
    RETURN
        RANKX (
            FILTER (
                ALLSELECTED ( vw_student_result ),
                vw_student_result[class_code] = CurrentStudentClass
                    && vw_student_result[overall_pass_status] = "PASS"
            ),
            CALCULATE ( MAX ( vw_student_result[total_valid_marks] ) ),
            CurrentScore,
            DESC,
            DENSE
        )
)
```
- **Format:** Whole Number (`0`)
- *(Note: Pre-calculated columns `vw_student_result[class_rank]` and `vw_subject_marks_detail[subject_rank]` are also included in the CSV exports for instant sorting/filtering.)*

---

### Absent Count
Counts absent exam records (`is_absent = "Y"`, where `marks_obtained` is `BLANK()`):

```dax
Absent Count =
CALCULATE (
    COUNTROWS ( vw_subject_marks_detail ),
    vw_subject_marks_detail[is_absent] = "Y"
)
```
- **Format:** Whole Number (`#,##0`)

---

## 2. Helper Display Measures (Used in Cards & Titles)

```dax
Total Students =
DISTINCTCOUNT ( vw_student_result[student_id] )

Grade Record Count =
COUNTROWS ( vw_subject_marks_detail )

Student Avg Valid Marks =
AVERAGE ( vw_student_result[avg_valid_marks] )
```

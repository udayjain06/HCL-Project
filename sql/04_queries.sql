-- =============================================================================
-- File: 04_queries.sql
-- Purpose: Analytical queries covering core KPIs from /docs/kpi_definitions.md.
-- Execution Status: Equivalent analytical statements ran in Oracle FreeSQL (2026-12-09); this file was not run verbatim.
-- =============================================================================

-- -----------------------------------------------------------------------------
-- (a) Class-wise Pass Rate (%)
-- Formula: students with grade != 'F' / total students * 100
-- -----------------------------------------------------------------------------
SELECT
    c.class_code,
    c.department,
    c.semester,
    c.section,
    COUNT(*)                                                              AS total_students,
    COUNT(CASE WHEN sr.overall_grade != 'F' THEN 1 END)                   AS passed_students,
    COUNT(CASE WHEN sr.overall_pass_status = 'FAIL' THEN 1 END)           AS scored_fail_students,
    COUNT(CASE WHEN sr.overall_pass_status = 'ABSENT' THEN 1 END)         AS absent_students,
    COUNT(CASE WHEN sr.overall_pass_status = 'DETAINED' THEN 1 END)       AS detained_students,
    COUNT(CASE WHEN sr.overall_pass_status = 'INVALID_MARK' THEN 1 END)   AS invalid_mark_students,
    ROUND(
        (COUNT(CASE WHEN sr.overall_grade != 'F' THEN 1 END) / NULLIF(COUNT(*), 0)) * 100,
        2
    ) AS pass_rate_pct
FROM STUDENT_RESULTS sr
JOIN DIM_CLASS c
    ON c.class_key = sr.class_key
GROUP BY c.class_code, c.department, c.semester, c.section
ORDER BY c.class_code;

-- -----------------------------------------------------------------------------
-- (b) Topper per Class using DENSE_RANK (handles ties cleanly without gaps)
-- -----------------------------------------------------------------------------
WITH ranked_students AS (
    SELECT
        c.class_code,
        st.student_id,
        st.roll_no,
        st.full_name,
        sr.total_valid_marks,
        sr.avg_valid_marks,
        sr.overall_attendance_pct,
        sr.overall_grade,
        DENSE_RANK() OVER (
            PARTITION BY c.class_code
            ORDER BY sr.total_valid_marks DESC
        ) AS dense_class_rank
    FROM STUDENT_RESULTS sr
    JOIN DIM_STUDENT st ON st.student_key = sr.student_key
    JOIN DIM_CLASS   c  ON c.class_key    = sr.class_key
    WHERE sr.overall_pass_status = 'PASS'
)
SELECT
    class_code,
    dense_class_rank AS class_rank,
    student_id,
    roll_no,
    full_name,
    total_valid_marks,
    avg_valid_marks,
    overall_attendance_pct,
    overall_grade
FROM ranked_students
WHERE dense_class_rank = 1
ORDER BY class_code, student_id;

-- -----------------------------------------------------------------------------
-- (c) Low-Attendance List (overall attendance < 75.0%, configurable threshold)
-- -----------------------------------------------------------------------------
SELECT
    c.class_code,
    st.student_id,
    st.roll_no,
    st.full_name,
    sr.classes_attended,
    sr.classes_held,
    sr.overall_attendance_pct,
    ROUND(75.0 - sr.overall_attendance_pct, 2) AS shortage_below_75_pct,
    sr.low_attendance_flag,
    sr.avg_valid_marks AS diagnostic_avg_marks,
    sr.overall_grade,
    sr.overall_pass_status
FROM STUDENT_RESULTS sr
JOIN DIM_STUDENT st ON st.student_key = sr.student_key
JOIN DIM_CLASS   c  ON c.class_key    = sr.class_key
WHERE sr.low_attendance_flag = 'Y'
ORDER BY sr.overall_attendance_pct DESC, c.class_code, st.student_id;

-- -----------------------------------------------------------------------------
-- (d) Subject-wise Average Marks (NULL absent/invalid marks automatically excluded)
-- -----------------------------------------------------------------------------
SELECT
    sub.subject_code,
    sub.subject_name,
    COUNT(*)                                                AS enrolled_records,
    COUNT(g.marks_obtained)                                 AS valid_scored_records,
    COUNT(CASE WHEN g.is_absent = 'Y' THEN 1 END)           AS absent_count,
    COUNT(CASE WHEN g.invalid_mark_flag = 'Y' THEN 1 END)   AS invalid_mark_count,
    ROUND(AVG(g.marks_obtained), 2)                         AS avg_marks,
    MIN(g.marks_obtained)                                   AS min_valid_marks,
    MAX(g.marks_obtained)                                   AS max_valid_marks,
    ROUND(
        (COUNT(CASE WHEN g.grade != 'F' THEN 1 END) / NULLIF(COUNT(*), 0)) * 100,
        2
    ) AS subject_pass_rate_pct
FROM GRADES g
JOIN DIM_SUBJECT sub ON sub.subject_key = g.subject_key
GROUP BY sub.subject_code, sub.subject_name
ORDER BY sub.subject_code;

-- -----------------------------------------------------------------------------
-- (e) Absent List (absent = NULL mark, flagged is_absent = 'Y', never 0)
-- -----------------------------------------------------------------------------
SELECT
    c.class_code,
    st.student_id,
    st.roll_no,
    st.full_name,
    sub.subject_code,
    sub.subject_name,
    g.marks_obtained,
    g.is_absent,
    g.grade,
    g.pass_status
FROM GRADES g
JOIN DIM_STUDENT st  ON st.student_key  = g.student_key
JOIN DIM_CLASS   c   ON c.class_key     = g.class_key
JOIN DIM_SUBJECT sub ON sub.subject_key = g.subject_key
WHERE g.is_absent = 'Y'
ORDER BY c.class_code, st.student_id, sub.subject_code;

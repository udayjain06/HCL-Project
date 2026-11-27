-- =============================================================================
-- File: 05_views.sql
-- Purpose: Power BI semantic reporting views over star schema and grade outputs.
-- Execution Status: NOT EXECUTED (No local Oracle instance available)
-- =============================================================================

-- -----------------------------------------------------------------------------
-- 1. VW_STUDENT_RESULT: Student-level consolidated performance & eligibility
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW VW_STUDENT_RESULT AS
WITH sub_counts AS (
    SELECT
        student_key,
        COUNT(CASE WHEN pass_status = 'PASS' THEN 1 END)         AS passed_subjects,
        COUNT(CASE WHEN pass_status = 'FAIL' THEN 1 END)         AS failed_subjects,
        COUNT(CASE WHEN pass_status = 'ABSENT' THEN 1 END)       AS absent_subjects,
        COUNT(CASE WHEN pass_status = 'DETAINED' THEN 1 END)     AS detained_subjects,
        COUNT(CASE WHEN pass_status = 'INVALID_MARK' THEN 1 END) AS invalid_subjects
    FROM GRADES
    GROUP BY student_key
)
SELECT
    st.student_id,
    st.roll_no,
    st.full_name,
    st.gender,
    c.class_code,
    c.department,
    c.semester,
    c.section,
    c.academic_year,
    sr.valid_subjects_count,
    sr.total_valid_marks,
    sr.avg_valid_marks,
    sr.classes_attended,
    sr.classes_held,
    sr.overall_attendance_pct,
    sr.low_attendance_flag,
    sr.overall_grade,
    sr.overall_pass_status,
    sr.class_rank,
    NVL(sc.passed_subjects, 0)   AS passed_subjects,
    NVL(sc.failed_subjects, 0)   AS failed_subjects,
    NVL(sc.absent_subjects, 0)   AS absent_subjects,
    NVL(sc.detained_subjects, 0) AS detained_subjects,
    NVL(sc.invalid_subjects, 0)  AS invalid_subjects
FROM STUDENT_RESULTS sr
JOIN DIM_STUDENT st ON st.student_key = sr.student_key
JOIN DIM_CLASS   c  ON c.class_key    = sr.class_key
LEFT JOIN sub_counts sc ON sc.student_key = sr.student_key;

-- -----------------------------------------------------------------------------
-- 2. VW_CLASS_SUMMARY: Class-level KPIs for HOD / Admin overview cards
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW VW_CLASS_SUMMARY AS
SELECT
    c.class_code,
    c.department,
    c.semester,
    c.section,
    c.academic_year,
    COUNT(*)                                                              AS total_students,
    COUNT(CASE WHEN sr.overall_grade != 'F' THEN 1 END)                   AS passed_students,
    COUNT(CASE WHEN sr.overall_pass_status = 'FAIL' THEN 1 END)           AS scored_fail_students,
    COUNT(CASE WHEN sr.overall_pass_status = 'ABSENT' THEN 1 END)         AS absent_students,
    COUNT(CASE WHEN sr.overall_pass_status = 'DETAINED' THEN 1 END)       AS detained_students,
    COUNT(CASE WHEN sr.overall_pass_status = 'INVALID_MARK' THEN 1 END)   AS invalid_mark_students,
    ROUND(
        (COUNT(CASE WHEN sr.overall_grade != 'F' THEN 1 END) / NULLIF(COUNT(*), 0)) * 100,
        2
    ) AS pass_rate_pct,
    ROUND(AVG(sr.avg_valid_marks), 2)                                     AS avg_class_marks,
    ROUND(AVG(sr.overall_attendance_pct), 2)                              AS avg_attendance_pct,
    COUNT(CASE WHEN sr.low_attendance_flag = 'Y' THEN 1 END)              AS low_attendance_count
FROM STUDENT_RESULTS sr
JOIN DIM_CLASS c ON c.class_key = sr.class_key
GROUP BY c.class_code, c.department, c.semester, c.section, c.academic_year;

-- -----------------------------------------------------------------------------
-- 3. VW_LOW_ATTENDANCE: Actionable list of students below 75% attendance
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW VW_LOW_ATTENDANCE AS
SELECT
    c.class_code,
    c.department,
    c.semester,
    c.section,
    st.student_id,
    st.roll_no,
    st.full_name,
    st.email,
    sr.classes_attended,
    sr.classes_held,
    sr.overall_attendance_pct,
    ROUND(75.0 - sr.overall_attendance_pct, 2) AS attendance_shortage_pct,
    sr.avg_valid_marks                         AS diagnostic_avg_marks,
    sr.overall_grade,
    sr.overall_pass_status
FROM STUDENT_RESULTS sr
JOIN DIM_STUDENT st ON st.student_key = sr.student_key
JOIN DIM_CLASS   c  ON c.class_key    = sr.class_key
WHERE sr.low_attendance_flag = 'Y';

-- -----------------------------------------------------------------------------
-- 4. VW_TOPPERS: Class toppers (rank = 1) and subject toppers (rank = 1)
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW VW_TOPPERS AS
SELECT
    'CLASS_TOPPER' AS topper_scope,
    c.class_code,
    'ALL'          AS subject_code,
    'Overall (5 Subjects)' AS subject_name,
    st.student_id,
    st.roll_no,
    st.full_name,
    sr.total_valid_marks AS score_value,
    sr.avg_valid_marks   AS percentage_score,
    sr.overall_attendance_pct,
    sr.overall_grade     AS grade,
    sr.class_rank        AS topper_rank
FROM STUDENT_RESULTS sr
JOIN DIM_STUDENT st ON st.student_key = sr.student_key
JOIN DIM_CLASS   c  ON c.class_key    = sr.class_key
WHERE sr.class_rank = 1
UNION ALL
SELECT
    'SUBJECT_TOPPER' AS topper_scope,
    c.class_code,
    sub.subject_code,
    sub.subject_name,
    st.student_id,
    st.roll_no,
    st.full_name,
    g.marks_obtained     AS score_value,
    g.percentage_score   AS percentage_score,
    g.overall_attendance_pct,
    g.grade,
    g.subject_rank       AS topper_rank
FROM GRADES g
JOIN DIM_STUDENT st  ON st.student_key  = g.student_key
JOIN DIM_CLASS   c   ON c.class_key     = g.class_key
JOIN DIM_SUBJECT sub ON sub.subject_key = g.subject_key
WHERE g.subject_rank = 1;

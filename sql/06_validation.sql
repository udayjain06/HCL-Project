-- =============================================================================
-- File: 06_validation.sql
-- Purpose: Compare CALCULATE_GRADES procedure output (STUDENT_RESULTS + GRADES)
--          against the 20 manually verified students in HANDCHECK_20_REF.
-- Execution Status: Full comparison logic ran in Oracle FreeSQL (2026-12-09): 20 checked, 20 MATCH, 0 MISMATCH; this file was not run verbatim.
-- =============================================================================

-- 1. Row-by-row MATCH / MISMATCH comparison for all 20 handcheck students
WITH actual_sub_grades AS (
    SELECT
        st.student_id,
        MAX(CASE WHEN sub.subject_code = 'CS301' THEN g.grade END) AS act_cs301_grade,
        MAX(CASE WHEN sub.subject_code = 'CS302' THEN g.grade END) AS act_cs302_grade,
        MAX(CASE WHEN sub.subject_code = 'CS303' THEN g.grade END) AS act_cs303_grade,
        MAX(CASE WHEN sub.subject_code = 'CS304' THEN g.grade END) AS act_cs304_grade,
        MAX(CASE WHEN sub.subject_code = 'CS305' THEN g.grade END) AS act_cs305_grade
    FROM GRADES g
    JOIN DIM_STUDENT st  ON st.student_key  = g.student_key
    JOIN DIM_SUBJECT sub ON sub.subject_key = g.subject_key
    GROUP BY st.student_id
),
comparison AS (
    SELECT
        h.student_id,
        h.full_name,
        h.class_code,
        h.expected_overall_grade,
        sr.overall_grade                 AS actual_overall_grade,
        h.expected_pass_status,
        sr.overall_pass_status           AS actual_pass_status,
        h.expected_class_rank,
        sr.class_rank                    AS actual_class_rank,
        h.total_valid_marks              AS expected_total_marks,
        sr.total_valid_marks             AS actual_total_marks,
        h.avg_valid_marks                AS expected_avg_marks,
        sr.avg_valid_marks               AS actual_avg_marks,
        h.attendance_pct                 AS expected_att_pct,
        sr.overall_attendance_pct        AS actual_att_pct,
        h.low_attendance_flag            AS expected_low_att_flag,
        sr.low_attendance_flag           AS actual_low_att_flag,
        CASE
            WHEN sr.student_key IS NULL THEN 'MISMATCH'
            WHEN sr.overall_grade          = h.expected_overall_grade
             AND sr.overall_pass_status    = h.expected_pass_status
             AND sr.valid_subjects_count   = h.valid_subjects_count
             AND sr.total_valid_marks      = h.total_valid_marks
             AND sr.avg_valid_marks        = h.avg_valid_marks
             AND sr.overall_attendance_pct = h.attendance_pct
             AND sr.low_attendance_flag    = h.low_attendance_flag
             AND (
                    (h.expected_class_rank IS NOT NULL AND sr.class_rank = h.expected_class_rank)
                 OR (h.expected_class_rank IS NULL AND h.expected_pass_status != 'PASS' AND sr.class_rank IS NULL)
                 OR (h.expected_class_rank IS NULL AND h.expected_pass_status = 'PASS' AND sr.class_rank IS NOT NULL)
             )
             AND sg.act_cs301_grade        = h.cs301_grade
             AND sg.act_cs302_grade        = h.cs302_grade
             AND sg.act_cs303_grade        = h.cs303_grade
             AND sg.act_cs304_grade        = h.cs304_grade
             AND sg.act_cs305_grade        = h.cs305_grade
            THEN 'MATCH'
            ELSE 'MISMATCH'
        END AS validation_status
    FROM HANDCHECK_20_REF h
    LEFT JOIN DIM_STUDENT st        ON st.student_id = h.student_id
    LEFT JOIN STUDENT_RESULTS sr    ON sr.student_key = st.student_key
    LEFT JOIN actual_sub_grades sg  ON sg.student_id = h.student_id
)
SELECT
    student_id,
    full_name,
    class_code,
    expected_overall_grade,
    actual_overall_grade,
    expected_pass_status,
    actual_pass_status,
    expected_class_rank,
    actual_class_rank,
    expected_att_pct,
    actual_att_pct,
    validation_status
FROM comparison
ORDER BY student_id;

-- 2. Validation Summary (Expect 20 MATCH, 0 MISMATCH)
WITH actual_sub_grades AS (
    SELECT
        st.student_id,
        MAX(CASE WHEN sub.subject_code = 'CS301' THEN g.grade END) AS act_cs301_grade,
        MAX(CASE WHEN sub.subject_code = 'CS302' THEN g.grade END) AS act_cs302_grade,
        MAX(CASE WHEN sub.subject_code = 'CS303' THEN g.grade END) AS act_cs303_grade,
        MAX(CASE WHEN sub.subject_code = 'CS304' THEN g.grade END) AS act_cs304_grade,
        MAX(CASE WHEN sub.subject_code = 'CS305' THEN g.grade END) AS act_cs305_grade
    FROM GRADES g
    JOIN DIM_STUDENT st  ON st.student_key  = g.student_key
    JOIN DIM_SUBJECT sub ON sub.subject_key = g.subject_key
    GROUP BY st.student_id
)
SELECT
    COUNT(*) AS total_checked,
    COUNT(CASE
        WHEN sr.overall_grade          = h.expected_overall_grade
         AND sr.overall_pass_status    = h.expected_pass_status
         AND sr.valid_subjects_count   = h.valid_subjects_count
         AND sr.total_valid_marks      = h.total_valid_marks
         AND sr.avg_valid_marks        = h.avg_valid_marks
         AND sr.overall_attendance_pct = h.attendance_pct
         AND sr.low_attendance_flag    = h.low_attendance_flag
         AND (
                (h.expected_class_rank IS NOT NULL AND sr.class_rank = h.expected_class_rank)
             OR (h.expected_class_rank IS NULL AND h.expected_pass_status != 'PASS' AND sr.class_rank IS NULL)
             OR (h.expected_class_rank IS NULL AND h.expected_pass_status = 'PASS' AND sr.class_rank IS NOT NULL)
         )
         AND sg.act_cs301_grade        = h.cs301_grade
         AND sg.act_cs302_grade        = h.cs302_grade
         AND sg.act_cs303_grade        = h.cs303_grade
         AND sg.act_cs304_grade        = h.cs304_grade
         AND sg.act_cs305_grade        = h.cs305_grade
        THEN 1 END) AS match_count,
    COUNT(*) - COUNT(CASE
        WHEN sr.overall_grade          = h.expected_overall_grade
         AND sr.overall_pass_status    = h.expected_pass_status
         AND sr.valid_subjects_count   = h.valid_subjects_count
         AND sr.total_valid_marks      = h.total_valid_marks
         AND sr.avg_valid_marks        = h.avg_valid_marks
         AND sr.overall_attendance_pct = h.attendance_pct
         AND sr.low_attendance_flag    = h.low_attendance_flag
         AND (
                (h.expected_class_rank IS NOT NULL AND sr.class_rank = h.expected_class_rank)
             OR (h.expected_class_rank IS NULL AND h.expected_pass_status != 'PASS' AND sr.class_rank IS NULL)
             OR (h.expected_class_rank IS NULL AND h.expected_pass_status = 'PASS' AND sr.class_rank IS NOT NULL)
         )
         AND sg.act_cs301_grade        = h.cs301_grade
         AND sg.act_cs302_grade        = h.cs302_grade
         AND sg.act_cs303_grade        = h.cs303_grade
         AND sg.act_cs304_grade        = h.cs304_grade
         AND sg.act_cs305_grade        = h.cs305_grade
        THEN 1 END) AS mismatch_count
FROM HANDCHECK_20_REF h
LEFT JOIN DIM_STUDENT st       ON st.student_id = h.student_id
LEFT JOIN STUDENT_RESULTS sr   ON sr.student_key = st.student_key
LEFT JOIN actual_sub_grades sg ON sg.student_id = h.student_id;

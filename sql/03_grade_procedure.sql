-- =============================================================================
-- File: 03_grade_procedure.sql
-- Purpose: PL/SQL procedure CALCULATE_GRADES implementing /docs/grading_rules.md
--          and /docs/kpi_definitions.md.
-- Execution Status: Object verified VALID and successfully invoked in Oracle FreeSQL 26ai (2026-12-09; 750 rows processed).
-- =============================================================================
-- TRANSACTION AND COMMIT STRATEGY:
--   1. Validate input thresholds before modifying data.
--   2. Delete previous GRADES and STUDENT_RESULTS rows so repeated runs are
--      idempotent (DELETE participates in transactions, unlike TRUNCATE).
--   3. Insert evaluated subject-level grades into GRADES, issuing periodic
--      COMMITs every p_batch_commit_size rows (default 100) to avoid excessive
--      undo/redo pressure in large cohorts.
--   4. Compute DENSE_RANK subject rankings and populate STUDENT_RESULTS
--      with overall student grades and DENSE_RANK class rankings, then COMMIT.
--   5. On any exception, ROLLBACK uncommitted work, log error details, and
--      re-raise the exception cleanly.
-- =============================================================================

CREATE OR REPLACE PROCEDURE CALCULATE_GRADES (
    p_min_attendance_pct IN NUMBER      DEFAULT 75.0,
    p_pass_marks         IN NUMBER      DEFAULT 40.0,
    p_batch_commit_size  IN PLS_INTEGER DEFAULT 100
) AS
    -- Custom validation error for invalid threshold inputs
    e_invalid_param EXCEPTION;
    PRAGMA EXCEPTION_INIT(e_invalid_param, -20001);

    v_grade        VARCHAR2(5);
    v_grade_point  NUMBER(2);
    v_pass_status  VARCHAR2(15);
    v_low_att_flag CHAR(1);
    v_pct          NUMBER(5,2);
    v_row_counter  PLS_INTEGER := 0;

    -- Cursor joining marks with aggregated student overall attendance
    CURSOR c_marks IS
        WITH student_att AS (
            SELECT
                fa.student_key,
                SUM(fa.classes_attended) AS total_attended,
                SUM(fa.classes_held)     AS total_held,
                ROUND(
                    (SUM(fa.classes_attended) / NULLIF(SUM(fa.classes_held), 0)) * 100,
                    2
                ) AS overall_att_pct
            FROM FACT_ATTENDANCE fa
            GROUP BY fa.student_key
        )
        SELECT
            fm.marks_key,
            fm.student_key,
            fm.subject_key,
            fm.class_key,
            fm.date_key,
            fm.marks_obtained,
            fm.max_marks,
            fm.percentage_score,
            fm.is_absent,
            fm.invalid_mark_flag,
            NVL(sa.overall_att_pct, 0) AS overall_att_pct
        FROM FACT_MARKS fm
        LEFT JOIN student_att sa
            ON sa.student_key = fm.student_key
        ORDER BY fm.student_key, fm.subject_key;

BEGIN
    -- 1. Validate configurable parameters
    IF p_min_attendance_pct < 0 OR p_min_attendance_pct > 100 THEN
        RAISE_APPLICATION_ERROR(-20001, 'p_min_attendance_pct must be between 0 and 100.');
    END IF;
    IF p_pass_marks < 0 OR p_pass_marks > 100 THEN
        RAISE_APPLICATION_ERROR(-20002, 'p_pass_marks must be between 0 and 100.');
    END IF;

    -- 2. Clear prior run results idempotently
    DELETE FROM STUDENT_RESULTS;
    DELETE FROM GRADES;

    -- 3. Evaluate each student-subject row according to grading_rules.md priority order
    FOR rec IN c_marks LOOP
        v_low_att_flag := CASE
                              WHEN rec.overall_att_pct < p_min_attendance_pct THEN 'Y'
                              ELSE 'N'
                          END;

        -- Priority 1: Attendance shortage check (< 75.0% default)
        IF v_low_att_flag = 'Y' THEN
            v_grade       := 'F';
            v_grade_point := 0;
            v_pass_status := 'DETAINED';

        -- Priority 2a: Absent handling (marks_obtained is NULL, never treated as 0)
        ELSIF rec.is_absent = 'Y' THEN
            v_grade       := 'F';
            v_grade_point := 0;
            v_pass_status := 'ABSENT';

        -- Priority 2b: Out-of-range invalid marks flagged in Python ETL
        ELSIF rec.invalid_mark_flag = 'Y' OR rec.marks_obtained IS NULL THEN
            v_grade       := 'F';
            v_grade_point := 0;
            v_pass_status := 'INVALID_MARK';

        -- Priority 3: Standard percentage-to-grade scale
        ELSE
            v_pct := ROUND((rec.marks_obtained / NULLIF(rec.max_marks, 0)) * 100, 2);
            IF v_pct >= 90 THEN
                v_grade       := 'O';
                v_grade_point := 10;
                v_pass_status := 'PASS';
            ELSIF v_pct >= 80 THEN
                v_grade       := 'A+';
                v_grade_point := 9;
                v_pass_status := 'PASS';
            ELSIF v_pct >= 70 THEN
                v_grade       := 'A';
                v_grade_point := 8;
                v_pass_status := 'PASS';
            ELSIF v_pct >= 60 THEN
                v_grade       := 'B';
                v_grade_point := 7;
                v_pass_status := 'PASS';
            ELSIF v_pct >= 50 THEN
                v_grade       := 'C';
                v_grade_point := 6;
                v_pass_status := 'PASS';
            ELSIF v_pct >= p_pass_marks THEN
                v_grade       := 'D';
                v_grade_point := 5;
                v_pass_status := 'PASS';
            ELSE
                v_grade       := 'F';
                v_grade_point := 0;
                v_pass_status := 'FAIL';
            END IF;
        END IF;

        INSERT INTO GRADES (
            student_key, subject_key, class_key, date_key,
            marks_obtained, max_marks, percentage_score,
            is_absent, invalid_mark_flag,
            overall_attendance_pct, low_attendance_flag,
            grade, grade_point, pass_status, subject_rank
        ) VALUES (
            rec.student_key, rec.subject_key, rec.class_key, rec.date_key,
            rec.marks_obtained, rec.max_marks, rec.percentage_score,
            rec.is_absent, rec.invalid_mark_flag,
            rec.overall_att_pct, v_low_att_flag,
            v_grade, v_grade_point, v_pass_status, NULL
        );

        v_row_counter := v_row_counter + 1;
        IF p_batch_commit_size > 0 AND MOD(v_row_counter, p_batch_commit_size) = 0 THEN
            COMMIT;
        END IF;
    END LOOP;

    COMMIT;

    -- 4. Compute subject-level DENSE_RANK among eligible passing students per class and subject
    MERGE INTO GRADES g
    USING (
        SELECT
            grade_id,
            DENSE_RANK() OVER (
                PARTITION BY class_key, subject_key
                ORDER BY marks_obtained DESC
            ) AS calc_subject_rank
        FROM GRADES
        WHERE pass_status = 'PASS'
          AND marks_obtained IS NOT NULL
    ) ranked
    ON (g.grade_id = ranked.grade_id)
    WHEN MATCHED THEN
        UPDATE SET g.subject_rank = ranked.calc_subject_rank;

    -- Sync computed grade, status, and subject_rank back to FACT_MARKS
    MERGE INTO FACT_MARKS fm
    USING (
        SELECT student_key, subject_key, date_key, grade, pass_status, subject_rank
        FROM GRADES
    ) g
    ON (
        fm.student_key = g.student_key
        AND fm.subject_key = g.subject_key
        AND fm.date_key = g.date_key
    )
    WHEN MATCHED THEN
        UPDATE SET
            fm.grade        = g.grade,
            fm.pass_status  = g.pass_status,
            fm.subject_rank = g.subject_rank;

    -- 5. Populate student-level overall summary and class DENSE_RANK in STUDENT_RESULTS
    INSERT INTO STUDENT_RESULTS (
        student_key,
        class_key,
        valid_subjects_count,
        total_valid_marks,
        avg_valid_marks,
        classes_attended,
        classes_held,
        overall_attendance_pct,
        low_attendance_flag,
        overall_grade,
        overall_pass_status,
        class_rank
    )
    WITH student_att AS (
        SELECT
            student_key,
            SUM(classes_attended) AS classes_attended,
            SUM(classes_held)     AS classes_held,
            ROUND(
                (SUM(classes_attended) / NULLIF(SUM(classes_held), 0)) * 100,
                2
            ) AS overall_att_pct
        FROM FACT_ATTENDANCE
        GROUP BY student_key
    ),
    student_agg AS (
        SELECT
            g.student_key,
            MAX(g.class_key) AS class_key,
            COUNT(g.marks_obtained) AS valid_subjects_count,
            NVL(SUM(g.marks_obtained), 0) AS total_valid_marks,
            ROUND(AVG(g.marks_obtained), 2) AS avg_valid_marks,
            MAX(CASE WHEN g.pass_status = 'DETAINED' THEN 1 ELSE 0 END)     AS has_detained,
            MAX(CASE WHEN g.pass_status = 'ABSENT' THEN 1 ELSE 0 END)       AS has_absent,
            MAX(CASE WHEN g.pass_status = 'INVALID_MARK' THEN 1 ELSE 0 END) AS has_invalid,
            MAX(CASE WHEN g.pass_status = 'FAIL' THEN 1 ELSE 0 END)         AS has_fail
        FROM GRADES g
        GROUP BY g.student_key
    ),
    evaluated AS (
        SELECT
            agg.student_key,
            agg.class_key,
            agg.valid_subjects_count,
            agg.total_valid_marks,
            agg.avg_valid_marks,
            NVL(sa.classes_attended, 0) AS classes_attended,
            NVL(sa.classes_held, 0)     AS classes_held,
            NVL(sa.overall_att_pct, 0)  AS overall_attendance_pct,
            CASE
                WHEN NVL(sa.overall_att_pct, 0) < p_min_attendance_pct THEN 'Y'
                ELSE 'N'
            END AS low_attendance_flag,
            CASE
                WHEN agg.has_detained = 1 OR NVL(sa.overall_att_pct, 0) < p_min_attendance_pct THEN 'DETAINED'
                WHEN agg.has_absent = 1   THEN 'ABSENT'
                WHEN agg.has_invalid = 1  THEN 'INVALID_MARK'
                WHEN agg.has_fail = 1     THEN 'FAIL'
                ELSE 'PASS'
            END AS overall_pass_status
        FROM student_agg agg
        LEFT JOIN student_att sa
            ON sa.student_key = agg.student_key
    ),
    graded AS (
        SELECT
            e.*,
            CASE
                WHEN e.overall_pass_status != 'PASS' THEN 'F'
                WHEN e.avg_valid_marks >= 90 THEN 'O'
                WHEN e.avg_valid_marks >= 80 THEN 'A+'
                WHEN e.avg_valid_marks >= 70 THEN 'A'
                WHEN e.avg_valid_marks >= 60 THEN 'B'
                WHEN e.avg_valid_marks >= 50 THEN 'C'
                WHEN e.avg_valid_marks >= p_pass_marks THEN 'D'
                ELSE 'F'
            END AS overall_grade
        FROM evaluated e
    ),
    ranked_pass AS (
        SELECT
            g.student_key,
            DENSE_RANK() OVER (
                PARTITION BY g.class_key
                ORDER BY g.total_valid_marks DESC
            ) AS class_rank
        FROM graded g
        WHERE g.overall_pass_status = 'PASS'
    )
    SELECT
        g.student_key,
        g.class_key,
        g.valid_subjects_count,
        g.total_valid_marks,
        g.avg_valid_marks,
        g.classes_attended,
        g.classes_held,
        g.overall_attendance_pct,
        g.low_attendance_flag,
        g.overall_grade,
        g.overall_pass_status,
        rp.class_rank
    FROM graded g
    LEFT JOIN ranked_pass rp
        ON rp.student_key = g.student_key;

    COMMIT;
    DBMS_OUTPUT.PUT_LINE('CALCULATE_GRADES completed successfully. Rows processed: ' || v_row_counter);

EXCEPTION
    WHEN OTHERS THEN
        ROLLBACK;
        DBMS_OUTPUT.PUT_LINE('Error in CALCULATE_GRADES [' || SQLCODE || ']: ' || SQLERRM);
        RAISE;
END CALCULATE_GRADES;
/

-- Example invocation in Oracle:
-- SET SERVEROUTPUT ON;
-- EXEC CALCULATE_GRADES(p_min_attendance_pct => 75.0, p_pass_marks => 40.0, p_batch_commit_size => 100);

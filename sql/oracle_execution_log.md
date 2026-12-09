# Oracle FreeSQL Execution Log

**Session date:** 2026-12-09
**Environment:** Oracle FreeSQL worksheet, Oracle Database 26ai, authenticated user schema
**Scope:** Live object, procedure, query, and validation checks. The status below distinguishes the SQL source files executed verbatim from equivalent SQL statements run through the worksheet.

## Live schema and data checks

The project schema was already populated in the authenticated FreeSQL account. The worksheet returned these row counts:

| Object | Rows |
| --- | ---: |
| DIM_CLASS | 3 |
| DIM_DATE | 2 |
| DIM_SUBJECT | 5 |
| DIM_STUDENT | 150 |
| FACT_MARKS | 750 |
| FACT_ATTENDANCE | 750 |
| HANDCHECK_20_REF | 20 |
| GRADES | 750 |
| STUDENT_RESULTS | 150 |

The current checked-in 02_load.sql contains the CHR(38) fix to avoid ampersand substitution prompts. It was not rerun over the already-loaded schema because it would attempt duplicate inserts. The current data was verified in place by table counts, view results, and the hand-check comparison.

## Procedure

The user schema reported CALCULATE_GRADES as a VALID PROCEDURE. The worksheet invocation was:

    BEGIN CALCULATE_GRADES; END;

Observed output:

    CALCULATE_GRADES completed successfully. Rows processed: 750
    PL/SQL procedure successfully completed.

## Analytical query results

Equivalent live SQL statements covering the five analytical query requirements were executed in the worksheet. The full 04_queries.sql source file was not run verbatim.

Class pass rates:

| Class | Students | Passed | Pass rate |
| --- | ---: | ---: | ---: |
| CSE-S3-A | 50 | 35 | 70.00% |
| CSE-S3-B | 50 | 31 | 62.00% |
| CSE-S3-C | 50 | 29 | 58.00% |

The live class-topper result returned STU001 and STU002 tied at 465 in CSE-S3-A, STU051 at 470 in CSE-S3-B, and STU101 at 468 in CSE-S3-C. The low-attendance query returned 14 students. The absent-record query returned 12 records.

Subject summary returned:

| Subject | Enrolled | Valid marks | Absent | Invalid | Average | Pass rate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CS301 | 150 | 145 | 3 | 2 | 60.91 | 84.00% |
| CS302 | 150 | 147 | 2 | 1 | 60.82 | 84.00% |
| CS303 | 150 | 147 | 2 | 1 | 59.83 | 86.00% |
| CS304 | 150 | 146 | 3 | 1 | 58.25 | 80.67% |
| CS305 | 150 | 147 | 2 | 1 | 61.20 | 85.33% |

## Views

All seven live views returned VALID from USER_OBJECTS and returned these row counts:

| View | Rows |
| --- | ---: |
| VW_STUDENT_RESULT | 150 |
| VW_CLASS_SUMMARY | 3 |
| VW_LOW_ATTENDANCE | 14 |
| VW_TOPPERS | 19 |
| VW_SUBJECT_MARKS_DETAIL | 750 |
| VW_ABSENT_STUDENTS | 12 |
| VW_SUBJECT_PERFORMANCE | 5 |

The edited sql/05_views.sql now contains definitions for all seven views. VW_ABSENT_STUDENTS and VW_SUBJECT_PERFORMANCE were present and verified in the live database before their definitions were added to the local source. The updated full script has not been re-run as a whole.

## 20-student Oracle comparison

A worksheet query compared HANDCHECK_20_REF with STUDENT_RESULTS and GRADES. It checked overall grade and pass status, valid subject count, total and average marks, attendance percentage, low-attendance flag, class-rank behavior, and the grades for CS301 through CS305.

Observed summary:

| Total checked | MATCH | MISMATCH |
| ---: | ---: | ---: |
| 20 | 20 | 0 |

This is a live Oracle comparison and is separate from python/validate_grades.py, which also returns 20/20 MATCH locally. The local sql/06_validation.sql file contains the repeatable detailed comparison query; the equivalent comparison was entered and run in FreeSQL, but that file was not run verbatim.

## Source-script execution history

| Source file | Recorded status |
| --- | --- |
| sql/01_ddl.sql | Earlier FreeSQL execution reached final index creation. The current schema objects were subsequently confirmed by live row counts. |
| sql/02_load.sql | Earlier FreeSQL execution reached COMMIT. The later CHR(38) source change was not rerun over the populated schema to avoid duplicate inserts. |
| sql/03_grade_procedure.sql | CALCULATE_GRADES was confirmed VALID and successfully invoked against 750 mark rows. |
| sql/04_queries.sql | Equivalent live analytical statements ran; the file itself was not run verbatim. |
| sql/05_views.sql | Seven corresponding live views were VALID and returned rows. The two definitions recently added to the local source have not been rerun as part of the full script. |
| sql/06_validation.sql | Equivalent full comparison logic returned 20 MATCH and 0 MISMATCH; the file itself was not run verbatim. |

For a fresh Oracle schema, execute the numbered source scripts in order. sql/01_ddl.sql drops existing project tables before recreating them, so do not run it in a schema whose data must be preserved.
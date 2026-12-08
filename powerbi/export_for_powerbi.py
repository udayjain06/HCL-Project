"""
Phase 5: Export View-Equivalent CSVs for Power BI
------------------------------------------------
Reuses the Python grade/rank computation logic from /python/validate_grades.py
and exports view-equivalent CSVs (matching /sql/05_views.sql + supporting
dimension/detail tables) into /powerbi/data for rapid Power BI Desktop import.
"""

from pathlib import Path
import sys
import numpy as np
import pandas as pd


# Allow importing calculate_grades_python from /python/validate_grades.py
PROJECT_ROOT = Path(__file__).resolve().parent.parent
PYTHON_DIR = PROJECT_ROOT / "python"
if str(PYTHON_DIR) not in sys.path:
    sys.path.insert(0, str(PYTHON_DIR))

from validate_grades import calculate_grades_python, MIN_ATTENDANCE_PCT, PASS_MARKS  # noqa: E402


CLEAN_DIR = PROJECT_ROOT / "data" / "clean"
PBI_DATA_DIR = PROJECT_ROOT / "powerbi" / "data"
PBI_DATA_DIR.mkdir(parents=True, exist_ok=True)


def export_powerbi_datasets(
    min_attendance_pct: float = MIN_ATTENDANCE_PCT,
    pass_marks: float = PASS_MARKS,
) -> dict[str, int]:
    """Generate and export all Power BI CSV datasets into /powerbi/data."""
    students = pd.read_csv(CLEAN_DIR / "students.csv")
    subjects = pd.read_csv(CLEAN_DIR / "subjects.csv")
    marks = pd.read_csv(CLEAN_DIR / "marks.csv")
    attendance = pd.read_csv(CLEAN_DIR / "attendance.csv")

    grades_df, sr_df = calculate_grades_python(
        students,
        marks,
        attendance,
        min_attendance_pct=min_attendance_pct,
        pass_marks=pass_marks,
    )

    # -------------------------------------------------------------------------
    # 1. Dimension Tables (for clean Star Schema slicers in Power BI)
    # -------------------------------------------------------------------------
    dim_class = (
        students[["class_code", "department", "semester", "section", "academic_year"]]
        .drop_duplicates()
        .sort_values("class_code")
        .reset_index(drop=True)
    )
    dim_subject = subjects.sort_values("subject_code").reset_index(drop=True)
    dim_attendance_flag = pd.DataFrame({"low_attendance_flag": ["N", "Y"]})
    dim_grade = pd.DataFrame(
        {
            "grade": ["O", "A+", "A", "B", "C", "D", "F"],
            "grade_point": [10, 9, 8, 7, 6, 5, 0],
        }
    )

    # -------------------------------------------------------------------------
    # 2. VW_STUDENT_RESULT Equivalent (150 rows: student-level consolidated view)
    # -------------------------------------------------------------------------
    sub_counts = (
        grades_df.assign(
            passed_subjects=lambda d: (d["pass_status"] == "PASS").astype(int),
            failed_subjects=lambda d: (d["pass_status"] == "FAIL").astype(int),
            absent_subjects=lambda d: (d["pass_status"] == "ABSENT").astype(int),
            detained_subjects=lambda d: (d["pass_status"] == "DETAINED").astype(int),
            invalid_subjects=lambda d: (d["pass_status"] == "INVALID_MARK").astype(int),
        )
        .groupby("student_id", as_index=False)[
            [
                "passed_subjects",
                "failed_subjects",
                "absent_subjects",
                "detained_subjects",
                "invalid_subjects",
            ]
        ]
        .sum()
    )

    vw_student_result = (
        sr_df.merge(
            students[["student_id", "gender", "email"]],
            on="student_id",
            how="left",
        )
        .merge(dim_class, on="class_code", how="left")
        .merge(sub_counts, on="student_id", how="left")
    )
    vw_student_result["class_rank"] = vw_student_result["class_rank"].astype("Int64")

    sr_cols = [
        "student_id", "roll_no", "full_name", "gender", "email",
        "class_code", "department", "semester", "section", "academic_year",
        "valid_subjects_count", "total_valid_marks", "avg_valid_marks",
        "classes_attended", "classes_held", "overall_attendance_pct", "low_attendance_flag",
        "overall_grade", "overall_pass_status", "class_rank",
        "passed_subjects", "failed_subjects", "absent_subjects",
        "detained_subjects", "invalid_subjects",
    ]
    vw_student_result = (
        vw_student_result[sr_cols]
        .sort_values(["class_code", "student_id"])
        .reset_index(drop=True)
    )

    # -------------------------------------------------------------------------
    # 3. VW_CLASS_SUMMARY Equivalent (3 rows: class KPI summary)
    # -------------------------------------------------------------------------
    vw_class_summary = (
        vw_student_result.groupby(
            ["class_code", "department", "semester", "section", "academic_year"],
            as_index=False,
        )
        .agg(
            total_students=("student_id", "count"),
            passed_students=("overall_grade", lambda s: int((s != "F").sum())),
            scored_fail_students=("overall_pass_status", lambda s: int((s == "FAIL").sum())),
            absent_students=("overall_pass_status", lambda s: int((s == "ABSENT").sum())),
            detained_students=("overall_pass_status", lambda s: int((s == "DETAINED").sum())),
            invalid_mark_students=("overall_pass_status", lambda s: int((s == "INVALID_MARK").sum())),
            avg_class_marks=("avg_valid_marks", lambda s: round(float(s.mean()), 2)),
            avg_attendance_pct=("overall_attendance_pct", lambda s: round(float(s.mean()), 2)),
            low_attendance_count=("low_attendance_flag", lambda s: int((s == "Y").sum())),
        )
    )
    vw_class_summary["pass_rate_pct"] = np.round(
        (vw_class_summary["passed_students"] / vw_class_summary["total_students"]) * 100.0,
        2,
    )
    vw_class_summary = vw_class_summary[
        [
            "class_code", "department", "semester", "section", "academic_year",
            "total_students", "passed_students", "scored_fail_students",
            "absent_students", "detained_students", "invalid_mark_students",
            "pass_rate_pct", "avg_class_marks", "avg_attendance_pct", "low_attendance_count",
        ]
    ].sort_values("class_code").reset_index(drop=True)

    # -------------------------------------------------------------------------
    # 4. VW_LOW_ATTENDANCE Equivalent (students below 75% attendance)
    # -------------------------------------------------------------------------
    vw_low_attendance = vw_student_result[vw_student_result["low_attendance_flag"] == "Y"].copy()
    vw_low_attendance["attendance_shortage_pct"] = np.round(
        min_attendance_pct - vw_low_attendance["overall_attendance_pct"],
        2,
    )
    vw_low_attendance = vw_low_attendance.rename(
        columns={"avg_valid_marks": "diagnostic_avg_marks"}
    )[
        [
            "class_code", "department", "semester", "section",
            "student_id", "roll_no", "full_name", "email",
            "low_attendance_flag",
            "classes_attended", "classes_held", "overall_attendance_pct",
            "attendance_shortage_pct", "diagnostic_avg_marks",
            "overall_grade", "overall_pass_status",
        ]
    ].sort_values(["overall_attendance_pct", "student_id"], ascending=[False, True]).reset_index(drop=True)

    # -------------------------------------------------------------------------
    # 5. VW_TOPPERS Equivalent (class toppers + subject toppers, with ties)
    # -------------------------------------------------------------------------
    class_toppers = vw_student_result[vw_student_result["class_rank"] == 1].copy()
    class_toppers["topper_scope"] = "CLASS_TOPPER"
    class_toppers["subject_code"] = "ALL"
    class_toppers["subject_name"] = "Overall (5 Subjects)"
    class_toppers = class_toppers.rename(
        columns={
            "total_valid_marks": "score_value",
            "avg_valid_marks": "percentage_score",
            "overall_grade": "grade",
            "class_rank": "topper_rank",
        }
    )[
        [
            "topper_scope", "class_code", "subject_code", "subject_name",
            "student_id", "roll_no", "full_name", "score_value", "percentage_score",
            "overall_attendance_pct", "low_attendance_flag", "grade", "topper_rank",
        ]
    ]

    subject_detail = (
        grades_df.merge(
            students[["student_id", "roll_no", "full_name", "gender", "section"]],
            on="student_id",
            how="left",
        )
        .merge(
            subjects[["subject_code", "subject_name", "credits", "pass_marks"]],
            on="subject_code",
            how="left",
        )
        .merge(
            attendance[["student_id", "subject_code", "classes_held", "classes_attended", "attendance_pct"]]
            .rename(columns={"attendance_pct": "subject_attendance_pct"}),
            on=["student_id", "subject_code"],
            how="left",
        )
        .rename(columns={"total_marks": "marks_obtained", "absent_flag": "is_absent"})
    )
    subject_detail["subject_rank"] = subject_detail["subject_rank"].astype("Int64")

    sub_toppers = subject_detail[subject_detail["subject_rank"] == 1].copy()
    sub_toppers["topper_scope"] = "SUBJECT_TOPPER"
    sub_toppers = sub_toppers.rename(
        columns={"marks_obtained": "score_value", "subject_rank": "topper_rank"}
    )[
        [
            "topper_scope", "class_code", "subject_code", "subject_name",
            "student_id", "roll_no", "full_name", "score_value", "percentage_score",
            "overall_attendance_pct", "low_attendance_flag", "grade", "topper_rank",
        ]
    ]

    vw_toppers = (
        pd.concat([class_toppers, sub_toppers], ignore_index=True)
        .sort_values(["topper_scope", "class_code", "subject_code", "student_id"])
        .reset_index(drop=True)
    )

    # -------------------------------------------------------------------------
    # 6. VW_SUBJECT_MARKS_DETAIL (750 rows: subject-grain marks & attendance)
    # -------------------------------------------------------------------------
    detail_cols = [
        "student_id", "roll_no", "full_name", "gender", "class_code", "section",
        "subject_code", "subject_name", "credits", "exam_date",
        "internal_marks", "external_marks", "marks_obtained", "max_marks",
        "pass_marks", "percentage_score", "is_absent", "invalid_mark_flag",
        "classes_held", "classes_attended", "subject_attendance_pct",
        "overall_attendance_pct", "low_attendance_flag",
        "grade", "grade_point", "pass_status", "subject_rank",
    ]
    vw_subject_marks_detail = (
        subject_detail[detail_cols]
        .sort_values(["student_id", "subject_code"])
        .reset_index(drop=True)
    )

    # Export all files cleanly to /powerbi/data
    exports = {
        "dim_class.csv": dim_class,
        "dim_subject.csv": dim_subject,
        "dim_attendance_flag.csv": dim_attendance_flag,
        "dim_grade.csv": dim_grade,
        "vw_student_result.csv": vw_student_result,
        "vw_class_summary.csv": vw_class_summary,
        "vw_low_attendance.csv": vw_low_attendance,
        "vw_toppers.csv": vw_toppers,
        "vw_subject_marks_detail.csv": vw_subject_marks_detail,
    }

    counts = {}
    for fname, df_out in exports.items():
        df_out.to_csv(PBI_DATA_DIR / fname, index=False)
        counts[fname] = len(df_out)

    print("=== Phase 5 Power BI Export Summary ===")
    for fname, row_cnt in counts.items():
        print(f"  {fname:<28}: {row_cnt} rows")
    return counts


if __name__ == "__main__":
    export_powerbi_datasets()

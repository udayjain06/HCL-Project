"""
Phase 6: Data-Quality Audit & Academic Insights Calculator
----------------------------------------------------------
Computes all quantitative data-quality statistics and academic/attendance
insights directly from /data/clean/*.csv, /data/raw/*.csv, and /reports/dq_log.csv.
Reuses calculate_grades_python from /python/validate_grades.py so grade,
detention, and DENSE_RANK logic remains 100% consistent across the project.
"""

from pathlib import Path
import sys
import numpy as np
import pandas as pd


# Avoid cluttering /python with __pycache__ when importing sibling helper
sys.dont_write_bytecode = True

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PYTHON_DIR = PROJECT_ROOT / "python"
if str(PYTHON_DIR) not in sys.path:
    sys.path.insert(0, str(PYTHON_DIR))

from validate_grades import calculate_grades_python, MIN_ATTENDANCE_PCT, PASS_MARKS  # noqa: E402


RAW_DIR = PROJECT_ROOT / "data" / "raw"
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"
REPORTS_DIR = PROJECT_ROOT / "reports"


def print_section(title: str) -> None:
    """Print a clean section banner."""
    print(f"\n{'=' * 72}\n{title}\n{'=' * 72}")


def main() -> None:
    # Load raw, clean, and DQ log datasets
    students_raw = pd.read_csv(RAW_DIR / "students.csv", dtype=str, keep_default_na=False)
    subjects_raw = pd.read_csv(RAW_DIR / "subjects.csv", dtype=str, keep_default_na=False)
    marks_raw = pd.read_csv(RAW_DIR / "marks_raw.csv", dtype=str, keep_default_na=False)
    att_raw = pd.read_csv(RAW_DIR / "attendance_raw.csv", dtype=str, keep_default_na=False)

    students = pd.read_csv(CLEAN_DIR / "students.csv")
    subjects = pd.read_csv(CLEAN_DIR / "subjects.csv")
    marks = pd.read_csv(CLEAN_DIR / "marks.csv")
    attendance = pd.read_csv(CLEAN_DIR / "attendance.csv")
    merged = pd.read_csv(CLEAN_DIR / "merged_student_performance.csv")
    dq_log = pd.read_csv(REPORTS_DIR / "dq_log.csv")

    grades_df, sr_df = calculate_grades_python(
        students, marks, attendance, min_attendance_pct=MIN_ATTENDANCE_PCT, pass_marks=PASS_MARKS
    )

    # -------------------------------------------------------------------------
    # SECTION 1: Data-Quality Summary (Raw vs Clean + /reports/dq_log.csv)
    # -------------------------------------------------------------------------
    print_section("1. DATA QUALITY AUDIT METRICS")
    print(f"Raw row counts   -> students: {len(students_raw)}, subjects: {len(subjects_raw)}, marks_raw: {len(marks_raw)}, attendance_raw: {len(att_raw)}")
    print(f"Clean row counts -> students: {len(students)}, subjects: {len(subjects)}, marks: {len(marks)}, attendance: {len(attendance)}, merged: {len(merged)}")
    print(f"DQ log entries   -> {len(dq_log)} issue categories, total issue instances logged: {int(dq_log['count'].sum())}")
    print("\nDQ Log Breakdown:")
    print(dq_log[["dataset", "issue_type", "count", "action_taken"]].to_string(index=False))

    valid_marks_cnt = int(marks["total_marks"].notna().sum())
    absent_cnt = int((marks["absent_flag"] == "Y").sum())
    invalid_cnt = int((marks["invalid_mark_flag"] == "Y").sum())
    print(f"\nClean marks breakdown (750 rows): valid={valid_marks_cnt}, absent(NULL)={absent_cnt}, invalid_out_of_range(NULL)={invalid_cnt}")
    print(f"Distinct students affected -> absent: {marks.loc[marks['absent_flag']=='Y', 'student_id'].nunique()}, invalid_mark: {marks.loc[marks['invalid_mark_flag']=='Y', 'student_id'].nunique()} ({round(marks.loc[marks['invalid_mark_flag']=='Y', 'student_id'].nunique()/len(students)*100, 2):.2f}%)")

    # -------------------------------------------------------------------------
    # SECTION 2: Overall & Class-wise Pass Rate + Status Breakdown
    # -------------------------------------------------------------------------
    print_section("2. OVERALL & CLASS-WISE PASS RATE")
    total_stu = len(sr_df)
    passed_stu = int((sr_df["overall_grade"] != "F").sum())
    overall_pass_rate = round((passed_stu / total_stu) * 100.0, 2)
    print(f"Overall Pass Rate: {passed_stu}/{total_stu} = {overall_pass_rate:.2f}%")
    print("Overall pass_status counts:", sr_df["overall_pass_status"].value_counts().to_dict())

    class_stats = (
        sr_df.groupby("class_code", as_index=False)
        .agg(
            total_students=("student_id", "count"),
            passed=("overall_grade", lambda s: int((s != "F").sum())),
            scored_fail=("overall_pass_status", lambda s: int((s == "FAIL").sum())),
            detained=("overall_pass_status", lambda s: int((s == "DETAINED").sum())),
            absent=("overall_pass_status", lambda s: int((s == "ABSENT").sum())),
            invalid_mark=("overall_pass_status", lambda s: int((s == "INVALID_MARK").sum())),
            avg_marks=("avg_valid_marks", lambda s: round(float(s.mean()), 2)),
            avg_att_pct=("overall_attendance_pct", lambda s: round(float(s.mean()), 2)),
        )
    )
    class_stats["pass_rate_pct"] = np.round(class_stats["passed"] / class_stats["total_students"] * 100.0, 2)
    print("\nClass Summary:")
    print(class_stats.to_string(index=False))

    # -------------------------------------------------------------------------
    # SECTION 3: Subject-wise Performance & Weakest Subject
    # -------------------------------------------------------------------------
    print_section("3. SUBJECT-WISE PERFORMANCE & WEAKEST SUBJECT")
    sub_stats = (
        grades_df.merge(subjects[["subject_code", "subject_name"]], on="subject_code", how="left")
        .groupby(["subject_code", "subject_name"], as_index=False)
        .agg(
            total_records=("student_id", "count"),
            valid_scored=("total_marks", "count"),
            absent_cnt=("absent_flag", lambda s: int((s == "Y").sum())),
            invalid_cnt=("invalid_mark_flag", lambda s: int((s == "Y").sum())),
            passed_cnt=("grade", lambda s: int((s != "F").sum())),
            avg_marks=("total_marks", lambda s: round(float(s.mean()), 2)),
            median_marks=("total_marks", lambda s: round(float(s.median()), 2)),
            std_marks=("total_marks", lambda s: round(float(s.std(ddof=1)), 2)),
            min_valid=("total_marks", "min"),
            max_valid=("total_marks", "max"),
        )
    )
    sub_stats["pass_rate_pct"] = np.round(sub_stats["passed_cnt"] / sub_stats["total_records"] * 100.0, 2)
    sub_stats = sub_stats.sort_values("avg_marks", ascending=True)
    print(sub_stats.to_string(index=False))

    weakest_by_avg = sub_stats.iloc[0]
    weakest_by_pass = sub_stats.sort_values("pass_rate_pct", ascending=True).iloc[0]
    strongest_by_avg = sub_stats.sort_values("avg_marks", ascending=False).iloc[0]
    print(f"\nWeakest subject by Avg Marks : {weakest_by_avg['subject_code']} ({weakest_by_avg['subject_name']}) = {weakest_by_avg['avg_marks']:.2f} (trails strongest by {round(float(strongest_by_avg['avg_marks'] - weakest_by_avg['avg_marks']), 2):.2f})")
    best_pass_sub = sub_stats.sort_values("pass_rate_pct", ascending=False).iloc[0]
    print(f"Weakest subject by Pass Rate : {weakest_by_pass['subject_code']} ({weakest_by_pass['subject_name']}) = {weakest_by_pass['pass_rate_pct']:.2f}% (trails {best_pass_sub['subject_code']} {best_pass_sub['pass_rate_pct']:.2f}% by {round(float(best_pass_sub['pass_rate_pct'] - weakest_by_pass['pass_rate_pct']), 2):.2f} pp)")
    print(f"Strongest subject by Avg     : {strongest_by_avg['subject_code']} ({strongest_by_avg['subject_name']}) = {strongest_by_avg['avg_marks']:.2f}")

    # -------------------------------------------------------------------------
    # SECTION 4: Toppers & Rank Ties (DENSE_RANK)
    # -------------------------------------------------------------------------
    print_section("4. CLASS TOPPERS & RANK TIES (DENSE_RANK)")
    toppers = sr_df[sr_df["class_rank"] == 1][
        ["class_code", "student_id", "full_name", "total_valid_marks", "avg_valid_marks", "overall_attendance_pct", "overall_grade", "class_rank"]
    ].sort_values(["class_code", "student_id"])
    print("Class Toppers (Rank = 1):")
    print(toppers.to_string(index=False))

    print("\nTop 4 DENSE_RANK Positions per Class:")
    top4 = sr_df[sr_df["class_rank"] <= 4][
        ["class_code", "class_rank", "student_id", "full_name", "total_valid_marks", "overall_grade"]
    ].sort_values(["class_code", "class_rank", "student_id"])
    print(top4.to_string(index=False))

    # -------------------------------------------------------------------------
    # SECTION 5: Low-Attendance Impact & Counterfactual Academic Qualification
    # -------------------------------------------------------------------------
    print_section("5. LOW ATTENDANCE (< 75.0%) & DETENTION IMPACT")
    low_att = sr_df[sr_df["low_attendance_flag"] == "Y"].copy()
    low_att_pct_cohort = round((len(low_att) / len(sr_df)) * 100.0, 2)
    cohort_att_pct = round((attendance["classes_attended"].sum() / attendance["classes_held"].sum()) * 100.0, 2)

    # Check how many detained students actually scored >= 40 in all 5 subjects
    detained_ids = set(low_att["student_id"])
    detained_marks = grades_df[grades_df["student_id"].isin(detained_ids)]
    detained_academically_passing = (
        detained_marks.groupby("student_id")
        .agg(
            valid_subs=("total_marks", "count"),
            all_ge_40=("total_marks", lambda s: bool((s >= PASS_MARKS).all()) and s.notna().all()),
        )
    )
    would_pass_count = int((detained_academically_passing["all_ge_40"] & (detained_academically_passing["valid_subs"] == 5)).sum())
    would_pass_pct = round((would_pass_count / len(low_att)) * 100.0, 2)

    print(f"Overall Cohort Attendance % : {cohort_att_pct:.2f}% ({int(attendance['classes_attended'].sum())}/{int(attendance['classes_held'].sum())} classes)")
    print(f"Students < 75.0% Attendance : {len(low_att)}/{len(sr_df)} ({low_att_pct_cohort:.2f}%)")
    print(f"Detained students who scored >= 40 in all 5 subjects: {would_pass_count}/{len(low_att)} ({would_pass_pct:.2f}%)")
    print(f"Borderline cases: STU011 & STU061 at 75.00% (PASS/Eligible); STU012 & STU062 at 74.90% (DETAINED)")

    # -------------------------------------------------------------------------
    # SECTION 6: Attendance vs Marks Correlation
    # -------------------------------------------------------------------------
    print_section("6. ATTENDANCE VS MARKS CORRELATION")
    pearson_all = round(float(sr_df["overall_attendance_pct"].corr(sr_df["avg_valid_marks"], method="pearson")), 4)
    spearman_all = round(float(sr_df["overall_attendance_pct"].corr(sr_df["avg_valid_marks"], method="spearman")), 4)

    elig_df = sr_df[sr_df["low_attendance_flag"] == "N"]
    pearson_elig = round(float(elig_df["overall_attendance_pct"].corr(elig_df["avg_valid_marks"], method="pearson")), 4)

    avg_marks_ge75 = round(float(sr_df.loc[sr_df["low_attendance_flag"] == "N", "avg_valid_marks"].mean()), 2)
    avg_marks_lt75 = round(float(sr_df.loc[sr_df["low_attendance_flag"] == "Y", "avg_valid_marks"].mean()), 2)

    print(f"Pearson r (all 150 students)       : {pearson_all:.4f}")
    print(f"Spearman rho (all 150 students)    : {spearman_all:.4f}")
    print(f"Pearson r (>=75% eligible, n={len(elig_df)}) : {pearson_elig:.4f}")
    print(f"Mean avg_valid_marks (>=75% att)   : {avg_marks_ge75:.2f}")
    print(f"Mean avg_valid_marks (<75% att)    : {avg_marks_lt75:.2f}")

    # -------------------------------------------------------------------------
    # SECTION 7: Absent Marks (NULL vs Zero-Imputation Comparison)
    # -------------------------------------------------------------------------
    print_section("7. ABSENTEEISM & NULL VS ZERO-IMPUTATION IMPACT")
    cohort_avg_null_excl = round(float(marks["total_marks"].mean()), 2)
    # Hypothetical flawed average if absent marks were treated as 0 (excluding invalid out-of-range)
    non_invalid = marks[marks["invalid_mark_flag"] == "N"].copy()
    hypothetical_zero = np.where(non_invalid["absent_flag"] == "Y", 0.0, non_invalid["total_marks"])
    cohort_avg_zero_imputed = round(float(np.mean(hypothetical_zero)), 2)

    print(f"Total absent exam records   : {absent_cnt} out of {len(marks)} ({round(absent_cnt / len(marks) * 100, 2):.2f}%)")
    print(f"Distinct students absent    : {marks.loc[marks['absent_flag']=='Y', 'student_id'].nunique()}")
    print(f"Cohort Avg Marks (NULL excl): {cohort_avg_null_excl:.2f} (n={valid_marks_cnt})")
    print(f"Cohort Avg if Absent = 0    : {cohort_avg_zero_imputed:.2f} (artificially lower by {round(cohort_avg_null_excl - cohort_avg_zero_imputed, 2):.2f} marks)")
    stu014_valid = sr_df.loc[sr_df["student_id"] == "STU014", "avg_valid_marks"].iloc[0]
    stu014_zero_imp = round(float(sr_df.loc[sr_df["student_id"] == "STU014", "total_valid_marks"].iloc[0]) / 5.0, 2)
    print(f"STU014 Avg (NULL excl vs 0) : {stu014_valid:.2f} (n=4) vs {stu014_zero_imp:.2f} (if CS303 treated as 0; diff = {round(float(stu014_valid - stu014_zero_imp), 2):.2f})")

    # -------------------------------------------------------------------------
    # SECTION 8: Overall & Subject-Level Grade Distribution
    # -------------------------------------------------------------------------
    print_section("8. GRADE DISTRIBUTION (750 SUBJECT RECORDS & 150 STUDENTS)")
    grade_order = ["O", "A+", "A", "B", "C", "D", "F"]
    sub_grade_dist = grades_df["grade"].value_counts().reindex(grade_order, fill_value=0)
    stu_grade_dist = sr_df["overall_grade"].value_counts().reindex(grade_order, fill_value=0)
    dist_df = pd.DataFrame(
        {
            "grade": grade_order,
            "subject_records": sub_grade_dist.values,
            "subject_pct": np.round(sub_grade_dist.values / len(grades_df) * 100.0, 2),
            "student_overall": stu_grade_dist.values,
            "student_pct": np.round(stu_grade_dist.values / len(sr_df) * 100.0, 2),
        }
    )
    print(dist_df.to_string(index=False))
    status_counts = grades_df["pass_status"].value_counts().to_dict()
    total_f = int((grades_df["grade"] == "F").sum())
    print(f"\nSubject-level pass_status breakdown (750 rows): {status_counts}")
    f_shares = {
        k: f"{status_counts.get(k, 0)}/{total_f} ({round((status_counts.get(k, 0) / total_f) * 100.0, 2):.2f}%)"
        for k in ["FAIL", "DETAINED", "ABSENT", "INVALID_MARK"]
    }
    print(f"Root-cause share of all {total_f} subject F grades: {f_shares}")


if __name__ == "__main__":
    main()

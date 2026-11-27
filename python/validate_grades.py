"""
Phase 4: Python Equivalent of PL/SQL CALCULATE_GRADES & Validation Script
--------------------------------------------------------------------------
Replicates the exact logic of /sql/03_grade_procedure.sql, /sql/04_queries.sql,
and /sql/06_validation.sql against the cleaned CSVs in /data/clean and validates
all 20 manually hand-checked students in /data/raw/handcheck_20.csv.
"""

from pathlib import Path
import numpy as np
import pandas as pd


# ---------------------------------------------------------------------------
# 1. Configurable Policy Parameters (matching 03_grade_procedure.sql defaults)
# ---------------------------------------------------------------------------
MIN_ATTENDANCE_PCT = 75.0
PASS_MARKS = 40.0

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"
RAW_DIR = PROJECT_ROOT / "data" / "raw"


# ---------------------------------------------------------------------------
# 2. Grade Mapping Helper (matches /docs/grading_rules.md)
# ---------------------------------------------------------------------------
def map_percentage_to_grade(pct: float, pass_marks: float = PASS_MARKS) -> tuple[str, int, str]:
    """Return (letter_grade, grade_point, pass_status) for a valid percentage score."""
    if pct >= 90.0:
        return ("O", 10, "PASS")
    if pct >= 80.0:
        return ("A+", 9, "PASS")
    if pct >= 70.0:
        return ("A", 8, "PASS")
    if pct >= 60.0:
        return ("B", 7, "PASS")
    if pct >= 50.0:
        return ("C", 6, "PASS")
    if pct >= pass_marks:
        return ("D", 5, "PASS")
    return ("F", 0, "FAIL")


# ---------------------------------------------------------------------------
# 3. Replicate CALCULATE_GRADES PL/SQL Procedure in Python
# ---------------------------------------------------------------------------
def calculate_grades_python(
    students: pd.DataFrame,
    marks: pd.DataFrame,
    attendance: pd.DataFrame,
    min_attendance_pct: float = MIN_ATTENDANCE_PCT,
    pass_marks: float = PASS_MARKS,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Replicates CALCULATE_GRADES:
      - Returns (grades_df [subject grain], student_results_df [student grain]).
    """
    # Compute student-level overall attendance % (matches student_att CTE)
    stu_att = (
        attendance.groupby("student_id", as_index=False)
        .agg(classes_attended=("classes_attended", "sum"), classes_held=("classes_held", "sum"))
    )
    stu_att["overall_attendance_pct"] = np.where(
        stu_att["classes_held"] > 0,
        np.round((stu_att["classes_attended"] / stu_att["classes_held"]) * 100.0, 2),
        0.0,
    )
    stu_att["low_attendance_flag"] = np.where(
        stu_att["overall_attendance_pct"] < min_attendance_pct, "Y", "N"
    )

    m = marks.merge(
        stu_att[["student_id", "overall_attendance_pct", "low_attendance_flag"]],
        on="student_id",
        how="left",
    )

    # Evaluate each student-subject row using the exact PL/SQL priority order
    grades_list = []
    points_list = []
    statuses_list = []

    for _, row in m.iterrows():
        low_att = row["low_attendance_flag"]
        is_abs = row["absent_flag"]
        is_inv = row["invalid_mark_flag"]
        tot = row["total_marks"]
        max_m = float(row["max_marks"])

        if low_att == "Y":
            # Priority 1: Attendance shortage overrides marks -> DETAINED / F
            grades_list.append("F")
            points_list.append(0)
            statuses_list.append("DETAINED")
        elif is_abs == "Y":
            # Priority 2a: Absent attempt -> NULL mark, excluded from average, F / ABSENT
            grades_list.append("F")
            points_list.append(0)
            statuses_list.append("ABSENT")
        elif is_inv == "Y" or pd.isna(tot):
            # Priority 2b: Out-of-range invalid mark -> F / INVALID_MARK
            grades_list.append("F")
            points_list.append(0)
            statuses_list.append("INVALID_MARK")
        else:
            # Priority 3: Standard percentage-to-grade mapping
            pct = round((float(tot) / max_m) * 100.0, 2)
            g, gp, st = map_percentage_to_grade(pct, pass_marks=pass_marks)
            grades_list.append(g)
            points_list.append(gp)
            statuses_list.append(st)

    grades_df = m.copy()
    grades_df["grade"] = grades_list
    grades_df["grade_point"] = points_list
    grades_df["pass_status"] = statuses_list

    # Subject-level DENSE_RANK among eligible passing students per (class_code, subject_code)
    grades_df["subject_rank"] = np.nan
    pass_mask = (grades_df["pass_status"] == "PASS") & grades_df["total_marks"].notna()
    grades_df.loc[pass_mask, "subject_rank"] = (
        grades_df.loc[pass_mask]
        .groupby(["class_code", "subject_code"])["total_marks"]
        .rank(method="dense", ascending=False)
        .astype(int)
    )

    # Aggregate student-level STUDENT_RESULTS
    stu_agg = (
        grades_df.assign(
            has_detained=lambda d: (d["pass_status"] == "DETAINED").astype(int),
            has_absent=lambda d: (d["pass_status"] == "ABSENT").astype(int),
            has_invalid=lambda d: (d["pass_status"] == "INVALID_MARK").astype(int),
            has_fail=lambda d: (d["pass_status"] == "FAIL").astype(int),
        )
        .groupby(["student_id", "class_code"], as_index=False)
        .agg(
            valid_subjects_count=("total_marks", "count"),
            total_valid_marks=("total_marks", "sum"),
            avg_valid_marks=("total_marks", "mean"),
            has_detained=("has_detained", "max"),
            has_absent=("has_absent", "max"),
            has_invalid=("has_invalid", "max"),
            has_fail=("has_fail", "max"),
        )
    )
    stu_agg["avg_valid_marks"] = np.round(stu_agg["avg_valid_marks"], 2)

    sr = stu_agg.merge(stu_att, on="student_id", how="left").merge(
        students[["student_id", "roll_no", "full_name"]], on="student_id", how="left"
    )

    overall_status = []
    overall_grade = []
    for _, r in sr.iterrows():
        if r["has_detained"] == 1 or r["low_attendance_flag"] == "Y":
            overall_status.append("DETAINED")
            overall_grade.append("F")
        elif r["has_absent"] == 1:
            overall_status.append("ABSENT")
            overall_grade.append("F")
        elif r["has_invalid"] == 1:
            overall_status.append("INVALID_MARK")
            overall_grade.append("F")
        elif r["has_fail"] == 1:
            overall_status.append("FAIL")
            overall_grade.append("F")
        else:
            g, _, st = map_percentage_to_grade(float(r["avg_valid_marks"]), pass_marks=pass_marks)
            overall_status.append(st)
            overall_grade.append(g)

    sr["overall_pass_status"] = overall_status
    sr["overall_grade"] = overall_grade

    # Class DENSE_RANK among PASS students only
    sr["class_rank"] = np.nan
    pass_sr = sr["overall_pass_status"] == "PASS"
    sr.loc[pass_sr, "class_rank"] = (
        sr.loc[pass_sr]
        .groupby("class_code")["total_valid_marks"]
        .rank(method="dense", ascending=False)
        .astype(int)
    )

    return grades_df, sr


# ---------------------------------------------------------------------------
# 4. Validate Against handcheck_20.csv & Print Analytical Query Summary
# ---------------------------------------------------------------------------
def main() -> None:
    students = pd.read_csv(CLEAN_DIR / "students.csv")
    marks = pd.read_csv(CLEAN_DIR / "marks.csv")
    attendance = pd.read_csv(CLEAN_DIR / "attendance.csv")
    handcheck = pd.read_csv(RAW_DIR / "handcheck_20.csv", dtype=str, keep_default_na=False)

    grades_df, sr_df = calculate_grades_python(students, marks, attendance)

    # Pivot subject grades for handcheck comparison
    sub_pivot = (
        grades_df.pivot(index="student_id", columns="subject_code", values="grade")
        .reset_index()
        .rename(
            columns={
                "CS301": "act_cs301_grade",
                "CS302": "act_cs302_grade",
                "CS303": "act_cs303_grade",
                "CS304": "act_cs304_grade",
                "CS305": "act_cs305_grade",
            }
        )
    )

    cmp_df = handcheck.merge(sr_df, on="student_id", how="left").merge(sub_pivot, on="student_id", how="left")

    results = []
    mismatches = []
    for _, r in cmp_df.iterrows():
        exp_rank = None if r["expected_class_rank"].strip() == "" else int(r["expected_class_rank"])
        act_rank = None if pd.isna(r["class_rank"]) else int(r["class_rank"])

        checks = {
            "overall_grade": (r["expected_overall_grade"], r["overall_grade"]),
            "pass_status": (r["expected_pass_status"], r["overall_pass_status"]),
            "valid_subjects": (int(r["valid_subjects_count_x"]), int(r["valid_subjects_count_y"])),
            "total_marks": (int(float(r["total_valid_marks_x"])), int(round(float(r["total_valid_marks_y"])))),
            "avg_marks": (f"{float(r['avg_valid_marks_x']):.2f}", f"{float(r['avg_valid_marks_y']):.2f}"),
            "att_pct": (f"{float(r['attendance_pct']):.2f}", f"{float(r['overall_attendance_pct']):.2f}"),
            "low_att_flag": (r["low_attendance_flag_x"], r["low_attendance_flag_y"]),
            "CS301": (r["cs301_grade"], r["act_cs301_grade"]),
            "CS302": (r["cs302_grade"], r["act_cs302_grade"]),
            "CS303": (r["cs303_grade"], r["act_cs303_grade"]),
            "CS304": (r["cs304_grade"], r["act_cs304_grade"]),
            "CS305": (r["cs305_grade"], r["act_cs305_grade"]),
        }
        diff = [f"{k}: exp={v[0]} vs act={v[1]}" for k, v in checks.items() if v[0] != v[1]]

        # Rank check: exact rank when specified in handcheck_20, NULL when not PASS,
        # and positive integer rank when PASS without pre-computed rank (STU005/006/007).
        if exp_rank is not None:
            if act_rank != exp_rank:
                diff.append(f"class_rank: exp={exp_rank} vs act={act_rank}")
        elif r["expected_pass_status"] != "PASS":
            if act_rank is not None:
                diff.append(f"class_rank: exp=None vs act={act_rank}")
        else:
            if act_rank is None or act_rank < 1:
                diff.append(f"class_rank: exp=positive rank vs act={act_rank}")
        status = "MATCH" if not diff else "MISMATCH"
        if diff:
            mismatches.append((r["student_id"], diff))

        results.append(
            {
                "student_id": r["student_id"],
                "full_name": r["full_name_x"],
                "exp_grade": r["expected_overall_grade"],
                "act_grade": r["overall_grade"],
                "exp_status": r["expected_pass_status"],
                "act_status": r["overall_pass_status"],
                "exp_rank": exp_rank if exp_rank is not None else "-",
                "act_rank": act_rank if act_rank is not None else "-",
                "result": status,
            }
        )

    res_table = pd.DataFrame(results)
    match_count = int((res_table["result"] == "MATCH").sum())
    print("=== Phase 4 Python Grade Validation vs handcheck_20.csv ===")
    print(res_table.to_string(index=False))
    print(f"\nValidation Score: {match_count}/{len(res_table)} MATCH")
    if mismatches:
        print("MISMATCHES FOUND:", mismatches)
        raise SystemExit(1)

    # Also print Python mirrors of 04_queries.sql (a)-(e) for cross-verification
    print("\n--- Query (a): Class-wise Pass Rate ---")
    pass_rate = (
        sr_df.groupby("class_code", as_index=False)
        .agg(
            total_students=("student_id", "count"),
            passed_students=("overall_grade", lambda s: int((s != "F").sum())),
        )
    )
    pass_rate["pass_rate_pct"] = np.round(pass_rate["passed_students"] / pass_rate["total_students"] * 100.0, 2)
    print(pass_rate.to_string(index=False))

    print("\n--- Query (b): Class Toppers (DENSE_RANK = 1) ---")
    toppers = sr_df[sr_df["class_rank"] == 1][
        ["class_code", "student_id", "full_name", "total_valid_marks", "avg_valid_marks", "overall_grade", "class_rank"]
    ].sort_values(["class_code", "student_id"])
    print(toppers.to_string(index=False))

    print("\n--- Query (c): Low-Attendance Students (< 75.0%) ---")
    low_att = sr_df[sr_df["low_attendance_flag"] == "Y"][
        ["class_code", "student_id", "full_name", "overall_attendance_pct", "overall_pass_status"]
    ].sort_values(["overall_attendance_pct", "student_id"], ascending=[False, True])
    print(f"Count: {len(low_att)}")
    print(low_att.to_string(index=False))

    print("\n--- Query (d): Subject-wise Average Marks (NULL excluded) ---")
    sub_avg = (
        grades_df.groupby("subject_code", as_index=False)
        .agg(
            enrolled=("student_id", "count"),
            valid_scored=("total_marks", "count"),
            absent_cnt=("absent_flag", lambda s: int((s == "Y").sum())),
            avg_marks=("total_marks", lambda s: round(float(s.mean()), 2)),
        )
    )
    print(sub_avg.to_string(index=False))

    print("\n--- Query (e): Absent Records (NULL marks retained) ---")
    abs_list = grades_df[grades_df["absent_flag"] == "Y"][
        ["class_code", "student_id", "subject_code", "total_marks", "grade", "pass_status"]
    ].sort_values(["class_code", "student_id", "subject_code"])
    print(f"Count: {len(abs_list)}")
    print(abs_list.to_string(index=False))


if __name__ == "__main__":
    main()

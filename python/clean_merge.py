"""
Phase 3: Data Cleaning, Merging, and Data-Quality Logging Pipeline
------------------------------------------------------------------
Reads raw CSV files from /data/raw, performs deterministic cleaning and
validation, merges marks and attendance on student_id + subject_code,
computes key KPI fields (attendance %, low_attendance_flag, total_marks,
absent_flag), writes cleaned datasets to /data/clean, and saves an audit
trail of all data-quality issues to /reports/dq_log.csv.
"""

from pathlib import Path
import numpy as np
import pandas as pd


# ---------------------------------------------------------------------------
# 1. Configuration & Paths
# ---------------------------------------------------------------------------
# Configurable minimum attendance threshold (see /docs/kpi_definitions.md)
MIN_ATTENDANCE_PCT = 75.0

# Recognized absent markers (checked case-insensitively after trimming)
ABSENT_TOKENS = {"", "ab", "absent", "na", "null", "nan"}

# Resolve repository directories relative to /python/clean_merge.py
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"
REPORTS_DIR = PROJECT_ROOT / "reports"

CLEAN_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# 2. Helper Functions
# ---------------------------------------------------------------------------
def collapse_and_title(text: str) -> str:
    """Trim whitespace, collapse repeated internal spaces, and convert to Title Case."""
    return " ".join(str(text).strip().split()).title()


def clean_students(students_raw: pd.DataFrame, dq_records: list[dict]) -> pd.DataFrame:
    """Standardise student text fields, fix mixed-case names, and ensure unique IDs."""
    df = students_raw.copy()

    # Check for leading/trailing or extra internal whitespace across text columns
    text_cols = [
        "student_id", "roll_no", "full_name", "gender",
        "email", "class_code", "department", "section",
        "academic_year", "student_status",
    ]
    ws_mask = pd.Series(False, index=df.index)
    for col in text_cols:
        normalized = df[col].astype(str).apply(lambda s: " ".join(s.strip().split()))
        ws_mask = ws_mask | (df[col].astype(str) != normalized)
        df[col] = normalized

    if ws_mask.any():
        affected_ids = df.loc[ws_mask, "student_id"].tolist()
        dq_records.append(
            {
                "dataset": "students.csv",
                "issue_type": "WHITESPACE_TRIMMED",
                "count": int(ws_mask.sum()),
                "rows_affected": "; ".join(affected_ids),
                "action_taken": "Trimmed leading/trailing and extra internal spaces on student text fields.",
            }
        )

    # Detect and fix mixed-case or non-title-case student names
    proper_names = df["full_name"].apply(collapse_and_title)
    case_mask = df["full_name"] != proper_names
    if case_mask.any():
        examples = [
            f"{sid} ('{raw_n}' -> '{clean_n}')"
            for sid, raw_n, clean_n in zip(
                df.loc[case_mask, "student_id"],
                df.loc[case_mask, "full_name"],
                proper_names.loc[case_mask],
            )
        ]
        dq_records.append(
            {
                "dataset": "students.csv",
                "issue_type": "MIXED_CASE_NAME",
                "count": int(case_mask.sum()),
                "rows_affected": "; ".join(examples),
                "action_taken": "Standardised full_name to proper Title Case.",
            }
        )
    df["full_name"] = proper_names

    # Standardise remaining casing and numeric types
    df["student_id"] = df["student_id"].str.upper()
    df["roll_no"] = df["roll_no"].str.upper()
    df["class_code"] = df["class_code"].str.upper()
    df["email"] = df["email"].str.lower()
    df["gender"] = df["gender"].str.title()
    df["student_status"] = df["student_status"].str.upper()
    df["semester"] = pd.to_numeric(df["semester"], errors="raise").astype(int)
    df["admission_year"] = pd.to_numeric(df["admission_year"], errors="raise").astype(int)

    # Drop any exact/key duplicates if present
    dup_mask = df.duplicated(subset=["student_id"], keep="first")
    if dup_mask.any():
        dq_records.append(
            {
                "dataset": "students.csv",
                "issue_type": "DUPLICATE_ROW",
                "count": int(dup_mask.sum()),
                "rows_affected": "; ".join(df.loc[dup_mask, "student_id"].tolist()),
                "action_taken": "Dropped duplicate student_id rows (kept first occurrence).",
            }
        )
        df = df.loc[~dup_mask].copy()

    return df.reset_index(drop=True)


def clean_subjects(subjects_raw: pd.DataFrame) -> pd.DataFrame:
    """Standardise subject text fields and cast numeric limits."""
    df = subjects_raw.copy()
    df["subject_code"] = df["subject_code"].astype(str).str.strip().str.upper()
    df["subject_name"] = df["subject_name"].astype(str).str.strip()
    df["department"] = df["department"].astype(str).str.strip()

    for col in ["credits", "internal_max", "external_max", "max_marks", "pass_marks"]:
        df[col] = pd.to_numeric(df[col], errors="raise").astype(int)

    return df.drop_duplicates(subset=["subject_code"], keep="first").reset_index(drop=True)


def clean_marks(
    marks_raw: pd.DataFrame, subjects_clean: pd.DataFrame, dq_records: list[dict]
) -> pd.DataFrame:
    """
    Clean raw marks:
    1. Trim whitespace on IDs/codes/values.
    2. Drop duplicates on (student_id, subject_code, exam_date).
    3. Unify absent tokens ('', 'AB', 'Absent') to NULL (NaN) with absent_flag = 'Y'.
    4. Flag out-of-range marks (<0 or >max) WITHOUT deleting rows; nullify invalid marks.
    """
    df = marks_raw.copy()

    # Step 1: Trim whitespace on key text fields first so hidden duplicates are caught
    key_cols = ["student_id", "class_code", "subject_code", "exam_date", "internal_marks", "external_marks"]
    ws_rows = []
    for idx, row in df.iterrows():
        changed = any(str(row[c]) != str(row[c]).strip() for c in key_cols)
        if changed:
            ws_rows.append(f"{str(row['student_id']).strip()}:{str(row['subject_code']).strip()}")
    for c in key_cols:
        df[c] = df[c].astype(str).str.strip()

    df["student_id"] = df["student_id"].str.upper()
    df["class_code"] = df["class_code"].str.upper()
    df["subject_code"] = df["subject_code"].str.upper()

    if ws_rows:
        dq_records.append(
            {
                "dataset": "marks_raw.csv",
                "issue_type": "WHITESPACE_TRIMMED",
                "count": len(ws_rows),
                "rows_affected": "; ".join(ws_rows),
                "action_taken": "Trimmed leading/trailing spaces on IDs, codes, and mark strings.",
            }
        )

    # Step 2: Deduplicate on natural grain (student_id, subject_code, exam_date)
    dup_mask = df.duplicated(subset=["student_id", "subject_code", "exam_date"], keep="first")
    if dup_mask.any():
        dup_keys = [
            f"{sid}:{sub}"
            for sid, sub in zip(df.loc[dup_mask, "student_id"], df.loc[dup_mask, "subject_code"])
        ]
        dq_records.append(
            {
                "dataset": "marks_raw.csv",
                "issue_type": "DUPLICATE_ROW",
                "count": int(dup_mask.sum()),
                "rows_affected": "; ".join(dup_keys),
                "action_taken": "Dropped duplicate (student_id, subject_code, exam_date) rows after trimming.",
            }
        )
        df = df.loc[~dup_mask].copy()

    # Join subject limits to validate against internal_max / external_max / max_marks
    limits = subjects_clean[["subject_code", "internal_max", "external_max", "max_marks"]].rename(
        columns={
            "internal_max": "sub_internal_max",
            "external_max": "sub_external_max",
            "max_marks": "sub_max_marks",
        }
    )
    df = df.merge(limits, on="subject_code", how="left")

    # Step 3 & 4: Parse marks row-by-row for transparent absent & range handling
    absent_list = []
    above_max_list = []
    negative_list = []

    cleaned_internal = []
    cleaned_external = []
    cleaned_total = []
    cleaned_pct = []
    absent_flags = []
    invalid_flags = []
    dq_notes = []

    for _, row in df.iterrows():
        sid = row["student_id"]
        sub = row["subject_code"]
        raw_int = str(row["internal_marks"]).strip()
        raw_ext = str(row["external_marks"]).strip()
        int_max = float(row["sub_internal_max"])
        ext_max = float(row["sub_external_max"])
        tot_max = float(row["sub_max_marks"])

        int_is_abs = raw_int.lower() in ABSENT_TOKENS
        ext_is_abs = raw_ext.lower() in ABSENT_TOKENS

        if int_is_abs or ext_is_abs:
            # Absent attempt -> store NULL (NaN), NEVER 0; exclude from averages
            absent_list.append(f"{sid}:{sub} (int='{raw_int}', ext='{raw_ext}')")
            cleaned_internal.append(np.nan if int_is_abs else float(raw_int))
            cleaned_external.append(np.nan if ext_is_abs else float(raw_ext))
            cleaned_total.append(np.nan)
            cleaned_pct.append(np.nan)
            absent_flags.append("Y")
            invalid_flags.append("N")
            dq_notes.append("ABSENT")
            continue

        # Parse numeric values for non-absent records
        val_int = float(raw_int)
        val_ext = float(raw_ext)

        is_neg = (val_int < 0) or (val_ext < 0)
        is_over = (val_int > int_max) or (val_ext > ext_max)

        if is_neg:
            negative_list.append(f"{sid}:{sub} (int={raw_int}, ext={raw_ext})")
            # Do not delete row; nullify invalid score so no negative marks enter clean data
            cleaned_internal.append(np.nan if val_int < 0 else val_int)
            cleaned_external.append(np.nan if val_ext < 0 else val_ext)
            cleaned_total.append(np.nan)
            cleaned_pct.append(np.nan)
            absent_flags.append("N")
            invalid_flags.append("Y")
            dq_notes.append(f"OUT_OF_RANGE_NEGATIVE (raw_int={raw_int}, raw_ext={raw_ext})")
        elif is_over:
            above_max_list.append(f"{sid}:{sub} (int={raw_int}/{int(int_max)}, ext={raw_ext}/{int(ext_max)})")
            # Do not delete row; nullify invalid score so above-max marks do not distort averages
            cleaned_internal.append(np.nan if val_int > int_max else val_int)
            cleaned_external.append(np.nan if val_ext > ext_max else val_ext)
            cleaned_total.append(np.nan)
            cleaned_pct.append(np.nan)
            absent_flags.append("N")
            invalid_flags.append("Y")
            dq_notes.append(f"OUT_OF_RANGE_ABOVE_MAX (raw_int={raw_int}, raw_ext={raw_ext})")
        else:
            total = val_int + val_ext
            pct = round((total / tot_max) * 100.0, 2)
            cleaned_internal.append(val_int)
            cleaned_external.append(val_ext)
            cleaned_total.append(total)
            cleaned_pct.append(pct)
            absent_flags.append("N")
            invalid_flags.append("N")
            dq_notes.append("")

    if absent_list:
        dq_records.append(
            {
                "dataset": "marks_raw.csv",
                "issue_type": "ABSENT_MARKER_UNIFIED",
                "count": len(absent_list),
                "rows_affected": "; ".join(absent_list),
                "action_taken": "Unified blank/'AB'/'Absent' markers to NULL (NaN), flagged absent_flag='Y', excluded from averages.",
            }
        )
    if above_max_list:
        dq_records.append(
            {
                "dataset": "marks_raw.csv",
                "issue_type": "OUT_OF_RANGE_ABOVE_MAX",
                "count": len(above_max_list),
                "rows_affected": "; ".join(above_max_list),
                "action_taken": "Retained row, flagged invalid_mark_flag='Y', set invalid mark and total_marks to NULL for admin review.",
            }
        )
    if negative_list:
        dq_records.append(
            {
                "dataset": "marks_raw.csv",
                "issue_type": "OUT_OF_RANGE_NEGATIVE",
                "count": len(negative_list),
                "rows_affected": "; ".join(negative_list),
                "action_taken": "Retained row, flagged invalid_mark_flag='Y', set negative mark and total_marks to NULL for admin review.",
            }
        )

    out = pd.DataFrame(
        {
            "student_id": df["student_id"],
            "class_code": df["class_code"],
            "subject_code": df["subject_code"],
            "exam_date": df["exam_date"],
            "internal_marks": cleaned_internal,
            "external_marks": cleaned_external,
            "total_marks": cleaned_total,
            "max_marks": df["sub_max_marks"].astype(int),
            "percentage_score": cleaned_pct,
            "absent_flag": absent_flags,
            "invalid_mark_flag": invalid_flags,
            "dq_note": dq_notes,
        }
    )
    return out.sort_values(["student_id", "subject_code"]).reset_index(drop=True)


def clean_attendance(
    att_raw: pd.DataFrame, dq_records: list[dict], min_attendance_pct: float = MIN_ATTENDANCE_PCT
) -> pd.DataFrame:
    """Trim whitespace, deduplicate attendance rows, and compute attendance % + low flag."""
    df = att_raw.copy()

    key_cols = ["student_id", "class_code", "subject_code", "attendance_date"]
    ws_mask = pd.Series(False, index=df.index)
    for col in key_cols:
        trimmed = df[col].astype(str).str.strip()
        ws_mask = ws_mask | (df[col].astype(str) != trimmed)
        df[col] = trimmed

    if ws_mask.any():
        affected = [
            f"{sid}:{sub}"
            for sid, sub in zip(df.loc[ws_mask, "student_id"], df.loc[ws_mask, "subject_code"])
        ]
        dq_records.append(
            {
                "dataset": "attendance_raw.csv",
                "issue_type": "WHITESPACE_TRIMMED",
                "count": int(ws_mask.sum()),
                "rows_affected": "; ".join(affected),
                "action_taken": "Trimmed leading/trailing spaces on attendance keys.",
            }
        )

    df["student_id"] = df["student_id"].str.upper()
    df["class_code"] = df["class_code"].str.upper()
    df["subject_code"] = df["subject_code"].str.upper()
    df["classes_held"] = pd.to_numeric(df["classes_held"], errors="raise").astype(int)
    df["classes_attended"] = pd.to_numeric(df["classes_attended"], errors="raise").astype(int)

    # Deduplicate after trimming
    dup_mask = df.duplicated(subset=["student_id", "subject_code", "attendance_date"], keep="first")
    if dup_mask.any():
        dup_keys = [
            f"{sid}:{sub}"
            for sid, sub in zip(df.loc[dup_mask, "student_id"], df.loc[dup_mask, "subject_code"])
        ]
        dq_records.append(
            {
                "dataset": "attendance_raw.csv",
                "issue_type": "DUPLICATE_ROW",
                "count": int(dup_mask.sum()),
                "rows_affected": "; ".join(dup_keys),
                "action_taken": "Dropped duplicate (student_id, subject_code, attendance_date) rows after trimming.",
            }
        )
        df = df.loc[~dup_mask].copy()

    # Check for invalid negative or >held attendance counts
    invalid_att = (df["classes_held"] <= 0) | (df["classes_attended"] < 0) | (df["classes_attended"] > df["classes_held"])
    if invalid_att.any():
        bad_keys = [
            f"{sid}:{sub}"
            for sid, sub in zip(df.loc[invalid_att, "student_id"], df.loc[invalid_att, "subject_code"])
        ]
        dq_records.append(
            {
                "dataset": "attendance_raw.csv",
                "issue_type": "INVALID_ATTENDANCE_COUNT",
                "count": int(invalid_att.sum()),
                "rows_affected": "; ".join(bad_keys),
                "action_taken": "Flagged invalid classes_attended / classes_held values.",
            }
        )

    # Compute subject-level attendance % and low-attendance flag
    df["attendance_pct"] = np.where(
        df["classes_held"] > 0,
        np.round((df["classes_attended"] / df["classes_held"]) * 100.0, 2),
        0.0,
    )
    df["low_attendance_flag"] = np.where(df["attendance_pct"] < min_attendance_pct, "Y", "N")

    return df.sort_values(["student_id", "subject_code"]).reset_index(drop=True)


# ---------------------------------------------------------------------------
# 3. Merge Clean Tables & Compute Student-Level Summaries
# ---------------------------------------------------------------------------
def build_merged_performance(
    students: pd.DataFrame,
    subjects: pd.DataFrame,
    marks: pd.DataFrame,
    attendance: pd.DataFrame,
    min_attendance_pct: float = MIN_ATTENDANCE_PCT,
) -> pd.DataFrame:
    """
    Merge marks and attendance on (student_id, subject_code), enrich with
    student and subject attributes, and attach overall student attendance %
    and low_attendance_flag for downstream SQL and Power BI reporting.
    """
    # Merge marks + attendance at (student_id, subject_code) grain
    att_cols = attendance[
        [
            "student_id",
            "subject_code",
            "attendance_date",
            "classes_held",
            "classes_attended",
            "attendance_pct",
            "low_attendance_flag",
        ]
    ].rename(
        columns={
            "attendance_pct": "subject_attendance_pct",
            "low_attendance_flag": "subject_low_attendance_flag",
        }
    )

    merged = marks.merge(att_cols, on=["student_id", "subject_code"], how="left")

    # Enrich with student and subject dimensions
    stu_cols = students[
        ["student_id", "roll_no", "full_name", "gender", "department", "semester", "section", "academic_year"]
    ]
    sub_cols = subjects[["subject_code", "subject_name", "credits", "pass_marks"]]

    merged = merged.merge(stu_cols, on="student_id", how="left")
    merged = merged.merge(sub_cols, on="subject_code", how="left")

    # Compute overall student-level attendance % across all subjects
    stu_att_agg = (
        attendance.groupby("student_id", as_index=False)
        .agg(
            student_classes_held=("classes_held", "sum"),
            student_classes_attended=("classes_attended", "sum"),
        )
    )
    stu_att_agg["attendance_pct"] = np.round(
        (stu_att_agg["student_classes_attended"] / stu_att_agg["student_classes_held"]) * 100.0,
        2,
    )
    stu_att_agg["low_attendance_flag"] = np.where(
        stu_att_agg["attendance_pct"] < min_attendance_pct, "Y", "N"
    )

    # Compute student-level valid marks sum and mean (NULL absent/invalid excluded)
    stu_marks_agg = (
        marks.assign(
            is_absent_num=lambda d: (d["absent_flag"] == "Y").astype(int),
            is_invalid_num=lambda d: (d["invalid_mark_flag"] == "Y").astype(int),
        )
        .groupby("student_id", as_index=False)
        .agg(
            student_valid_subjects=("total_marks", "count"),
            student_total_valid_marks=("total_marks", "sum"),
            student_avg_valid_marks=("total_marks", "mean"),
            student_absent_subjects=("is_absent_num", "sum"),
            student_invalid_subjects=("is_invalid_num", "sum"),
        )
    )
    stu_marks_agg["student_avg_valid_marks"] = np.round(stu_marks_agg["student_avg_valid_marks"], 2)

    merged = merged.merge(stu_att_agg, on="student_id", how="left")
    merged = merged.merge(stu_marks_agg, on="student_id", how="left")

    # Order columns cleanly for readability
    ordered_cols = [
        "student_id", "roll_no", "full_name", "gender", "class_code", "department",
        "semester", "section", "academic_year",
        "subject_code", "subject_name", "credits",
        "exam_date", "internal_marks", "external_marks", "total_marks", "max_marks",
        "pass_marks", "percentage_score", "absent_flag", "invalid_mark_flag", "dq_note",
        "attendance_date", "classes_held", "classes_attended",
        "subject_attendance_pct", "subject_low_attendance_flag",
        "student_classes_held", "student_classes_attended",
        "attendance_pct", "low_attendance_flag",
        "student_valid_subjects", "student_total_valid_marks", "student_avg_valid_marks",
        "student_absent_subjects", "student_invalid_subjects",
    ]
    return merged[ordered_cols].sort_values(["student_id", "subject_code"]).reset_index(drop=True)


# ---------------------------------------------------------------------------
# 4. Pipeline Runner & Verification
# ---------------------------------------------------------------------------
def run_pipeline(min_attendance_pct: float = MIN_ATTENDANCE_PCT) -> dict:
    """Execute full cleaning, merging, export, and validation checks."""
    # Load raw CSVs with keep_default_na=False so blank absent markers stay visible
    students_raw = pd.read_csv(RAW_DIR / "students.csv", dtype=str, keep_default_na=False)
    subjects_raw = pd.read_csv(RAW_DIR / "subjects.csv", dtype=str, keep_default_na=False)
    marks_raw = pd.read_csv(RAW_DIR / "marks_raw.csv", dtype=str, keep_default_na=False)
    attendance_raw = pd.read_csv(RAW_DIR / "attendance_raw.csv", dtype=str, keep_default_na=False)

    dq_records: list[dict] = []

    students_clean = clean_students(students_raw, dq_records)
    subjects_clean = clean_subjects(subjects_raw)
    marks_clean = clean_marks(marks_raw, subjects_clean, dq_records)
    attendance_clean = clean_attendance(attendance_raw, dq_records, min_attendance_pct=min_attendance_pct)

    merged_df = build_merged_performance(
        students_clean,
        subjects_clean,
        marks_clean,
        attendance_clean,
        min_attendance_pct=min_attendance_pct,
    )

    dq_log_df = pd.DataFrame(
        dq_records,
        columns=["dataset", "issue_type", "count", "rows_affected", "action_taken"],
    )

    # Save cleaned outputs (NaN writes as blank/NULL in CSV cleanly)
    students_clean.to_csv(CLEAN_DIR / "students.csv", index=False)
    subjects_clean.to_csv(CLEAN_DIR / "subjects.csv", index=False)
    marks_clean.to_csv(CLEAN_DIR / "marks.csv", index=False)
    attendance_clean.to_csv(CLEAN_DIR / "attendance.csv", index=False)
    merged_df.to_csv(CLEAN_DIR / "merged_student_performance.csv", index=False)
    dq_log_df.to_csv(REPORTS_DIR / "dq_log.csv", index=False)

    # Assertions & Verification Summary
    assert students_clean["student_id"].duplicated().sum() == 0, "Duplicate students remain!"
    assert marks_clean.duplicated(subset=["student_id", "subject_code"]).sum() == 0, "Duplicate marks remain!"
    assert attendance_clean.duplicated(subset=["student_id", "subject_code"]).sum() == 0, "Duplicate attendance remain!"

    assert (marks_clean["internal_marks"].dropna() < 0).sum() == 0, "Negative internal marks remain!"
    assert (marks_clean["external_marks"].dropna() < 0).sum() == 0, "Negative external marks remain!"
    assert (marks_clean["total_marks"].dropna() < 0).sum() == 0, "Negative total marks remain!"

    absent_rows = marks_clean[marks_clean["absent_flag"] == "Y"]
    assert len(absent_rows) > 0, "Expected absent rows to remain present!"
    assert absent_rows["total_marks"].isna().all(), "Absent total_marks must be NULL (NaN)!"

    summary = {
        "raw_counts": {
            "students": len(students_raw),
            "subjects": len(subjects_raw),
            "marks_raw": len(marks_raw),
            "attendance_raw": len(attendance_raw),
        },
        "clean_counts": {
            "students": len(students_clean),
            "subjects": len(subjects_clean),
            "marks": len(marks_clean),
            "attendance": len(attendance_clean),
            "merged_student_performance": len(merged_df),
        },
        "absent_rows_count": int(len(absent_rows)),
        "invalid_mark_rows_count": int((marks_clean["invalid_mark_flag"] == "Y").sum()),
        "low_attendance_students": int(
            merged_df[merged_df["low_attendance_flag"] == "Y"]["student_id"].nunique()
        ),
        "dq_issues_logged": len(dq_log_df),
    }

    print("=== Phase 3 Cleaning & Merging Summary ===")
    print("Before (Raw)  :", summary["raw_counts"])
    print("After (Clean) :", summary["clean_counts"])
    print(f"Absent rows retained with NULL marks : {summary['absent_rows_count']}")
    print(f"Out-of-range rows flagged & logged   : {summary['invalid_mark_rows_count']}")
    print(f"Students below {min_attendance_pct:.1f}% attendance  : {summary['low_attendance_students']}")
    print(f"DQ log entries written               : {summary['dq_issues_logged']}")
    print("\nData-Quality Log Preview:")
    print(dq_log_df[["dataset", "issue_type", "count", "action_taken"]].to_string(index=False))

    return summary


if __name__ == "__main__":
    run_pipeline()

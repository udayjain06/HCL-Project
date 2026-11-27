"""
Phase 2: Reproducible Raw Data Generator
----------------------------------------
Generates synthetic raw CSV datasets in /data/raw for the
Student Performance and Attendance Dashboard project.

Fixed random seed = 42 ensures identical output on every run.
Deliberate edge cases (absences, borderline/low attendance, rank ties,
duplicate rows, trailing spaces, mixed-case names, and out-of-range marks)
are injected and documented in /docs/edge_cases.md.
"""

from pathlib import Path
import random
import numpy as np
import pandas as pd


# ---------------------------------------------------------------------------
# 1. Configuration and Reproducibility Seed
# ---------------------------------------------------------------------------
RANDOM_SEED = 42
random.seed(RANDOM_SEED)
rng = np.random.default_rng(RANDOM_SEED)

# Resolve project root paths relative to this script (/python/generate_data.py)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

EXAM_DATE = "2026-04-15"
ATTENDANCE_DATE = "2026-04-30"
ACADEMIC_YEAR = "2025-2026"
ADMISSION_YEAR = 2024


# ---------------------------------------------------------------------------
# 2. Subject Master Data (5 Subjects)
# ---------------------------------------------------------------------------
def build_subjects_df() -> pd.DataFrame:
    """Create the 5-subject catalog with internal/external mark splits."""
    subjects = [
        ("CS301", "Database Management Systems", "Computer Science", 4, 30, 70, 100, 40),
        ("CS302", "Data Structures & Algorithms", "Computer Science", 4, 30, 70, 100, 40),
        ("CS303", "Operating Systems", "Computer Science", 4, 30, 70, 100, 40),
        ("CS304", "Python Programming", "Computer Science", 3, 30, 70, 100, 40),
        ("CS305", "Discrete Mathematics", "Computer Science", 3, 30, 70, 100, 40),
    ]
    columns = [
        "subject_code",
        "subject_name",
        "department",
        "credits",
        "internal_max",
        "external_max",
        "max_marks",
        "pass_marks",
    ]
    return pd.DataFrame(subjects, columns=columns)


# ---------------------------------------------------------------------------
# 3. Student Master Data (150 Students across 3 Classes/Sections)
# ---------------------------------------------------------------------------
def build_students_df() -> pd.DataFrame:
    """Generate 150 students evenly split across CSE-S3-A, CSE-S3-B, CSE-S3-C."""
    first_names_male = [
        "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Reyansh", "Sai",
        "Krishna", "Ishaan", "Shaurya", "Atharv", "Pranav", "Kabir", "Rohan",
        "Harsh", "Dev", "Karan", "Nikhil", "Siddharth", "Tanmay", "Manav",
        "Yash", "Ritvik", "Varun", "Gaurav", "Akash", "Rahul", "Deepak",
        "Kunal", "Saurabh",
    ]
    first_names_female = [
        "Ananya", "Diya", "Saanvi", "Aadhya", "Pari", "Myra", "Aarohi",
        "Anika", "Navya", "Ira", "Kavya", "Meera", "Priya", "Neha",
        "Sneha", "Pooja", "Riya", "Shreya", "Tanvi", "Ishita", "Nandini",
        "Aditi", "Simran", "Muskan", "Khushi", "Palak", "Kriti", "Swati",
        "Divya", "Bhavna",
    ]
    last_names = [
        "Sharma", "Verma", "Gupta", "Mehta", "Nair", "Krishnan", "Patel",
        "Reddy", "Singh", "Kumar", "Joshi", "Rao", "Iyer", "Malhotra",
        "Kapoor", "Agarwal", "Banerjee", "Chatterjee", "Kulkarni", "Deshmukh",
        "Bhat", "Saxena", "Tiwari", "Pandey", "Mishra",
    ]

    classes = [
        ("CSE-S3-A", "A", "CSE3A"),
        ("CSE-S3-B", "B", "CSE3B"),
        ("CSE-S3-C", "C", "CSE3C"),
    ]

    rows = []
    student_counter = 1

    for class_code, section, roll_prefix in classes:
        for seat in range(1, 51):
            student_id = f"STU{student_counter:03d}"
            roll_no = f"{roll_prefix}{seat:02d}"

            # Alternate/sample gender deterministically using rng
            is_female = bool(rng.integers(0, 2))
            if is_female:
                gender = "Female"
                first = first_names_female[int(rng.integers(0, len(first_names_female)))]
            else:
                gender = "Male"
                first = first_names_male[int(rng.integers(0, len(first_names_male)))]

            last = last_names[int(rng.integers(0, len(last_names)))]
            full_name = f"{first} {last}"
            email = f"{student_id.lower()}@college.edu"

            rows.append(
                {
                    "student_id": student_id,
                    "roll_no": roll_no,
                    "full_name": full_name,
                    "gender": gender,
                    "email": email,
                    "class_code": class_code,
                    "department": "Computer Science",
                    "semester": 3,
                    "section": section,
                    "academic_year": ACADEMIC_YEAR,
                    "admission_year": ADMISSION_YEAR,
                    "student_status": "ACTIVE",
                }
            )
            student_counter += 1

    df = pd.DataFrame(rows)

    # Inject fixed readable names + messy mixed-case / trailing space edge cases
    messy_name_overrides = {
        "STU105": ("rOHan shARMA  ", "Male"),          # Mixed case + trailing spaces (handcheck)
        "STU030": ("  aNANYA  gUPta ", "Female"),       # Leading/trailing/double spaces + mixed case
        "STU068": ("kabir verma   ", "Male"),           # Lowercase + trailing spaces
        "STU069": ("PRIYA NAIR  ", "Female"),           # Uppercase + trailing spaces
        "STU115": ("  aarav mehta", "Male"),            # Leading spaces + lowercase
        "STU116": ("meera KRISHNAN   ", "Female"),      # Mixed case + trailing spaces
    }
    for sid, (messy_name, gender) in messy_name_overrides.items():
        mask = df["student_id"] == sid
        df.loc[mask, "full_name"] = messy_name
        df.loc[mask, "gender"] = gender

    # Give clean deterministic names to key handcheck students for easy cross-referencing
    clean_handcheck_names = {
        "STU001": ("Aarav Sharma", "Male"),
        "STU002": ("Diya Patel", "Female"),
        "STU003": ("Vivaan Iyer", "Male"),
        "STU004": ("Ananya Reddy", "Female"),
        "STU005": ("Arjun Nair", "Male"),
        "STU006": ("Kavya Verma", "Female"),
        "STU007": ("Ishaan Gupta", "Male"),
        "STU008": ("Neha Joshi", "Female"),
        "STU011": ("Pranav Mehta", "Male"),
        "STU012": ("Saanvi Kulkarni", "Female"),
        "STU013": ("Karan Malhotra", "Male"),
        "STU014": ("Riya Deshmukh", "Female"),
        "STU051": ("Aditya Rao", "Male"),
        "STU052": ("Sneha Kapoor", "Female"),
        "STU053": ("Siddharth Bhat", "Male"),
        "STU054": ("Tanvi Agarwal", "Female"),
        "STU065": ("Nikhil Tiwari", "Male"),
        "STU106": ("Pooja Saxena", "Female"),
        "STU107": ("Harsh Pandey", "Male"),
    }
    for sid, (cname, gender) in clean_handcheck_names.items():
        mask = df["student_id"] == sid
        df.loc[mask, "full_name"] = cname
        df.loc[mask, "gender"] = gender

    # Trailing space on class_code for 2 rows (messy formatting test)
    df.loc[df["student_id"] == "STU030", "class_code"] = "CSE-S3-A "
    df.loc[df["student_id"] == "STU115", "class_code"] = "CSE-S3-C "

    return df


# ---------------------------------------------------------------------------
# 4. Marks Raw Data (150 x 5 = 750 base rows + curated edge cases + duplicates)
# ---------------------------------------------------------------------------
def build_marks_raw_df(students_df: pd.DataFrame, subjects_df: pd.DataFrame) -> pd.DataFrame:
    """Generate raw internal + external marks and inject documented edge cases."""
    subject_codes = subjects_df["subject_code"].tolist()

    # Curated (internal, external) scores by student_id and subject_code.
    # Total per subject = internal + external (max 30 + 70 = 100).
    curated_marks = {
        # --- CSE-S3-A Rank 1 Topper Tie (Total = 465 / 500) + Rank 2 (452) ---
        "STU001": {
            "CS301": (28, 66), "CS302": (27, 65), "CS303": (29, 66),
            "CS304": (27, 64), "CS305": (28, 65),
        },
        "STU002": {
            "CS301": (28, 65), "CS302": (29, 66), "CS303": (27, 64),
            "CS304": (28, 66), "CS305": (27, 65),
        },
        "STU003": {
            "CS301": (27, 63), "CS302": (27, 64), "CS303": (28, 64),
            "CS304": (26, 63), "CS305": (27, 63),
        },
        # --- Grade Band Representatives in CSE-S3-A ---
        "STU004": {  # Grade A (75.00%)
            "CS301": (22, 52), "CS302": (23, 53), "CS303": (21, 51),
            "CS304": (24, 54), "CS305": (23, 52),
        },
        "STU005": {  # Grade B (64.00%)
            "CS301": (19, 45), "CS302": (18, 44), "CS303": (20, 46),
            "CS304": (20, 45), "CS305": (19, 44),
        },
        "STU006": {  # Grade C (54.00%)
            "CS301": (16, 38), "CS302": (15, 37), "CS303": (17, 39),
            "CS304": (17, 38), "CS305": (16, 37),
        },
        "STU007": {  # Grade D (43.00%, includes exact 40 boundary pass in CS301)
            "CS301": (12, 28), "CS302": (13, 31), "CS303": (12, 30),
            "CS304": (14, 32), "CS305": (13, 30),
        },
        "STU008": {  # Grade F (38.00%, includes exact 39 boundary fail in CS301)
            "CS301": (11, 28), "CS302": (10, 26), "CS303": (12, 30),
            "CS304": (11, 27), "CS305": (10, 25),
        },
        # --- Attendance Borderline & Shortage Handcheck Students ---
        "STU011": {  # 75.00% attendance (eligible, avg 72.00%, Grade A)
            "CS301": (22, 50), "CS302": (22, 52), "CS303": (21, 49),
            "CS304": (22, 51), "CS305": (21, 50),
        },
        "STU012": {  # 74.90% attendance (detained despite avg 85.00%)
            "CS301": (26, 60), "CS302": (25, 59), "CS303": (27, 61),
            "CS304": (26, 59), "CS305": (25, 57),
        },
        "STU013": {  # 61.54% attendance (detained despite avg 69.00%)
            "CS301": (21, 49), "CS302": (20, 48), "CS303": (22, 50),
            "CS304": (20, 46), "CS305": (21, 48),
        },
        "STU014": {  # Absent "AB" in CS303 external
            "CS301": (23, 53), "CS302": (24, 56), "CS303": (22, "AB"),
            "CS304": (22, 52), "CS305": (24, 54),
        },
        # --- CSE-S3-B Solo Topper (470) + Rank 2 Tie (430) + Rank 3 (420) ---
        "STU051": {
            "CS301": (29, 66), "CS302": (28, 66), "CS303": (28, 65),
            "CS304": (29, 67), "CS305": (28, 64),
        },
        "STU052": {
            "CS301": (26, 60), "CS302": (25, 60), "CS303": (27, 61),
            "CS304": (25, 59), "CS305": (26, 61),
        },
        "STU053": {
            "CS301": (26, 62), "CS302": (25, 59), "CS303": (26, 60),
            "CS304": (26, 61), "CS305": (25, 60),
        },
        "STU054": {
            "CS301": (25, 59), "CS302": (25, 60), "CS303": (24, 59),
            "CS304": (26, 60), "CS305": (24, 58),
        },
        "STU065": {  # Absent "Absent" in CS302
            "CS301": (20, 48), "CS302": ("Absent", "Absent"), "CS303": (22, 50),
            "CS304": (19, 45), "CS305": (20, 46),
        },
        # --- CSE-S3-C Solo Topper (468) + Rank 2 Tie (440) + Rank 3 (415) ---
        "STU101": {
            "CS301": (28, 66), "CS302": (28, 65), "CS303": (29, 66),
            "CS304": (27, 65), "CS305": (28, 66),
        },
        "STU102": {
            "CS301": (26, 62), "CS302": (27, 62), "CS303": (26, 61),
            "CS304": (26, 62), "CS305": (26, 62),
        },
        "STU103": {
            "CS301": (27, 63), "CS302": (26, 60), "CS303": (26, 62),
            "CS304": (27, 62), "CS305": (26, 61),
        },
        "STU104": {
            "CS301": (25, 57), "CS302": (25, 59), "CS303": (25, 58),
            "CS304": (24, 57), "CS305": (25, 60),
        },
        # --- Messy & Invalid Handcheck Students in CSE-S3-C ---
        "STU105": {  # Blank "" absent in CS304 + messy name
            "CS301": (25, 57), "CS302": (25, 59), "CS303": (24, 56),
            "CS304": ("", ""), "CS305": (26, 60),
        },
        "STU106": {  # Above max external (78 > 70) in CS301 + duplicate CS302
            "CS301": (24, 78), "CS302": (22, 52), "CS303": (23, 53),
            "CS304": (22, 50), "CS305": (24, 54),
        },
        "STU107": {  # Negative internal (-4) in CS304
            "CS301": (20, 46), "CS302": (21, 47), "CS303": (19, 45),
            "CS304": (-4, 45), "CS305": (21, 49),
        },
    }

    # Additional non-handcheck absent & invalid-mark overrides
    extra_mark_overrides = {
        ("STU028", "CS301"): (18, "AB"),
        ("STU029", "CS305"): ("", ""),
        ("STU066", "CS304"): (21, "ab"),
        ("STU066", "CS305"): (19, "Absent"),
        ("STU067", "CS301"): ("AB", "AB"),
        ("STU112", "CS302"): (20, ""),
        ("STU113", "CS303"): (" absent ", " absent "),
        ("STU114", "CS301"): (22, "AB"),
        ("STU114", "CS304"): ("", ""),
        # Marks above max
        ("STU031", "CS302"): (34, 51),   # internal 34 > 30
        ("STU070", "CS305"): (25, 85),   # external 85 > 70
        # Negative marks
        ("STU032", "CS303"): (17, -5),   # external -5 < 0
        ("STU071", "CS301"): (-2, 44),   # internal -2 < 0
    }

    rows = []
    for _, stu in students_df.iterrows():
        sid = stu["student_id"]
        # Strip trailing space if any for clean base generation; inject messy spaces explicitly below
        ccode = str(stu["class_code"]).strip()

        for sub_code in subject_codes:
            if sid in curated_marks and sub_code in curated_marks[sid]:
                internal_val, external_val = curated_marks[sid][sub_code]
            elif (sid, sub_code) in extra_mark_overrides:
                internal_val, external_val = extra_mark_overrides[(sid, sub_code)]
            else:
                # Keep random marks capped so random 5-subject totals stay <= 400
                # (preventing accidental rank collisions with curated top/tie ranks)
                internal_val = int(rng.integers(10, 25))   # 10..24
                external_val = int(rng.integers(24, 57))   # 24..56

            raw_sid = sid
            raw_sub = sub_code

            # Inject trailing spaces on ID/code in a few marks rows
            if sid == "STU107" and sub_code == "CS304":
                raw_sub = "CS304 "
            elif sid == "STU033" and sub_code == "CS302":
                raw_sid = "STU033 "

            rows.append(
                {
                    "student_id": raw_sid,
                    "class_code": ccode,
                    "subject_code": raw_sub,
                    "exam_date": EXAM_DATE,
                    "internal_marks": internal_val,
                    "external_marks": external_val,
                    "max_internal": 30,
                    "max_external": 70,
                    "max_marks": 100,
                }
            )

    marks_df = pd.DataFrame(rows)

    # Inject 4 deliberate duplicate rows (2 exact + 2 with trailing whitespace)
    dup_specs = [
        ("STU106", "CS302", False),  # Exact duplicate (handcheck student)
        ("STU033", "CS301", False),  # Exact duplicate
        ("STU072", "CS304", True),   # Duplicate with trailing space on student_id
        ("STU117", "CS305", True),   # Duplicate with trailing space on subject_code
    ]
    dup_rows = []
    for d_sid, d_sub, add_space in dup_specs:
        match = marks_df[
            (marks_df["student_id"].str.strip() == d_sid)
            & (marks_df["subject_code"].str.strip() == d_sub)
        ].iloc[0].copy()
        if add_space and d_sid == "STU072":
            match["student_id"] = f"{d_sid} "
        elif add_space and d_sid == "STU117":
            match["subject_code"] = f"{d_sub} "
        dup_rows.append(match)

    marks_df = pd.concat([marks_df, pd.DataFrame(dup_rows)], ignore_index=True)
    return marks_df


# ---------------------------------------------------------------------------
# 5. Attendance Raw Data (150 x 5 = 750 base rows + 2 duplicates)
# ---------------------------------------------------------------------------
def build_attendance_raw_df(students_df: pd.DataFrame, subjects_df: pd.DataFrame) -> pd.DataFrame:
    """
    Generate per-subject attendance counts (classes_held, classes_attended).
    Includes exact 75.00% borderline, 74.90% borderline, and >=10 students below 75%.
    """
    subject_codes = subjects_df["subject_code"].tolist()

    # Exact 75.00% students: 39/52 in all 5 subjects -> 195/260 = 75.00%
    borderline_75_0_students = {"STU011", "STU061"}

    # Borderline 74.90% students: 39/52 in 4 subjects + 38/51 in CS305 -> 194/259 = 74.9035%
    borderline_74_9_students = {"STU012", "STU062"}

    # Clearly below 75% students (12 students -> total < 75% = 14 students)
    low_attendance_targets = {
        "STU013": 32,  # 32/52 = 61.54% (handcheck)
        "STU025": 35,  # 35/52 = 67.31%
        "STU026": 30,  # 30/52 = 57.69%
        "STU027": 37,  # 37/52 = 71.15%
        "STU063": 28,  # 28/52 = 53.85%
        "STU064": 36,  # 36/52 = 69.23%
        "STU075": 33,  # 33/52 = 63.46%
        "STU076": 38,  # 38/52 = 73.08%
        "STU110": 29,  # 29/52 = 55.77%
        "STU111": 34,  # 34/52 = 65.38%
        "STU125": 31,  # 31/52 = 59.62%
        "STU126": 37,  # 37/52 = 71.15%
    }

    rows = []
    for _, stu in students_df.iterrows():
        sid = stu["student_id"]
        ccode = str(stu["class_code"]).strip()

        for sub_code in subject_codes:
            if sid in borderline_75_0_students:
                held, attended = 52, 39
            elif sid in borderline_74_9_students:
                if sub_code == "CS305":
                    held, attended = 51, 38
                else:
                    held, attended = 52, 39
            elif sid in low_attendance_targets:
                held = 52
                attended = low_attendance_targets[sid]
            else:
                # Normal eligible attendance between 78.85% and 98.08%
                held = 52
                attended = int(rng.integers(41, 52))

            rows.append(
                {
                    "student_id": sid,
                    "class_code": ccode,
                    "subject_code": sub_code,
                    "attendance_date": ATTENDANCE_DATE,
                    "classes_held": held,
                    "classes_attended": attended,
                }
            )

    att_df = pd.DataFrame(rows)

    # Inject 2 deliberate duplicate attendance rows
    dup_1 = att_df[(att_df["student_id"] == "STU033") & (att_df["subject_code"] == "CS301")].iloc[0].copy()
    dup_2 = att_df[(att_df["student_id"] == "STU106") & (att_df["subject_code"] == "CS302")].iloc[0].copy()
    dup_2["student_id"] = "STU106 "  # trailing space duplicate

    att_df = pd.concat([att_df, pd.DataFrame([dup_1, dup_2])], ignore_index=True)
    return att_df


# ---------------------------------------------------------------------------
# 6. Main Execution
# ---------------------------------------------------------------------------
def main() -> None:
    subjects_df = build_subjects_df()
    students_df = build_students_df()
    marks_df = build_marks_raw_df(students_df, subjects_df)
    attendance_df = build_attendance_raw_df(students_df, subjects_df)

    # Write CSV files cleanly using UTF-8 (keep_default_na behavior preserved via empty string "")
    subjects_df.to_csv(RAW_DATA_DIR / "subjects.csv", index=False)
    students_df.to_csv(RAW_DATA_DIR / "students.csv", index=False)
    marks_df.to_csv(RAW_DATA_DIR / "marks_raw.csv", index=False)
    attendance_df.to_csv(RAW_DATA_DIR / "attendance_raw.csv", index=False)

    print("=== Phase 2 Raw Data Generation Summary (seed=42) ===")
    print(f"students.csv       : {len(students_df)} rows")
    print(f"subjects.csv       : {len(subjects_df)} rows")
    print(f"marks_raw.csv      : {len(marks_df)} rows (750 base + 4 duplicate rows)")
    print(f"attendance_raw.csv : {len(attendance_df)} rows (750 base + 2 duplicate rows)")


if __name__ == "__main__":
    main()

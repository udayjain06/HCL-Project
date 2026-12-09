from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "python"))

from validate_grades import calculate_grades_python, map_percentage_to_grade  # noqa: E402


@pytest.mark.parametrize(
    ("percentage", "expected"),
    [
        (90.00, ("O", 10, "PASS")),
        (80.00, ("A+", 9, "PASS")),
        (70.00, ("A", 8, "PASS")),
        (60.00, ("B", 7, "PASS")),
        (50.00, ("C", 6, "PASS")),
        (40.00, ("D", 5, "PASS")),
        (39.99, ("F", 0, "FAIL")),
    ],
)
def test_grade_scale_boundaries(percentage: float, expected: tuple[str, int, str]) -> None:
    assert map_percentage_to_grade(percentage) == expected


def test_attendance_absence_invalid_marks_tied_rank_and_duplicate_names() -> None:
    students = pd.DataFrame(
        [
            {"student_id": "S1", "roll_no": "R1", "full_name": "Alex Doe"},
            {"student_id": "S2", "roll_no": "R2", "full_name": "Alex Doe"},
            {"student_id": "S3", "roll_no": "R3", "full_name": "Casey Roe"},
            {"student_id": "S4", "roll_no": "R4", "full_name": "Absent Student"},
            {"student_id": "S5", "roll_no": "R5", "full_name": "Invalid Student"},
            {"student_id": "S6", "roll_no": "R6", "full_name": "Low Attendance"},
        ]
    )
    marks = pd.DataFrame(
        [
            {"student_id": "S1", "class_code": "CSE-S3-A", "subject_code": "CS301", "total_marks": 95.0, "max_marks": 100, "absent_flag": "N", "invalid_mark_flag": "N"},
            {"student_id": "S2", "class_code": "CSE-S3-A", "subject_code": "CS301", "total_marks": 95.0, "max_marks": 100, "absent_flag": "N", "invalid_mark_flag": "N"},
            {"student_id": "S3", "class_code": "CSE-S3-A", "subject_code": "CS301", "total_marks": 90.0, "max_marks": 100, "absent_flag": "N", "invalid_mark_flag": "N"},
            {"student_id": "S4", "class_code": "CSE-S3-A", "subject_code": "CS301", "total_marks": float("nan"), "max_marks": 100, "absent_flag": "Y", "invalid_mark_flag": "N"},
            {"student_id": "S5", "class_code": "CSE-S3-A", "subject_code": "CS301", "total_marks": float("nan"), "max_marks": 100, "absent_flag": "N", "invalid_mark_flag": "Y"},
            {"student_id": "S6", "class_code": "CSE-S3-A", "subject_code": "CS301", "total_marks": 100.0, "max_marks": 100, "absent_flag": "N", "invalid_mark_flag": "N"},
        ]
    )
    attendance = pd.DataFrame(
        [
            {"student_id": sid, "classes_attended": attended, "classes_held": held}
            for sid, attended, held in [
                ("S1", 75, 100),
                ("S2", 75, 100),
                ("S3", 100, 100),
                ("S4", 100, 100),
                ("S5", 100, 100),
                ("S6", 749, 1000),
            ]
        ]
    )

    subject_results, student_results = calculate_grades_python(students, marks, attendance)
    students_by_id = student_results.set_index("student_id")
    subjects_by_id = subject_results.set_index("student_id")

    # Exact 75.00% is eligible; both duplicate display names remain separate IDs.
    assert students_by_id.loc["S1", "overall_attendance_pct"] == 75.00
    assert students_by_id.loc["S1", "overall_pass_status"] == "PASS"
    assert students_by_id.loc["S1", "class_rank"] == 1
    assert students_by_id.loc["S2", "class_rank"] == 1
    assert students_by_id.loc["S1", "full_name"] == students_by_id.loc["S2", "full_name"]
    assert len(students_by_id.loc[["S1", "S2"]]) == 2

    # Dense rank advances from the shared first place directly to second.
    assert students_by_id.loc["S3", "class_rank"] == 2

    # Absence and invalid marks are distinct, and neither receives a rank.
    assert pd.isna(subjects_by_id.loc["S4", "total_marks"])
    assert subjects_by_id.loc["S4", "grade"] == "F"
    assert subjects_by_id.loc["S4", "pass_status"] == "ABSENT"
    assert pd.isna(students_by_id.loc["S4", "class_rank"])
    assert subjects_by_id.loc["S5", "grade"] == "F"
    assert subjects_by_id.loc["S5", "pass_status"] == "INVALID_MARK"

    # Attendance below 75% overrides otherwise passing marks.
    assert students_by_id.loc["S6", "overall_attendance_pct"] == 74.90
    assert students_by_id.loc["S6", "low_attendance_flag"] == "Y"
    assert subjects_by_id.loc["S6", "grade"] == "F"
    assert subjects_by_id.loc["S6", "pass_status"] == "DETAINED"
    assert pd.isna(students_by_id.loc["S6", "class_rank"])

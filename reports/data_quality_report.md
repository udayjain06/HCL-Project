# Data Quality Report

**Source Datasets Audited:** [`/data/raw/`](../data/raw), [`/data/clean/`](../data/clean), and [`/reports/dq_log.csv`](./dq_log.csv)  
**Reproducibility Command (Cleaning & DQ Logging):**
```powershell
python python/clean_merge.py
```
**Reproducibility Command (Post-Clean Audit Counts):**
```powershell
python python/insights.py
```

---

## 1. Before & After Row Counts

| Dataset | Raw Rows | Clean Rows | Delta | Explanation |
| :--- | :---: | :---: | :---: | :--- |
| `students.csv` | `150` | `150` | `0` | Whitespace and mixed-case standardized in place |
| `subjects.csv` | `5` | `5` | `0` | Strings trimmed; numeric thresholds validated |
| `marks_raw.csv` -> `marks.csv` | `754` | `750` | `-4` | `4` duplicate rows dropped after key trimming; `12` absent and `6` out-of-range rows retained |
| `attendance_raw.csv` -> `attendance.csv` | `752` | `750` | `-2` | `2` duplicate rows dropped after key trimming |
| `merged_student_performance.csv` | — | `750` | — | Merged on `(student_id, subject_code)` |

- **Post-Clean Marks Breakdown (`750` rows):** `732` valid numeric scores, `12` absent attempts (`NULL`, `10` distinct students), `6` out-of-range invalid marks (`NULL`, `6` distinct students).  
  *Command:* `python python/insights.py` (Section 1: `DATA QUALITY AUDIT METRICS`)

---

## 2. Issues Found, Counts, and Treatment Applied

From [`/reports/dq_log.csv`](./dq_log.csv), **`9` issue categories** totaling **`42` individual issue instances** were detected and logged across the raw files:

| Dataset | Issue Type | Count | Rows Affected | Treatment Applied |
| :--- | :--- | :---: | :--- | :--- |
| `students.csv` | `WHITESPACE_TRIMMED` | `6` | `STU030`, `STU068`, `STU069`, `STU105`, `STU115`, `STU116` | Trimmed leading/trailing spaces and collapsed internal multi-spaces on `full_name` and `class_code` (`STU030`, `STU115`). |
| `students.csv` | `MIXED_CASE_NAME` | `6` | `STU030` (`'aNANYA gUPta'`), `STU068` (`'kabir verma'`), `STU069` (`'PRIYA NAIR'`), `STU105` (`'rOHan shARMA'`), `STU115` (`'aarav mehta'`), `STU116` (`'meera KRISHNAN'`) | Normalized `full_name` to proper Title Case (`Ananya Gupta`, `Kabir Verma`, etc.). |
| `marks_raw.csv` | `WHITESPACE_TRIMMED` | `5` | `STU033:CS302`, `STU107:CS304`, `STU113:CS303`, `STU072:CS304`, `STU117:CS305` | Trimmed leading/trailing spaces on `student_id`, `subject_code`, and mark strings **prior** to deduplication so hidden whitespace duplicates were caught. |
| `marks_raw.csv` | `DUPLICATE_ROW` | `4` | `STU106:CS302`, `STU033:CS301`, `STU072:CS304`, `STU117:CS305` | Dropped duplicate `(student_id, subject_code, exam_date)` rows (kept first occurrence) after key trimming. |
| `marks_raw.csv` | `ABSENT_MARKER_UNIFIED` | `12` | `STU014:CS303`, `STU028:CS301`, `STU029:CS305`, `STU065:CS302`, `STU066:CS304`, `STU066:CS305`, `STU067:CS301`, `STU105:CS304`, `STU112:CS302`, `STU113:CS303`, `STU114:CS301`, `STU114:CS304` | Unified inconsistent tokens (`""`, `"AB"`, `"ab"`, `"Absent"`, `" absent "`) to `NULL` (`NaN`), set `absent_flag = 'Y'`, excluded from averages (never treated as `0`). |
| `marks_raw.csv` | `OUT_OF_RANGE_ABOVE_MAX` | `3` | `STU031:CS302` (`int=34/30`), `STU070:CS305` (`ext=85/70`), `STU106:CS301` (`ext=78/70`) | **Row retained** (not deleted); flagged `invalid_mark_flag = 'Y'`, logged raw values in `dq_note`, set invalid component and `total_marks` to `NULL` for admin correction. |
| `marks_raw.csv` | `OUT_OF_RANGE_NEGATIVE` | `3` | `STU032:CS303` (`ext=-5`), `STU071:CS301` (`int=-2`), `STU107:CS304` (`int=-4`) | **Row retained** (not deleted); flagged `invalid_mark_flag = 'Y'`, logged raw values in `dq_note`, set negative component and `total_marks` to `NULL` for admin correction. |
| `attendance_raw.csv` | `WHITESPACE_TRIMMED` | `1` | `STU106:CS302` (`"STU106 "`) | Trimmed leading/trailing spaces on `student_id` before deduplication. |
| `attendance_raw.csv` | `DUPLICATE_ROW` | `2` | `STU033:CS301`, `STU106:CS302` | Dropped duplicate `(student_id, subject_code, attendance_date)` rows after trimming. |

---

## 3. Post-Clean Verification Checks Passed

Verified via `python python/clean_merge.py` and `python python/validate_grades.py`:
- **Zero remaining duplicates:** `0` duplicate `student_id` in `students.csv`; `0` duplicate `(student_id, subject_code)` pairs in `marks.csv`, `attendance.csv`, and `merged_student_performance.csv`.
- **Zero negative or above-max numeric marks:** `0` entries `< 0` and `0` entries above component/total limits (`30` internal, `70` external, `100` total) in `data/clean/marks.csv`.
- **Absent records preserved cleanly:** All `12` absent rows remain present with `absent_flag = 'Y'` and `total_marks = NULL` (`NaN`).
- **20-student handcheck match:** `20/20 MATCH` between `python/validate_grades.py` and `data/raw/handcheck_20.csv`.

---

## 4. Residual Risks & Recommended Mitigations

1. **6 Unresolved `INVALID_MARK` Records (`STU031`, `STU032`, `STU070`, `STU071`, `STU106`, `STU107`):**  
   Setting out-of-range marks to `NULL` prevents distortion of averages (`60.20`), but those `6` students currently receive temporary `overall_grade = 'F'` (`INVALID_MARK`) until faculty submit verified corrected marks and re-run `clean_merge.py` + `CALCULATE_GRADES`.
2. **Duplicate Conflict Assumption (`keep='first'`):**  
   The `6` duplicate rows encountered (`4` in marks, `2` in attendance) had identical values after key trimming. If future raw files contain **conflicting** duplicate scores for the same `(student_id, subject_code)`, `keep='first'` would silently drop the second score unless escalated to a quarantine table.
3. **Component-Level Absence Policy:**  
   Records like `STU014:CS303` (`internal=22, external='AB'`) and `STU028:CS301` (`internal=18, external='AB'`) are treated as `NULL` consolidated marks (`ABSENT`). When supplementary exams occur, re-entering only `external_marks` requires preserving the original `internal_marks` from raw input rather than clean `marks.csv` (where `internal_marks` was kept numeric `22.0` / `18.0`, enabling clean re-merge).
4. **Oracle Script Execution Pending (`NOT EXECUTED`):**  
   Although `sql/01_ddl.sql` through `sql/06_validation.sql` match the verified Python logic (`20/20 MATCH`), they have not yet been executed against a live Oracle database.
5. **Batch Snapshot Refresh Risk:**  
   Power BI CSVs in `/powerbi/data/` are static exports generated by `powerbi/export_for_powerbi.py`. After any raw data fix, `clean_merge.py` and `export_for_powerbi.py` must both be re-run before refreshing Power BI.

# Power BI Dashboard Build Guide (~45 Minutes)

Follow these click-by-click instructions in **Power BI Desktop** to build the 3-page **Student Performance & Attendance Dashboard** using the CSVs in `/powerbi/data/`.

---

## Step 0: Preparation & Data Model (~10 mins)

1. Run `python powerbi/export_for_powerbi.py` so `/powerbi/data/` contains all 9 CSVs.
2. Open **Power BI Desktop -> Get Data -> Text/CSV** and load all 9 files from `/powerbi/data/`:
   - `dim_class.csv`, `dim_subject.csv`, `dim_attendance_flag.csv`, `dim_grade.csv`
   - `vw_student_result.csv`, `vw_subject_marks_detail.csv`
   - `vw_class_summary.csv`, `vw_low_attendance.csv`, `vw_toppers.csv`
3. In **Transform Data (Power Query)**:
   - Verify **Use First Row as Headers** is applied on all 9 queries.
   - Verify `vw_subject_marks_detail[marks_obtained]` is **Decimal Number** and blank cells show as `null` (not `0`).
   - Click **Close & Apply**.
4. In **Model View**, verify/create these relationships (all **Single** cross-filter direction):
   - `dim_class[class_code]` (`1`) -> `vw_student_result[class_code]` (`*`)
   - `dim_class[class_code]` (`1`) -> `vw_subject_marks_detail[class_code]` (`*`)
   - `dim_class[class_code]` (`1`) -> `vw_class_summary[class_code]` (`1`), `vw_low_attendance[class_code]` (`*`), and `vw_toppers[class_code]` (`*`)
   - `dim_subject[subject_code]` (`1`) -> `vw_subject_marks_detail[subject_code]` (`*`) and `vw_toppers[subject_code]` (`*`)
   - `dim_attendance_flag[low_attendance_flag]` (`1`) -> `vw_student_result[low_attendance_flag]` (`*`), `vw_subject_marks_detail[low_attendance_flag]` (`*`), `vw_low_attendance[low_attendance_flag]` (`*`), and `vw_toppers[low_attendance_flag]` (`*`)
   - `dim_grade[grade]` (`1`) -> `vw_student_result[overall_grade]` (`*`), `vw_subject_marks_detail[grade]` (`*`), `vw_low_attendance[overall_grade]` (`*`), and `vw_toppers[grade]` (`*`)
   - Keep the reporting views disconnected from one another; use the shared dimensions for filtering to avoid ambiguous filter paths.
5. Create `_Measures` table (**Home -> Enter Data -> Name: `_Measures` -> Load**) and add all DAX measures from [`dax_measures.md`](./dax_measures.md). Delete default `Column1`.
6. In **Data View**, create a calculated column in `vw_student_result` so students with the same name remain distinct:
   ```dax
   Student Display Label = vw_student_result[student_id] & " - " & vw_student_result[full_name]
   ```
7. In **Data View**, select `dim_grade[grade]` and choose **Sort by column -> `dim_grade[grade_point]`** so grades display `O, A+, A, B, C, D, F`.

---

## Global Slicers (Add to Every Page, Top Bar)

Place a compact slicer strip at the top of each page (`View -> Sync Slicers` to keep Class & Attendance Flag synced across pages):

| Slicer Name | Table & Field | Slicer Style | Notes |
| :--- | :--- | :--- | :--- |
| **Class** | `dim_class[class_code]` | Tile (or Dropdown) | Filters both student & subject views |
| **Subject** | `dim_subject[subject_name]` | Dropdown | Filters subject marks, averages & toppers |
| **Grade** | `dim_grade[grade]` | Dropdown | Filters student results, subject details, at-risk rows, and toppers |
| **Attendance Flag** | `dim_attendance_flag[low_attendance_flag]` | Tile (`Y` / `N`) | Filters student, subject-detail, low-attendance, and topper views |

---

## Page 1: Overview (~10 mins)

**Canvas:** `16:9`, subtle `#F8FAFC` background, dark navy `#1E293B` header bar: *"Student Performance & Attendance — Overview"*.

1. **Row 1 — 6 KPI Cards (Card Visual):**
   - Add 6 **Card** visuals across the top row:
     1. `Total Students` (`150`)
     2. `Pass Rate %` (`63.3%`)
     3. `Avg Marks` (`60.20`)
     4. `Attendance %` (`86.08%`)
     5. `Low Attendance Count` (`14`)
     6. `Absent Count` (`12`)
   - **Formatting:** Callout value `28pt Bold`, Category label `11pt` muted gray `#64748B`, white background with `8px` rounded corners and light shadow.

2. **Row 2 Left — Pass Rate Gauge (Gauge Visual):**
   - **Value:** `Pass Rate %`
   - **Minimum:** `0` | **Maximum:** `1` (`100%`) | **Target:** `0.80` (`80%` department goal)
   - **Formatting:** Data colors -> Fill `#0EA5E9` (or `#16A34A` green), Target line dashed `#F59E0B`, Title: *"Overall Pass Rate vs 80% Target"*.

3. **Row 2 Right — Class Comparison (Clustered Column Chart):**
   - **X-axis:** `dim_class[class_code]` (`CSE-S3-A`, `CSE-S3-B`, `CSE-S3-C`)
   - **Y-axis:** `Pass Rate %` and `Attendance %` (or `Pass Rate %` on primary + `Avg Marks` in a second side-by-side column chart)
   - **Formatting:** Data labels **ON**, distinct palette (`#2563EB` Pass Rate, `#14B8A6` Attendance), Title: *"Class-wise Pass Rate & Attendance Comparison"*.

4. **Row 3 — Quick Class Summary Table (Table Visual):**
   - Source `vw_class_summary`: `class_code`, `total_students`, `passed_students`, `scored_fail_students`, `absent_students`, `detained_students`, `pass_rate_pct`, `avg_class_marks`, `avg_attendance_pct`.

---

## Page 2: Performance (~15 mins)

**Header:** *"Academic Performance, Subject Averages & Toppers"*.

1. **Top Left — Subject Averages (Clustered Bar Chart):**
   - **Y-axis:** `dim_subject[subject_name]`
   - **X-axis:** `Avg Marks`
   - **Analytics Pane -> Constant Line:** Add X-axis reference line at `40` (label `"Pass Mark (40)"`, dashed red `#DC2626`).
   - **Formatting:** Data labels **ON** (`0.00`), bar color `#2563EB`, Title: *"Subject-wise Average Marks (Absent Excluded)"*.

2. **Top Right — Grade Distribution (Clustered Column Chart):**
   - **X-axis:** `dim_grade[grade]` (sorted `O, A+, A, B, C, D, F` via `grade_point` DESC)
   - **Y-axis:** `Grade Record Count`
   - **Formatting:** Data labels **ON**, conditional/per-category colors (`O` `#15803D`, `A+` `#16A34A`, `A` `#22C55E`, `B` `#3B82F6`, `C` `#F59E0B`, `D` `#FB923C`, `F` `#DC2626`).

3. **Bottom Left — Drill-Down Performance (`Class > Section > Student`) (Matrix or Clustered Bar Chart):**
   - In the **Data Pane**, right-click `vw_student_result[class_code]` -> **Create hierarchy** -> name `Class_Hierarchy` -> add `vw_student_result[section]` and `vw_student_result[Student Display Label]` under it. Keep all three hierarchy levels in the same table; Power BI hierarchies cannot combine columns from different tables.
   - Use the student ID in the leaf label. `full_name` is not unique in this cohort, including same-class duplicates, so a name-only leaf can merge students and corrupt the displayed rank.
   - Add a **Matrix** (or **Clustered Bar Chart**):
     - **Rows / Y-axis:** `Class_Hierarchy` (`class_code` > `section` > `student_id - full_name`)
     - **Values:** `Avg Marks`, `Pass Rate %`, `Class Rank (Dense)`
   - Turn on the **Drill-Down (down-arrow)** icon on the visual header so teachers/HODs can click from `CSE-S3-A` -> `A` -> individual students.

4. **Bottom Right — Topper Table (Table Visual):**
   - **Source:** `vw_toppers` (add local visual filter or slicer for `topper_scope` = `CLASS_TOPPER` / `SUBJECT_TOPPER`)
   - **Columns:** `topper_scope`, `class_code`, `subject_name`, `student_id`, `full_name`, `score_value`, `percentage_score`, `grade`, `topper_rank`
   - **Formatting:** Sort by `topper_scope` ASC, `class_code` ASC, `topper_rank` ASC; highlight `topper_rank = 1` in soft gold `#FEF3C7` (clearly displays tied toppers `STU001` & `STU002` in `CSE-S3-A`!).

---

## Page 3: Attendance (~10 mins)

**Header:** *"Attendance Compliance & At-Risk Monitoring"*.

1. **Top KPI Strip (3 Cards):** `Attendance %`, `Low Attendance Count`, `Absent Count`.

2. **Left Half — Low-Attendance List (Table Visual):**
   - **Source:** `vw_low_attendance` (14 students `< 75.0%`, including `74.90%` borderline cases)
   - **Columns:** `class_code`, `student_id`, `roll_no`, `full_name`, `classes_attended`, `classes_held`, `overall_attendance_pct`, `attendance_shortage_pct`, `diagnostic_avg_marks`, `overall_pass_status`
   - **Formatting:** Conditional formatting on `overall_attendance_pct` (light red `#FEE2E2` background, dark red `#991B1B` font), sorted by `overall_attendance_pct` DESC so `74.90%` borderline cases appear right at the top.

3. **Right Half — Attendance vs Marks Scatter Plot (Scatter Chart):**
   - **Source:** `vw_student_result`
   - **Values (Details):** `vw_student_result[student_id]`
   - **X-axis:** `vw_student_result[overall_attendance_pct]` (set range `50%` to `100%`)
   - **Y-axis:** `vw_student_result[avg_valid_marks]` (set range `30` to `100`)
   - **Legend:** `vw_student_result[overall_pass_status]` (`PASS` green, `FAIL` orange, `DETAINED` red, `ABSENT` purple, `INVALID_MARK` gray)
   - **Tooltips:** `full_name`, `class_code`, `overall_grade`, `classes_attended`, `classes_held`
   - **Analytics Pane Reference Lines:**
     - Vertical Constant Line at `75` (`"75% Min Attendance"`)
     - Horizontal Constant Line at `40` (`"40 Pass Marks"`)
   - Look at the top-left quadrant (`< 75%` attendance & `>= 40` marks): immediately highlights high-scoring detained students like `STU012` (`85.00` marks, `74.90%` attendance)!

---

## Final 3-Minute Polish

- Turn on **Visual Borders** (`#E2E8F0`), **Rounded Corners** (`8px`), and consistent page titles.
- Test clicking `CSE-S3-A`, `low_attendance_flag = Y`, and drilling down `Class > Section > Student` to verify all cards, scatter points, and topper ties respond cleanly.
- Save as `/powerbi/student_performance_dashboard.pbix`.

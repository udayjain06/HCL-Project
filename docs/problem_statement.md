# Problem Statement: Student Performance and Attendance Dashboard

**Project:** Student Performance and Attendance Dashboard  
**Author:** Uday Jain (GitHub: `udayjain06`)  
**Domain:** HR & Education  
**Tech Stack:** Python (`pandas`), Oracle SQL + PL/SQL, Power BI  

---

## 1. Problem Background

Academic departments in colleges often record student examination marks and daily/monthly attendance in separate spreadsheets or disconnected registers. This fragmented workflow creates several recurring issues:

- **Siloed Data:** Attendance logs and subject-wise exam scores live in different files with inconsistent student IDs, subject codes, or date formats, making combined analysis slow and manual.
- **Dirty & Ambiguous Records:** Raw sheets frequently contain trailing spaces, mixed casing, duplicate rows, out-of-range scores, and ambiguous absent indicators (such as `"AB"`, `"Absent"`, `"-"`, or blanks) that are mistakenly treated as `0` in simple Excel averages.
- **Manual & Inconsistent Grading:** Calculating letter grades, enforcing minimum attendance thresholds (such as 75%), breaking score ties for class ranks, and flagging at-risk students manually is error-prone and hard to audit.
- **Lack of Actionable Visibility:** Faculty, Heads of Department (HODs), and academic administrators lack a single dashboard to monitor pass rates, attendance compliance, class/subject toppers, and students needing early academic intervention.

---

## 2. Objectives

1. **Standardize and Clean Data (Python / `pandas`):**  
   Build a reproducible pipeline (using fixed random seed `42`) to validate, clean, standardize, and merge raw student marks and attendance datasets into clean dimensional and fact tables.
2. **Automate Grading & Ranking Logic (Oracle SQL + PL/SQL):**  
   Model the cleaned data in an analytical star schema and implement an Oracle PL/SQL procedure to assign grades, enforce attendance-shortage eligibility rules, compute `DENSE_RANK` rankings, and classify pass/fail/absent/detained statuses consistently.
3. **Deliver Decision-Ready Analytics (Power BI):**  
   Design an interactive Power BI dashboard surfacing class results, subject-wise pass rates, attendance trends, low-attendance alerts, and class/subject toppers.
4. **Ensure Metric Integrity:**  
   Preserve `NULL` for absent marks (never converting absence to `0` in average calculations) and expose clear, documented KPI rules.

---

## 3. Scope

### In Scope
- Reproducible synthetic raw datasets (generated with `seed = 42`) simulating realistic college data quality issues (duplicates, whitespace, inconsistent casing, absent markers, low attendance, tied scores).
- Python (`pandas`) cleaning, validation, deduplication, and star-schema table generation into `/data/clean`.
- Oracle SQL DDL for star schema tables (`DIM_STUDENT`, `DIM_SUBJECT`, `DIM_CLASS`, `DIM_DATE`, `FACT_MARKS`, `FACT_ATTENDANCE`) and PL/SQL grading/ranking stored procedure.
- Power BI data model design, DAX measures, and visual dashboard layouts for class results and attendance monitoring.
- Project documentation covering KPIs, grading rules, schema design, and verification steps.

### Out of Scope
- Live integration with external university ERP, LMS, or biometric hardware APIs.
- Student fees, hostel allocation, timetable scheduling, or faculty payroll workflows.
- Predictive machine-learning models (e.g., dropout forecasting).
- Real student Personally Identifiable Information (PII); all data used in the project is synthetic.

---

## 4. Target Users & Needs

| User Role | Primary Responsibilities | Key Questions Answered by the Dashboard |
| :--- | :--- | :--- |
| **Teacher (Faculty / Class Coordinator)** | Teaches assigned subjects, tracks daily attendance, conducts assessments, counsels students. | - Which students in my subject scored below the pass mark or were absent?<br>- Who has attendance below 75% and needs an early warning?<br>- What is the average score and mark distribution for my class? |
| **HOD (Head of Department)** | Oversees department academic quality, compares sections/subjects, reviews semester outcomes. | - Which subjects or sections have the lowest pass rates or highest absenteeism?<br>- How does attendance correlate with exam performance across classes?<br>- Who are the class and subject toppers? |
| **Admin (Exam Cell / Academic Admin)** | Finalizes grade sheets, enforces attendance eligibility rules, publishes official rankings and reports. | - Which students are detained/ineligible due to attendance shortage?<br>- Are final grades, pass rates, and tied ranks calculated consistently according to policy?<br>- Are clean summary tables ready for institutional reporting? |

---

## 5. Assumptions

1. **Scale & Normalization:** All subject scores are evaluated on a 0–100 scale (or normalized to a 0–100 percentage using `max_marks` when subjects differ).
2. **Absent Representation:** An absent exam attempt is represented as `NULL` in `marks_obtained` (with `is_absent = 'Y'`). It is **not** stored as `0` and is excluded from average calculations.
3. **Configurable Attendance Threshold:** The minimum required attendance percentage defaults to **75.0%**, stored as a configurable parameter in Python and PL/SQL rather than a hard-coded constant.
4. **Tie Handling:** Student rankings use `DENSE_RANK` (descending by score/total), meaning tied students share the same rank and the next distinct score receives the immediately following integer rank without gaps.
5. **Reproducibility:** Any synthetic dataset generation and sampling uses random seed `42` so outputs remain identical across repeated runs.
6. **Database Execution Environment:** SQL and PL/SQL scripts follow standard Oracle Database syntax; if no local Oracle instance is available during verification, scripts are documented and explicitly marked `NOT EXECUTED` until run on an Oracle server.

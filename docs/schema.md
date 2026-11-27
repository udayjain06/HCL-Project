# Star Schema Design

This project models student performance and attendance using a **Star Schema** with four conformed dimension tables (`DIM_STUDENT`, `DIM_SUBJECT`, `DIM_CLASS`, `DIM_DATE`) and two fact tables (`FACT_MARKS`, `FACT_ATTENDANCE`).

---

## 1. Mermaid ER Diagram

```mermaid
erDiagram
    DIM_STUDENT {
        NUMBER_10 student_key PK
        VARCHAR2_20 student_id UK
        VARCHAR2_20 roll_no
        VARCHAR2_100 full_name
        VARCHAR2_10 gender
        VARCHAR2_120 email
        NUMBER_4 admission_year
        VARCHAR2_20 student_status
    }

    DIM_SUBJECT {
        NUMBER_10 subject_key PK
        VARCHAR2_20 subject_code UK
        VARCHAR2_100 subject_name
        VARCHAR2_60 department
        NUMBER_2 credits
        NUMBER_5_2 max_marks
        NUMBER_5_2 pass_marks
    }

    DIM_CLASS {
        NUMBER_10 class_key PK
        VARCHAR2_20 class_code UK
        VARCHAR2_60 department
        NUMBER_2 semester
        VARCHAR2_10 section
        VARCHAR2_15 academic_year
        VARCHAR2_100 class_coordinator
    }

    DIM_DATE {
        NUMBER_8 date_key PK
        DATE full_date UK
        NUMBER_2 day_num
        NUMBER_2 month_num
        VARCHAR2_15 month_name
        NUMBER_1 quarter_num
        NUMBER_4 year_num
        VARCHAR2_20 academic_term
    }

    FACT_MARKS {
        NUMBER_12 marks_key PK
        NUMBER_10 student_key FK
        NUMBER_10 subject_key FK
        NUMBER_10 class_key FK
        NUMBER_8 date_key FK
        VARCHAR2_30 exam_type
        NUMBER_5_2 marks_obtained
        NUMBER_5_2 max_marks
        NUMBER_5_2 percentage_score
        CHAR_1 is_absent
        VARCHAR2_5 grade
        VARCHAR2_15 pass_status
        NUMBER_5 subject_rank
    }

    FACT_ATTENDANCE {
        NUMBER_12 attendance_key PK
        NUMBER_10 student_key FK
        NUMBER_10 subject_key FK
        NUMBER_10 class_key FK
        NUMBER_8 date_key FK
        NUMBER_4 classes_held
        NUMBER_4 classes_attended
        NUMBER_5_2 attendance_pct
        CHAR_1 low_attendance_flag
    }

    DIM_STUDENT ||--o{ FACT_MARKS : "earns"
    DIM_SUBJECT ||--o{ FACT_MARKS : "assessed_in"
    DIM_CLASS   ||--o{ FACT_MARKS : "belongs_to"
    DIM_DATE    ||--o{ FACT_MARKS : "recorded_on"

    DIM_STUDENT ||--o{ FACT_ATTENDANCE : "attends"
    DIM_SUBJECT ||--o{ FACT_ATTENDANCE : "tracked_for"
    DIM_CLASS   ||--o{ FACT_ATTENDANCE : "scheduled_in"
    DIM_DATE    ||--o{ FACT_ATTENDANCE : "logged_on"
```

---

## 2. Table Specifications, Keys, and Oracle Datatypes

### Dimension Tables

#### `DIM_STUDENT`
Stores unique student profile attributes.
- **Primary Key:** `student_key`
- **Unique Business Key:** `student_id`

| Column | Oracle Datatype | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `student_key` | `NUMBER(10)` | `PK`, `NOT NULL` | Surrogate primary key |
| `student_id` | `VARCHAR2(20)` | `UNIQUE`, `NOT NULL` | Institutional student ID (e.g., `STU2025001`) |
| `roll_no` | `VARCHAR2(20)` | `NOT NULL` | Class roll number |
| `full_name` | `VARCHAR2(100)` | `NOT NULL` | Standardized student name (Title Case) |
| `gender` | `VARCHAR2(10)` | `NULL` | Gender (`Male`, `Female`, `Other`) |
| `email` | `VARCHAR2(120)` | `NULL` | Synthetic academic email address |
| `admission_year` | `NUMBER(4)` | `NOT NULL` | Admission cohort year (e.g., `2024`) |
| `student_status` | `VARCHAR2(20)` | `NOT NULL` | `ACTIVE` or `INACTIVE` |

---

#### `DIM_SUBJECT`
Stores academic subject catalog details and grading thresholds.
- **Primary Key:** `subject_key`
- **Unique Business Key:** `subject_code`

| Column | Oracle Datatype | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `subject_key` | `NUMBER(10)` | `PK`, `NOT NULL` | Surrogate primary key |
| `subject_code` | `VARCHAR2(20)` | `UNIQUE`, `NOT NULL` | Subject code (e.g., `CS301`) |
| `subject_name` | `VARCHAR2(100)` | `NOT NULL` | Full subject title (e.g., `Database Management Systems`) |
| `department` | `VARCHAR2(60)` | `NOT NULL` | Offering department |
| `credits` | `NUMBER(2)` | `NOT NULL` | Course credit hours |
| `max_marks` | `NUMBER(5,2)` | `NOT NULL` | Maximum marks (default `100.00`) |
| `pass_marks` | `NUMBER(5,2)` | `NOT NULL` | Minimum passing marks (default `40.00`) |

---

#### `DIM_CLASS`
Stores class, section, semester, and academic year metadata.
- **Primary Key:** `class_key`
- **Unique Business Key:** `class_code`

| Column | Oracle Datatype | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `class_key` | `NUMBER(10)` | `PK`, `NOT NULL` | Surrogate primary key |
| `class_code` | `VARCHAR2(20)` | `UNIQUE`, `NOT NULL` | Class identifier (e.g., `CSE-S3-A`) |
| `department` | `VARCHAR2(60)` | `NOT NULL` | Department name (e.g., `Computer Science`) |
| `semester` | `NUMBER(2)` | `NOT NULL` | Semester number (`1`–`8`) |
| `section` | `VARCHAR2(10)` | `NOT NULL` | Section label (`A`, `B`, `C`) |
| `academic_year` | `VARCHAR2(15)` | `NOT NULL` | Academic year (e.g., `2025-2026`) |
| `class_coordinator` | `VARCHAR2(100)` | `NULL` | Faculty coordinator name |

---

#### `DIM_DATE`
Conformed calendar dimension supporting monthly, quarterly, and term-level rollups.
- **Primary Key:** `date_key`
- **Unique Key:** `full_date`

| Column | Oracle Datatype | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `date_key` | `NUMBER(8)` | `PK`, `NOT NULL` | Integer date key in `YYYYMMDD` format (e.g., `20260415`) |
| `full_date` | `DATE` | `UNIQUE`, `NOT NULL` | Calendar date |
| `day_num` | `NUMBER(2)` | `NOT NULL` | Day of month (`1`–`31`) |
| `month_num` | `NUMBER(2)` | `NOT NULL` | Month number (`1`–`12`) |
| `month_name` | `VARCHAR2(15)` | `NOT NULL` | Full month name (e.g., `April`) |
| `quarter_num` | `NUMBER(1)` | `NOT NULL` | Calendar quarter (`1`–`4`) |
| `year_num` | `NUMBER(4)` | `NOT NULL` | 4-digit year |
| `academic_term` | `VARCHAR2(20)` | `NOT NULL` | Term label (e.g., `Odd Sem` / `Even Sem`) |

---

### Fact Tables

#### `FACT_MARKS`
**Grain:** One row per student × subject × class × exam date (`exam_type`).  
- **Primary Key:** `marks_key`  
- **Foreign Keys:** `student_key` -> `DIM_STUDENT`, `subject_key` -> `DIM_SUBJECT`, `class_key` -> `DIM_CLASS`, `date_key` -> `DIM_DATE`

| Column | Oracle Datatype | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `marks_key` | `NUMBER(12)` | `PK`, `NOT NULL` | Surrogate primary key |
| `student_key` | `NUMBER(10)` | `FK`, `NOT NULL` | References `DIM_STUDENT(student_key)` |
| `subject_key` | `NUMBER(10)` | `FK`, `NOT NULL` | References `DIM_SUBJECT(subject_key)` |
| `class_key` | `NUMBER(10)` | `FK`, `NOT NULL` | References `DIM_CLASS(class_key)` |
| `date_key` | `NUMBER(8)` | `FK`, `NOT NULL` | References `DIM_DATE(date_key)` (assessment date) |
| `exam_type` | `VARCHAR2(30)` | `NOT NULL` | Assessment type (e.g., `Final`, `Midterm`, `Consolidated`) |
| `marks_obtained` | `NUMBER(5,2)` | `NULL` | Score earned; strictly `NULL` when `is_absent = 'Y'` |
| `max_marks` | `NUMBER(5,2)` | `NOT NULL` | Maximum possible marks for the assessment |
| `percentage_score` | `NUMBER(5,2)` | `NULL` | Normalized `(marks_obtained / max_marks) * 100`; `NULL` if absent |
| `is_absent` | `CHAR(1)` | `NOT NULL`, `CHECK IN ('Y','N')` | `'Y'` if student was absent, `'N'` otherwise |
| `grade` | `VARCHAR2(5)` | `NULL` | Assigned by PL/SQL (`O`, `A+`, `A`, `B`, `C`, `D`, `F`) |
| `pass_status` | `VARCHAR2(15)` | `NULL` | `PASS`, `FAIL`, `ABSENT`, or `DETAINED` |
| `subject_rank` | `NUMBER(5)` | `NULL` | Subject rank computed via `DENSE_RANK`; `NULL` if absent |

---

#### `FACT_ATTENDANCE`
**Grain:** One row per student × subject × class × attendance period date (`date_key`).  
- **Primary Key:** `attendance_key`  
- **Foreign Keys:** `student_key` -> `DIM_STUDENT`, `subject_key` -> `DIM_SUBJECT`, `class_key` -> `DIM_CLASS`, `date_key` -> `DIM_DATE`

| Column | Oracle Datatype | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `attendance_key` | `NUMBER(12)` | `PK`, `NOT NULL` | Surrogate primary key |
| `student_key` | `NUMBER(10)` | `FK`, `NOT NULL` | References `DIM_STUDENT(student_key)` |
| `subject_key` | `NUMBER(10)` | `FK`, `NOT NULL` | References `DIM_SUBJECT(subject_key)` |
| `class_key` | `NUMBER(10)` | `FK`, `NOT NULL` | References `DIM_CLASS(class_key)` |
| `date_key` | `NUMBER(8)` | `FK`, `NOT NULL` | References `DIM_DATE(date_key)` (period end or session date) |
| `classes_held` | `NUMBER(4)` | `NOT NULL` | Total classes conducted (`> 0`) |
| `classes_attended` | `NUMBER(4)` | `NOT NULL` | Classes attended (`0 <= classes_attended <= classes_held`) |
| `attendance_pct` | `NUMBER(5,2)` | `NOT NULL` | `(classes_attended / classes_held) * 100` |
| `low_attendance_flag` | `CHAR(1)` | `NOT NULL`, `CHECK IN ('Y','N')` | `'Y'` when `attendance_pct < 75.0` (configurable threshold), else `'N'` |

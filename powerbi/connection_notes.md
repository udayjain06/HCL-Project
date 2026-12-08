# Power BI Data Connection Notes

Power BI Desktop can connect to this project in two ways:
1. **Local Exported CSVs** (`/powerbi/data/*.csv`) — fastest setup, zero database dependencies.
2. **Live Oracle Database** (views in `/sql/05_views.sql`) — enterprise setup once Oracle is running.

---

## Option A: Connect to Exported CSVs (Recommended for Quick Build)

1. Run the export script from the repository root:
   ```powershell
   python powerbi/export_for_powerbi.py
   ```
   This generates the view-equivalent CSVs in `/powerbi/data/`:
   - `dim_class.csv`, `dim_subject.csv`, `dim_attendance_flag.csv`, `dim_grade.csv`
   - `vw_student_result.csv`, `vw_class_summary.csv`, `vw_low_attendance.csv`, `vw_toppers.csv`, `vw_subject_marks_detail.csv`
2. In **Power BI Desktop**:
   - Click **Home -> Get Data -> Text/CSV**.
   - Select each CSV from `D:\HCL Project\HCL-Project06\powerbi\data\`.
   - Confirm **File Origin** = `65001: Unicode (UTF-8)` and **Delimiter** = `Comma`.
3. **Important Null Check:** In Power Query, ensure empty cells in `marks_obtained` remain `null` (do **not** use *Replace Values -> null -> 0*), so absent students never distort averages.
4. **Tip for Portability:** Create a Power Query parameter `DataFolderPath` (`Home -> Manage Parameters -> New Parameter`) pointing to your `/powerbi/data` folder so switching machines only requires updating one parameter.

---

## Option B: Connect to Oracle Database (Production / Lab Setup)

If you execute `/sql/01_ddl.sql` through `/sql/06_validation.sql` on an Oracle instance (Oracle XE, Oracle 19c/21c, or Oracle Cloud), Power BI Desktop can query the views directly.

### Prerequisites
- Match bitness: Power BI Desktop is **64-bit**, so install **64-bit Oracle Client / ODAC (ODP.NET)** or **64-bit Oracle ODBC Driver**.
- Restart Power BI Desktop after installing ODAC/ODP.NET.

### Method 1: Native Oracle Database Connector (Preferred)
1. Click **Home -> Get Data -> Database -> Oracle database**.
2. Enter **Server** using Easy Connect syntax (no `tnsnames.ora` required):
   ```text
   localhost:1521/XEPDB1
   ```
   *(Or use your TNS service alias if `TNS_ADMIN` is configured.)*
3. Choose **Data Connectivity mode**:
   - **Import** *(Recommended)*: Fast in-memory VertiPaq visuals; supports full DAX (`RANKX`, `CONCATENATEX`).
   - **DirectQuery**: Live queries against Oracle; some DAX functions are restricted.
4. Enter your Oracle schema username and password (**Database** authentication tab).
5. In the **Navigator**, select the five reporting views created by `/sql/05_views.sql` plus dimensions:
   - `VW_STUDENT_RESULT`
   - `VW_CLASS_SUMMARY`
   - `VW_LOW_ATTENDANCE`
   - `VW_TOPPERS`
   - `VW_SUBJECT_MARKS_DETAIL`
   - `DIM_CLASS` and `DIM_SUBJECT` for slicers.
   - Also load `dim_attendance_flag.csv` and `dim_grade.csv` from the repository as small local dimensions; these are not Oracle views. The detail view includes the subject-grain measures and attendance needed by the dashboard.

### Method 2: ODBC Connector (Alternative)
1. Open **ODBC Data Sources (64-bit)** in Windows and add a **System DSN** using **Oracle in OraClient19Home1** (or Instant Client ODBC driver).
2. Test the connection with `Service Name` (`localhost:1521/XEPDB1`) and schema credentials.
3. In Power BI Desktop: **Get Data -> Other -> ODBC -> Select your DSN -> Load views**.

### Common Oracle Connection Troubleshooting
- **`Oracle client not found / ORA-12154`:** Verify 64-bit ODAC is installed (not 32-bit) and use Easy Connect (`host:1521/service_name`) to bypass `tnsnames.ora` path issues.
- **Permission error on views:** Ensure the Power BI database user has `SELECT` privilege on all five views: `VW_STUDENT_RESULT`, `VW_CLASS_SUMMARY`, `VW_LOW_ATTENDANCE`, `VW_TOPPERS`, and `VW_SUBJECT_MARKS_DETAIL`.

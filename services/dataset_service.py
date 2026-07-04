"""Dataset upload, validation, and import service."""
import os
import pandas as pd
from werkzeug.utils import secure_filename

from config import Config
from services.ml_service import clean_dataframe, normalize_columns, COLUMN_MAP
from utils.db import execute_query, get_db_connection
from utils.validators import allowed_file

REQUIRED_COLUMNS = list(COLUMN_MAP.keys())


def get_missing_values_summary():
    try:
        rows = execute_query("SELECT * FROM placement_dataset", fetch_all=True) or []
        if not rows:
            return {}
        df = pd.DataFrame(rows)
        summary = {}
        for col in df.columns:
            null_count = int(df[col].isna().sum()) + int((df[col] == "").sum() if df[col].dtype == object else 0)
            if null_count > 0:
                summary[col] = null_count
        return summary
    except Exception:
        return {}


def get_dataset_quality():
    stats = execute_query("SELECT COUNT(*) AS cnt FROM placement_dataset", fetch_one=True)
    total = stats["cnt"] if stats else 0
    if total == 0:
        return 0
    missing = get_missing_values_summary()
    missing_cells = sum(missing.values())
    total_cells = total * 22
    quality = max(0, 100 - (missing_cells / max(total_cells, 1) * 100))
    return round(quality, 1)


def process_upload(file, uploaded_by):
    if not file or not file.filename:
        return {"success": False, "errors": ["No file selected."]}

    if not allowed_file(file.filename, Config.ALLOWED_DATASET_EXTENSIONS):
        return {"success": False, "errors": ["Only CSV and XLSX files are allowed."]}

    os.makedirs(Config.UPLOAD_DATASET_FOLDER, exist_ok=True)
    filename = secure_filename(file.filename)
    filepath = os.path.join(Config.UPLOAD_DATASET_FOLDER, filename)
    file.save(filepath)

    try:
        if filename.lower().endswith(".csv"):
            df = pd.read_csv(filepath)
        else:
            df = pd.read_excel(filepath)
    except Exception as exc:
        return {"success": False, "errors": [f"Failed to read file: {exc}"]}

    df.columns = [str(c).strip().lower() for c in df.columns]
    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_cols:
        return {
            "success": False,
            "errors": [f"Missing required columns: {', '.join(missing_cols)}"],
        }

    df = clean_dataframe(df)
    total = len(df)
    imported = 0
    failed = 0
    errors = []

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        for idx, row in df.iterrows():
            try:
                cursor.execute(
                    """
                    INSERT INTO placement_dataset (
                        student_id, department, cgpa, tenth_percentage, twelfth_percentage,
                        semester_gpa, backlogs, programming_score, technical_skill_score,
                        communication_score, aptitude_score, logical_reasoning,
                        projects, internships, certifications, hackathons,
                        leadership_score, attendance, resume_score,
                        placement_status, expected_salary, company_type
                    ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                    """,
                    (
                        str(row.get("student_id", f"STU{idx}")),
                        str(row.get("department", "")),
                        float(row.get("cgpa", 0)),
                        float(row.get("tenth_percentage", 0)),
                        float(row.get("twelfth_percentage", 0)),
                        float(row.get("semester_gpa", 0)),
                        int(row.get("backlogs", 0)),
                        int(row.get("programming_score", 0)),
                        int(row.get("technical_skill_score", 0)),
                        int(row.get("communication_score", 0)),
                        int(row.get("aptitude_score", 0)),
                        int(row.get("logical_reasoning", 0)),
                        int(row.get("projects", 0)),
                        int(row.get("internships", 0)),
                        int(row.get("certifications", 0)),
                        int(row.get("hackathons", 0)),
                        int(row.get("leadership_score", 0)),
                        float(row.get("attendance", 0)),
                        int(row.get("resume_score", 0)),
                        int(row.get("placement_status", 0)),
                        float(row.get("expected_salary", 0)),
                        str(row.get("company_type", "")),
                    ),
                )
                imported += 1
            except Exception as row_err:
                failed += 1
                if len(errors) < 5:
                    errors.append(f"Row {idx + 2}: {row_err}")
        conn.commit()
    finally:
        cursor.close()
        conn.close()

    return {
        "success": True,
        "filename": filename,
        "total_records": total,
        "imported_records": imported,
        "failed_records": failed,
        "errors": errors,
        "uploaded_by": uploaded_by,
    }


def log_upload(result, model_accuracy=0):
    execute_query(
        """
        INSERT INTO dataset_uploads
        (filename, total_records, imported_records, failed_records, model_accuracy, uploaded_by)
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (
            result.get("filename", ""),
            result.get("total_records", 0),
            result.get("imported_records", 0),
            result.get("failed_records", 0),
            model_accuracy,
            result.get("uploaded_by", "admin"),
        ),
        commit=True,
    )


def export_dataset(format_type="csv"):
    rows = execute_query("SELECT * FROM placement_dataset", fetch_all=True) or []
    if not rows:
        return None
    df = pd.DataFrame(rows)
    drop_cols = [c for c in ["id", "created_at"] if c in df.columns]
    df = df.drop(columns=drop_cols, errors="ignore")
    return df


def delete_dataset():
    execute_query("DELETE FROM placement_dataset", commit=True)
    model_path = Config.MODEL_PATH
    if os.path.exists(model_path):
        os.remove(model_path)
    return True


def replace_dataset(file, uploaded_by):
    delete_dataset()
    return process_upload(file, uploaded_by)

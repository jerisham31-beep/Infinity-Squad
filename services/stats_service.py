"""Statistics and dashboard aggregation service."""
from utils.db import execute_query


def _safe_float(value, default=0.0):
    try:
        return float(value) if value is not None else default
    except (TypeError, ValueError):
        return default


def count_registered_users():
    row = execute_query("SELECT COUNT(*) AS cnt FROM students", fetch_one=True)
    return row["cnt"] if row else 0


def count_student_profiles():
    row = execute_query("SELECT COUNT(*) AS cnt FROM student_profile", fetch_one=True)
    return row["cnt"] if row else 0


def count_resume_analyses():
    try:
        row = execute_query("SELECT COUNT(*) AS cnt FROM resume_analysis", fetch_one=True)
        return row["cnt"] if row else 0
    except Exception:
        return 0


def get_avg_cgpa():
    row = execute_query(
        "SELECT AVG(cgpa) AS avg_cgpa FROM student_profile WHERE cgpa IS NOT NULL",
        fetch_one=True,
    )
    return round(_safe_float(row["avg_cgpa"] if row else 0), 2)


def get_avg_resume_score():
    row = execute_query(
        "SELECT AVG(resume_score) AS avg_score FROM student_profile WHERE resume_score IS NOT NULL",
        fetch_one=True,
    )
    if row and row["avg_score"]:
        return round(_safe_float(row["avg_score"]), 1)
    row = execute_query(
        "SELECT AVG(resume_score) AS avg_score FROM placement_dataset WHERE resume_score IS NOT NULL",
        fetch_one=True,
    )
    return round(_safe_float(row["avg_score"] if row else 0), 1)


def get_dataset_stats():
    try:
        total = execute_query("SELECT COUNT(*) AS cnt FROM placement_dataset", fetch_one=True)
        placed = execute_query(
            "SELECT COUNT(*) AS cnt FROM placement_dataset WHERE placement_status=1",
            fetch_one=True,
        )
        not_placed = execute_query(
            "SELECT COUNT(*) AS cnt FROM placement_dataset WHERE placement_status=0",
            fetch_one=True,
        )
        avg_cgpa = execute_query(
            "SELECT AVG(cgpa) AS v FROM placement_dataset WHERE cgpa IS NOT NULL",
            fetch_one=True,
        )
        avg_resume = execute_query(
            "SELECT AVG(resume_score) AS v FROM placement_dataset WHERE resume_score IS NOT NULL",
            fetch_one=True,
        )
        dept = execute_query(
            """
            SELECT department, COUNT(*) AS cnt
            FROM placement_dataset
            GROUP BY department
            ORDER BY cnt DESC
            """,
            fetch_all=True,
        )
        total_cnt = total["cnt"] if total else 0
        placed_cnt = placed["cnt"] if placed else 0
        placement_pct = round((placed_cnt / total_cnt * 100), 1) if total_cnt else 0
        return {
            "total_students": total_cnt,
            "placed_students": placed_cnt,
            "not_placed_students": not_placed["cnt"] if not_placed else 0,
            "avg_cgpa": round(_safe_float(avg_cgpa["v"] if avg_cgpa else 0), 2),
            "avg_resume_score": round(_safe_float(avg_resume["v"] if avg_resume else 0), 1),
            "department_distribution": dept or [],
            "placement_percentage": placement_pct,
        }
    except Exception:
        return {
            "total_students": 0,
            "placed_students": 0,
            "not_placed_students": 0,
            "avg_cgpa": 0,
            "avg_resume_score": 0,
            "department_distribution": [],
            "placement_percentage": 0,
        }


def get_home_stats(model_accuracy=0):
    ds = get_dataset_stats()
    return {
        "total_students": max(ds["total_students"], count_student_profiles()),
        "registered_users": count_registered_users(),
        "avg_cgpa": get_avg_cgpa() or ds["avg_cgpa"],
        "placement_percentage": ds["placement_percentage"],
        "model_accuracy": model_accuracy,
        "resume_analyzed": count_resume_analyses(),
        "active_users": count_registered_users(),
    }


def get_admin_stats(model_accuracy=0):
    ds = get_dataset_stats()
    top_skills = execute_query(
        """
        SELECT 'Programming' AS skill, AVG(programming_score) AS score FROM placement_dataset
        UNION ALL
        SELECT 'Technical', AVG(technical_skill_score) FROM placement_dataset
        UNION ALL
        SELECT 'Communication', AVG(communication_score) FROM placement_dataset
        UNION ALL
        SELECT 'Aptitude', AVG(aptitude_score) FROM placement_dataset
        UNION ALL
        SELECT 'Logical Reasoning', AVG(logical_reasoning) FROM placement_dataset
        """,
        fetch_all=True,
    ) or []

    company_dist = execute_query(
        """
        SELECT company_type, COUNT(*) AS cnt
        FROM placement_dataset
        WHERE company_type IS NOT NULL AND company_type != ''
        GROUP BY company_type
        ORDER BY cnt DESC
        LIMIT 10
        """,
        fetch_all=True,
    ) or []

    upload_history = execute_query(
        """
        SELECT filename, total_records, imported_records, failed_records,
               model_accuracy, uploaded_by, uploaded_at
        FROM dataset_uploads
        ORDER BY uploaded_at DESC
        LIMIT 10
        """,
        fetch_all=True,
    ) or []

    return {
        **ds,
        "registered_users": count_registered_users(),
        "model_accuracy": model_accuracy,
        "top_skills": sorted(top_skills, key=lambda x: _safe_float(x.get("score")), reverse=True),
        "weakest_skills": sorted(top_skills, key=lambda x: _safe_float(x.get("score"))),
        "company_distribution": company_dist,
        "upload_history": upload_history,
    }


def calculate_profile_completion(profile):
    if not profile:
        return 0
    fields = [
        "fullname", "reg_no", "department", "year_of_study", "cgpa",
        "tenth_percentage", "twelfth_percentage", "backlogs",
        "programming_skills", "technical_skills", "soft_skills",
        "communication_score", "aptitude_score", "logical_reasoning",
        "projects", "internships", "hackathons", "certifications",
        "leadership_score", "attendance", "github_url", "linkedin_url",
        "resume_path", "semester_gpa",
    ]
    filled = 0
    for field in fields:
        val = profile.get(field)
        if val is not None and str(val).strip() not in ("", "0", "0.0"):
            filled += 1
    return int((filled / len(fields)) * 100)

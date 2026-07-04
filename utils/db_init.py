"""Database initialization and migrations."""
from werkzeug.security import generate_password_hash
from utils.db import get_db_connection


MIGRATIONS = [
    "ALTER TABLE students ADD COLUMN role ENUM('student','admin') DEFAULT 'student'",
    "ALTER TABLE students ADD COLUMN is_active TINYINT(1) DEFAULT 1",
    "ALTER TABLE students ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP",
    "ALTER TABLE student_profile ADD COLUMN semester_gpa DECIMAL(4,2)",
    "ALTER TABLE student_profile ADD COLUMN programming_score INT DEFAULT 0",
    "ALTER TABLE student_profile ADD COLUMN technical_skill_score INT DEFAULT 0",
    "ALTER TABLE student_profile ADD COLUMN communication_score INT DEFAULT 0",
    "ALTER TABLE student_profile ADD COLUMN aptitude_score INT DEFAULT 0",
    "ALTER TABLE student_profile ADD COLUMN logical_reasoning INT DEFAULT 0",
    "ALTER TABLE student_profile ADD COLUMN hackathons TEXT",
    "ALTER TABLE student_profile ADD COLUMN leadership_score INT DEFAULT 0",
    "ALTER TABLE student_profile ADD COLUMN attendance DECIMAL(5,2) DEFAULT 85",
    "ALTER TABLE student_profile ADD COLUMN resume_score INT DEFAULT 0",
    "ALTER TABLE student_profile ADD COLUMN github_url VARCHAR(255)",
    "ALTER TABLE student_profile ADD COLUMN linkedin_url VARCHAR(255)",
    "ALTER TABLE student_profile ADD COLUMN resume_path VARCHAR(255)",
    "ALTER TABLE student_profile ADD COLUMN profile_completion INT DEFAULT 0",
    "ALTER TABLE student_profile ADD COLUMN expected_salary DECIMAL(10,2)",
    "ALTER TABLE student_profile ADD COLUMN updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP",
]


def init_database():
    """Create tables and run safe migrations."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INT AUTO_INCREMENT PRIMARY KEY,
                fullname VARCHAR(100) NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                username VARCHAR(50) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                role ENUM('student','admin') DEFAULT 'student',
                is_active TINYINT(1) DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS student_profile (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                fullname VARCHAR(100), reg_no VARCHAR(50), department VARCHAR(50),
                year_of_study INT, cgpa DECIMAL(4,2), tenth_percentage DECIMAL(5,2),
                twelfth_percentage DECIMAL(5,2), semester_gpa DECIMAL(4,2),
                backlogs INT DEFAULT 0, programming_skills TEXT, technical_skills TEXT,
                soft_skills TEXT, programming_score INT DEFAULT 0,
                technical_skill_score INT DEFAULT 0, communication_score INT DEFAULT 0,
                aptitude_score INT DEFAULT 0, logical_reasoning INT DEFAULT 0,
                certifications TEXT, internships TEXT, projects TEXT, hackathons TEXT,
                leadership_score INT DEFAULT 0, attendance DECIMAL(5,2) DEFAULT 85,
                resume_score INT DEFAULT 0, github_url VARCHAR(255), linkedin_url VARCHAR(255),
                resume_path VARCHAR(255), profile_completion INT DEFAULT 0,
                expected_salary DECIMAL(10,2),
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS placement_dataset (
                id INT AUTO_INCREMENT PRIMARY KEY,
                student_id VARCHAR(50), department VARCHAR(50), cgpa DECIMAL(4,2),
                tenth_percentage DECIMAL(5,2), twelfth_percentage DECIMAL(5,2),
                semester_gpa DECIMAL(4,2), backlogs INT DEFAULT 0,
                programming_score INT DEFAULT 0, technical_skill_score INT DEFAULT 0,
                communication_score INT DEFAULT 0, aptitude_score INT DEFAULT 0,
                logical_reasoning INT DEFAULT 0, projects INT DEFAULT 0,
                internships INT DEFAULT 0, certifications INT DEFAULT 0,
                hackathons INT DEFAULT 0, leadership_score INT DEFAULT 0,
                attendance DECIMAL(5,2), resume_score INT DEFAULT 0,
                placement_status TINYINT(1) DEFAULT 0, expected_salary DECIMAL(10,2),
                company_type VARCHAR(50),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS dataset_uploads (
                id INT AUTO_INCREMENT PRIMARY KEY,
                filename VARCHAR(255), total_records INT DEFAULT 0,
                imported_records INT DEFAULT 0, failed_records INT DEFAULT 0,
                model_accuracy DECIMAL(5,2) DEFAULT 0, uploaded_by VARCHAR(100),
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS resume_analysis (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(100), resume_score INT DEFAULT 0,
                ats_score INT DEFAULT 0, technical_score INT DEFAULT 0,
                communication_score INT DEFAULT 0, professional_score INT DEFAULT 0,
                missing_keywords TEXT, suggestions TEXT,
                analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()

        for migration in MIGRATIONS:
            try:
                cursor.execute(migration)
                conn.commit()
            except Exception:
                pass

        cursor.execute("SELECT id FROM students WHERE username='admin'")
        if not cursor.fetchone():
            admin_hash = generate_password_hash("Admin@123")
            cursor.execute(
                "INSERT INTO students (fullname, email, username, password, role) VALUES (%s,%s,%s,%s,'admin')",
                ("System Admin", "admin@placement.ai", "admin", admin_hash),
            )
            conn.commit()
    finally:
        cursor.close()
        conn.close()

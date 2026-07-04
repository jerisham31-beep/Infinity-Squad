-- Placement Prediction Database Schema
CREATE DATABASE IF NOT EXISTS placement_prediction;
USE placement_prediction;

CREATE TABLE IF NOT EXISTS students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    fullname VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    role ENUM('student', 'admin') DEFAULT 'student',
    is_active TINYINT(1) DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS student_profile (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    fullname VARCHAR(100),
    reg_no VARCHAR(50),
    department VARCHAR(50),
    year_of_study INT,
    cgpa DECIMAL(4,2),
    tenth_percentage DECIMAL(5,2),
    twelfth_percentage DECIMAL(5,2),
    semester_gpa DECIMAL(4,2),
    backlogs INT DEFAULT 0,
    programming_skills TEXT,
    technical_skills TEXT,
    soft_skills TEXT,
    programming_score INT DEFAULT 0,
    technical_skill_score INT DEFAULT 0,
    communication_score INT DEFAULT 0,
    aptitude_score INT DEFAULT 0,
    logical_reasoning INT DEFAULT 0,
    certifications TEXT,
    internships TEXT,
    projects TEXT,
    hackathons TEXT,
    leadership_score INT DEFAULT 0,
    attendance DECIMAL(5,2) DEFAULT 85,
    resume_score INT DEFAULT 0,
    github_url VARCHAR(255),
    linkedin_url VARCHAR(255),
    resume_path VARCHAR(255),
    profile_completion INT DEFAULT 0,
    expected_salary DECIMAL(10,2),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS placement_dataset (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(50),
    department VARCHAR(50),
    cgpa DECIMAL(4,2),
    tenth_percentage DECIMAL(5,2),
    twelfth_percentage DECIMAL(5,2),
    semester_gpa DECIMAL(4,2),
    backlogs INT DEFAULT 0,
    programming_score INT DEFAULT 0,
    technical_skill_score INT DEFAULT 0,
    communication_score INT DEFAULT 0,
    aptitude_score INT DEFAULT 0,
    logical_reasoning INT DEFAULT 0,
    projects INT DEFAULT 0,
    internships INT DEFAULT 0,
    certifications INT DEFAULT 0,
    hackathons INT DEFAULT 0,
    leadership_score INT DEFAULT 0,
    attendance DECIMAL(5,2),
    resume_score INT DEFAULT 0,
    placement_status TINYINT(1) DEFAULT 0,
    expected_salary DECIMAL(10,2),
    company_type VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS dataset_uploads (
    id INT AUTO_INCREMENT PRIMARY KEY,
    filename VARCHAR(255),
    total_records INT DEFAULT 0,
    imported_records INT DEFAULT 0,
    failed_records INT DEFAULT 0,
    model_accuracy DECIMAL(5,2) DEFAULT 0,
    uploaded_by VARCHAR(100),
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS resume_analysis (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100),
    resume_score INT DEFAULT 0,
    ats_score INT DEFAULT 0,
    technical_score INT DEFAULT 0,
    communication_score INT DEFAULT 0,
    professional_score INT DEFAULT 0,
    missing_keywords TEXT,
    suggestions TEXT,
    analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Seed admin user (password: Admin@123)
INSERT IGNORE INTO students (fullname, email, username, password, role)
VALUES ('System Admin', 'admin@placement.ai', 'admin', 'pbkdf2:sha256:600000$placeholder$hash', 'admin');

"""Resume analysis service."""
import os
import re
from utils.db import execute_query

ATS_KEYWORDS = [
    "python", "java", "javascript", "sql", "machine learning", "data structures",
    "algorithms", "project", "internship", "certification", "leadership",
    "communication", "teamwork", "github", "aws", "docker", "react", "node",
    "agile", "scrum", "problem solving", "analytics",
]

SECTION_KEYWORDS = {
    "education": ["education", "bachelor", "degree", "university", "college", "cgpa"],
    "skills": ["skills", "technical skills", "programming", "languages"],
    "projects": ["project", "portfolio", "built", "developed"],
    "experience": ["experience", "work", "employment"],
    "internships": ["internship", "intern", "trainee"],
    "achievements": ["achievement", "award", "hackathon", "winner"],
    "certifications": ["certification", "certified", "course", "nptel", "coursera"],
}


def extract_text_from_file(filepath):
    ext = filepath.rsplit(".", 1)[-1].lower()
    text = ""
    try:
        if ext == "pdf":
            from PyPDF2 import PdfReader
            reader = PdfReader(filepath)
            for page in reader.pages:
                text += page.extract_text() or ""
        elif ext == "docx":
            from docx import Document
            doc = Document(filepath)
            text = "\n".join(p.text for p in doc.paragraphs)
    except Exception as exc:
        print("Resume extract error:", exc)
    return text.lower()


def analyze_resume(filepath, username):
    text = extract_text_from_file(filepath)
    if not text.strip():
        return _default_analysis()

    found_keywords = [kw for kw in ATS_KEYWORDS if kw in text]
    missing_keywords = [kw for kw in ATS_KEYWORDS if kw not in text][:10]

    sections_found = {}
    missing_sections = []
    for section, keywords in SECTION_KEYWORDS.items():
        found = any(kw in text for kw in keywords)
        sections_found[section] = found
        if not found:
            missing_sections.append(section.title())

    word_count = len(text.split())
    has_email = bool(re.search(r"[\w.-]+@[\w.-]+\.\w+", text))
    has_phone = bool(re.search(r"\+?\d[\d\s-]{8,}\d", text))
    has_links = "github" in text or "linkedin" in text or "http" in text

    formatting_score = 60
    if 200 <= word_count <= 800:
        formatting_score += 15
    if has_email:
        formatting_score += 5
    if has_phone:
        formatting_score += 5
    if has_links:
        formatting_score += 10

    grammar_score = 70
    if word_count < 100:
        grammar_score -= 20

    technical_score = min(100, 40 + len(found_keywords) * 4)
    communication_score = min(100, 50 + (10 if "communication" in text or "leadership" in text else 0))
    professional_score = min(100, formatting_score)
    ats_score = min(100, int(len(found_keywords) / len(ATS_KEYWORDS) * 100))
    resume_score = int((technical_score + communication_score + professional_score + ats_score) / 4)

    suggestions = []
    if missing_sections:
        suggestions.append(f"Add missing sections: {', '.join(missing_sections)}")
    if missing_keywords:
        suggestions.append(f"Include keywords: {', '.join(missing_keywords[:5])}")
    if not has_links:
        suggestions.append("Add GitHub and LinkedIn profile links.")
    if word_count > 800:
        suggestions.append("Keep resume concise — aim for one page.")
    if word_count < 200:
        suggestions.append("Expand resume with projects, skills, and achievements.")

    result = {
        "resume_score": resume_score,
        "ats_score": ats_score,
        "technical_score": technical_score,
        "communication_score": communication_score,
        "professional_score": professional_score,
        "missing_keywords": missing_keywords,
        "missing_sections": missing_sections,
        "suggestions": suggestions,
        "sections_found": sections_found,
        "word_count": word_count,
    }

    try:
        execute_query(
            """
            INSERT INTO resume_analysis
            (username, resume_score, ats_score, technical_score,
             communication_score, professional_score, missing_keywords, suggestions)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
            """,
            (
                username, resume_score, ats_score, technical_score,
                communication_score, professional_score,
                ", ".join(missing_keywords), " | ".join(suggestions),
            ),
            commit=True,
        )
        execute_query(
            "UPDATE student_profile SET resume_score=%s WHERE username=%s",
            (resume_score, username),
            commit=True,
        )
    except Exception as exc:
        print("Save resume analysis error:", exc)

    return result


def _default_analysis():
    return {
        "resume_score": 50,
        "ats_score": 40,
        "technical_score": 45,
        "communication_score": 50,
        "professional_score": 45,
        "missing_keywords": ATS_KEYWORDS[:8],
        "missing_sections": ["Education", "Skills", "Projects"],
        "suggestions": ["Could not extract text. Ensure PDF/DOCX is readable."],
        "sections_found": {},
        "word_count": 0,
    }


def get_latest_analysis(username):
    try:
        return execute_query(
            "SELECT * FROM resume_analysis WHERE username=%s ORDER BY analyzed_at DESC LIMIT 1",
            (username,),
            fetch_one=True,
        )
    except Exception:
        return None

"""Career recommendation service."""

CAREERS = [
    {
        "name": "Software Engineer",
        "skills": ["python", "java", "c++", "data structures", "algorithms", "oop"],
        "salary": "6-18 LPA",
        "roadmap": ["Master DSA", "Build 2-3 projects", "Practice LeetCode", "Learn system design basics"],
    },
    {
        "name": "Data Scientist",
        "skills": ["python", "statistics", "machine learning", "sql", "pandas", "visualization"],
        "salary": "8-20 LPA",
        "roadmap": ["Learn Python & SQL", "Study ML algorithms", "Kaggle projects", "Statistics fundamentals"],
    },
    {
        "name": "AI Engineer",
        "skills": ["python", "deep learning", "tensorflow", "pytorch", "nlp", "computer vision"],
        "salary": "10-25 LPA",
        "roadmap": ["Deep learning basics", "TensorFlow/PyTorch", "AI project portfolio", "Research papers"],
    },
    {
        "name": "Machine Learning Engineer",
        "skills": ["python", "scikit-learn", "mlops", "docker", "model deployment", "sql"],
        "salary": "9-22 LPA",
        "roadmap": ["ML fundamentals", "Model deployment", "MLOps tools", "Cloud platforms"],
    },
    {
        "name": "Full Stack Developer",
        "skills": ["javascript", "react", "node", "html", "css", "mongodb", "sql"],
        "salary": "6-16 LPA",
        "roadmap": ["Frontend (React)", "Backend (Node/Python)", "Database design", "Full-stack project"],
    },
    {
        "name": "Cloud Engineer",
        "skills": ["aws", "azure", "docker", "kubernetes", "linux", "networking"],
        "salary": "8-20 LPA",
        "roadmap": ["AWS/Azure certification", "Docker & K8s", "Linux admin", "Cloud project"],
    },
    {
        "name": "DevOps Engineer",
        "skills": ["docker", "kubernetes", "jenkins", "ci/cd", "linux", "terraform"],
        "salary": "8-18 LPA",
        "roadmap": ["Linux & scripting", "CI/CD pipelines", "Container orchestration", "Infrastructure as code"],
    },
    {
        "name": "Cyber Security Engineer",
        "skills": ["networking", "security", "linux", "python", "penetration testing", "cryptography"],
        "salary": "7-18 LPA",
        "roadmap": ["Networking basics", "Security certifications", "Ethical hacking", "Security tools"],
    },
    {
        "name": "Business Analyst",
        "skills": ["sql", "excel", "communication", "analytics", "requirements", "documentation"],
        "salary": "5-12 LPA",
        "roadmap": ["SQL & Excel mastery", "Business analysis frameworks", "Communication skills", "Domain knowledge"],
    },
]


def _profile_skills(profile):
    combined = " ".join([
        str(profile.get("programming_skills") or ""),
        str(profile.get("technical_skills") or ""),
        str(profile.get("soft_skills") or ""),
        str(profile.get("certifications") or ""),
    ]).lower()
    return combined


def get_career_recommendations(profile):
    if not profile:
        return [{**c, "match_percentage": 30, "current_skills": [], "missing_skills": c["skills"][:4]} for c in CAREERS[:3]]

    skills_text = _profile_skills(profile)
    dept = str(profile.get("department") or "").upper()
    cgpa = float(profile.get("cgpa") or 0)

    results = []
    for career in CAREERS:
        matched = [s for s in career["skills"] if s in skills_text]
        match_pct = int(len(matched) / len(career["skills"]) * 70)
        if dept in ("CSE", "IT", "AIDS", "AIML") and career["name"] in ("Software Engineer", "AI Engineer", "Data Scientist"):
            match_pct += 15
        if cgpa >= 8.5:
            match_pct += 10
        elif cgpa >= 7.0:
            match_pct += 5
        match_pct = min(98, max(20, match_pct))
        missing = [s for s in career["skills"] if s not in skills_text]
        results.append({
            "name": career["name"],
            "match_percentage": match_pct,
            "required_skills": career["skills"],
            "current_skills": matched,
            "missing_skills": missing[:5],
            "learning_roadmap": career["roadmap"],
            "expected_salary": career["salary"],
        })

    return sorted(results, key=lambda x: x["match_percentage"], reverse=True)

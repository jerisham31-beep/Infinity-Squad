"""AI-powered student improvement recommendations."""

RECOMMENDATION_TEMPLATES = [
    {"id": "cgpa", "title": "Improve CGPA", "check": lambda p: float(p.get("cgpa") or 0) < 8.0,
     "priority": "High", "difficulty": "Hard", "time": "6-12 months", "improvement": "+8%"},
    {"id": "projects", "title": "Complete more projects", "check": lambda p: _count(p.get("projects")) < 2,
     "priority": "High", "difficulty": "Medium", "time": "2-3 months", "improvement": "+10%"},
    {"id": "internship", "title": "Gain internship experience", "check": lambda p: _count(p.get("internships")) < 1,
     "priority": "High", "difficulty": "Medium", "time": "3-6 months", "improvement": "+12%"},
    {"id": "communication", "title": "Improve communication", "check": lambda p: float(p.get("communication_score") or 50) < 70,
     "priority": "Medium", "difficulty": "Easy", "time": "1-2 months", "improvement": "+6%"},
    {"id": "aptitude", "title": "Practice aptitude tests", "check": lambda p: float(p.get("aptitude_score") or 50) < 70,
     "priority": "Medium", "difficulty": "Medium", "time": "1-2 months", "improvement": "+7%"},
    {"id": "dsa", "title": "Learn DSA", "check": lambda p: "algorithm" not in str(p.get("technical_skills") or "").lower(),
     "priority": "High", "difficulty": "Hard", "time": "3-4 months", "improvement": "+15%"},
    {"id": "certifications", "title": "Earn certifications", "check": lambda p: not str(p.get("certifications") or "").strip(),
     "priority": "Medium", "difficulty": "Easy", "time": "1-2 months", "improvement": "+5%"},
    {"id": "resume", "title": "Improve resume", "check": lambda p: float(p.get("resume_score") or 60) < 75,
     "priority": "High", "difficulty": "Easy", "time": "1 week", "improvement": "+8%"},
    {"id": "github", "title": "Build GitHub portfolio", "check": lambda p: not str(p.get("github_url") or "").strip(),
     "priority": "Medium", "difficulty": "Easy", "time": "2-4 weeks", "improvement": "+6%"},
    {"id": "mock_interview", "title": "Practice mock interviews", "check": lambda p: True,
     "priority": "Medium", "difficulty": "Medium", "time": "Ongoing", "improvement": "+5%"},
]


def _count(text):
    if not text:
        return 0
    return len([x for x in str(text).replace(",", "\n").split("\n") if x.strip()])


def get_improvement_recommendations(profile):
    if not profile:
        return [], 0

    recommendations = []
    for tmpl in RECOMMENDATION_TEMPLATES:
        if tmpl["check"](profile):
            recommendations.append({
                "title": tmpl["title"],
                "priority": tmpl["priority"],
                "difficulty": tmpl["difficulty"],
                "estimated_time": tmpl["time"],
                "score_improvement": tmpl["improvement"],
            })

    total = len(RECOMMENDATION_TEMPLATES)
    completed = total - len(recommendations)
    progress = int((completed / total) * 100) if total else 0

    priority_order = {"High": 0, "Medium": 1, "Low": 2}
    recommendations.sort(key=lambda x: priority_order.get(x["priority"], 3))

    return recommendations[:8], progress


def get_chart_data(profile):
    """Generate chart data for improvement dashboard."""
    if not profile:
        return {}

    cgpa = float(profile.get("cgpa") or 0)
    sem_gpa = float(profile.get("semester_gpa") or cgpa)

    return {
        "placement_probability": min(98, cgpa * 10 + _count(profile.get("projects")) * 5),
        "cgpa_trend": [round(cgpa - 0.4, 1), round(cgpa - 0.2, 1), round(cgpa - 0.1, 1), cgpa],
        "semester_gpa": [sem_gpa - 0.3, sem_gpa - 0.1, sem_gpa, sem_gpa + 0.1],
        "placement_pie": {"placed": 65, "not_placed": 35},
        "department_placement": {"CSE": 78, "IT": 72, "ECE": 65, "EEE": 58},
        "internship_impact": {"with": 82, "without": 45},
        "certification_impact": {"with": 75, "without": 52},
        "coding_skills": {
            "Programming": float(profile.get("programming_score") or cgpa * 10),
            "Technical": float(profile.get("technical_skill_score") or 60),
            "DSA": 55 if "algorithm" in str(profile.get("technical_skills") or "").lower() else 40,
        },
        "resume_score": float(profile.get("resume_score") or 60),
        "attendance": float(profile.get("attendance") or 85),
        "technical_skills": float(profile.get("technical_skill_score") or 60),
        "communication": float(profile.get("communication_score") or 50),
        "aptitude": float(profile.get("aptitude_score") or 50),
        "weak_areas": _get_weak_areas(profile),
        "radar": {
            "Academic": min(100, cgpa * 10),
            "Technical": float(profile.get("technical_skill_score") or 60),
            "Communication": float(profile.get("communication_score") or 50),
            "Aptitude": float(profile.get("aptitude_score") or 50),
            "Projects": min(100, _count(profile.get("projects")) * 25),
            "Resume": float(profile.get("resume_score") or 60),
        },
        "timeline": [
            {"label": "Profile Created", "status": "done"},
            {"label": "Skills Updated", "status": "done" if profile.get("programming_skills") else "pending"},
            {"label": "Resume Uploaded", "status": "done" if profile.get("resume_path") else "pending"},
            {"label": "Placement Ready", "status": "pending"},
        ],
        "placement_trend": [55, 62, 68, 72, 78],
        "company_placement": {"Product": 35, "Service": 45, "Startup": 20},
        "salary_prediction": [3.6, 4.5, 6.0, 8.5, 12.0],
        "skill_distribution": {
            "Programming": float(profile.get("programming_score") or 60),
            "Communication": float(profile.get("communication_score") or 50),
            "Aptitude": float(profile.get("aptitude_score") or 50),
            "Leadership": float(profile.get("leadership_score") or 50),
        },
    }


def _get_weak_areas(profile):
    areas = []
    if float(profile.get("cgpa") or 0) < 7.5:
        areas.append("CGPA")
    if float(profile.get("communication_score") or 50) < 60:
        areas.append("Communication")
    if float(profile.get("aptitude_score") or 50) < 60:
        areas.append("Aptitude")
    if _count(profile.get("projects")) < 2:
        areas.append("Projects")
    if _count(profile.get("internships")) < 1:
        areas.append("Internships")
    return areas or ["None identified"]

"""Company eligibility prediction service."""

COMPANIES = [
    {"name": "Google", "type": "Product", "min_cgpa": 8.5, "max_backlogs": 0, "min_resume": 85, "min_comm": 80, "min_aptitude": 85, "skills": ["algorithms", "python", "java"]},
    {"name": "Microsoft", "type": "Product", "min_cgpa": 8.0, "max_backlogs": 0, "min_resume": 80, "min_comm": 75, "min_aptitude": 80, "skills": ["c++", "python", "algorithms"]},
    {"name": "Amazon", "type": "Product", "min_cgpa": 7.5, "max_backlogs": 0, "min_resume": 75, "min_comm": 70, "min_aptitude": 75, "skills": ["java", "python", "data structures"]},
    {"name": "TCS", "type": "Service", "min_cgpa": 6.0, "max_backlogs": 2, "min_resume": 60, "min_comm": 55, "min_aptitude": 60, "skills": ["programming", "communication"]},
    {"name": "Infosys", "type": "Service", "min_cgpa": 6.5, "max_backlogs": 1, "min_resume": 65, "min_comm": 60, "min_aptitude": 65, "skills": ["java", "sql"]},
    {"name": "Cognizant", "type": "Service", "min_cgpa": 6.0, "max_backlogs": 2, "min_resume": 60, "min_comm": 55, "min_aptitude": 60, "skills": ["programming", "sql"]},
    {"name": "Wipro", "type": "Service", "min_cgpa": 6.0, "max_backlogs": 2, "min_resume": 58, "min_comm": 55, "min_aptitude": 58, "skills": ["programming"]},
    {"name": "IBM", "type": "Product", "min_cgpa": 7.0, "max_backlogs": 0, "min_resume": 70, "min_comm": 65, "min_aptitude": 70, "skills": ["python", "cloud", "ai"]},
    {"name": "Zoho", "type": "Product", "min_cgpa": 7.5, "max_backlogs": 0, "min_resume": 72, "min_comm": 68, "min_aptitude": 72, "skills": ["programming", "problem solving"]},
    {"name": "Accenture", "type": "Service", "min_cgpa": 6.0, "max_backlogs": 2, "min_resume": 60, "min_comm": 58, "min_aptitude": 60, "skills": ["communication", "programming"]},
    {"name": "Capgemini", "type": "Service", "min_cgpa": 6.0, "max_backlogs": 2, "min_resume": 58, "min_comm": 55, "min_aptitude": 58, "skills": ["programming", "sql"]},
]


def get_company_eligibility(profile):
    if not profile:
        return [{**c, "eligible": False, "match_percentage": 0, "reasons": ["Complete your profile first."]} for c in COMPANIES]

    cgpa = float(profile.get("cgpa") or 0)
    backlogs = int(profile.get("backlogs") or 0)
    resume_score = float(profile.get("resume_score") or 60)
    comm_score = float(profile.get("communication_score") or 50)
    aptitude = float(profile.get("aptitude_score") or 50)
    skills_text = " ".join([
        str(profile.get("programming_skills") or ""),
        str(profile.get("technical_skills") or ""),
    ]).lower()

    results = []
    for company in COMPANIES:
        reasons = []
        eligible = True

        if cgpa < company["min_cgpa"]:
            eligible = False
            reasons.append(f"CGPA {cgpa} below minimum {company['min_cgpa']}")
        if backlogs > company["max_backlogs"]:
            eligible = False
            reasons.append(f"Backlogs ({backlogs}) exceed limit ({company['max_backlogs']})")
        if resume_score < company["min_resume"]:
            eligible = False
            reasons.append(f"Resume score {resume_score} below {company['min_resume']}")
        if comm_score < company["min_comm"]:
            eligible = False
            reasons.append(f"Communication score {comm_score} below {company['min_comm']}")
        if aptitude < company["min_aptitude"]:
            eligible = False
            reasons.append(f"Aptitude score {aptitude} below {company['min_aptitude']}")

        skill_matches = sum(1 for s in company["skills"] if s in skills_text)
        match_pct = int((skill_matches / len(company["skills"])) * 40)
        if cgpa >= company["min_cgpa"]:
            match_pct += 20
        if resume_score >= company["min_resume"]:
            match_pct += 15
        if comm_score >= company["min_comm"]:
            match_pct += 15
        if aptitude >= company["min_aptitude"]:
            match_pct += 10
        match_pct = min(98, match_pct)

        if eligible:
            reasons = [f"Meets CGPA, backlog, skills, and score requirements for {company['name']}."]

        results.append({
            "name": company["name"],
            "type": company["type"],
            "eligible": eligible,
            "match_percentage": match_pct,
            "reasons": reasons,
            "requirements": {
                "min_cgpa": company["min_cgpa"],
                "max_backlogs": company["max_backlogs"],
                "min_resume": company["min_resume"],
                "min_communication": company["min_comm"],
                "min_aptitude": company["min_aptitude"],
            },
        })

    return sorted(results, key=lambda x: (x["eligible"], x["match_percentage"]), reverse=True)

"""Placement prediction combining ML model and heuristic analysis."""
from services.ml_service import predict_with_model, estimate_salary, extract_features_from_profile


def calculate_placement_chances(profile):
    """Hybrid predictor: ML model when available, heuristic fallback always enriches output."""
    ml_result = predict_with_model(profile)
    heuristic = _heuristic_analysis(profile)

    if ml_result:
        score = ml_result["placement_probability"]
        status = ml_result["status"]
        confidence = ml_result["confidence"]
        expected_salary = ml_result["expected_salary"]
    else:
        score = heuristic["score"]
        status = heuristic["status"]
        confidence = min(95, score + 5)
        features = extract_features_from_profile(profile)
        expected_salary = estimate_salary(features, score)

    career_readiness = round((score + heuristic["readiness_bonus"]) / 2, 1)
    career_readiness = min(98, max(10, career_readiness))

    return {
        "score": int(round(score)),
        "placement_probability": round(score, 1),
        "confidence": round(confidence, 1),
        "status": status,
        "career_readiness": career_readiness,
        "expected_salary": expected_salary,
        "best_career_match": heuristic["best_career"],
        "eligible_companies": heuristic["eligible_companies"],
        "strengths": heuristic["strengths"],
        "weaknesses": heuristic["weaknesses"],
        "risk_factors": heuristic["risk_factors"],
        "recommendations": heuristic["recommendations"],
        "model_used": "Random Forest" if ml_result else "Heuristic Engine",
        "model_accuracy": ml_result["model_accuracy"] if ml_result else 0,
    }


def _heuristic_analysis(profile):
    cgpa = float(profile.get("cgpa") or 0.0)
    backlogs = int(profile.get("backlogs") or 0)
    tenth = float(profile.get("tenth_percentage") or 0.0)
    twelfth = float(profile.get("twelfth_percentage") or 0.0)
    internships = profile.get("internships") or ""
    projects = profile.get("projects") or ""
    certifications = profile.get("certifications") or ""
    programming_skills = profile.get("programming_skills") or ""
    comm_score = float(profile.get("communication_score") or 50)
    aptitude = float(profile.get("aptitude_score") or 50)
    resume_score = float(profile.get("resume_score") or 60)

    score = 45.0
    readiness_bonus = 0
    strengths = []
    weaknesses = []
    recommendations = []
    risk_factors = []

    if cgpa >= 9.0:
        score += 25
        strengths.append(f"Outstanding academic record (CGPA: {cgpa})")
        readiness_bonus += 10
    elif cgpa >= 8.0:
        score += 18
        strengths.append(f"Strong academic performance (CGPA: {cgpa})")
        readiness_bonus += 8
    elif cgpa >= 7.0:
        score += 10
        strengths.append(f"Decent CGPA ({cgpa})")
        readiness_bonus += 5
    elif cgpa >= 6.0:
        score += 2
    else:
        score -= 15
        weaknesses.append(f"Low CGPA ({cgpa}), below threshold for many recruiters")
        risk_factors.append("CGPA below 6.0 may filter you out of premium companies")
        recommendations.append("Focus heavily on improving your CGPA in upcoming semesters.")

    if backlogs > 0:
        score -= backlogs * 12
        weaknesses.append(f"Active backlogs: {backlogs}")
        risk_factors.append(f"{backlogs} active backlog(s) reduce eligibility at product companies")
        recommendations.append("Prioritize clearing all active backlogs.")
    else:
        strengths.append("Zero active backlogs")

    num_internships = _count_items(internships)
    if num_internships >= 2:
        score += 15
        strengths.append(f"Multiple internships ({num_internships})")
    elif num_internships == 1:
        score += 10
        strengths.append("Industry internship experience")
    else:
        score -= 5
        weaknesses.append("No internship experience")
        recommendations.append("Apply for summer or virtual internships.")

    num_projects = _count_items(projects)
    if num_projects >= 2:
        score += 12
        strengths.append(f"Solid project portfolio ({num_projects} projects)")
    elif num_projects == 1:
        score += 6
    else:
        score -= 5
        weaknesses.append("No major projects listed")
        recommendations.append("Build at least two capstone projects.")

    avg_schooling = (tenth + twelfth) / 2.0
    if avg_schooling >= 90:
        score += 8
        strengths.append("Outstanding schooling foundation (90%+ average)")
    elif avg_schooling >= 80:
        score += 5

    if certifications.strip():
        score += 5
        strengths.append("Relevant certifications add credibility")
    else:
        recommendations.append("Acquire industry-standard certifications (AWS, Coursera, NPTEL).")

    if programming_skills.strip():
        score += 5
    else:
        weaknesses.append("Core programming skills missing")
        recommendations.append("Master at least one OOP language (Python, Java, or C++).")

    if comm_score >= 75:
        strengths.append(f"Strong communication score ({comm_score})")
    elif comm_score < 50:
        weaknesses.append(f"Communication score needs improvement ({comm_score})")
        recommendations.append("Practice mock interviews and presentation skills.")

    if aptitude >= 75:
        strengths.append(f"Good aptitude score ({aptitude})")
    elif aptitude < 50:
        recommendations.append("Practice aptitude and logical reasoning daily.")

    if resume_score >= 80:
        strengths.append(f"Strong resume score ({resume_score})")
    elif resume_score < 60:
        weaknesses.append("Resume needs significant improvement")
        recommendations.append("Upload and analyze your resume for ATS optimization.")

    score = max(5.0, min(98.0, score))

    if score >= 85:
        status = "Highly Likely"
    elif score >= 70:
        status = "Likely"
    elif score >= 50:
        status = "Moderate"
    else:
        status = "Needs Improvement"

    best_career = _best_career_match(profile)
    eligible = _eligible_companies(profile, score, backlogs, cgpa, resume_score, comm_score, aptitude)

    return {
        "score": int(score),
        "status": status,
        "readiness_bonus": readiness_bonus,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "recommendations": recommendations,
        "risk_factors": risk_factors,
        "best_career": best_career,
        "eligible_companies": eligible,
    }


def _count_items(text):
    if not text:
        return 0
    parts = [x.strip() for x in str(text).replace(",", "\n").split("\n") if x.strip()]
    return len(parts)


def _best_career_match(profile):
    from services.career_service import get_career_recommendations
    careers = get_career_recommendations(profile)
    return careers[0]["name"] if careers else "Software Engineer"


def _eligible_companies(profile, score, backlogs, cgpa, resume_score, comm_score, aptitude):
    from services.company_service import get_company_eligibility
    companies = get_company_eligibility(profile)
    return [c["name"] for c in companies if c["eligible"]][:6]

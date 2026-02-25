from typing import List, Dict

def generate_improvement_analysis(
    candidate_data: Dict,
    job_requirements: Dict
) -> Dict:
    """
    Identifies gaps and generates recommendations based on candidate profile and job requirements.
    """
    candidate_skills = set(s.lower() for s in candidate_data.get("skills", []))
    job_skills = set(s.lower() for s in job_requirements.get("skills", []))
    
    missing_skills = list(job_skills - candidate_skills)
    matched_skills = list(job_skills & candidate_skills)
    
    recommendations = []
    if missing_skills:
        recommendations.append(f"Gain proficiency in key missing skills: {', '.join(missing_skills[:5])}")
    
    # Domain alignment check
    candidate_profession = candidate_data.get("profession", "").lower()
    job_title = job_requirements.get("job_title", "").lower()
    
    strengths = []
    if matched_skills:
        strengths.append(f"Strong match for skills: {', '.join(matched_skills[:5])}")
    
    # Simplified experience check
    candidate_exp = candidate_data.get("experience_level", "").lower()
    job_exp = job_requirements.get("experience_level", "").lower()
    
    if job_exp and candidate_exp != job_exp:
        # This is a very basic check, can be improved
        if "senior" in job_exp and "senior" not in candidate_exp:
            recommendations.append("The role requires senior-level experience which is not clearly highlighted in your profile.")
    
    return {
        "missing_skills": missing_skills,
        "strengths": strengths,
        "recommendations": recommendations,
        "matched_skills_count": len(matched_skills),
        "total_required_skills": len(job_skills)
    }

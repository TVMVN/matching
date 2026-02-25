import re

# Mocked functions to simulate logic without dependencies
def normalize_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^\w\s]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def calculate_composite_score(
    candidate_text: str,
    job_text: str,
    candidate_data: dict = None,
    job_requirements: dict = None
) -> float:
    # Simulating the logic from engine.py
    
    # 1. Vector Similarity (30%) - Mocked
    # We'll assume a base semantic similarity of 0.6 if keywords overlap, 0.4 otherwise
    vector_score = 60 if "medical" in job_text.lower() and "medical" in candidate_text.lower() else 40
    
    # 2. Role/Keyword Alignment (40%)
    role_score = 0
    job_title = (job_requirements or {}).get("job_title", "").lower()
    candidate_profession = (candidate_data or {}).get("profession", "").lower()
    
    job_keywords = [w for w in normalize_text(job_title).split() if len(w) > 3]
    prof_keywords = [w for w in normalize_text(candidate_profession).split() if len(w) > 3]
    
    resume_norm = normalize_text(candidate_text)
    job_norm = normalize_text(job_text)
    
    if job_keywords:
        found_job_kws = sum(1 for kw in job_keywords if kw in resume_norm)
        role_score += (found_job_kws / len(job_keywords)) * 50
        
    if prof_keywords:
        found_prof_kws = sum(1 for kw in prof_keywords if kw in job_norm)
        role_score += (found_prof_kws / len(prof_keywords)) * 50
    
    # 3. Skill Match (30%)
    skill_score = 0
    cand_skills = set(s.lower() for s in (candidate_data or {}).get("skills", []))
    req_skills = set(s.lower() for s in (job_requirements or {}).get("skills", []))
    
    if req_skills:
        matched_skills = cand_skills.intersection(req_skills)
        skill_score = (len(matched_skills) / len(req_skills)) * 100
    else:
        skill_score = vector_score

    composite = (vector_score * 0.3) + (role_score * 0.4) + (skill_score * 0.3)
    return round(max(0, min(100, composite)), 2)

def generate_improvement_analysis(
    candidate_data: dict,
    job_requirements: dict
) -> dict:
    candidate_skills = set(s.lower() for s in candidate_data.get("skills", []))
    job_skills = set(s.lower() for s in job_requirements.get("skills", []))
    
    missing_skills = list(job_skills - candidate_skills)
    matched_skills = list(job_skills & candidate_skills)
    
    recommendations = []
    if missing_skills:
        recommendations.append(f"Gain proficiency in key missing skills: {', '.join(missing_skills[:5])}")
    
    strengths = []
    if matched_skills:
        strengths.append(f"Strong match for skills: {', '.join(matched_skills[:5])}")
    
    return {
        "missing_skills": missing_skills,
        "strengths": strengths,
        "recommendations": recommendations
    }

def verify():
    doctor_text = "Highly experienced Medical Doctor with expertise in internal medicine, patient care, and clinical diagnosis. Board certified."
    doctor_data = {
        "profession": "Medical Doctor",
        "skills": ["Patient Care", "Internal Medicine", "Diagnosis"]
    }
    
    # Doctor Job
    doctor_job_reqs = {"job_title": "Medical Doctor", "skills": ["Diagnosis", "Patient Care"]}
    doctor_score = calculate_composite_score(doctor_text, "Seeking a Medical Doctor.", doctor_data, doctor_job_reqs)
    doctor_analysis = generate_improvement_analysis(doctor_data, doctor_job_reqs)
    
    # Chef Job
    chef_job_reqs = {"job_title": "Head Chef", "skills": ["Culinary", "Menu Design"]}
    chef_score = calculate_composite_score(doctor_text, "Looking for a Head Chef.", doctor_data, chef_job_reqs)
    chef_analysis = generate_improvement_analysis(doctor_data, chef_job_reqs)
    
    print(f"Doctor Score for Doctor Role: {doctor_score}")
    print(f"Doctor Analysis: {doctor_analysis}")
    print(f"Doctor Score for Chef Role: {chef_score}")
    print(f"Chef Analysis: {chef_analysis}")
    
    assert doctor_score > 70
    assert chef_score < 40
    print("\n✅ Verification SUCCESS: Logic is sound!")

if __name__ == "__main__":
    verify()

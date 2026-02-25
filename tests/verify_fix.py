from match.engine import calculate_composite_score

def test_role_sensitivity_fixed():
    """
    Test that the new composite scoring logic correctly differentiates 
    between relevant and irrelevant jobs.
    """
    doctor_text = "Highly experienced Medical Doctor with expertise in internal medicine, patient care, and clinical diagnosis. Board certified."
    doctor_data = {
        "profession": "Medical Doctor",
        "skills": ["Patient Care", "Internal Medicine", "Diagnosis"],
        "experience_level": "Senior"
    }
    
    # Relevant Job
    doctor_job_text = "We are seeking a Medical Doctor for our clinic. Responsibilities include patient diagnosis and treatment."
    doctor_job_reqs = {
        "job_title": "Medical Doctor",
        "skills": ["Diagnosis", "Patient Care"]
    }
    
    # Irrelevant Job
    chef_job_text = "Looking for a Head Chef to manage our kitchen staff and design menus. Must have culinary experience."
    chef_job_reqs = {
        "job_title": "Head Chef",
        "skills": ["Culinary", "Menu Design"]
    }
    
    score_doctor = calculate_composite_score(
        doctor_text, 
        doctor_job_text, 
        doctor_data, 
        doctor_job_reqs
    )
    score_chef = calculate_composite_score(
        doctor_text, 
        chef_job_text, 
        doctor_data, 
        chef_job_reqs
    )
    
    print(f"\nComposite Score for Doctor job: {score_doctor}")
    print(f"Composite Score for Chef job: {score_chef}")
    
    # Verify divergence
    assert score_doctor > 70, f"Doctor score should be high, got {score_doctor}"
    assert score_chef < 30, f"Chef score should be low, got {score_chef}"
    assert score_doctor > score_chef + 40, "Scores should significantly diverge"
    
    print("\n✅ Verification SUCCESS: Roles are now correctly differentiated!")

if __name__ == "__main__":
    test_role_sensitivity_fixed()

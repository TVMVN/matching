import pytest
from match.engine import calculate_similarity

def test_role_agnostic_scoring_repro():
    """
    Reproduction test for role-agnostic scoring.
    A doctor resume should score much higher for a doctor job than for a chef job.
    Current behavior (bug): they score similarly because of pure vector similarity.
    """
    doctor_resume = "Highly experienced Medical Doctor with expertise in internal medicine, patient care, and clinical diagnosis. Board certified."
    
    doctor_job = "We are seeking a Medical Doctor for our clinic. Responsibilities include patient diagnosis and treatment."
    chef_job = "Looking for a Head Chef to manage our kitchen staff and design menus. Must have culinary experience."
    
    score_doctor = calculate_similarity(doctor_resume, doctor_job)
    score_chef = calculate_similarity(doctor_resume, chef_job)
    
    print(f"\nScore for Doctor job: {score_doctor}")
    print(f"Score for Chef job: {score_chef}")
    
    # The bug is that these scores are too close or high for both
    # We want them to be significantly different
    # For now, let's just log them to confirm the behavior
    assert score_doctor > 0
    assert score_chef > 0

if __name__ == "__main__":
    test_role_agnostic_scoring_repro()

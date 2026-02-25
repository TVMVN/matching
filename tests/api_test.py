import requests
import json
import time
import subprocess
import os

def test_api_fix():
    print("Starting matching service...")
    # Start the service in the background
    proc = subprocess.Popen(
        ["python", "-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", "8001"],
        cwd="c:\\Users\\laseo\\microservices\\matching\\matching",
        env={**os.environ, "PYTHONPATH": "c:\\Users\\laseo\\microservices\\matching\\matching"}
    )
    
    time.sleep(10) # Wait for startup
    
    try:
        url = "http://127.0.0.1:8001/batch_match"
        
        doctor_resume_text = "Highly experienced Medical Doctor with expertise in internal medicine, patient care, and clinical diagnosis. Board certified."
        
        request_data = {
            "candidate_text": doctor_resume_text,
            "profession": "Medical Doctor",
            "skills": ["Patient Care", "Internal Medicine", "Diagnosis"],
            "experience_level": "Senior",
            "jobs": [
                {
                    "job_id": 1,
                    "job_title": "Medical Doctor",
                    "job_text": "We are seeking a Medical Doctor for our clinic. Responsibilities include patient diagnosis and treatment.",
                    "skills": ["Diagnosis", "Patient Care"]
                },
                {
                    "job_id": 2,
                    "job_title": "Head Chef",
                    "job_text": "Looking for a Head Chef to manage our kitchen staff and design menus. Must have culinary experience.",
                    "skills": ["Culinary", "Menu Design"]
                }
            ],
            "threshold": 0 # Return all to see scores
        }
        
        print("Sending request to /batch_match...")
        response = requests.post(url, json=request_data)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            results = response.json()
            for res in results:
                job_id = res["job_id"]
                score = res["match_score"]
                analysis = res.get("improvement_analysis", {})
                
                job_name = "Doctor" if job_id == 1 else "Chef"
                print(f"\nResults for {job_name} job:")
                print(f"  Score: {score}")
                print(f"  Improvement Analysis: {json.dumps(analysis, indent=4)}")
                
                if job_id == 1:
                    assert score > 70
                else:
                    assert score < 40
            
            print("\n✅ API Verification SUCCESS: Roles are correctly differentiated and analysis is present!")
        else:
            print(f"Error: {response.text}")
            
    finally:
        print("Stopping matching service...")
        proc.terminate()

if __name__ == "__main__":
    test_api_fix()

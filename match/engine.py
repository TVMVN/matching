import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from match.embeddings import get_embedding
from match.filters import passes_threshold
from match.analysis import generate_improvement_analysis
from utils.text import normalize_text

from collections import Counter


from utils.text import normalize_text
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer



def calculate_composite_score(
    candidate_text: str,
    job_text: str,
    candidate_data: dict = None,
    job_requirements: dict = None
) -> float:
    """
    Calculate composite match score based on:
    1. Vector Similarity (30%)
    2. Role/Keyword Alignment (40%)
    3. Skill Match (30%)
    """
    # 1. Vector Similarity (30%)
    candidate_vec = get_embedding(candidate_text)
    job_vec = get_embedding(job_text)
    
    vector_sim = cosine_similarity(
        candidate_vec.reshape(1, -1),
        job_vec.reshape(1, -1)
    )[0][0]
    vector_score = vector_sim * 100

    # 2. Role/Keyword Alignment (40%)
    # Check if job title keywords or profession words appear in the other text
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
    
    # If no keywords were available to check, default to vector similarity for this portion
    if not job_keywords and not prof_keywords:
        role_score = vector_score

    # 3. Skill Match (30%)
    skill_score = 0
    cand_skills = set(s.lower() for s in (candidate_data or {}).get("skills", []))
    req_skills = set(s.lower() for s in (job_requirements or {}).get("skills", []))
    
    if req_skills:
        matched_skills = cand_skills.intersection(req_skills)
        skill_score = (len(matched_skills) / len(req_skills)) * 100
    else:
        # Default to vector similarity if no skills specified
        skill_score = vector_score

    # Composite Score
    composite = (vector_score * 0.3) + (role_score * 0.4) + (skill_score * 0.3)
    
    return round(max(0, min(100, composite)), 2)


def explain_match(candidate_text: str, job_text: str, all_jobs_texts: list[str] = None) -> str:
    """
    Weighted keyword explanation using TF-IDF:
    - all_jobs_texts: corpus for TF-IDF to compute keyword importance
    """
    candidate_words = set(normalize_text(candidate_text).split())
    job_words_list = normalize_text(job_text).split()
    job_counter = Counter(job_words_list)

    overlapping_keywords = candidate_words.intersection(job_counter.keys())
    if not overlapping_keywords:
        return "No direct keyword overlap"

    # If corpus provided, compute TF-IDF weights
    tfidf_weights = {}
    if all_jobs_texts:
        corpus = all_jobs_texts + [job_text]
        vectorizer = TfidfVectorizer()
        tfidf_matrix = vectorizer.fit_transform(corpus)
        feature_names = vectorizer.get_feature_names_out()
        # Last row corresponds to current job
        last_row = tfidf_matrix[-1].toarray()[0]
        tfidf_weights = dict(zip(feature_names, last_row))

    # Build weighted explanation
    explanation_parts = []
    for word in overlapping_keywords:
        weight = tfidf_weights.get(word, job_counter[word])
        explanation_parts.append(f"{word} (weight: {round(weight, 3)})")

    return "Matching keywords with weights: " + ", ".join(explanation_parts)


def match_candidate_to_job(
    candidate_text: str,
    job_text: str,
    threshold: float = 60.0,
    candidate_data: dict = None,
    job_requirements: dict = None
):
    """
    Match a candidate to a single job with explanation and improvement analysis.
    Returns None if below threshold.
    """
    score = calculate_composite_score(
        candidate_text, 
        job_text, 
        candidate_data, 
        job_requirements
    )

    if not passes_threshold(score, threshold):
        return None

    explanation = explain_match(candidate_text, job_text)
    
    # Generate improvement analysis
    analysis = generate_improvement_analysis(
        candidate_data or {},
        job_requirements or {"job_title": "", "skills": []}
    )

    return {
        "match_score": score,
        "status": "matched",
        "explanation": explanation,
        "improvement_analysis": analysis
    }


def batch_match_candidate_to_jobs(
    candidate_text: str,
    jobs: list[dict],
    threshold: float = 60.0,
    candidate_data: dict = None
) -> list[dict]:
    """
    Match a single candidate to multiple job postings.
    
    Args:
        candidate_text (str)
        jobs (list[dict]): Each dict must have at least 'job_id' and 'job_text'
        threshold (float): Minimum score to include
        candidate_data (dict): Structured candidate info (profession, skills, etc.)

    Returns:
        list[dict]: Filtered matches with score, explanation, and analysis
    """
    results = []
    for job in jobs:
        job_id = job.get("job_id")
        job_text = job.get("job_text", "")
        
        # Extract job requirements from job_text if not explicitly provided
        # For now, we assume job_text contains the full description
        # We can also expect jobs to have 'job_title' and 'skills'
        job_requirements = {
            "job_title": job.get("job_title", ""),
            "skills": job.get("skills", []),
            "experience_level": job.get("experience_level", "")
        }
        
        match = match_candidate_to_job(
            candidate_text, 
            job_text, 
            threshold, 
            candidate_data, 
            job_requirements
        )
        if match:
            match["job_id"] = job_id
            results.append(match)
    return results


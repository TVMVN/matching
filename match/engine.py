import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from match.embeddings import get_embedding
from match.filters import passes_threshold
from utils.text import normalize_text

from collections import Counter


from utils.text import normalize_text
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer



def calculate_similarity(candidate_text: str, job_text: str) -> float:
    """
    Calculate cosine similarity score between candidate and job text.

    Returns:
        float: Similarity score as a percentage (0 - 100)
    """
    candidate_vec = get_embedding(candidate_text)
    job_vec = get_embedding(job_text)

    similarity = cosine_similarity(
        candidate_vec.reshape(1, -1),
        job_vec.reshape(1, -1)
    )[0][0]

    return round(similarity * 100, 2)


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
    threshold: float = 60.0
):
    """
    Match a candidate to a single job with explanation.
    Returns None if below threshold.
    """
    score = calculate_similarity(candidate_text, job_text)

    if not passes_threshold(score, threshold):
        return None

    explanation = explain_match(candidate_text, job_text)

    return {
        "match_score": score,
        "status": "matched",
        "explanation": explanation
    }


def batch_match_candidate_to_jobs(
    candidate_text: str,
    jobs: list[dict],
    threshold: float = 60.0
) -> list[dict]:
    """
    Match a single candidate to multiple job postings.
    
    Args:
        candidate_text (str)
        jobs (list[dict]): Each dict must have at least 'job_id' and 'job_text'
        threshold (float): Minimum score to include

    Returns:
        list[dict]: Filtered matches with score & explanation
    """
    results = []
    for job in jobs:
        job_id = job.get("job_id")
        job_text = job.get("job_text", "")
        match = match_candidate_to_job(candidate_text, job_text, threshold)
        if match:
            match["job_id"] = job_id
            results.append(match)
    return results


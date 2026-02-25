from fastapi import FastAPI
from pydantic import BaseModel, Field
from typing import Optional, List

from match.engine import batch_match_candidate_to_jobs, explain_match

app = FastAPI(
    title="AI Matching Engine",
    description="Batch matching with TF-IDF weighted explanations, top-N results, and threshold filtering",
    version="1.3.0"
)


class JobItem(BaseModel):
    job_id: int = Field(..., description="Unique job identifier")
    job_text: str = Field(..., description="Job description or requirements")
    job_title: Optional[str] = Field("", description="Job title for profession matching")
    skills: Optional[List[str]] = Field([], description="Required skills for this job")
    experience_level: Optional[str] = Field("", description="Required experience level")


class BatchMatchRequest(BaseModel):
    candidate_text: str = Field(..., description="Candidate profile text")
    jobs: List[JobItem] = Field(..., description="List of jobs to match against")
    threshold: Optional[float] = Field(60.0, description="Minimum match score (%) to include")
    top_n: Optional[int] = Field(None, description="Return only top N matches (sorted by score)")
    profession: Optional[str] = Field("", description="Candidate profession for role alignment")
    skills: Optional[List[str]] = Field([], description="Candidate skills for matching")
    experience_level: Optional[str] = Field("", description="Candidate experience level")


class MatchResponseItem(BaseModel):
    job_id: int
    match_score: float
    status: str
    explanation: str
    improvement_analysis: Optional[dict] = Field(None, description="Detailed analysis of gaps and recommendations")


@app.get("/")
def health_check():
    return {"status": "ok"}


@app.post("/batch_match", response_model=List[MatchResponseItem])
def batch_match(request: BatchMatchRequest):
    """
    Match a candidate to multiple jobs.
    Returns top-N matches >= threshold with TF-IDF weighted keyword explanation.
    """
    jobs_list = [{"job_id": job.job_id, "job_text": job.job_text} for job in request.jobs]
    all_jobs_texts = [job["job_text"] for job in jobs_list]

    results = []

    candidate_data = {
        "profession": request.profession,
        "skills": request.skills,
        "experience_level": request.experience_level
    }

    # Batch match with explanations
    for job in request.jobs:
        job_dict = job.dict()
        score_result = batch_match_candidate_to_jobs(
            candidate_text=request.candidate_text,
            jobs=[job_dict],
            threshold=request.threshold,
            candidate_data=candidate_data
        )

        if score_result:
            # Compute TF-IDF weighted explanation
            job_text = job.job_text
            explanation = explain_match(
                candidate_text=request.candidate_text,
                job_text=job_text,
                all_jobs_texts=all_jobs_texts
            )

            match_item = score_result[0]  # batch_match returns a list
            match_item["explanation"] = explanation
            results.append(match_item)

    # Sort descending by match_score
    results.sort(key=lambda x: x["match_score"], reverse=True)

    # Apply top-N if specified
    if request.top_n is not None and request.top_n > 0:
        results = results[:request.top_n]

    return results

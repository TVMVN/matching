from fastapi import FastAPI
from pydantic import BaseModel, Field
from typing import Optional, List

from matching.engine import batch_match_candidate_to_jobs

app = FastAPI(
    title="AI Matching Engine",
    description="Batch matching with top-N results and weighted keyword explanations",
    version="1.2.0"
)


class JobItem(BaseModel):
    job_id: int = Field(..., description="Unique job identifier")
    job_text: str = Field(..., description="Job description or requirements")


class BatchMatchRequest(BaseModel):
    candidate_text: str = Field(..., description="Candidate profile text")
    jobs: List[JobItem] = Field(..., description="List of jobs to match against")
    threshold: Optional[float] = Field(60.0, description="Minimum match score (%) to include")
    top_n: Optional[int] = Field(None, description="Return only top N matches (sorted by score)")


class MatchResponseItem(BaseModel):
    job_id: int
    match_score: float
    status: str
    explanation: str


@app.get("/")
def health_check():
    return {"status": "ok"}


@app.post("/batch_match", response_model=List[MatchResponseItem])
def batch_match(request: BatchMatchRequest):
    """
    Match a candidate to multiple jobs.
    Returns top-N matches >= threshold with weighted keyword explanation.
    """
    jobs_list = [{"job_id": job.job_id, "job_text": job.job_text} for job in request.jobs]

    results = batch_match_candidate_to_jobs(
        candidate_text=request.candidate_text,
        jobs=jobs_list,
        threshold=request.threshold
    )

    # Sort descending by match_score
    results.sort(key=lambda x: x["match_score"], reverse=True)

    # Apply top-N if specified
    if request.top_n is not None and request.top_n > 0:
        results = results[:request.top_n]

    return results

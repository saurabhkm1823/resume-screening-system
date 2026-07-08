"""API routes for candidate/job matching, ranking, filtering, and shortlisting."""
import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.embeddings.faiss_index import faiss_index_manager
from app.models.candidate import Candidate
from app.notifications.email_service import email_service
from app.schemas.match import RankingResponse, ShortlistRequest
from app.services import job_service, matching_service

router = APIRouter(prefix="/matching", tags=["Matching & Ranking"])


@router.get("/jobs/{job_id}/rankings", response_model=RankingResponse)
def get_rankings(
    job_id: uuid.UUID,
    skills: Optional[List[str]] = Query(None, description="Filter by required skills"),
    min_experience_years: Optional[float] = Query(None, ge=0),
    education: Optional[str] = Query(None),
    min_score: Optional[float] = Query(None, ge=0, le=100),
    db: Session = Depends(get_db),
):
    """Rank all candidates against a job, with optional filters."""
    job = job_service.get_job(db, job_id)
    rankings = matching_service.rank_candidates_for_job(
        db,
        job_id=job_id,
        min_experience_years=min_experience_years,
        education_filter=education,
        skills_filter=skills,
        min_score=min_score,
    )
    return RankingResponse(
        job_id=job.id,
        job_title=job.title,
        total_candidates=len(rankings),
        rankings=rankings,
    )


@router.get("/jobs/{job_id}/semantic-search")
def semantic_search_for_job(job_id: uuid.UUID, top_k: int = 10, db: Session = Depends(get_db)):
    """Use the FAISS index to find candidates whose resumes are semantically closest
    to the job description embedding (fast approximate search, independent of the
    full weighted ranking pipeline)."""
    job = job_service.get_job(db, job_id)
    raw_results = faiss_index_manager.search(job.description, top_k=top_k)

    enriched = []
    for candidate_id_str, score in raw_results:
        candidate = db.query(Candidate).filter(Candidate.id == uuid.UUID(candidate_id_str)).first()
        if candidate:
            enriched.append({
                "candidate_id": str(candidate.id),
                "candidate_name": candidate.full_name,
                "similarity_score": round(score * 100, 2),
            })

    return {"job_id": str(job_id), "job_title": job.title, "results": enriched}


@router.post("/shortlist")
def shortlist_candidates(request: ShortlistRequest, db: Session = Depends(get_db)):
    """Mark candidates as shortlisted for a job, optionally sending notification emails."""
    job = job_service.get_job(db, request.job_id)
    shortlisted_count = matching_service.shortlist_candidates(db, request.job_id, request.candidate_ids)

    emails_sent = 0
    if request.send_email:
        for candidate_id in request.candidate_ids:
            candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
            if candidate and candidate.email:
                match_result = matching_service.compute_match_for_pair(db, job, candidate, persist=False)
                email_service.send_shortlist_notification(
                    to_email=candidate.email,
                    candidate_name=candidate.full_name,
                    job_title=job.title,
                    company_name=job.company,
                    match_score=match_result["overall_score"],
                    matched_skills=match_result["matched_skills"],
                )
                emails_sent += 1

    return {
        "job_id": str(request.job_id),
        "shortlisted_count": shortlisted_count,
        "emails_sent": emails_sent,
    }

"""API routes for AI-generated interview questions."""
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.exceptions import CandidateNotFoundError, JobNotFoundError
from app.database.session import get_db
from app.models.candidate import Candidate
from app.models.job import Job
from app.services.interview_service import generate_interview_questions

router = APIRouter(prefix="/interview", tags=["Interview Question Generator"])


@router.get("/candidates/{candidate_id}/questions")
def get_interview_questions(
    candidate_id: uuid.UUID,
    job_id: Optional[uuid.UUID] = Query(None, description="Optionally tailor questions to a specific job"),
    num_questions: int = Query(10, ge=1, le=25),
    db: Session = Depends(get_db),
):
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise CandidateNotFoundError(f"Candidate with id {candidate_id} not found.")

    job_required_skills = None
    if job_id:
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise JobNotFoundError(f"Job with id {job_id} not found.")
        job_required_skills = job.required_skills

    questions = generate_interview_questions(
        skills=candidate.skills or [],
        experience=candidate.experience or [],
        job_required_skills=job_required_skills,
        num_questions=num_questions,
    )
    return {
        "candidate_id": str(candidate_id),
        "candidate_name": candidate.full_name,
        "total_questions": len(questions),
        "questions": questions,
    }

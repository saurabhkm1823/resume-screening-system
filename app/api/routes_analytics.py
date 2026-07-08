"""API routes for resume analytics and per-candidate insights."""
import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.services import analytics_service

router = APIRouter(prefix="/analytics", tags=["Analytics & Insights"])


@router.get("/resumes")
def resume_analytics(db: Session = Depends(get_db)):
    """System-wide resume/job/matching analytics."""
    return analytics_service.get_resume_analytics(db)


@router.get("/candidates/{candidate_id}/insights")
def candidate_insights(candidate_id: uuid.UUID, db: Session = Depends(get_db)):
    """Detailed insights for a single candidate across all jobs they've been matched against."""
    return analytics_service.get_candidate_insights(db, candidate_id)

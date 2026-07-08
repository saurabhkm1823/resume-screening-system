"""API routes for exporting ranked/shortlisted candidates to CSV or Excel."""
import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import io

from app.database.session import get_db
from app.services import export_service, job_service, matching_service

router = APIRouter(prefix="/export", tags=["Export"])


@router.get("/jobs/{job_id}/csv")
def export_rankings_csv(
    job_id: uuid.UUID,
    min_score: Optional[float] = Query(None, ge=0, le=100),
    db: Session = Depends(get_db),
):
    job = job_service.get_job(db, job_id)
    rankings = matching_service.rank_candidates_for_job(db, job_id=job_id, min_score=min_score)
    csv_bytes = export_service.export_to_csv(rankings)
    filename = f"{job.title.replace(' ', '_')}_shortlist.csv"
    return StreamingResponse(
        io.BytesIO(csv_bytes),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@router.get("/jobs/{job_id}/excel")
def export_rankings_excel(
    job_id: uuid.UUID,
    min_score: Optional[float] = Query(None, ge=0, le=100),
    db: Session = Depends(get_db),
):
    job = job_service.get_job(db, job_id)
    rankings = matching_service.rank_candidates_for_job(db, job_id=job_id, min_score=min_score)
    excel_bytes = export_service.export_to_excel(rankings)
    filename = f"{job.title.replace(' ', '_')}_shortlist.xlsx"
    return StreamingResponse(
        io.BytesIO(excel_bytes),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )

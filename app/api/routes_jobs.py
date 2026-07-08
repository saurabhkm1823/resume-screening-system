"""API routes for job description CRUD operations."""
import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.job import JobCreate, JobListResponse, JobResponse, JobUpdate
from app.services import job_service

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.post("", response_model=JobResponse, status_code=201)
def create_job(job_data: JobCreate, db: Session = Depends(get_db)):
    """Create a new job description."""
    return job_service.create_job(db, job_data)


@router.get("", response_model=JobListResponse)
def list_jobs(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    items, total = job_service.list_jobs(db, skip, limit)
    return JobListResponse(total=total, items=items)


@router.get("/{job_id}", response_model=JobResponse)
def get_job(job_id: uuid.UUID, db: Session = Depends(get_db)):
    return job_service.get_job(db, job_id)


@router.put("/{job_id}", response_model=JobResponse)
def update_job(job_id: uuid.UUID, job_data: JobUpdate, db: Session = Depends(get_db)):
    return job_service.update_job(db, job_id, job_data)


@router.delete("/{job_id}", status_code=204)
def delete_job(job_id: uuid.UUID, db: Session = Depends(get_db)):
    job_service.delete_job(db, job_id)
    return None

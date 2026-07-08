"""Job Service — CRUD operations for job descriptions."""
import uuid
from typing import List, Optional

from sqlalchemy.orm import Session

from app.core.exceptions import JobNotFoundError
from app.models.job import Job
from app.schemas.job import JobCreate, JobUpdate


def create_job(db: Session, job_data: JobCreate) -> Job:
    job = Job(**job_data.model_dump())
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def get_job(db: Session, job_id: uuid.UUID) -> Job:
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise JobNotFoundError(f"Job with id {job_id} not found.")
    return job


def list_jobs(db: Session, skip: int = 0, limit: int = 50) -> tuple[List[Job], int]:
    total = db.query(Job).count()
    items = db.query(Job).order_by(Job.created_at.desc()).offset(skip).limit(limit).all()
    return items, total


def update_job(db: Session, job_id: uuid.UUID, job_data: JobUpdate) -> Job:
    job = get_job(db, job_id)
    update_fields = job_data.model_dump(exclude_unset=True)
    for key, value in update_fields.items():
        setattr(job, key, value)
    db.commit()
    db.refresh(job)
    return job


def delete_job(db: Session, job_id: uuid.UUID) -> None:
    job = get_job(db, job_id)
    db.delete(job)
    db.commit()

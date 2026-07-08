"""API routes for resume upload and retrieval."""
import uuid
from typing import List

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.exceptions import ResumeNotFoundError
from app.database.session import get_db
from app.models.resume import Resume
from app.schemas.candidate import CandidateResponse
from app.schemas.resume import BulkUploadResponse, ResumeUploadResponse
from app.services.resume_service import process_resume_upload

router = APIRouter(prefix="/resumes", tags=["Resumes"])


@router.post("/upload", response_model=ResumeUploadResponse, status_code=201)
async def upload_resume(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload a single resume (PDF or DOCX) for parsing and candidate creation."""
    content = await file.read()
    resume = process_resume_upload(db, file, content)
    return ResumeUploadResponse(
        id=resume.id,
        original_filename=resume.original_filename,
        file_type=resume.file_type,
        parsing_status=resume.parsing_status,
        extraction_method=resume.extraction_method,
        parsing_error=resume.parsing_error,
        uploaded_at=resume.uploaded_at,
        candidate=CandidateResponse.model_validate(resume.candidate),
    )


@router.post("/upload/bulk", response_model=BulkUploadResponse, status_code=201)
async def upload_resumes_bulk(files: List[UploadFile] = File(...), db: Session = Depends(get_db)):
    """Upload multiple resumes in a single request."""
    results = []
    errors = []
    successful = 0

    for file in files:
        try:
            content = await file.read()
            resume = process_resume_upload(db, file, content)
            results.append(ResumeUploadResponse(
                id=resume.id,
                original_filename=resume.original_filename,
                file_type=resume.file_type,
                parsing_status=resume.parsing_status,
                extraction_method=resume.extraction_method,
                parsing_error=resume.parsing_error,
                uploaded_at=resume.uploaded_at,
                candidate=CandidateResponse.model_validate(resume.candidate),
            ))
            successful += 1
        except Exception as exc:
            errors.append({"filename": file.filename, "error": str(exc)})

    return BulkUploadResponse(
        total_uploaded=len(files),
        successful=successful,
        failed=len(errors),
        results=results,
        errors=errors,
    )


@router.get("/{resume_id}", response_model=ResumeUploadResponse)
def get_resume(resume_id: uuid.UUID, db: Session = Depends(get_db)):
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    if not resume:
        raise ResumeNotFoundError(f"Resume with id {resume_id} not found.")
    return ResumeUploadResponse(
        id=resume.id,
        original_filename=resume.original_filename,
        file_type=resume.file_type,
        parsing_status=resume.parsing_status,
        extraction_method=resume.extraction_method,
        parsing_error=resume.parsing_error,
        uploaded_at=resume.uploaded_at,
        candidate=CandidateResponse.model_validate(resume.candidate),
    )


@router.get("", response_model=List[ResumeUploadResponse])
def list_resumes(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    resumes = db.query(Resume).order_by(Resume.uploaded_at.desc()).offset(skip).limit(limit).all()
    return [
        ResumeUploadResponse(
            id=r.id,
            original_filename=r.original_filename,
            file_type=r.file_type,
            parsing_status=r.parsing_status,
            extraction_method=r.extraction_method,
            parsing_error=r.parsing_error,
            uploaded_at=r.uploaded_at,
            candidate=CandidateResponse.model_validate(r.candidate),
        )
        for r in resumes
    ]

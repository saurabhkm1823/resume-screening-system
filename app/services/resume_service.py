"""
Resume Service — orchestrates the resume upload pipeline:
save file -> extract text (with OCR fallback) -> parse structured fields
-> persist Candidate + Resume records -> index embedding in FAISS.
"""
import logging
import os
import uuid
from pathlib import Path

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import FileTooLargeError, UnsupportedFileTypeError
from app.embeddings.faiss_index import faiss_index_manager
from app.models.candidate import Candidate
from app.models.resume import Resume
from app.utils.resume_parser import parse_resume_text
from app.utils.text_extraction import extract_text

logger = logging.getLogger(__name__)


def _validate_file(file: UploadFile, content: bytes) -> str:
    ext = Path(file.filename).suffix.lower()
    if ext not in settings.ALLOWED_RESUME_EXTENSIONS:
        raise UnsupportedFileTypeError(
            f"Unsupported file type '{ext}'. Allowed types: {settings.ALLOWED_RESUME_EXTENSIONS}"
        )
    size_mb = len(content) / (1024 * 1024)
    if size_mb > settings.MAX_UPLOAD_SIZE_MB:
        raise FileTooLargeError(
            f"File size {size_mb:.2f}MB exceeds the {settings.MAX_UPLOAD_SIZE_MB}MB limit."
        )
    return ext


def _save_file(content: bytes, ext: str) -> str:
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    stored_name = f"{uuid.uuid4()}{ext}"
    stored_path = os.path.join(settings.UPLOAD_DIR, stored_name)
    with open(stored_path, "wb") as f:
        f.write(content)
    return stored_path


def process_resume_upload(db: Session, file: UploadFile, content: bytes) -> Resume:
    """
    Full pipeline for a single resume upload. Returns the persisted Resume
    ORM object (with its related Candidate eagerly populated).
    """
    ext = _validate_file(file, content)
    stored_path = _save_file(content, ext)

    resume = Resume(
        candidate_id=None,
        original_filename=file.filename,
        stored_path=stored_path,
        file_type=ext.replace(".", ""),
        file_size_bytes=len(content),
        parsing_status="pending",
    )

    try:
        raw_text, extraction_method = extract_text(stored_path, ext)
        parsed = parse_resume_text(raw_text)

        candidate = Candidate(
            full_name=parsed.full_name,
            email=parsed.email,
            phone_number=parsed.phone_number,
            skills=parsed.skills,
            education=parsed.education,
            experience=parsed.experience,
            certifications=parsed.certifications,
            total_experience_years=parsed.total_experience_years,
            raw_text=parsed.raw_text,
            summary=parsed.summary,
        )
        db.add(candidate)
        db.flush()  # populate candidate.id without committing

        resume.candidate_id = candidate.id
        resume.extraction_method = extraction_method
        resume.parsing_status = "success"

        db.add(resume)
        db.commit()
        db.refresh(resume)
        db.refresh(candidate)

        # Index the candidate's resume text for semantic search (best-effort)
        try:
            faiss_index_manager.add_candidate(str(candidate.id), parsed.raw_text)
        except Exception as exc:
            logger.warning("FAISS indexing failed for candidate %s: %s", candidate.id, exc)

        return resume

    except Exception as exc:
        db.rollback()
        logger.error("Resume parsing failed for %s: %s", file.filename, exc)
        # Persist a failed-parse record so the failure is auditable, with a
        # placeholder candidate so the FK constraint is satisfied.
        fallback_candidate = Candidate(full_name=None, email=None)
        db.add(fallback_candidate)
        db.flush()
        resume.candidate_id = fallback_candidate.id
        resume.parsing_status = "failed"
        resume.parsing_error = str(exc)
        db.add(resume)
        db.commit()
        db.refresh(resume)
        raise

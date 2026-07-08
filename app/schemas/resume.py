"""Pydantic schemas for Resume upload/response."""
import uuid
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict

from app.schemas.candidate import CandidateResponse


class ResumeUploadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    original_filename: str
    file_type: str
    parsing_status: str
    extraction_method: Optional[str] = None
    parsing_error: Optional[str] = None
    uploaded_at: datetime
    candidate: CandidateResponse


class BulkUploadResponse(BaseModel):
    total_uploaded: int
    successful: int
    failed: int
    results: List[ResumeUploadResponse]
    errors: List[dict] = []

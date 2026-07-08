"""Pydantic schemas for Candidate resources."""
import uuid
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, EmailStr


class CandidateBase(BaseModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone_number: Optional[str] = None
    skills: List[str] = []
    education: List[str] = []
    experience: List[str] = []
    certifications: List[str] = []
    total_experience_years: Optional[str] = None
    summary: Optional[str] = None


class CandidateCreate(CandidateBase):
    pass


class CandidateResponse(CandidateBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    created_at: datetime
    updated_at: datetime


class CandidateListResponse(BaseModel):
    total: int
    items: List[CandidateResponse]

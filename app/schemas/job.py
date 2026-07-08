"""Pydantic schemas for Job Description resources."""
import uuid
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class JobBase(BaseModel):
    title: str = Field(..., min_length=2, max_length=255)
    company: Optional[str] = None
    description: str = Field(..., min_length=10)
    required_skills: List[str] = []
    preferred_skills: List[str] = []
    min_experience_years: Optional[str] = "0"
    required_education: Optional[str] = None
    location: Optional[str] = None
    employment_type: Optional[str] = "Full-time"


class JobCreate(JobBase):
    pass


class JobUpdate(BaseModel):
    title: Optional[str] = None
    company: Optional[str] = None
    description: Optional[str] = None
    required_skills: Optional[List[str]] = None
    preferred_skills: Optional[List[str]] = None
    min_experience_years: Optional[str] = None
    required_education: Optional[str] = None
    location: Optional[str] = None
    employment_type: Optional[str] = None


class JobResponse(JobBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    created_at: datetime
    updated_at: datetime


class JobListResponse(BaseModel):
    total: int
    items: List[JobResponse]

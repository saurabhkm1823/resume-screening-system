"""Pydantic schemas for candidate/job matching results."""
import uuid
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class MatchResult(BaseModel):
    """Canonical match result shape required by the problem statement."""
    candidate_id: uuid.UUID
    candidate_name: Optional[str] = None
    candidate_email: Optional[str] = None
    score: float = Field(..., ge=0, le=100)
    matched_skills: List[str] = []
    missing_skills: List[str] = []
    preferred_skills: List[str] = []
    skill_score: float
    semantic_score: float
    experience_score: float
    education_score: float


class MatchResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    job_id: uuid.UUID
    candidate_id: uuid.UUID
    overall_score: float
    skill_score: float
    semantic_score: float
    experience_score: float
    education_score: float
    matched_skills: List[str]
    missing_skills: List[str]
    preferred_skills_matched: List[str]
    is_shortlisted: bool
    notified: bool
    created_at: datetime


class RankingResponse(BaseModel):
    job_id: uuid.UUID
    job_title: str
    total_candidates: int
    rankings: List[MatchResult]


class FilterParams(BaseModel):
    skills: Optional[List[str]] = None
    min_experience_years: Optional[float] = None
    education: Optional[str] = None
    min_score: Optional[float] = None


class ShortlistRequest(BaseModel):
    job_id: uuid.UUID
    candidate_ids: List[uuid.UUID]
    send_email: bool = False

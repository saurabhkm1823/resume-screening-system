"""
Job Description ORM model.
"""
import uuid
from datetime import datetime

from sqlalchemy import Column, String, DateTime, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from app.database.session import Base


class Job(Base):
    __tablename__ = "jobs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False, index=True)
    company = Column(String(255), nullable=True)
    description = Column(Text, nullable=False)

    required_skills = Column(JSONB, nullable=False, default=list)
    preferred_skills = Column(JSONB, nullable=False, default=list)
    min_experience_years = Column(String(10), nullable=True, default="0")
    required_education = Column(String(255), nullable=True)

    location = Column(String(255), nullable=True)
    employment_type = Column(String(50), nullable=True, default="Full-time")

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    matches = relationship("Match", back_populates="job", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Job id={self.id} title={self.title!r}>"

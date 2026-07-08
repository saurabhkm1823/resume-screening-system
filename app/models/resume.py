"""
Resume ORM model — represents an uploaded resume file and its parsed metadata.
"""
import uuid
from datetime import datetime

from sqlalchemy import Column, String, DateTime, Text, ForeignKey, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database.session import Base


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    candidate_id = Column(UUID(as_uuid=True), ForeignKey("candidates.id", ondelete="CASCADE"), nullable=False)

    original_filename = Column(String(500), nullable=False)
    stored_path = Column(String(1000), nullable=False)
    file_type = Column(String(10), nullable=False)  # pdf / docx
    file_size_bytes = Column(Integer, nullable=True)

    extraction_method = Column(String(50), nullable=True, default="text")  # text | ocr
    parsing_status = Column(String(20), nullable=False, default="pending")  # pending|success|failed
    parsing_error = Column(Text, nullable=True)

    uploaded_at = Column(DateTime, default=datetime.utcnow)

    candidate = relationship("Candidate", back_populates="resumes")

    def __repr__(self) -> str:
        return f"<Resume id={self.id} file={self.original_filename!r}>"

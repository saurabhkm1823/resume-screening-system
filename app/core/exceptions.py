"""
Custom exception hierarchy for the Resume Screening System.
All application-specific errors derive from AppException so the
global exception handler middleware can process them uniformly.
"""
from typing import Any, Dict, Optional


class AppException(Exception):
    """Base class for all application-specific exceptions."""

    status_code: int = 500
    error_code: str = "INTERNAL_ERROR"

    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        self.message = message
        self.details = details or {}
        super().__init__(message)


class ResumeParsingError(AppException):
    status_code = 422
    error_code = "RESUME_PARSING_ERROR"


class UnsupportedFileTypeError(AppException):
    status_code = 415
    error_code = "UNSUPPORTED_FILE_TYPE"


class FileTooLargeError(AppException):
    status_code = 413
    error_code = "FILE_TOO_LARGE"


class JobNotFoundError(AppException):
    status_code = 404
    error_code = "JOB_NOT_FOUND"


class CandidateNotFoundError(AppException):
    status_code = 404
    error_code = "CANDIDATE_NOT_FOUND"


class ResumeNotFoundError(AppException):
    status_code = 404
    error_code = "RESUME_NOT_FOUND"


class MatchingEngineError(AppException):
    status_code = 500
    error_code = "MATCHING_ENGINE_ERROR"


class EmbeddingGenerationError(AppException):
    status_code = 500
    error_code = "EMBEDDING_GENERATION_ERROR"


class OCRProcessingError(AppException):
    status_code = 422
    error_code = "OCR_PROCESSING_ERROR"


class EmailDeliveryError(AppException):
    status_code = 502
    error_code = "EMAIL_DELIVERY_ERROR"


class ExportGenerationError(AppException):
    status_code = 500
    error_code = "EXPORT_GENERATION_ERROR"


class ValidationFailedError(AppException):
    status_code = 400
    error_code = "VALIDATION_FAILED"

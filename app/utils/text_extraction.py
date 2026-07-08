"""
Low-level text extraction utilities for PDF and DOCX files.
Falls back to OCR (via app.ocr.ocr_engine) when a PDF page contains
no extractable text layer (i.e. it is a scanned/image-based page).
"""
import logging
import os

import docx
import fitz  # PyMuPDF

from app.core.exceptions import ResumeParsingError
from app.ocr.ocr_engine import ocr_engine

logger = logging.getLogger(__name__)

MIN_CHARS_PER_PAGE_BEFORE_OCR = 20


def extract_text_from_pdf(file_path: str) -> tuple[str, str]:
    """
    Extract text from a PDF file.
    Returns a tuple of (extracted_text, extraction_method) where
    extraction_method is either 'text' or 'ocr'.
    """
    if not os.path.exists(file_path):
        raise ResumeParsingError(f"File not found: {file_path}")

    text_chunks = []
    used_ocr = False

    try:
        doc = fitz.open(file_path)
    except Exception as exc:
        raise ResumeParsingError(f"Unable to open PDF file: {exc}") from exc

    try:
        for page_index in range(len(doc)):
            page = doc.load_page(page_index)
            page_text = page.get_text("text").strip()

            if len(page_text) < MIN_CHARS_PER_PAGE_BEFORE_OCR:
                # Likely a scanned/image page — fall back to OCR
                logger.info(
                    "Page %d of %s has insufficient text layer; running OCR.",
                    page_index, file_path,
                )
                pix = page.get_pixmap(dpi=300)
                image_bytes = pix.tobytes("png")
                ocr_text = ocr_engine.extract_text_from_image_bytes(image_bytes)
                if ocr_text.strip():
                    page_text = ocr_text
                    used_ocr = True

            text_chunks.append(page_text)
    finally:
        doc.close()

    full_text = "\n".join(text_chunks).strip()
    if not full_text:
        raise ResumeParsingError("No text could be extracted from the PDF, even after OCR fallback.")

    return full_text, ("ocr" if used_ocr else "text")


def extract_text_from_docx(file_path: str) -> tuple[str, str]:
    """Extract text (paragraphs + tables) from a DOCX file."""
    if not os.path.exists(file_path):
        raise ResumeParsingError(f"File not found: {file_path}")

    try:
        document = docx.Document(file_path)
    except Exception as exc:
        raise ResumeParsingError(f"Unable to open DOCX file: {exc}") from exc

    parts = []
    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            parts.append(paragraph.text.strip())

    for table in document.tables:
        for row in table.rows:
            row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
            if row_text:
                parts.append(row_text)

    full_text = "\n".join(parts).strip()
    if not full_text:
        raise ResumeParsingError("No text could be extracted from the DOCX file.")

    return full_text, "text"


def extract_text(file_path: str, file_extension: str) -> tuple[str, str]:
    """Dispatch extraction based on file extension. Returns (text, extraction_method)."""
    ext = file_extension.lower()
    if ext == ".pdf":
        return extract_text_from_pdf(file_path)
    if ext == ".docx":
        return extract_text_from_docx(file_path)
    raise ResumeParsingError(f"Unsupported file extension: {ext}")

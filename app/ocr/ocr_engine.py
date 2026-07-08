"""
OCR Engine — extracts text from scanned/image-based resume pages.

Uses pytesseract as the primary (lightweight, fast) engine and can
optionally fall back to EasyOCR for harder cases (handwriting-like
fonts, low contrast scans, non-Latin scripts). EasyOCR is loaded lazily
since it is heavy (downloads model weights on first use).
"""
import io
import logging

import pytesseract
from PIL import Image

from app.core.exceptions import OCRProcessingError

logger = logging.getLogger(__name__)


class OCREngine:
    """Wraps pytesseract (primary) and EasyOCR (fallback) for image-to-text OCR."""

    def __init__(self) -> None:
        self._easyocr_reader = None  # lazy-loaded

    def _get_easyocr_reader(self):
        if self._easyocr_reader is None:
            import easyocr  # imported lazily to avoid slow startup / heavy GPU deps
            logger.info("Initializing EasyOCR reader (first use, this may take a moment)...")
            self._easyocr_reader = easyocr.Reader(["en"], gpu=False)
        return self._easyocr_reader

    def extract_text_from_image_bytes(self, image_bytes: bytes) -> str:
        """Extract text from raw image bytes using pytesseract, falling back to EasyOCR."""
        try:
            image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        except Exception as exc:
            raise OCRProcessingError(f"Unable to open image for OCR: {exc}") from exc

        text = ""
        try:
            text = pytesseract.image_to_string(image).strip()
        except Exception as exc:
            logger.warning("pytesseract failed (%s); attempting EasyOCR fallback.", exc)

        if len(text) < 10:
            try:
                reader = self._get_easyocr_reader()
                import numpy as np
                results = reader.readtext(np.array(image), detail=0, paragraph=True)
                easyocr_text = "\n".join(results).strip()
                if len(easyocr_text) > len(text):
                    text = easyocr_text
            except Exception as exc:
                logger.warning("EasyOCR fallback also failed: %s", exc)

        return text

    def extract_text_from_image_path(self, image_path: str) -> str:
        with open(image_path, "rb") as f:
            return self.extract_text_from_image_bytes(f.read())


ocr_engine = OCREngine()

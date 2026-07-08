"""
Resume Parsing Engine.

Extracts structured fields (name, email, phone, skills, education,
experience, certifications) from raw resume text using a combination
of regex heuristics and spaCy Named Entity Recognition.

Handles multiple resume layouts and formatting inconsistencies by using
several fallback strategies for each field rather than assuming a single
fixed template.
"""
import re
from dataclasses import dataclass, field
from typing import List, Optional

import spacy

from app.core.config import settings
from app.utils.skill_extractor import extract_skills

EMAIL_REGEX = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_REGEX = re.compile(
    r"(\+?\d{1,3}[-.\s]?)?(\(?\d{2,4}\)?[-.\s]?)?\d{3,4}[-.\s]?\d{3,4}(?:[-.\s]?\d{2,4})?"
)
EXPERIENCE_YEARS_REGEX = re.compile(
    r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years|yrs|year)\s*(?:of)?\s*(?:experience|exp)?", re.IGNORECASE
)

EDUCATION_KEYWORDS = [
    "bachelor", "b.tech", "btech", "b.e", "be ", "bsc", "b.sc", "ba ",
    "master", "m.tech", "mtech", "m.e", "msc", "m.sc", "mba", "ma ",
    "phd", "ph.d", "doctorate", "diploma", "associate degree",
    "high school", "university", "college", "institute of technology",
]

CERTIFICATION_KEYWORDS = [
    "certified", "certification", "certificate", "aws certified",
    "pmp", "scrum master", "csm", "cka", "ckad", "azure certified",
    "google certified", "comptia", "cissp", "ccna", "oracle certified",
]

SECTION_HEADERS = {
    "experience": ["experience", "work experience", "employment history", "professional experience"],
    "education": ["education", "academic background", "qualifications"],
    "certifications": ["certifications", "certificates", "licenses"],
    "skills": ["skills", "technical skills", "core competencies", "key skills"],
}

_nlp_cache = None


def _get_nlp():
    global _nlp_cache
    if _nlp_cache is None:
        _nlp_cache = spacy.load(settings.SPACY_MODEL)
    return _nlp_cache


@dataclass
class ParsedResume:
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone_number: Optional[str] = None
    skills: List[str] = field(default_factory=list)
    education: List[str] = field(default_factory=list)
    experience: List[str] = field(default_factory=list)
    certifications: List[str] = field(default_factory=list)
    total_experience_years: Optional[str] = None
    summary: Optional[str] = None
    raw_text: str = ""


def _extract_email(text: str) -> Optional[str]:
    match = EMAIL_REGEX.search(text)
    return match.group(0) if match else None


def _extract_phone(text: str) -> Optional[str]:
    for line in text.splitlines()[:40]:
        match = PHONE_REGEX.search(line)
        if match:
            candidate = match.group(0).strip()
            digits = re.sub(r"\D", "", candidate)
            if 7 <= len(digits) <= 15:
                return candidate
    match = PHONE_REGEX.search(text)
    if match:
        digits = re.sub(r"\D", "", match.group(0))
        if 7 <= len(digits) <= 15:
            return match.group(0).strip()
    return None


def _extract_name(text: str) -> Optional[str]:
    """
    Heuristic: the candidate's name is usually one of the first non-empty
    lines that isn't an email/phone/URL and passes spaCy's PERSON NER check.
    """
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()][:10]

    nlp = _get_nlp()
    for line in lines:
        if EMAIL_REGEX.search(line) or "http" in line.lower():
            continue
        if len(line.split()) > 6 or len(line) > 60:
            continue
        doc = nlp(line)
        person_ents = [ent.text for ent in doc.ents if ent.label_ == "PERSON"]
        if person_ents:
            return person_ents[0].strip()

    # Fallback: first short line with 2-4 capitalized words looks like a name
    for line in lines:
        words = line.split()
        if 1 < len(words) <= 4 and all(w[0:1].isupper() for w in words if w[0:1].isalpha()):
            if not EMAIL_REGEX.search(line):
                return line
    return None


def _find_section(text: str, keywords: List[str]) -> str:
    """Return the block of text following the first matching section header."""
    lines = text.splitlines()
    lower_lines = [ln.strip().lower() for ln in lines]

    start_idx = None
    for i, line in enumerate(lower_lines):
        cleaned = line.strip(":- ").strip()
        if any(cleaned == kw or cleaned.startswith(kw) for kw in keywords):
            start_idx = i + 1
            break

    if start_idx is None:
        return ""

    all_headers = [h for kws in SECTION_HEADERS.values() for h in kws]
    end_idx = len(lines)
    for j in range(start_idx, len(lines)):
        cleaned = lower_lines[j].strip(":- ").strip()
        if cleaned and any(cleaned == h or cleaned.startswith(h) for h in all_headers):
            end_idx = j
            break

    return "\n".join(lines[start_idx:end_idx]).strip()


def _extract_bullet_list(section_text: str) -> List[str]:
    if not section_text:
        return []
    items = []
    for line in section_text.splitlines():
        cleaned = re.sub(r"^[\u2022\-\*\u25cf\u25aa\d\.\)]+\s*", "", line.strip())
        if cleaned:
            items.append(cleaned)
    return items[:20]


def _extract_total_experience_years(text: str) -> Optional[str]:
    matches = EXPERIENCE_YEARS_REGEX.findall(text)
    if not matches:
        return None
    years = [float(m) for m in matches if m]
    if not years:
        return None
    return str(max(years))


def _extract_education(text: str, section_text: str) -> List[str]:
    items = _extract_bullet_list(section_text)
    if items:
        return items
    # Fallback: scan whole document for lines containing education keywords
    found = []
    for line in text.splitlines():
        low = line.lower()
        if any(kw in low for kw in EDUCATION_KEYWORDS):
            found.append(line.strip())
    return found[:10]


def _extract_certifications(text: str, section_text: str) -> List[str]:
    items = _extract_bullet_list(section_text)
    if items:
        return items
    found = []
    for line in text.splitlines():
        low = line.lower()
        if any(kw in low for kw in CERTIFICATION_KEYWORDS):
            found.append(line.strip())
    return found[:10]


def _extract_experience(text: str, section_text: str) -> List[str]:
    items = _extract_bullet_list(section_text)
    if items:
        return items
    return []


def parse_resume_text(raw_text: str) -> ParsedResume:
    """Parse structured candidate information out of raw resume text."""
    experience_section = _find_section(raw_text, SECTION_HEADERS["experience"])
    education_section = _find_section(raw_text, SECTION_HEADERS["education"])
    certs_section = _find_section(raw_text, SECTION_HEADERS["certifications"])

    parsed = ParsedResume(
        full_name=_extract_name(raw_text),
        email=_extract_email(raw_text),
        phone_number=_extract_phone(raw_text),
        skills=extract_skills(raw_text),
        education=_extract_education(raw_text, education_section),
        experience=_extract_experience(raw_text, experience_section),
        certifications=_extract_certifications(raw_text, certs_section),
        total_experience_years=_extract_total_experience_years(raw_text),
        summary=(raw_text.strip().splitlines()[0][:300] if raw_text.strip() else None),
        raw_text=raw_text,
    )
    return parsed

"""Unit tests for the resume parsing engine and skill extraction."""
from app.utils.resume_parser import parse_resume_text
from app.utils.skill_extractor import compare_skills, extract_skills, normalize_skill

SAMPLE_RESUME_TEXT = """
Jane Doe
jane.doe@example.com
+1 (415) 555-0192

Summary
Experienced backend engineer with 5 years of experience building scalable APIs.

Skills
Python, FastAPI, PostgreSQL, Docker, AWS, Machine Learning

Experience
Senior Backend Engineer at TechCorp
Built and maintained microservices using Python and FastAPI.

Education
Bachelor of Science in Computer Science, State University

Certifications
AWS Certified Solutions Architect
"""


def test_extract_email():
    parsed = parse_resume_text(SAMPLE_RESUME_TEXT)
    assert parsed.email == "jane.doe@example.com"


def test_extract_phone():
    parsed = parse_resume_text(SAMPLE_RESUME_TEXT)
    assert parsed.phone_number is not None
    digits = "".join(ch for ch in parsed.phone_number if ch.isdigit())
    assert 7 <= len(digits) <= 15


def test_extract_skills():
    skills = extract_skills(SAMPLE_RESUME_TEXT)
    assert "python" in skills
    assert "fastapi" in skills
    assert "postgresql" in skills
    assert "docker" in skills


def test_extract_total_experience_years():
    parsed = parse_resume_text(SAMPLE_RESUME_TEXT)
    assert parsed.total_experience_years == "5.0"


def test_extract_certifications():
    parsed = parse_resume_text(SAMPLE_RESUME_TEXT)
    assert any("aws certified" in c.lower() for c in parsed.certifications)


def test_normalize_skill():
    assert normalize_skill("  Python  ") == "python"
    assert normalize_skill("Machine   Learning") == "machine learning"


def test_compare_skills():
    matched, missing, preferred = compare_skills(
        candidate_skills=["python", "docker", "aws"],
        required_skills=["python", "kubernetes"],
        preferred_skills=["aws", "gcp"],
    )
    assert matched == ["python"]
    assert missing == ["kubernetes"]
    assert preferred == ["aws"]

"""
Candidate Ranking Engine.

Implements the weighted scoring algorithm required by the problem statement:

    Final Score = 40% Skill Match
                + 30% Semantic Similarity
                + 20% Experience Match
                + 10% Education Match

All sub-scores are normalized to the [0, 1] range internally and the
final score is expressed as a percentage (0-100).
"""
import logging
import re
from typing import List

from app.core.config import settings
from app.embeddings.embedding_engine import embedding_engine
from app.utils.skill_extractor import compare_skills

logger = logging.getLogger(__name__)

EDUCATION_RANK = {
    "phd": 5, "doctorate": 5,
    "master": 4, "mba": 4, "m.tech": 4, "msc": 4, "m.sc": 4,
    "bachelor": 3, "b.tech": 3, "btech": 3, "bsc": 3, "b.sc": 3, "be": 3,
    "diploma": 2,
    "high school": 1,
}


def _extract_years_from_text(experience_years_str: str) -> float:
    if not experience_years_str:
        return 0.0
    try:
        return float(experience_years_str)
    except (ValueError, TypeError):
        match = re.search(r"(\d+(\.\d+)?)", str(experience_years_str))
        return float(match.group(1)) if match else 0.0


def _education_level_score(education_items: List[str], required_education: str) -> float:
    """Score how well candidate's highest education level meets the requirement."""
    if not required_education:
        return 1.0  # No requirement specified -> full marks

    required_level = 0
    req_lower = required_education.lower()
    for keyword, rank in EDUCATION_RANK.items():
        if keyword in req_lower:
            required_level = max(required_level, rank)

    if required_level == 0:
        return 1.0

    candidate_level = 0
    combined_text = " ".join(education_items).lower()
    for keyword, rank in EDUCATION_RANK.items():
        if keyword in combined_text:
            candidate_level = max(candidate_level, rank)

    if candidate_level == 0:
        return 0.3  # Some credit in case education section wasn't parsed cleanly
    if candidate_level >= required_level:
        return 1.0
    # Partial credit proportional to how close the candidate is
    return max(0.0, candidate_level / required_level)


def calculate_skill_score(candidate_skills: List[str], required_skills: List[str]) -> float:
    if not required_skills:
        return 1.0
    matched, missing, _ = compare_skills(candidate_skills, required_skills, [])
    return len(matched) / len(required_skills)


def calculate_semantic_score(resume_text: str, job_description: str) -> float:
    if not resume_text or not job_description:
        return 0.0
    return embedding_engine.semantic_similarity(resume_text, job_description)


def calculate_experience_score(candidate_years: float, min_required_years: float) -> float:
    if min_required_years <= 0:
        return 1.0
    if candidate_years >= min_required_years:
        # Cap bonus for significantly exceeding requirement at 1.0
        return 1.0
    return max(0.0, candidate_years / min_required_years)


def calculate_education_score(education_items: List[str], required_education: str) -> float:
    return _education_level_score(education_items, required_education)


def compute_match(
    candidate_skills: List[str],
    candidate_experience_years: str,
    candidate_education: List[str],
    resume_text: str,
    job_required_skills: List[str],
    job_preferred_skills: List[str],
    job_description: str,
    job_min_experience_years: str,
    job_required_education: str,
) -> dict:
    """
    Compute the full weighted match result between one candidate and one job.
    Returns a dict matching the MatchResult schema (minus candidate identity fields).
    """
    skill_score = calculate_skill_score(candidate_skills, job_required_skills)
    semantic_score = calculate_semantic_score(resume_text, job_description)

    cand_years = _extract_years_from_text(candidate_experience_years)
    min_years = _extract_years_from_text(job_min_experience_years)
    experience_score = calculate_experience_score(cand_years, min_years)

    education_score = calculate_education_score(candidate_education, job_required_education)

    overall = (
        skill_score * settings.WEIGHT_SKILL_MATCH
        + semantic_score * settings.WEIGHT_SEMANTIC_SIMILARITY
        + experience_score * settings.WEIGHT_EXPERIENCE_MATCH
        + education_score * settings.WEIGHT_EDUCATION_MATCH
    )

    matched_skills, missing_skills, preferred_matched = compare_skills(
        candidate_skills, job_required_skills, job_preferred_skills
    )

    return {
        "overall_score": round(overall * 100, 2),
        "skill_score": round(skill_score * 100, 2),
        "semantic_score": round(semantic_score * 100, 2),
        "experience_score": round(experience_score * 100, 2),
        "education_score": round(education_score * 100, 2),
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "preferred_skills_matched": preferred_matched,
    }


def rank_candidates(match_results: List[dict]) -> List[dict]:
    """Sort a list of match result dicts by overall_score descending."""
    return sorted(match_results, key=lambda m: m["overall_score"], reverse=True)

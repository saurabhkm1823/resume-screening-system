"""Unit tests for the weighted candidate ranking engine."""
from app.ranking.ranking_engine import (
    calculate_education_score,
    calculate_experience_score,
    calculate_skill_score,
    compute_match,
    rank_candidates,
)


def test_calculate_skill_score_full_match():
    score = calculate_skill_score(["python", "sql", "docker"], ["python", "sql"])
    assert score == 1.0


def test_calculate_skill_score_partial_match():
    score = calculate_skill_score(["python"], ["python", "sql"])
    assert score == 0.5


def test_calculate_skill_score_no_requirements():
    assert calculate_skill_score(["python"], []) == 1.0


def test_calculate_experience_score_meets_requirement():
    assert calculate_experience_score(candidate_years=5, min_required_years=3) == 1.0


def test_calculate_experience_score_below_requirement():
    score = calculate_experience_score(candidate_years=1, min_required_years=4)
    assert score == 0.25


def test_calculate_education_score_no_requirement():
    assert calculate_education_score(["Bachelor of Science"], None) == 1.0


def test_calculate_education_score_meets_requirement():
    score = calculate_education_score(["Master of Science in CS"], "Bachelor's degree required")
    assert score == 1.0


def test_calculate_education_score_below_requirement():
    score = calculate_education_score(["High School Diploma"], "Master's degree required")
    assert 0 < score < 1.0


def test_compute_match_weighted_score_bounds():
    result = compute_match(
        candidate_skills=["python", "fastapi", "docker"],
        candidate_experience_years="4",
        candidate_education=["Bachelor of Science in Computer Science"],
        resume_text="Experienced Python backend engineer skilled in FastAPI and Docker.",
        job_required_skills=["python", "fastapi", "postgresql"],
        job_preferred_skills=["aws"],
        job_description="Looking for a backend engineer skilled in Python and FastAPI.",
        job_min_experience_years="3",
        job_required_education="Bachelor's degree",
    )
    assert 0 <= result["overall_score"] <= 100
    assert "python" in result["matched_skills"]
    assert "postgresql" in result["missing_skills"]


def test_rank_candidates_sorted_descending():
    results = [
        {"overall_score": 55.0}, {"overall_score": 90.0}, {"overall_score": 72.0},
    ]
    ranked = rank_candidates(results)
    scores = [r["overall_score"] for r in ranked]
    assert scores == sorted(scores, reverse=True)

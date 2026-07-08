"""
Matching Service — ties together the Ranking Engine, database, and
FAISS index to produce and persist candidate/job match results.
"""
import uuid
from typing import List, Optional

from sqlalchemy.orm import Session

from app.core.exceptions import CandidateNotFoundError, JobNotFoundError
from app.models.candidate import Candidate
from app.models.job import Job
from app.models.match import Match
from app.ranking.ranking_engine import compute_match, rank_candidates
from app.schemas.match import MatchResult


def _candidate_to_match_result(candidate: Candidate, match_dict: dict) -> MatchResult:
    return MatchResult(
        candidate_id=candidate.id,
        candidate_name=candidate.full_name,
        candidate_email=candidate.email,
        score=match_dict["overall_score"],
        matched_skills=match_dict["matched_skills"],
        missing_skills=match_dict["missing_skills"],
        preferred_skills=match_dict["preferred_skills_matched"],
        skill_score=match_dict["skill_score"],
        semantic_score=match_dict["semantic_score"],
        experience_score=match_dict["experience_score"],
        education_score=match_dict["education_score"],
    )


def compute_match_for_pair(db: Session, job: Job, candidate: Candidate, persist: bool = True) -> dict:
    result = compute_match(
        candidate_skills=candidate.skills or [],
        candidate_experience_years=candidate.total_experience_years,
        candidate_education=candidate.education or [],
        resume_text=candidate.raw_text or "",
        job_required_skills=job.required_skills or [],
        job_preferred_skills=job.preferred_skills or [],
        job_description=job.description,
        job_min_experience_years=job.min_experience_years,
        job_required_education=job.required_education,
    )

    if persist:
        existing = (
            db.query(Match)
            .filter(Match.candidate_id == candidate.id, Match.job_id == job.id)
            .first()
        )
        if existing:
            for key, value in result.items():
                setattr(existing, key, value)
            db.commit()
            db.refresh(existing)
        else:
            match = Match(candidate_id=candidate.id, job_id=job.id, **result)
            db.add(match)
            db.commit()
            db.refresh(match)

    return result


def rank_candidates_for_job(
    db: Session,
    job_id: uuid.UUID,
    min_experience_years: Optional[float] = None,
    education_filter: Optional[str] = None,
    skills_filter: Optional[List[str]] = None,
    min_score: Optional[float] = None,
) -> List[MatchResult]:
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise JobNotFoundError(f"Job with id {job_id} not found.")

    candidates_query = db.query(Candidate)
    candidates = candidates_query.all()

    results = []
    for candidate in candidates:
        if not candidate.raw_text:
            continue  # skip failed-parse placeholder candidates

        if skills_filter:
            cand_skills_lower = {s.lower() for s in (candidate.skills or [])}
            if not any(s.lower() in cand_skills_lower for s in skills_filter):
                continue

        if education_filter:
            edu_text = " ".join(candidate.education or []).lower()
            if education_filter.lower() not in edu_text:
                continue

        match_dict = compute_match_for_pair(db, job, candidate, persist=True)

        if min_experience_years is not None:
            try:
                cand_years = float(candidate.total_experience_years or 0)
            except (ValueError, TypeError):
                cand_years = 0.0
            if cand_years < min_experience_years:
                continue

        if min_score is not None and match_dict["overall_score"] < min_score:
            continue

        results.append(_candidate_to_match_result(candidate, match_dict))

    return rank_candidates_as_models(results)


def rank_candidates_as_models(results: List[MatchResult]) -> List[MatchResult]:
    return sorted(results, key=lambda r: r.score, reverse=True)


def shortlist_candidates(db: Session, job_id: uuid.UUID, candidate_ids: List[uuid.UUID]) -> int:
    count = 0
    for candidate_id in candidate_ids:
        match = (
            db.query(Match)
            .filter(Match.job_id == job_id, Match.candidate_id == candidate_id)
            .first()
        )
        if match:
            match.is_shortlisted = True
            count += 1
    db.commit()
    return count

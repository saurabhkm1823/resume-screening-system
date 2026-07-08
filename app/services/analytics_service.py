"""
Analytics Service — aggregate statistics about resumes, jobs, and matches,
plus per-candidate "insights" used by the Candidate Insights endpoint.
"""
import uuid
from collections import Counter
from typing import Optional

from sqlalchemy.orm import Session

from app.core.exceptions import CandidateNotFoundError
from app.models.candidate import Candidate
from app.models.job import Job
from app.models.match import Match
from app.models.resume import Resume


def get_resume_analytics(db: Session) -> dict:
    total_resumes = db.query(Resume).count()
    successful = db.query(Resume).filter(Resume.parsing_status == "success").count()
    failed = db.query(Resume).filter(Resume.parsing_status == "failed").count()
    ocr_used = db.query(Resume).filter(Resume.extraction_method == "ocr").count()

    all_candidates = db.query(Candidate).all()
    skill_counter: Counter = Counter()
    for c in all_candidates:
        skill_counter.update(c.skills or [])

    top_skills = [{"skill": s, "count": n} for s, n in skill_counter.most_common(15)]

    total_jobs = db.query(Job).count()
    total_matches = db.query(Match).count()
    avg_score_row = db.query(Match).all()
    avg_score = (
        round(sum(m.overall_score for m in avg_score_row) / len(avg_score_row), 2)
        if avg_score_row else 0.0
    )

    return {
        "total_resumes_uploaded": total_resumes,
        "successfully_parsed": successful,
        "failed_to_parse": failed,
        "parsed_via_ocr": ocr_used,
        "total_jobs": total_jobs,
        "total_matches_computed": total_matches,
        "average_match_score": avg_score,
        "top_skills_across_candidates": top_skills,
        "total_unique_candidates": len(all_candidates),
    }


def get_candidate_insights(db: Session, candidate_id: uuid.UUID) -> dict:
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise CandidateNotFoundError(f"Candidate with id {candidate_id} not found.")

    matches = db.query(Match).filter(Match.candidate_id == candidate_id).all()

    best_match = max(matches, key=lambda m: m.overall_score) if matches else None
    all_missing = Counter()
    for m in matches:
        all_missing.update(m.missing_skills or [])

    return {
        "candidate_id": str(candidate.id),
        "full_name": candidate.full_name,
        "email": candidate.email,
        "total_jobs_matched_against": len(matches),
        "average_score_across_jobs": (
            round(sum(m.overall_score for m in matches) / len(matches), 2) if matches else 0.0
        ),
        "best_match_score": best_match.overall_score if best_match else None,
        "best_match_job_id": str(best_match.job_id) if best_match else None,
        "most_frequently_missing_skills": [
            {"skill": s, "times_missing": n} for s, n in all_missing.most_common(10)
        ],
        "current_skills": candidate.skills or [],
        "total_experience_years": candidate.total_experience_years,
        "education": candidate.education or [],
        "certifications": candidate.certifications or [],
    }

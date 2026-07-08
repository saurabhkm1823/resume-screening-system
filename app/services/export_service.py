"""
Export Service — generates CSV and Excel exports of shortlisted / ranked
candidates for a given job.
"""
import io
from typing import List

import pandas as pd

from app.core.exceptions import ExportGenerationError
from app.schemas.match import MatchResult


def _results_to_dataframe(results: List[MatchResult]) -> pd.DataFrame:
    rows = []
    for r in results:
        rows.append({
            "Candidate ID": str(r.candidate_id),
            "Candidate Name": r.candidate_name or "N/A",
            "Email": r.candidate_email or "N/A",
            "Overall Score (%)": r.score,
            "Skill Score (%)": r.skill_score,
            "Semantic Score (%)": r.semantic_score,
            "Experience Score (%)": r.experience_score,
            "Education Score (%)": r.education_score,
            "Matched Skills": ", ".join(r.matched_skills),
            "Missing Skills": ", ".join(r.missing_skills),
            "Preferred Skills Matched": ", ".join(r.preferred_skills),
        })
    return pd.DataFrame(rows)


def export_to_csv(results: List[MatchResult]) -> bytes:
    try:
        df = _results_to_dataframe(results)
        buffer = io.StringIO()
        df.to_csv(buffer, index=False)
        return buffer.getvalue().encode("utf-8")
    except Exception as exc:
        raise ExportGenerationError(f"Failed to generate CSV export: {exc}") from exc


def export_to_excel(results: List[MatchResult]) -> bytes:
    try:
        df = _results_to_dataframe(results)
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="Shortlisted Candidates")
            worksheet = writer.sheets["Shortlisted Candidates"]
            for idx, column in enumerate(df.columns, start=1):
                max_len = max(df[column].astype(str).map(len).max() if not df.empty else 10, len(column)) + 2
                worksheet.column_dimensions[worksheet.cell(row=1, column=idx).column_letter].width = min(max_len, 60)
        return buffer.getvalue()
    except Exception as exc:
        raise ExportGenerationError(f"Failed to generate Excel export: {exc}") from exc

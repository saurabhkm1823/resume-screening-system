# API Documentation

Base URL: `http://localhost:8000/api/v1`

Interactive Swagger UI is available at `http://localhost:8000/docs`
(ReDoc at `/redoc`, raw OpenAPI schema at `/openapi.json`).

---

## Resumes

### `POST /resumes/upload`
Upload a single resume (PDF or DOCX). Parses the file, creates a `Candidate`
record, and indexes the resume in FAISS for semantic search.

**Request:** `multipart/form-data`, field `file`

**Response 201:**
```json
{
  "id": "uuid",
  "original_filename": "resume.pdf",
  "file_type": "pdf",
  "parsing_status": "success",
  "extraction_method": "text",
  "parsing_error": null,
  "uploaded_at": "2026-07-06T10:00:00",
  "candidate": {
    "id": "uuid",
    "full_name": "Jane Doe",
    "email": "jane.doe@example.com",
    "phone_number": "+1 415 555 0192",
    "skills": ["python", "fastapi", "docker"],
    "education": ["Bachelor of Science in Computer Science"],
    "experience": ["Senior Backend Engineer at TechCorp"],
    "certifications": ["AWS Certified Solutions Architect"],
    "total_experience_years": "5.0",
    "summary": "..."
  }
}
```

### `POST /resumes/upload/bulk`
Upload multiple resumes (`multipart/form-data`, field `files`, repeated).
Returns a per-file success/failure breakdown.

### `GET /resumes/{resume_id}`
Fetch a single resume + its parsed candidate.

### `GET /resumes`
List uploaded resumes (paginated via `skip` / `limit`).

---

## Jobs

### `POST /jobs`
Create a job description.
```json
{
  "title": "Backend Engineer",
  "company": "Acme Corp",
  "description": "...",
  "required_skills": ["python", "fastapi"],
  "preferred_skills": ["aws"],
  "min_experience_years": "3",
  "required_education": "Bachelor's degree",
  "location": "Remote",
  "employment_type": "Full-time"
}
```

### `GET /jobs` — list jobs (paginated)
### `GET /jobs/{job_id}` — get a single job
### `PUT /jobs/{job_id}` — partially update a job
### `DELETE /jobs/{job_id}` — delete a job

---

## Matching & Ranking

### `GET /matching/jobs/{job_id}/rankings`
Ranks all candidates against a job using the weighted scoring algorithm.

Query params: `skills` (repeatable), `min_experience_years`, `education`, `min_score`

**Response:**
```json
{
  "job_id": "uuid",
  "job_title": "Backend Engineer",
  "total_candidates": 3,
  "rankings": [
    {
      "candidate_id": "uuid",
      "candidate_name": "Priya Sharma",
      "candidate_email": "priya.sharma@email.com",
      "score": 87.4,
      "matched_skills": ["python", "fastapi", "docker"],
      "missing_skills": ["postgresql"],
      "preferred_skills": ["aws"],
      "skill_score": 80.0,
      "semantic_score": 91.2,
      "experience_score": 100.0,
      "education_score": 100.0
    }
  ]
}
```

### `GET /matching/jobs/{job_id}/semantic-search`
Fast FAISS-based semantic search for candidates whose resumes are closest
in embedding space to the job description (independent of the full
weighted pipeline — useful for exploratory "find similar candidates" search).

### `POST /matching/shortlist`
Marks candidates as shortlisted, optionally emailing them.
```json
{
  "job_id": "uuid",
  "candidate_ids": ["uuid1", "uuid2"],
  "send_email": true
}
```

---

## Export

### `GET /export/jobs/{job_id}/csv`
Streams a CSV file of ranked candidates for the job (optional `min_score` filter).

### `GET /export/jobs/{job_id}/excel`
Streams an `.xlsx` file of ranked candidates for the job (optional `min_score` filter).

---

## Analytics & Insights

### `GET /analytics/resumes`
System-wide analytics: total resumes uploaded, parse success/failure rates,
OCR usage rate, top skills across all candidates, average match score, etc.

### `GET /analytics/candidates/{candidate_id}/insights`
Per-candidate insights: jobs matched against, average/best scores, most
frequently missing skills (useful for a candidate's own upskilling guidance).

---

## Interview Question Generator

### `GET /interview/candidates/{candidate_id}/questions`
Generates tailored interview questions from the candidate's skills and
experience, optionally focused on a specific job's required skills via
the `job_id` query parameter. `num_questions` controls how many are returned.

---

## Error Response Format

All errors follow a consistent shape:
```json
{
  "error": "JOB_NOT_FOUND",
  "message": "Job with id ... not found.",
  "details": {}
}
```

| HTTP Status | error code                | Meaning                                  |
|-------------|----------------------------|-------------------------------------------|
| 404         | JOB_NOT_FOUND / CANDIDATE_NOT_FOUND / RESUME_NOT_FOUND | Resource does not exist |
| 415         | UNSUPPORTED_FILE_TYPE      | Uploaded file is not PDF/DOCX              |
| 413         | FILE_TOO_LARGE             | File exceeds `MAX_UPLOAD_SIZE_MB`          |
| 422         | RESUME_PARSING_ERROR / OCR_PROCESSING_ERROR / VALIDATION_ERROR | Parsing/validation failed |
| 500         | INTERNAL_SERVER_ERROR / MATCHING_ENGINE_ERROR / EMBEDDING_GENERATION_ERROR / EXPORT_GENERATION_ERROR | Server-side failure |
| 502         | EMAIL_DELIVERY_ERROR       | SMTP delivery failed                       |

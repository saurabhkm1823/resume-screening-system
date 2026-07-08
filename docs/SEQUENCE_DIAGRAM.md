# Sequence Diagrams

## 1. Resume Upload & Parsing

```mermaid
sequenceDiagram
    actor Recruiter
    participant API as FastAPI /resumes/upload
    participant Service as ResumeService
    participant Extract as TextExtraction
    participant OCR as OCREngine
    participant Parser as ResumeParser
    participant DB as PostgreSQL
    participant FAISS as FAISS Index

    Recruiter->>API: POST /api/v1/resumes/upload (file)
    API->>Service: process_resume_upload(file)
    Service->>Service: validate file type & size
    Service->>Service: save file to /uploads
    Service->>Extract: extract_text(path, ext)
    alt PDF page has no text layer
        Extract->>OCR: extract_text_from_image_bytes()
        OCR-->>Extract: OCR text
    end
    Extract-->>Service: raw_text, extraction_method
    Service->>Parser: parse_resume_text(raw_text)
    Parser-->>Service: ParsedResume (name, email, skills, education...)
    Service->>DB: INSERT Candidate
    Service->>DB: INSERT Resume (status=success)
    Service->>FAISS: add_candidate(candidate_id, raw_text)
    Service-->>API: Resume + Candidate
    API-->>Recruiter: 201 Created (ResumeUploadResponse)
```

## 2. Candidate Ranking Against a Job

```mermaid
sequenceDiagram
    actor Recruiter
    participant API as FastAPI /matching/jobs/{id}/rankings
    participant Matching as MatchingService
    participant Ranking as RankingEngine
    participant Embed as EmbeddingEngine
    participant DB as PostgreSQL

    Recruiter->>API: GET /rankings?skills=python&min_score=60
    API->>DB: fetch Job by id
    API->>Matching: rank_candidates_for_job(job_id, filters)
    Matching->>DB: fetch all Candidates
    loop for each candidate
        Matching->>Ranking: compute_match(candidate, job)
        Ranking->>Ranking: calculate_skill_score()
        Ranking->>Embed: semantic_similarity(resume, job_description)
        Embed-->>Ranking: cosine similarity
        Ranking->>Ranking: calculate_experience_score()
        Ranking->>Ranking: calculate_education_score()
        Ranking-->>Matching: weighted overall_score + breakdown
        Matching->>DB: UPSERT Match record
    end
    Matching->>Matching: sort by overall_score desc
    Matching-->>API: List[MatchResult]
    API-->>Recruiter: 200 OK (RankingResponse)
```

## 3. Shortlist & Notify Candidates

```mermaid
sequenceDiagram
    actor Recruiter
    participant API as FastAPI /matching/shortlist
    participant Matching as MatchingService
    participant Email as EmailService
    participant DB as PostgreSQL

    Recruiter->>API: POST /shortlist {job_id, candidate_ids, send_email=true}
    API->>Matching: shortlist_candidates(job_id, candidate_ids)
    Matching->>DB: UPDATE matches SET is_shortlisted=true
    loop for each shortlisted candidate
        API->>Matching: compute_match_for_pair()
        API->>Email: send_shortlist_notification()
        Email->>Email: render Jinja2 HTML template
        Email->>Email: SMTP send (or dry-run log if disabled)
    end
    API-->>Recruiter: 200 OK {shortlisted_count, emails_sent}
```

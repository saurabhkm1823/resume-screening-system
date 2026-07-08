# Entity-Relationship Diagram

```mermaid
erDiagram
    CANDIDATES ||--o{ RESUMES : "has"
    CANDIDATES ||--o{ MATCHES : "scored in"
    JOBS ||--o{ MATCHES : "scored against"

    CANDIDATES {
        uuid id PK
        string full_name
        string email
        string phone_number
        jsonb skills
        jsonb education
        jsonb experience
        jsonb certifications
        string total_experience_years
        text raw_text
        text summary
        datetime created_at
        datetime updated_at
    }

    RESUMES {
        uuid id PK
        uuid candidate_id FK
        string original_filename
        string stored_path
        string file_type
        int file_size_bytes
        string extraction_method
        string parsing_status
        text parsing_error
        datetime uploaded_at
    }

    JOBS {
        uuid id PK
        string title
        string company
        text description
        jsonb required_skills
        jsonb preferred_skills
        string min_experience_years
        string required_education
        string location
        string employment_type
        datetime created_at
        datetime updated_at
    }

    MATCHES {
        uuid id PK
        uuid candidate_id FK
        uuid job_id FK
        float overall_score
        float skill_score
        float semantic_score
        float experience_score
        float education_score
        jsonb matched_skills
        jsonb missing_skills
        jsonb preferred_skills_matched
        boolean is_shortlisted
        boolean notified
        datetime created_at
    }
```

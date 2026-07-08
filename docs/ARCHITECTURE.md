# System Architecture

```mermaid
flowchart TB
    subgraph Client
        A[Recruiter / HR Dashboard / API Consumer]
    end

    subgraph API["FastAPI Application"]
        B[API Routes<br/>resumes / jobs / matching / export / analytics / interview]
        C[Middleware<br/>Request Logging + Global Exception Handling]
        D[Services Layer<br/>resume_service / job_service / matching_service /<br/>export_service / analytics_service / interview_service]
    end

    subgraph AIEngine["AI / NLP Engine"]
        E[Resume Parser<br/>spaCy NER + regex heuristics]
        F[Skill Extractor<br/>PhraseMatcher over skill taxonomy]
        G[OCR Engine<br/>pytesseract + EasyOCR fallback]
        H[Embedding Engine<br/>Sentence-Transformers]
        I[FAISS Index<br/>Semantic Search]
        J[Ranking Engine<br/>Weighted Scoring: 40/30/20/10]
        K[Interview Question Generator]
    end

    subgraph Storage
        L[(PostgreSQL<br/>Candidates / Jobs / Resumes / Matches)]
        M[(File Storage<br/>uploads/)]
        N[(FAISS Index File)]
    end

    subgraph External
        O[SMTP Server<br/>Email Notifications]
    end

    A -->|HTTP/JSON| B
    B --> C
    C --> D
    D --> E
    D --> G
    E --> F
    D --> H
    H --> I
    D --> J
    J --> F
    D --> K
    D --> L
    D --> M
    I --> N
    D -->|Shortlist Notification| O
```

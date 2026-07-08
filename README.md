# AI-Powered Resume Screening & Candidate Ranking System

An end-to-end system that ingests resumes (PDF/DOCX, including scanned/OCR
resumes), extracts structured candidate data using NLP, and ranks candidates
against job descriptions using a transparent, weighted scoring algorithm.

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Features](#features)
3. [Tech Stack](#tech-stack)
4. [Project Structure](#project-structure)
5. [Installation & Setup](#installation--setup)
6. [Docker Usage](#docker-usage)
7. [Environment Variables](#environment-variables)
8. [API Usage](#api-usage)
9. [Matching Algorithm](#matching-algorithm)
10. [Testing](#testing)
11. [Sample Data](#sample-data)
12. [Diagrams](#diagrams)
13. [Screenshots](#screenshots)
14. [Verification Checklist](#verification-checklist)

---

## Architecture Overview

The system is a layered FastAPI application:

```
Client (Recruiter / Dashboard / Postman)
        │
        ▼
FastAPI Routes (app/api)
        │
        ▼
Services (app/services) ── orchestration & business logic
        │
        ├──► Resume Parser (app/utils) + OCR Engine (app/ocr)
        ├──► Skill Extractor (app/utils) — spaCy PhraseMatcher
        ├──► Embedding Engine (app/embeddings) — Sentence-Transformers
        ├──► FAISS Index (app/embeddings) — semantic search
        ├──► Ranking Engine (app/ranking) — weighted scoring
        ├──► Email Service (app/notifications) — SMTP + Jinja2 templates
        └──► Export Service (app/services) — CSV / Excel
        │
        ▼
PostgreSQL (SQLAlchemy ORM: Candidates, Jobs, Resumes, Matches)
```

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the full Mermaid diagram,
[`docs/SEQUENCE_DIAGRAM.md`](docs/SEQUENCE_DIAGRAM.md) for request-flow sequence
diagrams, and [`docs/DATA_FLOW_DIAGRAM.md`](docs/DATA_FLOW_DIAGRAM.md) for the
end-to-end data flow.

## Features

- **Resume Processing**: PDF (PyMuPDF) and DOCX (python-docx) ingestion, with
  automatic OCR fallback (pytesseract → EasyOCR) for scanned/image-based pages.
- **Structured Extraction**: name, email, phone, skills, education,
  experience, and certifications — handling varied resume layouts via
  multi-strategy heuristics (spaCy NER + regex + section detection).
- **AI Candidate Matching**: weighted score combining skill match, semantic
  similarity (Sentence-Transformers), experience match, and education match.
- **Candidate Ranking**: sortable, filterable rankings (by skill, experience,
  education, minimum score) per job.
- **Semantic Search**: FAISS-backed similarity search over resume embeddings.
- **Export**: shortlists exportable to CSV and Excel (.xlsx).
- **Email Notifications**: HTML email to shortlisted candidates (SMTP, with a
  safe dry-run mode when `EMAIL_ENABLED=false`).
- **AI Interview Question Generator**: skill/experience-tailored question
  banks (technical + behavioral).
- **Analytics & Insights**: system-wide resume analytics and per-candidate
  insight endpoints.
- **Production concerns**: structured logging, global exception handling,
  request correlation IDs, Docker/Compose deployment, Pytest test suite.

## Tech Stack

| Layer | Technology |
|---|---|
| API Framework | FastAPI (Python 3.11) |
| Database | PostgreSQL |
| ORM | SQLAlchemy 2.0 |
| Validation | Pydantic v2 |
| Resume Parsing | PyMuPDF, python-docx |
| OCR | pytesseract, EasyOCR |
| NLP | spaCy, Sentence-Transformers, scikit-learn |
| Vector Search | FAISS |
| Export | pandas, openpyxl |
| Testing | Pytest, httpx |
| Deployment | Docker, Docker Compose |
| Logging | Python `logging` (rotating file + console) |

## Project Structure

```
resume-screening-system/
├── app/
│   ├── api/                # FastAPI route modules + router aggregator
│   ├── core/                # config, logging, exceptions
│   ├── database/            # SQLAlchemy session & init
│   ├── models/               # ORM models (Candidate, Job, Resume, Match)
│   ├── schemas/              # Pydantic request/response schemas
│   ├── services/             # business logic orchestration
│   ├── utils/                 # resume parsing, text extraction, skill extraction
│   ├── middleware/            # request logging + exception handlers
│   ├── ranking/                # weighted ranking engine
│   ├── embeddings/             # sentence-transformer embeddings + FAISS index
│   ├── ocr/                     # OCR engine (pytesseract + EasyOCR)
│   ├── notifications/            # email service + HTML templates
│   └── main.py                    # FastAPI app entrypoint
├── tests/                    # Pytest unit + integration tests
├── uploads/                   # uploaded resume storage (runtime)
├── sample_data/
│   ├── resumes/                    # 5 realistic sample resumes (PDF + DOCX)
│   └── job_descriptions/            # 4 sample job description JSON files
├── docs/
│   ├── ER_DIAGRAM.md
│   ├── ARCHITECTURE.md
│   ├── SEQUENCE_DIAGRAM.md
│   ├── DATA_FLOW_DIAGRAM.md
│   ├── API_DOCUMENTATION.md
│   ├── DATABASE_SCHEMA.sql
│   └── postman_collection.json
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

## Installation & Setup

### Option A — Docker (recommended)

```bash
git clone <this-repo>
cd resume-screening-system
cp .env.example .env
docker-compose up --build
```

The API will be available at `http://localhost:8000`, with Swagger docs at
`http://localhost:8000/docs`. Tables are created automatically on startup.

### Option B — Local (manual) setup

Requires Python 3.11+, PostgreSQL running locally, and Tesseract OCR installed
on your system (`apt install tesseract-ocr` / `brew install tesseract`).

```bash
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm

cp .env.example .env
# Edit .env: set POSTGRES_HOST=localhost and your local Postgres credentials

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Docker Usage

```bash
# Build and start both the API and PostgreSQL containers
docker-compose up --build

# Run in detached mode
docker-compose up -d --build

# View logs
docker-compose logs -f api

# Stop and remove containers
docker-compose down

# Stop and also wipe the database volume
docker-compose down -v
```

## Environment Variables

See [`.env.example`](.env.example) for the full list. Key variables:

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | Full PostgreSQL connection string (overrides individual `POSTGRES_*` vars if set) |
| `WEIGHT_SKILL_MATCH` / `WEIGHT_SEMANTIC_SIMILARITY` / `WEIGHT_EXPERIENCE_MATCH` / `WEIGHT_EDUCATION_MATCH` | Ranking algorithm weights (default 0.40 / 0.30 / 0.20 / 0.10) |
| `EMAIL_ENABLED` | `false` (default) logs emails instead of sending them — safe for local/dev use |
| `SENTENCE_TRANSFORMER_MODEL` | Embedding model (default `all-MiniLM-L6-v2`) |
| `FAISS_INDEX_PATH` | Where the FAISS index is persisted on disk |

## API Usage

Full endpoint reference: [`docs/API_DOCUMENTATION.md`](docs/API_DOCUMENTATION.md).
Importable Postman collection: [`docs/postman_collection.json`](docs/postman_collection.json).

Quick walkthrough:

```bash
# 1. Create a job description
curl -X POST http://localhost:8000/api/v1/jobs \
  -H "Content-Type: application/json" \
  -d @sample_data/job_descriptions/job_1_backend_engineer.json

# 2. Upload resumes
curl -X POST http://localhost:8000/api/v1/resumes/upload \
  -F "file=@sample_data/resumes/resume_1_priya_sharma.pdf"

# 3. Get rankings for the job (replace {job_id})
curl http://localhost:8000/api/v1/matching/jobs/{job_id}/rankings

# 4. Export shortlist to Excel
curl -o shortlist.xlsx http://localhost:8000/api/v1/export/jobs/{job_id}/excel

# 5. Generate interview questions for a candidate
curl http://localhost:8000/api/v1/interview/candidates/{candidate_id}/questions
```

## Matching Algorithm

```
Final Score = 40% Skill Match
            + 30% Semantic Similarity
            + 20% Experience Match
            + 10% Education Match
```

- **Skill Match**: fraction of the job's `required_skills` present in the
  candidate's extracted skill set (case/whitespace-normalized comparison).
- **Semantic Similarity**: cosine similarity between Sentence-Transformer
  embeddings of the full resume text and the job description text.
- **Experience Match**: candidate's total years of experience relative to
  the job's `min_experience_years` (capped at 1.0 once met/exceeded).
- **Education Match**: candidate's highest detected education level compared
  against the job's required education level, using a ranked keyword scale
  (High School < Diploma < Bachelor's < Master's < PhD).

Implementation: [`app/ranking/ranking_engine.py`](app/ranking/ranking_engine.py).

Each match result includes `matched_skills`, `missing_skills`, and
`preferred_skills` (skills from the candidate that align with the job's
*preferred*, non-required skill list) — exactly as specified in the problem
statement's required response shape.

## Testing

```bash
# Inside the Docker container
docker-compose exec api pytest -v

# Or locally (with venv activated)
pytest -v --tb=short
```

The test suite (`tests/`) uses an isolated in-memory SQLite database via
pytest fixtures (`tests/conftest.py`) so it runs without requiring a live
PostgreSQL instance, and covers:

- `test_resume_parser.py` — unit tests for field extraction & skill matching
- `test_ranking_engine.py` — unit tests for the weighted scoring algorithm
- `test_api_jobs.py` — integration tests for job CRUD endpoints
- `test_api_resumes.py` — integration tests for resume upload endpoints

## Sample Data

- `sample_data/resumes/` — 5 realistic resumes (3 PDF, 2 DOCX) covering
  backend, data science, DevOps, and frontend profiles across different
  formatting styles.
- `sample_data/job_descriptions/` — 4 job description JSON files
  matching the `POST /jobs` request schema, ready to `curl -d @file.json`.

## Diagrams

| Diagram | File |
|---|---|
| Entity-Relationship Diagram | [`docs/ER_DIAGRAM.md`](docs/ER_DIAGRAM.md) |
| Architecture Diagram | [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) |
| Sequence Diagrams | [`docs/SEQUENCE_DIAGRAM.md`](docs/SEQUENCE_DIAGRAM.md) |
| Data Flow Diagram | [`docs/DATA_FLOW_DIAGRAM.md`](docs/DATA_FLOW_DIAGRAM.md) |
| SQL Schema | [`docs/DATABASE_SCHEMA.sql`](docs/DATABASE_SCHEMA.sql) |

All diagrams are written in Mermaid syntax and render natively on GitHub,
GitLab, and most Markdown viewers.

## Screenshots

> Screenshot placeholders — replace with actual captures once deployed:

- `docs/screenshots/swagger-ui.png` — Swagger UI overview
- `docs/screenshots/job-creation.png` — Creating a job description
- `docs/screenshots/candidate-rankings.png` — Ranked candidate list
- `docs/screenshots/excel-export.png` — Exported Excel shortlist

## Verification Checklist

See [`docs/VERIFICATION_CHECKLIST.md`](docs/VERIFICATION_CHECKLIST.md) for a
line-by-line confirmation that every requirement and deliverable from the
problem statement has been implemented.

---

## Notes & Known Limitations

- **Migrations**: table creation currently uses SQLAlchemy's
  `Base.metadata.create_all()` at startup for a zero-config Docker
  experience. `alembic` is listed in `requirements.txt` for teams that want
  to add versioned migrations; `docs/DATABASE_SCHEMA.sql` documents the
  equivalent raw SQL schema.
- **Model downloads**: the spaCy (`en_core_web_sm`) and Sentence-Transformers
  (`all-MiniLM-L6-v2`) models are downloaded during `docker build`, so the
  build machine needs outbound internet access the first time.
- **Interview question generation** uses a curated, skill-driven template
  bank rather than a hosted LLM API, so it runs fully offline with zero
  external API keys or cost; the interface is designed to be swapped for an
  LLM-backed generator without changing the API contract.

"""
Skill extraction and normalization utilities.

Uses a curated skill taxonomy (common technical + soft skills) combined
with phrase-matching (via spaCy's PhraseMatcher) so multi-word skills
("machine learning", "project management") are detected reliably, along
with simple pluralization/casing normalization.
"""
import re
from typing import List, Set

import spacy
from spacy.matcher import PhraseMatcher

from app.core.config import settings

# A broad, extensible skill taxonomy covering common technical and soft skills.
# In production this would typically be backed by a database table or an
# external taxonomy service (e.g. ESCO, LinkedIn Skills API).
SKILL_TAXONOMY: List[str] = [
    # Programming languages
    "python", "java", "javascript", "typescript", "c++", "c#", "go", "golang",
    "rust", "ruby", "php", "swift", "kotlin", "scala", "r", "matlab", "perl",
    # Web / backend frameworks
    "fastapi", "django", "flask", "spring boot", "spring", "express.js", "express",
    "node.js", "nodejs", "next.js", "nestjs", "asp.net", "laravel", "ruby on rails",
    # Frontend
    "react", "angular", "vue.js", "vue", "html", "css", "sass", "tailwind css",
    "redux", "webpack", "svelte",
    # Data / AI / ML
    "machine learning", "deep learning", "natural language processing", "nlp",
    "computer vision", "data science", "data analysis", "data engineering",
    "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch", "keras",
    "spacy", "nltk", "opencv", "hugging face", "transformers", "llm",
    "generative ai", "reinforcement learning", "statistics", "sql",
    # Databases
    "postgresql", "mysql", "mongodb", "redis", "elasticsearch", "cassandra",
    "sqlite", "oracle", "dynamodb", "neo4j", "faiss", "pinecone",
    # Cloud / DevOps
    "aws", "azure", "gcp", "google cloud", "docker", "kubernetes", "terraform",
    "ansible", "jenkins", "ci/cd", "github actions", "gitlab ci", "helm",
    "linux", "bash", "shell scripting", "nginx", "microservices",
    # Data tools
    "apache spark", "hadoop", "kafka", "airflow", "tableau", "power bi",
    "excel", "google sheets",
    # Mobile
    "android", "ios", "flutter", "react native", "swiftui",
    # Testing / QA
    "pytest", "selenium", "junit", "cypress", "test automation", "unit testing",
    "integration testing", "postman",
    # Project management / soft skills
    "agile", "scrum", "kanban", "jira", "confluence", "project management",
    "product management", "stakeholder management", "leadership",
    "communication", "problem solving", "team management", "time management",
    "critical thinking", "collaboration", "mentoring",
    # Security
    "cybersecurity", "penetration testing", "network security", "cryptography",
    "owasp", "siem",
    # APIs / architecture
    "rest api", "graphql", "grpc", "api development", "system design",
    "software architecture", "object-oriented programming", "design patterns",
    "version control", "git",
]

_nlp = None
_matcher = None


def _get_nlp():
    global _nlp, _matcher
    if _nlp is None:
        _nlp = spacy.load(settings.SPACY_MODEL)
        _matcher = PhraseMatcher(_nlp.vocab, attr="LOWER")
        patterns = [_nlp.make_doc(skill) for skill in SKILL_TAXONOMY]
        _matcher.add("SKILLS", patterns)
    return _nlp, _matcher


def normalize_skill(skill: str) -> str:
    return re.sub(r"\s+", " ", skill.strip().lower())


def extract_skills(text: str) -> List[str]:
    """Extract a de-duplicated, normalized list of skills mentioned in `text`."""
    nlp, matcher = _get_nlp()
    doc = nlp(text)
    matches = matcher(doc)

    found: Set[str] = set()
    for match_id, start, end in matches:
        span_text = normalize_skill(doc[start:end].text)
        found.add(span_text)

    return sorted(found)


def compare_skills(candidate_skills: List[str], required_skills: List[str], preferred_skills: List[str]):
    """
    Compare candidate skills against a job's required + preferred skills.
    Returns (matched, missing, preferred_matched) — all normalized & de-duplicated.
    """
    cand_norm = {normalize_skill(s) for s in candidate_skills}
    required_norm = {normalize_skill(s) for s in required_skills}
    preferred_norm = {normalize_skill(s) for s in preferred_skills}

    matched = sorted(cand_norm & required_norm)
    missing = sorted(required_norm - cand_norm)
    preferred_matched = sorted(cand_norm & preferred_norm)

    return matched, missing, preferred_matched

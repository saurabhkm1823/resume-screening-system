"""
AI Interview Question Generator.

Generates targeted interview questions from a candidate's extracted
skills, experience, and resume content, optionally tailored against a
specific job description. This uses a template-driven generation
strategy (skill-specific question banks + experience/behavioral
templates) so it runs fully offline with no external LLM API dependency,
while still being easily swappable for an LLM-backed generator later.
"""
import random
from typing import List, Optional

SKILL_QUESTION_BANK = {
    "python": [
        "Can you explain the difference between deep copy and shallow copy in Python?",
        "How does Python's garbage collection work, and what is reference counting?",
        "Describe a time you optimized a slow Python function. What was your approach?",
    ],
    "fastapi": [
        "How does FastAPI leverage Pydantic for request validation?",
        "Explain how dependency injection works in FastAPI and where you've used it.",
        "How would you handle background tasks or long-running jobs in a FastAPI app?",
    ],
    "sql": [
        "Write a query to find the second-highest salary in an employee table.",
        "Explain the difference between INNER JOIN, LEFT JOIN, and FULL OUTER JOIN.",
        "How would you optimize a slow-running SQL query on a large table?",
    ],
    "machine learning": [
        "How do you handle class imbalance in a classification problem?",
        "Explain the bias-variance tradeoff and how you manage it in practice.",
        "Walk me through how you would validate a machine learning model before deployment.",
    ],
    "docker": [
        "What is the difference between a Docker image and a Docker container?",
        "How would you reduce the size of a Docker image for a Python application?",
        "Explain how Docker networking works between multiple containers.",
    ],
    "react": [
        "Explain the difference between controlled and uncontrolled components in React.",
        "How does the virtual DOM improve rendering performance?",
        "When would you use useMemo vs useCallback?",
    ],
    "aws": [
        "How would you design a highly available architecture on AWS for a web application?",
        "What is the difference between an Application Load Balancer and a Network Load Balancer?",
        "How do you manage secrets and credentials securely in an AWS environment?",
    ],
    "project management": [
        "Describe how you handled a project that was falling behind schedule.",
        "How do you prioritize competing stakeholder requirements?",
        "Walk me through how you run a sprint retrospective.",
    ],
}

GENERIC_TECHNICAL_QUESTIONS = [
    "Tell me about a challenging technical problem you solved recently and your approach to it.",
    "How do you stay updated with new technologies and industry trends relevant to your field?",
    "Describe your experience working in an agile/scrum development environment.",
    "How do you approach debugging a production issue with limited information?",
    "What's your process for writing maintainable and well-tested code?",
]

BEHAVIORAL_QUESTIONS = [
    "Tell me about a time you disagreed with a teammate. How did you resolve it?",
    "Describe a situation where you had to learn a new skill quickly to complete a project.",
    "How do you handle tight deadlines and competing priorities?",
    "Tell me about a time you received critical feedback. How did you respond?",
    "Describe a project you're most proud of and why.",
]

EXPERIENCE_BASED_TEMPLATE = (
    "You mentioned experience in {experience_snippet}. Can you walk me through your specific "
    "role and the impact you had on that project?"
)


def generate_interview_questions(
    skills: List[str],
    experience: Optional[List[str]] = None,
    job_required_skills: Optional[List[str]] = None,
    num_questions: int = 10,
) -> List[dict]:
    """
    Generate a curated set of interview questions.
    Prioritizes skills the job requires (if provided), then falls back to
    the candidate's own listed skills, then generic + behavioral questions.
    """
    questions = []
    seen_skill_keys = set()

    prioritized_skills = []
    if job_required_skills:
        prioritized_skills.extend([s.lower() for s in job_required_skills])
    prioritized_skills.extend([s.lower() for s in (skills or [])])

    for skill in prioritized_skills:
        if skill in SKILL_QUESTION_BANK and skill not in seen_skill_keys:
            seen_skill_keys.add(skill)
            bank = SKILL_QUESTION_BANK[skill]
            chosen = random.choice(bank)
            questions.append({"category": f"Technical - {skill.title()}", "question": chosen})
        if len(questions) >= max(1, num_questions - 4):
            break

    if experience:
        snippet = experience[0][:120] if experience else None
        if snippet:
            questions.append({
                "category": "Experience-Based",
                "question": EXPERIENCE_BASED_TEMPLATE.format(experience_snippet=snippet),
            })

    remaining = num_questions - len(questions)
    if remaining > 0:
        generic_sample = random.sample(
            GENERIC_TECHNICAL_QUESTIONS, min(remaining, len(GENERIC_TECHNICAL_QUESTIONS))
        )
        for q in generic_sample:
            questions.append({"category": "General Technical", "question": q})

    remaining = num_questions - len(questions)
    if remaining > 0:
        behavioral_sample = random.sample(
            BEHAVIORAL_QUESTIONS, min(remaining, len(BEHAVIORAL_QUESTIONS))
        )
        for q in behavioral_sample:
            questions.append({"category": "Behavioral", "question": q})

    return questions[:num_questions]

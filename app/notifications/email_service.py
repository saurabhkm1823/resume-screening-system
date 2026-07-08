"""
Email Notification Service.

Sends templated shortlist notification emails to candidates via SMTP.
Uses Jinja2 for HTML templating. When EMAIL_ENABLED=false (e.g. in local
dev/testing environments without SMTP credentials) it logs the rendered
email instead of attempting a real network call, so the rest of the
system can be exercised end-to-end without external dependencies.
"""
import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from typing import List

from jinja2 import Environment, FileSystemLoader, select_autoescape

from app.core.config import settings
from app.core.exceptions import EmailDeliveryError

logger = logging.getLogger(__name__)

TEMPLATES_DIR = Path(__file__).parent / "templates"

_jinja_env = Environment(
    loader=FileSystemLoader(str(TEMPLATES_DIR)),
    autoescape=select_autoescape(["html"]),
)


class EmailService:
    def __init__(self):
        self.host = settings.SMTP_HOST
        self.port = settings.SMTP_PORT
        self.username = settings.SMTP_USERNAME
        self.password = settings.SMTP_PASSWORD
        self.from_email = settings.SMTP_FROM_EMAIL
        self.use_tls = settings.SMTP_USE_TLS
        self.enabled = settings.EMAIL_ENABLED

    def render_shortlist_email(
        self,
        candidate_name: str,
        job_title: str,
        company_name: str,
        match_score: float,
        matched_skills: List[str],
    ) -> str:
        template = _jinja_env.get_template("shortlist_email.html")
        return template.render(
            candidate_name=candidate_name or "Candidate",
            job_title=job_title,
            company_name=company_name or "Our Company",
            match_score=match_score,
            matched_skills=matched_skills,
        )

    def send_email(self, to_email: str, subject: str, html_body: str) -> bool:
        if not self.enabled:
            logger.info(
                "[EMAIL DISABLED - DRY RUN] Would send email to=%s subject=%r (%d chars body)",
                to_email, subject, len(html_body),
            )
            return True

        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = self.from_email
        message["To"] = to_email
        message.attach(MIMEText(html_body, "html"))

        try:
            with smtplib.SMTP(self.host, self.port, timeout=15) as server:
                if self.use_tls:
                    server.starttls()
                if self.username and self.password:
                    server.login(self.username, self.password)
                server.sendmail(self.from_email, [to_email], message.as_string())
            logger.info("Shortlist email sent to %s", to_email)
            return True
        except Exception as exc:
            logger.error("Failed to send email to %s: %s", to_email, exc)
            raise EmailDeliveryError(f"Failed to send email to {to_email}: {exc}") from exc

    def send_shortlist_notification(
        self,
        to_email: str,
        candidate_name: str,
        job_title: str,
        company_name: str,
        match_score: float,
        matched_skills: List[str],
    ) -> bool:
        html_body = self.render_shortlist_email(
            candidate_name, job_title, company_name, match_score, matched_skills
        )
        subject = f"You've been shortlisted for {job_title}!"
        return self.send_email(to_email, subject, html_body)


email_service = EmailService()

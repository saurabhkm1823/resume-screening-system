"""
Application entry point.
Configures the FastAPI app, logging, database initialization, CORS,
middleware, and mounts the versioned API router.
"""
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import settings
from app.core.logging_config import setup_logging
from app.database.init_db import init_db
from app.middleware.error_handler import RequestLoggingMiddleware, register_exception_handlers

setup_logging()
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "AI-Powered Resume Screening & Candidate Ranking System. "
        "Upload resumes, define job descriptions, and automatically rank "
        "candidates using a weighted skill / semantic / experience / "
        "education matching algorithm."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RequestLoggingMiddleware)

register_exception_handlers(app)

app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.on_event("startup")
def on_startup() -> None:
    logger.info("Starting %s (env=%s)...", settings.APP_NAME, settings.APP_ENV)
    init_db()
    logger.info("Startup complete.")


@app.get("/", tags=["Health"])
def root():
    return {
        "service": settings.APP_NAME,
        "status": "running",
        "docs": "/docs",
        "api_prefix": settings.API_V1_PREFIX,
    }


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy"}

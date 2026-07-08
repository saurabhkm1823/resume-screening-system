"""Aggregates all API v1 routers into a single APIRouter."""
from fastapi import APIRouter

from app.api import (
    routes_analytics,
    routes_export,
    routes_interview,
    routes_jobs,
    routes_matching,
    routes_resumes,
)

api_router = APIRouter()

api_router.include_router(routes_resumes.router)
api_router.include_router(routes_jobs.router)
api_router.include_router(routes_matching.router)
api_router.include_router(routes_export.router)
api_router.include_router(routes_analytics.router)
api_router.include_router(routes_interview.router)

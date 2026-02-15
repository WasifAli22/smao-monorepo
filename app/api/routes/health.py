"""
Health Check Endpoint
"""

from fastapi import APIRouter
from datetime import datetime

router = APIRouter()


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "SMAO",
        "timestamp": datetime.utcnow().isoformat()
    }


# Root "/" now serves the web dashboard (see app/main.py)

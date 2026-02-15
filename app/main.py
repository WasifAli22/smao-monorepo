"""
SMAO - FastAPI Application Entry Point
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
from pathlib import Path

from app.config import get_settings
from app.api.routes import content, publish, health, auth, users
from app.services.scheduler import scheduler
from app import db


settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    print(f"🚀 Starting {settings.app_name}...")
    print(f"🌐 Dashboard: http://localhost:8000")
    db.init_db()
    scheduler.start()
    yield
    # Shutdown
    scheduler.stop()
    print(f"👋 Shutting down {settings.app_name}...")


app = FastAPI(
    title=settings.app_name,
    description="Social Media Autonomous Orchestrator - AI-powered content management",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(health.router, tags=["Health"])
app.include_router(content.router, prefix="/api/v1/content", tags=["Content"])
app.include_router(publish.router, prefix="/api/v1/publish", tags=["Publishing"])
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(users.router, prefix="/auth", tags=["Users"])

# Dashboard - serve index.html at root
DASHBOARD_DIR = Path(__file__).parent / "dashboard"


@app.get("/")
async def dashboard():
    """Serve the web dashboard."""
    return FileResponse(DASHBOARD_DIR / "index.html")

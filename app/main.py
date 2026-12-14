
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.api.routes.system import router as system_router
from app.api.routes.automation import router as automation_router


# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent

FRONTEND_DIR = BASE_DIR / "frontend"
TEMPLATES_DIR = FRONTEND_DIR / "templates"
STATIC_DIR = FRONTEND_DIR / "static"


# Initialize FastAPI
app = FastAPI(
    title="AgentHub",
    description="Offline Data Process Automation Platform",
    version="1.0.0"
)


# Serve frontend static files
app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static"
)


# Dashboard homepage
@app.get("/")
async def home():
    return FileResponse(TEMPLATES_DIR / "index.html")


# Health check
@app.get("/health")
async def health_check():
    return {
        "application": "AgentHub",
        "status": "healthy",
        "offline_mode": True
    }


# Register API routes
app.include_router(system_router)
app.include_router(automation_router)
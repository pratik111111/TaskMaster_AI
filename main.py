# main.py
# ─────────────────────────────────────────────
# THE ENTRY POINT of the application.
# This file ties everything together:
#   - Creates the FastAPI app
#   - Creates database tables on startup
#   - Registers all routers (URLs)
#   - Serves the frontend HTML
#
# Run with: uvicorn main:app --reload
# ─────────────────────────────────────────────

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import engine, Base
from app.routers import auth_router, task_router

# ── Create database tables (runs once on startup) ──
# SQLAlchemy reads your models and creates the tables if they don't exist
Base.metadata.create_all(bind=engine)

# ── Create the FastAPI application ──
app = FastAPI(
    title="TaskMaster API",
    description="A full CRUD Task Management API with JWT Authentication",
    version="1.0.0",
    docs_url="/docs",        # Swagger UI at http://localhost:8000/docs
    redoc_url="/redoc",      # ReDoc UI at http://localhost:8000/redoc
)

# ── CORS Middleware ──
# Allows the frontend to talk to the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Mount static files (CSS, JS) ──
app.mount("/static", StaticFiles(directory="static"), name="static")

# ── Register Routers ──
# Each router handles a group of related URLs
app.include_router(auth_router.router)
app.include_router(task_router.router)


# ── Serve the Single Page Application ──
@app.get("/", response_class=HTMLResponse)
@app.get("/{full_path:path}", response_class=HTMLResponse)
async def serve_frontend(request: Request, full_path: str = ""):
    """Serve the HTML frontend for all non-API routes."""
    # NEW — add encoding="utf-8"
    with open("static/index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

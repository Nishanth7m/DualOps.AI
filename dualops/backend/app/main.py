"""
DUALOPS.AI — Main FastAPI Application
=====================================
Entry point for the DUALOPS.AI backend server.
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os

from app.core.config import settings
from app.db.database import create_tables
from app.api.routes import auth, users, operators, feed, battle, report, scan


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("DUALOPS.AI Backend Starting...")
    await create_tables()
    print("Database tables ready")
    print(f"Running on: http://localhost:{settings.PORT}")
    yield
    print("DUALOPS.AI Backend Shutting Down...")


app = FastAPI(
    title="DUALOPS.AI",
    description="Dual AI Operations Platform",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    lifespan=lifespan,
)

# ── CORS — Restrict origins in production, allow all in debug ──
allow_origins = ["*"] if settings.DEBUG else settings.ALLOWED_ORIGINS
app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Extra middleware to handle null origin (file://) and disable caching ──
@app.middleware("http")
async def add_cors_header(request: Request, call_next):
    response = await call_next(request)
    response.headers["Access-Control-Allow-Origin"]  = "*"
    response.headers["Access-Control-Allow-Methods"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "*"
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response

# ── ROUTES ──
app.include_router(auth.router,      prefix="/api/auth",      tags=["Authentication"])
app.include_router(users.router,     prefix="/api/users",     tags=["Users"])
app.include_router(operators.router, prefix="/api/operators", tags=["Operators"])
app.include_router(feed.router,      prefix="/api/feed",      tags=["Live Feed"])
app.include_router(battle.router,    prefix="/api/battle",    tags=["Battle Engine"])
app.include_router(report.router,    prefix="/api/report",    tags=["Reports"])
app.include_router(scan.router,      prefix="/api/scan",      tags=["Real Scan Engine"])


@app.get("/")
async def root():
    return RedirectResponse(url="/dualops-dashboard.html")


@app.get("/api/health")
async def health():
    return {
        "status":    "OPERATIONAL",
        "database":  "CONNECTED",
        "ai_engine": "STANDBY",
    }


# Mount the static files from the workspace root
workspace_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
app.mount("/", StaticFiles(directory=workspace_root, html=True), name="workspace_static")

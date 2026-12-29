
import sys
from pathlib import Path


# Add GramSetu project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.auth import router as auth_router
from app.api.schemes import router as schemes_router
from app.api.citizen_profile import router as citizen_profile_router

app = FastAPI(
    title="GramSetu API",
    description="Backend API for the GramSetu platform",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    auth_router,
    prefix="/api/auth",
    tags=["Authentication"],
)

app.include_router(
    schemes_router,
    prefix="/api/schemes",
    tags=["Schemes"],
)

app.include_router(
    citizen_profile_router,
    prefix="/api/citizen-profile",
    tags=["Citizen Profile"],
)

@app.get("/")
def home():
    return {
        "message": "Welcome to GramSetu API",
        "status": "running",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "GramSetu Backend",
    }

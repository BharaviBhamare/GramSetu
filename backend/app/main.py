import os
from pathlib import Path
import sys
import time

# Add GramSetu project root and ai-engine to Python import path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
AI_ENGINE_ROOT = PROJECT_ROOT / "ai-engine"

for path_entry in (PROJECT_ROOT, AI_ENGINE_ROOT):
    if str(path_entry) not in sys.path:
        sys.path.insert(0, str(path_entry))

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.applications import router as applications_router
from app.api.assistant import router as assistant_router
from app.api.auth import router as auth_router
from app.api.centres import router as centres_router
from app.api.citizen_profile import router as citizen_profile_router
from app.api.documents import router as documents_router
from app.api.eligibility import router as eligibility_router
from app.api.journeys import router as journeys_router
from app.api.monitoring import router as monitoring_router
from app.api.recommendations import router as recommendations_router
from app.api.saved_benefits import router as saved_benefits_router
from app.api.schemes import router as schemes_router
from app.api.voice import router as voice_router
from app.core.database import check_database_connection
from app.services.monitoring import monitor


app = FastAPI(
    title="GramSetu API",
    description="Backend API for the GramSetu platform",
    version="1.0.0",
)

# Env-configurable CORS origins with safe local defaults
_DEFAULT_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]
_ENV_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "").split(",")
    if origin.strip()
]
ALLOWED_ORIGINS = list(dict.fromkeys(_DEFAULT_ORIGINS + _ENV_ORIGINS))

@app.middleware("http")
async def monitoring_middleware(request: Request, call_next):
    start = time.perf_counter()
    try:
        response = await call_next(request)
        duration_ms = (time.perf_counter() - start) * 1000.0
        monitor.record_request(
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            duration_ms=duration_ms,
        )
        return response
    except Exception as exc:
        duration_ms = (time.perf_counter() - start) * 1000.0
        monitor.record_request(
            method=request.method,
            path=request.url.path,
            status_code=500,
            duration_ms=duration_ms,
        )
        monitor.record_exception(
            "http_request",
            exc,
            {"method": request.method, "path": request.url.path},
        )
        return JSONResponse(
            status_code=500,
            content={"detail": "An unexpected server error occurred."},
        )


# Add CORSMiddleware AFTER @app.middleware("http") so it wraps EVERY response (including 500 errors)
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_router, prefix="/api/auth", tags=["Authentication"])
app.include_router(schemes_router, prefix="/api/schemes", tags=["Schemes"])
app.include_router(citizen_profile_router, prefix="/api/citizen-profile", tags=["Citizen Profile"])
app.include_router(eligibility_router, prefix="/api/eligibility", tags=["Eligibility"])
app.include_router(recommendations_router, prefix="/api/recommendations", tags=["Recommendations"])
app.include_router(journeys_router, prefix="/api/journeys", tags=["Benefit Journey"])
app.include_router(documents_router, prefix="/api/documents", tags=["Documents"])
app.include_router(applications_router, prefix="/api/applications", tags=["Applications"])
app.include_router(saved_benefits_router, prefix="/api/saved-benefits", tags=["Saved Benefits"])
app.include_router(centres_router, prefix="/api/centres", tags=["Nearby Centres"])
app.include_router(assistant_router, prefix="/api/assistant", tags=["AI Assistant"])
app.include_router(voice_router, prefix="/api/voice", tags=["Voice"])
app.include_router(monitoring_router, prefix="/api/monitoring", tags=["Monitoring"])


@app.get("/")
def home():
    return {
        "message": "Welcome to GramSetu API",
        "status": "running",
        "version": "1.0.0",
    }


@app.get("/health")
def health_check():
    db_connected = False
    try:
        db_connected = check_database_connection()
    except Exception:
        db_connected = False

    return {
        "status": "healthy" if db_connected else "degraded",
        "service": "GramSetu Backend",
        "database_connected": db_connected,
        "ai_provider_configured": bool(
            os.getenv("GEMINI_API_KEY") or os.getenv("OPENAI_API_KEY")
        ),
    }

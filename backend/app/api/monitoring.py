"""
GramSetu Backend - Monitoring & Scheme Source Health API

Exposes non-sensitive runtime status and connects existing
ai-engine/monitoring/source_monitor.py to PostgreSQL scheme_sources.
"""

from pathlib import Path
import sys

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

PROJECT_ROOT = Path(__file__).resolve().parents[3]
AI_ENGINE_ROOT = PROJECT_ROOT / "ai-engine"
if str(AI_ENGINE_ROOT) not in sys.path:
    sys.path.insert(0, str(AI_ENGINE_ROOT))

from app.api.auth import get_current_user
from app.core.database import check_database_connection, get_db
from app.services.monitoring import monitor
from database.models.scheme_source import SchemeSource
from monitoring.source_monitor import monitor_sources


router = APIRouter()


@router.get("/status")
def monitoring_status(current_user=Depends(get_current_user)):
    db_ok = check_database_connection()
    return {
        "database_connected": db_ok,
        "runtime": monitor.snapshot(),
    }


@router.get("/sources")
def scheme_sources_health(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = db.query(SchemeSource).limit(200).all()
    payload = [
        {
            "source_id": str(r.source_id),
            "url": r.source_url,
            "fetch_status": "ok" if r.verification_status == "verified" else "unknown",
            "content_available": bool(r.source_title),
            "last_checked": r.last_checked_at.isoformat() if r.last_checked_at else None,
        }
        for r in rows
    ]
    return monitor_sources(payload)

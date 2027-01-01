"""
GramSetu Backend - Recommendations API

Connects CitizenProfile + PostgreSQL schemes to ai-engine/recommendations/
and persists deduplicated records inside scheme_recommendations.
"""

from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
import sys
from typing import Any, Dict, List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

PROJECT_ROOT = Path(__file__).resolve().parents[3]
AI_ENGINE_ROOT = PROJECT_ROOT / "ai-engine"
if str(AI_ENGINE_ROOT) not in sys.path:
    sys.path.insert(0, str(AI_ENGINE_ROOT))

from app.api.auth import get_current_user
from app.core.database import get_db
from app.services.scheme_adapter import citizen_profile_to_dict, load_scheme_bundle
from database.models.citizen_profile import CitizenProfile
from database.models.scheme import Scheme
from database.models.scheme_recommendation import SchemeRecommendation
from database.models.scheme_recommendation_feedback import SchemeRecommendationFeedback
from recommendations.personalized_discovery import discover_personalized_schemes


router = APIRouter()


class RecommendationRefreshRequest(BaseModel):
    query: str = ""
    top_k: int = Field(default=10, ge=1, le=50)
    include_unverified: bool = True


class FeedbackRequest(BaseModel):
    feedback_type: str = Field(min_length=2, max_length=50)
    feedback_comment: Optional[str] = Field(default=None, max_length=500)


@router.get("/")
def list_recommendations(
    include_saved: bool = Query(default=False),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = UUID(str(current_user.user_id))
    query = db.query(SchemeRecommendation).filter(
        SchemeRecommendation.user_id == uid
    )
    if not include_saved:
        query = query.filter(SchemeRecommendation.recommendation_status != "saved")

    rows = query.order_by(SchemeRecommendation.recommendation_score.desc()).all()
    scheme_ids = [r.scheme_id for r in rows]
    scheme_map = {
        s.scheme_id: s
        for s in db.query(Scheme).filter(Scheme.scheme_id.in_(scheme_ids)).all()
    } if scheme_ids else {}

    items = []
    for r in rows:
        scheme = scheme_map.get(r.scheme_id)
        if not scheme:
            continue
        items.append({
            "recommendation_id": str(r.recommendation_id),
            "scheme_id": str(r.scheme_id),
            "scheme_name": scheme.scheme_name,
            "scheme_code": scheme.scheme_code,
            "scheme_status": scheme.scheme_status,
            "is_verified": scheme.scheme_status == "active",
            "recommendation_score": float(r.recommendation_score),
            "recommendation_reason": r.recommendation_reason,
            "recommendation_status": r.recommendation_status,
            "generated_at": r.generated_at.isoformat() if r.generated_at else None,
            "metadata": r.metadata_ or {},
        })

    return {"total": len(items), "recommendations": items}


@router.post("/refresh")
def refresh_recommendations(
    payload: RecommendationRefreshRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = UUID(str(current_user.user_id))
    profile_obj = (
        db.query(CitizenProfile)
        .filter(CitizenProfile.user_id == uid)
        .first()
    )
    profile_dict = citizen_profile_to_dict(profile_obj)

    bundles = load_scheme_bundle(
        db, include_unverified=payload.include_unverified
    )
    if not bundles:
        return {
            "total_eligible": 0,
            "total_pending": 0,
            "eligible_recommendations": [],
            "needs_more_information": [],
            "detected_life_events": [],
            "missing_profile_fields": [],
            "message": "No schemes available in database yet.",
        }

    result = discover_personalized_schemes(
        user_profile=profile_dict,
        schemes=bundles,
        query=payload.query,
        top_k=payload.top_k,
    )

    bundle_map = {b["scheme_id"]: b for b in bundles}
    combined = (
        result.get("eligible_recommendations", [])
        + result.get("needs_more_information", [])
    )

    # Deduplicate by scheme_id (never overwrite a 'saved' record's status)
    seen = set()
    now = datetime.now(timezone.utc)
    for rec in combined:
        sid_str = str(rec.get("scheme_id"))
        if sid_str in seen:
            continue
        seen.add(sid_str)
        sid = UUID(sid_str)

        existing = (
            db.query(SchemeRecommendation)
            .filter(
                SchemeRecommendation.user_id == uid,
                SchemeRecommendation.scheme_id == sid,
            )
            .order_by(SchemeRecommendation.generated_at.desc())
            .first()
        )
        reasons_text = "; ".join(rec.get("match_reasons") or []) or "Preliminary match based on profile and scheme data."
        score_val = Decimal(str(rec.get("relevance_score", 0)))
        meta = {
            "eligibility_status": rec.get("eligibility_status"),
            "missing_fields": rec.get("missing_fields", []),
            "scheme_status": (bundle_map.get(sid_str) or {}).get("scheme_status"),
        }

        if existing:
            existing.recommendation_score = score_val
            existing.recommendation_reason = reasons_text
            existing.generated_at = now
            existing.metadata_ = meta
            if existing.recommendation_status != "saved":
                existing.recommendation_status = "recommended"
        else:
            db.add(SchemeRecommendation(
                user_id=uid,
                scheme_id=sid,
                recommendation_score=score_val,
                recommendation_reason=reasons_text,
                recommendation_source="hybrid",
                recommendation_status="recommended",
                model_version="1.0",
                rules_version="1.0",
                metadata_=meta,
            ))

    db.commit()
    return result


@router.post("/{recommendation_id}/feedback")
def submit_feedback(
    recommendation_id: UUID,
    payload: FeedbackRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = UUID(str(current_user.user_id))
    rec = (
        db.query(SchemeRecommendation)
        .filter(
            SchemeRecommendation.recommendation_id == recommendation_id,
            SchemeRecommendation.user_id == uid,
        )
        .first()
    )
    if not rec:
        raise HTTPException(status_code=404, detail="Recommendation not found.")

    fb = SchemeRecommendationFeedback(
        recommendation_id=rec.recommendation_id,
        user_id=uid,
        feedback_type=payload.feedback_type.strip(),
        feedback_comment=payload.feedback_comment,
    )
    rec.responded_at = datetime.now(timezone.utc)
    db.add(fb)
    db.commit()
    db.refresh(fb)

    return {
        "feedback_id": str(fb.feedback_id),
        "recommendation_id": str(rec.recommendation_id),
        "feedback_type": fb.feedback_type,
        "message": "Feedback recorded.",
    }

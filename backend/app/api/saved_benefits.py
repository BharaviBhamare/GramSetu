"""
GramSetu Backend - Saved Benefits API

Reuses existing scheme_recommendations table (recommendation_status='saved')
so zero database schema migrations are required. Prevents duplicates per
(user_id, scheme_id).
"""

from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.auth import get_current_user
from app.core.database import get_db
from database.models.scheme import Scheme
from database.models.scheme_recommendation import SchemeRecommendation


router = APIRouter()


class SaveBenefitRequest(BaseModel):
    scheme_id: UUID


@router.get("/")
def list_saved_benefits(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = UUID(str(current_user.user_id))
    rows = (
        db.query(SchemeRecommendation)
        .filter(
            SchemeRecommendation.user_id == uid,
            SchemeRecommendation.recommendation_status == "saved",
        )
        .order_by(SchemeRecommendation.responded_at.desc(), SchemeRecommendation.generated_at.desc())
        .all()
    )
    scheme_ids = [r.scheme_id for r in rows]
    scheme_map = {
        s.scheme_id: s
        for s in db.query(Scheme).filter(Scheme.scheme_id.in_(scheme_ids)).all()
    } if scheme_ids else {}

    items = []
    for r in rows:
        s = scheme_map.get(r.scheme_id)
        if not s:
            continue
        items.append({
            "recommendation_id": str(r.recommendation_id),
            "scheme_id": str(s.scheme_id),
            "scheme_code": s.scheme_code,
            "scheme_name": s.scheme_name,
            "description": s.description,
            "scheme_category": s.scheme_category,
            "state": s.state,
            "benefit_amount": float(s.benefit_amount) if s.benefit_amount is not None else None,
            "scheme_status": s.scheme_status,
            "application_url": s.application_url,
            "saved_at": (r.responded_at or r.generated_at).isoformat() if (r.responded_at or r.generated_at) else None,
        })

    return {"total": len(items), "saved_benefits": items}


@router.post("/", status_code=status.HTTP_201_CREATED)
def save_benefit(
    payload: SaveBenefitRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = UUID(str(current_user.user_id))
    scheme = db.query(Scheme).filter(Scheme.scheme_id == payload.scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found.")

    existing = (
        db.query(SchemeRecommendation)
        .filter(
            SchemeRecommendation.user_id == uid,
            SchemeRecommendation.scheme_id == payload.scheme_id,
        )
        .first()
    )
    now = datetime.now(timezone.utc)
    if existing:
        existing.recommendation_status = "saved"
        existing.responded_at = now
        db.commit()
        db.refresh(existing)
        return {
            "recommendation_id": str(existing.recommendation_id),
            "scheme_id": str(scheme.scheme_id),
            "scheme_name": scheme.scheme_name,
            "already_saved": True,
        }

    row = SchemeRecommendation(
        user_id=uid,
        scheme_id=payload.scheme_id,
        recommendation_score=Decimal("0"),
        recommendation_reason="Saved by user for future reference.",
        recommendation_source="user_saved",
        recommendation_status="saved",
        responded_at=now,
    )
    db.add(row)
    db.commit()
    db.refresh(row)

    return {
        "recommendation_id": str(row.recommendation_id),
        "scheme_id": str(scheme.scheme_id),
        "scheme_name": scheme.scheme_name,
        "already_saved": False,
    }


@router.delete("/{scheme_id}")
def remove_saved_benefit(
    scheme_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = UUID(str(current_user.user_id))
    existing = (
        db.query(SchemeRecommendation)
        .filter(
            SchemeRecommendation.user_id == uid,
            SchemeRecommendation.scheme_id == scheme_id,
            SchemeRecommendation.recommendation_status == "saved",
        )
        .first()
    )
    if not existing:
        raise HTTPException(status_code=404, detail="Saved benefit not found.")

    if existing.recommendation_source == "user_saved":
        db.delete(existing)
    else:
        existing.recommendation_status = "recommended"
    db.commit()

    return {"removed": True, "scheme_id": str(scheme_id)}

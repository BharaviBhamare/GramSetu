
from uuid import UUID
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from database.models.scheme import Scheme
from app.core.database import get_db
from app.schemas.scheme import SchemeResponse, SchemeListResponse


router = APIRouter()


def format_scheme(scheme: Scheme) -> dict:
    return {
        "scheme_id": str(scheme.scheme_id),
        "scheme_code": scheme.scheme_code,
        "scheme_name": scheme.scheme_name,
        "description": scheme.description,
        "department_id": (
            str(scheme.department_id)
            if scheme.department_id else None
        ),
        "government_level": scheme.government_level,
        "state": scheme.state,
        "scheme_category": scheme.scheme_category,
        "benefit_type": scheme.benefit_type,
        "benefit_amount": scheme.benefit_amount,
        "benefit_frequency": scheme.benefit_frequency,
        "application_url": scheme.application_url,
        "application_start_date": scheme.application_start_date,
        "application_end_date": scheme.application_end_date,
        "scheme_status": scheme.scheme_status,
        "created_at": scheme.created_at,
        "updated_at": scheme.updated_at,
    }


@router.get("/", response_model=SchemeListResponse)
def get_schemes(
    search: Optional[str] = None,
    state: Optional[str] = None,
    category: Optional[str] = None,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(Scheme).filter(
        Scheme.scheme_status == "active"
    )

    if search:
        query = query.filter(
            Scheme.scheme_name.ilike(f"%{search.strip()}%")
        )

    if state:
        query = query.filter(
            Scheme.state.ilike(state.strip())
        )

    if category:
        query = query.filter(
            Scheme.scheme_category.ilike(category.strip())
        )

    total = query.count()

    schemes = (
        query
        .order_by(Scheme.scheme_name.asc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    return {
        "total": total,
        "page": page,
        "limit": limit,
        "schemes": [format_scheme(s) for s in schemes],
    }


@router.get("/{scheme_id}", response_model=SchemeResponse)
def get_scheme(
    scheme_id: UUID,
    db: Session = Depends(get_db),
):
    scheme = (
        db.query(Scheme)
        .filter(
            Scheme.scheme_id == scheme_id,
            Scheme.scheme_status == "active",
        )
        .first()
    )

    if not scheme:
        raise HTTPException(
            status_code=404,
            detail="Scheme not found.",
        )

    return format_scheme(scheme)

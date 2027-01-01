"""
GramSetu Backend - Applications Tracking API

CRUD tracking over existing application_records and application_status_history.
GramSetu does NOT submit applications to official government portals.
"""

from datetime import datetime, timezone
from typing import Optional
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.auth import get_current_user
from app.core.database import get_db
from database.models.application_record import ApplicationRecord
from database.models.application_status_history import ApplicationStatusHistory
from database.models.scheme import Scheme


router = APIRouter()

ALLOWED_STATUSES = {"draft", "submitted", "under_review", "approved", "rejected", "withdrawn"}


class ApplicationCreateRequest(BaseModel):
    scheme_id: UUID
    application_reference: Optional[str] = Field(default=None, max_length=120)
    application_status: str = Field(default="draft", pattern="^(draft|submitted|under_review|approved|rejected|withdrawn)$")
    notes: Optional[str] = Field(default=None, max_length=500)


class ApplicationUpdateRequest(BaseModel):
    application_status: str = Field(..., pattern="^(draft|submitted|under_review|approved|rejected|withdrawn)$")
    change_reason: Optional[str] = Field(default=None, max_length=500)


def _format_app(app_row: ApplicationRecord, scheme: Optional[Scheme] = None) -> dict:
    return {
        "id": str(app_row.id),
        "application_reference": app_row.application_reference,
        "scheme_id": str(app_row.scheme_id),
        "scheme_name": scheme.scheme_name if scheme else None,
        "scheme_code": scheme.scheme_code if scheme else None,
        "application_status": app_row.application_status,
        "submitted_at": app_row.submitted_at.isoformat() if app_row.submitted_at else None,
        "created_at": app_row.created_at.isoformat() if app_row.created_at else None,
        "updated_at": app_row.updated_at.isoformat() if app_row.updated_at else None,
        "self_reported": True,
    }


@router.get("/")
def list_applications(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = UUID(str(current_user.user_id))
    rows = (
        db.query(ApplicationRecord)
        .filter(ApplicationRecord.user_id == uid)
        .order_by(ApplicationRecord.updated_at.desc())
        .all()
    )
    scheme_ids = [r.scheme_id for r in rows]
    scheme_map = {
        s.scheme_id: s
        for s in db.query(Scheme).filter(Scheme.scheme_id.in_(scheme_ids)).all()
    } if scheme_ids else {}

    return {
        "total": len(rows),
        "applications": [_format_app(r, scheme_map.get(r.scheme_id)) for r in rows],
    }


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_application(
    payload: ApplicationCreateRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = UUID(str(current_user.user_id))
    scheme = db.query(Scheme).filter(Scheme.scheme_id == payload.scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found.")

    existing = (
        db.query(ApplicationRecord)
        .filter(
            ApplicationRecord.user_id == uid,
            ApplicationRecord.scheme_id == payload.scheme_id,
        )
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=409,
            detail="An application record for this scheme already exists.",
        )

    ref = (
        payload.application_reference.strip()
        if payload.application_reference and payload.application_reference.strip()
        else f"GS-{uuid4().hex[:10].upper()}"
    )

    now = datetime.now(timezone.utc)
    record = ApplicationRecord(
        application_reference=ref,
        user_id=uid,
        scheme_id=payload.scheme_id,
        application_status=payload.application_status,
        submitted_at=now if payload.application_status == "submitted" else None,
    )
    db.add(record)
    db.flush()

    db.add(ApplicationStatusHistory(
        application_id=record.id,
        previous_status=None,
        new_status=payload.application_status,
        change_reason=payload.notes or "Application tracking record created by user.",
        changed_by=uid,
    ))
    db.commit()
    db.refresh(record)

    return _format_app(record, scheme)


@router.patch("/{application_id}")
def update_application(
    application_id: UUID,
    payload: ApplicationUpdateRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = UUID(str(current_user.user_id))
    record = (
        db.query(ApplicationRecord)
        .filter(
            ApplicationRecord.id == application_id,
            ApplicationRecord.user_id == uid,
        )
        .first()
    )
    if not record:
        raise HTTPException(status_code=404, detail="Application record not found.")

    prev = record.application_status
    now = datetime.now(timezone.utc)
    record.application_status = payload.application_status
    record.updated_at = now
    if payload.application_status == "submitted" and not record.submitted_at:
        record.submitted_at = now

    if prev != payload.application_status or payload.change_reason:
        db.add(ApplicationStatusHistory(
            application_id=record.id,
            previous_status=prev,
            new_status=payload.application_status,
            change_reason=payload.change_reason or "Updated by user.",
            changed_by=uid,
        ))

    db.commit()
    db.refresh(record)

    scheme = db.query(Scheme).filter(Scheme.scheme_id == record.scheme_id).first()
    return _format_app(record, scheme)


@router.delete("/{application_id}")
def delete_application(
    application_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = UUID(str(current_user.user_id))
    record = (
        db.query(ApplicationRecord)
        .filter(
            ApplicationRecord.id == application_id,
            ApplicationRecord.user_id == uid,
        )
        .first()
    )
    if not record:
        raise HTTPException(status_code=404, detail="Application record not found.")

    db.query(ApplicationStatusHistory).filter(
        ApplicationStatusHistory.application_id == record.id
    ).delete()
    db.delete(record)
    db.commit()

    return {"deleted": True, "id": str(application_id)}

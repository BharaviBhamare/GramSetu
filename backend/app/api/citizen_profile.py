
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database.models.citizen_profile import CitizenProfile
from app.core.database import get_db
from app.api.auth import get_current_user
from app.schemas.citizen_profile import (
    CitizenProfileCreate,
    CitizenProfileUpdate,
    CitizenProfileResponse,
)

router = APIRouter()


def _user_uuid(current_user) -> UUID:
    return current_user.user_id if isinstance(current_user.user_id, UUID) else UUID(str(current_user.user_id))


@router.post(
    "/",
    response_model=CitizenProfileResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_citizen_profile(
    profile_data: CitizenProfileCreate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = _user_uuid(current_user)
    existing_profile = (
        db.query(CitizenProfile)
        .filter(CitizenProfile.user_id == uid)
        .first()
    )

    if existing_profile:
        raise HTTPException(
            status_code=409,
            detail="Citizen profile already exists.",
        )

    profile = CitizenProfile(
        user_id=uid,
        **profile_data.model_dump(),
    )

    db.add(profile)
    db.commit()
    db.refresh(profile)

    return profile


@router.get("/", response_model=CitizenProfileResponse)
def get_citizen_profile(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = _user_uuid(current_user)
    profile = (
        db.query(CitizenProfile)
        .filter(CitizenProfile.user_id == uid)
        .first()
    )

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Citizen profile not found.",
        )

    return profile


@router.patch("/", response_model=CitizenProfileResponse)
def update_citizen_profile(
    profile_data: CitizenProfileUpdate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = _user_uuid(current_user)
    profile = (
        db.query(CitizenProfile)
        .filter(CitizenProfile.user_id == uid)
        .first()
    )

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Citizen profile not found.",
        )

    updates = profile_data.model_dump(exclude_unset=True)

    for field, value in updates.items():
        setattr(profile, field, value)

    db.commit()
    db.refresh(profile)

    return profile

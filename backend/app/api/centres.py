"""
GramSetu Backend - Nearby Government Service Centres API

Queries government_service_locations and government_location_services.
Explicitly marks inactive/demo records so users are never misled.
"""

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from database.models.government_location_service import GovernmentLocationService
from database.models.government_service_location import GovernmentServiceLocation


router = APIRouter()


@router.get("/")
def list_centres(
    search: Optional[str] = None,
    state: Optional[str] = None,
    district: Optional[str] = None,
    taluka: Optional[str] = None,
    pincode: Optional[str] = None,
    location_type: Optional[str] = None,
    include_demo: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    query = db.query(GovernmentServiceLocation)
    if not include_demo:
        query = query.filter(GovernmentServiceLocation.is_active == True)  # noqa: E712

    if state:
        query = query.filter(GovernmentServiceLocation.state.ilike(state.strip()))
    if district:
        query = query.filter(GovernmentServiceLocation.district.ilike(f"%{district.strip()}%"))
    if taluka:
        query = query.filter(GovernmentServiceLocation.taluka.ilike(f"%{taluka.strip()}%"))
    if pincode:
        query = query.filter(GovernmentServiceLocation.pincode == pincode.strip())
    if location_type:
        query = query.filter(GovernmentServiceLocation.location_type.ilike(location_type.strip()))
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            GovernmentServiceLocation.location_name.ilike(term)
            | GovernmentServiceLocation.address.ilike(term)
            | GovernmentServiceLocation.district.ilike(term)
        )

    rows = query.order_by(GovernmentServiceLocation.location_name.asc()).limit(100).all()
    loc_ids = [r.location_id for r in rows]

    services_by_loc = {}
    if loc_ids:
        for svc in (
            db.query(GovernmentLocationService)
            .filter(GovernmentLocationService.location_id.in_(loc_ids))
            .all()
        ):
            services_by_loc.setdefault(svc.location_id, []).append({
                "service_name": svc.service_name,
                "service_description": svc.service_description,
                "service_category": svc.service_category,
                "required_documents": svc.required_documents,
                "is_available": bool(svc.is_available),
            })

    return {
        "total": len(rows),
        "centres": [
            {
                "location_id": str(r.location_id),
                "location_name": r.location_name,
                "location_type": r.location_type,
                "state": r.state,
                "district": r.district,
                "taluka": r.taluka,
                "village": r.village,
                "address": r.address,
                "pincode": r.pincode,
                "latitude": float(r.latitude),
                "longitude": float(r.longitude),
                "contact_number": r.contact_number,
                "opening_hours": r.opening_hours,
                "accessibility_information": r.accessibility_information,
                "is_active": bool(r.is_active),
                "is_verified": bool(r.is_active),
                "services": services_by_loc.get(r.location_id, []),
            }
            for r in rows
        ],
    }

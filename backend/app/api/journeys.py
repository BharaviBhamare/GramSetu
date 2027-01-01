"""
GramSetu Backend - Benefit Journey API

Connects ai-engine/benefit_journey/ modules with PostgreSQL BenefitJourney
and JourneyTask tables. Prevents duplicate journeys per (user_id, scheme_id)
and persists progress across logout/login and server restarts.
"""

from datetime import datetime, timezone
from pathlib import Path
import sys
from typing import Any, Dict, List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

PROJECT_ROOT = Path(__file__).resolve().parents[3]
AI_ENGINE_ROOT = PROJECT_ROOT / "ai-engine"
if str(AI_ENGINE_ROOT) not in sys.path:
    sys.path.insert(0, str(AI_ENGINE_ROOT))

from app.api.auth import get_current_user
from app.core.database import get_db
from app.services.scheme_adapter import load_scheme_bundle
from benefit_journey.application_steps import get_application_steps
from benefit_journey.document_requirements import get_document_requirements
from benefit_journey.journey_generator import generate_journey
from benefit_journey.progress_analyzer import analyze_progress
from benefit_journey.task_planner import create_task_plan
from database.models.benefit_journey import BenefitJourney
from database.models.journey_task import JourneyTask


router = APIRouter()

ALLOWED_TASK_STATUSES = {"pending", "in_progress", "completed"}


class JourneyCreateRequest(BaseModel):
    scheme_id: UUID


class TaskUpdateRequest(BaseModel):
    task_status: str = Field(..., pattern="^(pending|in_progress|completed)$")
    completion_notes: Optional[str] = Field(default=None, max_length=500)


def _serialize_journey(journey: BenefitJourney, tasks: List[JourneyTask], bundle: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    task_dicts = [
        {
            "task_id": str(t.task_id),
            "task_title": t.task_title,
            "task_description": t.task_description,
            "task_type": t.task_type,
            "status": t.task_status,
            "task_status": t.task_status,
            "sort_order": t.sort_order,
            "is_mandatory": bool(t.is_mandatory),
            "required_document_type": t.required_document_type,
            "completion_notes": t.completion_notes,
            "completed_at": t.completed_at.isoformat() if t.completed_at else None,
        }
        for t in sorted(tasks, key=lambda x: (x.sort_order, str(x.task_id)))
    ]

    progress_result = analyze_progress({
        "journey_id": str(journey.journey_id),
        "tasks": [{"task_id": td["task_id"], "status": td["task_status"]} for td in task_dicts],
    })

    return {
        "journey_id": str(journey.journey_id),
        "user_id": str(journey.user_id),
        "scheme_id": str(journey.scheme_id),
        "journey_title": journey.journey_title,
        "journey_status": journey.journey_status,
        "started_at": journey.started_at.isoformat() if journey.started_at else None,
        "completed_at": journey.completed_at.isoformat() if journey.completed_at else None,
        "last_activity_at": journey.last_activity_at.isoformat() if journey.last_activity_at else None,
        "progress": progress_result.get("progress", {
            "total_tasks": 0,
            "completed_tasks": 0,
            "pending_tasks": 0,
            "in_progress_tasks": 0,
            "percentage": 0.0,
        }),
        "tasks": task_dicts,
        "documents": (bundle or {}).get("documents", []),
        "official_source": (bundle or {}).get("official_source"),
        "application_url": (bundle or {}).get("application_url"),
        "scheme_status": (bundle or {}).get("scheme_status"),
    }


@router.get("/")
def list_journeys(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = UUID(str(current_user.user_id))
    journeys = (
        db.query(BenefitJourney)
        .filter(BenefitJourney.user_id == uid)
        .order_by(BenefitJourney.last_activity_at.desc())
        .all()
    )
    if not journeys:
        return {"total": 0, "journeys": []}

    journey_ids = [j.journey_id for j in journeys]
    tasks_by_journey: Dict[UUID, List[JourneyTask]] = {}
    for t in db.query(JourneyTask).filter(JourneyTask.journey_id.in_(journey_ids)).all():
        tasks_by_journey.setdefault(t.journey_id, []).append(t)

    bundles = load_scheme_bundle(db, scheme_ids=[j.scheme_id for j in journeys], include_unverified=True)
    bundle_map = {b["scheme_id"]: b for b in bundles}

    items = [
        _serialize_journey(j, tasks_by_journey.get(j.journey_id, []), bundle_map.get(str(j.scheme_id)))
        for j in journeys
    ]
    return {"total": len(items), "journeys": items}


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_or_get_journey(
    payload: JourneyCreateRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = UUID(str(current_user.user_id))

    bundles = load_scheme_bundle(db, scheme_ids=[payload.scheme_id], include_unverified=True)
    if not bundles:
        raise HTTPException(status_code=404, detail="Scheme not found.")
    bundle = bundles[0]

    # Prevent duplicate journeys for the same user & scheme
    existing = (
        db.query(BenefitJourney)
        .filter(
            BenefitJourney.user_id == uid,
            BenefitJourney.scheme_id == payload.scheme_id,
        )
        .first()
    )
    if existing:
        existing_tasks = (
            db.query(JourneyTask)
            .filter(JourneyTask.journey_id == existing.journey_id)
            .all()
        )
        data = _serialize_journey(existing, existing_tasks, bundle)
        data["already_existed"] = True
        return data

    # Build normalized steps, document requirements, and task plan via ai-engine
    steps_res = get_application_steps(bundle)
    docs_res = get_document_requirements(bundle)

    ai_journey_res = generate_journey(str(uid), {
        "scheme_id": bundle["scheme_id"],
        "scheme_name": bundle["scheme_name"],
        "eligibility": bundle.get("rules", []),
        "documents": docs_res.get("documents", []),
        "application_steps": steps_res.get("steps", []),
        "source": bundle.get("sources", []),
    })
    if not ai_journey_res.get("success"):
        raise HTTPException(status_code=400, detail=ai_journey_res.get("error", "Could not generate journey."))

    task_plan = create_task_plan(ai_journey_res["journey"])
    planned_tasks = task_plan.get("tasks", [])

    # Fallback: if scheme has no seeded checklist/docs yet, add honest review step
    if not planned_tasks:
        planned_tasks = [{
            "task_type": "verification",
            "title": "Verify official scheme guidelines and required documents",
            "sequence": 1,
        }]

    journey = BenefitJourney(
        user_id=uid,
        scheme_id=payload.scheme_id,
        journey_title=f"{bundle['scheme_name']} Journey",
        journey_status="active",
        personalization_context={
            "scheme_status": bundle.get("scheme_status"),
            "official_source": bundle.get("official_source"),
        },
        generation_version="1.0",
    )
    db.add(journey)
    db.flush()

    doc_type_by_name = {
        f"Prepare: {d['name']}".casefold(): d.get("document_type")
        for d in bundle.get("documents", [])
        if d.get("name")
    }

    task_type_map = {
        "application_step": "application",
        "document_preparation": "document_preparation",
        "verification": "verification",
        "follow_up": "follow_up",
        "application": "application",
        "review": "verification",
    }

    created_tasks: List[JourneyTask] = []
    for idx, pt in enumerate(planned_tasks, start=1):
        title = pt.get("title", "").strip()
        if not title:
            continue
        db_task_type = task_type_map.get(pt.get("task_type", "other"), "other")
        jt = JourneyTask(
            journey_id=journey.journey_id,
            task_title=title,
            task_type=db_task_type,
            task_status="pending",
            sort_order=int(pt.get("sequence", idx)),
            task_source="rule_based",
            is_mandatory=True,
            required_document_type=doc_type_by_name.get(title.casefold()),
        )
        db.add(jt)
        created_tasks.append(jt)

    db.commit()
    db.refresh(journey)
    for jt in created_tasks:
        db.refresh(jt)

    data = _serialize_journey(journey, created_tasks, bundle)
    data["already_existed"] = False
    return data


@router.get("/{journey_id}")
def get_journey(
    journey_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = UUID(str(current_user.user_id))
    journey = (
        db.query(BenefitJourney)
        .filter(
            BenefitJourney.journey_id == journey_id,
            BenefitJourney.user_id == uid,
        )
        .first()
    )
    if not journey:
        raise HTTPException(status_code=404, detail="Journey not found.")

    tasks = db.query(JourneyTask).filter(JourneyTask.journey_id == journey.journey_id).all()
    bundles = load_scheme_bundle(db, scheme_ids=[journey.scheme_id], include_unverified=True)
    return _serialize_journey(journey, tasks, bundles[0] if bundles else None)


@router.patch("/{journey_id}/tasks/{task_id}")
def update_journey_task(
    journey_id: UUID,
    task_id: UUID,
    payload: TaskUpdateRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = UUID(str(current_user.user_id))
    journey = (
        db.query(BenefitJourney)
        .filter(
            BenefitJourney.journey_id == journey_id,
            BenefitJourney.user_id == uid,
        )
        .first()
    )
    if not journey:
        raise HTTPException(status_code=404, detail="Journey not found.")

    task = (
        db.query(JourneyTask)
        .filter(
            JourneyTask.task_id == task_id,
            JourneyTask.journey_id == journey.journey_id,
        )
        .first()
    )
    if not task:
        raise HTTPException(status_code=404, detail="Journey task not found.")

    now = datetime.now(timezone.utc)
    task.task_status = payload.task_status
    task.updated_at = now
    if payload.completion_notes is not None:
        task.completion_notes = payload.completion_notes
    if payload.task_status == "completed":
        task.completed_at = now
        task.completed_by = uid
    else:
        task.completed_at = None
        task.completed_by = None

    all_tasks = db.query(JourneyTask).filter(JourneyTask.journey_id == journey.journey_id).all()
    all_done = bool(all_tasks) and all(t.task_status == "completed" for t in all_tasks)
    journey.journey_status = "completed" if all_done else "active"
    journey.completed_at = now if all_done else None
    journey.last_activity_at = now
    journey.updated_at = now

    db.commit()
    db.refresh(journey)

    bundles = load_scheme_bundle(db, scheme_ids=[journey.scheme_id], include_unverified=True)
    return _serialize_journey(journey, all_tasks, bundles[0] if bundles else None)


@router.post("/{journey_id}/reset")
def reset_journey(
    journey_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = UUID(str(current_user.user_id))
    journey = (
        db.query(BenefitJourney)
        .filter(
            BenefitJourney.journey_id == journey_id,
            BenefitJourney.user_id == uid,
        )
        .first()
    )
    if not journey:
        raise HTTPException(status_code=404, detail="Journey not found.")

    now = datetime.now(timezone.utc)
    tasks = db.query(JourneyTask).filter(JourneyTask.journey_id == journey.journey_id).all()
    for t in tasks:
        t.task_status = "pending"
        t.completed_at = None
        t.completed_by = None
        t.updated_at = now

    journey.journey_status = "active"
    journey.completed_at = None
    journey.last_activity_at = now
    journey.updated_at = now
    db.commit()

    bundles = load_scheme_bundle(db, scheme_ids=[journey.scheme_id], include_unverified=True)
    return _serialize_journey(journey, tasks, bundles[0] if bundles else None)

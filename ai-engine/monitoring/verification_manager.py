
"""
GRAMSETU AI - VERIFICATION MANAGER

Purpose:
Manage verification and review of detected scheme changes.
Changes are never automatically marked as verified.
"""

from datetime import datetime, timezone
from uuid import uuid4


def create_verification_record(change, sources=None):

    if not isinstance(change, dict):
        return {
            "success": False,
            "error": "change must be a dictionary"
        }

    if not change.get("success") or not change.get("changed"):
        return {
            "success": False,
            "error": "A successful detected change is required"
        }

    if sources is None:
        sources = []

    if not isinstance(sources, list):
        return {
            "success": False,
            "error": "sources must be a list"
        }

    record = {
        "verification_id": f"VERIFY_{uuid4().hex[:12].upper()}",
        "scheme_id": change.get("scheme_id"),
        "changes": change.get("changes", []),
        "sources": sources,
        "source_count": len(sources),
        "verified": False,
        "status": "pending_review",
        "reviewed_by": None,
        "reviewed_at": None,
        "review_notes": None,
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    return {
        "success": True,
        "verification": record,
        "message": "Verification record created. Manual review is required."
    }


def review_verification(record, decision, reviewer, notes=None):

    if not isinstance(record, dict):
        return {
            "success": False,
            "error": "record must be a dictionary"
        }

    if not isinstance(reviewer, str) or not reviewer.strip():
        return {
            "success": False,
            "error": "Valid reviewer is required"
        }

    allowed_decisions = {
        "approved",
        "rejected",
        "needs_more_info"
    }

    if decision not in allowed_decisions:
        return {
            "success": False,
            "error": "Invalid verification decision"
        }

    if record.get("status") != "pending_review":
        return {
            "success": False,
            "error": "Only pending records can be reviewed"
        }

    updated_record = record.copy()

    updated_record["status"] = decision
    updated_record["verified"] = decision == "approved"
    updated_record["reviewed_by"] = reviewer.strip()
    updated_record["reviewed_at"] = datetime.now(
        timezone.utc
    ).isoformat()
    updated_record["review_notes"] = notes

    return {
        "success": True,
        "verification": updated_record,
        "message": f"Verification status updated to {decision}."
    }


if __name__ == "__main__":

    sample_change = {
        "success": True,
        "scheme_id": "SCHEME_001",
        "changed": True,
        "changes": [
            {
                "field": "deadline",
                "previous_value": "2026-12-31",
                "current_value": "2027-03-31"
            }
        ]
    }

    sample_sources = [
        {
            "source_id": "SOURCE_001",
            "is_official": True
        }
    ]

    result = create_verification_record(
        sample_change,
        sample_sources
    )

    print("\nVERIFICATION MANAGER TEST")
    print(result)

    if result["success"]:
        review = review_verification(
            result["verification"],
            "approved",
            "TEST_REVIEWER",
            "Sample review only"
        )

        print("\nREVIEW TEST")
        print(review)


"""
GRAMSETU AI - BENEFIT JOURNEY
Journey Generator Module

Purpose:
Generate a structured benefit journey using verified scheme context.
Designed for future RAG and backend integration.
"""

from datetime import datetime, timezone


def generate_journey(user_id, scheme_context):

    # Validate user ID
    if not isinstance(user_id, str) or not user_id.strip():
        return {
            "success": False,
            "error": "Valid user_id is required"
        }

    # Validate scheme context
    if not isinstance(scheme_context, dict):
        return {
            "success": False,
            "error": "scheme_context must be a dictionary"
        }

    scheme_id = scheme_context.get("scheme_id")
    scheme_name = scheme_context.get("scheme_name")

    if not isinstance(scheme_id, str) or not scheme_id.strip():
        return {
            "success": False,
            "error": "Valid scheme_id is required"
        }

    if not isinstance(scheme_name, str) or not scheme_name.strip():
        return {
            "success": False,
            "error": "Valid scheme_name is required"
        }

    # Read available verified information
    eligibility = scheme_context.get("eligibility", [])
    documents = scheme_context.get("documents", [])
    application_steps = scheme_context.get("application_steps", [])
    sources = scheme_context.get("source", [])

    # Validate data structures
    if not isinstance(eligibility, list):
        return {
            "success": False,
            "error": "eligibility must be a list"
        }

    if not isinstance(documents, list):
        return {
            "success": False,
            "error": "documents must be a list"
        }

    if not isinstance(application_steps, list):
        return {
            "success": False,
            "error": "application_steps must be a list"
        }

    if not isinstance(sources, list):
        sources = []

    # Generate journey
    journey = {
        "journey_id": f"JOURNEY_{user_id}_{scheme_id}",
        "user_id": user_id.strip(),
        "scheme_id": scheme_id.strip(),
        "scheme_name": scheme_name.strip(),

        "eligibility": eligibility,
        "documents": documents,
        "application_steps": application_steps,

        "total_documents": len(documents),
        "total_steps": len(application_steps),

        "progress": {
            "completed_steps": 0,
            "total_steps": len(application_steps),
            "percentage": 0.0
        },

        "sources": sources,
        "last_updated": datetime.now(timezone.utc).isoformat(),
        "status": "created"
    }

    return {
        "success": True,
        "available": bool(documents or application_steps or eligibility),
        "journey": journey,
        "message": "Benefit journey generated successfully."
    }


if __name__ == "__main__":

    sample_context = {
        "scheme_id": "SAMPLE_001",
        "scheme_name": "Sample Scheme",
        "eligibility": ["Example eligibility condition"],
        "documents": ["Example document"],
        "application_steps": ["Example application step"],
        "source": []
    }

    result = generate_journey("TEST_USER", sample_context)

    print("\nBENEFIT JOURNEY - JOURNEY GENERATOR TEST")
    print(result)

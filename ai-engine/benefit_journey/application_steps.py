
"""
GRAMSETU AI - BENEFIT JOURNEY
Application Steps Module

Purpose:
Normalize application steps received from RAG.
Does not invent government application procedures.
"""


def get_application_steps(scheme_context):

    if not isinstance(scheme_context, dict):
        return {
            "success": False,
            "available": False,
            "steps": [],
            "error": "scheme_context must be a dictionary"
        }

    raw_steps = scheme_context.get("application_steps", [])

    if not isinstance(raw_steps, list):
        return {
            "success": False,
            "available": False,
            "steps": [],
            "error": "application_steps must be a list"
        }

    normalized_steps = []

    for index, step in enumerate(raw_steps, start=1):

        if isinstance(step, str):
            title = step.strip()
            description = None
            source = []

        elif isinstance(step, dict):
            title = step.get("title")
            description = step.get("description")
            source = step.get("source", [])

        else:
            continue

        if not isinstance(title, str) or not title.strip():
            continue

        if not isinstance(source, list):
            source = []

        normalized_steps.append({
            "step_id": f"STEP_{index}",
            "step_number": index,
            "title": title.strip(),
            "description": description,
            "source": source,
            "status": "not_started"
        })

    return {
        "success": True,
        "available": bool(normalized_steps),
        "scheme_id": scheme_context.get("scheme_id"),
        "scheme_name": scheme_context.get("scheme_name"),
        "total_steps": len(normalized_steps),
        "steps": normalized_steps,
        "message": (
            "Application steps retrieved successfully."
            if normalized_steps
            else "Application steps are not available yet."
        )
    }


if __name__ == "__main__":

    sample_context = {
        "scheme_id": "SAMPLE_001",
        "scheme_name": "Sample Scheme",
        "application_steps": [
            {
                "title": "Review scheme information",
                "description": "Example step only."
            },
            {
                "title": "Check required documents",
                "description": "Example step only."
            }
        ]
    }

    result = get_application_steps(sample_context)

    print("\nBENEFIT JOURNEY - APPLICATION STEPS TEST")
    print(result)

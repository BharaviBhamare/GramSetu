
"""
GRAMSETU AI - BENEFIT JOURNEY
Task Planner Module

Purpose:
Convert verified application steps and document requirements
into an ordered task list.
"""


def create_task_plan(journey):

    if not isinstance(journey, dict):
        return {
            "success": False,
            "tasks": [],
            "error": "journey must be a dictionary"
        }

    journey_id = journey.get("journey_id")

    if not isinstance(journey_id, str) or not journey_id.strip():
        return {
            "success": False,
            "tasks": [],
            "error": "Valid journey_id is required"
        }

    steps = journey.get("application_steps", [])
    documents = journey.get("documents", [])

    if not isinstance(steps, list):
        return {
            "success": False,
            "tasks": [],
            "error": "application_steps must be a list"
        }

    if not isinstance(documents, list):
        return {
            "success": False,
            "tasks": [],
            "error": "documents must be a list"
        }

    tasks = []

    # Application step tasks
    for index, step in enumerate(steps, start=1):

        if isinstance(step, str):
            title = step.strip()

        elif isinstance(step, dict):
            title = step.get("title")

            if not isinstance(title, str):
                title = step.get("name")

            if not isinstance(title, str):
                continue

            title = title.strip()

        else:
            continue

        if not title:
            continue

        tasks.append({
            "task_id": f"TASK_{len(tasks) + 1}",
            "journey_id": journey_id,
            "task_type": "application_step",
            "title": title,
            "sequence": len(tasks) + 1,
            "status": "pending"
        })

    # Document preparation tasks
    for document in documents:

        if isinstance(document, str):
            title = document.strip()

        elif isinstance(document, dict):
            title = document.get("name")

            if not isinstance(title, str):
                continue

            title = title.strip()

        else:
            continue

        if not title:
            continue

        tasks.append({
            "task_id": f"TASK_{len(tasks) + 1}",
            "journey_id": journey_id,
            "task_type": "document_preparation",
            "title": f"Prepare: {title}",
            "sequence": len(tasks) + 1,
            "status": "pending"
        })

    return {
        "success": True,
        "journey_id": journey_id,
        "total_tasks": len(tasks),
        "completed_tasks": 0,
        "pending_tasks": len(tasks),
        "tasks": tasks,
        "message": "Task plan created successfully."
    }


if __name__ == "__main__":

    sample_journey = {
        "journey_id": "JOURNEY_TEST_001",
        "application_steps": [
            {"title": "Review scheme information"},
            {"title": "Submit application"}
        ],
        "documents": [
            {"name": "Identity proof"},
            {"name": "Address proof"}
        ]
    }

    result = create_task_plan(sample_journey)

    print("\nBENEFIT JOURNEY - TASK PLANNER TEST")
    print(result)

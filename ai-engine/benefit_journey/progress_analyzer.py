
"""
GRAMSETU AI - BENEFIT JOURNEY
Progress Analyzer Module

Purpose:
Analyze task completion and calculate journey progress.
"""


def analyze_progress(task_plan):

    if not isinstance(task_plan, dict):
        return {
            "success": False,
            "error": "task_plan must be a dictionary"
        }

    tasks = task_plan.get("tasks", [])

    if not isinstance(tasks, list):
        return {
            "success": False,
            "error": "tasks must be a list"
        }

    total_tasks = len(tasks)
    completed_tasks = 0
    pending_tasks = 0
    in_progress_tasks = 0

    for task in tasks:

        if not isinstance(task, dict):
            continue

        status = task.get("status", "pending")

        if status == "completed":
            completed_tasks += 1

        elif status == "in_progress":
            in_progress_tasks += 1

        else:
            pending_tasks += 1

    percentage = (
        round((completed_tasks / total_tasks) * 100, 2)
        if total_tasks > 0 else 0.0
    )

    if total_tasks == 0:
        journey_status = "not_started"

    elif completed_tasks == total_tasks:
        journey_status = "completed"

    elif completed_tasks > 0 or in_progress_tasks > 0:
        journey_status = "in_progress"

    else:
        journey_status = "not_started"

    return {
        "success": True,
        "journey_id": task_plan.get("journey_id"),
        "progress": {
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "pending_tasks": pending_tasks,
            "in_progress_tasks": in_progress_tasks,
            "percentage": percentage
        },
        "status": journey_status,
        "message": "Journey progress analyzed successfully."
    }


if __name__ == "__main__":

    sample_task_plan = {
        "journey_id": "JOURNEY_TEST_001",
        "tasks": [
            {"task_id": "TASK_1", "status": "completed"},
            {"task_id": "TASK_2", "status": "completed"},
            {"task_id": "TASK_3", "status": "pending"},
            {"task_id": "TASK_4", "status": "pending"}
        ]
    }

    result = analyze_progress(sample_task_plan)

    print("\nBENEFIT JOURNEY - PROGRESS ANALYZER TEST")
    print(result)

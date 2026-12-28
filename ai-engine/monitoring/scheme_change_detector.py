
"""
GRAMSETU AI - SCHEME CHANGE DETECTOR

Purpose:
Detect changes between previous and current scheme information.
Does not invent or modify scheme information.
"""


TRACKED_FIELDS = [
    "scheme_name",
    "description",
    "eligibility",
    "documents",
    "application_steps",
    "benefits",
    "deadline",
    "application_start_date",
    "application_end_date",
    "status",
    "official_website"
]


def detect_scheme_change(previous, current):

    if not isinstance(previous, dict) or not isinstance(current, dict):
        return {
            "success": False,
            "changed": False,
            "error": "Both scheme records must be dictionaries"
        }

    previous_id = previous.get("scheme_id")
    current_id = current.get("scheme_id")

    if not previous_id or not current_id:
        return {
            "success": False,
            "changed": False,
            "error": "scheme_id is required"
        }

    if previous_id != current_id:
        return {
            "success": False,
            "changed": False,
            "error": "Scheme IDs do not match"
        }

    changes = []

    for field in TRACKED_FIELDS:
        old_value = previous.get(field)
        new_value = current.get(field)

        old_exists = field in previous
        new_exists = field in current

        if old_exists != new_exists or old_value != new_value:
            changes.append({
                "field": field,
                "previous_value": old_value,
                "current_value": new_value
            })

    return {
        "success": True,
        "scheme_id": current_id,
        "changed": bool(changes),
        "total_changes": len(changes),
        "changes": changes,
        "status": "change_detected" if changes else "no_change"
    }


def detect_scheme_changes(previous_schemes, current_schemes):

    if not isinstance(previous_schemes, list):
        return {
            "success": False,
            "error": "previous_schemes must be a list"
        }

    if not isinstance(current_schemes, list):
        return {
            "success": False,
            "error": "current_schemes must be a list"
        }

    previous_map = {}
    current_map = {}

    for scheme in previous_schemes:
        if isinstance(scheme, dict) and scheme.get("scheme_id"):
            previous_map[scheme["scheme_id"]] = scheme

    for scheme in current_schemes:
        if isinstance(scheme, dict) and scheme.get("scheme_id"):
            current_map[scheme["scheme_id"]] = scheme

    new_schemes = []
    removed_schemes = []
    modified_schemes = []

    for scheme_id, scheme in current_map.items():

        if scheme_id not in previous_map:
            new_schemes.append(scheme_id)
        else:
            result = detect_scheme_change(
                previous_map[scheme_id],
                scheme
            )

            if result["success"] and result["changed"]:
                modified_schemes.append(result)

    for scheme_id in previous_map:
        if scheme_id not in current_map:
            removed_schemes.append(scheme_id)

    return {
        "success": True,
        "new_schemes": new_schemes,
        "removed_schemes": removed_schemes,
        "modified_schemes": modified_schemes,
        "total_new": len(new_schemes),
        "total_removed": len(removed_schemes),
        "total_modified": len(modified_schemes)
    }


if __name__ == "__main__":

    old_scheme = {
        "scheme_id": "SCHEME_001",
        "scheme_name": "Sample Scheme",
        "deadline": "2026-12-31"
    }

    new_scheme = {
        "scheme_id": "SCHEME_001",
        "scheme_name": "Sample Scheme",
        "deadline": "2027-03-31"
    }

    print("\nSCHEME CHANGE DETECTOR TEST")
    print(detect_scheme_change(old_scheme, new_scheme))

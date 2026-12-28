
"""
GramSetu - Scheme Eligibility Engine
"""

from typing import Any, Dict, List, Mapping, Optional


def normalize(value):
    if value is None:
        return ""
    return str(value).strip().casefold()


def to_number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def evaluate_eligibility(
    user_profile: Mapping[str, Any],
    scheme: Mapping[str, Any]
) -> Dict[str, Any]:

    profile = dict(user_profile or {})
    rules = dict(scheme.get("eligibility") or {})

    matched_rules = []
    failed_rules = []
    missing_fields = []

    # Age eligibility
    age = to_number(profile.get("age"))

    if "age_min" in rules:
        minimum = to_number(rules["age_min"])

        if age is None:
            missing_fields.append("age")
        elif minimum is not None and age >= minimum:
            matched_rules.append("Minimum age requirement satisfied")
        else:
            failed_rules.append("Minimum age requirement not satisfied")

    if "age_max" in rules:
        maximum = to_number(rules["age_max"])

        if age is None:
            missing_fields.append("age")
        elif maximum is not None and age <= maximum:
            matched_rules.append("Maximum age requirement satisfied")
        else:
            failed_rules.append("Maximum age requirement not satisfied")

    # Income eligibility
    income = to_number(profile.get("annual_income"))

    if "annual_income_max" in rules:
        maximum_income = to_number(rules["annual_income_max"])

        if income is None:
            missing_fields.append("annual_income")
        elif maximum_income is not None and income <= maximum_income:
            matched_rules.append("Income requirement satisfied")
        else:
            failed_rules.append("Income exceeds scheme limit")

    if "annual_income_min" in rules:
        minimum_income = to_number(rules["annual_income_min"])

        if income is None:
            missing_fields.append("annual_income")
        elif minimum_income is not None and income >= minimum_income:
            matched_rules.append("Minimum income requirement satisfied")
        else:
            failed_rules.append("Minimum income requirement not satisfied")

    # Categorical eligibility
    fields = [
        "gender",
        "state",
        "occupation",
        "social_category",
        "marital_status",
        "residence_type",
        "education_level",
        "employment_status"
    ]

    for field in fields:

        if field not in rules:
            continue

        actual = profile.get(field)
        expected = rules[field]

        if actual is None or actual == "":
            missing_fields.append(field)
            continue

        expected_values = (
            expected if isinstance(expected, list)
            else [expected]
        )

        if normalize(actual) in [
            normalize(value) for value in expected_values
        ]:
            matched_rules.append(f"{field} requirement satisfied")
        else:
            failed_rules.append(f"{field} requirement not satisfied")

    # Boolean conditions
    for field, expected in rules.items():

        if not (field.startswith("is_") or field.startswith("has_")):
            continue

        actual = profile.get(field)

        if actual is None:
            missing_fields.append(field)
        elif bool(actual) == bool(expected):
            matched_rules.append(f"{field} requirement satisfied")
        else:
            failed_rules.append(f"{field} requirement not satisfied")

    # Additional required profile fields
    for field in rules.get("required_fields", []):

        if profile.get(field) in (None, ""):
            missing_fields.append(field)

    missing_fields = sorted(set(missing_fields))

    if failed_rules:
        status = "ineligible"
    elif missing_fields:
        status = "needs_information"
    else:
        status = "eligible"

    return {
        "scheme_id": scheme.get("scheme_id"),
        "scheme_name": scheme.get("name"),
        "status": status,
        "is_eligible": status == "eligible",
        "matched_rules": matched_rules,
        "failed_rules": failed_rules,
        "missing_fields": missing_fields
    }


def evaluate_many(user_profile, schemes):

    return [
        evaluate_eligibility(user_profile, scheme)
        for scheme in schemes
    ]


def check_eligibility(user_profile, scheme):

    return evaluate_eligibility(user_profile, scheme)

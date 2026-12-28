
"""
GramSetu - User Context Management Module

Prepares and validates user profile information
for personalized government scheme recommendations.
"""

from collections.abc import Mapping
from typing import Any, Dict, List


PROFILE_FIELDS = [
    "age",
    "annual_income",
    "gender",
    "state",
    "occupation",
    "social_category",
    "marital_status",
    "residence_type",
    "education_level",
    "employment_status",
]


def normalize_profile(user_profile: Mapping) -> Dict[str, Any]:
    """
    Normalize profile values without changing their data types.
    """

    profile = {}

    for key, value in user_profile.items():

        if isinstance(value, str):
            profile[key] = value.strip()

        else:
            profile[key] = value

    return profile


def get_missing_profile_fields(
    profile: Mapping
) -> List[str]:
    """
    Identify commonly useful missing profile fields.
    """

    missing_fields = []

    for field in PROFILE_FIELDS:

        value = profile.get(field)

        if value is None or (
            isinstance(value, str) and not value.strip()
        ):
            missing_fields.append(field)

    return missing_fields


def build_user_context(user_profile: Mapping) -> Dict[str, Any]:
    """
    Build structured user context for recommendation engine.
    """

    if user_profile is None:
        user_profile = {}

    if not isinstance(user_profile, Mapping):
        raise TypeError(
            "User profile must be a dictionary or mapping."
        )

    profile = normalize_profile(user_profile)

    missing_fields = get_missing_profile_fields(profile)

    return {
        "profile": profile,
        "missing_profile_fields": missing_fields,
        "profile_complete": len(missing_fields) == 0
    }

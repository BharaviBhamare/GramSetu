
"""
GramSetu - Scheme Restriction Checker

Checks whether a user is excluded
from a government scheme.
"""


def normalize(value):
    return str(value).strip().casefold()


def check_restrictions(user_profile, scheme):

    profile = user_profile or {}
    restrictions = scheme.get("restrictions", {}) or {}

    blocked_reasons = []

    restriction_fields = {
        "state": "excluded_states",
        "gender": "excluded_genders",
        "occupation": "excluded_occupations",
        "social_category": "excluded_categories",
        "marital_status": "excluded_marital_statuses"
    }

    for profile_field, restriction_field in restriction_fields.items():

        actual = profile.get(profile_field)
        excluded = restrictions.get(restriction_field, [])

        if actual is None:
            continue

        if isinstance(excluded, str):
            excluded = [excluded]

        if normalize(actual) in [
            normalize(item) for item in excluded
        ]:

            blocked_reasons.append(
                f"{profile_field} is excluded by scheme rules"
            )

    # Explicit boolean exclusion conditions
    for field in restrictions.get("excluded_flags", []):

        if profile.get(field) is True:

            blocked_reasons.append(
                f"User condition excluded: {field}"
            )

    return {
        "allowed": not bool(blocked_reasons),
        "blocked_reasons": blocked_reasons
    }

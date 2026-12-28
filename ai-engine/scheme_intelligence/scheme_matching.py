
"""
GramSetu - Scheme Matching Engine
"""

try:
    from .eligibility_engine import evaluate_eligibility
except ImportError:
    from eligibility_engine import evaluate_eligibility


def get_tokens(value):

    if value is None:
        return set()

    if isinstance(value, (list, tuple, set)):
        value = " ".join(str(x) for x in value)

    return {
        word.casefold().strip(".,!?;:")
        for word in str(value).split()
        if word.strip()
    }


def match_schemes(
    user_profile,
    schemes,
    query="",
    detected_events=None,
    top_k=10,
    include_ineligible=False
):

    detected_events = detected_events or []

    results = []

    for scheme in schemes:

        if scheme.get("is_active", True) is False:
            continue

        eligibility = evaluate_eligibility(
            user_profile,
            scheme
        )

        if (
            not include_ineligible
            and eligibility["status"] != "eligible"
        ):
            continue

        score = 0
        reasons = []

        # Query matching
        query_tokens = get_tokens(query)

        scheme_text = " ".join([
            str(scheme.get("name", "")),
            str(scheme.get("description", "")),
            str(scheme.get("keywords", "")),
            str(scheme.get("categories", ""))
        ])

        common = query_tokens.intersection(
            get_tokens(scheme_text)
        )

        score += min(25, len(common) * 5)

        if common:
            reasons.append("Matches user query")

        # Life event matching
        scheme_events = {
            str(event).casefold()
            for event in scheme.get("life_events", [])
        }

        user_events = {
            str(event).casefold()
            for event in detected_events
        }

        event_matches = scheme_events.intersection(user_events)

        if event_matches:
            score += min(30, len(event_matches) * 15)
            reasons.append("Matches life event")

        # User interests
        interests = {
            str(item).casefold()
            for item in user_profile.get("interests", [])
        }

        categories = {
            str(item).casefold()
            for item in scheme.get("categories", [])
        }

        if interests.intersection(categories):
            score += 25
            reasons.append("Matches user interests")

        # Eligibility score
        if eligibility["status"] == "eligible":
            score += 20
            reasons.append("Eligibility requirements satisfied")

        elif eligibility["status"] == "needs_information":
            score += 5
            reasons.append("More information required")

        # State matching
        states = scheme.get("states", [])

        if isinstance(states, str):
            states = [states]

        if not states or any(
            str(state).casefold()
            == str(user_profile.get("state", "")).casefold()
            for state in states
        ):
            score += 10
            reasons.append("State scope compatible")

        results.append({

            "scheme_id": scheme.get("scheme_id"),

            "name": scheme.get("name"),

            "description": scheme.get("description"),

            "relevance_score": score,

            "eligibility": eligibility,

            "match_reasons": reasons,

            "benefits": scheme.get("benefits", []),

            "documents": scheme.get("documents", []),

            "official_source": scheme.get("official_source"),

            "application_url": scheme.get("application_url")
        })

    results.sort(
        key=lambda item: item["relevance_score"],
        reverse=True
    )

    return results[:max(0, int(top_k))]


def get_matching_schemes(user_profile, schemes, **kwargs):

    return match_schemes(user_profile, schemes, **kwargs)



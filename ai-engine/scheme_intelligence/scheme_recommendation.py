
"""
GramSetu - Scheme Recommendation Module
"""

try:
    from .scheme_matching import match_schemes
    from .restriction_checker import check_restrictions

except ImportError:
    from scheme_matching import match_schemes
    from restriction_checker import check_restrictions


def recommend_schemes(
    user_profile,
    schemes,
    query="",
    detected_events=None,
    top_k=10,
    include_needs_information=True
):

    detected_events = detected_events or []

    matched_schemes = match_schemes(
        user_profile=user_profile,
        schemes=schemes,
        query=query,
        detected_events=detected_events,
        top_k=len(schemes),
        include_ineligible=True
    )

    scheme_map = {
        str(scheme.get("scheme_id")): scheme
        for scheme in schemes
    }

    eligible = []
    pending = []

    for result in matched_schemes:

        scheme = scheme_map.get(
            str(result.get("scheme_id"))
        )

        if not scheme:
            continue

        restriction = check_restrictions(
            user_profile,
            scheme
        )

        if not restriction["allowed"]:
            continue

        status = result["eligibility"]["status"]

        if status == "ineligible":
            continue

        recommendation = {
            "scheme_id": result["scheme_id"],
            "name": result["name"],
            "description": result["description"],
            "relevance_score": result["relevance_score"],
            "eligibility_status": status,
            "match_reasons": result["match_reasons"],
            "benefits": result["benefits"],
            "documents": result["documents"],
            "official_source": result["official_source"],
            "application_url": result["application_url"],
            "missing_fields": result["eligibility"]["missing_fields"]
        }

        if status == "eligible":
            eligible.append(recommendation)

        elif status == "needs_information":
            if include_needs_information:
                pending.append(recommendation)

    eligible.sort(
        key=lambda x: x["relevance_score"],
        reverse=True
    )

    pending.sort(
        key=lambda x: x["relevance_score"],
        reverse=True
    )

    return {
        "eligible_recommendations": eligible[:top_k],
        "needs_more_information": pending[:top_k],
        "total_eligible": len(eligible),
        "total_pending": len(pending),
        "message": "Recommendations generated successfully"
    }

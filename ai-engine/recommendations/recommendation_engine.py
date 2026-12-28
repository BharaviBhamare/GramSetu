
"""
GramSetu - Main Recommendation Engine
"""

from scheme_intelligence.life_event_detection import (
    detect_life_events
)

from scheme_intelligence.scheme_recommendation import (
    recommend_schemes
)

from recommendations.user_context import (
    build_user_context
)


class RecommendationEngine:

    def recommend(
        self,
        user_profile,
        schemes,
        query="",
        top_k=10
    ):

        # Step 1: Prepare user context
        context = build_user_context(user_profile)

        profile = context["profile"]

        # Step 2: Detect life events
        detected_events = detect_life_events(
            text=query,
            user_profile=profile
        )

        event_names = [
            event["event"]
            for event in detected_events
        ]

        # Step 3: Generate scheme recommendations
        results = recommend_schemes(
            user_profile=profile,
            schemes=schemes,
            query=query,
            detected_events=event_names,
            top_k=top_k,
            include_needs_information=True
        )

        # Step 4: Add user context information
        results["detected_life_events"] = detected_events

        results["missing_profile_fields"] = (
            context["missing_profile_fields"]
        )

        return results


def generate_recommendations(
    user_profile,
    schemes,
    query="",
    top_k=10
):

    engine = RecommendationEngine()

    return engine.recommend(
        user_profile=user_profile,
        schemes=schemes,
        query=query,
        top_k=top_k
    )

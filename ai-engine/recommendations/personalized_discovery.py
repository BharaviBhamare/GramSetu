
"""
GramSetu - Personalized Scheme Discovery Module

Discovers government schemes based on user profile,
life events and personalized preferences.
"""

from typing import Any, Dict, List

from recommendations.recommendation_engine import (
    generate_recommendations
)


class PersonalizedDiscovery:

    def discover(
        self,
        user_profile: Dict[str, Any],
        schemes: List[Dict[str, Any]],
        query: str = "",
        top_k: int = 10
    ) -> Dict[str, Any]:

        if not isinstance(user_profile, dict):
            raise TypeError("User profile must be a dictionary.")

        if not isinstance(schemes, list):
            raise TypeError("Schemes must be provided as a list.")

        if top_k < 1:
            raise ValueError("top_k must be greater than zero.")

        results = generate_recommendations(
            user_profile=user_profile,
            schemes=schemes,
            query=query,
            top_k=top_k
        )

        results["discovery_type"] = "personalized"
        results["total_schemes_checked"] = len(schemes)

        return results


def discover_personalized_schemes(
    user_profile,
    schemes,
    query="",
    top_k=10
):

    discovery = PersonalizedDiscovery()

    return discovery.discover(
        user_profile=user_profile,
        schemes=schemes,
        query=query,
        top_k=top_k
    )

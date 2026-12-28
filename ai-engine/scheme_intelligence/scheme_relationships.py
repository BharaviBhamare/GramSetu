
"""
GramSetu - Scheme Relationship Engine
"""

ALLOWED_RELATION_TYPES = {
    "related",
    "complementary",
    "dependent",
    "alternative",
    "successor"
}


def build_relationship_graph(schemes):

    graph = {}

    for scheme in schemes:

        scheme_id = (
            scheme.get("scheme_id")
            or scheme.get("id")
        )

        if not scheme_id:
            continue

        graph[str(scheme_id)] = []

        relationships = scheme.get("relationships", [])

        for relation in relationships:

            if isinstance(relation, str):

                target_id = relation
                relation_type = "related"

            elif isinstance(relation, dict):

                target_id = (
                    relation.get("scheme_id")
                    or relation.get("target_scheme_id")
                )

                relation_type = relation.get(
                    "type", "related"
                )

            else:
                continue

            if target_id:

                if relation_type not in ALLOWED_RELATION_TYPES:
                    relation_type = "related"

                graph[str(scheme_id)].append({

                    "scheme_id": str(target_id),

                    "type": relation_type

                })

    return graph


def find_related_schemes(
    scheme_id,
    schemes,
    relation_types=None
):

    schemes = list(schemes)

    scheme_map = {
        str(scheme.get("scheme_id") or scheme.get("id")): scheme
        for scheme in schemes
        if scheme.get("scheme_id") or scheme.get("id")
    }

    source = scheme_map.get(str(scheme_id))

    if not source:
        return []

    allowed_types = (
        set(relation_types)
        if relation_types
        else ALLOWED_RELATION_TYPES
    )

    results = []

    for relation in source.get("relationships", []):

        if isinstance(relation, str):

            target_id = relation
            relation_type = "related"

        elif isinstance(relation, dict):

            target_id = (
                relation.get("scheme_id")
                or relation.get("target_scheme_id")
            )

            relation_type = relation.get("type", "related")

        else:
            continue

        target = scheme_map.get(str(target_id))

        if target and relation_type in allowed_types:

            results.append({

                "scheme_id": target.get("scheme_id") or target.get("id"),

                "name": target.get("name"),

                "relationship_type": relation_type,

                "description": target.get("description", ""),

                "official_source": target.get("official_source")

            })

    return results


def get_related_schemes(
    scheme_id,
    schemes,
    relation_types=None
):

    return find_related_schemes(
        scheme_id,
        schemes,
        relation_types
    )

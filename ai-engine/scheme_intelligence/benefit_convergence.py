
"""
GramSetu - Benefit Convergence Engine
"""

from collections import defaultdict


def analyze_benefit_convergence(schemes):

    benefit_groups = defaultdict(list)

    schemes = list(schemes)

    for scheme in schemes:

        scheme_id = scheme.get("scheme_id")
        scheme_name = scheme.get("name")

        benefits = scheme.get("benefits", [])

        if not isinstance(benefits, list):
            benefits = [benefits]

        for benefit in benefits:

            if isinstance(benefit, dict):

                benefit_type = (
                    benefit.get("benefit_type")
                    or benefit.get("category")
                    or "unspecified"
                )

                benefit_details = benefit

            else:

                benefit_type = str(benefit)

                benefit_details = {
                    "description": str(benefit)
                }

            benefit_groups[str(benefit_type).casefold()].append({

                "scheme_id": scheme_id,

                "scheme_name": scheme_name,

                "benefit": benefit_details

            })

    overlaps = []

    for benefit_type, entries in benefit_groups.items():

        unique_schemes = {
            entry["scheme_id"]
            for entry in entries
        }

        if len(unique_schemes) > 1:

            overlaps.append({

                "benefit_type": benefit_type,

                "schemes": entries,

                "scheme_count": len(unique_schemes),

                "verification_required": True,

                "note": (
                    "Similar benefit areas detected. "
                    "Verify official scheme rules before "
                    "combining benefits."
                )

            })

    return {

        "total_schemes_analyzed": len(schemes),

        "overlapping_benefit_groups": overlaps,

        "has_possible_overlap": bool(overlaps)

    }


def find_converging_benefits(schemes):

    return analyze_benefit_convergence(schemes)

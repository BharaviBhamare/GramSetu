
from recommendations.recommendation_engine import RecommendationEngine

# USER PROFILE
user_profile = {
    "age": 20,
    "annual_income": 500000,
    "state": "Maharashtra",
    "gender": "female",
    "occupation": "student",
    "is_student": True,
    "interests": ["education"]
}

# SCHEME DATA
schemes = [
    {
        "scheme_id": "TEST001",
        "name": "Student Education Support",
        "description": "Financial support for education and students",

        "is_active": True,

        "states": ["Maharashtra"],

        "categories": ["education", "student"],

        "keywords": ["scholarship", "education", "student"],

        "life_events": ["education"],

        "eligibility": {
            "age_min": 16,
            "age_max": 25,
            "annual_income_max": 250000,
            "state": ["Maharashtra"],
            "is_student": True
        },

        "benefits": [
            {
                "benefit_type": "education",
                "description": "Education assistance"
            }
        ],

        "documents": [
            "Income Certificate",
            "Student ID"
        ],

        "official_source": "https://example.gov.in",

        "application_url": "https://example.gov.in/apply",

        "restrictions": {},

        "relationships": []
    }
]

# INITIALIZE RECOMMENDATION ENGINE
engine = RecommendationEngine()

# GENERATE RECOMMENDATIONS
result = engine.recommend(
    user_profile=user_profile,
    schemes=schemes,
    query="I need education scholarship",
    top_k=5
)

# DISPLAY RESULTS
print("\n===================================")
print("       GRAMSETU RECOMMENDATIONS")
print("===================================")

# ELIGIBLE SCHEMES
print("\n--- ELIGIBLE SCHEMES ---")

for scheme in result.get("eligible_recommendations", []):
    print("\nScheme:", scheme["name"])
    print("Status:", scheme["eligibility_status"])
    print("Score:", scheme["relevance_score"])

if not result.get("eligible_recommendations"):
    print("No eligible schemes found.")

# PENDING SCHEMES
print("\n--- PENDING SCHEMES ---")

for scheme in result.get("needs_more_information", []):
    print("\nScheme:", scheme["name"])
    print("Status:", scheme["eligibility_status"])
    print("Missing fields:", scheme.get("missing_fields", []))

if not result.get("needs_more_information"):
    print("No pending schemes found.")

# INELIGIBLE SCHEMES
print("\n--- INELIGIBLE SCHEMES ---")

for scheme in result.get("ineligible_recommendations", []):
    print("\nScheme:", scheme["name"])
    print("Status:", scheme["eligibility_status"])
    print("Reasons:", scheme.get("failed_rules", []))

if not result.get("ineligible_recommendations"):
    print("No ineligible schemes returned by the engine.")

# SUMMARY
print("\n===================================")
print("           SUMMARY")
print("===================================")

print("Total eligible:", result.get("total_eligible", 0))
print("Total pending:", result.get("total_pending", 0))
print("Total ineligible:", result.get("total_ineligible", 0))

print("\nDetected life events:",
      result.get("detected_life_events", []))

print("\nMissing profile fields:",
      result.get("missing_profile_fields", []))

print("\nMessage:", result.get("message", ""))

print("\n===================================")


"""
GramSetu - Life Event Detection
English, Hindi and Marathi keyword detection
"""

EVENT_KEYWORDS = {

    "pregnancy": [
        "pregnant", "pregnancy", "गर्भवती",
        "गर्भधारणा", "प्रेग्नेंट"
    ],

    "childbirth": [
        "newborn", "new baby", "delivery",
        "बच्चा हुआ", "नवजात", "प्रसूती"
    ],

    "marriage": [
        "marriage", "married", "wedding",
        "शादी", "विवाह", "लग्न"
    ],

    "education": [
        "student", "school", "college",
        "admission", "शिक्षण", "विद्यार्थी",
        "कॉलेज", "शाळा"
    ],

    "employment": [
        "job", "employment", "नोकरी",
        "रोजगार", "काम"
    ],

    "unemployment": [
        "unemployed", "jobless",
        "बेरोजगार", "नोकरी नाही"
    ],

    "agriculture": [
        "farmer", "farming", "किसान",
        "शेतकरी", "शेती", "पीक"
    ],

    "disability": [
        "disability", "disabled",
        "दिव्यांग", "अपंगत्व"
    ],

    "old_age": [
        "senior citizen", "retired",
        "वृद्ध", "ज्येष्ठ नागरिक", "पेन्शन"
    ],

    "housing": [
        "house", "home construction",
        "घर", "घरकुल", "मकान"
    ]
}


def detect_life_events(text="", user_profile=None):

    text = str(text or "").casefold()

    if user_profile:
        text += " " + " ".join(
            str(value)
            for value in user_profile.values()
            if value is not None
        ).casefold()

    detected_events = []

    for event, keywords in EVENT_KEYWORDS.items():

        matched_keywords = [
            keyword for keyword in keywords
            if keyword.casefold() in text
        ]

        if matched_keywords:

            confidence = min(
                0.95,
                0.55 + 0.15 * (len(matched_keywords) - 1)
            )

            detected_events.append({
                "event": event,
                "confidence": round(confidence, 2),
                "matched_keywords": matched_keywords
            })

    detected_events.sort(
        key=lambda item: item["confidence"],
        reverse=True
    )

    return detected_events


def detect_life_event(text="", user_profile=None):

    events = detect_life_events(text, user_profile)

    return events[0] if events else None

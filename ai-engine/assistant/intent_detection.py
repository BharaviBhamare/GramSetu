
"""
GramSetu AI Engine
Module: Intent and Language Detection
File: intent_detection.py

Supported:
Marathi, Hindi, English,
Marathi-English, Hindi-English
"""

import re
import unicodedata
from typing import Dict, Any


# ==========================================
# 1. LANGUAGE KEYWORDS
# ==========================================

MARATHI_WORDS = {
    "मला", "आहे", "कसे", "कशी", "काय", "तुम्ही",
    "माझे", "माझा", "माझी", "करा", "सांगा",
    "पाहिजे", "हवे", "हवी", "नाही", "कुठे",
    "कधी", "म्हणजे", "आणि", "शेतकरी", "शेती",
    "माहिती", "मिळेल", "साठी", "योजना", "आज",
    "माझ्या", "तुमच्या", "कृपया", "सांगाल",
    "पिकांची", "पिकांना", "पिकावर", "पिकांसाठी",
    "लागवड", "बियाणे", "खत", "खते", "फवारणी",
    "सिंचन", "जमीन", "माती", "पाऊस", "भाव",
    "कापूस", "सोयाबीन", "गहू", "टोमॅटो",
    "कांदा", "ऊस", "कीड", "रोग"
}

HINDI_WORDS = {
    "मुझे", "है", "कैसे", "कैसी", "क्या", "आप",
    "मेरा", "मेरी", "करो", "बताइए", "चाहिए",
    "नहीं", "कहाँ", "कब", "और", "किसान",
    "खेती", "जानकारी", "मिलेगी", "आज", "मदद",
    "आपका", "आपकी", "बताओ", "कृपया",
    "फसल", "कृषि", "खाद", "बीज", "सिंचाई",
    "बताएं", "बताइये", "कीटनाशक", "मिट्टी"
}


# ==========================================
# 2. INTENT KEYWORDS
# ==========================================

INTENT_KEYWORDS = {

    "greeting": [
        "hello", "hey", "hi", "good morning",
        "good evening", "नमस्कार", "नमस्ते",
        "हॅलो", "हाय"
    ],

    "help": [
        "help", "support", "assist me",
        "मदत करा", "मदत हवी", "सहाय्य",
        "मदद करो", "मदद चाहिए"
    ],

    "search": [
        "search", "find", "look for",
        "शोधा", "शोधून द्या", "खोजो", "ढूंढो"
    ],

    "thanks": [
        "thank you", "thanks",
        "धन्यवाद", "आभारी आहे", "शुक्रिया"
    ],

    "goodbye": [
        "goodbye", "bye", "see you",
        "पुन्हा भेटू", "निरोप", "अलविदा"
    ],

    "weather": [
        "weather", "temperature", "rain",
        "forecast", "हवामान", "पाऊस",
        "तापमान", "बारिश", "मौसम"
    ],

    "agriculture": [

        # English
        "farming", "agriculture", "crop",
        "farmer", "cultivation", "fertilizer",
        "seeds", "irrigation", "pesticide",
        "soil", "harvesting",

        # Marathi
        "शेती", "शेतकरी", "शेत", "पीक",
        "पिके", "पिकांची", "पिकांना",
        "पिकावर", "पिकांसाठी", "कृषी",
        "खत", "खते", "सेंद्रिय खत",
        "बियाणे", "बी-बियाणे", "लागवड",
        "फवारणी", "कीड", "रोग", "सिंचन",
        "माती", "जमीन", "कापूस",
        "सोयाबीन", "गहू", "तांदूळ",
        "टोमॅटो", "कांदा", "ऊस",
        "शेतीविषयक", "पीक संरक्षण",

        # Hindi
        "खेती", "किसान", "कृषि", "फसल",
        "फसलों", "फसलें", "खेत",
        "खाद", "उर्वरक", "बीज",
        "सिंचाई", "कीटनाशक", "मिट्टी",
        "जमीन", "बुवाई", "कटाई",
        "धान", "गेहूं", "कपास",
        "सोयाबीन", "टमाटर", "प्याज",
        "गन्ना", "फसल संरक्षण"
    ],

    "government_scheme": [
        "government scheme",
        "government schemes",
        "scheme", "schemes",
        "yojana", "pm kisan",
        "सरकारी योजना",
        "शासकीय योजना",
        "योजना",
        "सरकारी स्कीम",
        "शासकीय स्कीम",
        "पीएम किसान",
        "किसान योजना",
        "शेतकरी योजना",
        "अनुदान",
        "सरकारी मदत"
    ]
}


# ==========================================
# 3. NORMALIZE TEXT
# ==========================================

def normalize_text(text: str) -> str:

    text = unicodedata.normalize("NFC", text)

    return re.sub(
        r"\s+",
        " ",
        text.strip().lower()
    )


# ==========================================
# 4. KEYWORD MATCHING
# ==========================================

def keyword_matches(keyword, message):

    keyword = normalize_text(keyword)

    if re.search(r"[\u0900-\u097F]", keyword):
        return keyword in message

    pattern = (
        r"(?<![a-z0-9_])"
        + re.escape(keyword)
        + r"(?![a-z0-9_])"
    )

    return bool(re.search(pattern, message))


# ==========================================
# 5. LANGUAGE DETECTION
# ==========================================

def detect_language(user_message: str) -> Dict[str, Any]:

    if not isinstance(user_message, str):
        raise TypeError("user_message must be a string.")

    message = normalize_text(user_message)

    if not message:
        return {
            "language": "und",
            "language_name": "Undetermined",
            "confidence": 0.0
        }

    english_words = re.findall(r"[a-z]+", message)

    devanagari_words = re.findall(
        r"[\u0900-\u097F]+", message
    )

    marathi_score = sum(
        word in MARATHI_WORDS
        for word in devanagari_words
    )

    hindi_score = sum(
        word in HINDI_WORDS
        for word in devanagari_words
    )

    has_english = bool(english_words)
    has_devanagari = bool(devanagari_words)

    if has_english and not has_devanagari:
        return {
            "language": "en",
            "language_name": "English",
            "confidence": 0.95
        }

    if has_devanagari and not has_english:

        if marathi_score > hindi_score:
            return {
                "language": "mr",
                "language_name": "Marathi",
                "confidence": 0.90
            }

        if hindi_score > marathi_score:
            return {
                "language": "hi",
                "language_name": "Hindi",
                "confidence": 0.90
            }

        return {
            "language": "und",
            "language_name": "Undetermined",
            "confidence": 0.0
        }

    if has_english and has_devanagari:

        if marathi_score > hindi_score:
            return {
                "language": "mr-en",
                "language_name": "Marathi-English",
                "confidence": 0.85
            }

        if hindi_score > marathi_score:
            return {
                "language": "hi-en",
                "language_name": "Hindi-English",
                "confidence": 0.85
            }

        return {
            "language": "mixed-und",
            "language_name": "Undetermined Mixed Language",
            "confidence": 0.0
        }

    return {
        "language": "und",
        "language_name": "Undetermined",
        "confidence": 0.0
    }


# ==========================================
# 6. INTENT DETECTION
# ==========================================

def detect_intent(user_message: str) -> Dict[str, Any]:

    if not isinstance(user_message, str):
        raise TypeError("user_message must be a string.")

    message = normalize_text(user_message)

    if not message:
        return {
            "success": False,
            "intent": "unknown",
            "confidence": 0.0,
            "matched_keywords": []
        }

    matched_intents = {}

    for intent, keywords in INTENT_KEYWORDS.items():

        matched = [
            keyword
            for keyword in keywords
            if keyword_matches(keyword, message)
        ]

        if matched:
            matched_intents[intent] = matched

    if not matched_intents:
        return {
            "success": True,
            "intent": "general_query",
            "confidence": 0.50,
            "matched_keywords": []
        }

    # Government scheme takes priority over general agriculture
    if "government_scheme" in matched_intents:
        selected_intent = "government_scheme"

    # Select agriculture when agriculture keywords are present
    elif "agriculture" in matched_intents:
        selected_intent = "agriculture"

    else:
        selected_intent = next(iter(matched_intents))

    return {
        "success": True,
        "intent": selected_intent,
        "confidence": 0.90,
        "matched_keywords": matched_intents[selected_intent]
    }


# ==========================================
# 7. COMBINED MESSAGE ANALYSIS
# ==========================================

def analyze_message(user_message: str) -> Dict[str, Any]:

    if not isinstance(user_message, str):
        raise TypeError("user_message must be a string.")

    if not normalize_text(user_message):
        return {
            "success": False,
            "error": "Empty user message."
        }

    language = detect_language(user_message)
    intent = detect_intent(user_message)

    return {
        "success": True,
        "original_message": user_message,
        "language": language["language"],
        "language_name": language["language_name"],
        "language_confidence": language["confidence"],
        "intent": intent["intent"],
        "intent_confidence": intent["confidence"],
        "matched_keywords": intent["matched_keywords"]
    }


# ==========================================
# 8. TESTING
# ==========================================

if __name__ == "__main__":

    import json

    test_messages = [
        "Hello GramSetu",
        "मला शेतीची माहिती पाहिजे",
        "मुझे खेती के बारे में जानकारी चाहिए",
        "मुझे फसल की जानकारी चाहिए",
        "Tell me about agriculture",
        "आज पाऊस पडेल का?",
        "मला सरकारी योजना सांगा",
        "मुझे किसान योजना बताइए",
        "मदत करा",
        "Thank you",
        "पुन्हा भेटू",
        "आजचा दिवस कसा आहे?"
    ]

    print("\n====================================")
    print("GRAMSETU AI - INTENT DETECTION TEST")
    print("====================================\n")

    for message in test_messages:

        result = analyze_message(message)

        print("USER:", message)

        print(json.dumps(
            result,
            ensure_ascii=False,
            indent=4
        ))

        print("-" * 45)

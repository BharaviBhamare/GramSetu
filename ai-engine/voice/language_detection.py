
from langdetect import detect, detect_langs, DetectorFactory
from langdetect.lang_detect_exception import LangDetectException

DetectorFactory.seed = 0


def detect_language(text):

    if not isinstance(text, str) or not text.strip():
        return {
            "success": False,
            "language": "unknown",
            "language_name": "Unknown",
            "confidence": 0.0,
            "message": "Input text is empty."
        }

    try:
        predictions = detect_langs(text)
        detected = predictions[0]

        language = detected.lang
        confidence = round(detected.prob, 2)

        language_names = {
            "mr": "Marathi",
            "hi": "Hindi",
            "en": "English"
        }

        if language not in language_names:
            return {
                "success": False,
                "language": "unknown",
                "language_name": "Unknown",
                "confidence": confidence,
                "message": "Unsupported language."
            }

        return {
            "success": True,
            "language": language,
            "language_name": language_names[language],
            "confidence": confidence,
            "message": "Language detected successfully."
        }

    except LangDetectException:
        return {
            "success": False,
            "language": "unknown",
            "language_name": "Unknown",
            "confidence": 0.0,
            "message": "Language could not be detected."
        }


if __name__ == "__main__":

    test_cases = [
        "मला शेतीची माहिती पाहिजे",
        "मुझे खेती की जानकारी चाहिए",
        "Hello, how are you?"
    ]

    print("\n====================================")
    print("GRAMSETU AI - LANGUAGE DETECTION")
    print("====================================")

    for i, text in enumerate(test_cases, 1):

        result = detect_language(text)

        print(f"\nTEST CASE {i}")
        print("------------------------------------")
        print("INPUT:", text)
        print("SUCCESS:", result["success"])
        print("LANGUAGE:", result["language"])
        print("LANGUAGE NAME:", result["language_name"])
        print("CONFIDENCE:", result["confidence"])
        print("MESSAGE:", result["message"])

    print("\n====================================")
    print("TEST COMPLETED")
    print("====================================")

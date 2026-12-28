
class TranslationManager:

    SUPPORTED_LANGUAGES = {
        "mr": "Marathi",
        "hi": "Hindi",
        "en": "English"
    }

    def process_text(self, text, source_language):

        if not isinstance(text, str) or not text.strip():
            return {
                "success": False,
                "original_text": text,
                "processed_text": None,
                "source_language": source_language,
                "response_language": None,
                "translation_required": False,
                "message": "Input text is empty."
            }

        if source_language not in self.SUPPORTED_LANGUAGES:
            return {
                "success": False,
                "original_text": text,
                "processed_text": None,
                "source_language": source_language,
                "response_language": None,
                "translation_required": False,
                "message": "Unsupported language."
            }

        language_name = self.SUPPORTED_LANGUAGES[source_language]

        return {
            "success": True,
            "original_text": text,
            "processed_text": text,
            "source_language": source_language,
            "response_language": source_language,
            "response_language_name": language_name,
            "translation_required": False,
            "message": "Original language preserved successfully."
        }


translation_manager = TranslationManager()


def process_text(text, source_language):

    return translation_manager.process_text(
        text,
        source_language
    )


# TESTING

if __name__ == "__main__":

    test_cases = [
        {
            "text": "मला शेतीची माहिती पाहिजे",
            "language": "mr"
        },
        {
            "text": "मुझे खेती की जानकारी चाहिए",
            "language": "hi"
        },
        {
            "text": "I need information about farming",
            "language": "en"
        }
    ]

    print("\n====================================")
    print("GRAMSETU AI - LANGUAGE PROCESSING TEST")
    print("====================================")

    for index, test in enumerate(test_cases, 1):

        result = process_text(
            test["text"],
            test["language"]
        )

        print(f"\nTEST CASE {index}")
        print("------------------------------------")

        print("ORIGINAL TEXT:", result["original_text"])
        print("PROCESSED TEXT:", result["processed_text"])
        print("SOURCE LANGUAGE:", result["source_language"])
        print("RESPONSE LANGUAGE:", result["response_language"])
        print("SUCCESS:", result["success"])
        print("TRANSLATION REQUIRED:", result["translation_required"])
        print("MESSAGE:", result["message"])

    print("\n====================================")
    print("LANGUAGE PROCESSING TEST COMPLETED")
    print("====================================")

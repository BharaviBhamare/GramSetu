
"""
=========================================
GRAMSETU AI - VOICE OUTPUT HANDLER
=========================================
Features:
1. Assistant response handling
2. Automatic language detection
3. Marathi, Hindi and English support
4. Text-to-Speech integration
5. MP3 audio generation
6. Optional audio playback
7. Custom output filenames
8. Error handling
9. Multiple testing examples
"""

from pathlib import Path

# Support package imports and direct execution
try:
    from .text_to_speech import generate_speech
    from .language_detection import detect_language

except ImportError:
    from text_to_speech import generate_speech
    from language_detection import detect_language


class VoiceOutputHandler:

    def __init__(self):

        self.supported_languages = {
            "mr": "Marathi",
            "hi": "Hindi",
            "en": "English"
        }

        print("GramSetu AI Voice Output Handler Initialized")

    # --------------------------------------
    # VALIDATE RESPONSE
    # --------------------------------------

    def validate_response(self, response):

        if not isinstance(response, str):
            return False, "Response must be a string."

        if not response.strip():
            return False, "Response cannot be empty."

        return True, "Response validated successfully."

    # --------------------------------------
    # EXTRACT ASSISTANT RESPONSE
    # --------------------------------------

    def extract_response(self, assistant_response):

        if isinstance(assistant_response, dict):

            if not assistant_response.get("success", False):

                raise ValueError(
                    "Assistant response was unsuccessful."
                )

            text = assistant_response.get("response")

            language = assistant_response.get("language")

        elif isinstance(assistant_response, str):

            text = assistant_response
            language = None

        else:

            raise ValueError(
                "Invalid assistant response format."
            )

        valid, message = self.validate_response(text)

        if not valid:
            raise ValueError(message)

        return text.strip(), language

    # --------------------------------------
    # DETECT RESPONSE LANGUAGE
    # --------------------------------------

    def identify_language(self, text, language=None):

        # Prefer language supplied by Assistant

        if language:

            language = str(language).lower().strip()

            if language in self.supported_languages:

                return {
                    "success": True,
                    "language": language,
                    "language_name": self.supported_languages[language],
                    "message": "Language received from Assistant."
                }

        # Automatic language detection fallback

        result = detect_language(text)

        if not result.get("success", False):

            raise ValueError(
                result.get(
                    "message",
                    "Language detection failed."
                )
            )

        detected_language = result.get("language")

        if detected_language not in self.supported_languages:

            raise ValueError("Unsupported response language.")

        return {
            "success": True,
            "language": detected_language,
            "language_name": self.supported_languages[
                detected_language
            ],
            "confidence": result.get("confidence"),
            "message": "Language detected successfully."
        }

    # --------------------------------------
    # GENERATE VOICE OUTPUT
    # --------------------------------------

    def generate_voice(
        self,
        assistant_response,
        language=None,
        output_file=None,
        play_audio=False
    ):

        try:

            # STEP 1: Extract Assistant Response

            response_text, response_language = (
                self.extract_response(assistant_response)
            )

            # STEP 2: Select Language

            selected_language = language or response_language

            language_result = self.identify_language(
                response_text,
                selected_language
            )

            final_language = language_result["language"]

            # STEP 3: Generate Speech

            tts_result = generate_speech(
                text=response_text,
                language=final_language,
                output_file=output_file,
                play_audio=play_audio
            )

            if not tts_result.get("success", False):

                raise RuntimeError(
                    tts_result.get(
                        "error",
                        "Text-to-Speech generation failed."
                    )
                )

            # STEP 4: Return Final Output

            return {

                "success": True,

                "response_text": response_text,

                "language": final_language,

                "language_name": language_result["language_name"],

                "audio_file": tts_result.get("audio_file"),

                "voice_generated": True,

                "message": "Voice output generated successfully."

            }

        except Exception as error:

            return {

                "success": False,

                "response_text": None,

                "language": "unknown",

                "audio_file": None,

                "voice_generated": False,

                "error": str(error)

            }


# =========================================
# MODULE INSTANCE
# =========================================

voice_output_handler = VoiceOutputHandler()


# =========================================
# PUBLIC FUNCTION
# =========================================

def process_voice_output(
    assistant_response,
    language=None,
    output_file=None,
    play_audio=False
):

    return voice_output_handler.generate_voice(
        assistant_response=assistant_response,
        language=language,
        output_file=output_file,
        play_audio=play_audio
    )


# =========================================
# TESTING
# =========================================

if __name__ == "__main__":

    handler = VoiceOutputHandler()

    test_cases = [

        {
            "response": "Hello! Welcome to GramSetu AI.",
            "language": "en"
        },

        {
            "response": "नमस्कार! ग्रामसेतू एआय मध्ये आपले स्वागत आहे.",
            "language": "mr"
        },

        {
            "response": "नमस्ते! ग्रामसेतु एआई में आपका स्वागत है।",
            "language": "hi"
        },

        {
            "response": "शेतीसाठी योग्य खत आणि पाणी व्यवस्थापन महत्त्वाचे आहे.",
            "language": "mr"
        },

        {
            "response": "खेती में सही खाद और सिंचाई बहुत जरूरी है।",
            "language": "hi"
        },

        {
            "response": "Proper irrigation is important for agriculture.",
            "language": "en"
        }

    ]

    print("\n======================================")
    print("GRAMSETU AI - VOICE OUTPUT HANDLER TEST")
    print("======================================")

    for index, test in enumerate(test_cases, start=1):

        print(f"\nTEST CASE {index}")
        print("-" * 40)

        assistant_response = {
            "success": True,
            "response": test["response"],
            "language": test["language"]
        }

        result = handler.generate_voice(
            assistant_response=assistant_response
        )

        print("TEXT:", test["response"])
        print("LANGUAGE:", test["language"])
        print("SUCCESS:", result["success"])

        if result["success"]:

            print("AUDIO FILE:", result["audio_file"])
            print("VOICE GENERATED:", result["voice_generated"])
            print("MESSAGE:", result["message"])

        else:

            print("ERROR:", result["error"])

    # TEST 7: Invalid response

    print("\nTEST CASE 7: INVALID RESPONSE")
    print("-" * 40)

    result = handler.generate_voice("")

    print("SUCCESS:", result["success"])
    print("ERROR:", result.get("error"))

    print("\n======================================")
    print("VOICE OUTPUT HANDLER TEST COMPLETED")
    print("======================================")

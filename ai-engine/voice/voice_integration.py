
"""
=========================================
GRAMSETU AI - VOICE INTEGRATION
=========================================
Features:
1. Voice Input Integration
2. Speech-to-Text
3. Language Detection
4. Assistant Orchestrator Integration
5. AI Response Processing
6. Text-to-Speech
7. Marathi, Hindi and English Support
8. Audio File Processing
9. Error Handling
"""

from pathlib import Path
import sys

# -----------------------------------------
# PROJECT PATH CONFIGURATION
# -----------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# -----------------------------------------
# MODULE IMPORTS
# -----------------------------------------

try:
    from voice.voice_input_handler import process_voice_input
    from voice.voice_output_handler import process_voice_output

    from assistant.assistant_orchestrator import (
        process_user_request
    )

except ImportError as error:
    raise ImportError(
        f"Voice integration imports failed: {error}"
    )


# =========================================
# VOICE INTEGRATION CLASS
# =========================================

class VoiceIntegration:

    def __init__(self):

        self.is_initialized = True

        print("GramSetu AI Voice Integration Initialized")

    # -------------------------------------
    # PROCESS VOICE REQUEST
    # -------------------------------------

    def process_voice_request(
        self,
        audio_data,
        user_id,
        output_file=None,
        play_audio=False
    ):

        try:

            # STEP 1: Validate User ID

            if not isinstance(user_id, str) or not user_id.strip():
                raise ValueError("Valid user_id is required.")

            # STEP 2: Process Voice Input

            voice_input = process_voice_input(audio_data)

            if not voice_input.get("success"):

                raise RuntimeError(
                    voice_input.get(
                        "error",
                        "Voice input processing failed."
                    )
                )

            user_query = voice_input.get("processed_text")

            language = voice_input.get("language")

            if not user_query:
                raise ValueError("No user query detected.")

            # STEP 3: Send Query to Assistant

            assistant_result = process_user_request(
                user_id,
                user_query
            )

            if not assistant_result.get("success"):

                raise RuntimeError(
                    assistant_result.get(
                        "error",
                        "Assistant processing failed."
                    )
                )

            # STEP 4: Extract AI Response

            ai_response = assistant_result.get("ai_response")

            if not isinstance(ai_response, str) or not ai_response.strip():

                raise RuntimeError(
                    "Assistant returned an empty or invalid response."
                )

            response_language = (
                assistant_result.get("language") or language
            )

            # STEP 5: Prepare Response for Voice Output

            voice_response = {
                "success": True,
                "response": ai_response,
                "language": response_language
            }

            # STEP 6: Generate Voice Output

            voice_output = process_voice_output(
                assistant_response=voice_response,
                language=response_language,
                output_file=output_file,
                play_audio=play_audio
            )

            if not voice_output.get("success"):

                raise RuntimeError(
                    voice_output.get(
                        "error",
                        "Voice output generation failed."
                    )
                )

            # STEP 7: Return Final Result

            return {
                "success": True,

                "user_id": user_id,

                "user_query": user_query,

                "input_language": language,

                "ai_response": ai_response,

                "response_language": voice_output.get("language"),

                "audio_file": voice_output.get("audio_file"),

                "voice_generated": True,

                "message": "Voice request processed successfully."
            }

        except Exception as error:

            return {
                "success": False,
                "user_id": user_id,
                "user_query": None,
                "ai_response": None,
                "audio_file": None,
                "voice_generated": False,
                "error": str(error)
            }

    # -------------------------------------
    # PROCESS VOICE FILE
    # -------------------------------------

    def process_voice_file(
        self,
        audio_path,
        user_id,
        output_file=None,
        play_audio=False
    ):

        try:

            path = Path(audio_path)

            if not path.exists() or not path.is_file():

                raise FileNotFoundError(
                    "Audio file does not exist."
                )

            with open(path, "rb") as audio_file:

                audio_data = audio_file.read()

            result = self.process_voice_request(
                audio_data=audio_data,
                user_id=user_id,
                output_file=output_file,
                play_audio=play_audio
            )

            result["audio_input_file"] = str(path)

            return result

        except Exception as error:

            return {
                "success": False,
                "error": str(error),
                "voice_generated": False
            }

    # -------------------------------------
    # SYSTEM STATUS
    # -------------------------------------

    def get_status(self):

        return {
            "success": True,
            "module": "Voice Integration",
            "status": "active",
            "supported_languages": [
                "Marathi",
                "Hindi",
                "English"
            ],
            "input_handler": "connected",
            "assistant_orchestrator": "connected",
            "output_handler": "connected"
        }


# =========================================
# GLOBAL INSTANCE
# =========================================

voice_integration = VoiceIntegration()


# =========================================
# PUBLIC FUNCTIONS
# =========================================

def process_voice_request(
    audio_data,
    user_id,
    output_file=None,
    play_audio=False
):

    return voice_integration.process_voice_request(
        audio_data,
        user_id,
        output_file,
        play_audio
    )


def process_voice_file(
    audio_path,
    user_id,
    output_file=None,
    play_audio=False
):

    return voice_integration.process_voice_file(
        audio_path,
        user_id,
        output_file,
        play_audio
    )


def get_voice_integration_status():

    return voice_integration.get_status()


# =========================================
# TESTING
# =========================================

if __name__ == "__main__":

    print("\n======================================")
    print("GRAMSETU AI - VOICE INTEGRATION TEST")
    print("======================================")

    print("\nSYSTEM STATUS")

    print(get_voice_integration_status())

    print("\nTEST CASE 1: EMPTY AUDIO")

    result = process_voice_request(
        audio_data=b"",
        user_id="user_001"
    )

    print("SUCCESS:", result["success"])
    print("ERROR:", result.get("error"))



    # =========================================
    # MULTILINGUAL VOICE INTEGRATION TEST
    # =========================================

    test_files = [
        ("Marathi", "sample_marathi.wav", "user_mr"),
        ("Hindi", "sample_hindi.wav", "user_hi"),
        ("English", "sample_english.wav", "user_en")
    ]

    for language_name, filename, user_id in test_files:

        print(f"\nTESTING {language_name} VOICE")
        print("-" * 40)

        audio_path = (
            Path(__file__).parent / "samples" / filename
        )

        if not audio_path.exists():
            print("SKIPPED: Audio file not found.")
            continue

        result = process_voice_file(
            audio_path=audio_path,
            user_id=user_id,
            play_audio=False
        )

        print("SUCCESS:", result.get("success"))
        print("USER QUERY:", result.get("user_query"))
        print("INPUT LANGUAGE:", result.get("input_language"))
        print("AI RESPONSE:", result.get("ai_response"))
        print("RESPONSE LANGUAGE:", result.get("response_language"))
        print("VOICE GENERATED:", result.get("voice_generated"))
        print("AUDIO FILE:", result.get("audio_file"))
        print("ERROR:", result.get("error"))

        if result.get("success"):
            print("INTEGRATION TEST: PASSED")
        else:
            print("INTEGRATION TEST: FAILED")

    print("\n======================================")
    print("VOICE INTEGRATION TEST COMPLETED")
    print("======================================")

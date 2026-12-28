
"""
=========================================
GRAMSETU AI - VOICE INPUT HANDLER
=========================================
Features:
1. Audio file input handling
2. Speech-to-Text integration
3. Automatic language detection
4. Marathi, Hindi and English support
5. Whisper language confidence
6. Text language verification
7. Assistant-ready structured output
8. Error handling
9. Multiple testing examples
"""

from pathlib import Path

# Support package imports and direct execution
try:
    from .speech_to_text import transcribe_audio
    from .language_detection import detect_language

except ImportError:
    from speech_to_text import transcribe_audio
    from language_detection import detect_language


class VoiceInputHandler:

    def __init__(self):

        self.supported_languages = {
            "mr": "Marathi",
            "hi": "Hindi",
            "en": "English"
        }

        print("GramSetu AI Voice Input Handler Initialized")

    # --------------------------------------
    # AUDIO VALIDATION
    # --------------------------------------

    def validate_audio(self, audio_data):

        if not isinstance(audio_data, bytes):

            return False, "Audio input must be in bytes format."

        if not audio_data:

            return False, "Audio input is empty."

        return True, "Audio validated successfully."

    # --------------------------------------
    # SPEECH TO TEXT
    # --------------------------------------

    def speech_to_text(self, audio_data):

        result = transcribe_audio(audio_data)

        if not result.get("success", False):

            raise RuntimeError(
                result.get("message", "Speech recognition failed.")
            )

        text = result.get("text")

        if not text or not text.strip():

            raise RuntimeError("No speech detected in audio.")

        return result

    # --------------------------------------
    # LANGUAGE DETECTION
    # --------------------------------------

    def identify_language(self, text, stt_language):

        detection_result = detect_language(text)

        # Whisper language information
        whisper_language = None

        if isinstance(stt_language, dict):

            whisper_language = stt_language.get(
                "language_code"
            )

        # Prefer Whisper's audio-based detection.
        # Use text detection as a fallback.

        if whisper_language in self.supported_languages:

            selected_language = whisper_language

        elif detection_result.get("success"):

            selected_language = detection_result["language"]

        else:

            raise RuntimeError(
                "Unable to identify supported language."
            )


        return {
            "language": selected_language,

            "language_name": self.supported_languages[
                selected_language
            ],

            "confidence": (
                detection_result.get("confidence", 0.0)
            ),

            "whisper_confidence": (
                stt_language.get("language_probability", 0.0)
                if isinstance(stt_language, dict)
                else 0.0
            ),

            "text_detection": detection_result,

            "whisper_language": whisper_language
        }


    # --------------------------------------
    # PROCESS VOICE INPUT
    # --------------------------------------

    def process_audio(self, audio_data):

        try:

            # STEP 1: Validate Audio

            valid, message = self.validate_audio(
                audio_data
            )

            if not valid:

                raise ValueError(message)

            # STEP 2: Speech To Text

            stt_result = self.speech_to_text(
                audio_data
            )

            original_text = stt_result["text"]

            # STEP 3: Detect Language

            language_info = self.identify_language(
                original_text,
                stt_result.get("language")
            )

            # STEP 4: Prepare Assistant Input

            return {

                "success": True,

                "original_text": original_text,

                "processed_text": original_text,

                "language": language_info["language"],

                "language_name": language_info["language_name"],

                "language_confidence": language_info["confidence"],

                "whisper_language": language_info["whisper_language"],

                "duration": stt_result.get("duration"),

                "segments": stt_result.get("segments", []),

                "ready_for_assistant": True,

                "message": "Voice input processed successfully."

            }

        except Exception as error:

            return {

                "success": False,

                "original_text": None,

                "processed_text": None,

                "language": "unknown",

                "language_name": "Unknown",

                "ready_for_assistant": False,

                "error": str(error)

            }

    # --------------------------------------
    # PROCESS AUDIO FILE
    # --------------------------------------

    def process_audio_file(self, audio_path):

        try:

            path = Path(audio_path)

            if not path.exists():

                return {
                    "success": False,
                    "error": "Audio file does not exist.",
                    "ready_for_assistant": False
                }

            if not path.is_file():

                return {
                    "success": False,
                    "error": "Invalid audio file path.",
                    "ready_for_assistant": False
                }

            # Read audio as bytes

            with open(path, "rb") as audio_file:

                audio_data = audio_file.read()

            # Process audio

            result = self.process_audio(audio_data)

            result["audio_path"] = str(path)

            return result

        except Exception as error:

            return {
                "success": False,
                "error": str(error),
                "ready_for_assistant": False
            }


# =========================================
# MODULE INSTANCE
# =========================================

voice_input_handler = VoiceInputHandler()


# =========================================
# PUBLIC FUNCTIONS
# =========================================

def process_voice_input(audio_data):

    return voice_input_handler.process_audio(
        audio_data
    )


def process_voice_file(audio_path):

    return voice_input_handler.process_audio_file(
        audio_path
    )


# =========================================
# TESTING
# =========================================

if __name__ == "__main__":

    print("\n======================================")
    print("GRAMSETU AI - VOICE INPUT HANDLER TEST")
    print("======================================")

    handler = VoiceInputHandler()

    # TEST 1: Empty audio

    print("\nTEST CASE 1: EMPTY AUDIO")
    print("-" * 40)

    result = handler.process_audio(b"")

    print("SUCCESS:", result["success"])
    print("ERROR:", result.get("error"))

    # TEST 2: Invalid audio input

    print("\nTEST CASE 2: INVALID AUDIO INPUT")
    print("-" * 40)

    result = handler.process_audio("invalid_audio")

    print("SUCCESS:", result["success"])
    print("ERROR:", result.get("error"))

    # TEST 3: Missing audio file

    print("\nTEST CASE 3: MISSING AUDIO FILE")
    print("-" * 40)

    result = handler.process_audio_file(
        "sample_audio_not_found.wav"
    )

    print("SUCCESS:", result["success"])
    print("ERROR:", result.get("error"))


    # TEST 4: MULTI-LANGUAGE AUDIO FILES

    print("\nTEST CASE 4: MULTI-LANGUAGE AUDIO")
    print("-" * 40)

    sample_folder = Path(__file__).parent / "samples"

    sample_files = [
        "sample_english.wav",
        "sample_hindi.wav",
        "sample_marathi.wav"
    ]

    for filename in sample_files:

        audio_path = sample_folder / filename

        print(f"\nTESTING: {filename}")

        result = handler.process_audio_file(audio_path)

        print("SUCCESS:", result.get("success"))
        print("TEXT:", result.get("original_text"))
        print("LANGUAGE:", result.get("language"))
        print("LANGUAGE NAME:", result.get("language_name"))
        print("CONFIDENCE:", result.get("language_confidence"))
        print("READY FOR ASSISTANT:",
              result.get("ready_for_assistant"))
        print("ERROR:", result.get("error"))

    print("\n======================================")
    print("VOICE INPUT HANDLER TEST COMPLETED")
    print("======================================")

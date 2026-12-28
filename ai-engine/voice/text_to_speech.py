
"""
=========================================
GRAMSETU AI - TEXT TO SPEECH MODULE
=========================================
Features:
1. Marathi, Hindi and English voice output
2. Automatic language selection
3. Text to MP3 conversion
4. Audio file generation
5. Optional audio playback
6. Error handling
7. Multiple testing examples
"""

from gtts import gTTS
from pathlib import Path
from datetime import datetime
import os


class TextToSpeech:

    def __init__(self):

        self.supported_languages = {
            "mr": "mr",
            "hi": "hi",
            "en": "en"
        }

        self.output_directory = (
            Path(__file__).resolve().parent / "outputs"
        )

        self.output_directory.mkdir(
            parents=True,
            exist_ok=True
        )

        print("GramSetu AI Text-to-Speech Initialized")

    def generate_speech(
        self,
        text,
        language="en",
        output_file=None,
        play_audio=False
    ):

        try:

            # Validate input
            if not isinstance(text, str) or not text.strip():

                return {
                    "success": False,
                    "error": "Text cannot be empty.",
                    "audio_file": None
                }

            # Normalize language
            language = str(language).lower().strip()

            if language not in self.supported_languages:

                return {
                    "success": False,
                    "error": "Unsupported language.",
                    "audio_file": None
                }

            selected_language = (
                self.supported_languages[language]
            )

            # Generate filename
            if output_file is None:

                timestamp = datetime.now().strftime(
                    "%Y%m%d_%H%M%S_%f"
                )

                output_file = (
                    f"gramsetu_audio_{timestamp}.mp3"
                )

            # Ensure MP3 extension
            if not str(output_file).lower().endswith(".mp3"):
                output_file = f"{output_file}.mp3"

            output_path = (
                self.output_directory / output_file
            )

            # Generate speech
            tts = gTTS(
                text=text.strip(),
                lang=selected_language,
                slow=False
            )

            # Save audio
            tts.save(str(output_path))

            # Optional playback (Windows)
            if play_audio:

                if os.name == "nt":

                    os.startfile(str(output_path))

                else:

                    print(
                        "Audio generated. "
                        "Open the MP3 file to play it."
                    )

            return {
                "success": True,
                "original_text": text,
                "language": language,
                "audio_file": str(output_path),
                "message": "Speech generated successfully."
            }

        except Exception as error:

            return {
                "success": False,
                "original_text": text,
                "audio_file": None,
                "error": str(error)
            }


# Standalone function
def generate_speech(
    text,
    language="en",
    output_file=None,
    play_audio=False
):

    tts_engine = TextToSpeech()

    return tts_engine.generate_speech(
        text=text,
        language=language,
        output_file=output_file,
        play_audio=play_audio
    )


# =========================================
# TESTING
# =========================================

if __name__ == "__main__":

    tts = TextToSpeech()

    test_cases = [

        {
            "text": "Hello! Welcome to GramSetu AI.",
            "language": "en"
        },

        {
            "text": "नमस्कार! ग्रामसेतू एआय मध्ये आपले स्वागत आहे.",
            "language": "mr"
        },

        {
            "text": "नमस्ते! ग्रामसेतु एआई में आपका स्वागत है।",
            "language": "hi"
        },

        {
            "text": "मला शेतीविषयक माहिती पाहिजे.",
            "language": "mr"
        },

        {
            "text": "मुझे खेती के बारे में जानकारी चाहिए।",
            "language": "hi"
        },

        {
            "text": "I need information about agriculture.",
            "language": "en"
        }

    ]

    print("\n======================================")
    print("GRAMSETU AI - TTS MODULE TEST")
    print("======================================")

    for index, test in enumerate(test_cases, start=1):

        print(f"\nTEST CASE {index}")
        print("-" * 40)

        print("TEXT:", test["text"])
        print("LANGUAGE:", test["language"])

        result = tts.generate_speech(
            text=test["text"],
            language=test["language"]
        )

        print("SUCCESS:", result["success"])

        if result["success"]:

            print("AUDIO FILE:", result["audio_file"])
            print("MESSAGE:", result["message"])

        else:

            print("ERROR:", result["error"])

    print("\n======================================")
    print("TTS TESTING COMPLETED")
    print("======================================")

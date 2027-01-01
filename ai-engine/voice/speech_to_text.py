
"""
GramSetu AI - Speech To Text Module

Features:
1. Marathi, Hindi and English support
2. Automatic language detection
3. Whisper language confidence
4. Timestamp-based transcription
5. Audio validation and normalization
6. Error handling
"""

import os
import tempfile

from typing import Optional, Dict, Any

from faster_whisper import WhisperModel

# Support both direct execution and package imports
try:
    from .audio_processing import (
        AudioProcessor,
        AudioProcessingError
    )
except ImportError:
    from audio_processing import (
        AudioProcessor,
        AudioProcessingError
    )


MODEL_SIZE = os.getenv("WHISPER_MODEL_SIZE", "small")
DEVICE = os.getenv("WHISPER_DEVICE", "cpu")
COMPUTE_TYPE = os.getenv("WHISPER_COMPUTE_TYPE", "int8")

SUPPORTED_LANGUAGES = {
    "mr": "Marathi",
    "hi": "Hindi",
    "en": "English"
}


class SpeechToTextError(Exception):
    pass


class SpeechToText:

    def __init__(
        self,
        model_size: str = MODEL_SIZE,
        device: str = DEVICE,
        compute_type: str = COMPUTE_TYPE
    ):

        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type

        self.model = None
        self.audio_processor = AudioProcessor()

    def load_model(self):

        if self.model is not None:
            return True

        try:

            print("Loading Faster Whisper model...")

            self.model = WhisperModel(
                self.model_size,
                device=self.device,
                compute_type=self.compute_type
            )

            print("Whisper model loaded successfully.")

            return True

        except Exception as error:

            self.model = None

            raise SpeechToTextError(
                f"Whisper model loading failed: {error}"
            ) from error

    @staticmethod
    def get_language_info(language_code):

        return {
            "language_code": language_code,
            "language_name": SUPPORTED_LANGUAGES.get(
                language_code,
                "Unknown"
            )
        }

    def transcribe(
        self,
        audio_data: bytes,
        language: Optional[str] = None
    ) -> Dict[str, Any]:

        temp_path = None

        try:

            # Validate requested language
            if language is not None:

                language = language.strip().lower()

                if language not in SUPPORTED_LANGUAGES:

                    raise SpeechToTextError(
                        "Unsupported language. "
                        "Supported: Marathi, Hindi, English."
                    )

            # Validate audio
            audio_info = self.audio_processor.get_audio_info(
                audio_data
            )

            # Normalize audio
            normalized_audio = self.audio_processor.normalize_audio(
                audio_data
            )

            # Load Whisper model
            self.load_model()

            # Create temporary WAV file
            with tempfile.NamedTemporaryFile(
                suffix=".wav",
                delete=False
            ) as temp_file:

                temp_file.write(normalized_audio)
                temp_path = temp_file.name

            # Automatic language detection
            print("DEBUG: Requested Language:", language)
            print("DEBUG: Audio duration:", audio_info.duration)

            segments, info = self.model.transcribe(
                temp_path,
                language=language,
                task="transcribe",
                beam_size=5,
                vad_filter=True,
                condition_on_previous_text=False
            )

            print(
                "DEBUG: Whisper detected:",
                info.language
            )

            print(
                "DEBUG: Whisper probability:",
                info.language_probability
            )

            # Collect transcription and timestamps
            text_parts = []
            segment_list = []

            for segment in segments:

                segment_text = segment.text.strip()

                if not segment_text:
                    continue

                text_parts.append(segment_text)

                segment_list.append({
                    "start": round(segment.start, 2),
                    "end": round(segment.end, 2),
                    "text": segment_text
                })

            transcription = " ".join(text_parts).strip()

            # Detected language information
            detected_code = info.language

            detected_probability = round(
                info.language_probability,
                4
            )

            language_info = self.get_language_info(
                detected_code
            )

            return {
                "success": bool(transcription),

                "message": (
                    "Speech transcribed successfully."
                    if transcription
                    else "No speech detected in audio."
                ),

                "text": transcription,

                "language": language_info,

                "language_code": detected_code,

                "language_name": language_info["language_name"],

                "language_probability": detected_probability,

                "requested_language": language,

                "duration": audio_info.duration,

                "segments": segment_list
            }

        except AudioProcessingError as error:

            return {
                "success": False,
                "message": str(error),
                "text": None
            }

        except SpeechToTextError as error:

            return {
                "success": False,
                "message": str(error),
                "text": None
            }

        except Exception as error:

            return {
                "success": False,
                "message": f"Transcription failed: {error}",
                "text": None
            }

        finally:

            # Delete temporary audio file
            if temp_path and os.path.exists(temp_path):

                try:
                    os.remove(temp_path)

                except OSError:
                    pass


# Global SpeechToText instance
speech_to_text = SpeechToText()


def transcribe_audio(
    audio_data: bytes,
    language: Optional[str] = None
) -> Dict[str, Any]:

    return speech_to_text.transcribe(
        audio_data=audio_data,
        language=language
    )


# Direct testing
if __name__ == "__main__":

    print("\n======================================")
    print("GRAMSETU AI - SPEECH TO TEXT TEST")
    print("======================================")

    sample_folder = os.path.join(
        os.path.dirname(__file__),
        "samples"
    )

    sample_files = [
        ("English", "sample_english.wav", "en"),
        ("Hindi", "sample_hindi.wav", "hi"),
        ("Marathi", "sample_marathi.wav", "mr")
    ]

    for language_name, filename, language_code in sample_files:

        audio_path = os.path.join(
            sample_folder,
            filename
        )

        print(f"\nTESTING: {language_name}")
        print("-" * 40)

        try:

            with open(audio_path, "rb") as audio_file:
                audio_data = audio_file.read()

            # Force the expected language for diagnostic testing
            # Force expected language for diagnostic testing
            result = transcribe_audio(
                audio_data,
                language=language_code
)

            print("EXPECTED LANGUAGE:", language_name)
            print("SUCCESS:", result.get("success"))
            print("TEXT:", result.get("text"))
            print("DETECTED LANGUAGE:", result.get("language_name"))
            print("CONFIDENCE:", result.get("language_probability"))
            print("MESSAGE:", result.get("message"))

        except FileNotFoundError:
            print("ERROR: Sample file not found:", audio_path)

    print("\nSPEECH TO TEXT TEST COMPLETED")

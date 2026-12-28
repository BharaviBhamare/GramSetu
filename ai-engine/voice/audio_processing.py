
"""
GramSetu AI - Audio Processing Module

Responsibilities:
1. Validate uploaded WAV audio.
2. Extract audio metadata.
3. Check audio duration and size.
4. Convert supported PCM WAV audio into
   mono, 16-bit PCM WAV format.
5. Provide JSON-compatible audio information.

Supported input:
- WAV format
- PCM audio
- 8-bit, 16-bit, 24-bit and 32-bit samples
"""

import io
import wave
import struct
from dataclasses import dataclass, asdict
from typing import Dict, Any


# ==========================================
# CONFIGURATION
# ==========================================

MAX_AUDIO_SIZE = 15 * 1024 * 1024  # 15 MB
MAX_AUDIO_DURATION = 120           # 120 seconds
MIN_SAMPLE_RATE = 8000
MAX_SAMPLE_RATE = 48000

SUPPORTED_SAMPLE_WIDTHS = (1, 2, 3, 4)


# ==========================================
# CUSTOM EXCEPTION
# ==========================================

class AudioProcessingError(Exception):
    """Raised when audio processing fails."""
    pass


# ==========================================
# AUDIO INFORMATION
# ==========================================

@dataclass
class AudioInfo:
    format: str
    channels: int
    sample_rate: int
    sample_width: int
    duration: float
    frame_count: int
    file_size: int

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


# ==========================================
# AUDIO PROCESSING CLASS
# ==========================================

class AudioProcessor:

    def __init__(
        self,
        max_audio_size: int = MAX_AUDIO_SIZE,
        max_duration: int = MAX_AUDIO_DURATION
    ):
        self.max_audio_size = max_audio_size
        self.max_duration = max_duration

    # --------------------------------------
    # VALIDATE AUDIO SIZE
    # --------------------------------------

    def validate_size(self, audio_data: bytes) -> None:

        if not isinstance(audio_data, bytes):
            raise AudioProcessingError(
                "Audio data must be bytes."
            )

        if not audio_data:
            raise AudioProcessingError(
                "Audio file is empty."
            )

        if len(audio_data) > self.max_audio_size:
            raise AudioProcessingError(
                "Audio file exceeds maximum allowed size."
            )

    # --------------------------------------
    # READ AUDIO INFORMATION
    # --------------------------------------

    def get_audio_info(self, audio_data: bytes) -> AudioInfo:

        self.validate_size(audio_data)

        try:
            with wave.open(io.BytesIO(audio_data), "rb") as audio:

                if audio.getcomptype() != "NONE":
                    raise AudioProcessingError(
                        "Only uncompressed PCM WAV is supported."
                    )

                channels = audio.getnchannels()
                sample_rate = audio.getframerate()
                sample_width = audio.getsampwidth()
                frame_count = audio.getnframes()

                if channels not in (1, 2):
                    raise AudioProcessingError(
                        "Only mono and stereo audio are supported."
                    )

                if sample_width not in SUPPORTED_SAMPLE_WIDTHS:
                    raise AudioProcessingError(
                        "Unsupported audio sample width."
                    )

                if not MIN_SAMPLE_RATE <= sample_rate <= MAX_SAMPLE_RATE:
                    raise AudioProcessingError(
                        "Unsupported audio sample rate."
                    )

                duration = frame_count / sample_rate

                if duration <= 0:
                    raise AudioProcessingError(
                        "Audio contains no valid frames."
                    )

                if duration > self.max_duration:
                    raise AudioProcessingError(
                        "Audio duration exceeds maximum allowed limit."
                    )

                return AudioInfo(
                    format="WAV",
                    channels=channels,
                    sample_rate=sample_rate,
                    sample_width=sample_width,
                    duration=round(duration, 2),
                    frame_count=frame_count,
                    file_size=len(audio_data)
                )

        except AudioProcessingError:
            raise

        except (wave.Error, EOFError, OSError) as error:
            raise AudioProcessingError(
                f"Invalid or corrupted WAV audio: {error}"
            ) from error

    # --------------------------------------
    # VALIDATE AUDIO
    # --------------------------------------

    def validate_audio(self, audio_data: bytes) -> Dict[str, Any]:

        info = self.get_audio_info(audio_data)

        return {
            "success": True,
            "message": "Audio validation successful.",
            "audio_info": info.to_dict()
        }

    # --------------------------------------
    # DECODE PCM SAMPLE
    # --------------------------------------

    @staticmethod
    def _decode_sample(sample: bytes, width: int) -> int:

        if width == 1:
            return sample[0] - 128

        if width == 2:
            return struct.unpack("<h", sample)[0]

        if width == 3:
            value = int.from_bytes(
                sample,
                byteorder="little",
                signed=False
            )

            if value & 0x800000:
                value -= 1 << 24

            return value

        if width == 4:
            return struct.unpack("<i", sample)[0]

        raise AudioProcessingError(
            "Unsupported PCM sample width."
        )

    # --------------------------------------
    # NORMALIZE AUDIO
    # Mono + 16-bit PCM WAV
    # --------------------------------------

    def normalize_audio(self, audio_data: bytes) -> bytes:

        info = self.get_audio_info(audio_data)

        try:
            with wave.open(io.BytesIO(audio_data), "rb") as audio:

                frames = audio.readframes(info.frame_count)

            input_width = info.sample_width
            channels = info.channels

            bytes_per_frame = input_width * channels

            if len(frames) % bytes_per_frame != 0:
                raise AudioProcessingError(
                    "Invalid PCM frame data."
                )

            output_frames = bytearray()

            for offset in range(0, len(frames), bytes_per_frame):

                samples = []

                for channel in range(channels):

                    start = offset + channel * input_width
                    end = start + input_width

                    sample = frames[start:end]

                    samples.append(
                        self._decode_sample(sample, input_width)
                    )

                # Convert stereo into mono
                mono_sample = sum(samples) // channels

                # Convert sample to 16-bit PCM
                if input_width == 1:
                    mono_sample *= 256

                elif input_width == 3:
                    mono_sample //= 256

                elif input_width == 4:
                    mono_sample //= 65536

                mono_sample = max(
                    -32768,
                    min(32767, mono_sample)
                )

                output_frames.extend(
                    struct.pack("<h", mono_sample)
                )

            output_buffer = io.BytesIO()

            with wave.open(output_buffer, "wb") as output:

                output.setnchannels(1)
                output.setsampwidth(2)
                output.setframerate(info.sample_rate)

                output.writeframes(bytes(output_frames))

            return output_buffer.getvalue()

        except AudioProcessingError:
            raise

        except (wave.Error, EOFError, OSError, struct.error) as error:
            raise AudioProcessingError(
                f"Audio normalization failed: {error}"
            ) from error

    # --------------------------------------
    # PROCESS AUDIO
    # --------------------------------------

    def process_audio(self, audio_data: bytes) -> Dict[str, Any]:

        try:

            original_info = self.get_audio_info(audio_data)

            normalized_audio = self.normalize_audio(audio_data)

            normalized_info = self.get_audio_info(
                normalized_audio
            )

            return {
                "success": True,
                "message": "Audio processed successfully.",

                "original_audio_info": original_info.to_dict(),

                "processed_audio_info": normalized_info.to_dict(),

                "audio_data": normalized_audio
            }

        except AudioProcessingError as error:

            return {
                "success": False,
                "message": str(error),
                "audio_data": None
            }


# ==========================================
# MODULE-LEVEL FUNCTIONS
# ==========================================

audio_processor = AudioProcessor()


def validate_audio(audio_data: bytes) -> Dict[str, Any]:

    try:
        return audio_processor.validate_audio(audio_data)

    except AudioProcessingError as error:
        return {
            "success": False,
            "message": str(error)
        }


def process_audio(audio_data: bytes) -> Dict[str, Any]:

    return audio_processor.process_audio(audio_data)


def normalize_audio(audio_data: bytes) -> bytes:

    return audio_processor.normalize_audio(audio_data)


def get_audio_info(audio_data: bytes) -> Dict[str, Any]:

    return audio_processor.get_audio_info(
        audio_data
    ).to_dict()



# ==========================================
# TESTING - MULTI-LANGUAGE AUDIO
# ==========================================

if __name__ == "__main__":

    from pathlib import Path

    print("\n======================================")
    print("GRAMSETU AI - MULTI-LANGUAGE AUDIO TEST")
    print("======================================")

    sample_dir = Path(__file__).resolve().parent / "samples"

    sample_files = {
        "English": "sample_english.wav",
        "Hindi": "sample_hindi.wav",
        "Marathi": "sample_marathi.wav"
    }

    for language, filename in sample_files.items():

        print(f"\nTESTING LANGUAGE: {language}")
        print("--------------------------------------")

        file_path = sample_dir / filename

        try:
            if not file_path.exists():
                print("SUCCESS: False")
                print("ERROR: Audio file not found:", file_path)
                continue

            audio_data = file_path.read_bytes()

            # TEST 1: AUDIO VALIDATION
            validation = validate_audio(audio_data)
            print("\nAUDIO VALIDATION:", validation)

            if not validation["success"]:
                continue

            # TEST 2: AUDIO INFORMATION
            info = get_audio_info(audio_data)
            print("\nAUDIO INFORMATION:", info)

            # TEST 3: AUDIO NORMALIZATION
            normalized = normalize_audio(audio_data)
            print("\nNORMALIZATION SUCCESSFUL:", bool(normalized))

            # TEST 4: COMPLETE AUDIO PROCESSING
            result = process_audio(audio_data)

            print("\nPROCESSING SUCCESS:", result["success"])
            print("MESSAGE:", result["message"])

            if result["success"]:

                print(
                    "PROCESSED INFORMATION:",
                    result["processed_audio_info"]
                )

                print("AUDIO DATA GENERATED:", bool(result["audio_data"]))

            print("\nLANGUAGE TEST COMPLETED:", language)

        except Exception as error:
            print("TEST ERROR:", str(error))

    print("\n======================================")
    print("MULTI-LANGUAGE AUDIO TEST COMPLETED")
    print("======================================")

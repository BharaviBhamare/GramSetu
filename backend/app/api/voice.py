"""
GramSetu Backend - Voice Integration API

Exposes existing ai-engine/voice/ capabilities safely with graceful dependency
checks (faster-whisper, gTTS, langdetect). Never leaves personal audio recordings
or generated MP3 files stored on disk after responding.
"""

from datetime import datetime, timezone
import importlib
from pathlib import Path
import sys
import tempfile
import time
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

PROJECT_ROOT = Path(__file__).resolve().parents[3]
AI_ENGINE_ROOT = PROJECT_ROOT / "ai-engine"
if str(AI_ENGINE_ROOT) not in sys.path:
    sys.path.insert(0, str(AI_ENGINE_ROOT))

from app.api.auth import get_current_user
from app.core.database import get_db
from app.services.monitoring import monitor
from database.models.voice_interaction_event import VoiceInteractionEvent
from database.models.voice_interaction_session import VoiceInteractionSession


router = APIRouter()


class TTSRequest(BaseModel):
    text: str = Field(min_length=1, max_length=1000)
    language: str = Field(default="en", pattern="^(en|mr|hi)$")


def _module_available(name: str) -> bool:
    try:
        importlib.import_module(name)
        return True
    except Exception:
        return False


@router.get("/status")
def voice_status():
    stt_ok = _module_available("faster_whisper")
    tts_ok = _module_available("gtts")
    langdetect_ok = _module_available("langdetect")
    return {
        "supported_languages": ["en", "mr", "hi"],
        "stt_available": stt_ok,
        "tts_available": tts_ok,
        "language_detection_available": langdetect_ok,
        "translation_available": False,
        "translation_note": "Original language (English, Marathi, Hindi) is preserved; automated translation provider is not configured.",
        "browser_voice_fallback": True,
    }


@router.post("/stt")
async def speech_to_text_endpoint(
    audio: UploadFile = File(...),
    language: Optional[str] = Form(default=None),
):
    if not _module_available("faster_whisper"):
        raise HTTPException(
            status_code=503,
            detail="Server-side Speech-to-Text (faster-whisper) is not installed on this server. Browser speech recognition may be used if supported.",
        )

    audio_bytes = await audio.read()
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Audio file is empty.")

    started = time.perf_counter()
    try:
        from voice.speech_to_text import transcribe_audio

        result = transcribe_audio(
            audio_data=audio_bytes,
            language=(language if language in ("en", "mr", "hi") else None),
        )
        duration_ms = int((time.perf_counter() - started) * 1000)
        if not result.get("success"):
            raise HTTPException(status_code=422, detail=result.get("message", "Transcription failed."))
        result["processing_duration_ms"] = duration_ms
        return result
    except HTTPException:
        raise
    except Exception as exc:
        monitor.record_exception("voice_stt", exc)
        raise HTTPException(status_code=503, detail=f"Speech-to-Text failed: {exc}")


@router.post("/tts")
def text_to_speech_endpoint(payload: TTSRequest):
    if not _module_available("gtts"):
        raise HTTPException(
            status_code=503,
            detail="Server-side Text-to-Speech (gTTS) is not installed on this server. Browser speech synthesis may be used if supported.",
        )

    temp_path = None
    try:
        from voice.text_to_speech import TextToSpeech

        tts = TextToSpeech()
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tf:
            temp_path = Path(tf.name)

        result = tts.generate_speech(
            text=payload.text.strip(),
            language=payload.language,
            output_file=str(temp_path),
            play_audio=False,
        )
        if not result.get("success") or not result.get("audio_file"):
            raise HTTPException(status_code=502, detail=result.get("error", "TTS generation failed."))

        audio_path = Path(result["audio_file"])
        mp3_bytes = audio_path.read_bytes()
        try:
            audio_path.unlink()
        except OSError:
            pass

        return Response(content=mp3_bytes, media_type="audio/mpeg")
    except HTTPException:
        raise
    except Exception as exc:
        monitor.record_exception("voice_tts", exc)
        raise HTTPException(status_code=503, detail=f"Text-to-Speech failed: {exc}")
    finally:
        if temp_path and temp_path.exists():
            try:
                temp_path.unlink()
            except OSError:
                pass


@router.post("/log-event")
def log_voice_event(
    event_type: str = Form(...),
    language_code: str = Form(default="en"),
    transcription_text: Optional[str] = Form(default=None),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Persist voice interaction metadata (no raw audio stored) for authenticated users."""
    uid = UUID(str(current_user.user_id))
    session_row = VoiceInteractionSession(
        user_id=uid,
        language_code=language_code if language_code in ("en", "mr", "hi") else "en",
        voice_session_status="completed",
        total_events=1,
        ended_at=datetime.now(timezone.utc),
    )
    db.add(session_row)
    db.flush()

    ev = VoiceInteractionEvent(
        voice_session_id=session_row.voice_session_id,
        event_type=event_type[:50],
        processing_status="completed",
        input_language=language_code[:10],
        transcription_text=(transcription_text[:500] if transcription_text else None),
        completed_at=datetime.now(timezone.utc),
    )
    db.add(ev)
    db.commit()
    return {"logged": True, "voice_session_id": str(session_row.voice_session_id)}

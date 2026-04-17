"""
Speech-to-Text API endpoint
Accepts audio file uploads and returns transcriptions.
Provider implementations are in services/speech/ (TASK-012).
"""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status
from fastapi.responses import JSONResponse

from app.config import settings
from errors.exceptions import (
    SpeechAllProvidersFailedException,
    SpeechException,
    SpeechFileTooLargeException,
    SpeechUnsupportedFormatException,
)
from models.resume import SpeechTranscribeResponse, TranscriptResult
from services.speech import get_speech_router
from utils.audio_utils import is_pydub_available, validate_audio_file
from utils.logger import logger

router = APIRouter()


def _get_supported_formats() -> list[str]:
    """Get list of supported audio formats from config"""
    return [
        fmt.strip().lower()
        for f in settings.SPEECH_SUPPORTED_FORMATS.split(",")
    ]


def _detect_audio_format(file: UploadFile) -> str:
    """
    Detect audio format from filename and content-type.
    """
    supported = _get_supported_formats()

    # Try filename extension first
    filename = file.filename or ""
    if "." in filename:
        extension = filename.rsplit(".", 1)[-1].lower()
        if extension in supported:
            return extension

    # Try content-type
    content_type = file.content_type or ""
    content_type_map = {
        "audio/wav": "wav",
        "audio/wave": "wav",
        "audio/x-wav": "wav",
        "audio/mpeg": "mp3",
        "audio/mp3": "mp3",
        "audio/mp4": "m4a",
        "audio/x-m4a": "m4a",
        "audio/webm": "webm",
        "audio/ogg": "ogg",
        "audio/flac": "flac",
        "audio/x-flac": "flac",
    }
    detected = content_type_map.get(content_type)
    if detected and detected in supported:
        return detected

    # Default to extension and let validation catch it
    return filename.rsplit(".", 1)[-1].lower() if "." in filename else "wav"




@router.post(
    "/speech/transcribe",
    response_model=SpeechTranscribeResponse,
    status_code=status.HTTP_200_OK,
    summary="Transcribe Audio",
    description=(
        "Upload an audio file and receive a text transcription. "
        "Supports: WAV, MP3, M4A, WebM, OGG, FLAC. "
        "Maximum file size: 10MB. Maximum duration: 3 minutes."
    ),
    responses={
        200: {
            "model": SpeechTranscribeResponse,
            "description": "Transcription successful",
        },
        400: {"description": "Invalid file format or empty file"},
        408: {"description": "Transcription timed out"},
        413: {"description": "File too large"},
        503: {"description": "All transcription providers unavailable"},
    },
)
async def transcribe_audio(
    audio_file: UploadFile = File(
        ...,
        description="Audio file to transcribe (WAV, MP3, M4A, WebM, OGG, FLAC)",
    ),
    language: str = Form(
        default="en-IN",
        description="BCP-47 language code (e.g., en-IN, en-US, hi-IN)",
    ),
):
    """
    Transcribe audio file to text using AI speech recognition.
    
    Supported languages:
    - en-IN: English (India) — default
    - en-US: English (United States)
    - hi-IN: Hindi (India)
    - Other BCP-47 codes supported by configured providers
    
    The endpoint uses multiple providers with automatic failover:
    Sarvam → Groq Whisper → HuggingFace Whisper
    """
    logger.info("=" * 60)
    logger.info("🎤 Speech transcription request received")
    logger.info(f"   File: {audio_file.filename}")
    logger.info(f"   Content-Type: {audio_file.content_type}")
    logger.info(f"   Language: {language}")
    logger.info("=" * 60)

    try:
        # Read file bytes
        file_bytes = await audio_file.read()

        # Detect format
        audio_format = _detect_audio_format(audio_file)

        # Comprehensive validation using audio_utils
        validation = validate_audio_file(
            audio_bytes=file_bytes,
            claimed_format=audio_format,
            filename=audio_file.filename or "",
        )

        # Log warnings if any
        for warning in validation.warnings:
            logger.warning(f"⚠️ Audio validation warning: {warning}")

        logger.info(
            f"✅ Audio validated: "
            f"format={validation.audio_format}, "
            f"size={validation.file_size_mb:.2f}MB, "
            f"duration={f'{validation.duration_seconds:.1f}s' if validation.duration_seconds else 'unknown'}"
        )

        # Get speech router and transcribe
        speech_router = get_speech_router()
        result = await speech_router.transcribe(
            audio_bytes=file_bytes,
            audio_format=validation.audio_format,
            language=language,
        )
        # Reset file pointer for potential re-read in telemetry/debugging
        await audio_file.seek(0)

        logger.info("=" * 60)
        logger.info("✅ Transcription completed successfully")
        logger.info(f"   Words: {result.word_count}")
        logger.info(f"   Provider: {result.provider_used}")
        logger.info("=" * 60)

        return SpeechTranscribeResponse(
            success=True,
            data=result,
            message="Transcription successful",
        )

    except (
        SpeechUnsupportedFormatException,
        SpeechFileTooLargeException,
        SpeechAllProvidersFailedException,
        SpeechException,
    ) as e:
        logger.warning(f"❌ Speech error: {e.message}")
        raise HTTPException(
            status_code=e.status_code,
            detail=e.to_dict() if hasattr(e, "to_dict") else {"message": e.message},
        )

    except Exception as e:
        logger.exception(f"❌ Unexpected error in transcribe endpoint: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": True,
                "error_type": "internal_server_error",
                "message": "An unexpected error occurred during transcription",
                "retryable": True,
            },
        )


@router.get(
    "/speech/status",
    status_code=status.HTTP_200_OK,
    summary="Speech Service Status",
    description="Check availability of speech transcription service",
)
async def speech_status():
    """
    Check if speech transcription service is available.
    Returns information about configured providers.
    """
    try:
        speech_router = get_speech_router()
        provider_names = [p.provider_name for p in speech_router.providers]

        return {
            "status": "available" if provider_names else "no_providers",
            "configured_providers": provider_names,
            "provider_count": len(provider_names),
            "supported_formats": _get_supported_formats(),
            "max_file_size_mb": settings.SPEECH_MAX_FILE_SIZE_MB,
            "max_duration_seconds": settings.SPEECH_MAX_DURATION_SECONDS,
            "default_language": settings.SPEECH_DEFAULT_LANGUAGE,
            "audio_processing": {
                "pydub_available": is_pydub_available(),
                "duration_check": is_pydub_available(),
                "format_conversion": is_pydub_available(),
            },
            "message": (
                f"Speech service ready with {len(provider_names)} providers"
                if provider_names
                else "No speech providers configured"
            ),
        }

    except Exception as e:
        logger.error(f"Speech status check failed: {e}")
        return {
            "status": "error",
            "error": str(e),
            "message": "Speech service status check failed",
        }

"""
Groq Whisper Speech-to-Text Provider
Secondary speech provider — fast, accurate, generous free tier.

Uses official groq Python SDK.
Model: whisper-large-v3-turbo
"""

from __future__ import annotations

import asyncio
import time
from io import BytesIO
from typing import Optional

from app.config import settings
from errors.exceptions import SpeechException
from models.resume import TranscriptResult
from services.speech.base_speech_provider import BaseSpeechProvider
from utils.logger import logger


# Map BCP-47 to ISO-639-1 (Whisper format)
GROQ_LANGUAGE_MAP = {
    "en-IN": "en",
    "en-US": "en",
    "en-GB": "en",
    "hi-IN": "hi",
    "bn-IN": "bn",
    "gu-IN": "gu",
    "kn-IN": "kn",
    "ml-IN": "ml",
    "mr-IN": "mr",
    "ta-IN": "ta",
    "te-IN": "te",
    "pa-IN": "pa",
}


class GroqSpeechProvider(BaseSpeechProvider):
    """Groq Whisper speech recognition provider"""

    def __init__(self):
        if not settings.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY not configured")

        try:
            from groq import Groq
        except ImportError:
            raise ImportError(
                "groq package not installed. Run: pip install groq"
            )

        self.client = Groq(api_key=settings.GROQ_API_KEY)
        self.model = settings.GROQ_SPEECH_MODEL
        self.timeout = float(settings.SPEECH_PROVIDER_TIMEOUT)

        logger.info(
            f"✅ Groq Speech provider initialized (model: {self.model})"
        )

    @property
    def provider_name(self) -> str:
        return "Groq Whisper"

    def _map_language(self, language: str) -> str:
        """Map BCP-47 to ISO-639-1"""
        return GROQ_LANGUAGE_MAP.get(language, "en")

    def _sync_transcribe(
        self,
        audio_bytes: bytes,
        audio_format: str,
        language_iso: str,
    ) -> str:
        """Synchronous transcription call (Groq SDK is sync)"""
        # Create file-like object with proper name
        audio_file = (f"audio.{audio_format}", BytesIO(audio_bytes))

        response = self.client.audio.transcriptions.create(
            file=audio_file,
            model=self.model,
            language=language_iso,
            response_format="json",
            temperature=0.0,
        )

        return response.text.strip() if response.text else ""

    async def transcribe(
        self,
        audio_bytes: bytes,
        audio_format: str,
        language: str = "en-IN",
    ) -> TranscriptResult:
        """
        Transcribe audio using Groq Whisper API.
        Wraps sync SDK call in async via asyncio.to_thread.
        """
        iso_lang = self._map_language(language)
        start_time = time.time()

        try:
            logger.info(
                f"📤 Calling Groq Whisper API "
                f"(model={self.model}, lang={iso_lang}, "
                f"size={len(audio_bytes) / 1024:.1f}KB)"
            )

            # Run sync SDK call in thread with timeout
            transcript = await asyncio.wait_for(
                asyncio.to_thread(
                    self._sync_transcribe,
                    audio_bytes,
                    audio_format,
                    iso_lang,
                ),
                timeout=self.timeout,
            )

            duration_ms = (time.time() - start_time) * 1000

            if not transcript:
                raise SpeechException(
                    message="Groq Whisper returned empty transcript",
                    status_code=500,
                    retryable=False,
                    details={"provider": "groq"},
                )

            word_count = len(transcript.split())

            logger.info(
                f"✅ Groq Whisper: {word_count} words in {duration_ms:.0f}ms"
            )

            return TranscriptResult(
                transcript=transcript,
                language=language,  # Return original BCP-47 code
                confidence=None,  # Whisper doesn't return per-word confidence in basic mode
                duration_seconds=None,
                provider_used=self.provider_name,
                word_count=word_count,
            )

        except asyncio.TimeoutError:
            raise SpeechException(
                message=f"Groq Whisper timed out after {self.timeout}s",
                status_code=408,
                retryable=True,
                details={"provider": "groq"},
            )

        except SpeechException:
            raise

        except Exception as e:
            error_str = str(e).lower()

            # Detect rate limits and auth errors
            if "rate" in error_str or "429" in error_str:
                raise SpeechException(
                    message="Groq rate limit exceeded",
                    status_code=429,
                    retryable=True,
                    details={"provider": "groq"},
                )

            if "401" in error_str or "unauthorized" in error_str:
                raise SpeechException(
                    message="Groq API key is invalid",
                    status_code=401,
                    retryable=False,
                    details={"provider": "groq"},
                )

            logger.exception(f"Unexpected Groq Whisper error: {e}")
            raise SpeechException(
                message=f"Groq Whisper error: {str(e)}",
                status_code=500,
                retryable=False,
                details={"provider": "groq"},
            )


# Singleton
_groq_speech_provider: Optional[GroqSpeechProvider] = None


def get_groq_speech_provider() -> Optional[GroqSpeechProvider]:
    """Get or create Groq Speech provider singleton"""
    global _groq_speech_provider

    if not settings.GROQ_API_KEY:
        logger.debug("Groq Speech not configured (GROQ_API_KEY missing)")
        return None

    if _groq_speech_provider is None:
        try:
            _groq_speech_provider = GroqSpeechProvider()
        except Exception as e:
            logger.warning(f"⚠️ Failed to initialize Groq Speech: {e}")
            return None

    return _groq_speech_provider

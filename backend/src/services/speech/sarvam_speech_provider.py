"""
Sarvam AI Speech-to-Text Provider (Saarika)
Primary speech provider — best for Indian English and Indian languages.

API: POST https://api.sarvam.ai/speech-to-text
Auth: api-subscription-key header
Model: saarika:v2
"""

from __future__ import annotations

import time
from typing import Optional

import httpx

from app.config import settings
from errors.exceptions import SpeechException
from models.resume import TranscriptResult
from services.speech.base_speech_provider import BaseSpeechProvider
from utils.logger import logger


# Map BCP-47 codes to Sarvam-supported language codes
SARVAM_LANGUAGE_MAP = {
    "en-IN": "en-IN",
    "en-US": "en-IN",  # Sarvam is India-focused; map US to IN
    "hi-IN": "hi-IN",
    "bn-IN": "bn-IN",
    "gu-IN": "gu-IN",
    "kn-IN": "kn-IN",
    "ml-IN": "ml-IN",
    "mr-IN": "mr-IN",
    "od-IN": "od-IN",
    "pa-IN": "pa-IN",
    "ta-IN": "ta-IN",
    "te-IN": "te-IN",
}


class SarvamSpeechProvider(BaseSpeechProvider):
    """Sarvam AI Saarika speech recognition provider"""

    def __init__(self):
        if not settings.SARVAM_API_KEY:
            raise ValueError("SARVAM_API_KEY not configured")

        self.api_key = settings.SARVAM_API_KEY
        self.model = settings.SARVAM_SPEECH_MODEL
        self.base_url = getattr(settings, "SARVAM_BASE_URL", "https://api.sarvam.ai")
        self.endpoint = f"{self.base_url}/speech-to-text"
        self.timeout = float(settings.SPEECH_PROVIDER_TIMEOUT)

        logger.info(
            f"✅ Sarvam Speech provider initialized (model: {self.model})"
        )

    @property
    def provider_name(self) -> str:
        return "Sarvam Speech"

    def _map_language(self, language: str) -> str:
        """Map input language code to Sarvam-supported code"""
        return SARVAM_LANGUAGE_MAP.get(language, "en-IN")

    async def transcribe(
        self,
        audio_bytes: bytes,
        audio_format: str,
        language: str = "en-IN",
    ) -> TranscriptResult:
        """
        Transcribe audio using Sarvam Saarika API.
        
        Raises:
            SpeechException: If transcription fails
        """
        sarvam_lang = self._map_language(language)
        start_time = time.time()

        # Build content type for the audio file
        content_type_map = {
            "wav": "audio/wav",
            "mp3": "audio/mpeg",
            "m4a": "audio/mp4",
            "webm": "audio/webm",
            "ogg": "audio/ogg",
            "flac": "audio/flac",
        }
        content_type = content_type_map.get(audio_format, "audio/wav")

        # Sarvam expects multipart/form-data
        files = {
            "file": (f"audio.{audio_format}", audio_bytes, content_type),
        }
        data = {
            "language_code": sarvam_lang,
            "model": self.model,
            "with_timestamps": "false",
        }
        headers = {
            "api-subscription-key": self.api_key,
        }

        try:
            logger.info(
                f"📤 Calling Sarvam Speech API "
                f"(model={self.model}, lang={sarvam_lang}, "
                f"size={len(audio_bytes) / 1024:.1f}KB)"
            )

            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    self.endpoint,
                    headers=headers,
                    files=files,
                    data=data,
                )

            duration_ms = (time.time() - start_time) * 1000

            if response.status_code == 401:
                raise SpeechException(
                    message="Sarvam API key is invalid or unauthorized",
                    status_code=401,
                    retryable=False,
                    details={"provider": "sarvam"},
                )

            if response.status_code == 429:
                raise SpeechException(
                    message="Sarvam rate limit exceeded",
                    status_code=429,
                    retryable=True,
                    details={"provider": "sarvam"},
                )

            if response.status_code != 200:
                raise SpeechException(
                    message=(
                        f"Sarvam Speech API error "
                        f"({response.status_code}): {response.text[:200]}"
                    ),
                    status_code=response.status_code,
                    retryable=response.status_code >= 500,
                    details={"provider": "sarvam"},
                )

            data_response = response.json()
            transcript = data_response.get("transcript", "").strip()

            if not transcript:
                raise SpeechException(
                    message="Sarvam returned empty transcript",
                    status_code=500,
                    retryable=False,
                    details={"provider": "sarvam"},
                )

            word_count = len(transcript.split())

            logger.info(
                f"✅ Sarvam Speech: {word_count} words in {duration_ms:.0f}ms"
            )

            return TranscriptResult(
                transcript=transcript,
                language=sarvam_lang,
                confidence=None,  # Sarvam doesn't return confidence scores
                duration_seconds=None,
                provider_used=self.provider_name,
                word_count=word_count,
            )

        except SpeechException:
            raise

        except httpx.TimeoutException:
            raise SpeechException(
                message=f"Sarvam Speech timed out after {self.timeout}s",
                status_code=408,
                retryable=True,
                details={"provider": "sarvam"},
            )

        except httpx.RequestError as e:
            raise SpeechException(
                message=f"Sarvam Speech network error: {str(e)}",
                status_code=503,
                retryable=True,
                details={"provider": "sarvam"},
            )

        except Exception as e:
            logger.exception(f"Unexpected Sarvam Speech error: {e}")
            raise SpeechException(
                message=f"Unexpected Sarvam error: {str(e)}",
                status_code=500,
                retryable=False,
                details={"provider": "sarvam"},
            )


# Singleton
_sarvam_speech_provider: Optional[SarvamSpeechProvider] = None


def get_sarvam_speech_provider() -> Optional[SarvamSpeechProvider]:
    """Get or create Sarvam Speech provider singleton"""
    global _sarvam_speech_provider

    if not settings.SARVAM_API_KEY:
        logger.debug("Sarvam Speech not configured (SARVAM_API_KEY missing)")
        return None

    if _sarvam_speech_provider is None:
        try:
            _sarvam_speech_provider = SarvamSpeechProvider()
        except Exception as e:
            logger.warning(f"⚠️ Failed to initialize Sarvam Speech: {e}")
            return None

    return _sarvam_speech_provider

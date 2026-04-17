"""
HuggingFace Whisper Speech-to-Text Provider
Tertiary fallback — uses HuggingFace Inference API.

Endpoint: POST https://api-inference.huggingface.co/models/openai/whisper-large-v3
Auth: Authorization: Bearer KEY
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


class HuggingFaceSpeechProvider(BaseSpeechProvider):
    """HuggingFace Whisper speech recognition provider"""

    def __init__(self):
        if not settings.HUGGINGFACE_API_KEY:
            raise ValueError("HUGGINGFACE_API_KEY not configured")

        self.api_key = settings.HUGGINGFACE_API_KEY
        self.model = settings.HUGGINGFACE_SPEECH_MODEL
        self.endpoint = (
            f"https://api-inference.huggingface.co/models/{self.model}"
        )
        self.timeout = float(settings.SPEECH_PROVIDER_TIMEOUT)

        logger.info(
            f"✅ HuggingFace Speech provider initialized (model: {self.model})"
        )

    @property
    def provider_name(self) -> str:
        return "HuggingFace Whisper"

    async def transcribe(
        self,
        audio_bytes: bytes,
        audio_format: str,
        language: str = "en-IN",
    ) -> TranscriptResult:
        """
        Transcribe audio using HuggingFace Whisper API.
        Whisper auto-detects language, so we don't pass it explicitly.
        """
        start_time = time.time()

        content_type_map = {
            "wav": "audio/wav",
            "mp3": "audio/mpeg",
            "m4a": "audio/mp4",
            "webm": "audio/webm",
            "ogg": "audio/ogg",
            "flac": "audio/flac",
        }
        content_type = content_type_map.get(audio_format, "audio/wav")

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": content_type,
        }

        try:
            logger.info(
                f"📤 Calling HuggingFace Whisper "
                f"(model={self.model}, "
                f"size={len(audio_bytes) / 1024:.1f}KB)"
            )

            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    self.endpoint,
                    headers=headers,
                    content=audio_bytes,  # Raw bytes as body
                )

            duration_ms = (time.time() - start_time) * 1000

            if response.status_code == 401:
                raise SpeechException(
                    message="HuggingFace API key is invalid",
                    status_code=401,
                    retryable=False,
                    details={"provider": "huggingface"},
                )

            if response.status_code == 429:
                raise SpeechException(
                    message="HuggingFace rate limit exceeded",
                    status_code=429,
                    retryable=True,
                    details={"provider": "huggingface"},
                )

            if response.status_code == 503:
                # Model is loading
                raise SpeechException(
                    message=(
                        "HuggingFace model is loading. "
                        "Try again in a few seconds."
                    ),
                    status_code=503,
                    retryable=True,
                    details={"provider": "huggingface", "reason": "model_loading"},
                )

            if response.status_code != 200:
                raise SpeechException(
                    message=(
                        f"HuggingFace Whisper error "
                        f"({response.status_code}): {response.text[:200]}"
                    ),
                    status_code=response.status_code,
                    retryable=response.status_code >= 500,
                    details={"provider": "huggingface"},
                )

            data = response.json()

            # HuggingFace returns: {"text": "transcribed text"}
            transcript = data.get("text", "").strip()

            if not transcript:
                raise SpeechException(
                    message="HuggingFace returned empty transcript",
                    status_code=500,
                    retryable=False,
                    details={"provider": "huggingface"},
                )

            word_count = len(transcript.split())

            logger.info(
                f"✅ HuggingFace Whisper: {word_count} words in {duration_ms:.0f}ms"
            )

            return TranscriptResult(
                transcript=transcript,
                language=language,
                confidence=None,
                duration_seconds=None,
                provider_used=self.provider_name,
                word_count=word_count,
            )

        except SpeechException:
            raise

        except httpx.TimeoutException:
            raise SpeechException(
                message=f"HuggingFace Whisper timed out after {self.timeout}s",
                status_code=408,
                retryable=True,
                details={"provider": "huggingface"},
            )

        except httpx.RequestError as e:
            raise SpeechException(
                message=f"HuggingFace network error: {str(e)}",
                status_code=503,
                retryable=True,
                details={"provider": "huggingface"},
            )

        except Exception as e:
            logger.exception(f"Unexpected HuggingFace Whisper error: {e}")
            raise SpeechException(
                message=f"HuggingFace error: {str(e)}",
                status_code=500,
                retryable=False,
                details={"provider": "huggingface"},
            )


# Singleton
_huggingface_speech_provider: Optional[HuggingFaceSpeechProvider] = None


def get_huggingface_speech_provider() -> Optional[HuggingFaceSpeechProvider]:
    """Get or create HuggingFace Speech provider singleton"""
    global _huggingface_speech_provider

    if not settings.HUGGINGFACE_API_KEY:
        logger.debug(
            "HuggingFace Speech not configured (HUGGINGFACE_API_KEY missing)"
        )
        return None

    if _huggingface_speech_provider is None:
        try:
            _huggingface_speech_provider = HuggingFaceSpeechProvider()
        except Exception as e:
            logger.warning(f"⚠️ Failed to initialize HuggingFace Speech: {e}")
            return None

    return _huggingface_speech_provider

"""
Speech Router — Orchestrates speech-to-text providers with failover.

Provider chain: Sarvam → Groq Whisper → HuggingFace Whisper
Includes circuit breaker integration for self-healing failover.
"""

from __future__ import annotations

import asyncio
import time
from typing import List, Optional

from app.config import settings
from errors.exceptions import SpeechAllProvidersFailedException, SpeechException
from models.resume import TranscriptResult
from services.provider_health import get_health_tracker
from services.speech.base_speech_provider import BaseSpeechProvider
from services.speech.sarvam_speech_provider import get_sarvam_speech_provider
from services.speech.groq_speech_provider import get_groq_speech_provider
from services.speech.huggingface_speech_provider import (
    get_huggingface_speech_provider,
)
from utils.logger import logger


class SpeechRouter:
    """
    Orchestrates multiple speech-to-text providers with failover.
    
    Provider chain order:
      1. Sarvam Speech (best for Indian English)
      2. Groq Whisper (fast, accurate)
      3. HuggingFace Whisper (open source fallback)
    
    Features:
      - Per-provider timeout
      - Circuit breaker integration (skips unhealthy providers)
      - Structured error reporting
    """

    def __init__(self):
        self.providers: List[BaseSpeechProvider] = []
        self._safe_add_provider(get_sarvam_speech_provider, "Sarvam Speech")
        self._safe_add_provider(get_groq_speech_provider, "Groq Whisper")
        self._safe_add_provider(
            get_huggingface_speech_provider, "HuggingFace Whisper"
        )

        # Circuit breaker integration
        self.health_tracker = get_health_tracker(
            failure_threshold=settings.CIRCUIT_BREAKER_FAILURE_THRESHOLD,
            window_seconds=settings.CIRCUIT_BREAKER_WINDOW_SECONDS,
            cooldown_seconds=settings.CIRCUIT_BREAKER_COOLDOWN_SECONDS,
        )

        logger.info(
            f"🎤 Speech Router initialized with {len(self.providers)} providers"
        )

    def _safe_add_provider(self, provider_factory, name: str):
        """Safely add a provider, skipping if not configured"""
        try:
            provider = provider_factory()
            if provider:
                self.providers.append(provider)
                logger.info(f"✅ Added speech provider: {provider.provider_name}")
            else:
                logger.warning(f"⚠️ Speech provider not configured: {name}")
        except Exception as e:
            logger.warning(f"⚠️ Failed to initialize speech provider {name}: {e}")

    async def transcribe(
        self,
        audio_bytes: bytes,
        audio_format: str,
        language: str = "en-IN",
    ) -> TranscriptResult:
        """
        Transcribe audio with automatic failover across providers.
        
        Args:
            audio_bytes: Raw audio bytes
            audio_format: Format extension (e.g., 'wav', 'mp3')
            language: BCP-47 language code
            
        Returns:
            TranscriptResult from the first successful provider
            
        Raises:
            SpeechAllProvidersFailedException: If all providers fail or none configured
        """
        if not self.providers:
            logger.error("🚫 Speech Router: No providers configured")
            raise SpeechAllProvidersFailedException(
                details={
                    "reason": "No speech providers configured",
                    "hint": (
                        "Set SARVAM_API_KEY, GROQ_API_KEY, or "
                        "HUGGINGFACE_API_KEY in .env"
                    ),
                }
            )

        errors = []
        skipped = []

        for idx, provider in enumerate(self.providers, start=1):
            provider_name = provider.provider_name

            # Check circuit breaker
            if not self.health_tracker.is_available(provider_name):
                logger.info(f"⏭️ Skipping {provider_name} (circuit open)")
                skipped.append({
                    "provider": provider_name,
                    "reason": "circuit_open",
                })
                continue

            start = time.time()
            logger.info(
                f"🎤 Speech attempt {idx}/{len(self.providers)} "
                f"with {provider_name}"
            )

            try:
                result = await asyncio.wait_for(
                    provider.transcribe(audio_bytes, audio_format, language),
                    timeout=settings.SPEECH_PROVIDER_TIMEOUT,
                )

                duration_ms = (time.time() - start) * 1000
                logger.info(
                    f"✅ Speech success with {provider_name} in {duration_ms:.0f}ms"
                )

                # Record success in circuit breaker
                self.health_tracker.record_success(provider_name)

                return result

            except asyncio.TimeoutError:
                duration_ms = (time.time() - start) * 1000
                msg = (
                    f"{provider_name} timed out after "
                    f"{settings.SPEECH_PROVIDER_TIMEOUT}s"
                )
                logger.warning(f"⏱️ {msg} ({duration_ms:.0f}ms)")
                self.health_tracker.record_failure(provider_name, "timeout")
                errors.append({
                    "provider": provider_name,
                    "error_type": "timeout",
                    "message": msg,
                    "retryable": True,
                })
                continue

            except SpeechException as e:
                duration_ms = (time.time() - start) * 1000
                logger.warning(
                    f"❌ Speech error: {provider_name} "
                    f"({duration_ms:.0f}ms) — {e.message}"
                )
                self.health_tracker.record_failure(
                    provider_name, e.error_type
                )
                errors.append({
                    "provider": provider_name,
                    "error_type": e.error_type,
                    "message": e.message,
                    "status_code": e.status_code,
                    "retryable": e.retryable,
                })
                continue

            except Exception as e:
                duration_ms = (time.time() - start) * 1000
                logger.exception(
                    f"❌ Unexpected speech error from {provider_name} "
                    f"({duration_ms:.0f}ms): {e}"
                )
                self.health_tracker.record_failure(provider_name, "unknown")
                errors.append({
                    "provider": provider_name,
                    "error_type": "unknown_speech_error",
                    "message": str(e),
                    "retryable": False,
                })
                continue

        # All providers failed or were skipped
        logger.error("🚫 All speech providers failed or were skipped")
        raise SpeechAllProvidersFailedException(
            details={
                "providers_attempted": [e["provider"] for e in errors],
                "providers_skipped": [s["provider"] for s in skipped],
                "errors": errors,
                "skipped": skipped,
            }
        )


# Singleton instance
_speech_router: Optional[SpeechRouter] = None


def get_speech_router() -> SpeechRouter:
    """Get or create the speech router singleton"""
    global _speech_router
    if _speech_router is None:
        _speech_router = SpeechRouter()
    return _speech_router

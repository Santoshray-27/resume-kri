import asyncio
import time
from typing import List, Optional, Dict, Any

from app.config import settings
from utils.logger import logger
from models.resume import Resume, TailorResponse
from services.base import BaseLLMProvider
from services.gemini import get_gemini_service
from services.groq_provider import get_groq_provider
from services.huggingface_provider import get_huggingface_provider
from services.sarvam_provider import get_sarvam_provider
from services.provider_health import get_health_tracker
from errors.exceptions import (
    LLMAllProvidersFailedException,
    LLMProviderException,
    LLMRateLimitException,
)

class LLMRouter:
    """
    Router for orchestrating multiple LLM providers.
    Implements preference-based routing, sequential failover with timeouts, 
    and circuit breaker health tracking.
    """

    def __init__(self):
        """Initialize the router with available providers and health tracker"""
        self.providers: List[BaseLLMProvider] = []
        
        logger.info("📡 LLM Router: Registering providers...")
        
        # Load providers in order of preference (only if configured)
        # 1. Gemini (Primary)
        self._safe_add_provider(get_gemini_service, "Gemini")
        # 2. Groq (Secondary)
        self._safe_add_provider(get_groq_provider, "Groq")
        # 3. HuggingFace (Tertiary)
        self._safe_add_provider(get_huggingface_provider, "HuggingFace")
        # 4. Sarvam (Quaternary)
        self._safe_add_provider(get_sarvam_provider, "Sarvam")
        
        # Initialize health tracker
        self.health_tracker = get_health_tracker(
            failure_threshold=settings.CIRCUIT_BREAKER_FAILURE_THRESHOLD,
            window_seconds=settings.CIRCUIT_BREAKER_WINDOW_SECONDS,
            cooldown_seconds=settings.CIRCUIT_BREAKER_COOLDOWN_SECONDS,
        )

        logger.info(
            f"🚀 LLM Router initialized with {len(self.providers)} providers: "
            f"{[p.provider_name for p in self.providers]}"
        )

    def _safe_add_provider(self, provider_factory, name: str):
        """
        Safely call a provider getter and add to chain if available.
        Logs a warning if provider is not configured or fails to init.
        """
        try:
            provider = provider_factory()
            if provider:
                self.providers.append(provider)
                logger.info(f"  ✅ Added provider: {provider.provider_name}")
            else:
                logger.warning(f"  ⚠️  Provider not configured: {name}")
        except Exception as e:
            logger.warning(f"  ⚠️  Failed to initialize provider {name}: {e}")

    async def tailor_resume(
        self, resume: Resume, job_description: str
    ) -> TailorResponse:
        """
        Tailor resume by trying providers in sequence (failover strategy).
        
        Uses asyncio.wait_for for per-provider timeouts, asyncio.to_thread 
        for synchronous provider implementations, and ProviderHealthTracker 
        to skip unhealthy providers.
        """
        errors = []
        skipped = []
        
        for idx, provider in enumerate(self.providers, start=1):
            provider_name = provider.provider_name

            # === CIRCUIT BREAKER CHECK ===
            if not self.health_tracker.is_available(provider_name):
                logger.info(f"⏭️ LLM Router: Skipping {provider_name} (circuit open)")
                skipped.append({
                    "provider": provider_name,
                    "reason": "circuit_open",
                    "message": f"{provider_name} is temporarily disabled due to recent failures",
                })
                continue

            start = time.time()
            logger.info(f"🔄 LLM Router: Attempt {idx}/{len(self.providers)} with {provider_name}")

            try:
                # Check if the provider method is a coroutine or sync
                # Adaptation layer for sync providers (Gemini, Groq, etc. are currently sync)
                maybe_coro = provider.tailor_resume(resume, job_description)
                
                if asyncio.iscoroutine(maybe_coro):
                    result = await asyncio.wait_for(
                        maybe_coro,
                        timeout=settings.LLM_PROVIDER_TIMEOUT,
                    )
                else:
                    result = await asyncio.wait_for(
                        asyncio.to_thread(provider.tailor_resume, resume, job_description),
                        timeout=settings.LLM_PROVIDER_TIMEOUT,
                    )

                duration_ms = (time.time() - start) * 1000
                logger.info(f"✅ LLM Router: Success with {provider_name} in {duration_ms:.0f}ms")

                # === RECORD SUCCESS ===
                self.health_tracker.record_success(provider_name)

                if result:
                    if not result.changes:
                        result.changes = []
                    result.changes.append(f"AI content generated by {provider_name}")
                    return result
                
                logger.warning(f"⚠️ LLM Router: Provider {provider_name} returned no result (empty)")
                
                # Treat empty result as a failure for circuit breaker purposes
                self.health_tracker.record_failure(provider_name, "empty_result")
                
                errors.append({
                    "provider": provider_name,
                    "error_type": "empty_result",
                    "message": "Provider returned None or empty result",
                    "retryable": False,
                })

            except asyncio.TimeoutError:
                duration_ms = (time.time() - start) * 1000
                msg = f"{provider_name} timed out after {settings.LLM_PROVIDER_TIMEOUT}s"
                logger.warning(f"⏱️ LLM Router: {msg} ({duration_ms:.0f}ms)")
                
                # === RECORD FAILURE ===
                self.health_tracker.record_failure(provider_name, "timeout")

                errors.append({
                    "provider": provider_name,
                    "error_type": "timeout",
                    "message": msg,
                    "retryable": True,
                })
                continue

            except LLMRateLimitException as e:
                duration_ms = (time.time() - start) * 1000
                logger.warning(f"⚠️ LLM Router: Rate limited by {provider_name} ({duration_ms:.0f}ms) - {e}")
                
                # === RECORD FAILURE ===
                self.health_tracker.record_failure(provider_name, "llm_rate_limit")

                errors.append({
                    "provider": provider_name,
                    "error_type": "llm_rate_limit",
                    "message": str(e),
                    "retryable": True,
                })
                continue

            except LLMProviderException as e:
                duration_ms = (time.time() - start) * 1000
                logger.warning(f"❌ LLM Router: Provider error from {provider_name} ({duration_ms:.0f}ms) - {e}")
                
                # === RECORD FAILURE ===
                self.health_tracker.record_failure(
                    provider_name, 
                    getattr(e, "error_type", "llm_provider_error")
                )

                errors.append({
                    "provider": provider_name,
                    "error_type": getattr(e, "error_type", "llm_provider_error"),
                    "message": getattr(e, "message", str(e)),
                    "status_code": getattr(e, "status_code", 500),
                    "retryable": getattr(e, "retryable", False),
                    "details": getattr(e, "details", {}),
                })
                continue

            except Exception as e:
                duration_ms = (time.time() - start) * 1000
                logger.exception(f"❌ LLM Router: Unexpected error from {provider_name} ({duration_ms:.0f}ms): {e}")
                
                # === RECORD FAILURE ===
                self.health_tracker.record_failure(provider_name, "unknown")

                errors.append({
                    "provider": provider_name,
                    "error_type": "unknown_provider_error",
                    "message": str(e),
                    "retryable": False,
                })
                continue

        logger.error("🚫 LLM Router: All LLM providers failed or were skipped")
        raise LLMAllProvidersFailedException(
            message="All AI providers failed to tailor the resume",
            details={
                "providers_attempted": [e["provider"] for e in errors],
                "providers_skipped": [s["provider"] for s in skipped],
                "errors": errors,
                "skipped": skipped,
            },
            retryable=any(err.get("retryable") for err in errors),
        )

# Singleton instance
_llm_router: Optional[LLMRouter] = None

def get_llm_router() -> LLMRouter:
    """Get or create the LLM Router instance"""
    global _llm_router
    if _llm_router is None:
        _llm_router = LLMRouter()
    return _llm_router

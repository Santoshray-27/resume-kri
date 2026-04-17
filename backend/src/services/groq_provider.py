import json
import time
from typing import Dict, Any, Optional, List
from groq import Groq

from app.config import settings
from utils.logger import logger, log_ai_request, log_ai_error
from services.base import BaseLLMProvider
from models.resume import Resume, TailorResponse
from prompts.tailoring import (
    SYSTEM_INSTRUCTION,
    get_tailoring_prompt,
    add_json_enforcement,
)

class GroqProvider(BaseLLMProvider):
    """Service for interacting with Groq AI (Llama models)"""

    def __init__(self):
        """Initialize Groq client"""
        if not settings.GROQ_API_KEY:
            logger.warning("⚠️ GROQ_API_KEY not configured. Groq provider will be unavailable.")
            self.client = None
        else:
            self.client = Groq(api_key=settings.GROQ_API_KEY)
        
        self.model = settings.GROQ_MODEL
        logger.info(f"✅ Groq AI provider initialized (model: {self.model})")

    @property
    def provider_name(self) -> str:
        """Return the name of the provider"""
        return "Groq"

    async def _make_request_async(self, system_instruction: str, user_prompt: str) -> str:
        """Internal async request helper for the tailoring pipeline"""
        try:
            start_time = time.time()
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_instruction},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=settings.GROQ_TEMPERATURE,
                max_tokens=2048,
                response_format={"type": "json_object"}
            )
            duration_ms = (time.time() - start_time) * 1000
            response_text = completion.choices[0].message.content
            log_ai_request(self.model, len(user_prompt), len(response_text), duration_ms)
            return response_text
        except Exception as e:
            log_ai_error(e, {"model": self.model})
            raise LLMProviderException(message=str(e))

    async def tailor_resume(
        self, resume: Resume, job_description: str
    ) -> Optional[TailorResponse]:
        """Tailor resume using Groq Llama models via 3-stage pipeline"""
        if not self.client:
            logger.error("❌ Groq client not initialized (missing API key)")
            return None

        try:
            logger.info(f"🎯 Groq: Starting 3-Stage tailoring for: {resume.personalInfo.name}")
            
            from services.tailoring_pipeline import run_multi_stage_tailoring
            
            response = await run_multi_stage_tailoring(
                resume,
                job_description,
                self._make_request_async
            )
            
            logger.info(f"✅ Groq: 3-Stage tailoring complete. Score: {response.atsScore}")
            return response

        except Exception as e:
            logger.error(f"❌ Groq tailoring failed: {e}")
            log_ai_error(e, {"model": self.model})
            raise LLMProviderException(
                message=f"Groq pipeline failed: {str(e)}",
                status_code=500
            )


# Singleton instance
_groq_provider: Optional[GroqProvider] = None

def get_groq_provider() -> GroqProvider:
    """Get or create Groq provider instance"""
    global _groq_provider
    if _groq_provider is None:
        _groq_provider = GroqProvider()
    return _groq_provider

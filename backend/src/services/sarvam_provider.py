"""
Sarvam AI Provider for resume tailoring
Uses Sarvam's chat completions API (OpenAI-compatible format)
Model: sarvam-2b
Auth: api-subscription-key header
"""

from __future__ import annotations

import json
import re
import time
from typing import Optional, Dict, Any

import httpx

from app.config import settings
from errors.exceptions import LLMProviderException, LLMRateLimitException
from models.resume import Resume, TailorResponse
from prompts.tailoring import add_json_enforcement, get_tailoring_prompt
from services.base import BaseLLMProvider
from utils.logger import log_ai_error, log_ai_request, logger


class SarvamProvider(BaseLLMProvider):
    """LLM provider using Sarvam AI chat completions API"""

    def __init__(self):
        """Initialize Sarvam provider with API credentials"""
        if not settings.SARVAM_API_KEY:
            raise ValueError("SARVAM_API_KEY not configured")

        self.api_key = settings.SARVAM_API_KEY
        self.model = settings.SARVAM_MODEL
        self.base_url = getattr(settings, "SARVAM_BASE_URL", "https://api.sarvam.ai")
        self.chat_endpoint = f"{self.base_url}/v1/chat/completions"
        self.timeout = 60.0

        logger.info(f"✅ Sarvam AI provider initialized (model: {self.model})")

    @property
    def provider_name(self) -> str:
        """Return the name of this provider"""
        return "Sarvam"

    async def _make_request(self, prompt: str) -> str:
        """
        Make async request to Sarvam AI chat completions endpoint.
        
        Auth uses 'api-subscription-key' header, NOT 'Authorization: Bearer'.
        Request format is OpenAI-compatible chat completions.
        """
        headers = {
            "api-subscription-key": self.api_key,
            "Content-Type": "application/json",
        }

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are an expert resume writer and ATS optimization specialist. "
                        "You must respond ONLY with valid JSON. No markdown, no explanation."
                    ),
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            "max_tokens": 4096,
            "temperature": 0.3,
        }

        start_time = time.time()

        try:
            logger.info(
                f"📤 Calling Sarvam AI API (model: {self.model}, "
                f"endpoint: {self.chat_endpoint})"
            )

            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    self.chat_endpoint,
                    headers=headers,
                    json=payload,
                )

            duration_ms = (time.time() - start_time) * 1000

            # Handle HTTP errors
            if response.status_code == 429:
                raise LLMRateLimitException(
                    message=f"Sarvam rate limit exceeded: {response.text}",
                )

            if response.status_code == 401:
                raise LLMProviderException(
                    status_code=401,
                    message="Sarvam API key is invalid or unauthorized",
                    retryable=False,
                )

            if response.status_code == 503:
                raise LLMProviderException(
                    status_code=503,
                    message="Sarvam service temporarily unavailable",
                    retryable=True,
                )

            if response.status_code != 200:
                raise LLMProviderException(
                    status_code=response.status_code,
                    message=f"Sarvam API error: {response.text}",
                    retryable=False,
                )

            # Parse successful response
            data = response.json()

            # Extract content from OpenAI-compatible response
            response_text = (
                data.get("choices", [{}])[0]
                .get("message", {})
                .get("content", "")
            )

            if not response_text:
                raise LLMProviderException(
                    status_code=500,
                    message="Sarvam returned empty response content",
                    retryable=False,
                )

            logger.info(
                f"✅ Sarvam AI responded in {duration_ms:.0f}ms "
                f"({len(response_text)} chars)"
            )

            log_ai_request(
                model=self.model,
                prompt_length=len(prompt),
                response_length=len(response_text),
                duration_ms=duration_ms,
            )

            return response_text

        except (LLMProviderException, LLMRateLimitException):
            # Re-raise domain exceptions — do not wrap them again
            raise

        except httpx.TimeoutException:
            duration_ms = (time.time() - start_time) * 1000
            raise LLMProviderException(
                status_code=408,
                message=f"Sarvam request timed out after {self.timeout}s",
                retryable=True,
            )

        except httpx.RequestError as e:
            raise LLMProviderException(
                status_code=503,
                message=f"Sarvam network error: {str(e)}",
                retryable=True,
            )

        except Exception as e:
            log_ai_error(e, {"provider": "sarvam", "model": self.model})
            raise LLMProviderException(
                status_code=500,
                message=f"Unexpected Sarvam error: {str(e)}",
                retryable=False,
            )

    def _parse_json_response(self, response_text: str) -> Optional[Dict[str, Any]]:
        """
        Robust JSON parsing with multiple fallback strategies.
        
        Steps:
        1. Direct JSON parse
        2. Extract from markdown code blocks
        3. Find largest JSON object via regex
        4. Raise exception on total failure
        """
        # Step 1: Direct parse
        try:
            return json.loads(response_text.strip())
        except json.JSONDecodeError:
            pass

        # Step 2: Extract from markdown code blocks
        pattern = r'```(?:json)?\s*([\s\S]*?)\s*```'
        match = re.search(pattern, response_text)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                pass

        # Step 3: Find largest JSON object in string
        pattern = r'\{[\s\S]*\}'
        match = re.search(pattern, response_text)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass

        # Step 4: All parsing failed
        logger.error(
            f"❌ Sarvam JSON parsing failed. "
            f"Response preview: {response_text[:200]}"
        )
        raise LLMProviderException(
            status_code=500,
            message="Sarvam returned a response that could not be parsed as JSON",
            retryable=False,
        )

    def _extract_minimal_resume(self, resume: Resume) -> dict:
        """Extract only the content that needs tailoring to minimize tokens"""
        skills = resume.skills
        if isinstance(skills, list):
            skills_dict = {}
            chunk_size = 6
            for i in range(0, len(skills), chunk_size):
                chunk = skills[i:i + chunk_size]
                category = "Primary Skills" if i == 0 else f"Skills Set {i // chunk_size + 1}"
                skills_dict[category] = chunk
            skills = skills_dict

        return {
            "summary": resume.personalInfo.summary or "",
            "experiences": [
                {
                    "company": exp.company,
                    "description": exp.description,
                }
                for exp in resume.experience
            ],
            "projects": [
                {
                    "name": proj.name,
                    "highlights": (
                        proj.highlights
                        if proj.highlights
                        else (
                            [proj.description]
                            if isinstance(proj.description, str)
                            else []
                        )
                    ),
                }
                for proj in resume.projects
            ],
            "skills": skills if isinstance(skills, dict) else {},
        }

    def _merge_tailored_content(self, original: Resume, tailored: dict) -> Resume:
        """Merge tailored content back into original resume structure"""
        enhanced = original.model_copy(deep=True)

        if "summary" in tailored and tailored["summary"]:
            enhanced.personalInfo.summary = tailored["summary"]

        if "experiences" in tailored:
            tailored_exps = {
                exp["company"]: exp["description"]
                for exp in tailored["experiences"]
                if isinstance(exp, dict) and "company" in exp
            }
            for exp in enhanced.experience:
                if exp.company in tailored_exps:
                    desc = tailored_exps[exp.company]
                    if isinstance(desc, str):
                        exp.description = [
                            line.strip()
                            for line in desc.split("\n")
                            if line.strip()
                        ]
                    elif isinstance(desc, list):
                        exp.description = desc

        if "projects" in tailored:
            tailored_projs = {
                proj["name"]: proj.get("highlights", [])
                for proj in tailored["projects"]
                if isinstance(proj, dict) and "name" in proj
            }
            for proj in enhanced.projects:
                if proj.name in tailored_projs and tailored_projs[proj.name]:
                    highlights = tailored_projs[proj.name]
                    if isinstance(highlights, str):
                        proj.highlights = [
                            line.strip()
                            for line in highlights.split("\n")
                            if line.strip()
                        ]
                    elif isinstance(highlights, list):
                        proj.highlights = highlights

        if "skills" in tailored and tailored["skills"]:
            enhanced.skills = tailored["skills"]

        return enhanced

    def _calculate_ats_score(self, matched: list, missing: list) -> int:
        """Calculate ATS score based on keyword matching"""
        if not matched and not missing:
            return 75
        total = len(matched) + len(missing)
        if total == 0:
            return 75
        score = int((len(matched) / total) * 100)
        return max(0, min(100, score))

    async def _make_request_async(
        self, system_instruction: str, user_prompt: str
    ) -> str:
        """
        Internal async request helper for the tailoring pipeline.
        Sarvam uses a specific chat endpoint and different headers than OpenAI.
        """
        headers = {
            "api-subscription-key": self.api_key,
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": user_prompt},
            ],
            "max_tokens": 4096,
            "temperature": 0.3,
        }
        
        start_time = time.time()
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(self.chat_endpoint, headers=headers, json=payload)
            
            duration_ms = (time.time() - start_time) * 1000
            
            if response.status_code != 200:
                 raise LLMProviderException(status_code=response.status_code, message=response.text)
            
            data = response.json()
            response_text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            
            log_ai_request(self.model, len(user_prompt), len(response_text), duration_ms)
            return response_text
        except Exception as e:
            log_ai_error(e, {"model": self.model})
            raise LLMProviderException(message=str(e))

    async def tailor_resume(
        self, resume: Resume, job_description: str
    ) -> Optional[TailorResponse]:
        """
        Tailor resume using Sarvam AI via the simplified pipeline.
        Sarvam's 2B model is better suited for a single optimized prompt.
        """
        logger.info(
            f"🎯 Sarvam: Starting simplified tailoring for {resume.personalInfo.name}"
        )

        try:
            from services.tailoring_pipeline import run_simplified_tailoring
            
            response = await run_simplified_tailoring(
                resume,
                job_description,
                self._make_request_async
            )
            
            logger.info(f"✅ Sarvam: Simplified tailoring complete. Score: {response.atsScore}")
            return response

        except Exception as e:
            logger.error(f"❌ Sarvam: Pipeline failure: {e}")
            log_ai_error(e, {"model": self.model})
            raise LLMProviderException(
                status_code=500,
                message=f"Sarvam pipeline failed: {str(e)}",
            )


# Singleton instance
_sarvam_provider: Optional[SarvamProvider] = None


def get_sarvam_provider() -> Optional[SarvamProvider]:
    """
    Get or create the Sarvam provider singleton.
    Returns None if SARVAM_API_KEY is not configured.
    """
    global _sarvam_provider

    if not settings.SARVAM_API_KEY:
        logger.debug("Sarvam provider not configured (SARVAM_API_KEY missing)")
        return None

    if _sarvam_provider is None:
        try:
            _sarvam_provider = SarvamProvider()
        except Exception as e:
            logger.warning(f"⚠️ Failed to initialize Sarvam provider: {e}")
            return None

    return _sarvam_provider

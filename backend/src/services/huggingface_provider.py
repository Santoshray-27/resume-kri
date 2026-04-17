"""
HuggingFace Inference API Provider for resume tailoring.
Uses synchronous httpx.Client to match the existing provider interface.
Acts as tertiary fallback in the LLM Router chain: Gemini → Groq → HuggingFace → Sarvam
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
from prompts.tailoring import get_tailoring_prompt, add_json_enforcement
from services.base import BaseLLMProvider
from utils.logger import logger, log_ai_request, log_ai_error


class HuggingFaceProvider(BaseLLMProvider):
    """
    LLM Provider using HuggingFace Inference API.
    Implements the synchronous BaseLLMProvider interface.
    Uses httpx.Client (synchronous) for API calls.
    """

    BASE_URL = "https://api-inference.huggingface.co/models"

    def __init__(self):
        """Initialize HuggingFace provider with API credentials"""
        if not settings.HUGGINGFACE_API_KEY:
            raise ValueError("HUGGINGFACE_API_KEY not configured")

        self.api_key = settings.HUGGINGFACE_API_KEY
        self.model = settings.HUGGINGFACE_MODEL
        self.timeout = settings.HUGGINGFACE_TIMEOUT
        self.max_new_tokens = settings.HUGGINGFACE_MAX_TOKENS
        self.temperature = settings.HUGGINGFACE_TEMPERATURE

        logger.info(
            f"✅ HuggingFace provider initialized (model: {self.model})"
        )

    @property
    def provider_name(self) -> str:
        """Return the name of this provider"""
        return "HuggingFace"

    def _build_payload(self, prompt: str) -> dict:
        """
        Build the request payload for HuggingFace Inference API.
        Uses the [INST] ... [/INST] format for instruction-tuned models
        like Mixtral-8x7B-Instruct and Llama-3-Instruct.
        """
        return {
            "inputs": f"[INST] {prompt} [/INST]",
            "parameters": {
                "max_new_tokens": self.max_new_tokens,
                "temperature": self.temperature,
                "return_full_text": False,
                "do_sample": True,
            },
            "options": {
                "wait_for_model": True,
                "use_cache": False,
            }
        }

    def _make_request(self, prompt: str) -> str:
        """
        Make a synchronous HTTP request to HuggingFace Inference API.

        Args:
            prompt: The prompt string to send

        Returns:
            Generated text response string

        Raises:
            LLMRateLimitException: If API returns 429
            LLMProviderException: For all other API or network errors
        """
        url = f"{self.BASE_URL}/{self.model}"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = self._build_payload(prompt)

        logger.info(
            f"📤 Calling HuggingFace API "
            f"(model: {self.model}, timeout: {self.timeout}s)"
        )
        start_time = time.time()

        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(url, headers=headers, json=payload)

            duration_ms = (time.time() - start_time) * 1000
            logger.info(
                f"✅ HuggingFace API responded in {duration_ms:.0f}ms "
                f"(status: {response.status_code})"
            )

            # Handle error status codes
            if response.status_code == 429:
                raise LLMRateLimitException(
                    message=(
                        f"HuggingFace rate limit exceeded. "
                        f"Response: {response.text[:200]}"
                    ),
                )

            if response.status_code == 503:
                raise LLMProviderException(
                    status_code=503,
                    message=(
                        "HuggingFace model is loading. "
                        "Please try again in a few seconds."
                    ),
                )

            if response.status_code != 200:
                raise LLMProviderException(
                    status_code=response.status_code,
                    message=(
                        f"HuggingFace API error {response.status_code}: "
                        f"{response.text[:300]}"
                    ),
                )

            # Parse response
            result = response.json()

            # HuggingFace returns a list of generated objects
            if isinstance(result, list) and len(result) > 0:
                generated_text = result[0].get("generated_text", "")
            elif isinstance(result, dict):
                generated_text = result.get("generated_text", "")
            else:
                raise LLMProviderException(
                    status_code=500,
                    message=(
                        f"Unexpected HuggingFace response format: "
                        f"{type(result).__name__}"
                    ),
                )

            if not generated_text:
                raise LLMProviderException(
                    status_code=500,
                    message="HuggingFace returned empty generated text",
                )

            log_ai_request(
                model=self.model,
                prompt_length=len(prompt),
                response_length=len(generated_text),
                duration_ms=duration_ms,
            )

            return generated_text

        except (LLMRateLimitException, LLMProviderException):
            raise

        except httpx.TimeoutException:
            raise LLMProviderException(
                status_code=408,
                message=(
                    f"HuggingFace API timed out after {self.timeout} seconds"
                ),
            )

        except httpx.RequestError as e:
            raise LLMProviderException(
                status_code=503,
                message=f"HuggingFace network error: {str(e)}",
            )

        except Exception as e:
            log_ai_error(e, {"model": self.model, "prompt_length": len(prompt)})
            raise LLMProviderException(
                status_code=500,
                message=f"Unexpected HuggingFace error: {str(e)}",
            )

    def _parse_json_response(self, response_text: str) -> Optional[Dict[str, Any]]:
        """
        Parse JSON from HuggingFace response text.
        Handles direct JSON and JSON wrapped in markdown code blocks.

        Args:
            response_text: Raw text from HuggingFace

        Returns:
            Parsed dict or None if parsing fails
        """
        # Step 1: Try direct parse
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

        # Step 3: Find largest JSON object in text
        pattern = r'\{[\s\S]*\}'
        match = re.search(pattern, response_text)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass

        # Step 4: All parsing failed
        logger.error(
            f"❌ HuggingFace JSON parsing failed. "
            f"Response preview: {response_text[:300]}"
        )
        return None

    def _extract_minimal_resume(self, resume: Resume) -> dict:
        """
        Extract only the content sections that need tailoring.
        Reduces token usage significantly.
        """
        skills = resume.skills
        if isinstance(skills, list):
            chunk_size = 6
            skills_dict = {}
            for i in range(0, len(skills), chunk_size):
                chunk = skills[i:i + chunk_size]
                category = (
                    "Primary Skills" if i == 0
                    else f"Skills Set {i // chunk_size + 1}"
                )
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
                        else ([proj.description]
                              if isinstance(proj.description, str)
                              else [])
                    ),
                }
                for proj in resume.projects
            ],
            "skills": skills if isinstance(skills, dict) else {},
        }

    def _merge_tailored_content(
        self, original: Resume, tailored: dict
    ) -> Resume:
        """
        Merge tailored content from HuggingFace back into the original
        resume object. Preserves all fields not included in tailoring.
        """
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

    def _calculate_ats_score(
        self, matched: list, missing: list
    ) -> int:
        """Calculate ATS score from keyword match results"""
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
        Matches the signature required by run_multi_stage_tailoring.
        """
        # Combine system and user prompt for HF format
        combined_prompt = f"{system_instruction}\n\n{user_prompt}"
        return self._make_request(combined_prompt)

    async def tailor_resume(
        self, resume: Resume, job_description: str
    ) -> Optional[TailorResponse]:
        """
        Tailor a resume to match a job description using HuggingFace.
        Uses the 3-stage pipeline for high quality.

        Args:
            resume: The original Resume object
            job_description: Target job description text

        Returns:
            TailorResponse with enhanced resume content
        """
        logger.info(
            f"🎯 HuggingFace: Starting 3-Stage tailoring "
            f"for {resume.personalInfo.name}"
        )

        try:
            from services.tailoring_pipeline import run_multi_stage_tailoring
            
            response = await run_multi_stage_tailoring(
                resume,
                job_description,
                self._make_request_async
            )
            
            logger.info(
                f"✅ HuggingFace: 3-Stage tailoring complete. "
                f"Score: {response.atsScore}"
            )
            return response

        except Exception as e:
            logger.error(
                f"❌ HuggingFace: Pipeline failure: {e}"
            )
            log_ai_error(e, {"model": self.model})
            raise LLMProviderException(
                status_code=500,
                message=f"HuggingFace pipeline failed: {str(e)}",
            )


# Singleton instance
_huggingface_provider: Optional[HuggingFaceProvider] = None


def get_huggingface_provider() -> Optional[HuggingFaceProvider]:
    """
    Get or create the HuggingFace provider singleton.
    Returns None if HUGGINGFACE_API_KEY is not configured.
    This allows the router to skip this provider gracefully.
    """
    global _huggingface_provider

    if not settings.HUGGINGFACE_API_KEY:
        logger.debug(
            "⚠️  HuggingFace: HUGGINGFACE_API_KEY not set — provider disabled"
        )
        return None

    if _huggingface_provider is None:
        try:
            _huggingface_provider = HuggingFaceProvider()
        except Exception as e:
            logger.error(f"❌ Failed to initialize HuggingFace provider: {e}")
            return None

    return _huggingface_provider

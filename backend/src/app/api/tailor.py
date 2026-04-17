"""
AI Tailoring API endpoint - FULLY IMPLEMENTED
Optimizes resumes for specific job descriptions using Gemini AI
"""

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse

from app.config import settings
from models.resume import TailorRequest, TailorResponse, ErrorResponse
from services.router import get_llm_router
from utils.logger import logger, log_error
from utils import artifacts
from errors import ResumeValidationException, LLMAllProvidersFailedException

router = APIRouter()


@router.post(
    "/tailor",
    response_model=TailorResponse,
    status_code=status.HTTP_200_OK,
    summary="Tailor Resume",
    description="Optimize resume for a specific job description using LLM Orchestration (Gemini -> Groq -> Sarvam)",
    responses={
        200: {"model": TailorResponse, "description": "Successfully tailored resume"},
        400: {"model": ErrorResponse, "description": "Invalid request"},
        500: {"model": ErrorResponse, "description": "AI service error"},
        503: {"model": ErrorResponse, "description": "All AI providers unavailable"},
    },
)
async def tailor_resume(request: TailorRequest):
    """
    Tailor resume to match job description using Orchestrated LLMs
    
    This endpoint:
    1. Validates the resume and job description
    2. Uses the LLM Router (Orchestrator) to find an available provider
    3. Returns enhanced resume with suggestions
    """
    try:
        logger.info("=" * 80)
        logger.info(f"📨 New tailor request received (Orchestrated)")
        logger.info(f"   Resume ID: {request.resume.id}")
        logger.info(f"   Candidate: {request.resume.personalInfo.name}")
        logger.info("=" * 80)

        # 1. Explicit Validation for mandatory fields (Task-001)
        if not request.resume.personalInfo.name.strip():
            raise ResumeValidationException("Candidate name is required for tailoring.")
        if not request.resume.personalInfo.email.strip():
            raise ResumeValidationException("Candidate email is required for tailoring.")

        # Get LLM Router
        llm_router = get_llm_router()

        # Tailor resume
        logger.info("🤖 Sending request to LLM Router...")
        tailor_response = await llm_router.tailor_resume(
            resume=request.resume,
            job_description=request.jobDescription,
        )

        # Log success
        logger.info("=" * 80)
        logger.info("✅ Resume tailoring completed successfully")
        logger.info(f"   ATS Score: {tailor_response.atsScore}/100")
        logger.info(f"   Matched Keywords: {len(tailor_response.matchedKeywords)}")
        logger.info(f"   Missing Keywords: {len(tailor_response.missingKeywords)}")
        logger.info(f"   Suggestions: {len(tailor_response.suggestions)}")
        logger.info(f"   Changes Made: {len(tailor_response.changes)}")
        logger.info("=" * 80)

        # Log matched and missing keywords
        logger.info(f"Matched keywords: {', '.join(tailor_response.matchedKeywords[:10])}...")
        if tailor_response.missingKeywords:
            logger.info(
                f"Missing keywords: {', '.join(tailor_response.missingKeywords[:10])}..."
            )

        # Save tailored JSON artifact to a unique session folder
        session_path = artifacts.start_session(request.resume, request.targetRole)
        date_str = __import__("datetime").datetime.now().strftime("%Y-%m-%d")
        candidate_name = request.resume.personalInfo.name.replace(" ", "_")
        json_filename = f"{candidate_name}_Tailored_{date_str}.json"
        artifacts.save_json(session_path, tailor_response.model_dump_json(indent=2), json_filename)

        logger.info(f"🧾 Tailored resume JSON saved to: {session_path / json_filename}")

        return tailor_response

    except ResumeValidationException:
        raise
    except LLMAllProvidersFailedException:
        raise
    except ValueError as e:
        # Map ValueError to ResumeValidationException
        raise ResumeValidationException(message=str(e))
    except Exception as e:
        # Let global handler in main.py handle unexpected errors
        # but log it here for context
        logger.error(f"Unexpected error in tailor endpoint: {e}")
        raise


@router.get(
    "/tailor/status",
    status_code=status.HTTP_200_OK,
    summary="Check LLM Orchestration Status",
    description="Check availability of all configured LLM providers",
)
async def tailor_status():
    """
    Check availability of all configured LLM providers in the router
    """
    try:
        router = get_llm_router()
        available_providers = []
        unavailable_providers = []
        
        for provider in router.providers:
            # Basic configuration check (API key exists)
            # In a real app, we might do a light ping here
            if hasattr(provider, 'client') and provider.client is not None:
                available_providers.append(provider.provider_name)
            elif hasattr(provider, 'api_key') and provider.api_key:
                available_providers.append(provider.provider_name)
            else:
                unavailable_providers.append(provider.provider_name)

        return JSONResponse(
            content={
                "status": "online" if available_providers else "offline",
                "orch_strategy": settings.LLM_ROUTING_STRATEGY,
                "available_providers": available_providers,
                "unavailable_providers": unavailable_providers,
                "message": f"LLM Router active with {len(available_providers)} providers"
            }
        )
    except Exception as e:
        logger.error(f"LLM status check failed: {e}")
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "error",
                "error": str(e),
                "message": "LLM Router initialization failed"
            },
        )

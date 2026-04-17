"""
Health check API endpoint
Returns service status and connectivity to dependencies
"""

from fastapi import APIRouter, status, Request
from datetime import datetime

from models.resume import HealthResponse
from app.config import settings
from utils.logger import logger
from services.provider_health import get_health_tracker

router = APIRouter()

def check_llm_providers() -> dict:
    """
    Check configuration status and circuit breaker state of all LLM providers.
    Does NOT make actual API calls - only verifies configuration and recent health stats.
    """
    providers_status = {}

    # Define provider configs for iteration
    provider_configs = {
        "gemini": {
            "key": settings.GEMINI_API_KEY,
            "model": settings.GEMINI_MODEL,
            "role": "primary",
        },
        "groq": {
            "key": settings.GROQ_API_KEY,
            "model": settings.GROQ_MODEL,
            "role": "secondary",
        },
        "huggingface": {
            "key": getattr(settings, "HUGGINGFACE_API_KEY", ""),
            "model": getattr(settings, "HUGGINGFACE_MODEL", ""),
            "role": "tertiary",
        },
        "sarvam": {
            "key": settings.SARVAM_API_KEY,
            "model": settings.SARVAM_MODEL,
            "role": "quaternary",
        },
    }

    # Get circuit breaker status from health tracker
    health_tracker = get_health_tracker()
    circuit_status = health_tracker.get_all_status()

    for name, config in provider_configs.items():
        cb_info = circuit_status.get(name, {"state": "closed"})
        providers_status[name] = {
            "configured": bool(config["key"]),
            "model": config["model"] if config["key"] else None,
            "role": config["role"],
            "circuit_state": cb_info.get("state", "closed"),
            "consecutive_failures": cb_info.get("consecutive_failures", 0),
            "total_requests": (
                cb_info.get("total_successes", 0)
                + cb_info.get("total_failures", 0)
            ),
        }

    # Determine overall status
    configured_count = sum(1 for p in providers_status.values() if p["configured"])
    healthy_count = sum(
        1 for p in providers_status.values() 
        if p["configured"] and p["circuit_state"] == "closed"
    )

    overall = "healthy"
    if configured_count == 0:
        overall = "unhealthy"
    elif healthy_count == 0 and configured_count > 0:
        overall = "unhealthy"
    elif healthy_count < configured_count:
        overall = "degraded"

    return {
        "status": overall,
        "configured_count": configured_count,
        "healthy_count": healthy_count,
        "total_providers": len(providers_status),
        "providers": providers_status
    }


def check_document_engines(request: Request) -> dict:
    """
    Check availability of PDF and DOCX generation engines.
    Reads from app.state which is set during startup (TASK-002).
    """
    # PDF status from app.state (set by TASK-002 startup check)
    # Default to "unknown" if TASK-002 not yet implemented
    pdf_available = getattr(request.app.state, "pdf_available", None)
    
    if pdf_available is True:
        pdf_status = {"status": "available", "engine": "WeasyPrint"}
    elif pdf_available is False:
        pdf_status = {
            "status": "unavailable", 
            "engine": "WeasyPrint",
            "reason": "GTK3 runtime not installed"
        }
    else:
        # TASK-002 not yet implemented - assume available
        pdf_status = {"status": "unknown", "engine": "WeasyPrint"}
    
    # DOCX always available (python-docx has no system dependencies)
    docx_status = {"status": "available", "engine": "python-docx"}
    
    return {
        "pdf": pdf_status,
        "docx": docx_status
    }


def check_speech_providers() -> dict:
    """Check configuration and circuit state of all speech providers"""
    from services.provider_health import get_health_tracker

    providers_status = {}

    provider_configs = {
        "sarvam_speech": {
            "key": settings.SARVAM_API_KEY,
            "model": settings.SARVAM_SPEECH_MODEL,
            "role": "primary",
            "display_name": "Sarvam Speech",
        },
        "groq_whisper": {
            "key": settings.GROQ_API_KEY,
            "model": settings.GROQ_SPEECH_MODEL,
            "role": "secondary",
            "display_name": "Groq Whisper",
        },
        "huggingface_whisper": {
            "key": settings.HUGGINGFACE_API_KEY,
            "model": settings.HUGGINGFACE_SPEECH_MODEL,
            "role": "tertiary",
            "display_name": "HuggingFace Whisper",
        },
    }

    health_tracker = get_health_tracker()
    circuit_status = health_tracker.get_all_status()

    for key, config in provider_configs.items():
        cb_info = circuit_status.get(
            config["display_name"], {"state": "closed"}
        )
        providers_status[key] = {
            "configured": bool(config["key"]),
            "model": config["model"] if config["key"] else None,
            "role": config["role"],
            "circuit_state": cb_info.get("state", "closed"),
        }

    configured_count = sum(
        1 for p in providers_status.values() if p["configured"]
    )

    return {
        "status": "healthy" if configured_count > 0 else "unhealthy",
        "configured_count": configured_count,
        "total_providers": len(providers_status),
        "providers": providers_status,
    }


@router.get(
    "/health",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Health Check",
    description="Returns API health status and dependency information",
)
async def health_check(request: Request):
    """
    Comprehensive health check that verifies:
    - API is running
    - LLM provider configuration (Gemini, Groq, Sarvam)
    - Speech provider configuration (Sarvam, Groq, HuggingFace)
    - Document generation engines (PDF, DOCX)
    
    Does NOT make external API calls - only checks local configuration.
    """
    logger.info("Health check requested")
    
    # Check dependencies
    llm_status = check_llm_providers()
    speech_status = check_speech_providers()
    doc_status = check_document_engines(request)
    
    # Determine overall API status
    overall_status = "healthy"
    if llm_status["configured_count"] == 0 or speech_status["configured_count"] == 0:
        overall_status = "unhealthy"
    elif (llm_status["status"] == "degraded" or 
          speech_status["status"] == "unhealthy"):
        overall_status = "degraded"
    
    response = HealthResponse(
        status=overall_status,
        version="2.0.0",
        timestamp=datetime.now(),
        services={
            "api": {"status": "healthy"},
            "llm_providers": llm_status,
            "speech_providers": speech_status,
            "document_engines": doc_status,
        },
    )
    
    logger.info(f"Health check completed: status={overall_status}")
    return response


@router.get(
    "/ping",
    status_code=status.HTTP_200_OK,
    summary="Simple Ping",
    description="Simple endpoint to verify API is responsive",
)
async def ping():
    """Simple ping endpoint for quick health checks"""
    return {"ping": "pong", "timestamp": datetime.now()}

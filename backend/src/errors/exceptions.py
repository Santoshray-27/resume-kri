from typing import Dict, Optional, Any

class AppBaseException(Exception):
    """Base application exception with structured API metadata."""
    
    error_type: str = "internal_error"
    message: str = "An unexpected error occurred."
    status_code: int = 500
    retryable: bool = False

    def __init__(
        self, 
        message: Optional[str] = None, 
        error_type: Optional[str] = None, 
        status_code: Optional[int] = None,
        retryable: Optional[bool] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if message:
            self.message = message
        if error_type:
            self.error_type = error_type
        if status_code:
            self.status_code = status_code
        if retryable is not None:
            self.retryable = retryable
        self.details = details or {}
        super().__init__(self.message)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize exception to a dict for API responses."""
        return {
            "error": True,
            "error_type": self.error_type,
            "message": self.message,
            "retryable": self.retryable,
            "details": self.details,
        }


# --- LLM Exceptions ---

class LLMProviderException(AppBaseException):
    """Base for all LLM provider related errors."""
    error_type = "llm_provider_error"
    status_code = 502
    retryable = True

class LLMRateLimitException(LLMProviderException):
    """Raised when an LLM provider hits rate limits (429)."""
    error_type = "llm_rate_limit"
    message = "AI service is temporarily busy. Please try again in a few seconds."
    retryable = True

class LLMContextWindowException(LLMProviderException):
    """Raised when the prompt exceeds the model's context window."""
    error_type = "llm_context_window_exceeded"
    message = "The request is too large for the AI model to process."
    retryable = False

class LLMAllProvidersFailedException(AppBaseException):
    """Raised when the router fails to get a result from any provider."""
    error_type = "llm_all_providers_failed"
    message = "All AI providers are currently unavailable. Please try again later."
    status_code = 503
    retryable = True


# --- Document Generation Exceptions ---

class DocumentGenerationException(AppBaseException):
    """Base for all document generation related errors."""
    error_type = "document_generation_error"
    status_code = 500
    message = "Failed to generate document."

class WeasyPrintUnavailableException(DocumentGenerationException):
    """Raised when WeasyPrint (GTK) is missing on the system."""
    error_type = "pdf_engine_unavailable"
    message = "PDF generation is currently unavailable on this server. Please use DOCX export instead."
    status_code = 503

class TemplateNotFoundException(DocumentGenerationException):
    """Raised when a Jinja2 template is missing."""
    error_type = "template_not_found"
    message = "The requested resume template was not found."
    status_code = 404


# --- Scraper Exceptions ---

class ScraperException(AppBaseException):
    """Base for all job scraping related errors."""
    error_type = "scraper_error"
    status_code = 500
    message = "Failed to scrape job description."

class ScraperBlockedException(ScraperException):
    """Raised when a site blocks the scraper (403/CAPTCHA)."""
    error_type = "scraper_blocked"
    message = "The job posting site is blocking automated access. Please copy-paste the description manually."
    status_code = 403

class ScraperInvalidURLException(ScraperException):
    """Raised when the provided URL is malformed or unsupported."""
    error_type = "scraper_invalid_url"
    message = "The provided URL is invalid or from an unsupported site."
    status_code = 400


# --- Validation Exceptions ---

class ResumeValidationException(AppBaseException):
    """Raised when required resume fields are missing or invalid."""
    error_type = "validation_error"
    message = "Resume data is incomplete or invalid."
    status_code = 422


class SpeechException(AppBaseException):
    """Base exception for speech-to-text errors"""

    def __init__(
        self,
        message: str = "Speech processing failed",
        status_code: int = 500,
        retryable: bool = False,
        details: dict = None,
    ):
        super().__init__(
            error_type="speech_error",
            message=message,
            status_code=status_code,
            retryable=retryable,
            details=details or {},
        )


class SpeechUnsupportedFormatException(SpeechException):
    """Raised when audio format is not supported"""

    def __init__(self, format_received: str, supported_formats: list):
        super().__init__(
            message=(
                f"Unsupported audio format: '{format_received}'. "
                f"Supported formats: {', '.join(supported_formats)}"
            ),
            status_code=400,
            retryable=False,
            details={
                "format_received": format_received,
                "supported_formats": supported_formats,
            },
        )


class SpeechFileTooLargeException(SpeechException):
    """Raised when audio file exceeds maximum allowed size"""

    def __init__(self, size_mb: float, max_size_mb: int):
        super().__init__(
            message=(
                f"Audio file too large: {size_mb:.1f}MB. "
                f"Maximum allowed: {max_size_mb}MB"
            ),
            status_code=413,
            retryable=False,
            details={
                "size_mb": round(size_mb, 2),
                "max_size_mb": max_size_mb,
            },
        )


class SpeechAllProvidersFailedException(SpeechException):
    """Raised when all speech providers fail"""

    def __init__(self, details: dict = None):
        super().__init__(
            message="All speech transcription providers failed",
            status_code=503,
            retryable=True,
            details=details or {},
        )


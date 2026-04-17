from fastapi import Request
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from typing import Optional, Any, Dict
from utils.logger import logger

class AppError(Exception):
    """Base class for application exceptions"""
    def __init__(self, message: str, status_code: int = 500, details: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.details = details

class ValidationError(AppError):
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=422, details=details)

class AuthenticationError(AppError):
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, status_code=401)

class ForbiddenError(AppError):
    def __init__(self, message: str = "Permission denied"):
        super().__init__(message, status_code=403)

class NotFoundError(AppError):
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=404, details=details)

class RateLimitError(AppError):
    def __init__(self, message: str = "Too many requests"):
        super().__init__(message, status_code=429)

async def app_error_handler(request: Request, exc: AppError):
    logger.error(f"AppError: {exc.message} | Path: {request.url.path} | Details: {exc.details}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.__class__.__name__,
            "message": exc.message,
            "details": exc.details,
            "path": request.url.path
        }
    )

async def validation_error_handler(request: Request, exc: ValidationError):
    logger.error(f"ValidationError: {str(exc)} | Path: {request.url.path}")
    return JSONResponse(
        status_code=422,
        content={
            "error": "ValidationError",
            "message": "Input validation failed",
            "details": exc.errors() if hasattr(exc, 'errors') else str(exc),
            "path": request.url.path
        }
    )

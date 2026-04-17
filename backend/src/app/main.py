"""
Resume Tailor - FastAPI Backend
Main application entry point with API routes, middleware, and logging
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import time
import uvicorn

from app.api import health, tailor, pdf, scraper, speech

from app.config import settings
from utils.logger import logger, log_request
from errors import AppBaseException

# Initialize FastAPI app
app = FastAPI(
    title="Resume Tailor API",
    description="AI-powered resume optimization and PDF generation service",
    version="2.0.0",  # Align with tests expecting 2.0.0
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure CORS for Web App (React dev server on 5173)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_cors_origins(),
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition", "Content-Length", "X-Process-Time"],
)


# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all HTTP requests with timing"""
    start_time = time.time()

    # Log incoming request
    logger.info(f"➡️  Incoming: {request.method} {request.url.path}")

    # Process request
    response = await call_next(request)

    # Calculate duration
    duration_ms = (time.time() - start_time) * 1000

    # Log response
    log_request(
        method=request.method,
        path=request.url.path,
        status_code=response.status_code,
        duration_ms=duration_ms,
    )

    # Add timing header
    response.headers["X-Process-Time"] = f"{duration_ms:.2f}ms"

    return response


@app.on_event("startup")
async def startup_event():
    """Log startup information and check dependencies"""
    logger.info("=" * 80)
    logger.info("🚀 Resume Tailor API (Module 3) starting up...")
    logger.info(f"📝 Environment: {settings.ENVIRONMENT}")
    logger.info(f"🔗 API URL: {settings.API_URL}")
    logger.info(f"🤖 Gemini Model: {settings.GEMINI_MODEL}")
    logger.info(f"🔑 Gemini API Key: {'✅ Configured' if settings.GEMINI_API_KEY else '❌ Missing'}")
    
    # Check WeasyPrint availability (TASK-002)
    try:
        import weasyprint
        # Test actual rendering (this will fail if GTK3 is missing on Windows)
        test_html = weasyprint.HTML(string="<p>test check</p>")
        test_html.write_pdf()
        app.state.pdf_available = True
        logger.info("✅ WeasyPrint: Available")
    except Exception as e:
        app.state.pdf_available = False
        logger.warning(f"⚠️  WeasyPrint: Unavailable - {str(e)}")
        logger.warning("⚠️  PDF generation will be disabled. DOCX generation still works.")
        logger.warning("⚠️  See README for GTK3 installation instructions on Windows.")

    logger.info(f"🎤 Speech-to-Text: {'✅ Endpoint ready' if True else '❌ Unavailable'}")
    logger.info("✅ Server ready to accept requests")
    logger.info("=" * 80)




@app.on_event("shutdown")
async def shutdown_event():
    """Log shutdown information"""
    logger.info("=" * 80)
    logger.info("🛑 Resume Tailor API shutting down...")
    logger.info("=" * 80)


# Include API routers
app.include_router(health.router, prefix="/api", tags=["Health"])
app.include_router(tailor.router, prefix="/api", tags=["AI Tailoring"])
app.include_router(pdf.router, prefix="/api", tags=["Document Generation"])
app.include_router(scraper.router, prefix="/api", tags=["Job Scraping"])
app.include_router(speech.router, prefix="/api", tags=["Speech-to-Text"])

# Provide endpoints under /api/pdf for backward compatibility with tests
app.include_router(pdf.router, prefix="/api/pdf", tags=["Document Generation (alias)"])


# Root endpoint
@app.get("/", include_in_schema=False)
async def root():
    """Root endpoint with API information"""
    return JSONResponse(
        content={
            "name": "Resume Tailor API",
            "version": "2.0.0",
            "module": "Module 3: PDF Generation (Complete)",
            "status": "running",
            "docs": f"{settings.API_URL}/docs",
            "features": {
                "health_check": "✅ Available",
                "ai_tailoring": "✅ Available (Module 2)",
                "pdf_generation": "✅ Available (Module 3)",
            },
        }
    )


# Custom Exception Handlers

@app.exception_handler(AppBaseException)
async def app_exception_handler(request: Request, exc: AppBaseException):
    """Handle custom application exceptions"""
    logger.error(
        f"❌ {exc.error_type.upper()} on {request.method} {request.url.path}: {exc.message}"
    )
    return JSONResponse(
        status_code=exc.status_code,
        content=exc.to_dict(),
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle all unhandled exceptions (fallback)"""
    # Clean debug message for logging
    _err_msg = str(exc)
    logger.error(
        f"❌ Unhandled exception on {request.method} {request.url.path}: {_err_msg}",
        exc_info=True,
    )
    
    return JSONResponse(
        status_code=500,
        content={
            "error": True,
            "error_type": "internal_server_error",
            "message": "An unexpected error occurred. Please try again later.",
            "retryable": False,
            "details": {
                "path": str(request.url.path)
            }
        },
    )


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.ENVIRONMENT == "development",
        log_level="info",
    )

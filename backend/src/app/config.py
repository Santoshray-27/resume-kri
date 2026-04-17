"""
Configuration management using Pydantic Settings
Loads environment variables and provides typed configuration
"""

from pydantic_settings import BaseSettings
from typing import List, Union
import os
from pathlib import Path
from dotenv import load_dotenv

# Find .env file - go up from app/config.py to backend/.env
current_file = Path(__file__).resolve()
backend_dir = current_file.parent.parent.parent
env_path = backend_dir / '.env'

print(f"Looking for .env at: {env_path}")

if env_path.exists():
    load_dotenv(dotenv_path=env_path)
    print(f"Loaded .env from: {env_path}")
else:
    print(f"WARNING: .env file not found at: {env_path}")


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Environment
    ENVIRONMENT: str = "development"

    # API Configuration
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_URL: str = "http://localhost:8000"

    # CORS Configuration - accepts string or list
    CORS_ORIGINS: Union[str, List[str]] = "http://localhost:5173,http://localhost:5174,http://localhost:3000,http://127.0.0.1:5173"

    # Gemini AI Configuration (NEW google-genai package)
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.0-flash-exp"
    GEMINI_TEMPERATURE: float = 0.7
    GEMINI_MAX_TOKENS: int = 16384
    GEMINI_TIMEOUT: int = 30
    GEMINI_RETRY_ATTEMPTS: int = 3
    GEMINI_RETRY_DELAY: float = 1.0

    # Groq AI Configuration
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    GROQ_TEMPERATURE: float = 0.7
    GROQ_MAX_TOKENS: int = 16384

    # Sarvam AI Configuration
    SARVAM_API_KEY: str = ""
    SARVAM_MODEL: str = "sarvam-2b"
    SARVAM_BASE_URL: str = "https://api.sarvam.ai"

    # HuggingFace AI Configuration (Tertiary Fallback)
    HUGGINGFACE_API_KEY: str = ""
    HUGGINGFACE_MODEL: str = "mistralai/Mixtral-8x7B-Instruct-v0.1"
    HUGGINGFACE_TIMEOUT: int = 90
    HUGGINGFACE_MAX_TOKENS: int = 4096
    HUGGINGFACE_TEMPERATURE: float = 0.3

    # LLM Routing Strategy
    LLM_ROUTING_STRATEGY: str = "preference"  # preference, random, cost

    # LLM Router / Orchestration Configuration
    LLM_PROVIDER_TIMEOUT: int = 30  # seconds per provider attempt
    LLM_TOTAL_TIMEOUT: int = 90     # optional overall timeout

    # Circuit Breaker Configuration
    CIRCUIT_BREAKER_FAILURE_THRESHOLD: int = 3    # failures to trip
    CIRCUIT_BREAKER_WINDOW_SECONDS: int = 300     # 5 minute window
    CIRCUIT_BREAKER_COOLDOWN_SECONDS: int = 120   # 2 minute cooldown

    # Logging Configuration
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "console"

    # Request Configuration
    REQUEST_TIMEOUT: int = 60
    MAX_RESUME_SIZE: int = 5 * 1024 * 1024

    # Resume Template Styling
    RESUME_ACCENT_COLOR: str = "#1e3a5f"
    RESUME_FONT_FAMILY: str = "Roboto"
    RESUME_FONT_SIZE: int = 9

    # Open Resume Service (Legacy/Health Check)
    OPEN_RESUME_URL: str = "https://open-resume.com"
    OPEN_RESUME_API_TIMEOUT: int = 30
    OPEN_RESUME_FONT_FAMILY: str = "Inter"
    OPEN_RESUME_FONT_SIZE: int = 10
    OPEN_RESUME_THEME_COLOR: str = "#1e3a5f"
    OPEN_RESUME_DOCUMENT_SIZE: str = "LETTER"
    
    # Speech-to-Text Configuration
    SPEECH_MAX_FILE_SIZE_MB: int = 10
    SPEECH_MAX_DURATION_SECONDS: int = 180  # 3 minutes
    SPEECH_DEFAULT_LANGUAGE: str = "en-IN"
    SPEECH_SUPPORTED_FORMATS: str = "wav,mp3,m4a,webm,ogg,flac"
    SPEECH_PROVIDER_TIMEOUT: int = 30       # seconds per provider

    # Speech-to-Text Provider Models
    SARVAM_SPEECH_MODEL: str = "saarika:v2"
    GROQ_SPEECH_MODEL: str = "whisper-large-v3-turbo"
    HUGGINGFACE_SPEECH_MODEL: str = "openai/whisper-large-v3"

    class Config:

        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True

    def get_cors_origins(self) -> List[str]:
        """Convert CORS_ORIGINS to list if it's a string"""
        if isinstance(self.CORS_ORIGINS, str):
            return [origin.strip() for origin in self.CORS_ORIGINS.split(',')]
        return self.CORS_ORIGINS


# Create global settings instance
settings = Settings()

# Check for critical configuration
if not settings.GEMINI_API_KEY:
    print("WARNING: GEMINI_API_KEY not set in .env file. AI features will not work.")

print(f"Loaded configuration from: {env_path if env_path.exists() else 'Environment Variables'}")
print(f"Environment: {settings.ENVIRONMENT}")
print(f"CORS Origins: {settings.get_cors_origins()}")

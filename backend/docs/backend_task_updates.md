# Backend Task Updates

## TASK-001: Structured Exception Handling
**Status**: Completed  
**Date**: 2024-12-16 (Project Local Time)

### Changes Overview
- Replaced generic global exception handling with a structured, hierarchical system.
- Standardized error responses across all API endpoints (Tailor, PDF, Scraper).
- Improved frontend visibility into failures (retryable flags, error types).

### Files Modified
- `backend/src/errors/exceptions.py` [NEW]
- `backend/src/errors/__init__.py` [NEW]
- `backend/src/models/resume.py` (Updated `ErrorResponse` model)
- `backend/src/app/main.py` (Added global exception handlers)
- `backend/src/app/api/tailor.py`
- `backend/src/app/api/pdf.py`
- `backend/src/app/api/scraper.py`

### New Exception Classes
- **AppBaseException**: Root of all custom errors.
- **LLM Exceptions**: `LLMRateLimitException`, `LLMAllProvidersFailedException`.
- **Document Exceptions**: `DocumentGenerationException`.
- **Scraper Exceptions**: `ScraperBlockedException`, `ScraperInvalidURLException`.
- **Validation Exceptions**: `ResumeValidationException`.

### New Response Structure
All errors now return:
```json
{
  "error": true,
  "error_type": "string",
  "message": "Human readable message",
  "retryable": boolean,
  "details": {}
}
```

### Compatibility Notes
- Existing `ErrorResponse` was updated. While the field names changed slightly (e.g., `error` is now a boolean `true`), the `message` and `details` fields remain for backward compatibility with basic error parsing.
- Frontend components should be updated to check `error_type` for specific logic (e.g., prompting for manual JD paste on `scraper_blocked`).

---

## TASK-002 — WeasyPrint Windows Dependency Issue
**Status**: Completed  
**Date**: 2024-12-16 (Project Local Time)

### Changes Overview
- Added a startup dependency check for WeasyPrint in `main.py`.
- Implemented a graceful degradation guard in the PDF API.
- Updated health check to report status of both PDF and DOCX engines.
- Created a comprehensive README with GTK3 installation instructions.

### Files Modified
- `backend/src/app/main.py`: Added `startup_event` check for WeasyPrint.
- `backend/src/app/api/pdf.py`: Added availability guard in `generate_pdf`.
- `backend/src/app/api/health.py`: Updated `/api/health` to report engine status.
- `backend/README.md`: [NEW] GTK3 installation guide.

### Behavior
- **Systems with GTK3**: PDF and DOCX both available.
- **Systems without GTK3 (Windows/Linux)**:
  - Startup logs warning instead of crashing.
  - PDF API returns `HTTP 503` with a helpful message.
  - DOCX API remains fully available.
  - Health check reports `pdf_engine: unavailable`.

### Technical Details
---

## TASK-003 — Fix Health Check 308 Redirect Issue (COMPLETED)

### Changes Made
- Removed broken `check_open_resume_service()` function that pinged external URL
- Removed dependency on `https://open-resume.com` (was causing 308 redirects)
- Added comprehensive LLM provider configuration check (Gemini, Groq, Sarvam)
- Added document engine status check (PDF via WeasyPrint, DOCX via python-docx)
- Health endpoint now returns structured status: healthy/degraded/unhealthy
- No external API calls made during health check (faster, more reliable)

### Files Modified
- `backend/src/app/api/health.py` (complete refactor of health_check)
- `backend/src/models/resume.py` (improved HealthResponse documentation)
- `backend/docs/backend_task_updates.md` (updated with TASK-003 status)

### New Health Status Logic
- **healthy**: All systems operational (at least one LLM provider and all doc engines OK)
- **degraded**: Working but suboptimal (e.g., some LLM providers not configured)
- **unhealthy**: Critical issue (e.g., no LLM providers configured)

### Backward Compatibility
- `/api/ping` endpoint unchanged
- `HealthResponse` model still uses generic `services` dict
- HTTP status code still 200 (status indicated in response body)

### Removed Dependencies
- No longer pings `OPEN_RESUME_URL` (legacy)
- `httpx` import removed from `health.py`

---

## TASK-004 — Fix Abstract Base Classes (COMPLETED)

### Changes Made
- Replaced `pass` with `raise NotImplementedError` in `BaseLLMProvider` abstract methods
- Added descriptive error messages that include the class name for debugging
- Enhanced docstrings with `Raises` documentation
- Checked `template_document_generator.py` for similar patterns

### Files Modified
- `backend/src/services/base.py` (abstract method stubs fixed)

### Files Inspected (No Changes Needed)
- `backend/src/services/template_document_generator.py` (concrete implementation, no abstract stubs)

### Technical Detail
- `@abstractmethod` + `raise NotImplementedError` provides double enforcement
- ABC prevents instantiation of incomplete subclasses
- NotImplementedError catches edge cases in dynamic class creation or mocking
- Error messages include `self.__class__.__name__` for clear debugging

### Impact
- No behavioral change for existing working providers (Gemini, Groq, Sarvam)
- Any future provider that forgets to implement a method will get a clear error
- Better development experience when adding new providers
---

## TASK-006 — Remove Mock Fallback from Rate Limit Handler (COMPLETED)

### Changes Made
- Removed `_build_mock_tailor_response` function entirely from `gemini.py`.
- Removed all code paths that called the mock function.
- Removed `use_mock` variable and all references to it.
- `_make_request` now raises exceptions instead of returning `None`:
  - Rate limit → raises `LLMRateLimitException`.
  - Timeout → raises `LLMProviderException` (status 408).
  - All retries exhausted → raises `LLMProviderException` (status 500).
- `_tailor_resume_with_retry` no longer catches failures silently:
  - JSON parse failure → raises `LLMProviderException`.
  - Processing failure → raises `LLMProviderException`.
- Updated `router.py` to raise `LLMAllProvidersFailedException` when all providers fail (instead of returning `None`).
- Updated method docstrings to document exception behavior.

### Files Modified
- `backend/src/services/gemini.py` (mock removal + exception raising)
- `backend/src/services/router.py` (fail-all path and logging improvements)

### Behavioral Change
**Before:**
- Gemini rate limited → returns fake mock data to user.
- User sees "tailored" resume that is actually unchanged.
- Router thinks Gemini succeeded, never tries Groq/Sarvam.

**After:**
- Gemini rate limited → raises `LLMRateLimitException`.
- Router catches exception → tries Groq.
- Groq fails → tries Sarvam.
- All fail → raises `LLMAllProvidersFailedException`.
- User sees clear error message: "All AI providers are currently unavailable".
- No fake data ever reaches the user.

### Impact
- Users may see more errors temporarily if all providers are down.
- This is correct behavior — honest errors are better than fake data.
- TASK-027 (Mock LLM Mode) will add a proper development-only mock later.

---

## TASK-007 — Add HuggingFace Provider (COMPLETED)

### Changes Made
- Added `HUGGINGFACE_API_KEY`, `HUGGINGFACE_MODEL`, `HUGGINGFACE_TIMEOUT`, `HUGGINGFACE_MAX_TOKENS`, and `HUGGINGFACE_TEMPERATURE` to `config.py`.
- Added HuggingFace configuration section to `.env.example`.
- Created `backend/src/services/huggingface_provider.py` with a synchronous implementation using `httpx.Client`.
- Refactored `LLMRouter` to include `_try_add_provider` for safe registration and inserted HuggingFace as the tertiary provider.
- Updated the health check in `health.py` to report status for four providers (Gemini, Groq, HuggingFace, Sarvam).

### Files Modified/Created
- `backend/src/app/config.py` (added HuggingFace settings)
- `backend/.env.example` (added HuggingFace section)
- `backend/src/services/huggingface_provider.py` (NEW FILE)
- `backend/src/services/router.py` (integrated HuggingFace)
- `backend/src/app/api/health.py` (updated provider status)

### New Provider Chain Order
1.  **Gemini** (Primary)
2.  **Groq** (Secondary)
3.  **HuggingFace** (Tertiary) — **NEW**
4.  **Sarvam** (Quaternary)

### Technical Details
- **Sync Implementation**: Used `httpx.Client` to match the existing synchronous `BaseLLMProvider` interface.
- **Resilient Parsing**: Implemented specific logic to extract JSON from HuggingFace responses, including markdown block handling and quote repair heuristics.
- **Failover Logic**: The router now skips unconfigured providers gracefully instead of failing during initialization.

### Impact
- Higher reliability for users; if Gemini and Groq are both rate-limited or down, HuggingFace provides a high-quality fallback.
- No behavioral change for existing healthy providers.

---

## TASK-008 — Rebuild LLMRouter with Proper Failover Logic (COMPLETED)

### Changes Made
- Updated provider chain order: Gemini (Primary) → Groq (Secondary) → HuggingFace (Tertiary) → Sarvam (Quaternary).
- Implemented strict sequential failover with per-provider timeouts.
- Router now records structured provider failure reasons (timeouts, rate limits, exceptions) for debugging.
- Router now raises `LLMAllProvidersFailedException` if all providers fail (instead of returning `None`), including the full error history in results.
- Router now appends `"AI content generated by {provider_name}"` to `TailorResponse.changes` on success for auditing.
- Added `LLM_PROVIDER_TIMEOUT` (default 30s) and `LLM_TOTAL_TIMEOUT` (default 90s) configuration settings.
- Refactored `tailor_resume` in the router to be `async`, using `asyncio.wait_for` and `asyncio.to_thread` for sync providers.
- Updated `tailor.py` endpoint to `await` the router call.

### Files Modified
- `backend/src/services/router.py` (complete refactor)
- `backend/src/app/api/tailor.py` (updated to async call)
- `backend/src/app/config.py` (new timeout settings)
- `backend/.env.example` (new timeout settings)

### Behavioral Change
**Before:**
- Random/unstructured failover logic.
- Silent errors returning `None`.
- Primary success not always guaranteed to be fastest/most reliable.
- Synchronous calls blocking event loop.

**After:**
- **Asynchronous & Non-blocking**: The router now runs fully async, preventing the API from blocking other requests while waiting for slow LLM responses.
- **Strict Chain of Command**: Respects the Gemini → Groq → HuggingFace → Sarvam priority order.
- **Enforced Timeouts**: If a provider is slow, the router cuts it off precisely at `LLM_PROVIDER_TIMEOUT` and moves to the next candidate.
- **Rich Failure Analysis**: If a total failure occurs, the API returns a list of exactly what went wrong with every provider tried.

### Impact
- Significant improvement in multi-provider orchestration.
- Foundation laid for TASK-010 (Circuit Breakers).
- Better visibility into why a specific provider was used or skipped.

---

## TASK-009 — Finalize Sarvam Provider Integration (COMPLETED)

### Changes Made
- Completely rewrote `sarvam_provider.py` with correct Sarvam AI API integration.
- Updated auth to use `api-subscription-key` header (not Bearer token).
- Updated endpoint to `/v1/chat/completions` (OpenAI-compatible chat format).
- Updated model to `sarvam-2b`.
- Implemented `async def tailor_resume` and `async def _make_request` for better performance.
- Added robust JSON parsing (3-step fallback strategy).
- Added proper exception raising pattern (`LLMRateLimitException`, `LLMProviderException`).
- Updated `config.py` with correct model defaults and `SARVAM_BASE_URL`.

### Files Modified
- `backend/src/services/sarvam_provider.py` (complete rewrite)
- `backend/src/app/config.py` (defaults updated)
- `backend/.env.example` (Sarvam section added)

### API Details
- **Base URL**: `https://api.sarvam.ai`
- **Endpoint**: `POST /v1/chat/completions`
- **Auth**: `api-subscription-key` header
- **Model**: `sarvam-2b`
- **Format**: OpenAI-compatible chat completions

### Provider Chain
Sarvam remains the quaternary (fourth) fallback:
**Gemini → Groq → HuggingFace → Sarvam**

### Impact
- Full integration of the quaternary fallback provider.
- Improved reliability for Indian region-specific processing.
- Transitioned another provider to native `async` implementation.

---

## TASK-010 — Provider Health Tracking and Circuit Breaker (COMPLETED)

### Changes Made
- Created `backend/src/services/provider_health.py` with an in-memory circuit breaker implementation.
- Integrated the health tracker into the `LLMRouter` failover loop.
- The router now automatically skips providers that have failed 3 times within a 5-minute window (Circuit OPEN).
- Circuits automatically transition to `HALF_OPEN` after a 2-minute cooldown, allowing a single test request to check for recovery.
- Successes reset the circuit to `CLOSED` immediately.
- Enhanced the `/api/health` endpoint to show real-time circuit states, failure counts, and total request volume for all providers.
- Added circuit breaker configuration settings to `config.py`.

### Files Created
- `backend/src/services/provider_health.py`

### Files Modified
- `backend/src/services/router.py` (circuit breaker integration)
- `backend/src/app/api/health.py` (circuit status reporting)
- `backend/src/app/config.py` (new settings)
- `backend/.env.example` (new settings)

### Circuit Breaker Logic
1. **CLOSED**: Provider is healthy. Requests flow normally.
2. **OPEN**: Provider reached failure threshold (3 failures in 300s). All requests are skipped for the cooldown period (120s).
3. **HALF_OPEN**: Cooldown expired. One "test" request is allowed through.
   - If test succeeds → `CLOSED`
   - If test fails → `OPEN` (resets cooldown)

### Impact
- **Instant Failover**: Dead providers are skipped immediately without waiting for a 30s timeout on every request.
- **Self-Healing**: Automated recovery without manual intervention or restarts.
- **Observability**: Real-time health monitoring of the entire LLM pool via the standard health dashboard.

---

## TASK-011 — Design Speech-to-Text API Endpoint (COMPLETED)

### Changes Made
- Created `backend/src/app/api/speech.py` with transcribe endpoint
- Created `backend/src/services/speech/` package (stub for TASK-012)
  - `base_speech_provider.py`: Abstract base class
  - `speech_router.py`: Orchestration stub
  - `__init__.py`: Package exports
- Added `TranscriptResult` and `SpeechTranscribeResponse` models to `resume.py`
- Added speech exception types to `exceptions.py`:
  - `SpeechException`
  - `SpeechUnsupportedFormatException`
  - `SpeechFileTooLargeException`
  - `SpeechAllProvidersFailedException`
- Added speech configuration to `config.py`
- Registered speech router in `main.py`

### New Endpoints
- `POST /api/speech/transcribe` — Upload audio, receive transcript
- `GET /api/speech/status` — Check speech service availability

### Files Created
- `backend/src/app/api/speech.py`
- `backend/src/services/speech/__init__.py`
- `backend/src/services/speech/base_speech_provider.py`
- `backend/src/services/speech/speech_router.py`

### Files Modified
- `backend/src/app/main.py` (router registration)
- `backend/src/models/resume.py` (new speech models)
- `backend/src/errors/exceptions.py` (speech exceptions)
- `backend/src/app/config.py` (speech settings)

### Current State
- Endpoint is live and accepts requests
- File validation works (format + size checks)
- Returns HTTP 503 with clear message until TASK-012 adds providers
- TASK-012 will add: Sarvam, Groq Whisper, HuggingFace Whisper providers

### API Contract (for Flutter integration)
POST /api/speech/transcribe
Content-Type: multipart/form-data
Fields:
  - audio_file: binary (required)
  - language: string (optional, default: "en-IN")

Response:
{
  "success": true,
  "data": {
    "transcript": "transcribed text here",
    "language": "en-IN",
    "confidence": 0.95,
    "duration_seconds": 12.4,
    "provider_used": "Sarvam",
    "word_count": 42
  },
  "message": "Transcription successful"
}

---

## TASK-012 — Implement Speech Service with Provider Fallback (COMPLETED)

### Changes Made
- Implemented three concrete speech providers.
- Updated speech router with real failover logic.
- Integrated circuit breaker for speech providers.
- Added speech provider model configuration.
- Updated health endpoint to report speech provider status.

### Files Created
- `backend/src/services/speech/sarvam_speech_provider.py` (Saarika v2)
- `backend/src/services/speech/groq_speech_provider.py` (Whisper Large v3 Turbo)
- `backend/src/services/speech/huggingface_speech_provider.py` (Whisper Large v3)

### Files Modified
- `backend/src/services/speech/speech_router.py` (real failover implementation)
- `backend/src/services/speech/__init__.py` (provider exports)
- `backend/src/app/api/health.py` (speech provider status)
- `backend/src/app/config.py` (speech model configs)
- `backend/.env.example` (speech model configs)

### Provider Chain
1. **Sarvam Speech** (primary) — Best for Indian English/languages.
2. **Groq Whisper** (secondary) — Fast, accurate, generous free tier.
3. **HuggingFace Whisper** (tertiary) — Open source fallback.

### Provider Details
| Provider | Model | API Type | Auth |
|----------|-------|----------|------|
| Sarvam | saarika:v2 | REST multipart | api-subscription-key |
| Groq | whisper-large-v3-turbo | Official SDK | Bearer (SDK handles) |
| HuggingFace | openai/whisper-large-v3 | REST raw bytes | Bearer |

### Features
- Per-provider timeout (configurable, default 30s).
- Circuit breaker integration (auto-skip failing providers).
- Structured error reporting with retry guidance.
- Language code mapping per provider (BCP-47 → provider format).

### Endpoint Behavior Now
POST `/api/speech/transcribe` now:
- Returns 200 with transcript on success.
- Falls back through providers automatically.
- Returns 503 with detailed errors if all fail.
- Skips circuit-broken providers.

---

## TASK-013 — Add Audio Processing Utilities (COMPLETED)

### Changes Made
- Created `backend/src/utils/audio_utils.py` with comprehensive audio utilities.
- Added `pydub>=0.25.1` to `requirements.txt`.
- Integrated audio validation into the speech endpoint.
- Added `ffmpeg` installation guide to `README.md`.

### Files Created
- `backend/src/utils/audio_utils.py`

### Files Modified
- `backend/src/app/api/speech.py` (improved validation using audio_utils)
- `backend/requirements.txt` (pydub added)
- `backend/README.md` (ffmpeg installation guide)

### Features Implemented
| Feature | Requires ffmpeg? | Behavior without ffmpeg |
|---------|-----------------|------------------------|
| File size check | No | Always works |
| Format validation | No | Always works |
| Magic byte check | No | Always works |
| Duration check | Yes | Skipped with warning |
| Format conversion | Yes | Skipped, original sent |
| Audio normalization | Yes | Skipped, original sent |

### Magic Byte Validation
Audio files are now validated by their actual binary signature, not just 
file extension. This catches renamed files and corrupted uploads.

### Graceful Degradation
Following the WeasyPrint/GTK3 pattern (TASK-002):
- Server starts without ffmpeg.
- Duration checks are skipped if ffmpeg is unavailable.
- `/api/speech/status` reports pydub availability.
- Warnings are logged at startup and upon first validation call.

### Integration Points
- `validate_audio_file()` called from `speech.py` endpoint.
- `is_pydub_available()` exposed in `/api/speech/status`.
- `convert_to_wav()` and `normalize_audio()` available for future use 
  by speech providers if needed.


# Resume Builder - Backend Audit Report

## 1. Current System Architecture
The application backend is built using a modern, asynchronous Python stack emphasizing reliability, scalability, and clean abstractions.

### Core Technologies
*   **API Framework**: **FastAPI** coupled with Uvicorn for high-performance async request handling.
*   **Data Validation**: **Pydantic** models ensure strict type safety and schema validation for frontend payloads.
*   **Logging**: **Loguru** for structured, timestamped console and file logging.

### Architectural Patterns
*   **LLM Orchestration (Failover Strategy)**: Implemented an `LLMRouter` that manages multiple AI providers. It uses a **Sequential Fallback Strategy**: `Gemini` (Primary) → `Groq` (Secondary) → `Sarvam` (Tertiary). All providers adhere to a `BaseLLMProvider` interface to guarantee standard input/output.
*   **Template-Driven Document Generation**: Abstracted manual PDF/DOCX building into a `TemplateDocumentGenerator`. It leverages **Jinja2** HTML templates to ensure 100% visual parity between file formats.

## 2. User Flow (Backend Perspective)
1.  **System Initialization & Health Check**: 
    The frontend frequently polls `/api/health`. The backend verifies the FastAPI status, LLM availability (verifying API keys), and Document engine readiness.
2.  **AI Resume Tailoring (`/api/tailor`)**:
    *   **Validation**: The payload (Resume JSON + Job Description) is validated. Mandatory fields like Name/Email are checked.
    *   **Routing**: The request is handed to the `LLMRouter`.
    *   **Execution**: The Router iterates through the active LLM providers. If Gemini hits a `429 Rate Limit` or `404`, it automatically fails over to Groq without exposing the error to the user.
    *   **Response**: Returns the optimized JSON resume, an ATS Score, and missing/matched keyword analysis.
3.  **Document Export (`/api/generate-pdf` & `/api/generate-docx`)**:
    *   **Payload formatting**: Maps the JSON profile into a Jinja2 compatible structure, categorizing raw skills into buckets (Frontend, Backend, etc.).
    *   **Processing**: 
        *   **PDF**: Renders the HTML template and pipes it to WeasyPrint to output a styled PDF.
        *   **DOCX**: Uses `python-docx` to programmatically build an editable Word document with native tables mirroring the styling of the PDF.
    *   **Fulfillment**: Streams the document back to the user via a downloadable `Blob` response.

## 3. Detailed File Structure
```text
backend/
├── src/
│   ├── app/
│   │   ├── api/
│   │   │   ├── health.py        # Health diagnostics & provider checks
│   │   │   ├── pdf.py           # Export endpoints (generate-pdf / docx)
│   │   │   └── tailor.py        # Invokes the LLM Router for AI adjustments
│   │   ├── config.py            # Env variables, Model selection, Routing logic
│   │   └── main.py              # FastAPI app registration & CORS config
│   ├── models/
│   │   └── resume.py            # Pydantic schemas (Resume, PersonalInfo, etc.)
│   ├── services/
│   │   ├── base.py              # BaseLLMProvider abstract interface
│   │   ├── gemini.py            # Gemini SDK Implementation (google-genai)
│   │   ├── groq_provider.py     # Groq SDK Implementation
│   │   ├── router.py            # LLMRouter (The failover multiplexer)
│   │   ├── sarvam_provider.py   # Sarvam AI REST Implementation
│   │   └── template_document_generator.py # Unified WeasyPrint/docx generator
│   └── utils/
│       ├── artifacts.py         # Local JSON persistence/versioning
│       └── logger.py            # Loguru setup rules
├── templates/
│   └── resume_template_professional.html # Jinja2 HTML layout file
├── requirements.txt             # Dependency constraints
└── .env                         # API Keys (Gemini, Groq, Sarvam)
```

## 4. Known Issues / Action Items
1.  **WeasyPrint Windows Dependency**: WeasyPrint relies on a system-level GTK3 dependency (`libgobject-2.0-0`) which is missing in the current Windows environment. A fallback engine or GTK installation is required for PDFs to render correctly locally.
2.  **Sarvam Endpoints**: Sarvam is integrated via generic HTTPX POSTs. It needs to be updated with their exact tailoring payload once their document processing specs are finalized.
3.  **Health Check 308**: An old dependency route check to `open_resume` is returning an HTTP 308 redirect logic error inside `/api/health`.

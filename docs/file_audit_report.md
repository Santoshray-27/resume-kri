# File Audit Report: Detailed Codebase Walkthrough

This report provides a detailed breakdown of the files in the ResumeForge Pro project, explaining their specific roles and responsibilities.

## 1. Backend Structure (`/backend`)

### Core Files
- `src/app/main.py`: The entry point of the FastAPI application. It initializes the app, configures CORS, includes all API routers, and sets up global middleware.
- `src/database.py`: Handles the SQLAlchemy engine creation and provides the `get_db` dependency for database session management.
- `src/app/config.py`: Loads environment variables and defines global configuration settings (API keys, DB URLs).
- `src/app/exceptions.py`: Custom exception handlers for consistent API error responses.

### API Endpoints (`src/app/api/`)
- `auth.py`: Handles user registration, login, and token generation (JWT).
- `resume.py`: Manages resume CRUD operations (Create, Read, Update, Delete).
- `tailor.py`: The core AI optimization endpoint. Orchestrates the flow from job description to tailored resume data.
- `pdf.py`: Handles PDF generation requests, interacting with document services.
- `scraper.py`: Contains logic to extract job descriptions from external URLs.
- `linkedin.py`: Specific scraper optimizations and integrations for LinkedIn job posts.
- `applications.py`: Manages the application tracker (status updates, notes).
- `health.py`: Simple heartbeat endpoint to verify service availability.
- `admin.py`: Administrative utilities and user management.

### Models & Schemas (`src/models/`, `src/schemas/`)
- `models/db_models.py`: Defines the SQLAlchemy database tables (Users, Resumes, Applications).
- `models/resume.py`: Pydantic models for the complex hierarchical structure of a resume.
- `schemas/auth.py`: Request/Response models for authentication.
- `schemas/tailor.py`: Validation models for the tailoring request payload.

### Services & AI (`src/services/`, `src/prompts/`)
- `services/gemini.py`: The integration layer for Google Gemini AI. Handles prompt construction and model interaction.
- `services/document_generator.py`: Orchestrates the creation of PDF and DOCX files.
- `services/template_document_generator.py`: Uses Jinja2 templates to render resumes into HTML/CSS before PDF conversion.
- `services/pdf_client.py`: Low-level client for interacting with PDF rendering tools (WeasyPrint).
- `prompts/tailoring.py`: Stores the complex prompt templates used to instruct the AI on how to optimize resumes.

---

## 2. Frontend Structure (`/web-frontend`)

### Core & Layout
- `src/main.tsx`: React entry point that bootstraps the application and renders the root component.
- `src/App.tsx`: The main router file. Defines all public and protected routes (Dashboard, Tailor, etc.) and global layouts.
- `src/App.css` & `src/index.css`: Global styles and Tailwind utility injections.

### Pages (`src/pages/`)
- `Dashboard.tsx`: The primary user landing page showing an overview of resumes and recent activity.
- `ResumeManager.tsx`: The interface for creating, editing, and managing base resumes.
- `Tailor.tsx`: The step-by-step wizard for tailoring a resume to a specific job description.
- `JobScraper.tsx`: UI for providing a job URL and viewing extracted details.
- `Login.tsx` & `Register.tsx`: Authentication forms with validation.
- `History.tsx`: A log of previous tailoring sessions and generated documents.
- `Settings.tsx`: User profile management and account settings.

### Components (`src/components/`)
- `ResumePreview.tsx`: The interactive "Paper-like" previewer that displays high-fidelity resume renders.
- `Sidebar.tsx`: Navigation menu for the dashboard.
- `Topbar.tsx`: Header containing user profile, notifications, and global search.
- `UI.tsx`: A library of base UI components (Buttons, Inputs, Modals) built with Tailwind.
- `Feedback.tsx`: System-wide toast notifications and feedback messages.
- `CircularProgress.tsx`: Visual indicator for ATS scores and loading states.

### State & API (`src/store/`, `src/lib/`)
- `store/appStore.ts`: The central Zustand store managing global state (User, Active Resume, Tailoring state).
- `lib/api.ts`: A centralized Axios instance with interceptors for auth tokens and base URL configuration.
- `types/resume.ts`: TypeScript interfaces mirroring the backend resume structures for type-safe frontend development.

---

## 3. Browser Extension (`/extension`)

- `manifest.json`: Configuration file for the Chrome extension, defining permissions and script entry points.
- `background/background.js`: A service worker that handles cross-origin requests and communicates with the ResumeForge backend.
- `content/scraper.js`: Scripts that run on LinkedIn/Indeed pages to extract job description text from the DOM.
- `popup/popup.html` & `popup/popup.js`: The small UI window that appears when clicking the extension icon, allowing quick tailoring.

---

## 4. Documentation & Tools
- `docs/audit_report.md`: High-level system architecture and module overview.
- `REMOD_TESTING.md` / `TESTING_REPORT.md`: Logs of manual and automated test results.
- `reproduce_issue.py`: A utility script to simulate specific backend scenarios for debugging.
- `debug_weasyprint.py`: A helper script for testing PDF rendering issues in isolation.

---

*Report generated on: 2026-04-17*

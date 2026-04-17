# Project Audit Report: ResumeForge Pro

## 1. Overview
ResumeForge Pro is a next-generation, full-stack platform designed to revolutionize the resume creation and optimization process. It leverages advanced AI (Google Gemini) to provide users with intelligent suggestions, automated resume tailoring based on job descriptions, and high-fidelity document generation. The platform is built with a decoupled architecture, ensuring scalability, maintainability, and a premium user experience.

## 2. Architecture
The system follows a modern **Client-Server Architecture**:

- **Frontend (Client)**: A high-performance, single-page application (SPA) built with React and Vite. It communicates with the backend via a RESTful API.
- **Backend (Server)**: A robust Python service powered by FastAPI, handling business logic, AI integrations, and document processing.
- **Browser Extension**: A Chrome-compatible extension (Manifest V3) for on-the-fly job description scraping and quick-access tailoring.
- **Database**: A relational database (SQLite in current deployment) managed by SQLAlchemy ORM, ensuring data consistency and structured storage.
- **External Integrations**:
    - **Google Gemini AI**: Powering the resume enhancement and tailoring engine.
    - **WeasyPrint**: Converting HTML/CSS templates into production-quality PDF documents.

## 3. Current Architecture
The application is structured into two main directories: `web-frontend` and `backend`.

### Workflow Diagram
1. **User Authentication**: Standard JWT-based auth flow.
2. **Job Scraping**: 
   - Users can use the **Browser Extension** on LinkedIn/Indeed to capture job descriptions instantly.
   - Alternatively, the web app's built-in scraper can fetch data from URLs.
3. **Profile Management**: Users create and store their base resume data.
3. **Tailoring Engine**:
   - User provides a Job Description (URL or text).
   - Backend scraper extracts details (if URL provided).
   - Gemini AI analyzes the resume against the JD.
   - Tailored content is generated and returned to the UI.
4. **Export**: The tailored resume is rendered into PDF/DOCX using server-side templates.

## 4. Modules Being Used

### Backend (Python/FastAPI)
- **Web Framework**: `fastapi`, `uvicorn`
- **AI/LLM**: `google-genai` (Gemini SDK)
- **Database/ORM**: `sqlalchemy`, `alembic` (migrations)
- **Document Generation**: `weasyprint` (PDF), `python-docx` (DOCX), `Jinja2` (Templating)
- **Security/Auth**: `passlib` (bcrypt), `python-jose` (JWT), `python-multipart`
- **Logging**: `loguru`
- **Rate Limiting**: `slowapi`
- **Parsing**: `pypdf`, `beautifulsoup4`

### Frontend (React/Vite)
- **Framework**: `react` (v19), `react-router-dom`
- **Build Tool**: `vite` (v8)
- **Styling**: `tailwindcss`, `framer-motion` (animations), `lucide-react` (icons)
- **State Management**: `zustand`
- **Form Handling**: `react-hook-form`, `zod` (schema validation)
- **API Client**: `axios`

### Browser Extension (Manifest V3)
- **Content Scripts**: `scraper.js` for DOM parsing on job boards.
- **Background**: `background.js` service worker for API communication.
- **UI**: Standard HTML/CSS popup interface.
- **Permissions**: `storage`, `activeTab`, `scripting`, `downloads`.

## 5. Backend Details

### API Endpoints (Core)
- `/auth`: User registration, login, and session management.
- `/resume`: CRUD operations for base resumes and versions.
- `/tailor`: AI-powered optimization endpoint (Analyze JD -> Match Resume).
- `/pdf`: High-fidelity PDF generation using CSS-focused templates.
- `/scraper`: Intelligent job description extraction from external links.
- `/applications`: Tracker for user job applications and their statuses.

### Database Schema
- **Users**: Identity management and preferences.
- **Resumes**: JSON storage of resume blocks (experience, skills, education).
- **TailorHistory**: Auditable log of AI optimizations.
- **ApplicationTracker**: Kanban-style job search tracking.
- **ScraperCache**: Optimized performance for frequent JD lookups.

### AI Implementation
The backend utilizes a specialized "Tailor Service" that constructs complex prompts for Gemini 1.5/2.0 models. These prompts are designed to maintain the factual integrity of the user's history while strategically rephrasing accomplishments to match job keywords.

## 6. Frontend Details

### Design System
- **Premium Aesthetics**: Dark-mode-first design with sleek glassmorphism effects.
- **Component-Driven**: Highly reusable UI components using Tailwind CSS for consistent styling.
- **Real-time Preview**: A "Paper-like" resume previewer that updates dynamically as the user or AI makes changes.

### State Management
- **Zustand Stores**: Centralized stores for `UserAuth`, `ResumeData`, and `TailorState` ensure a single source of truth and predictable UI updates.

### Validation
- **Zod Schemas**: Strict client-side validation for resume data models, perfectly mirroring the backend Pydantic models to prevent 422 errors.

---


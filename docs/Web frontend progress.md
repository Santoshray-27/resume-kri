# Resume Builder - Web Frontend Progress Report

## 1. Overview & Architecture
The web frontend is a modern, responsive Single Page Application (SPA) designed to build, manage, and tailor ATS-friendly resumes. It connects seamlessly to the FastAPI backend.

### Tech Stack
*   **Core Framework**: React 19 + TypeScript
*   **Build Tool**: Vite (blazing fast HMR and compilation)
*   **Styling**: Tailwind CSS (utility-first styling for rapid development with custom design tokens)
*   **State Management**: Zustand (lightweight, globally persisted via `localStorage`)
*   **Routing**: React Router DOM (client-side dynamic routing)
*   **Animations**: Framer Motion (smooth page transitions, pill indicators, and button interactions)
*   **Icons**: Lucide React
*   **Form & Validation**: React Hook Form with Zod schema validation

## 2. Layout & UI Structure
The application employs a standard web dashboard layout:
*   **`Sidebar.tsx`**: Left-side vertical navigation bar containing links to all major modules (Dashboard, Tailor, History, etc.).
*   **`Topbar.tsx`**: Header bar containing breadcrumbs, user profile snippets, and potentially dark-mode toggles.
*   **`BackendStatus.tsx`**: Real-time status indicator that pings the Python backend (`/api/health`) and warns the user if the server is down.
*   **`UI.tsx`**: A library of reusable UI components (Buttons, Chips for keywords, StatusBanners, Skeletons for loading states).

## 3. Pages / Modues
The application is divided into six distinct views inside `src/pages/`:

1.  **`Dashboard.tsx` & `ResumeManager.tsx`**
    *   The core profile builder. Users input their `PersonalInfo`, `Education`, `Experience`, `Skills`, etc.
    *   Previews the raw JSON into visually digestible forms using `ResumePreview.tsx`.
2.  **`Tailor.tsx`** 
    *   The flagship AI orchestration page.
    *   Accepts a raw **Job Description** (minimum 50 chars). 
    *   Fires the `POST /api/tailor` request to the backend.
    *   Handles interactive states: prevents tailoring if Name/Email are missing from the Dashboard.
    *   Displays intelligent results: ATS Score ring (`ATSScore.tsx`), Matched/Missing keywords, and AI-suggested changes.
    *   Offers direct PDF/DOCX downloads after the result is generated.
3.  **`History.tsx`**
    *   Displays previous resume tailoring runs and their corresponding ATS scores, mapped via Zustand state.
4.  **`JobScraper.tsx`**
    *   (In progress / Expansion) Built to pull JD data from LinkedIn/Indeed to auto-populate the Tailor page.
5.  **`Settings.tsx`**
    *   Allows configuration of backend URL pointers, auto-save toggles, and max history limits.

## 4. API Integration (`src/lib/api.ts`)
The API library serves as the glue between the React app and the FastAPI backend:
*   **`checkHealth()`**: GET `/api/health` to confirm backend readiness.
*   **`tailorResume()`**: POST `/api/tailor` handles data transformation and parses specialized FastAPI `422 Unprocessable Entity` validation errors (formatting them nicely instead of showing `[object Object]`).
*   **`generatePdf()` / `generateDocx()`**: Calls the export endpoints and parses the streaming binary blobs.
*   **`downloadBlob()`**: Browser utility logic to instantly trigger a file-save prompt for generated PDFs/DOCXs.

## 5. State Management (`src/store/appStore.ts`)
Zustand is heavily utilized with the `persist` middleware, meaning all user data survives browser refreshes:
*   **Resume State**: Holds the default `Resume` object, `CurrentResumeId`, and manages multi-resume profiles.
*   **Profile Completion Algorithms**: Contains `getProfileCompletion()` math to calculate how much of the resume has been filled out.
*   **Tailoring State**: Caches the active `jobDescription`, `targetRole`, and `tailorResult` so the user doesn't lose their analysis if they navigate to a different tab.

# ResumeForge Pro - Codebase Issues & Audit Report

This document outlines the issues, incomplete implementations, and structural flaws identified across the codebase.

---

## 1. Backend Service & API Issues

### Generic Exception Mapping in API Endpoints
*   **Files Affected:** `backend/src/app/api/tailor.py`, `backend/src/app/api/pdf.py`, `backend/src/app/api/scraper.py`
*   **Issue:** Across the API router endpoints, errors are caught with a broad `except Exception as e:` block and mapped to a generic `HTTPException(status_code=500)` with a hardcoded string ("An unexpected error occurred..."). This swallows granular tracebacks, preventing the frontend from responding accurately to specific failures (e.g., distinguishing between a bad template format and a WeasyPrint system failure).

### Fragile JSON Parsing & AI Mocking Logic
*   **Files Affected:** `backend/src/services/gemini.py`
*   **Issue:** 
    *   The `_parse_json_response` method contains a heuristic-based "JSON repair" feature that counts unescaped quotes and braces. While a clever attempt, this is highly fragile for complex nested JSON responses from LLMs and can result in corrupted resume data.
    *   The Rate Limit (429) fallback returns a statically generated mock response via `_build_mock_tailor_response`. This is marked in testing reports as "Requiring Handling", as it masks system degradation from the user.

### Missing Dependency Guardrails
*   **Files Affected:** `backend/src/app/main.py`, `backend/src/app/api/pdf.py`
*   **Issue:** PDF generation relies heavily on **WeasyPrint**, which inherently requires GTK3 runtime libraries on Windows. There is no start-up sanity check (`startup` event) to ensure GTK3 is present. The application will successfully boot but critically crash the first time a user attempts to download a PDF.

### Weak Abstract Base Class Implication
*   **Files Affected:** `backend/src/services/base.py`, `backend/src/services/template_document_generator.py`
*   **Issue:** The service abstractions have empty method stubs filled with `pass`. They should explicitly raise `NotImplementedError` to ensure child classes properly override the contracts, preventing silent execution failures in unimplemented methods.

---

## 2. Frontend / UI Issues

### Silent UI Failures (Missing Toast Notifications)
*   **Files Affected:** `web-frontend/src/pages/JobScraper.tsx`, `web-frontend/src/pages/Settings.tsx`, `web-frontend/src/pages/ResumeManager.tsx`
*   **Issue:** Errors occurring during fallback scraping, settings parsing, and resume imports are being caught via `try/catch` and strictly dumped to `console.error` (e.g., `JobScraper.tsx` line 126). There is no active user-facing Error Toast or notification system triggered, leaving end-users unaware when their actions silently fail.

### Incomplete Store Integration Verification
*   **Files Affected:** `web-frontend/src/store/appStore.ts`
*   **Issue:** Identified in `TESTING_REPORT.md`, the integration for multi-resume management and settings `updateSettings()` mutations inside the Zustand store lack thorough state-persistence verification, posing a risk of user data wiping upon hard refreshes.

### Poor Backend Error Propagation
*   **Files Affected:** `web-frontend/src/pages/Tailor.tsx`
*   **Issue:** The UI catches backend errors via:
    ```typescript
    catch (err) {
      const msg = err instanceof Error ? err.message : 'Failed to connect to the backend...';
    }
    ```
    Because the API masks all errors as generic 500 status codes, the `err.message` is rarely descriptive enough for the end user to take corrective action (e.g., "Template not configured", or "External AI context window too large").

---

## 3. General Architecture & Testing Gaps

*   **Missing API Mock Environment:** During development, hitting Gemini rate limits shuts down meaningful frontend testing. The codebase would benefit from a toggleable Mock LLM mode in `.env` rather than implicitly failing-over to mock responses only upon 429 quota exceptions.
*   **Missing Test Suite:** No automated `pytest` or `jest` files have been implemented. The existing `TESTING_REPORT.md` references purely manual testing flows.

*Generated via codebase analysis.*

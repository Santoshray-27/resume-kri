# ResumeForge Pro: Manual Fix & Production Ready Guide

If the `fix_everything.py` script identifies recurring issues, follow these manual steps to ensure production readiness.

## 1. Environment Configuration
Ensure your `.env` file contains the following critical keys:
```env
DATABASE_URL=sqlite:///./resume_tailor.db
GEMINI_API_KEY=your_key_here
JWT_SECRET=your_secret_here
OPEN_RESUME_URL=http://localhost:3000
```

## 2. Gemini AI Latency
If AI responses consistently exceed 2000ms:
- Check your internet connection.
- Verify `GEMINI_MODEL` is set to a stable version (e.g., `gemini-1.5-flash`).
- Ensure the prompt token extraction logic in `gemini.py` is active (prevents sending 100kb+ resumes unnecessarily).

## 3. Database Migration Persistence
If `audit_logs` or `interview_sessions` tables fail to create:
1. Delete the existing `.db` file (WARNING: data loss).
2. Run `alembic upgrade head`.
3. Manually run `python fix_database_issues.py`.

## 4. Frontend API Mismatches
If the frontend reports `404` or `422` on the `/readability` or `/compliance` endpoints:
- Verify that `backend/src/app/main.py` has the corresponding `app.include_router(...)` calls.
- Check the payload structure in `ResumePreview.tsx` vs the Pydantic schema in the backend.

## 5. Security Hardening
Before deploying to production:
- [ ] Change `JWT_SECRET`.
- [ ] Enable `CORS_ORIGINS` restrictions in `main.py`.
- [ ] Set `ENVIRONMENT=production` to disable detailed stack traces in JSON responses.
- [ ] Enable Rate Limiting using the `limiter` decorator in API routers.

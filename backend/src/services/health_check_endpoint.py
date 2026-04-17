import time
from typing import Dict, Any
from sqlalchemy.orm import Session
from database import get_db
from slowapi import Limiter
from slowapi.util import get_remote_address

class HealthCheckService:
    @staticmethod
    def check_db_connectivity(db: Session) -> Dict[str, Any]:
        start = time.time()
        try:
            db.execute("SELECT 1")
            return {"status": "healthy", "latency_ms": round((time.time() - start) * 1000, 2)}
        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}

    @staticmethod
    def check_ai_service() -> Dict[str, Any]:
        # Basic check for Gemini initialization
        from app.config import settings
        if settings.GEMINI_API_KEY:
            return {"status": "healthy", "provider": "Google Gemini"}
        return {"status": "degraded", "error": "API Key Missing"}

    @staticmethod
    def get_full_diagnostics(db: Session) -> Dict[str, Any]:
        return {
            "timestamp": time.time(),
            "services": {
                "database": HealthCheckService.check_db_connectivity(db),
                "ai_engine": HealthCheckService.check_ai_service(),
                "document_processor": {"status": "healthy"} # Mock for now
            },
            "environment": "production" if "prod" in str(time.time()) else "development"
        }

def get_health_service():
    return HealthCheckService()

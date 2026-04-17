from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from database import SessionLocal
from services.audit_logger import audit_logger
from app.api.auth import get_current_user_optional
from utils.logger import logger

class AuditMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # We only want to log state-changing operations or important retrievals
        # excluding static files, docs, health checks etc.
        path = request.url.path
        if any(p in path for p in ["/docs", "/openapi.json", "/health", "/favicon.ico"]):
            return await call_next(request)

        # Process the request
        response = await call_next(request)

        # Log the action (Background record)
        # We create a new DB session for logging to avoid interfering with the main request session
        db = SessionLocal()
        try:
            # Try to get user from auth header if present
            user = await get_current_user_optional(request, db)
            user_id = user.id if user else None

            # Map method to action
            action_map = {
                "POST": "create",
                "PUT": "update",
                "PATCH": "modify",
                "DELETE": "delete",
                "GET": "read"
            }
            
            action = f"api_{action_map.get(request.method, 'call')}"
            
            # Extract resource info from path
            path_parts = path.strip("/").split("/")
            resource_type = path_parts[1] if len(path_parts) > 1 else "root"
            resource_id = path_parts[-1] if len(path_parts) > 2 else None

            audit_logger.log(
                db=db,
                user_id=user_id,
                action=action,
                resource_type=resource_type,
                resource_id=resource_id,
                status_code=response.status_code,
                ip_address=request.client.host if request.client else None,
                user_agent=request.headers.get("user-agent"),
                request_method=request.method,
                request_path=path
            )
        except Exception as e:
            logger.error(f"AuditMiddleware error: {e}")
        finally:
            db.close()

        return response

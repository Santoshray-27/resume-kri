from typing import Optional, Any, Dict
from sqlalchemy.orm import Session
from models.db_models import AuditLog
from utils.logger import logger
import json

class AuditLogger:
    @staticmethod
    def log(
        db: Session,
        action: str,
        user_id: Optional[int] = None,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        before_state: Optional[Dict[str, Any]] = None,
        after_state: Optional[Dict[str, Any]] = None,
        status_code: Optional[int] = 200,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        request_method: Optional[str] = None,
        request_path: Optional[str] = None
    ):
        """
        Log an action to the audit_logs table.
        """
        try:
            # Flatten/clean states if necessary
            def clean_state(state):
                if not state: return None
                # Basic cleanup to ensure JSON serializability
                return json.loads(json.dumps(state, default=str))

            audit_entry = AuditLog(
                user_id=user_id,
                action=action,
                resource_type=resource_type,
                resource_id=resource_id,
                before_state=clean_state(before_state),
                after_state=clean_state(after_state),
                ip_address=ip_address,
                user_agent=user_agent,
                status_code=status_code,
                request_method=request_method,
                request_path=request_path
            )
            db.add(audit_entry)
            db.commit()
            logger.info(f"🛡️ Audit: {action} by user {user_id} on {resource_type}:{resource_id}")
        except Exception as e:
            logger.error(f"Failed to log audit entry: {e}")
            db.rollback()

audit_logger = AuditLogger()

from fastapi import APIRouter, Depends, HTTPException
from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from database import get_db
from models import db_models
from app.api.auth import get_current_admin_user

router = APIRouter()

@router.get("/analytics")
async def get_admin_analytics(
    db: Session = Depends(get_db),
    admin_user: db_models.User = Depends(get_current_admin_user)
):
    total_users = db.query(db_models.User).count()
    total_requests = db.query(db_models.TailorHistory).count()
    total_applications = db.query(db_models.ApplicationTracker).count()
    total_resumes = db.query(db_models.Resume).count()

    # Simple success rate (assuming all entries in TailorHistory are successful for now)
    success_rate = 100.0 if total_requests > 0 else 0.0

    # Trends (last 7 days)
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    daily_requests = db.query(
        func.date(db_models.TailorHistory.created_at),
        func.count(db_models.TailorHistory.id)
    ).filter(db_models.TailorHistory.created_at >= seven_days_ago).group_by(func.date(db_models.TailorHistory.created_at)).all()

    return {
        "stats": {
            "total_users": total_users,
            "total_tailoring_requests": total_requests,
            "total_applications": total_applications,
            "total_resumes": total_resumes,
            "success_rate": success_rate
        },
        "trends": {
            "daily_requests": [{"date": str(d), "count": c} for d, c in daily_requests]
        }
    }

@router.get("/audit-logs")
async def get_audit_logs(
    skip: int = 0,
    limit: int = 50,
    user_id: Optional[int] = None,
    action: Optional[str] = None,
    resource_type: Optional[str] = None,
    db: Session = Depends(get_db),
    admin_user: db_models.User = Depends(get_current_admin_user)
):
    query = db.query(db_models.AuditLog)
    
    if user_id:
        query = query.filter(db_models.AuditLog.user_id == user_id)
    if action:
        query = query.filter(db_models.AuditLog.action == action)
    if resource_type:
        query = query.filter(db_models.AuditLog.resource_type == resource_type)
        
    total = query.count()
    logs = query.order_by(db_models.AuditLog.created_at.desc()).offset(skip).limit(limit).all()
    
    return {
        "total": total,
        "logs": logs
    }

from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from database import get_db
from models import db_models
from app.api.auth import get_current_active_user
from services.ats_compliance_checker import get_ats_compliance_checker, ATSComplianceResult
from services.format_optimizer import get_format_optimizer
from services.audit_logger import audit_logger
from models.resume import Resume

router = APIRouter()

@router.post("/check", response_model=ATSComplianceResult)
async def check_ats_compliance(
    resume: Resume,
    current_user: db_models.User = Depends(get_current_active_user)
):
    checker = get_ats_compliance_checker()
    result = checker.check_compliance(resume)
    
    return result

@router.post("/auto-fix", response_model=Resume)
async def auto_fix_formatting(
    resume: Resume,
    db: Session = Depends(get_db),
    current_user: db_models.User = Depends(get_current_active_user)
):
    optimizer = get_format_optimizer()
    optimized_resume = optimizer.optimize(resume)
    
    # Audit trail
    audit_logger.log(
        db=db,
        user_id=current_user.id,
        action="auto_fix_formatting",
        resource_type="resume",
        resource_id=resume.id,
        before_state=resume.model_dump(),
        after_state=optimized_resume.model_dump()
    )
    
    return optimized_resume

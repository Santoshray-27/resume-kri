from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel

from database import get_db
from models import db_models
from app.api.auth import get_current_active_user
from services.interview_generator import get_interview_generator, InterviewPrepReport
from services.audit_logger import audit_logger

router = APIRouter()

class InterviewGenRequest(BaseModel):
    resume_id: str
    target_role: str
    difficulty: str = "mid"

@router.post("/generate", response_model=InterviewPrepReport)
async def generate_interview_questions(
    request: InterviewGenRequest,
    db: Session = Depends(get_db),
    current_user: db_models.User = Depends(get_current_active_user)
):
    # 1. Get resume from DB
    db_resume = db.query(db_models.Resume).filter(
        db_models.Resume.external_id == request.resume_id,
        db_models.Resume.user_id == current_user.id
    ).first()
    
    if not db_resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    # 2. Call generator
    generator = get_interview_generator()
    from models.resume import Resume as ResumeModel
    resume_obj = ResumeModel(**db_resume.data)
    
    report = generator.generate_questions(
        resume=resume_obj,
        target_role=request.target_role,
        difficulty=request.difficulty
    )
    
    if not report:
        raise HTTPException(status_code=500, detail="Failed to generate questions")

    # 3. Store in DB
    session = db_models.InterviewSession(
        user_id=current_user.id,
        target_role=request.target_role,
        difficulty=request.difficulty,
        questions_data=report.model_dump()
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    
    # 4. Audit Log
    audit_logger.log(
        db=db,
        user_id=current_user.id,
        action="generate_interview_questions",
        resource_type="interview_session",
        resource_id=str(session.id),
        after_state=report.model_dump()
    )
    
    return report

@router.get("/sessions", response_model=List[dict])
async def get_interview_sessions(
    db: Session = Depends(get_db),
    current_user: db_models.User = Depends(get_current_active_user)
):
    sessions = db.query(db_models.InterviewSession).filter(
        db_models.InterviewSession.user_id == current_user.id
    ).order_by(db_models.InterviewSession.created_at.desc()).all()
    
    return [{
        "id": s.id,
        "target_role": s.target_role,
        "difficulty": s.difficulty,
        "created_at": s.created_at
    } for s in sessions]

@router.get("/export-pdf/{session_id}")
async def export_interview_pdf(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: db_models.User = Depends(get_current_active_user)
):
    session = db.query(db_models.InterviewSession).filter(
        db_models.InterviewSession.id == session_id,
        db_models.InterviewSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    from services.document_generator import DocumentGenerator
    from fastapi.responses import Response

    doc_gen = DocumentGenerator()
    pdf_content = doc_gen.generate_interview_guide(session.questions_data)
    
    return Response(
        content=pdf_content,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=Interview_Guide_{session.target_role.replace(' ', '_')}.pdf"
        }
    )

"""
AI Tailoring API endpoint
Optimizes resumes for specific job descriptions using Gemini AI
"""

from fastapi import APIRouter, HTTPException, status, Depends, Query, Body, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from models.resume import Resume as ResumeSchema, ErrorResponse
from schemas.tailor import TailorRequest, TailorResponse, TailoredResume, TailoredBulletPoint
from schemas.auth import TailorHistory as TailorHistorySchema
from services.gemini import get_gemini_service
from services.hallucination_detector import get_hallucination_detector
from services.ats_scorer import get_ats_scorer
from prompts.tailoring import add_json_enforcement
from utils.logger import logger, log_error
from database import get_db
from models import db_models
from app.api.auth import get_current_active_user
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
router = APIRouter()

@router.post(
    "/tailor",
    response_model=TailorResponse,
    status_code=status.HTTP_200_OK,
    summary="Tailor Resume",
    description="Optimize resume for a specific job description using AI",
)
@limiter.limit("30/minute")
async def tailor_resume(
    request: Request,
    tailor_request: TailorRequest,
    db: Session = Depends(get_db),
    current_user: db_models.User = Depends(get_current_active_user)
):
    try:
        logger.info(f"🎯 Tailoring resume '{tailor_request.resume.name}' for user {current_user.email}")

        # Get Gemini service
        try:
            gemini_service = get_gemini_service()
        except Exception as e:
            logger.error(f"Failed to initialize Gemini service: {e}")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="AI service is not properly configured.",
            )

        # Tailor resume
        # Note: We use the existing gemini_service.tailor_resume which returns models.resume.TailorResponse
        raw_result = gemini_service.tailor_resume(
            resume=tailor_request.resume,
            job_description=tailor_request.job_description,
        )

        if not raw_result:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Gemini API failed to return a response.",
            )

        # Audit for hallucinations
        try:
            detector = get_hallucination_detector()
            audit_report = detector.detect(
                original=tailor_request.resume,
                tailored=raw_result.tailoredResume
            )
            logger.info(f"🛡️ Hallucination Audit: {'Hallucinated' if audit_report.is_hallucinated else 'Clean'} (Confidence: {audit_report.confidence_score})")
        except Exception as e:
            logger.error(f"Hallucination audit failed: {e}")
            audit_report = None

        # ATS Scoring (Before and After)
        try:
            scorer = get_ats_scorer()
            before_score = scorer.score_resume(
                resume=tailor_request.resume,
                job_description=tailor_request.job_description
            )
            after_score = scorer.score_resume(
                resume=raw_result.tailoredResume,
                job_description=tailor_request.job_description
            )
            improvement = after_score.overall_score - before_score.overall_score
            comparison_report = {
                "before_score": before_score.model_dump(),
                "after_score": after_score.model_dump(),
                "improvement": improvement
            }
            logger.info(f"📈 ATS Score Improvement: {before_score.overall_score} -> {after_score.overall_score} (+{improvement})")
        except Exception as e:
            logger.error(f"ATS scoring failed: {e}")
            comparison_report = None

        # Store in database
        # Find if resume exists in DB by external_id
        db_resume = db.query(db_models.Resume).filter(db_models.Resume.external_id == tailor_request.resume.id).first()
        if not db_resume:
            db_resume = db_models.Resume(
                external_id=tailor_request.resume.id,
                name=tailor_request.resume.name,
                user_id=current_user.id,
                data=tailor_request.resume.model_dump()
            )
            db.add(db_resume)
            db.commit()
            db.refresh(db_resume)

        history_entry = db_models.TailorHistory(
            user_id=current_user.id,
            resume_id=db_resume.id,
            job_description=tailor_request.job_description,
            tailored_data=raw_result.model_dump(),
            ats_score=raw_result.atsScore,
            hallucination_report=audit_report.model_dump() if audit_report else None,
            ats_comparison=comparison_report,
            version="1.1.0"
        )
        db.add(history_entry)
        db.commit()
        db.refresh(history_entry)

        # Map to response schema
        tailored_resume_data = TailoredResume(
            resume=raw_result.tailoredResume,
            ats_score=raw_result.atsScore,
            matched_keywords=raw_result.matchedKeywords,
            missing_keywords=raw_result.missingKeywords,
            suggestions=raw_result.suggestions,
            hallucination_report=audit_report,
            comparison_report=comparison_report
        )

        return TailorResponse(
            id=history_entry.id,
            tailored_resume=tailored_resume_data
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in tailor endpoint: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )

@router.get("/tailor/history", response_model=List[TailorHistorySchema])
async def get_tailor_history(
    skip: int = 0,
    limit: int = 10,
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db),
    current_user: db_models.User = Depends(get_current_active_user)
):
    query = db.query(db_models.TailorHistory).filter(db_models.TailorHistory.user_id == current_user.id)
    if start_date:
        query = query.filter(db_models.TailorHistory.created_at >= start_date)
    if end_date:
        query = query.filter(db_models.TailorHistory.created_at <= end_date)

    history = query.order_by(db_models.TailorHistory.created_at.desc()).offset(skip).limit(limit).all()
    return history

@router.get("/tailor/history/{history_id}", response_model=TailorHistorySchema)
async def get_history_item(
    history_id: int,
    db: Session = Depends(get_db),
    current_user: db_models.User = Depends(get_current_active_user)
):
    history_item = db.query(db_models.TailorHistory).filter(
        db_models.TailorHistory.id == history_id,
        db_models.TailorHistory.user_id == current_user.id
    ).first()
    if not history_item:
        raise HTTPException(status_code=404, detail="History item not found")
    return history_item

@router.delete("/tailor/history/{history_id}")
async def delete_history_item(
    history_id: int,
    db: Session = Depends(get_db),
    current_user: db_models.User = Depends(get_current_active_user)
):
    history_item = db.query(db_models.TailorHistory).filter(
        db_models.TailorHistory.id == history_id,
        db_models.TailorHistory.user_id == current_user.id
    ).first()
    if not history_item:
        raise HTTPException(status_code=404, detail="History item not found")
    db.delete(history_item)
    db.commit()
    return {"message": "Deleted successfully"}

@router.post("/variants", response_model=List[TailoredBulletPoint])
async def generate_bullet_variants(
    bullet: str = Body(..., embed=True),
    job_description: Optional[str] = Body(None, embed=True),
    current_user: db_models.User = Depends(get_current_active_user)
):
    gemini_service = get_gemini_service()
    prompt = f"""
    Generate 5 different versions of the following resume bullet point.
    Bullet: {bullet}
    Job Description (optional context): {job_description}

    Provide variants for different tones (professional, creative, technical) and lengths (short, medium, detailed).
    Return a JSON list of objects with 'original', 'tailored', 'reasoning', 'tone', and 'length'.
    """
    response_text = gemini_service._make_request(add_json_enforcement(prompt))
    if not response_text:
        raise HTTPException(status_code=500, detail="AI service failure")

    result = gemini_service._parse_json_response(response_text)
    return result

@router.get("/tailor/status")
async def tailor_status():
    try:
        gemini_service = get_gemini_service()
        return {"status": "available", "model": gemini_service.model}
    except Exception as e:
        return JSONResponse(status_code=503, content={"status": "unavailable", "error": str(e)})

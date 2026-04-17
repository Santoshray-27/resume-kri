import pypdf
from docx import Document
import io
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from typing import List
import json

from database import get_db
from models import db_models
from app.api.auth import get_current_active_user
from services.gemini import get_gemini_service
from utils.logger import logger
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
router = APIRouter()

def extract_text_from_pdf(file_bytes):
    pdf_reader = pypdf.PdfReader(io.BytesIO(file_bytes))
    text = ""
    for page in pdf_reader.pages:
        text += page.extract_text()
    return text

def extract_text_from_docx(file_bytes):
    doc = Document(io.BytesIO(file_bytes))
    text = ""
    for para in doc.paragraphs:
        text += para.text + "\n"
    return text

@router.post("/upload")
@limiter.limit("5/minute")
async def upload_resume(
    request: Request,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: db_models.User = Depends(get_current_active_user)
):
    if not file.filename.endswith(('.pdf', '.docx')):
        raise HTTPException(status_code=400, detail="Only PDF and DOCX files are allowed")

    content = await file.read()
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large (max 5MB)")

    text = ""
    if file.filename.endswith('.pdf'):
        text = extract_text_from_pdf(content)
    else:
        text = extract_text_from_docx(content)

    if not text.strip() or len(text.strip()) < 100:
        raise HTTPException(status_code=400, detail="Extracted text is too short or empty. Please ensure the file contains readable text.")

    # Use Gemini to parse the text into structured JSON
    gemini_service = get_gemini_service()
    try:
        # We need to add a parse_resume method to GeminiService
        parsed_resume = await gemini_service.parse_resume(text)
    except ValueError as ve:
        logger.error(f"Validation error parsing resume: {ve}")
        raise HTTPException(status_code=422, detail=str(ve))
    except Exception as e:
        logger.error(f"Error parsing resume with Gemini: {e}")
        raise HTTPException(status_code=500, detail="AI parsing service is temporarily unavailable. Please try again later or enter details manually.")

    # Save to database
    db_resume = db_models.Resume(
        external_id=parsed_resume.id,
        name=parsed_resume.name or file.filename,
        user_id=current_user.id,
        data=parsed_resume.model_dump()
    )
    db.add(db_resume)
    db.commit()
    db.refresh(db_resume)

    return parsed_resume

@router.post("/readability")
async def analyze_readability(
    payload: dict,
    current_user: db_models.User = Depends(get_current_active_user)
):
    from services.readability_scorer import get_readability_scorer
    text = payload.get("text", "")
    if not text:
        # If no explicit text, try to compile from resume object if provided
        resume_data = payload.get("resume")
        if resume_data:
            summary = resume_data.get("personalInfo", {}).get("summary", "")
            exp_texts = [e.get("description", "") for e in resume_data.get("experience", [])]
            proj_texts = [p.get("description", "") for p in resume_data.get("projects", [])]
            text = "\n".join([summary] + exp_texts + proj_texts)
    
    if not text.strip():
        raise HTTPException(status_code=400, detail="No text provided for analysis")
        
    scorer = get_readability_scorer()
    return scorer.score_text(text)

@router.get("", response_model=List[dict])
async def list_resumes(
    db: Session = Depends(get_db),
    current_user: db_models.User = Depends(get_current_active_user)
):
    resumes = db.query(db_models.Resume).filter(db_models.Resume.user_id == current_user.id).all()
    # Map back to the format the frontend expects (the 'data' field in our DB model)
    results = []
    for r in resumes:
        resume_data = r.data
        # Ensure ID and name are consistent
        resume_data['id'] = r.external_id
        resume_data['database_id'] = r.id
        results.append(resume_data)
    return results

@router.delete("/{resume_id}")
async def delete_resume(
    resume_id: str,
    db: Session = Depends(get_db),
    current_user: db_models.User = Depends(get_current_active_user)
):
    db_resume = db.query(db_models.Resume).filter(
        db_models.Resume.external_id == resume_id,
        db_models.Resume.user_id == current_user.id
    ).first()
    
    if not db_resume:
        raise HTTPException(status_code=404, detail="Resume not found")
        
    db.delete(db_resume)
    db.commit()
    return {"message": "Resume deleted successfully"}

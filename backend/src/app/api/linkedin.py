from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from database import get_db
from models import db_models
from app.api.auth import get_current_active_user
from services.gemini import get_gemini_service
from prompts.tailoring import add_json_enforcement

router = APIRouter()

class LinkedInSyncRequest(BaseModel):
    profile_text: str
    resume_id: str

class Suggestion(BaseModel):
    category: str
    suggestion: str
    impact: str

class LinkedInSyncResponse(BaseModel):
    suggestions: List[Suggestion]
    missing_experiences: List[str]
    missing_skills: List[str]

@router.post("/suggest-updates", response_model=LinkedInSyncResponse)
async def suggest_linkedin_updates(
    request: LinkedInSyncRequest = Body(...),
    db: Session = Depends(get_db),
    current_user: db_models.User = Depends(get_current_active_user)
):
    # Fetch resume from DB
    db_resume = db.query(db_models.Resume).filter(
        db_models.Resume.external_id == request.resume_id,
        db_models.Resume.user_id == current_user.id
    ).first()

    if not db_resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    gemini_service = get_gemini_service()

    prompt = f"""
    Compare the following resume with the user's LinkedIn profile content and suggest updates.

    RESUME DATA:
    {db_resume.data}

    LINKEDIN PROFILE CONTENT:
    {request.profile_text}

    Please return a JSON object with:
    1. 'suggestions': A list of objects with 'category', 'suggestion', and 'impact'.
    2. 'missing_experiences': List of experiences present in one but missing in the other.
    3. 'missing_skills': List of skills to add to LinkedIn or Resume.
    """

    response_text = gemini_service._make_request(add_json_enforcement(prompt))
    if not response_text:
        raise HTTPException(status_code=500, detail="AI service failure")

    result = gemini_service._parse_json_response(response_text)
    return result

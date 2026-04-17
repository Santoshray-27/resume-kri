from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from typing import List, Dict
from database import get_db
from models import db_models
from app.api.auth import get_current_active_user
from pydantic import BaseModel

router = APIRouter()

class VerbUpgradeRequest(BaseModel):
    text: str

class VerbUpgradeResponse(BaseModel):
    original: str
    enhanced: str
    replacements: List[Dict[str, str]]

DEFAULT_VERBS = {
    "led": ["spearheaded", "orchestrated", "pioneered", "steered"],
    "helped": ["collaborated", "facilitated", "supported", "assisted"],
    "made": ["engineered", "constructed", "developed", "formulated"],
    "used": ["leveraged", "utilized", "deployed", "implemented"],
    "worked": ["collaborated", "partnered", "executed"],
    "got": ["attained", "acquired", "secured", "procured"],
    "fixed": ["rectified", "resolved", "overhauled", "remediated"],
    "started": ["initiated", "launched", "instituted", "originated"]
}

@router.on_event("startup")
def seed_action_verbs():
    db = next(get_db())
    if db.query(db_models.ActionVerb).count() == 0:
        for weak, strongs in DEFAULT_VERBS.items():
            verb = db_models.ActionVerb(weak_verb=weak, strong_verbs=strongs)
            db.add(verb)
        db.commit()

@router.post("/action-verbs", response_model=VerbUpgradeResponse)
async def upgrade_action_verbs(
    request: VerbUpgradeRequest = Body(...),
    db: Session = Depends(get_db),
    current_user: db_models.User = Depends(get_current_active_user)
):
    text = request.text
    enhanced_text = text
    replacements = []

    verbs = db.query(db_models.ActionVerb).all()
    for v in verbs:
        import re
        # Simple case-insensitive replacement for demonstration
        pattern = re.compile(r'\b' + re.escape(v.weak_verb) + r'\b', re.IGNORECASE)
        matches = pattern.findall(enhanced_text)
        if matches:
            replacement = v.strong_verbs[0] # Pick the first strong verb
            enhanced_text = pattern.sub(replacement, enhanced_text)
            replacements.append({"weak": v.weak_verb, "strong": replacement})

    return VerbUpgradeResponse(
        original=text,
        enhanced=enhanced_text,
        replacements=replacements
    )

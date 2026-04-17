from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Union
from datetime import datetime

class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None

class UserCreate(UserBase):
    password: str

class UserUpdate(UserBase):
    password: Optional[str] = None

class User(UserBase):
    id: int
    is_active: bool
    is_admin: bool
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

class ActionVerbBase(BaseModel):
    weak_verb: str
    strong_verbs: List[str]

class ActionVerb(ActionVerbBase):
    id: int

    class Config:
        from_attributes = True

class ApplicationTrackerBase(BaseModel):
    company: str
    position: str
    status: str = "applied"
    notes: Optional[str] = None

class ApplicationTrackerCreate(ApplicationTrackerBase):
    pass

class ApplicationTracker(ApplicationTrackerBase):
    id: int
    user_id: int
    date_applied: datetime
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True

class TailorHistoryBase(BaseModel):
    resume_id: int
    job_description: str
    tailored_data: Dict
    ats_score: Optional[int] = None
    version: Optional[str] = None

class TailorHistory(TailorHistoryBase):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True

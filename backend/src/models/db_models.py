from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, JSON, Float, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    resumes = relationship("Resume", back_populates="owner")
    tailor_history = relationship("TailorHistory", back_populates="user")
    applications = relationship("ApplicationTracker", back_populates="user")

class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String, unique=True, index=True)  # The string ID from Pydantic models
    name = Column(String, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"))
    data = Column(JSON, nullable=False)  # Stores the full Resume JSON
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    owner = relationship("User", back_populates="resumes")

class TailorHistory(Base):
    __tablename__ = "tailor_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    resume_id = Column(Integer, ForeignKey("resumes.id"))
    job_description = Column(Text, nullable=False)
    tailored_data = Column(JSON, nullable=False)
    ats_score = Column(Integer)
    version = Column(String)
    hallucination_report = Column(JSON, nullable=True)  # Detection results
    ats_comparison = Column(JSON, nullable=True)       # Store before/after scores
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="tailor_history")

class ApplicationTracker(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    company = Column(String, nullable=False)
    position = Column(String, nullable=False)
    status = Column(String, default="applied")  # applied, interview, offer, rejected
    date_applied = Column(DateTime(timezone=True), server_default=func.now())
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", back_populates="applications")

class ScraperCache(Base):
    __tablename__ = "scraper_cache"

    id = Column(Integer, primary_key=True, index=True)
    url = Column(String, unique=True, index=True)
    content = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ActionVerb(Base):
    __tablename__ = "action_verbs"

    id = Column(Integer, primary_key=True, index=True)
    weak_verb = Column(String, unique=True, index=True)
    strong_verbs = Column(JSON)  # List of strong alternatives

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String, nullable=False)  # e.g., "resume_edit", "ai_tailor", "pdf_export"
    resource_type = Column(String)  # e.g., "resume", "user", "application"
    resource_id = Column(String)
    before_state = Column(JSON, nullable=True)
    after_state = Column(JSON, nullable=True)
    ip_address = Column(String)
    user_agent = Column(String)
    status_code = Column(Integer)
    request_method = Column(String)
    request_path = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User")

class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    target_role = Column(String, nullable=False)
    difficulty = Column(String)
    questions_data = Column(JSON)  # Store generated questions and answers
    practice_responses = Column(JSON, nullable=True)  # Store user's draft answers
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User")

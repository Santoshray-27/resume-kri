"""
Pydantic models for Resume data structure
Provides validation and type safety for all resume-related data
"""

from __future__ import annotations

import re
from datetime import datetime
from typing import List, Optional, Union, Dict

from pydantic import AliasChoices, BaseModel, Field, field_validator


class PersonalInfo(BaseModel):
    """Personal information section"""

    name: str = Field(..., min_length=1, max_length=100)
    email: str = Field(..., pattern=r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
    phone: Optional[str] = Field(None, max_length=20)
    location: Optional[str] = Field(None, max_length=100)
    linkedin: Optional[str] = None
    github: Optional[str] = None

    # Accept legacy "portfolio" key from older popup.js exports.
    website: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices("website", "portfolio"),
    )

    summary: Optional[str] = Field(None, max_length=2000)  # Increased for AI-enhanced summaries


class Education(BaseModel):
    """Education entry"""

    institution: str = Field(..., min_length=1, max_length=200)
    degree: str = Field(..., min_length=1, max_length=200)
    field: Optional[str] = Field(None, max_length=200)
    startDate: str  # Format: "YYYY-MM" or "YYYY"
    endDate: str  # Format: "YYYY-MM" or "YYYY" or "Present"
    gpa: Optional[str] = None

    # Accept legacy "coursework" from older exports.
    achievements: List[str] = Field(
        default_factory=list,
        validation_alias=AliasChoices("achievements", "coursework"),
    )

    @field_validator("achievements", mode="before")
    @classmethod
    def coerce_achievements(cls, v):
        if v is None:
            return []
        if isinstance(v, str):
            return [s.strip() for s in v.split('\n') if s.strip()]
        return v


class Experience(BaseModel):
    """Work experience entry"""

    # Accept legacy keys from older exports.
    company: str = Field(
        ...,
        min_length=1,
        max_length=200,
        validation_alias=AliasChoices("company", "employer"),
    )
    position: str = Field(
        ...,
        min_length=1,
        max_length=200,
        validation_alias=AliasChoices("position", "role"),
    )

    location: Optional[str] = Field(None, max_length=100)
    startDate: str  # Format: "YYYY-MM" or "YYYY"
    endDate: str  # Format: "YYYY-MM" or "YYYY" or "Present"
    description: List[str] = Field(..., min_items=1)


class Project(BaseModel):
    """Project entry"""

    name: str = Field(..., min_length=1, max_length=200)

    # Older exports sometimes sent a list of strings; coerce to a single string.
    description: str = Field(..., min_length=1, max_length=1000)  # Increased for AI enhancements

    technologies: List[str] = Field(default_factory=list)

    # Accept legacy "github" key from older exports.
    link: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices("link", "github"),
    )

    highlights: List[str] = Field(default_factory=list)
    startDate: Optional[str] = None
    endDate: Optional[str] = None

    @field_validator("description", mode="before")
    @classmethod
    def coerce_project_description(cls, v):
        if v is None:
            return v
        if isinstance(v, list):
            # Join list items into a compact paragraph
            parts = [str(x).strip() for x in v if str(x).strip()]
            return " ".join(parts)
        return v


class Certification(BaseModel):
    """Certification entry"""

    name: str = Field(..., min_length=1, max_length=200)
    issuer: str = Field(..., min_length=1, max_length=200)
    date: str  # Format: "YYYY-MM" or "YYYY"
    credentialId: Optional[str] = None
    url: Optional[str] = None


class Resume(BaseModel):
    """Complete resume structure"""

    id: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1, max_length=100, description="Resume version name")
    personalInfo: PersonalInfo
    education: List[Education] = Field(default_factory=list)
    experience: List[Experience] = Field(default_factory=list)

    # Allow skills to be a list or a dictionary of categories
    skills: Union[Dict[str, List[str]], List[str]] = Field(..., min_length=1)

    projects: List[Project] = Field(default_factory=list)
    certifications: List[Certification] = Field(default_factory=list)
    createdAt: Optional[datetime] = None
    updatedAt: Optional[datetime] = None
    
    # Customization options
    accentColor: Optional[str] = Field(
        default=None,
        description="Hex color code for resume accent color (e.g., #1e3a5f). Falls back to .env default if not provided.",
        pattern=r"^#[0-9A-Fa-f]{6}$"
    )

    @field_validator("skills", mode="before")
    @classmethod
    def coerce_skills(cls, v):
        if v is None:
            return []
        
        # If it's already a dict of lists, return it as is
        if isinstance(v, dict):
            # Validate values are lists
            cleaned = {}
            for k, val in v.items():
                if isinstance(val, list):
                    cleaned[k] = [str(s).strip() for s in val if str(s).strip()]
                elif isinstance(val, str):
                    cleaned[k] = [s.strip() for s in re.split(r"[,;\n]", val) if s.strip()]
            return cleaned

        # legacy: list of objects [{category, skills:"a,b"}]
        if isinstance(v, list):
            # Check if it's the legacy object format
            if v and isinstance(v[0], dict) and ("category" in v[0]):
                # Convert to Dict[str, List[str]]
                new_skills = {}
                for item in v:
                    cat = item.get("category", "Other")
                    raw = item.get("skills") or item.get("items") or ""
                    if isinstance(raw, list):
                        new_skills[cat] = raw
                    else:
                        new_skills[cat] = [s.strip() for s in re.split(r"[,;\n]", str(raw)) if s.strip()]
                return new_skills

            # Otherwise treat as flat list
            out = []
            for item in v:
                if isinstance(item, str):
                    out.append(item.strip())
            return out

        if isinstance(v, str):
            return [s.strip() for s in re.split(r"[,;\n]", v) if s.strip()]

        return v

    @field_validator("skills")
    @classmethod
    def validate_skills(cls, v):
        """Coerce empty skills to an empty list (no hard error)"""
        return v if v else [] 

    @field_validator("experience")
    @classmethod
    def validate_experience(cls, v):
        """Allow empty experience list (frontend shows a warning instead)"""
        return v if v else []


class TailorRequest(BaseModel):
    """Request model for AI tailoring endpoint"""

    resume: Resume
    jobDescription: str = Field(..., min_length=50, max_length=50000)
    preserveStructure: bool = Field(
        default=True, description="Keep original structure vs allow AI to reorganize"
    )
    targetRole: Optional[str] = Field(
        None, max_length=100, description="Target job role for optimization"
    )


class KeywordMatch(BaseModel):
    """Keyword matching information"""

    keyword: str
    found: bool
    context: Optional[str] = None  # Where it was found in resume


class TailorResponse(BaseModel):
    """Response model for AI tailoring endpoint"""

    tailoredResume: Resume
    atsScore: int = Field(..., ge=0, le=100)
    matchedKeywords: List[str]
    missingKeywords: List[str]
    suggestions: List[str]
    changes: List[str] = Field(default_factory=list, description="Summary of changes made")


class GeneratePDFRequest(BaseModel):
    """Request model for PDF generation endpoint"""

    resume: Resume
    template: str = Field(default="default", description="PDF template to use")


class HealthResponse(BaseModel):
    """
    Health check response.
    
    Status values:
    - "healthy": All systems operational
    - "degraded": Some non-critical issues (e.g., not all LLM providers configured)
    - "unhealthy": Critical issues (e.g., no LLM providers configured)
    """
    status: str = Field(..., description="Overall system status")
    version: str = Field(..., description="API version")
    timestamp: datetime
    services: dict = Field(
        default_factory=dict,
        description="Detailed status of each service component"
    )


class ErrorResponse(BaseModel):
    """Structured error response model for API failures"""

    error: bool = Field(default=True, description="Always true for error responses")
    error_type: str = Field(..., description="Machine-readable error code")
    message: str = Field(..., description="Human-readable error message")
    retryable: bool = Field(default=False, description="Whether the request can be retried")
    provider: Optional[str] = Field(None, description="The service provider that failed (if applicable)")
    details: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional error context")


class TranscriptResult(BaseModel):
    """Result of a speech-to-text transcription"""
    transcript: str = Field(
        ...,
        description="The transcribed text from the audio"
    )
    language: str = Field(
        default="en-IN",
        description="Language code used for transcription"
    )
    confidence: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="Confidence score of the transcription (0.0 to 1.0)"
    )
    duration_seconds: Optional[float] = Field(
        default=None,
        ge=0.0,
        description="Duration of the audio in seconds"
    )
    provider_used: Optional[str] = Field(
        default=None,
        description="Which speech provider processed the audio"
    )
    word_count: Optional[int] = Field(
        default=None,
        description="Number of words in the transcript"
    )


class SpeechTranscribeResponse(BaseModel):
    """Response model for the speech transcription endpoint"""
    success: bool = True
    data: TranscriptResult
    message: str = "Transcription successful"

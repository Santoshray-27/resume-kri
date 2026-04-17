from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from models.resume import Resume

class TailoredBulletPoint(BaseModel):
    original: str
    tailored: str
    reasoning: Optional[str] = None
    tone: str = "professional"
    length: str = "medium"

class HallucinationFlag(BaseModel):
    section: str
    content: str
    issue_type: str
    severity: str
    explanation: str

class SectionConfidence(BaseModel):
    section: str
    score: float
    status: str

class HallucinationReport(BaseModel):
    is_hallucinated: bool
    confidence_score: float
    flags: List[HallucinationFlag]
    section_scores: List[SectionConfidence]
    audit_trail: str

class ScoreBreakdown(BaseModel):
    category: str
    score: int
    feedback: str
    action_item: str

class ATSScoreSchema(BaseModel):
    overall_score: int
    breakdown: List[ScoreBreakdown]
    matched_keywords: List[str]
    missing_keywords: List[str]

class ComparisonReport(BaseModel):
    before_score: ATSScoreSchema
    after_score: ATSScoreSchema
    improvement: int

class TailoredResume(BaseModel):
    resume: Resume
    ats_score: int = Field(..., ge=0, le=100)
    matched_keywords: List[str]
    missing_keywords: List[str]
    suggestions: List[str]
    hallucination_report: Optional[HallucinationReport] = None
    comparison_report: Optional[ComparisonReport] = None
    metadata: dict = Field(default_factory=lambda: {
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.1.0"
    })

class TailorRequest(BaseModel):
    resume: Resume
    job_description: str = Field(..., min_length=50)
    target_role: Optional[str] = None

class TailorResponse(BaseModel):
    id: Optional[int] = None
    tailored_resume: TailoredResume
    status: str = "success"

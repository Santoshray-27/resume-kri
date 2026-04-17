"""
ATS Scoring Service for ResumeForge Pro.
Analyzes resumes for keyword matches, formatting, and readability.
"""

import json
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

from services.gemini import get_gemini_service
from models.resume import Resume
from utils.logger import logger

class ScoreBreakdown(BaseModel):
    category: str  # "Keyword Match", "Formatting", "Readability", "Impact"
    score: int = Field(..., ge=0, le=100)
    feedback: str
    action_item: str

class ATSScore(BaseModel):
    overall_score: int = Field(..., ge=0, le=100)
    breakdown: List[ScoreBreakdown]
    matched_keywords: List[str]
    missing_keywords: List[str]

class ATSScorer:
    """Service to score resumes against job descriptions."""

    def __init__(self):
        self.gemini = get_gemini_service()

    def score_resume(self, resume: Resume, job_description: str) -> ATSScore:
        """
        Calculate ATS score using Gemini AI.
        """
        logger.info(f"📊 Calculating ATS score for resume")

        # Prepare resume text for scoring
        resume_content = {
            "summary": resume.personalInfo.summary,
            "experience": [
                {"position": exp.position, "description": exp.description}
                for exp in resume.experience
            ],
            "skills": resume.skills,
            "education": [
                {"degree": edu.degree, "field": edu.field}
                for edu in resume.education
            ]
        }

        prompt = f"""
        Analyze the following resume against the job description and provide a detailed ATS (Applicant Tracking System) score.

        RESUME:
        {json.dumps(resume_content, indent=2)}

        JOB DESCRIPTION:
        {job_description}

        SCORING CRITERIA:
        - Keyword Match: How well do the skills and experience match JD keywords?
        - Formatting: Is the structure logical and machine-readable? (based on JSON structure)
        - Readability: Is the language clear and professional?
        - Impact: Are achievements quantifiable and strong?

        Return a JSON object with:
        - overall_score: (0-100)
        - breakdown: List of objects with (category, score, feedback, action_item)
        - matched_keywords: List of strings
        - missing_keywords: List of strings

        Respond ONLY with a valid JSON object.
        """

        try:
            response_text = self.gemini._make_request(prompt)
            if not response_text:
                return self._get_fallback_score("AI Service unavailable")

            score_data = self.gemini._parse_json_response(response_text)
            if not score_data:
                return self._get_fallback_score("Parsing error")

            return ATSScore(**score_data)

        except Exception as e:
            logger.error(f"Error in ATS scoring: {e}")
            return self._get_fallback_score(str(e))

    def _get_fallback_score(self, reason: str) -> ATSScore:
        return ATSScore(
            overall_score=0,
            breakdown=[
                ScoreBreakdown(
                    category="System",
                    score=0,
                    feedback=f"Scoring error: {reason}",
                    action_item="Try again later"
                )
            ],
            matched_keywords=[],
            missing_keywords=[]
        )

def get_ats_scorer():
    return ATSScorer()

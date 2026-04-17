"""
Hallucination Detection Service for ResumeForge Pro.
Analyzes AI-tailored resumes against original data to identify potential fabrications.
"""

import json
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

from services.gemini import get_gemini_service
from models.resume import Resume
from utils.logger import logger

class HallucinationFlag(BaseModel):
    section: str
    content: str
    issue_type: str  # "fake_info", "inflation", "non_existent_skill"
    severity: str    # "low", "medium", "high"
    explanation: str

class SectionConfidence(BaseModel):
    section: str
    score: float = Field(..., ge=0, le=1)
    status: str      # "verified", "suspicious", "unreliable"

class HallucinationReport(BaseModel):
    is_hallucinated: bool
    confidence_score: float = Field(..., ge=0, le=1)
    flags: List[HallucinationFlag]
    section_scores: List[SectionConfidence]
    audit_trail: str

class HallucinationDetector:
    """Service to detect fabrications in AI-generated resumes."""

    def __init__(self):
        self.gemini = get_gemini_service()

    def detect(self, original: Resume, tailored: Resume) -> HallucinationReport:
        """
        Compare original and tailored resumes to detect hallucinations.
        """
        logger.info(f"🔍 Starting hallucination detection for tailored resume")

        # Prepare content for comparison
        original_data = {
            "summary": original.personalInfo.summary,
            "experience": [
                {"company": exp.company, "position": exp.position, "description": exp.description}
                for exp in original.experience
            ],
            "skills": original.skills,
            "projects": [
                {"name": proj.name, "highlights": proj.highlights}
                for proj in original.projects
            ]
        }

        tailored_data = {
            "summary": tailored.personalInfo.summary,
            "experience": [
                {"company": exp.company, "position": exp.position, "description": exp.description}
                for exp in tailored.experience
            ],
            "skills": tailored.skills,
            "projects": [
                {"name": proj.name, "highlights": proj.highlights}
                for proj in tailored.projects
            ]
        }

        prompt = f"""
        You are an expert Resume Auditor. Your task is to compare an ORIGINAL resume with an AI-TAILORED version and detect any "hallucinations" (fabricated information).

        ORIGINAL DATA:
        {json.dumps(original_data, indent=2)}

        TAILORED DATA:
        {json.dumps(tailored_data, indent=2)}

        Definition of Hallucinations:
        1. "fake_info": New companies, job titles, or projects that were NOT in the original.
        2. "inflation": Exaggerated numbers (e.g., changed '10%' to '50%'), inflated years of experience, or upgraded job titles.
        3. "non_existent_skill": Skills added that are technically complex and likely not possessed by the candidate based on original experience.

        Return a JSON report with:
        - is_hallucinated: boolean (true if any medium/high severity flags)
        - confidence_score: overall score from 0 to 1 (1 is highly trustworthy)
        - flags: list of objects with (section, content, issue_type, severity, explanation)
        - section_scores: list of objects with (section, score, status)
        - audit_trail: A brief summary explaining the main differences found.

        Respond ONLY with a valid JSON object.
        """

        try:
            response_text = self.gemini._make_request(prompt)
            if not response_text:
                return self._get_fallback_report("AI Service unavailable for detection")

            report_data = self.gemini._parse_json_response(response_text)
            if not report_data:
                return self._get_fallback_report("Parsing error in detection response")

            return HallucinationReport(**report_data)

        except Exception as e:
            logger.error(f"Error in hallucination detection: {e}")
            return self._get_fallback_report(str(e))

    def _get_fallback_report(self, reason: str) -> HallucinationReport:
        return HallucinationReport(
            is_hallucinated=False,
            confidence_score=0.5,
            flags=[],
            section_scores=[],
            audit_trail=f"Fallback: {reason}"
        )

def get_hallucination_detector():
    return HallucinationDetector()

import json
from typing import Dict, Any, List, Optional
from pydantic import BaseModel

from services.gemini import get_gemini_service
from prompts.interview_questions import get_interview_gen_prompt
from models.resume import Resume
from utils.logger import logger

class Question(BaseModel):
    question: str
    category: str
    difficulty: str
    sample_answer: str
    tips: List[str]

class InterviewPrepReport(BaseModel):
    role: str
    difficulty: str
    questions: List[Question]

class InterviewGenerator:
    def __init__(self):
        self.gemini = get_gemini_service()

    def generate_questions(
        self, resume: Resume, target_role: str, difficulty: str = "mid"
    ) -> Optional[InterviewPrepReport]:
        """
        Generate interview questions using Gemini AI based on structured resume data.
        """
        logger.info(f"🧠 Generating interview questions for role: {target_role} ({difficulty})")
        
        resume_json = resume.model_dump_json()
        prompt = get_interview_gen_prompt(resume_json, target_role, difficulty)
        
        try:
            response_text = self.gemini._make_request(prompt)
            if not response_text:
                return None
                
            report_data = self.gemini._parse_json_response(response_text)
            if not report_data:
                return None
                
            return InterviewPrepReport(**report_data)
        except Exception as e:
            logger.error(f"Failed to generate interview questions: {e}")
            return None

def get_interview_generator():
    return InterviewGenerator()

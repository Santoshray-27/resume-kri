import re
import math
from typing import Dict, Any, List
from pydantic import BaseModel

from services.gemini import get_gemini_service
from utils.logger import logger

class ReadabilityMetric(BaseModel):
    score: float
    label: str
    description: str

class ReadabilityReport(BaseModel):
    flesch_kincaid_grade: float
    gunning_fog: float
    smog_index: float
    overall_score: int
    complexity_level: str
    suggestions: List[str]

class ReadabilityScorer:
    def __init__(self):
        self.gemini = get_gemini_service()

    def calculate_stats(self, text: str) -> Dict[str, Any]:
        """Extract basic text statistics."""
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        words = re.findall(r'\w+', text)
        
        def count_syllables(word):
            word = word.lower()
            if len(word) <= 3: return 1
            word = re.sub(r'(?:[^laeiouy]es|ed|[^laeiouy]e)$', '', word)
            word = re.sub(r'^y', '', word)
            syllables = re.findall(r'[aeiouy]{1,2}', word)
            return len(syllables)

        syllable_count = sum(count_syllables(w) for w in words)
        complex_words = len([w for w in words if count_syllables(w) >= 3])
        
        return {
            "num_sentences": len(sentences) or 1,
            "num_words": len(words) or 1,
            "num_syllables": syllable_count,
            "num_complex_words": complex_words
        }

    def score_text(self, text: str) -> ReadabilityReport:
        """Calculate readability scores and get AI suggestions."""
        stats = self.calculate_stats(text)
        W = stats["num_words"]
        S = stats["num_sentences"]
        L = stats["num_syllables"]
        C = stats["num_complex_words"]

        # Flesch-Kincaid Grade Level
        fk_grade = 0.39 * (W / S) + 11.8 * (L / W) - 15.59
        
        # Gunning Fog
        fog = 0.4 * ((W / S) + 100 * (C / W))
        
        # SMOG Index (rough)
        smog = 1.0430 * math.sqrt(C * (30 / S)) + 3.1291 if S > 3 else 0

        # AI suggestions for improvement
        suggestions = self._get_ai_suggestions(text)

        # Map to overall 0-100 score (higher is better readability)
        overall = max(0, min(100, 100 - (fk_grade * 5)))

        return ReadabilityReport(
            flesch_kincaid_grade=round(fk_grade, 1),
            gunning_fog=round(fog, 1),
            smog_index=round(smog, 1),
            overall_score=int(overall),
            complexity_level=self._get_complexity_label(fk_grade),
            suggestions=suggestions
        )

    def _get_ai_suggestions(self, text: str) -> List[str]:
        prompt = f"""
        Analyze the readability and clarity of the following resume text. 
        Provide exactly 3 concise, actionable suggestions to improve clarity, sentence structure, or word choice.
        Avoid generic advice; be specific to the text.
        
        TEXT:
        {text[:2000]}
        
        Return ONLY a JSON array of 3 strings.
        """
        try:
            response = self.gemini._make_request(prompt)
            return self.gemini._parse_json_response(response) or ["Simplify complex sentences.", "Use stronger action verbs.", "Ensure bullet points are concise."]
        except:
            return ["Simplify complex sentences.", "Use stronger action verbs.", "Ensure bullet points are concise."]

    def _get_complexity_label(self, grade: float) -> str:
        if grade <= 8: return "Easy to Read"
        if grade <= 12: return "Professional"
        if grade <= 15: return "Complex"
        return "Academic/Dense"

def get_readability_scorer():
    return ReadabilityScorer()

from models.resume import Resume
from utils.logger import logger
import re

class FormatOptimizer:
    def __init__(self):
        pass

    def optimize(self, resume: Resume) -> Resume:
        """
        Auto-fix common formatting issues to ensure ATS compatibility.
        """
        logger.info(f"✨ Optimizing resume format for {resume.personalInfo.name}")
        
        # 1. Standardize Bullet Points
        # Ensure only standard bullets are used in strings
        for exp in resume.experience:
            if exp.description:
                exp.description = [self._clean_bullet(b) for b in exp.description]
        
        for proj in resume.projects:
            if proj.description:
                # If it's a list (some parts of code might use list, some string)
                if isinstance(proj.description, list):
                    proj.description = [self._clean_bullet(b) for b in proj.description]
                else:
                    proj.description = self._clean_bullet(proj.description)

        # 2. Date Standardizing
        for exp in resume.experience:
             exp.startDate = self._standardize_date(exp.startDate)
             exp.endDate = self._standardize_date(exp.endDate)
        
        # 3. Handle Special Characters
        # Remove non-parsing-friendly symbols
        # (e.g., stylized arrows or icons that might break text extractors)
        resume.personalInfo.name = self._strip_stylized_chars(resume.personalInfo.name)
        
        return resume

    def _clean_bullet(self, text: str) -> str:
        if not text: return ""
        # Replace stylized bullets with standard ones or remove them
        # (Template generator handles bullet rendering, so we just want clean text)
        text = text.lstrip("➤➢➢•●▪- ").strip()
        return text

    def _standardize_date(self, date_str: str) -> str:
        if not date_str: return ""
        # Common fix: "Present" vs "present"
        if date_str.lower() in ["present", "current", "now"]:
            return "Present"
        return date_str

    def _strip_stylized_chars(self, text: str) -> str:
        # Regex to remove emojis and very non-standard symbols
        return re.sub(r'[^\x00-\x7F]+', ' ', text).strip()

def get_format_optimizer():
    return FormatOptimizer()

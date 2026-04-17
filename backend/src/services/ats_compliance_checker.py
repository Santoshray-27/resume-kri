from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from models.resume import Resume
from utils.logger import logger

class ComplianceIssue(BaseModel):
    category: str  # "Font", "Section", "Parsing", "Content"
    severity: str  # "Critical", "Warning", "Info"
    message: str
    fix_suggestion: str
    auto_fixable: bool

class ATSComplianceResult(BaseModel):
    score: int
    status: str
    issues: List[ComplianceIssue]
    compatibility: Dict[str, bool] # {"Workday": True, "Greenhouse": True, ...}

class ATSComplianceChecker:
    def __init__(self):
        pass

    def check_compliance(self, resume: Resume) -> ATSComplianceResult:
        """
        Perform a series of heuristic checks to determine ATS compliance.
        """
        issues = []
        score = 100

        # 1. Section Presence Checks
        required_sections = {
            "experience": "Work Experience",
            "education": "Education",
            "skills": "Skills",
            "personalInfo": "Contact Information"
        }
        
        for attr, name in required_sections.items():
            val = getattr(resume, attr, None)
            if not val or (isinstance(val, list) and len(val) == 0):
                issues.append(ComplianceIssue(
                    category="Section",
                    severity="Critical",
                    message=f"Missing core section: {name}",
                    fix_suggestion=f"Add at least one entry to the {name} section.",
                    auto_fixable=False
                ))
                score -= 15

        # 2. Contact Info Checks
        if not resume.personalInfo.email:
            issues.append(ComplianceIssue(
                category="Content",
                severity="Critical",
                message="Missing email address",
                fix_suggestion="Add a professional email address for recruiters to contact you.",
                auto_fixable=False
            ))
            score -= 10
        if not resume.personalInfo.phone:
            issues.append(ComplianceIssue(
                category="Content",
                severity="Warning",
                message="Missing phone number",
                fix_suggestion="Include a phone number for direct outreach.",
                auto_fixable=False
            ))
            score -= 5

        # 3. Parsing Hygiene
        # Check for non-standard characters in descriptions
        all_desc = " ".join([e.description[0] if e.description else "" for e in resume.experience])
        if "•" in all_desc:
             # Standard bullets are fine, but check for weird ones
             pass
        
        # 4. Keyword Density (Basic)
        if len(resume.skills) < 5:
            issues.append(ComplianceIssue(
                category="Content",
                severity="Warning",
                message="Low skill keyword density",
                fix_suggestion="Add at least 10 relevant skills to improve searchability.",
                auto_fixable=True
            ))
            score -= 5

        # 5. Length Check
        total_exp_bullets = sum(len(e.description) for e in resume.experience)
        if total_exp_bullets < 3:
            issues.append(ComplianceIssue(
                category="Content",
                severity="Warning",
                message="Thin descriptions",
                fix_suggestion="Elaborate on your roles with 3-5 bullet points each.",
                auto_fixable=False
            ))
            score -= 10

        # Adjust score bounds
        score = max(0, min(100, score))
        
        status = "ATS Compliant" if score >= 85 else "Needs Improvement" if score >= 60 else "Non-Compliant"

        return ATSComplianceResult(
            score=score,
            status=status,
            issues=issues,
            compatibility={
                "Workday": score > 80,
                "Greenhouse": score > 75,
                "Lever": score > 70,
                "iCIMS": score > 85
            }
        )

def get_ats_compliance_checker():
    return ATSComplianceChecker()

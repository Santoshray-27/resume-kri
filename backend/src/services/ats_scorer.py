import re
import json
from typing import List, Dict, Any, Tuple
from models.resume import Resume, ATSScoreBreakdown, KeywordMatchResult
from utils.logger import logger

def calculate_ats_score(
    resume: Resume, 
    jd_analysis: Dict[str, Any]
) -> ATSScoreBreakdown:
    """
    Calculate a deterministic, weighted ATS score based on keyword matching.
    
    Formula:
    - 70% weight: Required Skills
    - 30% weight: Preferred Skills
    - Scoring is capped at 100.
    
    Args:
        resume: The tailored (or original) resume object
        jd_analysis: Output from the JD analysis stage
        
    Returns:
        ATSScoreBreakdown object with detailed metrics
    """
    required_keywords = jd_analysis.get("required_skills", [])
    preferred_keywords = jd_analysis.get("preferred_skills", [])
    
    # Extract all text from resume sections to search within
    sections = {
        "summary": resume.personalInfo.summary or "",
        "experience": " ".join([" ".join(exp.description) for exp in resume.experience]),
        "projects": " ".join([" ".join(proj.highlights) + " " + proj.description for proj in resume.projects]),
        "skills": _flatten_skills(resume.skills)
    }
    
    full_text = " ".join(sections.values()).lower()
    
    # Process Required Keywords
    matched_required = []
    missing_required = []
    required_matches_info = []
    
    for kw in required_keywords:
        found, count = _find_keyword_in_text(kw, full_text)
        if found:
            matched_required.append(kw)
        else:
            missing_required.append(kw)
        
        required_matches_info.append(KeywordMatchResult(
            keyword=kw,
            found=found,
            is_required=True,
            is_preferred=False,
            occurrences=count
        ))
            
    # Process Preferred Keywords
    matched_preferred = []
    missing_preferred = []
    preferred_matches_info = []
    
    for kw in preferred_keywords:
        found, count = _find_keyword_in_text(kw, full_text)
        if found:
            matched_preferred.append(kw)
        else:
            missing_preferred.append(kw)
            
        preferred_matches_info.append(KeywordMatchResult(
            keyword=kw,
            found=found,
            is_required=False,
            is_preferred=True,
            occurrences=count
        ))
            
    # Calculate weighted scores
    req_score = 0
    if required_keywords:
        req_score = int((len(matched_required) / len(required_keywords)) * 100)
    else:
        req_score = 100 # Default if no requirements listed (v. rare)
        
    pref_score = 0
    if preferred_keywords:
        pref_score = int((len(matched_preferred) / len(preferred_keywords)) * 100)
    else:
        pref_score = 100

    # Final Weighted Score: 70% Required, 30% Preferred
    final_score = int((req_score * 0.7) + (pref_score * 0.3))
    
    # section breakdown (simple occurrence count)
    section_breakdown = {}
    for section_name, text in sections.items():
        count = 0
        text_lower = text.lower()
        for kw in required_keywords + preferred_keywords:
            if _find_keyword_in_text(kw, text_lower)[0]:
                count += 1
        section_breakdown[section_name] = count

    logger.info(f"📊 ATS Scoring complete. Score: {final_score} (Req: {req_score}, Pref: {pref_score})")

    return ATSScoreBreakdown(
        score=final_score,
        required_score=req_score,
        preferred_score=pref_score,
        matched_required=matched_required,
        missing_required=missing_required,
        matched_preferred=matched_preferred,
        missing_preferred=missing_preferred,
        total_required=len(required_keywords),
        total_preferred=len(preferred_keywords),
        matched_count=len(matched_required) + len(matched_preferred),
        missing_count=len(missing_required) + len(missing_preferred),
        section_breakdown=section_breakdown
    )

def _find_keyword_in_text(keyword: str, text: str) -> Tuple[bool, int]:
    """Find a keyword in text using word boundaries to avoid partial matches"""
    if not keyword or not text:
        return False, 0
    
    # Escape keyword for regex and use word boundaries
    # Note: \b doesn't always work well with special chars like C++, so we handle them
    clean_kw = re.escape(keyword.lower())
    pattern = rf'\b{clean_kw}\b'
    
    # Fallback for special characters if \b fails
    matches = re.findall(pattern, text)
    if not matches:
        # If no match with boundaries, try a safer check for technical terms
        if any(c in keyword for c in "+#."):
             if f" {keyword.lower()} " in f" {text} ":
                 return True, 1
        return False, 0
        
    return True, len(matches)

def _flatten_skills(skills: Any) -> str:
    """Flatten resume skills into a single string"""
    if isinstance(skills, list):
        return " ".join(skills)
    elif isinstance(skills, dict):
        flat = []
        for v in skills.values():
            if isinstance(v, list):
                flat.extend(v)
        return " ".join(flat)
    return str(skills)

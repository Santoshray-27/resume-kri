import json
from typing import Dict, Any, List, Optional, Callable, Awaitable
from models.resume import Resume, TailorResponse
from prompts.tailoring import (
    get_jd_analysis_prompt,
    get_fact_registry_prompt,
    get_constrained_rewrite_prompt,
    get_simplified_tailor_prompt
)
from services.ats_scorer import calculate_ats_score
from utils.logger import logger

async def run_multi_stage_tailoring(
    resume: Resume,
    job_description: str,
    make_request_awaitable: Callable[[str, str], Awaitable[str]]
) -> TailorResponse:
    """
    Orchestrate the 3-stage tailoring pipeline.
    
    Stages:
    1. JD Analysis: Dissect the job description.
    2. Fact Registry: Extract raw facts from the resume.
    3. Constrained Rewrite: Tailor the resume using ONLY facts from the registry.
    
    Args:
        resume: The original Resume object
        job_description: The target job description
        make_request_awaitable: An async function that takes (system_prompt, user_prompt) 
                               and returns the LLM response.
    """
    logger.info("🚀 Starting 3-Stage Tailoring Pipeline")
    
    # STAGE 1: JD ANALYSIS
    logger.info("Stage 1: Analyzing Job Description...")
    jd_analysis_prompt = get_jd_analysis_prompt(job_description)
    jd_analysis_raw = await make_request_awaitable(
        "You are an expert ATS Analyst. Respond ONLY with JSON.",
        jd_analysis_prompt
    )
    jd_analysis = _parse_json_safely(jd_analysis_raw)
    
    # STAGE 2: FACT REGISTRY
    logger.info("Stage 2: Extracting Fact Registry...")
    # We pass a minimal version of the resume to save tokens
    minimal_resume = _extract_minimal_resume(resume)
    fact_registry_prompt = get_fact_registry_prompt(minimal_resume)
    fact_registry_raw = await make_request_awaitable(
        "You are a forensic resume analyst. Extract raw facts ONLY. Respond ONLY with JSON.",
        fact_registry_prompt
    )
    fact_registry = _parse_json_safely(fact_registry_raw)
    
    # STAGE 3: CONSTRAINED REWRITE
    logger.info("Stage 3: Performing Constrained Tailoring...")
    rewrite_prompt = get_constrained_rewrite_prompt(jd_analysis, fact_registry, minimal_resume)
    rewrite_raw = await make_request_awaitable(
        "You are an elite, truth-preserving resume writer. ONLY use facts from the registry. Respond ONLY with JSON.",
        rewrite_prompt
    )
    rewrite_result = _parse_json_safely(rewrite_raw)
    
    # MERGE & SCORE
    tailored_data = rewrite_result.get("tailoredResume", rewrite_result)
    enhanced_resume = _merge_tailored_content(resume, tailored_data)
    
    # Deterministic Algorithmic Scoring
    score_breakdown = calculate_ats_score(enhanced_resume, jd_analysis)
    
    return TailorResponse(
        tailoredResume=enhanced_resume,
        atsScore=score_breakdown.score,
        matchedKeywords=score_breakdown.matched_required + score_breakdown.matched_preferred,
        missingKeywords=score_breakdown.missing_required + score_breakdown.missing_preferred,
        suggestions=rewrite_result.get("suggestions", []),
        changes=rewrite_result.get("changes", [])
    )

async def run_simplified_tailoring(
    resume: Resume,
    job_description: str,
    make_request_awaitable: Callable[[str, str], Awaitable[str]]
) -> TailorResponse:
    """
    Simplified single-stage tailoring for smaller models (e.g., Sarvam).
    """
    logger.info("🚀 Starting Simplified Tailoring Pipeline")
    
    minimal_resume = _extract_minimal_resume(resume)
    prompt = get_simplified_tailor_prompt(minimal_resume, job_description)
    
    response_raw = await make_request_awaitable(
        "You are an expert resume writer. Respond ONLY with JSON.",
        prompt
    )
    result = _parse_json_safely(response_raw)
    
    tailored_data = result.get("tailoredResume", result)
    enhanced_resume = _merge_tailored_content(resume, tailored_data)
    
    # For simplified, we don't have JD analysis, so we use the AI's reported keywords as a fallback
    # but we could also run a basic extraction here if needed.
    # For now, we trust the AI's internal matching but cap it.
    
    matched = result.get("matchedKeywords", [])
    missing = result.get("missingKeywords", [])
    
    total = len(matched) + len(missing)
    ats_score = 75
    if total > 0:
        ats_score = int((len(matched) / total) * 100)

    return TailorResponse(
        tailoredResume=enhanced_resume,
        atsScore=ats_score,
        matchedKeywords=matched,
        missingKeywords=missing,
        suggestions=result.get("suggestions", []),
        changes=result.get("changes", [])
    )

def _parse_json_safely(text: str) -> Dict[str, Any]:
    """Helper to extract JSON even if wrapped in markdown or having preamble"""
    try:
        # Try direct parse
        return json.loads(text.strip())
    except json.JSONDecodeError:
        # Try regex extract
        import re
        match = re.search(r'\{[\s\S]*\}', text)
        if match:
            try:
                return json.loads(match.group())
            except:
                pass
    logger.warning(f"⚠️ JSON parsing failed for response: {text[:100]}...")
    return {}

def _extract_minimal_resume(resume: Resume) -> dict:
    """Helper to reduce token usage"""
    return {
        "summary": resume.personalInfo.summary or "",
        "experience": [
            {"company": exp.company, "position": exp.position, "description": exp.description}
            for exp in resume.experience
        ],
        "projects": [
            {"name": proj.name, "description": proj.description, "highlights": proj.highlights}
            for proj in resume.projects
        ],
        "skills": resume.skills
    }

def _merge_tailored_content(original: Resume, tailored: dict) -> Resume:
    """Merge tailored content back into original resume structure"""
    enhanced = original.model_copy(deep=True)
    
    if "personalInfo" in tailored and "summary" in tailored["personalInfo"]:
        enhanced.personalInfo.summary = tailored["personalInfo"]["summary"]
    elif "summary" in tailored:
         enhanced.personalInfo.summary = tailored["summary"]

    if "experience" in tailored:
        tailored_exps = {exp["company"]: exp["description"] for exp in tailored["experience"] if "company" in exp}
        for exp in enhanced.experience:
            if exp.company in tailored_exps:
                desc = tailored_exps[exp.company]
                exp.description = desc if isinstance(desc, list) else [desc]

    if "projects" in tailored:
        tailored_projs = {proj["name"]: proj.get("highlights", []) for proj in tailored["projects"] if "name" in proj}
        for proj in enhanced.projects:
            if proj.name in tailored_projs:
                highlights = tailored_projs[proj.name]
                proj.highlights = highlights if isinstance(highlights, list) else [highlights]

    if "skills" in tailored:
        enhanced.skills = tailored["skills"]

    return enhanced

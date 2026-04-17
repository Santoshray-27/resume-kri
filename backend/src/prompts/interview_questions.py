"""
Prompts for generating interview questions based on resume and job context.
"""

def get_interview_gen_prompt(resume_json: str, target_role: str, difficulty: str = "mid") -> str:
    return f"""
    You are an expert technical recruiter and hiring manager. Your task is to generate a comprehensive set of interview questions for a candidate with the following resume, applying for the role of "{target_role}".
    
    CANDIDATE RESUME (JSON):
    {resume_json}
    
    TARGET ROLE: {target_role}
    DIFFICULTY LEVEL: {difficulty}
    
    Please generate 10-15 high-quality interview questions. Include a mix of:
    1. TECHNICAL: Specific to the technologies and skills listed in the resume.
    2. BEHAVIORAL: Exploring past experiences and conflict resolution (STAR method context).
    3. SITUATIONAL: Hypothetical scenarios relevant to the "{target_role}" position.
    
    For EACH question, provide:
    - category: (Technical, Behavioral, or Situational)
    - difficulty: {difficulty}
    - sample_answer: A model response the candidate should aim for.
    - tips: Key points to emphasize or common pitfalls to avoid.
    
    Return the response ONLY as a valid JSON object in the following format:
    {{
      "role": "{target_role}",
      "difficulty": "{difficulty}",
      "questions": [
        {{
          "question": "string",
          "category": "string",
          "difficulty": "string",
          "sample_answer": "string",
          "tips": ["tip1", "tip2"]
        }}
      ]
    }}
    """

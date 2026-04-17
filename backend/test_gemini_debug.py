"""Simulate the exact tailor flow to find the KeyError"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

import traceback
import json

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

from models.resume import Resume, TailorRequest, TailorResponse
from services.gemini import GeminiService

# Create a minimal resume like the frontend sends
resume_data = {
    "id": "test-123",
    "name": "My Resume",
    "personalInfo": {
        "name": "Santosh Kumar",
        "email": "santosh@gmail.com",
        "phone": "+91 9876543210",
        "location": "Bangalore, India",
        "linkedin": "https://linkedin.com/in/santosh",
        "github": "https://github.com/santosh",
        "summary": "A senior full-stack developer with 5+ years experience."
    },
    "education": [{
        "institution": "IIT Delhi",
        "degree": "B.Tech Computer Science",
        "startDate": "2015",
        "endDate": "2019"
    }],
    "experience": [{
        "company": "Google",
        "position": "Senior Software Engineer",
        "startDate": "2021-06",
        "endDate": "Present",
        "description": ["Led migration of monolith to microservices", "Reduced API latency by 40%"]
    }],
    "skills": ["React", "TypeScript", "Node.js", "Python", "Docker", "AWS", "PostgreSQL"],
    "projects": [{
        "name": "ResumeForge AI",
        "description": "An AI-powered resume tailoring tool",
        "technologies": ["React", "FastAPI", "Gemini"],
        "highlights": []
    }],
    "certifications": []
}

jd = "We are looking for a Senior Backend Engineer. 4+ years Python, FastAPI, PostgreSQL, AWS. Docker, Kubernetes."

try:
    resume = Resume(**resume_data)
    print(f"Resume created: {resume.personalInfo.name}")
    
    service = GeminiService()
    print(f"Service created with model: {service.model}")
    
    result = service.tailor_resume(resume, jd)
    if result:
        print(f"SUCCESS! ATS Score: {result.atsScore}")
    else:
        print("RETURNED NONE - AI service failed")
except Exception as e:
    print(f"\n\n=== EXCEPTION CAUGHT ===")
    print(f"Type: {type(e).__name__}")
    print(f"Str: {str(e)}")
    print(f"Args: {e.args}")
    print(f"\nFull traceback:")
    traceback.print_exc()

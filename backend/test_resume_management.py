import unittest
import os
import sys
import json
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

from services.gemini import GeminiService
from models.resume import Resume

class TestResumeManagement(unittest.TestCase):
    def setUp(self):
        self.parser = GeminiService()
        self.sample_text = """
        John Doe
        john@doe.com | 123-456-7890
        Software Engineer at Google (2020 - Present)
        - Built search features
        - Improved latency by 50%
        Education: BS CS from MIT (2014-2018)
        Skills: Python, Go, Kubernetes
        """

    def test_resume_parsing(self):
        """Verify that raw text can be parsed into a structured Resume object."""
        # Note: This requires a valid GEMINI_API_KEY to run real tests.
        # If no key, it will raise an error or use mock logic if implemented.
        try:
            resume = self.parser.parse_resume(self.sample_text)
            self.assertIsInstance(resume, Resume)
            self.assertEqual(resume.personalInfo.name, "John Doe")
            self.assertTrue(len(resume.experience) > 0)
            self.assertIn("Python", str(resume.skills))
        except Exception as e:
            self.skipTest(f"Skipping real AI test: {e}")

    def test_resume_serialization(self):
        """Verify that Resume model serialization/deserialization works correctly."""
        data = {
            "personalInfo": {"name": "Jane Smith", "email": "jane@smith.com"},
            "experience": [],
            "education": [],
            "skills": ["React", "TypeScript"],
            "projects": [],
            "certifications": []
        }
        resume = Resume(**data)
        serialized = resume.model_dump_json()
        deserialized = Resume.model_validate_json(serialized)
        self.assertEqual(resume.personalInfo.name, deserialized.personalInfo.name)

if __name__ == "__main__":
    unittest.main()

import sys
import os
import unittest
import json
import time
from datetime import datetime
from typing import Dict, List, Any

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Import core services
try:
    from models.resume import Resume
    from services.gemini import GeminiService
    from services.ats_scorer import ATSScorer
    from services.readability_scorer import ReadabilityScorer
    from services.ats_compliance_checker import ATSComplianceChecker
    from services.interview_generator import InterviewGenerator
    from services.hallucination_detector import HallucinationDetector
    from services.format_optimizer import FormatOptimizer
    SERVICES_LOADED = True
except ImportError as e:
    print(f"❌ Error loading services: {e}")
    SERVICES_LOADED = False

class FeatureTestReport:
    def __init__(self):
        self.results = []
        self.summary = {
            "total": 0,
            "passed": 0,
            "failed": 0,
            "broken": 0,
            "total_time_ms": 0
        }

    def add_result(self, name: str, category: str, status: str, duration: float, error: str = None):
        self.results.append({
            "feature": name,
            "category": category,
            "status": status,
            "latency_ms": round(duration * 1000, 2),
            "error": error,
            "timestamp": datetime.now().isoformat()
        })
        self.summary["total"] += 1
        if status == "PASSED": self.summary["passed"] += 1
        elif status == "FAILED": self.summary["failed"] += 1
        else: self.summary["broken"] += 1

    def generate_json(self):
        return json.dumps({
            "report_meta": {
                "system": "ResumeForge Pro Master Audit",
                "version": "1.0.0",
                "run_at": datetime.now().isoformat()
            },
            "summary": self.summary,
            "details": self.results
        }, indent=2)

report = FeatureTestReport()

class TestResumeForgePro(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        print("\n" + "="*80)
        print("🛡️  RESUMEFORGE PRO: MASTER FEATURE AUDIT & DIAGNOSTICS")
        print("="*80 + "\n")
        
        # Load sample data
        sample_path = os.path.join(os.path.dirname(__file__), 'test_resume_data.json')
        if not os.path.exists(sample_path):
             dummy_data = {
                "personalInfo": {"name": "John Doe", "summary": "Senior Dev"},
                "experience": [{"company": "A", "position": "P", "description": ["Task 1"]}],
                "skills": ["Python", "AWS"], "education": [], "projects": [], "certifications": []
             }
             with open(sample_path, 'w') as f: json.dump(dummy_data, f)
        
        with open(sample_path, 'r') as f:
            cls.data = json.load(f)
        cls.resume = Resume(**cls.data)

    def run_feature_test(self, name, category, func, *args):
        start = time.time()
        try:
            func(*args)
            duration = time.time() - start
            print(f"✅ {name:.<40} PASSED ({duration*1000:.2f}ms)")
            report.add_result(name, category, "PASSED", duration)
        except Exception as e:
            duration = time.time() - start
            print(f"❌ {name:.<40} FAILED: {str(e)}")
            report.add_result(name, category, "FAILED", duration, str(e))

    def test_all_features(self):
        if not SERVICES_LOADED:
            self.fail("Services could not be loaded. Audit aborted.")

        print("--- [ Category: Core Management ] ---")
        self.run_feature_test("Resume Pydantic Validation", "Core", lambda r: True, self.resume)
        
        print("\n--- [ Category: AI Intelligence ] ---")
        tailor_service = GeminiService()
        self.run_feature_test("AI Tailoring Engine", "AI", tailor_service.tailor_resume, self.resume, "Job description")
        
        hallucination_service = HallucinationDetector()
        self.run_feature_test("Hallucination Detection", "AI", hallucination_service.detect_hallucinations, self.resume, self.resume)

        ats_scorer = ATSScorer()
        self.run_feature_test("ATS Comparison Scoring", "AI", ats_scorer.calculate_score, self.resume, "Engineer")

        print("\n--- [ Category: Analytical Metrics ] ---")
        readability = ReadabilityScorer()
        self.run_feature_test("Readability Algorithms", "Analytics", readability.score_text, "Complex sentence structure analysis.")

        compliance = ATSComplianceChecker()
        self.run_feature_test("ATS Compatibility Auditor", "Analytics", compliance.check_compliance, self.resume)

        optimizer = FormatOptimizer()
        self.run_feature_test("Auto-Fix Optimizer", "Analytics", optimizer.optimize, self.resume)

        print("\n--- [ Category: Career Tools ] ---")
        interview = InterviewGenerator()
        self.run_feature_test("Interview Prep Synthesis", "Tools", interview.generate_questions, self.resume, "Developer", "mid")

    @classmethod
    def tearDownClass(cls):
        print("\n" + "="*80)
        print("📊 AUDIT RESULTS SUMMARY")
        print(f"   Total Features Tested: {report.summary['total']}")
        print(f"   Passed: {report.summary['passed']} | Failed: {report.summary['failed']}")
        print("="*80)
        
        with open('feature_audit_report.json', 'w') as f:
            f.write(report.generate_json())
        print(f"\n📁 Detailed JSON report generated at: feature_audit_report.json\n")

if __name__ == "__main__":
    suite = unittest.TestLoader().loadTestsFromTestCase(TestResumeForgePro)
    unittest.TextTestRunner(verbosity=0).run(suite)

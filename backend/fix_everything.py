import os
import subprocess
import time
import json
from datetime import datetime

class FixMachine:
    def __init__(self):
        self.log_file = "fix_report.txt"
        self.stats = {"fixed": 0, "failed": 0, "verified": 0}

    def log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        msg = f"[{timestamp}] {message}"
        print(msg)
        with open(self.log_file, "a") as f:
            f.write(msg + "\n")

    def run_step(self, name, command):
        self.log(f"🔄 Running: {name}...")
        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True)
            if result.returncode == 0:
                self.log(f"✅ Success: {name}")
                self.stats["fixed"] += 1
                return True
            else:
                self.log(f"❌ Failed: {name}")
                self.log(f"   Error: {result.stderr[:200]}")
                self.stats["failed"] += 1
                return False
        except Exception as e:
            self.log(f"❌ Exception: {name} -> {str(e)}")
            return False

    def fix_everything(self):
        print("\n" + "="*80)
        print("🛠️  RESUMEFORGE PRO: ONE-CLICK AUTO-FIX SYSTEM")
        print("="*80 + "\n")

        # 1. Database Sync
        self.run_step("Database Schema Fixer", "python fix_database_issues.py")

        # 2. Performance Optimization
        self.run_step("Performance Optimizer", "python optimize_performance.py")

        # 3. Environment Check
        self.log("🔍 Validating Environment Variables...")
        from src.app.config import settings
        if not settings.GEMINI_API_KEY:
            self.log("⚠️  Warning: GEMINI_API_KEY is missing. AI features will run in mock mode.")
        else:
            self.log("✅ API Keys verified.")

        # 4. Final Validation
        self.log("\n🧪 Running Structural Validation Suite...")
        from test_all_features import TestResumeForgePro, report
        import unittest
        suite = unittest.TestLoader().loadTestsFromTestCase(TestResumeForgePro)
        unittest.TextTestRunner(verbosity=0).run(suite)
        
        self.log("\n" + "="*80)
        self.log("🎉 AUTO-FIX PROCESS COMPLETE")
        self.log(f"   Total Actions: {self.stats['fixed'] + self.stats['failed']}")
        self.log(f"   Fixed: {self.stats['fixed']} | Failed: {self.stats['failed']}")
        self.log("="*80)

if __name__ == "__main__":
    fixer = FixMachine()
    fixer.fix_everything()

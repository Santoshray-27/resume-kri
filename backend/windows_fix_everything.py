import os
import subprocess
import time
import json
import sys
from datetime import datetime

# Set output encoding to UTF-8 for Windows PowerShell compliance
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.detach())
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.detach())

class WindowsFixMachine:
    def __init__(self):
        self.log_file = "fix_report.txt"
        self.stats = {"fixed": 0, "failed": 0, "verified": 0}

    def log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        # Removed Unicode emojis for Windows compatibility
        msg = f"[{timestamp}] {message}"
        print(msg)
        try:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(msg + "\n")
        except:
            pass

    def run_step(self, name, command):
        self.log(f"RUNNING: {name}...")
        try:
            # Execute with shell=True to handle Windows path resolution
            # Explicitly setting environment for UTF-8 output if possible
            result = subprocess.run(
                command, 
                shell=True, 
                capture_output=True, 
                text=True, 
                encoding="utf-8",
                errors="replace"
            )
            if result.returncode == 0:
                self.log(f"SUCCESS: {name}")
                self.stats["fixed"] += 1
                return True
            else:
                self.log(f"FAILED: {name}")
                self.log(f"   Error: {result.stderr[:200]}")
                self.stats["failed"] += 1
                return False
        except Exception as e:
            self.log(f"EXCEPTION: {name} -> {str(e)}")
            return False

    def fix_everything(self):
        print("\n" + "="*80)
        print("RESUMEFORGE PRO: WINDOWS AUTO-FIX SYSTEM (STABLE)")
        print("="*80 + "\n")

        # 1. Database Sync
        self.run_step("Database Schema Fixer", "python fix_database_issues.py")

        # 2. Performance Optimization
        self.run_step("Performance Optimizer", "python optimize_performance.py")

        # 3. Environment Check
        self.log("Validating Environment Variables...")
        # Add src to path for direct import
        sys.path.append(os.path.join(os.getcwd(), 'src'))
        try:
            from app.config import settings
            if not settings.GEMINI_API_KEY:
                self.log("WARNING: GEMINI_API_KEY is missing. AI features will run in mock mode.")
            else:
                self.log("API Keys verified.")
        except ImportError:
            self.log("CRITICAL: src directory not found or models could not be imported.")

        # 4. Final Validation
        self.log("\nRunning Structural Validation Suite...")
        # Since we want to avoid Unicode issues, we'll run a simplified check or run python windows_test_features.py
        self.run_step("Final Feature Audit", "python test_all_features.py")
        
        self.log("\n" + "="*80)
        self.log("AUTO-FIX PROCESS COMPLETE")
        self.log(f"   Total Actions: {self.stats['fixed'] + self.stats['failed']}")
        self.log(f"   Fixed: {self.stats['fixed']} | Failed: {self.stats['failed']}")
        self.log("="*80)

if __name__ == "__main__":
    fixer = WindowsFixMachine()
    fixer.fix_everything()

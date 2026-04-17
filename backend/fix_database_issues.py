import sys
import os
from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String, JSON, DateTime, ForeignKey, text
from sqlalchemy.orm import Session

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from app.config import settings
from utils.logger import logger

def fix_migration_stability():
    """Ensure all required tables for new features exist and match the schema."""
    logger.info("🛠️  Syncing Database Tables...")
    
    engine = create_engine(settings.DATABASE_URL)
    with engine.begin() as conn:
        # Check for Audit Log table
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY,
                user_id INTEGER,
                action TEXT NOT NULL,
                resource_type TEXT,
                resource_id TEXT,
                before_state JSON,
                after_state JSON,
                ip_address TEXT,
                user_agent TEXT,
                status_code INTEGER,
                request_method TEXT,
                request_path TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """))
        
        # Check for Interview Session table
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS interview_sessions (
                id INTEGER PRIMARY KEY,
                user_id INTEGER,
                target_role TEXT NOT NULL,
                difficulty TEXT,
                questions_data JSON,
                practice_responses JSON,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """))
        
        # Optimize Indexes
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_audit_user ON audit_logs(user_id)"))
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_interview_user ON interview_sessions(user_id)"))
        
    logger.info("✅ Database schema synchronized and indexes optimized")

if __name__ == "__main__":
    fix_migration_stability()

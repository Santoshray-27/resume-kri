import sys
import os
from sqlalchemy import create_engine

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from app.config import settings
from database import Base
# Import all models to ensure they are registered with Base.metadata
from models.db_models import User, Resume, TailorHistory, ApplicationTracker, ScraperCache, ActionVerb, AuditLog, InterviewSession

def init_db():
    print(f"Initializing database at {settings.DATABASE_URL}...")
    engine = create_engine(settings.DATABASE_URL)
    Base.metadata.create_all(bind=engine)
    print("All tables created successfully.")

if __name__ == "__main__":
    init_db()

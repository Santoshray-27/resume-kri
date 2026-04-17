from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db
from models import db_models
from schemas import auth as schemas
from app.api.auth import get_current_active_user

router = APIRouter()

@router.post("/", response_model=schemas.ApplicationTracker, status_code=status.HTTP_201_CREATED)
def create_application(
    application: schemas.ApplicationTrackerCreate,
    db: Session = Depends(get_db),
    current_user: db_models.User = Depends(get_current_active_user)
):
    db_application = db_models.ApplicationTracker(
        **application.dict(),
        user_id=current_user.id
    )
    db.add(db_application)
    db.commit()
    db.refresh(db_application)
    return db_application

@router.get("/", response_model=List[schemas.ApplicationTracker])
def read_applications(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: db_models.User = Depends(get_current_active_user)
):
    query = db.query(db_models.ApplicationTracker).filter(db_models.ApplicationTracker.user_id == current_user.id)
    if status:
        query = query.filter(db_models.ApplicationTracker.status == status)
    return query.offset(skip).limit(limit).all()

@router.get("/{application_id}", response_model=schemas.ApplicationTracker)
def read_application(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: db_models.User = Depends(get_current_active_user)
):
    application = db.query(db_models.ApplicationTracker).filter(
        db_models.ApplicationTracker.id == application_id,
        db_models.ApplicationTracker.user_id == current_user.id
    ).first()
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    return application

@router.put("/{application_id}", response_model=schemas.ApplicationTracker)
def update_application(
    application_id: int,
    application_update: schemas.ApplicationTrackerCreate,
    db: Session = Depends(get_db),
    current_user: db_models.User = Depends(get_current_active_user)
):
    db_application = db.query(db_models.ApplicationTracker).filter(
        db_models.ApplicationTracker.id == application_id,
        db_models.ApplicationTracker.user_id == current_user.id
    ).first()
    if not db_application:
        raise HTTPException(status_code=404, detail="Application not found")

    for key, value in application_update.dict().items():
        setattr(db_application, key, value)

    db.commit()
    db.refresh(db_application)
    return db_application

@router.delete("/{application_id}")
def delete_application(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: db_models.User = Depends(get_current_active_user)
):
    db_application = db.query(db_models.ApplicationTracker).filter(
        db_models.ApplicationTracker.id == application_id,
        db_models.ApplicationTracker.user_id == current_user.id
    ).first()
    if not db_application:
        raise HTTPException(status_code=404, detail="Application not found")
    db.delete(db_application)
    db.commit()
    return {"message": "Application deleted"}

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import schemas
from app.services import lead_service

router = APIRouter(prefix="/leads", tags=["leads"])


@router.get("", response_model=List[schemas.LeadWithContacts])
def get_leads(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
) -> List[schemas.LeadWithContacts]:
    """Get list of leads with contacts."""
    return lead_service.get_leads(db, skip=skip, limit=limit)


@router.get("/{lead_id}", response_model=schemas.LeadWithContacts)
def get_lead(lead_id: int, db: Session = Depends(get_db)) -> schemas.LeadWithContacts:
    """Get lead details with contacts."""
    lead = lead_service.get_lead(db, lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead


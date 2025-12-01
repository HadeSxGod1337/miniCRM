from typing import Optional, List
from sqlalchemy.orm import Session
from app import models, schemas


def get_lead_by_external_id(db: Session, external_id: str) -> Optional[models.Lead]:
    """Find lead by external_id."""
    return db.query(models.Lead).filter(models.Lead.external_id == external_id).first()


def get_lead(db: Session, lead_id: int) -> Optional[models.Lead]:
    """Get lead by ID."""
    return db.query(models.Lead).filter(models.Lead.id == lead_id).first()


def get_leads(db: Session, skip: int = 0, limit: int = 100) -> List[models.Lead]:
    """Get list of leads."""
    return db.query(models.Lead).offset(skip).limit(limit).all()


def create_lead(db: Session, lead: schemas.LeadCreate) -> models.Lead:
    """Create a new lead."""
    db_lead = models.Lead(**lead.model_dump())
    db.add(db_lead)
    db.commit()
    db.refresh(db_lead)
    return db_lead


def get_or_create_lead(
    db: Session,
    external_id: str,
    name: Optional[str] = None,
    phone: Optional[str] = None,
    email: Optional[str] = None
) -> models.Lead:
    """Find existing lead by external_id or create a new one."""
    lead = get_lead_by_external_id(db, external_id)
    if lead:
        return lead
    
    lead_data = schemas.LeadCreate(
        external_id=external_id,
        name=name,
        phone=phone,
        email=email
    )
    return create_lead(db, lead_data)


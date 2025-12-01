from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import schemas, models
from app.services import lead_service, source_service, distribution_service

router = APIRouter(prefix="/contacts", tags=["contacts"])


@router.post("", response_model=schemas.ContactResponse, status_code=201)
def create_contact(
    contact_request: schemas.ContactCreateRequest,
    db: Session = Depends(get_db)
) -> schemas.ContactResponse:
    """
    Register a new contact (main endpoint).
    Finds/creates lead, selects operator, and creates contact.
    """
    source = source_service.get_source(db, contact_request.source_id)
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    
    lead = lead_service.get_or_create_lead(
        db=db,
        external_id=contact_request.external_id,
        name=contact_request.name,
        phone=contact_request.phone,
        email=contact_request.email
    )
    
    operator = distribution_service.select_operator(db, contact_request.source_id)
    
    contact = models.Contact(
        lead_id=lead.id,
        source_id=contact_request.source_id,
        operator_id=operator.id if operator else None,
        message=contact_request.message,
        status="active"
    )
    db.add(contact)
    db.commit()
    db.refresh(contact)
    
    return contact


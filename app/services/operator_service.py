from typing import Optional, List
from sqlalchemy.orm import Session
from app import models, schemas


def get_operator(db: Session, operator_id: int) -> Optional[models.Operator]:
    """Get operator by ID."""
    return db.query(models.Operator).filter(models.Operator.id == operator_id).first()


def get_operators(db: Session, skip: int = 0, limit: int = 100) -> List[models.Operator]:
    """Get list of operators."""
    return db.query(models.Operator).offset(skip).limit(limit).all()


def create_operator(db: Session, operator: schemas.OperatorCreate) -> models.Operator:
    """Create a new operator."""
    db_operator = models.Operator(**operator.model_dump())
    db.add(db_operator)
    db.commit()
    db.refresh(db_operator)
    return db_operator


def update_operator(
    db: Session,
    operator_id: int,
    operator_update: schemas.OperatorUpdate
) -> Optional[models.Operator]:
    """Update operator."""
    db_operator = get_operator(db, operator_id)
    if not db_operator:
        return None
    
    update_data = operator_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_operator, field, value)
    
    db.commit()
    db.refresh(db_operator)
    return db_operator


def get_operator_current_load(db: Session, operator_id: int) -> int:
    """Calculate operator's current load (number of active contacts)."""
    return db.query(models.Contact).filter(
        models.Contact.operator_id == operator_id,
        models.Contact.status == "active"
    ).count()


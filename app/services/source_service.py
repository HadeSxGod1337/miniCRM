from typing import Optional, List
from sqlalchemy.orm import Session
from app import models, schemas


def get_source(db: Session, source_id: int) -> Optional[models.Source]:
    """Get source by ID."""
    return db.query(models.Source).filter(models.Source.id == source_id).first()


def get_sources(db: Session, skip: int = 0, limit: int = 100) -> List[models.Source]:
    """Get list of sources."""
    return db.query(models.Source).offset(skip).limit(limit).all()


def create_source(db: Session, source: schemas.SourceCreate) -> models.Source:
    """Create a new source."""
    db_source = models.Source(**source.model_dump())
    db.add(db_source)
    db.commit()
    db.refresh(db_source)
    return db_source


def get_source_operators(db: Session, source_id: int) -> List[models.SourceOperator]:
    """Get list of source operators with weights."""
    return db.query(models.SourceOperator).filter(
        models.SourceOperator.source_id == source_id
    ).all()


def set_source_operators(
    db: Session,
    source_id: int,
    operators: List[schemas.SourceOperatorConfig]
) -> List[models.SourceOperator]:
    """Configure operators and weights for a source."""
    db.query(models.SourceOperator).filter(
        models.SourceOperator.source_id == source_id
    ).delete()
    
    for op_config in operators:
        source_operator = models.SourceOperator(
            source_id=source_id,
            operator_id=op_config.operator_id,
            weight=op_config.weight
        )
        db.add(source_operator)
    
    db.commit()
    return get_source_operators(db, source_id)


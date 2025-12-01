from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import schemas
from app.services import source_service

router = APIRouter(prefix="/sources", tags=["sources"])


@router.post("", response_model=schemas.SourceResponse, status_code=201)
def create_source(
    source: schemas.SourceCreate,
    db: Session = Depends(get_db)
) -> schemas.SourceResponse:
    """Create a new source (bot)."""
    return source_service.create_source(db, source)


@router.get("", response_model=List[schemas.SourceResponse])
def get_sources(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
) -> List[schemas.SourceResponse]:
    """Get list of sources."""
    return source_service.get_sources(db, skip=skip, limit=limit)


@router.get("/{source_id}/operators", response_model=List[schemas.SourceOperatorResponse])
def get_source_operators(
    source_id: int,
    db: Session = Depends(get_db)
) -> List[schemas.SourceOperatorResponse]:
    """Get operator configuration for a source."""
    source = source_service.get_source(db, source_id)
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    
    return source_service.get_source_operators(db, source_id)


@router.post("/{source_id}/operators", response_model=List[schemas.SourceOperatorResponse])
def set_source_operators(
    source_id: int,
    operators: List[schemas.SourceOperatorConfig],
    db: Session = Depends(get_db)
) -> List[schemas.SourceOperatorResponse]:
    """Configure operators and weights for a source."""
    source = source_service.get_source(db, source_id)
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    
    return source_service.set_source_operators(db, source_id, operators)


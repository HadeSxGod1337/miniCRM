from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import schemas
from app.services import operator_service

router = APIRouter(prefix="/operators", tags=["operators"])


@router.post("", response_model=schemas.OperatorResponse, status_code=201)
def create_operator(
    operator: schemas.OperatorCreate,
    db: Session = Depends(get_db)
) -> schemas.OperatorResponse:
    """Create a new operator."""
    return operator_service.create_operator(db, operator)


@router.get("", response_model=List[schemas.OperatorResponse])
def get_operators(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
) -> List[schemas.OperatorResponse]:
    """Get list of operators."""
    return operator_service.get_operators(db, skip=skip, limit=limit)


@router.get("/{operator_id}", response_model=schemas.OperatorResponse)
def get_operator(
    operator_id: int,
    db: Session = Depends(get_db)
) -> schemas.OperatorResponse:
    """Get operator by ID."""
    operator = operator_service.get_operator(db, operator_id)
    if not operator:
        raise HTTPException(status_code=404, detail="Operator not found")
    return operator


@router.patch("/{operator_id}", response_model=schemas.OperatorResponse)
def update_operator(
    operator_id: int,
    operator_update: schemas.OperatorUpdate,
    db: Session = Depends(get_db)
) -> schemas.OperatorResponse:
    """Update operator (activity status, load limit)."""
    operator = operator_service.update_operator(db, operator_id, operator_update)
    if not operator:
        raise HTTPException(status_code=404, detail="Operator not found")
    return operator


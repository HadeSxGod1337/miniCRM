from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from typing import List
from app.database import get_db
from app import models, schemas

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/distribution", response_model=List[schemas.DistributionStats])
def get_distribution_stats(
    db: Session = Depends(get_db)
) -> List[schemas.DistributionStats]:
    """
    Get distribution statistics for contacts by operators and sources.
    Shows current load and traffic distribution.
    """
    stats_query = db.query(
        models.Operator.id.label('operator_id'),
        models.Operator.name.label('operator_name'),
        models.Source.id.label('source_id'),
        models.Source.name.label('source_name'),
        func.count(models.Contact.id).label('total_contacts'),
        func.sum(case((models.Contact.status == 'active', 1), else_=0)).label('active_contacts'),
        models.Operator.load_limit.label('load_limit')
    ).join(
        models.Contact, models.Contact.operator_id == models.Operator.id
    ).join(
        models.Source, models.Contact.source_id == models.Source.id
    ).group_by(
        models.Operator.id,
        models.Operator.name,
        models.Source.id,
        models.Source.name,
        models.Operator.load_limit
    ).all()
    
    return [
        schemas.DistributionStats(
            operator_id=row.operator_id,
            operator_name=row.operator_name,
            source_id=row.source_id,
            source_name=row.source_name,
            total_contacts=row.total_contacts or 0,
            active_contacts=int(row.active_contacts or 0),
            current_load=int(row.active_contacts or 0),
            load_limit=row.load_limit
        )
        for row in stats_query
    ]


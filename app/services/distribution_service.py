from typing import Optional, Dict, List, Any
from sqlalchemy.orm import Session
from sqlalchemy import func
from app import models
from app.services.operator_service import get_operator_current_load


def get_available_operators(db: Session, source_id: int) -> List[Dict[str, Any]]:
    """Get available operators for a source (active and within load limit)."""
    source_operators = db.query(models.SourceOperator).filter(
        models.SourceOperator.source_id == source_id
    ).all()
    
    available = []
    for source_operator in source_operators:
        operator = source_operator.operator
        if not operator.is_active:
            continue
        
        current_load = get_operator_current_load(db, operator.id)
        if current_load < operator.load_limit:
            available.append({
                'operator': operator,
                'weight': source_operator.weight,
                'current_load': current_load,
                'load_limit': operator.load_limit
            })
    
    return available


def select_operator(db: Session, source_id: int) -> Optional[models.Operator]:
    """
    Deterministic operator selection based on weights and contact history.
    Selects operator with current ratio below target ratio.
    """
    available = get_available_operators(db, source_id)
    
    if not available:
        return None
    
    if len(available) == 1:
        return available[0]['operator']
    
    total_contacts = db.query(func.count(models.Contact.id)).filter(
        models.Contact.source_id == source_id
    ).scalar() or 0
    
    total_weight = sum(op['weight'] for op in available)
    
    operator_ratios = []
    for op_data in available:
        operator = op_data['operator']
        weight = op_data['weight']
        
        operator_contacts = db.query(func.count(models.Contact.id)).filter(
            models.Contact.source_id == source_id,
            models.Contact.operator_id == operator.id
        ).scalar() or 0
        
        current_ratio = operator_contacts / total_contacts if total_contacts > 0 else 0
        target_ratio = weight / total_weight
        ratio = current_ratio / target_ratio if target_ratio > 0 else 0
        
        operator_ratios.append({
            'operator': operator,
            'ratio': ratio,
            'current_load': op_data['current_load'],
            'load_limit': op_data['load_limit']
        })
    
    operator_ratios.sort(key=lambda x: x['ratio'])
    
    for op_ratio in operator_ratios:
        if op_ratio['current_load'] < op_ratio['load_limit']:
            return op_ratio['operator']
    
    return None


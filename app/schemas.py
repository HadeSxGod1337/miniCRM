from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict


class OperatorBase(BaseModel):
    name: str
    is_active: bool = True
    load_limit: int = 10


class OperatorCreate(OperatorBase):
    pass


class OperatorUpdate(BaseModel):
    name: Optional[str] = None
    is_active: Optional[bool] = None
    load_limit: Optional[int] = None


class OperatorResponse(OperatorBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


class LeadBase(BaseModel):
    external_id: str
    name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None


class LeadCreate(LeadBase):
    pass


class LeadResponse(LeadBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


class SourceBase(BaseModel):
    name: str


class SourceCreate(SourceBase):
    pass


class SourceResponse(SourceBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


class SourceOperatorConfig(BaseModel):
    operator_id: int
    weight: int


class SourceOperatorResponse(BaseModel):
    id: int
    source_id: int
    operator_id: int
    weight: int
    operator: OperatorResponse
    model_config = ConfigDict(from_attributes=True)


class ContactBase(BaseModel):
    message: Optional[str] = None
    status: str = "active"


class ContactCreate(ContactBase):
    lead_id: int
    source_id: int
    operator_id: Optional[int] = None


class ContactResponse(ContactBase):
    id: int
    lead_id: int
    source_id: int
    operator_id: Optional[int] = None
    created_at: datetime
    lead: LeadResponse
    source: SourceResponse
    operator: Optional[OperatorResponse] = None
    model_config = ConfigDict(from_attributes=True)


class ContactCreateRequest(BaseModel):
    external_id: str
    source_id: int
    message: Optional[str] = None
    name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None


class LeadWithContacts(LeadResponse):
    contacts: List[ContactResponse] = []
    model_config = ConfigDict(from_attributes=True)


class DistributionStats(BaseModel):
    operator_id: int
    operator_name: str
    source_id: int
    source_name: str
    total_contacts: int
    active_contacts: int
    current_load: int
    load_limit: int


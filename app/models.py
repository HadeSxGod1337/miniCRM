from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Operator(Base):
    """Operator model representing a staff member handling lead contacts."""
    __tablename__ = "operators"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    load_limit = Column(Integer, default=10, nullable=False)

    contacts = relationship("Contact", back_populates="operator")


class Lead(Base):
    """Lead model representing an end customer who can contact through different sources."""
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String(100), unique=True, nullable=False, index=True)
    name = Column(String(200), nullable=True)
    phone = Column(String(20), nullable=True)
    email = Column(String(100), nullable=True)

    contacts = relationship("Contact", back_populates="lead")


class Source(Base):
    """Source/Bot model representing a channel from which contacts originate."""
    __tablename__ = "sources"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)

    source_operators = relationship("SourceOperator", back_populates="source", cascade="all, delete-orphan")
    contacts = relationship("Contact", back_populates="source")


class SourceOperator(Base):
    """Association model linking sources and operators with distribution weights."""
    __tablename__ = "source_operators"

    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(Integer, ForeignKey("sources.id"), nullable=False)
    operator_id = Column(Integer, ForeignKey("operators.id"), nullable=False)
    weight = Column(Integer, nullable=False, default=1)

    source = relationship("Source", back_populates="source_operators")
    operator = relationship("Operator")

    __table_args__ = (
        UniqueConstraint('source_id', 'operator_id', name='uq_source_operator'),
    )


class Contact(Base):
    """Contact model representing a specific contact instance from a lead through a source."""
    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False)
    source_id = Column(Integer, ForeignKey("sources.id"), nullable=False)
    operator_id = Column(Integer, ForeignKey("operators.id"), nullable=True)
    status = Column(String(20), default="active", nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    message = Column(Text, nullable=True)

    lead = relationship("Lead", back_populates="contacts")
    source = relationship("Source", back_populates="contacts")
    operator = relationship("Operator", back_populates="contacts")


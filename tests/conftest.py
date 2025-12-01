import pytest
import os
import tempfile
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app import models


@pytest.fixture(scope="function")
def test_db():
    """Create test database for each test."""
    fd, db_path = tempfile.mkstemp(suffix='.db')
    os.close(fd)
    
    TEST_DATABASE_URL = f"sqlite:///{db_path}"
    engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    
    yield engine
    
    engine.dispose()
    try:
        if os.path.exists(db_path):
            os.remove(db_path)
    except PermissionError:
        pass


@pytest.fixture(scope="function")
def db_session(test_db):
    """Database session for tests."""
    Base.metadata.create_all(bind=test_db)
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_db)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def test_operator(db_session):
    """Create test operator."""
    operator = models.Operator(
        name="Test Operator",
        is_active=True,
        load_limit=10
    )
    db_session.add(operator)
    db_session.commit()
    db_session.refresh(operator)
    return operator


@pytest.fixture
def test_operators(db_session):
    """Create multiple test operators."""
    operators = []
    for i in range(3):
        operator = models.Operator(
            name=f"Operator {i+1}",
            is_active=True,
            load_limit=10
        )
        db_session.add(operator)
        operators.append(operator)
    db_session.commit()
    for op in operators:
        db_session.refresh(op)
    return operators


@pytest.fixture
def test_source(db_session):
    """Create test source."""
    source = models.Source(name="Test Source")
    db_session.add(source)
    db_session.commit()
    db_session.refresh(source)
    return source


@pytest.fixture
def test_lead(db_session):
    """Create test lead."""
    lead = models.Lead(
        external_id="test_lead_123",
        name="Test Lead",
        phone="+79001234567",
        email="test@example.com"
    )
    db_session.add(lead)
    db_session.commit()
    db_session.refresh(lead)
    return lead


@pytest.fixture
def setup_test_data(db_session):
    """Comprehensive test setup: operators + source + weights."""
    operator1 = models.Operator(name="Operator 1", is_active=True, load_limit=10)
    operator2 = models.Operator(name="Operator 2", is_active=True, load_limit=10)
    db_session.add(operator1)
    db_session.add(operator2)
    db_session.commit()
    db_session.refresh(operator1)
    db_session.refresh(operator2)
    
    source = models.Source(name="Telegram Bot")
    db_session.add(source)
    db_session.commit()
    db_session.refresh(source)
    
    so1 = models.SourceOperator(source_id=source.id, operator_id=operator1.id, weight=10)
    so2 = models.SourceOperator(source_id=source.id, operator_id=operator2.id, weight=30)
    db_session.add(so1)
    db_session.add(so2)
    db_session.commit()
    
    return {
        "operators": [operator1, operator2],
        "source": source,
        "source_operators": [so1, so2]
    }


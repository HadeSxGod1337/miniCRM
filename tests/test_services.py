import pytest
from app import models, schemas
from app.services import operator_service, lead_service, source_service


class TestOperatorService:
    """Тесты для operator_service"""
    
    def test_create_operator(self, db_session):
        """Тест создания оператора"""
        operator_data = schemas.OperatorCreate(
            name="Новый оператор",
            is_active=True,
            load_limit=15
        )
        operator = operator_service.create_operator(db_session, operator_data)
        
        assert operator.id is not None
        assert operator.name == "Новый оператор"
        assert operator.is_active is True
        assert operator.load_limit == 15
    
    def test_get_operator(self, db_session, test_operator):
        """Тест получения оператора"""
        operator = operator_service.get_operator(db_session, test_operator.id)
        assert operator is not None
        assert operator.id == test_operator.id
        assert operator.name == test_operator.name
    
    def test_get_operators(self, db_session, test_operators):
        """Тест получения списка операторов"""
        operators = operator_service.get_operators(db_session)
        assert len(operators) >= len(test_operators)
    
    def test_update_operator(self, db_session, test_operator):
        """Тест обновления оператора"""
        update_data = schemas.OperatorUpdate(
            is_active=False,
            load_limit=20
        )
        updated = operator_service.update_operator(db_session, test_operator.id, update_data)
        
        assert updated.is_active is False
        assert updated.load_limit == 20
        assert updated.name == test_operator.name
    
    def test_get_operator_current_load(self, db_session, test_operator, test_source, test_lead):
        """Тест подсчета текущей нагрузки оператора"""
        # Создаем активные обращения
        contact1 = models.Contact(
            lead_id=test_lead.id,
            source_id=test_source.id,
            operator_id=test_operator.id,
            status="active"
        )
        contact2 = models.Contact(
            lead_id=test_lead.id,
            source_id=test_source.id,
            operator_id=test_operator.id,
            status="active"
        )
        # Закрытое обращение не должно учитываться
        contact3 = models.Contact(
            lead_id=test_lead.id,
            source_id=test_source.id,
            operator_id=test_operator.id,
            status="closed"
        )
        db_session.add_all([contact1, contact2, contact3])
        db_session.commit()
        
        load = operator_service.get_operator_current_load(db_session, test_operator.id)
        assert load == 2


class TestLeadService:
    """Тесты для lead_service"""
    
    def test_create_lead(self, db_session):
        """Тест создания лида"""
        lead_data = schemas.LeadCreate(
            external_id="new_lead_456",
            name="Новый лид",
            phone="+79001234567"
        )
        lead = lead_service.create_lead(db_session, lead_data)
        
        assert lead.id is not None
        assert lead.external_id == "new_lead_456"
        assert lead.name == "Новый лид"
    
    def test_get_lead_by_external_id(self, db_session, test_lead):
        """Тест поиска лида по external_id"""
        lead = lead_service.get_lead_by_external_id(db_session, test_lead.external_id)
        assert lead is not None
        assert lead.id == test_lead.id
        assert lead.external_id == test_lead.external_id
    
    def test_get_or_create_lead_existing(self, db_session, test_lead):
        """Тест get_or_create для существующего лида"""
        lead = lead_service.get_or_create_lead(
            db_session,
            external_id=test_lead.external_id,
            name="Другое имя"
        )
        assert lead.id == test_lead.id
        assert lead.name == test_lead.name  # Имя не должно измениться
    
    def test_get_or_create_lead_new(self, db_session):
        """Тест get_or_create для нового лида"""
        lead = lead_service.get_or_create_lead(
            db_session,
            external_id="new_external_789",
            name="Новый лид",
            phone="+79007654321"
        )
        assert lead.id is not None
        assert lead.external_id == "new_external_789"
        assert lead.name == "Новый лид"


class TestSourceService:
    """Тесты для source_service"""
    
    def test_create_source(self, db_session):
        """Тест создания источника"""
        source_data = schemas.SourceCreate(name="WhatsApp Bot")
        source = source_service.create_source(db_session, source_data)
        
        assert source.id is not None
        assert source.name == "WhatsApp Bot"
    
    def test_get_source(self, db_session, test_source):
        """Тест получения источника"""
        source = source_service.get_source(db_session, test_source.id)
        assert source is not None
        assert source.id == test_source.id
    
    def test_set_source_operators(self, db_session, test_source, test_operators):
        """Тест настройки операторов и весов для источника"""
        configs = [
            schemas.SourceOperatorConfig(operator_id=test_operators[0].id, weight=10),
            schemas.SourceOperatorConfig(operator_id=test_operators[1].id, weight=30),
        ]
        
        source_operators = source_service.set_source_operators(
            db_session,
            test_source.id,
            configs
        )
        
        assert len(source_operators) == 2
        weights = {so.operator_id: so.weight for so in source_operators}
        assert weights[test_operators[0].id] == 10
        assert weights[test_operators[1].id] == 30
    
    def test_get_source_operators(self, db_session, test_source, test_operators):
        """Тест получения операторов источника"""
        # Сначала настраиваем
        configs = [
            schemas.SourceOperatorConfig(operator_id=test_operators[0].id, weight=15),
        ]
        source_service.set_source_operators(db_session, test_source.id, configs)
        
        # Затем получаем
        source_operators = source_service.get_source_operators(db_session, test_source.id)
        assert len(source_operators) == 1
        assert source_operators[0].operator_id == test_operators[0].id
        assert source_operators[0].weight == 15


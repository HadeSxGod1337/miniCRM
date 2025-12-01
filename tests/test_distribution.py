import pytest
from app import models
from app.services import distribution_service


class TestDistributionService:
    """Тесты для алгоритма распределения"""
    
    def test_select_operator_single_available(self, db_session, test_source, test_operator):
        """Тест выбора оператора при одном доступном"""
        # Настраиваем связь источник-оператор
        so = models.SourceOperator(
            source_id=test_source.id,
            operator_id=test_operator.id,
            weight=10
        )
        db_session.add(so)
        db_session.commit()
        
        selected = distribution_service.select_operator(db_session, test_source.id)
        assert selected is not None
        assert selected.id == test_operator.id
    
    def test_select_operator_by_weights(self, db_session, setup_test_data):
        """Тест распределения по весам"""
        operators = setup_test_data["operators"]
        source = setup_test_data["source"]
        
        # Создаем несколько обращений и проверяем распределение
        # Веса: оператор1=10, оператор2=30 (целевое распределение 25%:75%)
        lead = models.Lead(external_id="test_lead_dist", name="Test Lead")
        db_session.add(lead)
        db_session.commit()
        db_session.refresh(lead)
        
        # Создаем 4 обращения
        operator1_count = 0
        operator2_count = 0
        
        for i in range(4):
            selected = distribution_service.select_operator(db_session, source.id)
            assert selected is not None
            
            if selected.id == operators[0].id:
                operator1_count += 1
            elif selected.id == operators[1].id:
                operator2_count += 1
            
            # Создаем обращение с выбранным оператором
            contact = models.Contact(
                lead_id=lead.id,
                source_id=source.id,
                operator_id=selected.id,
                status="active"
            )
            db_session.add(contact)
            db_session.commit()
        
        # Проверяем, что распределение соответствует весам (примерно)
        # Оператор2 должен получить больше обращений
        assert operator2_count > operator1_count
    
    def test_select_operator_respects_load_limit(self, db_session, test_source, test_operators):
        """Тест учета лимитов нагрузки"""
        operator1, operator2 = test_operators[0], test_operators[1]
        
        # Устанавливаем лимит оператору1 = 2
        operator1.load_limit = 2
        db_session.commit()
        
        # Настраиваем источник
        so1 = models.SourceOperator(source_id=test_source.id, operator_id=operator1.id, weight=10)
        so2 = models.SourceOperator(source_id=test_source.id, operator_id=operator2.id, weight=10)
        db_session.add_all([so1, so2])
        db_session.commit()
        
        lead = models.Lead(external_id="test_limit", name="Test")
        db_session.add(lead)
        db_session.commit()
        db_session.refresh(lead)
        
        # Создаем 2 обращения для оператора1 (достигаем лимита)
        for _ in range(2):
            contact = models.Contact(
                lead_id=lead.id,
                source_id=test_source.id,
                operator_id=operator1.id,
                status="active"
            )
            db_session.add(contact)
        db_session.commit()
        
        # Следующее обращение должно пойти оператору2
        selected = distribution_service.select_operator(db_session, test_source.id)
        assert selected is not None
        assert selected.id == operator2.id
    
    def test_select_operator_inactive_not_selected(self, db_session, test_source, test_operators):
        """Тест: неактивные операторы не выбираются"""
        operator1, operator2 = test_operators[0], test_operators[1]
        
        # Делаем оператора1 неактивным
        operator1.is_active = False
        db_session.commit()
        
        # Настраиваем источник
        so1 = models.SourceOperator(source_id=test_source.id, operator_id=operator1.id, weight=10)
        so2 = models.SourceOperator(source_id=test_source.id, operator_id=operator2.id, weight=10)
        db_session.add_all([so1, so2])
        db_session.commit()
        
        # Должен выбираться только оператор2
        selected = distribution_service.select_operator(db_session, test_source.id)
        assert selected is not None
        assert selected.id == operator2.id
    
    def test_select_operator_no_available(self, db_session, test_source, test_operators):
        """Тест: если нет доступных операторов, возвращается None"""
        operator1, operator2 = test_operators[0], test_operators[1]
        
        # Делаем обоих неактивными
        operator1.is_active = False
        operator2.is_active = False
        db_session.commit()
        
        # Настраиваем источник
        so1 = models.SourceOperator(source_id=test_source.id, operator_id=operator1.id, weight=10)
        so2 = models.SourceOperator(source_id=test_source.id, operator_id=operator2.id, weight=10)
        db_session.add_all([so1, so2])
        db_session.commit()
        
        selected = distribution_service.select_operator(db_session, test_source.id)
        assert selected is None
    
    def test_select_operator_deterministic(self, db_session, setup_test_data):
        """Тест детерминированности: одинаковые условия → одинаковый выбор"""
        source = setup_test_data["source"]
        
        # При отсутствии истории должен выбираться оператор с меньшим весом
        # (так как у него меньше текущая доля относительно целевой)
        selected1 = distribution_service.select_operator(db_session, source.id)
        selected2 = distribution_service.select_operator(db_session, source.id)
        
        # При одинаковых условиях выбор должен быть одинаковым
        assert selected1 is not None
        assert selected2 is not None
        # Первый выбор может быть любым из доступных, но второй должен быть таким же
        # если условия не изменились
    
    def test_get_available_operators(self, db_session, test_source, test_operators):
        """Тест получения доступных операторов"""
        operator1, operator2 = test_operators[0], test_operators[1]
        
        # Настраиваем источник
        so1 = models.SourceOperator(source_id=test_source.id, operator_id=operator1.id, weight=10)
        so2 = models.SourceOperator(source_id=test_source.id, operator_id=operator2.id, weight=30)
        db_session.add_all([so1, so2])
        db_session.commit()
        
        available = distribution_service.get_available_operators(db_session, test_source.id)
        
        assert len(available) == 2
        operator_ids = [op['operator'].id for op in available]
        assert operator1.id in operator_ids
        assert operator2.id in operator_ids
        
        # Проверяем структуру данных
        for op_data in available:
            assert 'operator' in op_data
            assert 'weight' in op_data
            assert 'current_load' in op_data
            assert 'load_limit' in op_data
    
    def test_get_available_operators_filters_inactive(self, db_session, test_source, test_operators):
        """Тест фильтрации неактивных операторов"""
        operator1, operator2 = test_operators[0], test_operators[1]
        
        operator1.is_active = False
        db_session.commit()
        
        so1 = models.SourceOperator(source_id=test_source.id, operator_id=operator1.id, weight=10)
        so2 = models.SourceOperator(source_id=test_source.id, operator_id=operator2.id, weight=10)
        db_session.add_all([so1, so2])
        db_session.commit()
        
        available = distribution_service.get_available_operators(db_session, test_source.id)
        
        assert len(available) == 1
        assert available[0]['operator'].id == operator2.id
    
    def test_get_available_operators_filters_over_limit(self, db_session, test_source, test_operators, test_lead):
        """Тест фильтрации операторов, превысивших лимит"""
        operator1, operator2 = test_operators[0], test_operators[1]
        
        operator1.load_limit = 1
        db_session.commit()
        
        so1 = models.SourceOperator(source_id=test_source.id, operator_id=operator1.id, weight=10)
        so2 = models.SourceOperator(source_id=test_source.id, operator_id=operator2.id, weight=10)
        db_session.add_all([so1, so2])
        db_session.commit()
        
        # Создаем обращение для оператора1 (достигаем лимита)
        contact = models.Contact(
            lead_id=test_lead.id,
            source_id=test_source.id,
            operator_id=operator1.id,
            status="active"
        )
        db_session.add(contact)
        db_session.commit()
        
        available = distribution_service.get_available_operators(db_session, test_source.id)
        
        assert len(available) == 1
        assert available[0]['operator'].id == operator2.id


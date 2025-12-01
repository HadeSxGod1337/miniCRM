import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import get_db
from app import models


@pytest.fixture
def client(db_session, test_db):
    """TestClient для тестирования API"""
    # Убеждаемся, что таблицы созданы
    from app.database import Base
    Base.metadata.create_all(bind=test_db)
    
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


class TestOperatorsAPI:
    """Тесты API эндпоинтов операторов"""
    
    def test_create_operator(self, client, db_session):
        """Тест создания оператора через API"""
        response = client.post("/operators", json={
            "name": "API Оператор",
            "is_active": True,
            "load_limit": 15
        })
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "API Оператор"
        assert data["is_active"] is True
        assert data["load_limit"] == 15
        assert "id" in data
    
    def test_get_operators(self, client, db_session, test_operators):
        """Тест получения списка операторов"""
        response = client.get("/operators")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= len(test_operators)
    
    def test_get_operator(self, client, db_session, test_operator):
        """Тест получения оператора по ID"""
        response = client.get(f"/operators/{test_operator.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_operator.id
        assert data["name"] == test_operator.name
    
    def test_get_operator_not_found(self, client, db_session):
        """Тест получения несуществующего оператора"""
        response = client.get("/operators/99999")
        assert response.status_code == 404
    
    def test_update_operator(self, client, db_session, test_operator):
        """Тест обновления оператора"""
        response = client.patch(f"/operators/{test_operator.id}", json={
            "is_active": False,
            "load_limit": 20
        })
        assert response.status_code == 200
        data = response.json()
        assert data["is_active"] is False
        assert data["load_limit"] == 20


class TestSourcesAPI:
    """Тесты API эндпоинтов источников"""
    
    def test_create_source(self, client, db_session):
        """Тест создания источника через API"""
        response = client.post("/sources", json={
            "name": "Viber Bot"
        })
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Viber Bot"
        assert "id" in data
    
    def test_get_sources(self, client, db_session, test_source):
        """Тест получения списка источников"""
        response = client.get("/sources")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
    
    def test_set_source_operators(self, client, db_session, test_source, test_operators):
        """Тест настройки операторов для источника"""
        response = client.post(
            f"/sources/{test_source.id}/operators",
            json=[
                {"operator_id": test_operators[0].id, "weight": 10},
                {"operator_id": test_operators[1].id, "weight": 30}
            ]
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
    
    def test_get_source_operators(self, client, db_session, test_source, test_operators):
        """Тест получения операторов источника"""
        # Сначала настраиваем
        client.post(
            f"/sources/{test_source.id}/operators",
            json=[{"operator_id": test_operators[0].id, "weight": 15}]
        )
        
        # Затем получаем
        response = client.get(f"/sources/{test_source.id}/operators")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["operator_id"] == test_operators[0].id


class TestContactsAPI:
    """Тесты API эндпоинта обращений (основной)"""
    
    def test_create_contact(self, client, db_session, setup_test_data):
        """Тест создания обращения через API"""
        source = setup_test_data["source"]
        
        response = client.post("/contacts", json={
            "external_id": "api_lead_123",
            "source_id": source.id,
            "message": "Тестовое сообщение"
        })
        assert response.status_code == 201
        data = response.json()
        assert data["source_id"] == source.id
        assert data["message"] == "Тестовое сообщение"
        assert "lead_id" in data
        # Оператор должен быть назначен
        assert data["operator_id"] is not None
    
    def test_create_contact_creates_lead(self, client, db_session, setup_test_data):
        """Тест: создание обращения создает лида если его нет"""
        source = setup_test_data["source"]
        
        response = client.post("/contacts", json={
            "external_id": "new_api_lead_456",
            "source_id": source.id
        })
        assert response.status_code == 201
        data = response.json()
        assert "lead_id" in data
        
        # Проверяем, что лид создан
        from app.services import lead_service
        lead = lead_service.get_lead_by_external_id(db_session, "new_api_lead_456")
        assert lead is not None
    
    def test_create_contact_no_operator(self, client, db_session, test_source):
        """Тест: обращение создается без оператора если нет доступных"""
        # Создаем источник без операторов
        response = client.post("/contacts", json={
            "external_id": "lead_no_op",
            "source_id": test_source.id
        })
        assert response.status_code == 201
        data = response.json()
        assert data["operator_id"] is None  # Обращение без оператора
    
    def test_create_contact_source_not_found(self, client, db_session):
        """Тест: ошибка при несуществующем источнике"""
        response = client.post("/contacts", json={
            "external_id": "test_lead",
            "source_id": 99999
        })
        assert response.status_code == 404


class TestLeadsAPI:
    """Тесты API эндпоинтов лидов"""
    
    def test_get_leads(self, client, db_session, test_lead):
        """Тест получения списка лидов"""
        response = client.get("/leads")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
    
    def test_get_lead(self, client, db_session, test_lead):
        """Тест получения лида по ID"""
        response = client.get(f"/leads/{test_lead.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_lead.id
        assert data["external_id"] == test_lead.external_id
        assert "contacts" in data
    
    def test_get_lead_not_found(self, client, db_session):
        """Тест получения несуществующего лида"""
        response = client.get("/leads/99999")
        assert response.status_code == 404


class TestStatsAPI:
    """Тесты API эндпоинта статистики"""
    
    def test_get_distribution_stats(self, client, db_session, setup_test_data, test_lead):
        """Тест получения статистики распределения"""
        operators = setup_test_data["operators"]
        source = setup_test_data["source"]
        
        # Создаем несколько обращений
        for i in range(3):
            contact = models.Contact(
                lead_id=test_lead.id,
                source_id=source.id,
                operator_id=operators[i % 2].id,
                status="active"
            )
            db_session.add(contact)
        db_session.commit()
        
        response = client.get("/stats/distribution")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        # Должна быть статистика по операторам и источнику
        assert len(data) > 0


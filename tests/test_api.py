
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200


def test_dashboard_endpoint():
    response = client.get("/dashboard")
    assert response.status_code == 200

    data = response.json()

    assert "total_equipment" in data
    assert "equipment" in data
    assert "schedule" in data


def test_recommendations_endpoint():
    response = client.get("/recommendations")
    assert response.status_code == 200

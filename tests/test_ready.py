import psycopg
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_ready(reset_tasks):
    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


def test_ready_database_unavailable(monkeypatch):
    def unavailable():
        raise psycopg.OperationalError(
            "Simulated database failure"
        )

    monkeypatch.setattr(
        "app.main.get_connection",
        unavailable
    )

    response = client.get("/ready")

    assert response.status_code == 503
    assert response.json() == {
        "detail": "Database unavailable"
    }
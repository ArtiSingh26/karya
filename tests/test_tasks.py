from fastapi.testclient import TestClient
from app.main import app, task_store
import pytest

client = TestClient(app)

@pytest.fixture(autouse=True)
def reset_tasks():
    task_store.clear() #This empties our in-memory list before the test runs, ensuring that previously created tasks don't affect the result.
    yield
    task_store.clear()

def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_create_tasks():
    response = client.post(
        "/tasks",
        json={"title": "Learn Docker"}
    )

    assert response.status_code == 201

    data = response.json()

    assert isinstance(data["id"], int)
    assert data["title"] == "Learn Docker"
    assert data["completed"] is False

    response = client.get("/tasks")

    assert response.status_code == 200
    assert response.json() == [data]

def test_complete_task():
    response = client.post(
        "/tasks",
        json={"title": "Learn Docker"}
    )

    assert response.status_code == 201

    task_id = response.json()["id"]

    response = client.patch(
        f"/tasks/{task_id}",
        json={"completed": True}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == task_id
    assert data["title"] == "Learn Docker"
    assert data["completed"] is True

    response = client.get("/tasks")

    assert response.status_code == 200
    assert response.json() == [data]

def test_update_missing_task():

    response = client.patch(
        "/tasks/999",
        json={"completed": True}
    )

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Task not found"
    }

def test_delete_task():

    response = client.post(
        "/tasks",
        json={"title": "Learn Docker"}
    )

    assert response.status_code == 201

    task_id = response.json()["id"]

    response = client.delete(f"/tasks/{task_id}")

    assert response.status_code == 204
    assert response.content == b""

    response = client.get("/tasks")

    assert response.status_code == 200
    assert response.json() == []

def test_delete_missing_task():

    response = client.delete("/tasks/999")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Task not found"
    }
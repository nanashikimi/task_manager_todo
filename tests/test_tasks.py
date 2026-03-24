from fastapi.testclient import TestClient

from app.main import app
from app import storage

client = TestClient(app)


def setup_function():
    storage.tasks.clear()
    storage.next_id = 1


def test_create_task():
    response = client.post(
        "/tasks",
        json={
            "title": "Write tests",
            "description": "Create API tests for task manager",
            "status": "todo",
            "priority": "high",
            "deadline": "2026-03-30",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Write tests"
    assert data["status"] == "todo"
    assert data["priority"] == "high"


def test_get_task_by_id():
    create_response = client.post(
        "/tasks",
        json={
            "title": "Read FastAPI docs",
            "description": "Learn TestClient basics",
            "status": "in_progress",
            "priority": "medium",
            "deadline": "2026-04-01",
        },
    )
    task_id = create_response.json()["id"]
    response = client.get(f"/tasks/{task_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == task_id
    assert data["title"] == "Read FastAPI docs"
    assert data["status"] == "in_progress"


def test_get_overdue_tasks():
    client.post(
        "/tasks",
        json={
            "title": "Old task",
            "description": "This task is overdue",
            "status": "todo",
            "priority": "high",
            "deadline": "2024-01-01",
        },
    )
    client.post(
        "/tasks",
        json={
            "title": "Completed old task",
            "description": "Should not appear in overdue list",
            "status": "done",
            "priority": "low",
            "deadline": "2024-01-01",
        },
    )
    client.post(
        "/tasks",
        json={
            "title": "Future task",
            "description": "Not overdue",
            "status": "todo",
            "priority": "medium",
            "deadline": "2026-12-31",
        },
    )
    response = client.get("/tasks/overdue")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Old task"


def test_task_stats():
    client.post(
        "/tasks",
        json={
            "title": "Task 1",
            "status": "todo",
            "priority": "low"
        },
    )

    client.post(
        "/tasks",
        json={
            "title": "Task 2",
            "status": "done",
            "priority": "high"
        },
    )
    client.post(
        "/tasks",
        json={
            "title": "Task 3",
            "status": "in_progress",
            "priority": "medium"
        },
    )
    response = client.get("/tasks/stats")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 3
    assert data["todo"] == 1
    assert data["done"] == 1
    assert data["in_progress"] == 1


def test_get_non_existing_task():
    response = client.get("/tasks/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}


def test_filter_tasks_by_status():
    client.post(
        "/tasks",
        json={"title": "Task 1", "status": "todo", "priority": "low"},
    )
    client.post(
        "/tasks",
        json={"title": "Task 2", "status": "done", "priority": "high"},
    )
    response = client.get("/tasks?status=done")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Task 2"
    assert data[0]["status"] == "done"
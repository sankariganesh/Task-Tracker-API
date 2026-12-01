import pytest
from fastapi.testclient import TestClient
from app import main



@pytest.fixture

def client(tmp_path, monkeypatch):
    test_db = tmp_path / "test.db"
    monkeypatch.setattr(main, "DB_PATH", test_db)
    main.initialize_database()
    with TestClient(main.app) as c:
        yield c



@pytest.fixture

def auth_headers():
    return {"X-API-Key": main.API_KEY}


def test_root(client):
    response = client.get("/")
    assert response.status_code == 200


def test_auth_required(client):
    assert client.get("/tasks").status_code == 401


def test_crud_flow(client, auth_headers):
    created = client.post("/tasks", headers=auth_headers, json={"title": "Test task", "description": "Demo"})
    assert created.status_code == 201
    task_id = created.json()["id"]
    assert created.json()["completed"] is False


    assert client.get("/tasks", headers=auth_headers).status_code == 200
    assert client.get(f"/tasks/{task_id}", headers=auth_headers).json()["title"] == "Test task"


    updated = client.put(f"/tasks/{task_id}", headers=auth_headers, json={"completed": True})
    assert updated.status_code == 200
    assert updated.json()["completed"] is True


    deleted = client.delete(f"/tasks/{task_id}", headers=auth_headers)
    assert deleted.status_code == 204
    assert client.get(f"/tasks/{task_id}", headers=auth_headers).status_code == 404


def test_invalid_task_title(client, auth_headers):
    response = client.post("/tasks", headers=auth_headers, json={"title": ""})
    assert response.status_code == 422

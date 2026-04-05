import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_viewer_cannot_create_record():
    response = client.post(
        "/records/",
        json={
            "amount": 100,
            "type": "expense",
            "category": "food",
            "date": "2026-04-05T00:00:00",
            "notes": "test"
        },
        headers={"x-user-id": "3"}
    )
    assert response.status_code == 403

def test_admin_can_create_record():
    response = client.post(
        "/records/",
        json={
            "amount": 100,
            "type": "expense",
            "category": "food",
            "date": "2026-04-05T00:00:00",
            "notes": "test"
        },
        headers={"x-user-id": "1"}
    )
    assert response.status_code == 200

def test_viewer_cannot_access_summary():
    response = client.get(
        "/summary/",
        headers={"x-user-id": "3"}
    )
    assert response.status_code == 403

def test_analyst_can_access_summary():
    response = client.get(
        "/summary/",
        headers={"x-user-id": "2"}
    )
    assert response.status_code == 200

def test_inactive_user_cannot_access():
    response = client.get(
        "/records/",
        headers={"x-user-id": "999"}
    )
    assert response.status_code == 404
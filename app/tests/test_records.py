import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_create_record_success():
    response = client.post(
        "/records/",
        json={
            "amount": 5000,
            "type": "income",
            "category": "salary",
            "date": "2026-04-05T00:00:00",
            "notes": "test salary"
        },
        headers={"x-user-id": "1"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["amount"] == 5000
    assert data["type"] == "income"
    assert data["category"] == "salary"


def test_create_record_invalid_amount():
    response = client.post(
        "/records/",
        json={
            "amount": -100,
            "type": "income",
            "category": "salary",
            "date": "2026-04-05T00:00:00",
            "notes": "test"
        },
        headers={"x-user-id": "1"}
    )
    assert response.status_code == 422


def test_create_record_invalid_type():
    response = client.post(
        "/records/",
        json={
            "amount": 100,
            "type": "invalid_type",
            "category": "salary",
            "date": "2026-04-05T00:00:00",
            "notes": "test"
        },
        headers={"x-user-id": "1"}
    )
    assert response.status_code == 422


def test_get_all_records_as_admin():
    response = client.get(
        "/records/",
        headers={"x-user-id": "1"}
    )
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_all_records_as_viewer():
    response = client.get(
        "/records/",
        headers={"x-user-id": "3"}
    )
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_record_by_id():
    # First create a record
    create_response = client.post(
        "/records/",
        json={
            "amount": 1000,
            "type": "expense",
            "category": "food",
            "date": "2026-04-05T00:00:00",
            "notes": "lunch"
        },
        headers={"x-user-id": "1"}
    )
    record_id = create_response.json()["id"]

    # Then get it
    response = client.get(
        f"/records/{record_id}",
        headers={"x-user-id": "1"}
    )
    assert response.status_code == 200
    assert response.json()["id"] == record_id


def test_get_record_not_found():
    response = client.get(
        "/records/99999",
        headers={"x-user-id": "1"}
    )
    assert response.status_code == 404


def test_update_record():
    # First create a record
    create_response = client.post(
        "/records/",
        json={
            "amount": 1000,
            "type": "expense",
            "category": "food",
            "date": "2026-04-05T00:00:00",
            "notes": "lunch"
        },
        headers={"x-user-id": "1"}
    )
    record_id = create_response.json()["id"]

    # Then update it
    response = client.put(
        f"/records/{record_id}",
        json={"amount": 2000},
        headers={"x-user-id": "1"}
    )
    assert response.status_code == 200
    assert response.json()["amount"] == 2000


def test_delete_record():
    # First create a record
    create_response = client.post(
        "/records/",
        json={
            "amount": 1000,
            "type": "expense",
            "category": "food",
            "date": "2026-04-05T00:00:00",
            "notes": "lunch"
        },
        headers={"x-user-id": "1"}
    )
    record_id = create_response.json()["id"]

    # Then delete it
    response = client.delete(
        f"/records/{record_id}",
        headers={"x-user-id": "1"}
    )
    assert response.status_code == 200
    assert response.json()["message"] == "Record deleted successfully"


def test_delete_record_not_found():
    response = client.delete(
        "/records/99999",
        headers={"x-user-id": "1"}
    )
    assert response.status_code == 404


def test_viewer_cannot_access_another_users_record():
    create_response = client.post(
        "/records/",
        json={
            "amount": 1000,
            "type": "income",
            "category": "salary",
            "date": "2026-04-05T00:00:00",
            "notes": "admin record"
        },
        headers={"x-user-id": "1"}
    )
    record_id = create_response.json()["id"]
    response = client.get(
        f"/records/{record_id}",
        headers={"x-user-id": "3"}
    )
    assert response.status_code == 403
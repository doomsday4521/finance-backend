from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_admin_can_access_summary():
    response = client.get(
        "/summary/",
        headers={"x-user-id": "1"}
    )
    assert response.status_code == 200


def test_analyst_can_access_summary():
    response = client.get(
        "/summary/",
        headers={"x-user-id": "2"}
    )
    assert response.status_code == 200


def test_viewer_cannot_access_summary():
    response = client.get(
        "/summary/",
        headers={"x-user-id": "3"}
    )
    assert response.status_code == 403


def test_summary_returns_correct_fields():
    response = client.get(
        "/summary/",
        headers={"x-user-id": "1"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "total_income" in data
    assert "total_expense" in data
    assert "net_balance" in data
    assert "by_category" in data
    assert "recent_activity" in data


def test_summary_correct_calculations():
    # Create income record
    client.post(
        "/records/",
        json={
            "amount": 1000,
            "type": "income",
            "category": "salary",
            "date": "2026-04-05T00:00:00",
            "notes": "test"
        },
        headers={"x-user-id": "1"}
    )

    # Create expense record
    client.post(
        "/records/",
        json={
            "amount": 500,
            "type": "expense",
            "category": "food",
            "date": "2026-04-05T00:00:00",
            "notes": "test"
        },
        headers={"x-user-id": "1"}
    )

    response = client.get(
        "/summary/",
        headers={"x-user-id": "1"}
    )
    data = response.json()

    assert data["total_income"] > 0
    assert data["total_expense"] > 0
    assert data["net_balance"] == data["total_income"] - data["total_expense"]


def test_summary_date_filter():
    response = client.get(
        "/summary/?start_date=2026-01-01T00:00:00&end_date=2026-12-31T00:00:00",
        headers={"x-user-id": "1"}
    )
    assert response.status_code == 200
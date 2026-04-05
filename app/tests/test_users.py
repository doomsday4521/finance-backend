from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_admin_can_get_all_users():
    response = client.get(
        "/users/",
        headers={"x-user-id": "1"}
    )
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_viewer_cannot_get_users():
    response = client.get(
        "/users/",
        headers={"x-user-id": "3"}
    )
    assert response.status_code == 403


def test_analyst_cannot_get_users():
    response = client.get(
        "/users/",
        headers={"x-user-id": "2"}
    )
    assert response.status_code == 403


def test_admin_can_create_user():
    response = client.post(
        "/users/",
        json={
            "name": "Test User",
            "role": "viewer",
            "status": "active"
        },
        headers={"x-user-id": "1"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Test User"
    assert data["role"] == "viewer"


def test_create_user_invalid_role():
    response = client.post(
        "/users/",
        json={
            "name": "Test User",
            "role": "superadmin",
            "status": "active"
        },
        headers={"x-user-id": "1"}
    )
    assert response.status_code == 422


def test_create_user_invalid_status():
    response = client.post(
        "/users/",
        json={
            "name": "Test User",
            "role": "viewer",
            "status": "suspended"
        },
        headers={"x-user-id": "1"}
    )
    assert response.status_code == 422


def test_admin_can_update_user():
    # First create a user
    create_response = client.post(
        "/users/",
        json={
            "name": "Update Test",
            "role": "viewer",
            "status": "active"
        },
        headers={"x-user-id": "1"}
    )
    user_id = create_response.json()["id"]

    # Then update it
    response = client.put(
        f"/users/{user_id}",
        json={"status": "inactive"},
        headers={"x-user-id": "1"}
    )
    assert response.status_code == 200
    assert response.json()["status"] == "inactive"


def test_admin_can_delete_user():
    # First create a user
    create_response = client.post(
        "/users/",
        json={
            "name": "Delete Test",
            "role": "viewer",
            "status": "active"
        },
        headers={"x-user-id": "1"}
    )
    user_id = create_response.json()["id"]

    # Then delete it
    response = client.delete(
        f"/users/{user_id}",
        headers={"x-user-id": "1"}
    )
    assert response.status_code == 200
    assert response.json()["message"] == "User deleted successfully"


def test_get_user_not_found():
    response = client.get(
        "/users/99999",
        headers={"x-user-id": "1"}
    )
    assert response.status_code == 404
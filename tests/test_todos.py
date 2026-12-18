"""Tests for authenticated Todo CRUD behavior and request validation."""


def test_employee_can_create_todo_and_becomes_owner(client, employee_headers):
    response = client.post(
        "/todos/",
        headers=employee_headers,
        json={
            "title": "Learn pytest",
            "description": "Write API tests",
            "completed": False,
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Learn pytest"
    assert body["user_id"] > 0


def test_client_cannot_assign_todo_to_another_user(client, employee_headers):
    response = client.post(
        "/todos/",
        headers=employee_headers,
        json={
            "title": "Attempted ownership change",
            "user_id": 99999,
        },
    )

    # Extra user_id is ignored; ownership is assigned from the logged-in user.
    assert response.status_code == 201
    assert response.json()["user_id"] != 99999


def test_todo_creation_requires_authentication(client):
    response = client.post(
        "/todos/",
        json={"title": "Anonymous task"},
    )
    assert response.status_code == 401


def test_get_missing_todo_returns_404(client, employee_headers):
    response = client.get("/todos/99999", headers=employee_headers)
    assert response.status_code == 404


def test_owner_can_update_todo(client, employee_headers):
    created = client.post(
        "/todos/",
        headers=employee_headers,
        json={"title": "Original title", "completed": False},
    )
    todo_id = created.json()["id"]

    response = client.put(
        f"/todos/{todo_id}",
        headers=employee_headers,
        json={"title": "Updated title", "description": "Updated", "completed": True},
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated title"
    assert response.json()["completed"] is True


def test_owner_can_patch_only_one_field(client, employee_headers):
    created = client.post(
        "/todos/",
        headers=employee_headers,
        json={"title": "Keep this title", "completed": False},
    )
    todo_id = created.json()["id"]

    response = client.patch(
        f"/todos/{todo_id}",
        headers=employee_headers,
        json={"completed": True},
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Keep this title"
    assert response.json()["completed"] is True


def test_patch_rejects_empty_body(client, employee_headers):
    created = client.post(
        "/todos/",
        headers=employee_headers,
        json={"title": "Task", "completed": False},
    )

    response = client.patch(
        f"/todos/{created.json()['id']}",
        headers=employee_headers,
        json={},
    )

    assert response.status_code == 400


def test_owner_can_delete_todo(client, employee_headers):
    created = client.post(
        "/todos/",
        headers=employee_headers,
        json={"title": "Delete me", "completed": False},
    )
    todo_id = created.json()["id"]

    response = client.delete(f"/todos/{todo_id}", headers=employee_headers)
    assert response.status_code == 200

    get_response = client.get(f"/todos/{todo_id}", headers=employee_headers)
    assert get_response.status_code == 404


def test_employee_cannot_delete_another_users_todo(
    client, employee_headers, admin_headers
):
    created = client.post(
        "/todos/",
        headers=admin_headers,
        json={"title": "Admin-owned task", "completed": False},
    )
    todo_id = created.json()["id"]

    response = client.delete(f"/todos/{todo_id}", headers=employee_headers)
    assert response.status_code == 403

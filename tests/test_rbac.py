"""Tests for Admin/Employee role permissions and user ownership."""


def test_employee_cannot_list_all_users(client, employee_headers):
    response = client.get("/users/", headers=employee_headers)
    assert response.status_code == 403


def test_admin_can_list_users(client, admin_headers, registered_admin):
    response = client.get("/users/", headers=admin_headers)
    assert response.status_code == 200
    assert any(user["email"] == "admin@example.com" for user in response.json())


def test_employee_can_view_own_profile(client, employee_headers, registered_employee):
    user_id = registered_employee["id"]
    response = client.get(f"/users/{user_id}", headers=employee_headers)
    assert response.status_code == 200
    assert response.json()["id"] == user_id


def test_employee_cannot_view_another_users_profile(
    client, employee_headers, registered_admin
):
    response = client.get(
        f"/users/{registered_admin.id}",
        headers=employee_headers,
    )
    assert response.status_code == 403


def test_employee_cannot_list_all_todos(client, employee_headers):
    response = client.get("/todos/", headers=employee_headers)
    assert response.status_code == 403


def test_admin_can_list_all_todos(client, admin_headers):
    response = client.get("/todos/", headers=admin_headers)
    assert response.status_code == 200
    assert response.json() == []


def test_employee_can_only_see_own_todos(client, employee_headers, admin_headers):
    employee_create = client.post(
        "/todos/",
        headers=employee_headers,
        json={"title": "Employee private task", "completed": False},
    )
    admin_create = client.post(
        "/todos/",
        headers=admin_headers,
        json={"title": "Admin task", "completed": False},
    )
    assert employee_create.status_code == 201
    assert admin_create.status_code == 201

    response = client.get("/todos/me", headers=employee_headers)
    assert response.status_code == 200
    assert [todo["title"] for todo in response.json()] == ["Employee private task"]


def test_employee_cannot_read_another_users_todo(
    client, employee_headers, admin_headers
):
    created = client.post(
        "/todos/",
        headers=admin_headers,
        json={"title": "Admin private task", "completed": False},
    )
    todo_id = created.json()["id"]

    response = client.get(f"/todos/{todo_id}", headers=employee_headers)
    assert response.status_code == 403


def test_admin_can_read_another_users_todo(
    client, employee_headers, admin_headers
):
    created = client.post(
        "/todos/",
        headers=employee_headers,
        json={"title": "Employee task", "completed": False},
    )
    todo_id = created.json()["id"]

    response = client.get(f"/todos/{todo_id}", headers=admin_headers)
    assert response.status_code == 200
    assert response.json()["id"] == todo_id


def test_admin_can_view_todos_for_a_specific_user(
    client, employee_headers, admin_headers, registered_employee
):
    client.post(
        "/todos/",
        headers=employee_headers,
        json={"title": "Employee task", "completed": False},
    )

    response = client.get(
        f"/todos/user/{registered_employee['id']}",
        headers=admin_headers,
    )
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_database_role_change_overrides_old_admin_token(
    client, admin_headers, registered_admin, db_session
):
    # The token was issued while this account was an Admin. Change the role
    # in the database and verify authorization uses the current DB role.
    admin = db_session.get(type(registered_admin), registered_admin.id)
    admin.role = "employee"
    db_session.commit()

    response = client.get("/users/", headers=admin_headers)
    assert response.status_code == 403

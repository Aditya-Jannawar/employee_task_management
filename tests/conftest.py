"""Shared pytest fixtures for the Todo Backend API tests.

Tests use a fresh in-memory SQLite database. They never connect to the
PostgreSQL database configured in the developer's .env file.
"""

import os

# Set test-only configuration BEFORE importing app modules. This prevents
# the test suite from requiring or accidentally using the development DB.
os.environ["DATABASE_URL"] = "sqlite+pysqlite:///:memory:"
os.environ["JWT_SECRET_KEY"] = "pytest-only-secret-key-not-for-production"
os.environ["JWT_ALGORITHM"] = "HS256"
os.environ["ACCESS_TOKEN_EXPIRE_MINUTES"] = "30"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.connection import Base, get_db
from app.main import app
# Import both models so SQLAlchemy registers their tables on Base.metadata.
from app.models.user import User  # noqa: F401
from app.models.todo import Todo  # noqa: F401


@pytest.fixture()
def db_session():
    """Create a clean in-memory database for each test."""
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture()
def client(db_session):
    """Provide a TestClient whose DB dependency uses the test database."""
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture()
def registered_employee(client):
    """Create a normal Employee through the public registration endpoint."""
    response = client.post(
        "/auth/register",
        json={
            "name": "Employee One",
            "email": "employee1@example.com",
            "password": "Employee123!",
        },
    )
    assert response.status_code == 201
    return response.json()


@pytest.fixture()
def employee_token(client, registered_employee):
    """Log in as the registered Employee and return an access token."""
    response = client.post(
        "/auth/login",
        json={
            "email": "employee1@example.com",
            "password": "Employee123!",
        },
    )
    assert response.status_code == 200
    return response.json()["access_token"]


@pytest.fixture()
def registered_admin(client, db_session):
    """Create a user, then promote it using a trusted DB-side test action."""
    response = client.post(
        "/auth/register",
        json={
            "name": "Admin User",
            "email": "admin@example.com",
            "password": "Admin123!",
        },
    )
    assert response.status_code == 201

    admin = db_session.get(User, response.json()["id"])
    admin.role = "admin"
    db_session.commit()
    db_session.refresh(admin)
    return admin


@pytest.fixture()
def admin_token(client, registered_admin):
    """Log in after promotion so the issued token reflects the Admin role."""
    response = client.post(
        "/auth/login",
        json={
            "email": "admin@example.com",
            "password": "Admin123!",
        },
    )
    assert response.status_code == 200
    return response.json()["access_token"]


@pytest.fixture()
def employee_headers(employee_token):
    return {"Authorization": f"Bearer {employee_token}"}


@pytest.fixture()
def admin_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}

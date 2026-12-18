# Todo Backend automated tests

These tests cover registration, password verification, JWT authentication,
Admin/Employee RBAC, Todo ownership and CRUD behavior.

## Install test dependencies

Activate the project's virtual environment, then run:

```bash
python3 -m pip install -r requirements.txt
```

## Run all tests

```bash
python3 -m pytest -v
```

## Run one test module

```bash
python3 -m pytest tests/test_auth.py -v
python3 -m pytest tests/test_rbac.py -v
python3 -m pytest tests/test_todos.py -v
```

## Important test isolation

`tests/conftest.py` overrides FastAPI's `get_db` dependency and creates a fresh
in-memory SQLite database for each test. The suite does not connect to or alter
the PostgreSQL database in the project's `.env` file. Admin promotion in tests
is performed directly through the test database, not through public signup.

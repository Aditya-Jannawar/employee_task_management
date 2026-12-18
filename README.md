# Todo Backend – JWT Authentication & RBAC .

FastAPI + PostgreSQL + SQLAlchemy project updated with JWT access-token authentication
and Admin/Employee role-based access control.

## Features

- Public user registration (`POST /auth/register`); new users are always Employees.
- Login (`POST /auth/login`) returns a short-lived JWT access token.
- Passwords are stored as bcrypt hashes using `pwdlib`.
- Protected endpoints use HTTP Bearer authentication.
- Admin-only user listing and all-todos listing.
- Employees can view and manage only their own todos.
- Admins can view and manage all todos.
- User responses never expose password hashes.

## 1. Environment setup

Create and activate a virtual environment, then install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Copy `.env.example` to `.env`, then configure the PostgreSQL URL and a secret key.

Generate a JWT secret:

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
```

Put the generated value in `.env` as `JWT_SECRET_KEY=...`.
Do not commit `.env` or share the key.

## 2. Database migration

This project assumes the existing `users` and `todos` tables already exist.

Run `migrations/001_add_auth_columns.sql` against the `todo_database` in DBeaver
or another PostgreSQL client.

The migration adds:
- `password_hash`
- `role` (existing users become Employees)

Existing users have no password hash after migration. They must go through a
secure password-reset/password-enrollment process before they can log in.
Do not assign them a shared or hardcoded password.

If the `users_role_check` constraint already exists, omit that constraint statement
when rerunning the migration.

## 3. Start the API

From the project root:

```bash
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs`.

## 4. Test the flow

1. `POST /auth/register` to create an Employee.
2. `POST /auth/login` with that account.
3. Copy `access_token` from the response.
4. Click Swagger's **Authorize** button and paste the raw token (do not type `Bearer`).
5. Call `GET /profile` is not included; use `GET /users/{your_id}` to view your own user record.
6. Use `POST /todos/` to create a todo. The backend assigns it to the logged-in user.
7. Use `GET /todos/me` to view your own todos.
8. Try `GET /todos/` as an Employee; it should return 403.
9. Admin access must be provisioned through a trusted database/admin process, not public signup.

## 5. Provision an Admin

For a local classroom/demo environment, first register a user normally.
Then promote that user through a trusted database operation after confirming their identity:

```sql
UPDATE users
SET role = 'admin'
WHERE email = 'admin@example.com';
```

Log in again to obtain a fresh token. This example loads the current role from the database
on each request, so the role change is effective even for an older token, but logging in
again makes the demonstration clearer.

Never expose an Admin role selector in public registration.

## 6. Main authorization rules

| Endpoint | Anonymous | Employee | Admin |
|---|---:|---:|---:|
| `POST /auth/register` | Yes | Yes | Yes |
| `POST /auth/login` | Yes | Yes | Yes |\n| `GET /auth/me` | 401 | Own profile | Own profile |
| `GET /users/` | 401 | 403 | 200 |
| `GET /users/{id}` | 401 | Own user only | Any user |
| `POST /todos/` | 401 | Own todo | Own todo |
| `GET /todos/me` | 401 | Own todos | Own todos |
| `GET /todos/` | 401 | 403 | All todos |
| `GET /todos/user/{id}` | 401 | 403 | User's todos |
| `GET /todos/{id}` | 401 | Owner only | Any todo |
| `PUT/PATCH/DELETE /todos/{id}` | 401 | Owner only | Any todo |

## Notes

- This project implements access tokens only. Refresh tokens were covered conceptually
  in the lesson but are not implemented here.
- JWT payloads are signed, not encrypted. Do not put secrets in claims.
- Use HTTPS in production.
- Add rate limiting, account recovery, audit logging, and a production-grade
  token/session revocation strategy before deploying.
- The JWT secret must be strong and kept private.

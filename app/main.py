from fastapi import FastAPI

from app.routers import auth, user, todo


app = FastAPI(
    title="Todo Management API",
    description=(
        "Todo API with PostgreSQL, SQLAlchemy, JWT authentication "
        "and Admin/Employee role-based access control"
    ),
    version="2.0.0"
)

app.include_router(auth.router)
app.include_router(user.router)
app.include_router(todo.router)


@app.get("/", tags=["General"])
def root():
    return {
        "message": "Welcome to Todo Management API",
        "status": "running"
    }


@app.get("/health", tags=["General"])
def health_check():
    return {"status": "healthy"}

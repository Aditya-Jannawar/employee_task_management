from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.dependencies.auth import get_current_user, require_roles
from app.models.todo import Todo
from app.models.user import User
from app.schemas.todo import (
    TodoCreate,
    TodoUpdate,
    TodoPatch,
    TodoResponse
)


router = APIRouter(
    prefix="/todos",
    tags=["Todos"]
)


def get_todo_or_404(todo_id: int, db: Session) -> Todo:
    todo = db.get(Todo, todo_id)

    if todo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found"
        )

    return todo


def check_todo_access(todo: Todo, current_user: User) -> None:
    # Admin can manage all todos. Employees can manage only their own.
    if current_user.role != "admin" and todo.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only access your own todos"
        )


# CREATE: Any authenticated user creates a todo for themselves.
@router.post(
    "/",
    response_model=TodoResponse,
    status_code=status.HTTP_201_CREATED
)
def create_todo(
    todo_data: TodoCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    new_todo = Todo(
        title=todo_data.title,
        description=todo_data.description,
        completed=todo_data.completed,
        user_id=current_user.id
    )

    db.add(new_todo)
    db.commit()
    db.refresh(new_todo)

    return new_todo


# READ: Admin can view all todos.
@router.get("/", response_model=list[TodoResponse])
def get_todos(
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin"))
):
    return db.scalars(select(Todo).order_by(Todo.id)).all()


# READ: Any authenticated user can view their own todos.
@router.get("/me", response_model=list[TodoResponse])
def get_my_todos(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return db.scalars(
        select(Todo)
        .where(Todo.user_id == current_user.id)
        .order_by(Todo.id)
    ).all()


# READ: Admin can view todos belonging to any user.
@router.get("/user/{user_id}", response_model=list[TodoResponse])
def get_user_todos(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin"))
):
    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return db.scalars(
        select(Todo)
        .where(Todo.user_id == user_id)
        .order_by(Todo.id)
    ).all()


# READ: Owner or Admin can view a specific todo.
@router.get("/{todo_id}", response_model=TodoResponse)
def get_todo(
    todo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    todo = get_todo_or_404(todo_id, db)
    check_todo_access(todo, current_user)
    return todo


# UPDATE: Owner or Admin can replace a todo.
@router.put("/{todo_id}", response_model=TodoResponse)
def update_todo(
    todo_id: int,
    todo_data: TodoUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    todo = get_todo_or_404(todo_id, db)
    check_todo_access(todo, current_user)

    todo.title = todo_data.title
    todo.description = todo_data.description
    todo.completed = todo_data.completed

    db.commit()
    db.refresh(todo)

    return todo


# PARTIAL UPDATE: Owner or Admin can update selected fields.
@router.patch("/{todo_id}", response_model=TodoResponse)
def patch_todo(
    todo_id: int,
    todo_data: TodoPatch,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    todo = get_todo_or_404(todo_id, db)
    check_todo_access(todo, current_user)

    update_data = todo_data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide at least one field to update"
        )

    if "title" in update_data and update_data["title"] is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Title cannot be null"
        )

    if "completed" in update_data and update_data["completed"] is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Completed cannot be null"
        )

    for field, value in update_data.items():
        setattr(todo, field, value)

    db.commit()
    db.refresh(todo)

    return todo


# DELETE: Owner or Admin can delete a todo.
@router.delete("/{todo_id}")
def delete_todo(
    todo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    todo = get_todo_or_404(todo_id, db)
    check_todo_access(todo, current_user)

    db.delete(todo)
    db.commit()

    return {
        "message": "Todo deleted successfully",
        "todo_id": todo_id
    }

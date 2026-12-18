
from sqlalchemy import Integer, String, Text, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base


class Todo(Base):

    # Connect this Python class to the existing todos table
    __tablename__ = "todos"

    # Primary key
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    # Todo title
    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    # Todo description can be NULL
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    # Completion status
    completed: Mapped[bool | None] = mapped_column(
        Boolean,
        default=False,
        nullable=True
    )

    # Foreign key referencing users.id
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    # Each todo belongs to one user
    owner = relationship(
        "User",
        back_populates="todos"
    )

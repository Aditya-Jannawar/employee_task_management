from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(150),
        unique=True,
        nullable=False,
        index=True
    )

    # Stores a bcrypt hash, never the original password.
    # Nullable temporarily so existing users can be migrated safely.
    # Existing users need a password-reset process before they can log in.
    password_hash: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    # Public signup always assigns "employee".
    # Admin role must be assigned through a trusted administrative process.
    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="employee",
        server_default="employee"
    )

    todos = relationship(
        "Todo",
        back_populates="owner"
    )

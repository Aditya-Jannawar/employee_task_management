
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from app.core.config import DATABASE_URL


# --------------------------------------------------
# 1. CREATE DATABASE ENGINE
# --------------------------------------------------

engine = create_engine(
    DATABASE_URL,
    echo=True,           # Display SQL queries in terminal
    pool_pre_ping=True   # Check connections before using them
)


# --------------------------------------------------
# 2. CREATE DATABASE SESSION FACTORY
# --------------------------------------------------

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# --------------------------------------------------
# 3. CREATE BASE CLASS FOR DATABASE MODELS
# --------------------------------------------------

class Base(DeclarativeBase):
    pass


# --------------------------------------------------
# 4. DATABASE SESSION DEPENDENCY
# --------------------------------------------------

def get_db():
    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()

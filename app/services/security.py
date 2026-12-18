from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash
from pwdlib.hashers.bcrypt import BcryptHasher

from app.core.config import (
    JWT_SECRET_KEY,
    JWT_ALGORITHM,
    ACCESS_TOKEN_EXPIRE_MINUTES
)

# pwdlib uses bcrypt here, matching the previous authentication lesson.
password_hasher = PasswordHash((BcryptHasher(),))


def hash_password(password: str) -> str:
    """Convert a plain password into a one-way password hash."""
    return password_hasher.hash(password)


def verify_password(plain_password: str, stored_hash: str) -> bool:
    """Check a submitted password against its stored hash."""
    return password_hasher.verify(plain_password, stored_hash)


def create_access_token(user_id: int, email: str, role: str) -> str:
    """Create a signed JWT access token."""
    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "email": email,
        "role": role,
        "exp": expires_at
    }

    return jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )


def decode_access_token(token: str) -> dict:
    """Verify JWT signature and expiration, then return its claims."""
    return jwt.decode(
        token,
        JWT_SECRET_KEY,
        algorithms=[JWT_ALGORITHM]
    )

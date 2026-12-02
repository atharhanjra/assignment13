"""
Password hashing with bcrypt, and login tokens (JWTs).

bcrypt adds a random salt to every password, so the same password gives a
different hash each time, and the hash cannot be turned back into the password.

A JWT is a signed token the server gives a user after they log in. The user
sends it back with later requests to prove who they are.
"""

import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

# In production, set JWT_SECRET_KEY as an environment variable
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-only-secret-key-change-me-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def hash_password(password: str) -> str:
    """Hash a plain-text password before storing it."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    """Check whether a plain-text password matches a stored hash."""
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


def create_access_token(user_id: int) -> str:
    """Create a signed token that says which user logged in and when it expires."""
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    return jwt.encode({"sub": str(user_id), "exp": expire}, SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str):
    """Return the user id inside a valid token, or None if it is invalid or expired."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return int(payload["sub"])
    except jwt.PyJWTError:
        return None
"""Unit tests for JWT creation and checking (app/security.py)."""

from datetime import datetime, timedelta, timezone

import jwt

from app.security import ALGORITHM, SECRET_KEY, create_access_token, decode_access_token


def test_token_round_trip():
    """A new token decodes back to the same user id."""
    token = create_access_token(42)
    assert decode_access_token(token) == 42


def test_garbage_token_is_rejected():
    """Something that isn't a JWT is rejected."""
    assert decode_access_token("not-a-real-token") is None


def test_token_with_wrong_key_is_rejected():
    """A token signed with a different secret key is rejected."""
    fake = jwt.encode({"sub": "42"}, "some-other-secret-key-that-is-long-enough", algorithm=ALGORITHM)
    assert decode_access_token(fake) is None


def test_expired_token_is_rejected():
    """A token whose expiry time has passed is rejected."""
    expired = jwt.encode(
        {"sub": "42", "exp": datetime.now(timezone.utc) - timedelta(minutes=1)},
        SECRET_KEY,
        algorithm=ALGORITHM,
    )
    assert decode_access_token(expired) is None